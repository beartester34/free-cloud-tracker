#!/usr/bin/env python3
"""oracle-arm-grabber: keep trying to launch Oracle Cloud Always Free Arm servers
(VM.Standard.A1.Flex) until they land, while counting your Arm usage so it doesn't launch past the free limits.

What it can and can't do: it counts what it can see right before every launch. It can't stop another person,
script or console click from creating resources at the same time, and it is not a billing cap. Use the quotas
and budget in providers/oracle.md as the real backstop.

Caps checked right before every launch:
  * all live A1 servers together stay within 2 OCPU / 12 GB (the Always Free allowance)
  * boot + block volumes + the new boot disk stay within 200 GB

Exit codes: 0 = goal reached | 3 = fatal, don't restart | anything else = crash (let systemd restart it)
Run with --dry-run first: it checks everything and launches nothing.
"""
import argparse, base64, datetime as dt, fcntl, hashlib, json, os, random, sqlite3, sys, time, urllib.request, uuid

import oci
from oci._vendor import requests

HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(HERE, "attempts.db")
CLOUD_INIT = os.path.join(HERE, "cloud-init.yaml")

SHAPE = "VM.Standard.A1.Flex"
CAP_OCPU, CAP_MEM = 2, 12          # Always Free Arm allowance (1,500 OCPU h / 9,000 GB h a month)
BOOT_GB = 50                       # Oracle's default boot volume (minimum is 47)
STORAGE_CAP_GB = 200               # Always Free block storage, boot disks included
DEAD = ("TERMINATED", "TERMINATING")

EXIT_GOAL, EXIT_FATAL = 0, 3
MIN_INTERVAL, BASE_INTERVAL = 30, 105
LAUNCH_FLOOR = 90                  # Oracle starts answering 429 if you launch much faster than this
RECOUNT_S = 900                    # re-count servers/disks every 15 min (and after anything but a capacity miss)
BACKOFF_429_MAX = 900
RUN_WAIT_S, RUN_POLL_S = 900, 15   # after a launch: wait up to 15 min for RUNNING


def log(msg):
    print(f"{dt.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')} | {msg}", flush=True)


class Fatal(Exception):
    pass


# ---------------------------------------------------------------- settings
def args():
    ap = argparse.ArgumentParser(description="Grab Oracle Always Free Arm servers, safely.")
    ap.add_argument("--count", type=int, default=int(os.environ.get("GRAB_COUNT", 2)),
                    help="how many Arm servers you want in total (default 2)")
    ap.add_argument("--ocpus", type=float, default=float(os.environ.get("GRAB_OCPUS", 1)),
                    help="OCPUs per server (default 1)")
    ap.add_argument("--memory", type=float, default=float(os.environ.get("GRAB_MEMORY_GB", 6)),
                    help="GB of RAM per server (default 6)")
    ap.add_argument("--profile", default=os.environ.get("OCI_PROFILE", "DEFAULT"), help="~/.oci/config profile")
    ap.add_argument("--subnet", default=os.environ.get("SUBNET_ID", ""),
                    help="subnet OCID (default: first subnet in the tenancy that allows public IPs)")
    ap.add_argument("--ad", default=os.environ.get("AVAILABILITY_DOMAIN", ""),
                    help="availability domain name (default: first one in your region)")
    ap.add_argument("--ssh-key", default=os.environ.get("SSH_PUBLIC_KEY", os.path.expanduser("~/.ssh/id_ed25519.pub")),
                    help="public key file to put on the servers")
    ap.add_argument("--name-prefix", default=os.environ.get("NAME_PREFIX", "arm"))
    ap.add_argument("--dry-run", action="store_true", help="check everything, launch nothing")
    ap.add_argument("--stats", action="store_true", help="print what the grabber has learned and exit")
    ap.add_argument("--clear-pending", action="store_true",
                    help="after YOU checked the Oracle console: forget an unresolved launch that can't be retried safely")
    a = ap.parse_args()
    if a.count * a.ocpus > CAP_OCPU or a.count * a.memory > CAP_MEM:
        ap.error(f"{a.count} x {a.ocpus} OCPU / {a.memory} GB is over the free {CAP_OCPU} OCPU / {CAP_MEM} GB")
    if a.count * BOOT_GB > STORAGE_CAP_GB:
        ap.error(f"{a.count} boot disks of {BOOT_GB} GB is over the free {STORAGE_CAP_GB} GB")
    return a


