# API + database + file storage, all on Cloudflare

[← all $0 stacks](README.md)

**Good for:** APIs, webhooks, small CRUD apps, file uploads.

| Part | Provider | Free amount | Watch out for | Card | Commercial use |
|:--|:--|:--|:--|:--:|:--:|
| API / backend code | **[Cloudflare Workers](https://developers.cloudflare.com/workers/platform/pricing/)** | 100,000 requests/day; 10 ms CPU time/invocation; no duration charge. | Free Workers requests are shared with Workflows; Pages Functions are billed as Workers. | ✅ No | — not stated |
| SQL database | **[Cloudflare D1](https://developers.cloudflare.com/d1/platform/pricing/)** | Workers Free: 5 million rows read/day, 100,000 rows written/day, 5 GB total storage, 10 databases. | Daily limits reset at 00:00 UTC; hitting them blocks queries. At the storage cap, data must be cleaned up or the plan upgraded. | ✅ No | — not stated |
| File storage | **[Cloudflare R2](https://developers.cloudflare.com/r2/pricing/)** | Monthly: 10 GB-month Standard storage, 1 million Class A requests, 10 million Class B requests; direct R2 egress free. | Free tier applies only to Standard storage; excess usage is billed; connected metered services may charge separately. | — not stated | — not stated |

**Card:** ✅ No: Cloudflare Workers, Cloudflare D1 · — not stated: Cloudflare R2.

**When you outgrow it:** each provider's own page (linked) says what happens past the free limit: some stop the service, some start billing. Check that before you put real users on it.

**What runs out first:** check the *Watch out for* column; the tightest daily or monthly cap sets your ceiling.

<sub>Built from [`data/free/free-tiers.json`](../data/free/free-tiers.json) on 2026-12-11.</sub>
