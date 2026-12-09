# Oracle Cloud: everything you get free

[← back to the main list](../README.md)

Oracle has the biggest always-free tier of any big cloud. You get two small VMs, an Arm server, 200 GB of disk, a load balancer, two databases, 10 TB of outbound traffic a month and a long tail of extras. The catch is all in the details, so they're all below.

**Checked:** 9 Dec 2026 against Oracle's [Always Free Resources docs](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm) and [price list](https://www.oracle.com/cloud/compute/pricing/).

> **Heads up:** the Arm allowance is **2 OCPUs and 12 GB of RAM** (1,500 OCPU hours and 9,000 GB hours a month). Most guides still say 4 cores and 24 GB. That's out of date.

## Sign-up

| What | Details |
|:--|:--|
| Free trial | US$300 credit for 30 days (select countries) |
| After the trial | Always Free resources keep running, no time limit |
| Card | 💳 Needed. No prepaid or virtual cards |
| Accounts | One free account per person |

## Servers

| What | Free amount | Notes |
|:--|:--|:--|
| AMD micro VM (`VM.Standard.E2.1.Micro`) | **2 instances** | 1/8 OCPU (can burst), 1 GB RAM, 1 public IP, up to 50 Mbps to the internet |
| Arm VM (`VM.Standard.A1.Flex`) | **2 OCPUs + 12 GB RAM total** | One server with all of it, or two with 1 OCPU each. Bandwidth grows with OCPUs |
| Outbound data | **10 TB a month** | |

**How the disk limits the servers:** every server needs a boot disk of at least 47 GB (50 GB default), and all boot disks come out of the 200 GB free block storage. So with default disks you can run, for example, 2 micro VMs plus 1 Arm VM with 2 OCPUs, or 2 Arm VMs with 1 OCPU each and no micro VMs.

## Storage

| What | Free amount | Notes |
|:--|:--|:--|
| Block storage (boot + data disks) | **200 GB total** | Home region only. Outside it you pay normal prices |
| Volume backups | **5** | Boot and data backups combined |
| Object storage (free account) | **20 GB** | Standard, Infrequent Access and Archive combined |
| Object storage (paid / trial account) | **10 GB + 10 GB + 10 GB** | Standard, Infrequent Access and Archive each |
| Object storage API calls | **50,000 a month** | |

## Networking

| What | Free amount | Notes |
|:--|:--|:--|
| Load balancer | **1 flexible, 10 Mbps** | 16 listeners, 16 virtual hostnames, 16 backend sets, 1,024 backend servers (tenancies from 15 Dec 2020) |
| Network load balancer | **1** | 50 listeners, 50 backend sets, 512 servers per set, 1,024 total |
| Virtual cloud networks | **2** | IPv4 and IPv6. Free-tier accounts only |
| Site-to-site VPN | **50 IPSec connections** | |
| Bastion (SSH to private servers) | **Free** | |

## Databases