def webhook_url():
    return os.environ.get("WEBHOOK_URL", "").strip()   # optional, Discord-style {"content": ...}


def notify(msg):
    url = webhook_url()
    if not url:
        return
    try:
        req = urllib.request.Request(url, data=json.dumps({"content": msg[:1900]}).encode(),
                                     headers={"Content-Type": "application/json", "User-Agent": "oracle-arm-grabber"})
        urllib.request.urlopen(req, timeout=15).read()
    except Exception as e:  # a failed ping must never stop the grabber
        log(f"webhook failed: {e}")


def ssh_keys(path):
    try:
        lines = open(path).read().splitlines()
    except FileNotFoundError:
        raise Fatal(f"SSH public key {path} not found (set --ssh-key)")
    keys = "\n".join(l.strip() for l in lines if l.strip().startswith(("ssh-", "ecdsa-", "sk-")))
    if not keys:
        raise Fatal(f"{path} has no plain public key; refusing to launch a server you can't log in to")
    return keys


def user_data():
    """First-boot hardening, sent as user_data. Never launch a server without it. No secrets: metadata is readable."""
    try:
        raw = open(CLOUD_INIT, "rb").read()
    except FileNotFoundError:
        raise Fatal(f"{CLOUD_INIT} missing; refusing to launch a server without its first-boot setup")
    if not raw.startswith(b"#cloud-config"):
        raise Fatal(f"{CLOUD_INIT} does not start with #cloud-config")
    return base64.b64encode(raw).decode(), hashlib.sha256(raw).hexdigest()[:12], len(raw)


