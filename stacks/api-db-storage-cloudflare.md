# API + database + file storage, all on Cloudflare

[← all $0 stacks](README.md)

**Good for:** APIs, webhooks, small CRUD apps, file uploads.

| Part | Provider | Free amount | Watch out for | Card |
|:--|:--|:--|:--|:--:|
| API / backend code | **[Cloudflare Workers](https://developers.cloudflare.com/workers/platform/pricing/)** | 100,000 requests per day, 10 ms CPU per request | Free plan also includes limited KV, Pages Functions and Hyperdrive use | ✅ No |
| SQL database | **[Cloudflare D1](https://developers.cloudflare.com/d1/platform/pricing/)** | Workers Free: 5 million rows read/day, 100,000 rows written/day, 5 GB total storage, 10 databases | Daily read/write caps and total storage cap apply | ✅ No |
| File storage | **[Cloudflare R2](https://developers.cloudflare.com/r2/pricing/)** | Monthly free tier: 10 GB-month storage, 1 million Class A requests, 10 million Class B requests, free egress | Free tier is for Standard storage only, not Infrequent Access | ✅ No |

**Card needed:** none of these say so.

**What runs out first:** check the *Watch out for* column; the tightest daily or monthly cap sets your ceiling.

<sub>Built from [`data/free/free-tiers.json`](../data/free/free-tiers.json) on 2026-12-09.</sub>
