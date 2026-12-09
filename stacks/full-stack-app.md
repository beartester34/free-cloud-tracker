# Full-stack web app with logins and email

[← all $0 stacks](README.md)

**Good for:** SaaS side projects, internal tools, MVPs.

| Part | Provider | Free amount | Watch out for | Card | Commercial use |
|:--|:--|:--|:--|:--:|:--:|
| Frontend hosting | **[Netlify](https://www.netlify.com/pricing/)** | 300 usage credits per month; unlimited deploy previews; global CDN; 1 free member. | Hard monthly credit limit; reaching it pauses all projects on the account until the next billing cycle or upgrade. | — not stated | — not stated |
| Database + auth | **[Supabase](https://supabase.com/pricing)** | 2 active projects; 500 MB database per project; 50,000 MAUs; unlimited API requests; 5 GB egress; 5 GB cached egress; 1 GB file storage. | Free projects pause after 1 week of inactivity; automatic backups are not included. | — not stated | — not stated |
| Transactional email | **[Resend](https://resend.com/pricing)** | 3,000 transactional emails/month, max 100/day; 1,000 marketing contacts; 10,000 automation runs/month; 3 inboxes; 5 AI credits/month. | Inbound and inbox emails share the transactional quota; broadcasts only to existing contacts; no automation overage on Free. | ✅ No | — not stated |
| Error tracking | **[Sentry](https://sentry.io/pricing/)** | 5,000 errors, 5M spans, 50 replays, 5 GB logs, 1 GB attachments, 5 GB application metrics, 1 uptime monitor, 1 cron monitor. | One user, 10 custom dashboards; Developer cannot add volume beyond the included allowances. | — not stated | — not stated |

**Card needed:** none of these say a card is required (not stated by: Netlify, Supabase, Sentry).

**When you outgrow it:** each provider's own page (linked) says what happens past the free limit: some stop the service, some start billing. Check that before you put real users on it.

**What runs out first:** check the *Watch out for* column; the tightest daily or monthly cap sets your ceiling.

<sub>Built from [`data/free/free-tiers.json`](../data/free/free-tiers.json) on 2026-12-09.</sub>
