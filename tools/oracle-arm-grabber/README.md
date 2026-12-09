# oracle-arm-grabber

Oracle's free Arm servers are hard to get. Click "Create" and you'll usually see **Out of host capacity**. This script keeps trying for you, politely, until the servers land. Right before every launch it re-counts your Arm servers and disks and won't launch past the free limits it can see, and it hardens each server on first boot. It's a helper, not a billing cap: set the quotas and budget below too.

[← back to the Oracle page](../../providers/oracle.md)

## What it does

- Tries to launch `VM.Standard.A1.Flex` servers (default: 2 servers × 1 OCPU / 6 GB) until they are all RUNNING, then stops. It waits while a server is still starting, and stops with a message if a stopped server is using your allowance.
- Checks you are in your home region (Always Free only counts there).
- It counts what you already run, across every compartment and availability domain (at start, every 15 minutes, and after anything that could have created a server), and refuses to go past the free Arm allowance (2 OCPU / 12 GB total) or 200 GB of disk.
- Paces itself: about one try every 90–120 seconds. If Oracle answers 429 (too many requests), it backs off exponentially, up to 15 minutes.
- If a launch times out or the script restarts mid-launch, it re-sends with the **same retry token** (saved to disk), so Oracle treats the retry as the same request. The token is only re-sent for the exact same request (same image, subnet, keys, shape and setup) and only within 23 h of the first attempt (Oracle keeps tokens for 24 h). If either changes, the script re-counts every server first: if the old attempt landed it's counted; if it isn't visible, the script STOPS and tells you to check the Oracle console, then rerun with `--clear-pending` once you're sure no such server exists. It narrows the risk of a duplicate; it can't rule out every edge case on Oracle's side.
- Remembers every try in a small SQLite file and tries a bit faster in the hours that worked before.
- Every server boots with [`cloud-init.yaml`](cloud-init.yaml): updates + automatic security updates, UFW firewall, fail2ban, SSH keys only (no passwords, no root login). Old-style instance metadata (IMDS v1) is switched off.
- Optional: pings a Discord webhook when a server lands.

## Before you start

1. **Lock your account first.** Set up the quota cap and $1 budget from the [Oracle page](../../providers/oracle.md#upgrade-to-pay-as-you-go-and-lock-it-down). The quota stops most over-limit creates even if this script (or you) gets something wrong. Note: Oracle's storage quota is per availability domain, so set it in each AD you use and keep the total within 200 GB.
2. **A VCN with a public subnet** in your home region (the console's "VCN wizard" makes one).
3. **A separate API user with only the rights it needs.** Don't use your own admin key. Make a user + group (say `arm-grabbers`), add an API key, and give the group this policy (swap in your region key, e.g. `HYD`, `FRA`, `IAD`):

```text
Allow group arm-grabbers to manage instances in tenancy where all {request.region = '<REGION-KEY>', request.permission = 'INSTANCE_CREATE'}
Allow group arm-grabbers to read instance-family in tenancy where request.region = '<REGION-KEY>'
Allow group arm-grabbers to read app-catalog-listing in tenancy
Allow group arm-grabbers to use vnics in tenancy where request.region = '<REGION-KEY>'
Allow group arm-grabbers to use subnets in tenancy where request.region = '<REGION-KEY>'
Allow group arm-grabbers to inspect volume-family in tenancy where request.region = '<REGION-KEY>'
Allow group arm-grabbers to inspect compartments in tenancy
Allow group arm-grabbers to inspect tenancies in tenancy
```

It can **create** servers and read what it needs to count (including listing compartments, so it sees everything that uses your allowance, and reading the tenancy to confirm your home region; if it can't confirm that, it refuses to launch). It can't stop or delete servers. `use vnics` / `use subnets` are needed to attach the network card, and they also allow some changes to network cards, so delete this user once your servers land. Delete the user once your servers land.

4. Put that user's key in `~/.oci/config` under a profile, e.g. `[GRABBER]`.

## Run it

```bash
python3 -m venv ~/.venvs/oci && ~/.venvs/oci/bin/pip install oci

# check everything first, launches nothing
~/.venvs/oci/bin/python grabber.py --profile GRABBER --ssh-key ~/.ssh/id_ed25519.pub --dry-run

# then for real
~/.venvs/oci/bin/python grabber.py --profile GRABBER --ssh-key ~/.ssh/id_ed25519.pub
```

Options (also settable as env vars):

| Option | Env var | Default |
|:--|:--|:--|
| `--count` | `GRAB_COUNT` | 2 servers |
| `--ocpus` | `GRAB_OCPUS` | 1 per server |
| `--memory` | `GRAB_MEMORY_GB` | 6 GB per server |
| `--profile` | `OCI_PROFILE` | `DEFAULT` |
| `--subnet` | `SUBNET_ID` | first subnet that allows public IPs |
| `--ad` | `AVAILABILITY_DOMAIN` | first one in your region |
| `--ssh-key` | `SSH_PUBLIC_KEY` | `~/.ssh/id_ed25519.pub` |
| | `WEBHOOK_URL` | off (Discord-style webhook) |

Want one big server instead? `--count 1 --ocpus 2 --memory 12`.

`--stats` prints what it has learned so far.

## Leave it running (systemd)

```ini
# ~/.config/systemd/user/oracle-arm-grabber.service
[Unit]
Description=Oracle Always Free Arm grabber

[Service]
WorkingDirectory=%h/oracle-arm-grabber
ExecStart=%h/.venvs/oci/bin/python %h/oracle-arm-grabber/grabber.py --profile GRABBER
Restart=on-failure
RestartPreventExitStatus=0 3

[Install]
WantedBy=default.target
```

```bash
systemctl --user enable --now oracle-arm-grabber
journalctl --user -u oracle-arm-grabber -f
```

Exit code 0 means it got your servers. Exit code 3 means it stopped on purpose: something is over a cap or a permission is missing. Check the log. Either way systemd won't restart it.

## After it lands

- Wait 5–15 minutes for the first-boot hardening, then `ssh ubuntu@<ip>`. Check: `/var/log/arm-firstboot.done` exists only if every hardening check passed; if you see `/var/log/arm-firstboot.FAILED` instead, it lists what failed.
- Delete the grabber's API user and policy.
- Keep the servers doing something. Oracle can reclaim idle Always Free servers (under 20% CPU, network and memory over 7 days).

---

<sub>MIT licensed (see [LICENSE](LICENSE)). Use at your own risk: it creates real cloud resources, so the quota cap above is your safety net.</sub>
