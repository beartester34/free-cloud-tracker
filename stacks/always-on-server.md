# An always-on Linux server you control

[← all $0 stacks](README.md)

**Good for:** Bots, cron jobs, self-hosted apps, anything that needs a real VM.

| Part | Provider | Free amount | Watch out for | Card |
|:--|:--|:--|:--|:--:|
| Server | **[Oracle Cloud](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm)** | Always Free: 2 AMD micro VMs (1 GB each); Arm A1: up to 2 OCPUs/12 GB total; 200 GB block; US$300 for 30 days | Arm: 1,500 OCPU hours a month (2 OCPUs), not 4 OCPU / 24 GB. Idle instances can be reclaimed | 💳 Yes |
| Uptime alerts | **[UptimeRobot](https://uptimerobot.com/pricing/)** | Free: 50 monitors, 5-minute checks, HTTP/port/ping and keywords, basic status pages; no card needed | 5 integrations only; no API, UDP, DNS, SSL/domain-expiration or location-specific monitoring | ✅ No |
| Metrics and logs | **[Grafana Cloud](https://grafana.com/pricing/)** | Free tier includes 10k active metric series/month, 50 GB logs/month, 500 virtual user hours/month | Limits vary by service; extra usage may be pay-as-you-go | ✅ No |

**Card needed:** Oracle Cloud.

**What runs out first:** check the *Watch out for* column; the tightest daily or monthly cap sets your ceiling.

<sub>Built from [`data/free/free-tiers.json`](../data/free/free-tiers.json) on 2026-12-09.</sub>
