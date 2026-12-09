# AI app with search over your own data

[← all $0 stacks](README.md)

**Good for:** Chatbots, RAG prototypes, AI features in a side project.

| Part | Provider | Free amount | Watch out for | Card |
|:--|:--|:--|:--|:--:|
| LLM API | **[Google Gemini API](https://ai.google.dev/gemini-api/docs/pricing)** | Free input/output tokens on certain models; Google AI Studio access. Some models have free daily usage caps | Model access and usage are limited; free-tier content may help improve Google products | ✅ No |
| Edge inference | **[Cloudflare Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/)** | 10,000 Neurons per day free; resets daily at 00:00 UTC | Over 10,000 Neurons per day needs Workers Paid | ✅ No |
| Vector database | **[Qdrant Cloud](https://qdrant.tech/pricing/)** | Free forever: single-node cluster, 0.5 vCPU, 1GB RAM, 4GB disk; free inference on Qdrant-hosted models | Single-node only, 1GB RAM and 4GB disk; meant for testing and prototypes | ✅ No |
| API hosting | **[Cloudflare Workers](https://developers.cloudflare.com/workers/platform/pricing/)** | 100,000 requests per day, 10 ms CPU per request | Free plan also includes limited KV, Pages Functions and Hyperdrive use | ✅ No |

**Card needed:** none of these say so.

**What runs out first:** check the *Watch out for* column; the tightest daily or monthly cap sets your ceiling.

<sub>Built from [`data/free/free-tiers.json`](../data/free/free-tiers.json) on 2026-12-09.</sub>
