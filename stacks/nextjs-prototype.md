# Next.js personal prototype

[← all $0 stacks](README.md)

**Good for:** A product with sign-up, a Postgres database and emails. Personal and demo projects: Vercel Hobby is for non-commercial use, so move hosting to a paid or commercial-friendly plan before commercial use.

| Part | Provider | Free amount | Watch out for | Card | Commercial use |
|:--|:--|:--|:--|:--:|:--:|
| Hosting | **[Vercel](https://vercel.com/pricing)** | Hobby: $0/month; 1M CDN requests, 100 GB data transfer, 1M function invocations, 4 CPU hours and 360 GB-hours memory per month. | Hobby usage is capped; additional usage cannot be purchased. Includes 1 developer seat. Hobby is for personal, non-commercial use only (Vercel terms). | — not stated | ❌ Personal only |
| Postgres | **[Neon](https://neon.com/pricing)** | 100 projects; each gets 100 CU-hours/month, 1 GB Postgres storage and 5 GB egress/month; total Postgres storage capped at 20 GB. | Compute scales to zero after 5 idle minutes; monthly compute or egress exhaustion suspends that project's compute until next period. | ✅ No | — not stated |
| Auth | **[Clerk](https://clerk.com/pricing)** | Hobby: 50,000 monthly retained users and 100 monthly retained organizations per app; unlimited apps; up to 3 dashboard seats. | 20 members per organization; fixed 7-day sessions; exceeding MRU/MRO caps requires paid upgrades after a one-month grace period. | ✅ No | — not stated |
| Email | **[Resend](https://resend.com/pricing)** | 3,000 transactional emails/month, max 100/day; 1,000 marketing contacts; 10,000 automation runs/month; 3 inboxes; 5 AI credits/month. | Inbound and inbox emails share the transactional quota; broadcasts only to existing contacts; no automation overage on Free. | ✅ No | — not stated |

**Card:** — not stated: Vercel · ✅ No: Neon, Clerk, Resend.

**Personal use only:** Vercel. Don't run a business on this stack without moving those parts to a plan that allows commercial use.

**When you outgrow it:** each provider's own page (linked) says what happens past the free limit: some stop the service, some start billing. Check that before you put real users on it.

**What runs out first:** check the *Watch out for* column; the tightest daily or monthly cap sets your ceiling.

<sub>Built from [`data/free/free-tiers.json`](../data/free/free-tiers.json) on 2026-12-09.</sub>
