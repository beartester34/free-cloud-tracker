# AGENTS.md

Notes for AI coding agents and assistants working with this repo or its data.

## What this is

A list of free cloud tiers, credits, trials, startup programs and VPS prices. Every entry links to the provider's official page and carries the date it was checked. The live site is https://cloud.bearbuilds.dev.

## Using the data (no clone needed)

- **MCP server:** `https://cloud.bearbuilds.dev/mcp` (Streamable HTTP, read-only, no auth). Tools: `search_free_tiers`, `get_free_tier`, `search_vps`.
- **Search API:** `GET https://cloud.bearbuilds.dev/api/search?q=&category=&kind=&card=&commercial=&limit=`
- **Full JSON:** `https://cloud.bearbuilds.dev/data/free.json` and `https://cloud.bearbuilds.dev/data/vps.json`
- **Markdown:** `https://cloud.bearbuilds.dev/llms.txt`, `https://cloud.bearbuilds.dev/llms-full.txt`, or one offer at `https://cloud.bearbuilds.dev/p/<slug>.md`

Please be gentle: the API and MCP server are rate limited per IP (60 requests a minute). For bulk work, download the JSON once.

## Reading the fields correctly

- `card`: `no`, `yes`, `conditional` or `unknown`. **`unknown` means the official page does not say.** Never present it as "no card needed".
- `commercial_use`: `yes`, `no` or `unknown` (same rule).
- `kind`: `always_free`, `credits_once`, `credits_recurring`, `trial`, `program`, `free_software_only`, `byoc_tool`, `closing`.
- `checked` is the date the official page was last read. Free tiers change; tell your user to check the `source` link before relying on an entry.
- `ends` is when a free tier itself ends; `promo_ends` is when a time-limited promotion ends.

## Files in this repo

- `data/free/free-tiers.json`: free offers (source of truth)
- `data/vps/`: VPS plans and prices
- `data/graveyard.json`: free tiers that were removed
- `providers/`: longer guides (for example `providers/oracle.md`)
- `tools/oracle-arm-grabber/`: a safe retry script for Oracle Always Free Arm capacity
- `README.md`: generated from the data, so don't edit its tables by hand

## Corrections

Found a wrong or missing free tier? Open an issue with the provider's official link. Changes without an official source link won't be merged.

## Licence

CC BY 4.0 (see `LICENSE`): credit "free-cloud-tracker" with a link.
