# An always-on Linux server you control

[← all $0 stacks](README.md)

**Good for:** Bots, cron jobs, self-hosted apps, anything that needs a real VM.

| Part | Provider | Free amount | Watch out for | Card | Commercial use |
|:--|:--|:--|:--|:--:|:--:|
| Server | **[Oracle Cloud](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm)** | 2 AMD micro VMs (1 GB each); Arm: 1,500 OCPU-hours and 9,000 GB-hours/month (2 OCPUs/12 GB); 200 GB combined boot/block storage. | Compute and block storage must be in the home region; capacity may be unavailable; idle compute instances may be reclaimed. | — not stated | — not stated |
| Uptime alerts | **[UptimeRobot](https://uptimerobot.com/pricing/)** | 50 monitors with 5-minute checks; HTTP, port, ping and keyword monitoring; 1 basic status page; 3-month data retention. | Only 5 integrations; no notify or login seats; monthly email reports only for the first 3 months. | ✅ No | ✅ Yes |
| Metrics and logs | **[Grafana Cloud](https://grafana.com/pricing/)** | Monthly: 10k active metric series; 50 GB each of logs, traces and profiles ingested; 500 virtual user hours; 3 active visualization users. | Free plan has usage limits and 14-day telemetry retention; pay-as-you-go overages require Pro, starting at $19/month plus usage. | ✅ No | ✅ Yes |

**Card needed:** none of these say a card is required (not stated by: Oracle Cloud).

**When you outgrow it:** each provider's own page (linked) says what happens past the free limit: some stop the service, some start billing. Check that before you put real users on it.

**What runs out first:** check the *Watch out for* column; the tightest daily or monthly cap sets your ceiling.

<sub>Built from [`data/free/free-tiers.json`](../data/free/free-tiers.json) on 2026-12-09.</sub>
