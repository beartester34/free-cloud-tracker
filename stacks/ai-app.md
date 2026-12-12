# AI app with search over your own data

[← all $0 stacks](README.md)

**Good for:** Chatbots, RAG prototypes, AI features in a side project.

| Part | Provider | Free amount | Watch out for | Card | Commercial use |
|:--|:--|:--|:--|:--:|:--:|
| LLM API | **[Google Gemini API](https://ai.google.dev/gemini-api/docs/pricing)** | Free input/output tokens on select models; AI Studio free in available regions; Gemini 2.5 Flash-Lite Search grounding up to 500 requests/day. | Limited model access; free-tier content used to improve Google products; Search grounding allowance shared with Flash. | — not stated | — not stated |
| Edge inference | **[Cloudflare Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/)** | 10,000 Neurons per day free on Workers Free and Paid; limits reset daily at 00:00 UTC. | Above 10,000 Neurons/day requires Workers Paid; some models require a paid billing method. | ⚠️ Sometimes | — not stated |
| Vector database | **[Qdrant Cloud](https://qdrant.tech/pricing/)** | 1 single-node cluster with 0.5 vCPU, 1 GB RAM and 4 GB disk; free Cloud Inference on all Qdrant-hosted models. | For testing and prototypes; single-node cluster without high availability; upgrade for larger resources. | ✅ No | — not stated |
| API hosting | **[Cloudflare Workers](https://developers.cloudflare.com/workers/platform/pricing/)** | 100,000 requests/day; 10 ms CPU time/invocation; no duration charge. | Free Workers requests are shared with Workflows; Pages Functions are billed as Workers. | ✅ No | — not stated |

**Card:** — not stated: Google Gemini API · ⚠️ Sometimes: Cloudflare Workers AI · ✅ No: Qdrant Cloud, Cloudflare Workers.

**When you outgrow it:** each provider's own page (linked) says what happens past the free limit: some stop the service, some start billing. Check that before you put real users on it.

**What runs out first:** check the *Watch out for* column; the tightest daily or monthly cap sets your ceiling.

<sub>Built from [`data/free/free-tiers.json`](../data/free/free-tiers.json) on 2026-12-12.</sub>