# ---------------------------------------------------------------- learning which hours work
def db():
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS attempts(
        id INTEGER PRIMARY KEY, ts_utc TEXT, hour_local INTEGER, name TEXT, result TEXT,
        status INTEGER, code TEXT, message TEXT, latency_ms INTEGER, interval_s REAL)""")
    con.execute("CREATE TABLE IF NOT EXISTS pending(id INTEGER PRIMARY KEY CHECK (id=1), name TEXT, token TEXT, ts_utc TEXT)")
    cols = [r[1] for r in con.execute("PRAGMA table_info(pending)")]
    if "request" not in cols:
        con.execute("ALTER TABLE pending ADD COLUMN request TEXT")
    con.commit()
    return con


TOKEN_TTL_S = 23 * 3600   # Oracle keeps a retry token for 24 h; after that a retry is a NEW request


def load_pending(con):
    """The unresolved launch, if any: (name, token). Its request and first-attempt time stay in the db."""
    row = con.execute("SELECT name, token FROM pending WHERE id=1").fetchone()
    return (row[0], row[1]) if row else None


def pending_reusable(con, request):
    """A saved token may only be re-sent for the SAME full request (incl. image, subnet, keys, setup)
    and while Oracle still remembers it (24 h from the FIRST attempt; we stop at 23 h)."""
    row = con.execute("SELECT ts_utc, request FROM pending WHERE id=1").fetchone()
    if not row:
        return False, "none"
    ts, req = row
    age = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(ts)).total_seconds() if ts else 1e9
    if age > TOKEN_TTL_S:
        return False, "older than 23 h"
    if req != request:
        return False, "request changed"
    return True, "ok"


def save_pending(con, p, request=None):
    """A launch whose outcome is unknown survives restarts, so the retry reuses the SAME token.
    The first save time is kept, so the 24 h token lifetime is measured from the first attempt."""
    if p:
        row = con.execute("SELECT token, ts_utc FROM pending WHERE id=1").fetchone()
        ts = row[1] if row and row[0] == p[1] else dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        con.execute("INSERT OR REPLACE INTO pending(id,name,token,ts_utc,request) VALUES(1,?,?,?,?)",
                    (p[0], p[1], ts, request))
    else:
        con.execute("DELETE FROM pending WHERE id=1")
    con.commit()


def record(con, name, result, status=None, code=None, message=None, latency_ms=None, interval_s=None):
    now = dt.datetime.now(dt.timezone.utc)
    con.execute("INSERT INTO attempts(ts_utc,hour_local,name,result,status,code,message,latency_ms,interval_s)"
                " VALUES(?,?,?,?,?,?,?,?,?)",
                (now.isoformat(timespec="seconds"), now.astimezone().hour, name, result, status, code,
                 (message or "")[:300], latency_ms, interval_s))
    con.commit()


def capacity_streak(con):
    n = 0
    for (r,) in con.execute("SELECT result FROM attempts ORDER BY id DESC LIMIT 5000"):
        if r in ("throttled", "network", "transient"):
            continue
        if r != "capacity":
            break
        n += 1
    return n


def hour_score(con, hour):
    row = con.execute("SELECT COUNT(*), SUM(CASE WHEN result='success' THEN 1 ELSE 0 END)"
                      " FROM attempts WHERE hour_local=? AND result NOT IN ('network','throttled','transient')",
                      (hour,)).fetchone()
    return row[0] or 0, row[1] or 0


def next_interval(con):
    hour = dt.datetime.now().astimezone().hour
    tries, good = hour_score(con, hour)
    if good > 0:
        base, why = max(MIN_INTERVAL + 2, 40 - 2 * min(good, 3)), f"good hour {hour:02d} ({good} wins / {tries})"
    else:
        base, why = BASE_INTERVAL, f"base (capacity streak {capacity_streak(con)})"
    return max(LAUNCH_FLOOR, base * random.uniform(0.9, 1.15)), why


def stats_text(con):
    total = con.execute("SELECT COUNT(*) FROM attempts").fetchone()[0]
    by = con.execute("SELECT result, COUNT(*) FROM attempts GROUP BY result ORDER BY 2 DESC").fetchall()
    first = con.execute("SELECT MIN(ts_utc) FROM attempts").fetchone()[0]
    return f"STATS tries={total} since={first} | {dict(by)} | capacity_streak={capacity_streak(con)}"


# ---------------------------------------------------------------- Oracle
NET_ERRORS = (oci.exceptions.RequestException, oci.exceptions.ConnectTimeout,
              requests.exceptions.RequestException, ConnectionError, TimeoutError)


class Cloud:
    def __init__(self, a):
        cfg = oci.config.from_file(os.path.expanduser("~/.oci/config"), a.profile)
        oci.config.validate_config(cfg)
        kw = dict(timeout=(10, 60))
        self.ten = cfg["tenancy"]
        self.region = cfg["region"]
        self.compute = oci.core.ComputeClient(cfg, **kw)
        self.net = oci.core.VirtualNetworkClient(cfg, **kw)
        self.block = oci.core.BlockstorageClient(cfg, **kw)
        self.ident = oci.identity.IdentityClient(cfg, **kw)
        try:
            home_key = self.ident.get_tenancy(self.ten).data.home_region_key
            regions = {r.key: r.name for r in self.ident.list_regions().data}
            if regions.get(home_key) and regions[home_key] != self.region:
                raise Fatal(f"region {self.region} is not your home region {regions[home_key]}; "
                            "Always Free servers only count in the home region")
        except oci.exceptions.ServiceError as e:
            raise Fatal(f"couldn't confirm the home region ({e.status} {e.code}); refusing to launch. "
                        "The policy needs 'inspect tenancies' (or run from an admin profile once to check)")
        if not regions.get(home_key):
            raise Fatal(f"couldn't map home region key {home_key}; refusing to launch")
        self.ads = [x.name for x in self.ident.list_availability_domains(self.ten).data]
        self.ad = a.ad or self.ads[0]
        self.subnet_id = a.subnet
        self._subnet = self._image = None
        self._looked_up = 0

    def compartments(self):
        """The tenancy plus every active compartment under it. The free allowance is per tenancy,
        so servers and disks in ANY compartment count. Needs 'inspect compartments'."""
        try:
            subs = oci.pagination.list_call_get_all_results(
                self.ident.list_compartments, self.ten, compartment_id_in_subtree=True, access_level="ACCESSIBLE").data
        except oci.exceptions.ServiceError as e:
            if e.status in (401, 403, 404):
                raise Fatal(f"can't list compartments ({e.status} {e.code}); add 'inspect compartments' to the policy")
            raise   # 429 / 5xx: the main loop backs off and retries
        return [self.ten] + [c.id for c in subs if c.lifecycle_state == "ACTIVE"]

    def a1_live(self):
        out = []
        for c in self.compartments():
            xs = oci.pagination.list_call_get_all_results(self.compute.list_instances, c).data
            out += [i for i in xs if i.shape == SHAPE and i.lifecycle_state not in DEAD]
        return out

    def storage_used(self):
        live = []
        for c in self.compartments():
            for ad in self.ads:
                live += oci.pagination.list_call_get_all_results(self.block.list_boot_volumes,
                                                                 availability_domain=ad, compartment_id=c).data
            live += oci.pagination.list_call_get_all_results(self.block.list_volumes, compartment_id=c).data
        return sum(x.size_in_gbs for x in live if x.lifecycle_state not in DEAD)

    def lookup(self, force=False, freeze=False):
        """Subnet + newest Ubuntu 24.04 aarch64 image; refreshed every 6 h, never while a launch is unresolved (freeze)."""
        if not force and self._subnet and (freeze or time.time() - self._looked_up < 6 * 3600):
            return self._subnet, self._image
        if self.subnet_id:
            sub = self.net.get_subnet(self.subnet_id).data
        else:
            subs = oci.pagination.list_call_get_all_results(self.net.list_subnets, self.ten).data
            subs = [s for s in subs if not s.prohibit_public_ip_on_vnic and s.lifecycle_state == "AVAILABLE"]
            if not subs:
                raise Fatal("no subnet that allows public IPs; create a VCN with a public subnet first (or pass --subnet)")
            sub = subs[0]
        if sub.prohibit_public_ip_on_vnic:
            raise Fatal(f"subnet {sub.display_name} does not allow public IPs")
        imgs = self.compute.list_images(self.ten, operating_system="Canonical Ubuntu", operating_system_version="24.04",
                                        shape=SHAPE, lifecycle_state="AVAILABLE",
                                        sort_by="TIMECREATED", sort_order="DESC").data
        imgs = [i for i in imgs if "aarch64" in i.display_name and "Minimal" not in i.display_name] or imgs
        if not imgs:
            raise Fatal("no Ubuntu 24.04 aarch64 image found")
        self._subnet, self._image, self._looked_up = sub, imgs[0], time.time()
        return sub, imgs[0]

    def launch(self, a, name, subnet, image, keys, token, ud):
        d = oci.core.models.LaunchInstanceDetails(
            availability_domain=self.ad, compartment_id=self.ten, display_name=name, shape=SHAPE,
            shape_config=oci.core.models.LaunchInstanceShapeConfigDetails(ocpus=a.ocpus, memory_in_gbs=a.memory),
            source_details=oci.core.models.InstanceSourceViaImageDetails(image_id=image.id,
                                                                        boot_volume_size_in_gbs=BOOT_GB),
            create_vnic_details=oci.core.models.CreateVnicDetails(subnet_id=subnet.id, assign_public_ip=True,
                                                                  display_name=f"{name}-vnic"),
            metadata={"ssh_authorized_keys": keys, "user_data": ud},
            instance_options=oci.core.models.InstanceOptions(are_legacy_imds_endpoints_disabled=True),  # IMDS v1 off
        )
        # No SDK auto-retry: a silently re-sent launch could double-create. We retry ourselves with the same token.
        return self.compute.launch_instance(d, opc_retry_token=token, retry_strategy=oci.retry.NoneRetryStrategy()).data

    def wait_running(self, inst_id):
        deadline, state = time.time() + RUN_WAIT_S, "?"
        while time.time() < deadline:
            try:
                state = self.compute.get_instance(inst_id).data.lifecycle_state
                if state == "RUNNING":
                    for va in self.compute.list_vnic_attachments(self.ten, instance_id=inst_id).data:
                        if va.lifecycle_state == "ATTACHED":
                            return state, self.net.get_vnic(va.vnic_id).data.public_ip
                    return state, None
                if state in DEAD:
                    return state, None
            except oci.exceptions.ServiceError as e:
                log(f"wait_running: {e.status} {e.code} (retrying)")
            except NET_ERRORS as e:
                log(f"wait_running: network {type(e).__name__} (retrying)")
            time.sleep(RUN_POLL_S)
        return state, None


# ---------------------------------------------------------------- decision
def plan(cloud, a):
    a1 = cloud.a1_live()
    ocpu = sum(float(i.shape_config.ocpus) for i in a1)
    mem = sum(float(i.shape_config.memory_in_gbs) for i in a1)
    used = cloud.storage_used()
    info = dict(a1=[(i.display_name, i.lifecycle_state, i.shape_config.ocpus, i.shape_config.memory_in_gbs) for i in a1],
                ocpu=ocpu, mem=mem, storage_used=used)
    if ocpu > CAP_OCPU or mem > CAP_MEM:
        raise Fatal(f"Arm usage {ocpu} OCPU / {mem} GB is ALREADY over the free {CAP_OCPU}/{CAP_MEM}")
    running = [i for i in a1 if i.lifecycle_state == "RUNNING"]
    starting = [i for i in a1 if i.lifecycle_state in ("PROVISIONING", "STARTING", "CREATING_IMAGE", "MOVING")]
    if len(running) >= a.count:
        return "goal", info
    if starting:
        return "wait", info       # a server is still coming up: don't launch more, check again soon
    if ocpu + a.ocpus > CAP_OCPU or mem + a.memory > CAP_MEM:
        stopped = [i.display_name for i in a1 if i.lifecycle_state not in ("RUNNING",)]
        raise Fatal(f"one more {a.ocpus}/{a.memory} server would go over the free cap ({ocpu}/{mem} used)"
                    + (f"; these Arm servers aren't running: {stopped} (start or delete them)" if stopped else ""))
    if used + BOOT_GB > STORAGE_CAP_GB:
        raise Fatal(f"storage {used} GB + {BOOT_GB} GB would go over the free {STORAGE_CAP_GB} GB")
    taken = {i.display_name for i in a1}
    names = [f"{a.name_prefix}-{n}" for n in range(1, a.count + 1)]
    info["name"] = next((n for n in names if n not in taken), f"{a.name_prefix}-{uuid.uuid4().hex[:4]}")
    info["after"] = (ocpu + a.ocpus, mem + a.memory, used + BOOT_GB)
    return "launch", info


def dry_run(a):
    cloud = Cloud(a)
    log(f"DRY RUN region={cloud.region} ad={cloud.ad}")
    action, info = plan(cloud, a)
    sub, img = cloud.lookup(force=True)
    keys = ssh_keys(a.ssh_key)
    _, ud_sha, ud_len = user_data()
    log(f"first-boot setup: cloud-init.yaml sha256 {ud_sha}, {ud_len} bytes")
    log(f"Arm now: {info['a1']} -> {info['ocpu']} OCPU / {info['mem']} GB of {CAP_OCPU}/{CAP_MEM}")
    log(f"storage: {info['storage_used']} GB of {STORAGE_CAP_GB}")
    log(f"subnet: {sub.display_name} {sub.cidr_block} | image: {img.display_name} | ssh keys: {len(keys.splitlines())}")
    if action == "goal":
        log("decision: GOAL ALREADY REACHED -> would exit 0, launch nothing")
    elif action == "wait":
        log("decision: a server is still starting -> would wait and re-check, launch nothing")
    else:
        o, m, s = info["after"]
        log(f"decision: WOULD LAUNCH {info['name']} ({a.ocpus} OCPU / {a.memory} GB, {BOOT_GB} GB boot) "
            f"-> after: {o}/{CAP_OCPU} OCPU, {m}/{CAP_MEM} GB, {s}/{STORAGE_CAP_GB} GB")
    log(f"webhook: {'set' if webhook_url() else 'not set'}")
    log("DRY RUN done, nothing launched")


def single_instance():
    """Two grabbers on one machine would both count the same free room and both launch."""
    f = open(os.path.join(HERE, ".grabber.lock"), "w")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        raise Fatal("another grabber is already running from this folder")
    return f


def main_loop(a):
    lock = single_instance()  # noqa: F841 (held for the life of the process)
    con, cloud = db(), Cloud(a)
    keys = ssh_keys(a.ssh_key)
    ud, ud_sha, _ = user_data()
    keys_sha = hashlib.sha256(keys.encode()).hexdigest()[:16]

    def request_id(subnet, image):
        return json.dumps([cloud.ten, cloud.region, cloud.ad, SHAPE, a.ocpus, a.memory, BOOT_GB, a.name_prefix,
                           ud_sha, keys_sha, subnet.id, image.id])
    log(f"started region={cloud.region} ad={cloud.ad} goal={a.count}x {a.ocpus}/{a.memory} setup#{ud_sha}")
    log(stats_text(con))
    backoff429, pending, last_stats = 0, load_pending(con), time.time()
    if pending:
        log(f"found an unconfirmed launch of {pending[0]} from a previous run; will re-check before retrying")
    last_plan, last_plan_t, need_recount = None, 0.0, True
    while True:
        sleep_for, name, t0 = None, "-", None
        recount = True   # always re-count right before a launch: something else may have created servers
        need_recount = True
        try:
            if recount:
                action, info = plan(cloud, a)
                last_plan, last_plan_t = (action, info), time.time()
            else:
                action, info = last_plan   # a capacity miss creates nothing, so the counts still hold
            if action == "wait":
                log(f"a server is still starting: {info['a1']} -> checking again in 60s")
                sleep_for = 60
                continue
            if action == "goal":
                msg = f"GOAL REACHED: {info['a1']} ({info['ocpu']} OCPU / {info['mem']} GB)."
                log(msg); notify(f"oracle-arm-grabber: {msg}")
                return EXIT_GOAL
            name = info["name"]
            subnet, image = cloud.lookup(freeze=bool(pending))
            request = request_id(subnet, image)
            if pending and any(x[0] == pending[0] for x in info["a1"]):
                log(f"earlier launch of {pending[0]} did land; plan() already counted it")
                pending = None   # a timed-out launch did land
                save_pending(con, None)
            if pending:
                ok, why = pending_reusable(con, request)
                if not ok and not a.clear_pending:
                    # One re-count is not proof the old attempt created nothing (it may still appear).
                    # Its token can't be re-sent safely any more, so stop and let a human reconcile.
                    msg = (f"unresolved launch of {pending[0]} can't be retried safely ({why}) and it isn't visible yet. "
                           "Check the Oracle console (all compartments). If no such server exists, rerun with --clear-pending.")
                    notify(f"oracle-arm-grabber: STOPPED: {msg}")
                    raise Fatal(msg)
                if not ok:
                    log(f"--clear-pending: forgetting the unresolved launch of {pending[0]} ({why}) as you checked the console")
                    pending = None
                    save_pending(con, None)
            if pending:
                name, token = pending   # retry the unresolved launch: same name, same token, same request
            else:
                token = uuid.uuid4().hex
            pending = (name, token)
            save_pending(con, pending, request)   # written BEFORE the call: a crash mid-launch keeps the token
            t0 = time.time()
            try:
                inst = cloud.launch(a, name, subnet, image, keys, token, ud)
            except NET_ERRORS as e:
                lat = int((time.time() - t0) * 1000)
                # unknown outcome: pending stays saved, so the retry re-sends the SAME token
                record(con, name, "network", None, type(e).__name__, str(e), lat)
                log(f"{name}: network/timeout after {lat}ms -> re-count and retry")
                sleep_for = MIN_INTERVAL
                continue
            lat = int((time.time() - t0) * 1000)
            pending = None; save_pending(con, None)
            record(con, name, "success", 200, "OK", inst.id, lat)
            backoff429 = 0
            log(f"LAUNCHED {name} ({inst.lifecycle_state})"); notify(f"oracle-arm-grabber: launched {name}")
            state, ip = cloud.wait_running(inst.id)
            if state == "RUNNING":
                msg = f"{name} RUNNING at {ip or 'IP pending'}. First-boot hardening takes ~5-15 min. ssh ubuntu@{ip}"
                log(msg); notify(f"oracle-arm-grabber: {msg}")
            else:
                log(f"{name} ended {state} after launch; will keep trying")
            sleep_for = 5
        except oci.exceptions.ServiceError as e:
            lat = int((time.time() - t0) * 1000) if t0 else None
            m = e.message or ""
            definite = (e.status == 500 and "capacity" in m.lower()) or e.status == 429 or 400 <= e.status < 500
            if t0 is not None and definite:   # Oracle clearly refused the launch, so nothing was created
                pending = None; save_pending(con, None)
            if e.status == 500 and "capacity" in m.lower():
                record(con, name, "capacity", e.status, e.code, m, lat)
                backoff429 = max(0, backoff429 - 1)
                need_recount = False
                log(f"{name}: Out of host capacity")
            elif e.status == 429:
                backoff429 += 1
                sleep_for = min(BACKOFF_429_MAX, 60 * 2 ** backoff429) * random.uniform(0.9, 1.1)
                record(con, name, "throttled", e.status, e.code, m, lat, sleep_for)
                log(f"{name}: 429 -> backing off {sleep_for:.0f}s")
            elif e.status >= 500 or e.status == -1:
                record(con, name, "transient", e.status, e.code, m, lat)
                log(f"{name}: transient {e.status} {e.code} -> retry")
                sleep_for = 90
            else:
                record(con, name, "fatal", e.status, e.code, m, lat)
                msg = f"FATAL {e.status} {e.code}: {m[:300]}"
                log(msg + " -> stopping"); notify(f"oracle-arm-grabber stopped: {msg}")
                return EXIT_FATAL
        except NET_ERRORS as e:
            log(f"network error during checks ({type(e).__name__}) -> retry")
            sleep_for = 60
        except Fatal as e:
            record(con, name, "fatal", None, "Fatal", str(e))
            log(f"FATAL: {e} -> stopping"); notify(f"oracle-arm-grabber stopped: {e}")
            return EXIT_FATAL
        finally:
            if time.time() - last_stats >= 3600:
                log(stats_text(con)); last_stats = time.time()
            if sleep_for is None:
                sleep_for, why = next_interval(con)
                log(f"next try in {sleep_for:.0f}s ({why})")
            time.sleep(sleep_for)


if __name__ == "__main__":
    a = args()
    if a.stats:
        print(stats_text(db())); sys.exit(0)
    try:
        if a.dry_run:
            dry_run(a); sys.exit(0)
        sys.exit(main_loop(a))
    except Fatal as e:
        log(f"FATAL: {e}"); notify(f"oracle-arm-grabber stopped: {e}")
        sys.exit(EXIT_FATAL)