| What | Free amount | Notes |
|:--|:--|:--|
| Autonomous AI Database | **2 databases** | 1 OCPU and 20 GB each (can't scale), 20 sessions max. Transaction processing, JSON, APEX or Lakehouse |
| MySQL HeatWave | **1 DB system** | Single node, 50 GB storage + 50 GB backups, home region |
| NoSQL Database | **3 tables** | 25 GB per table, 133 million reads and 133 million writes a month |

## Everything else

| What | Free amount |
|:--|:--|
| Email Delivery | 3,000 emails a month |
| Notifications | 1 million HTTPS + 1,000 email notifications a month |
| Monitoring | 500 million ingestion + 1 billion retrieval data points |
| Application Performance Monitoring | 1,000 tracing events + 10 synthetic monitor runs an hour |
| Vault | All software keys, 20 HSM key versions, 150 secrets |
| Certificates | 5 certificate authorities, 150 certificates |
| Connector Hub | 2 connectors |
| Console dashboards | 100 |
| Fleet Application Management | First 25 resources a month |
| Resource Manager (Terraform) | 100 stacks, 2 jobs at once |

## Gotchas

- **Idle servers can get reclaimed.** Oracle can take back an Always Free server if, over 7 days, 95th-percentile CPU is under 20%, network is under 20% and (Arm only) memory is under 20%. A server that sits doing nothing can disappear.
- **Home region only.** Free block storage and the free MySQL system only count in your home region, the one you picked at sign-up.
- **Port 25 is blocked.** You can't send email straight out on port 25 without asking Oracle for an exception. Use the free Email Delivery service instead.
- **Disk decides your server count.** 200 GB of free disk and a 47 GB minimum boot disk means at most 4 servers, fewer if you give any of them a bigger disk.

## Upgrade to Pay As You Go (and lock it down)

Upgrading a free account to Pay As You Go is the move most people miss. Your Always Free stuff stays free. Oracle's docs say it doesn't charge for Always Free resources after you upgrade, only for use above the free limits.

**What you get from upgrading:**

- **Better odds of getting the Arm server.** Oracle's docs point to upgrading when you hit "out of host capacity", because paid accounts get access to more compute.
- **Your account won't be treated as abandoned.** Oracle's FAQ says free accounts left idle for 30+ days can be suspended or terminated.
- **Real support.** Pay As You Go accounts can open support tickets. Free-only accounts get the forums.

**The catch:** a paid account *can* bill you. So lock it down the same day.

### 1. Cap it with a quota

Governance & Administration → Quota Policies → create one at the root. This blocks you, a script or a leaked key from creating Arm/AMD servers or disks beyond the free shapes. It doesn't cover everything (see below), so it isn't a promise of a $0 bill. Swap in your home region:

```text
zero compute-core quotas in tenancy
zero compute-memory quotas in tenancy
zero block-storage quotas in tenancy
set compute-core quota standard-a1-core-count to 2 in tenancy where request.region = <your-home-region>
set compute-core quota standard-a1-core-regional-count to 2 in tenancy where request.region = <your-home-region>
set compute-memory quota standard-a1-memory-count to 12 in tenancy where request.region = <your-home-region>
set compute-memory quota standard-a1-memory-regional-count to 12 in tenancy where request.region = <your-home-region>
set compute-core quota standard-e2-micro-core-count to 2 in tenancy where request.region = <your-home-region>
set block-storage quota total-storage-gb to 200 in tenancy where request.region = <your-home-region>
set block-storage quota volume-count to 4 in tenancy where request.region = <your-home-region>
```

This caps servers at the free shapes (2 Arm OCPUs / 12 GB, 2 AMD micros) in your home region. Two limits to know: it covers servers and disks only (databases, load balancers and storage buckets aren't capped by these lines), and Oracle applies the disk lines per availability domain, so in a region with three domains the line above allows up to 200 GB in *each*. If your region has more than one domain, add `request.ad` conditions so the domains you use add up to 200 GB at most (e.g. 200 in the one you use, 0 in the rest; [quota syntax](https://docs.oracle.com/en-us/iaas/Content/Quotas/Concepts/quota_policy_syntax.htm)), then check the result with `oci limits quota list`. The budget alarm below only warns you; it doesn't stop spending.

### 2. Add a $1 budget alarm

Billing & Cost Management → Budgets → monthly budget of **1** on the root compartment, with an alert rule that emails you on the first cent of actual spend. It's an alarm, not a cap: it won't stop anything. Oracle checks budgets once every 24 hours, so you hear about a charge within a day, not instantly. The quota doesn't cover databases or load balancers, so this is your net for those.

### 3. Check it's really locked

From Cloud Shell (the `>_` icon in the console):

```bash
T=$OCI_TENANCY   # Cloud Shell sets this. Elsewhere: your tenancy OCID from Profile → Tenancy
oci limits quota list --compartment-id "$T" --all --query 'data[].name'
oci budgets budget budget list --compartment-id "$T" --all --query 'data[].{name:"display-name",amount:amount}'
```

You should see your quota policy and a budget with amount 1. Then try to create something outside the free shapes. It should fail with a quota error.

### 4. Grab the Arm server

Getting the free Arm server usually means fighting "Out of host capacity". [**oracle-arm-grabber**](../tools/oracle-arm-grabber/) keeps trying for you, re-counts your Arm servers and disks before every launch so it won't launch past the free limits it can see, and hardens each server on first boot. Use it together with the quota and budget above.

## When you go past free

Arm is billed by the hour once you use more than the free allowance. Monthly prices (744 hours, server only, disk extra):

| Shape | Monthly |
|:--|--:|
| Arm, 1 OCPU / 6 GB | $14.14 |
| Arm, 2 OCPU / 12 GB | $28.27 |
| AMD E5, 1 OCPU (2 vCPU) / 4 GB | $28.27 |
| AMD E5, 1 OCPU (2 vCPU) / 8 GB | $34.22 |

Rates: Arm $0.01 per OCPU-hour + $0.0015 per GB-hour. AMD E5 $0.03 per OCPU-hour + $0.002 per GB-hour.

---

<sub>Data: [`data/vps/oracle-cloud.json`](../data/vps/oracle-cloud.json). Something changed? [Open an issue](https://github.com/beartester34/free-cloud-tracker/issues/new).</sub>
