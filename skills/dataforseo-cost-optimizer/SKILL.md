---
name: dataforseo-cost-optimizer
description: Spend as little as possible on DataForSEO while getting the same data. Use before ANY DataForSEO API or MCP call (keyword research, search volume, SERP or rank checks, backlinks, on-page, AI visibility / LLM endpoints), when planning or scheduling DataForSEO jobs, and when asked why credits ran out, what a job will cost, or how to lower the bill.
---

# DataForSEO cost optimizer

Every paid call should be the cheapest one that answers the question, and nothing should be bought twice.
Most waste comes from the shape of requests (tiny batches, deep SERPs, repeats), not from how much research gets done.

## Before every paid call

1. Is it already on disk? Look in `.dataforseo-cache/` and earlier outputs. Live results cannot be downloaded again for free, so save every response the moment it arrives.
2. Is a free source enough? Google Search Console gives your own site's queries and positions at no cost. Do not buy them.
3. Can it wait and join other work? Collect everything you need first, then send one batch per endpoint, location and language.
4. Estimate the cost: endpoint, number of requests, parameters. See `references/pricing.md`.
5. Over the budget the user set (default: ask above $0.50 for one job), show the estimate and wait.

## Rules by task

**Search volume, CPC, competition**
- Google Ads endpoints charge per request: 1 keyword costs the same as 1,000. Never call them in a loop or in groups of 10.
- Below about 650 keywords, `dataforseo_labs/google/keyword_overview/live` is cheaper than Google Ads search volume live ($0.012 + $0.00012 per keyword against $0.09), and below about 400 it also beats the queued task ($0.06). It also returns intent and difficulty. It reads DataForSEO's database, so fall back to Google Ads only for the keywords it did not return, or when you need fresh Google Ads figures.
- For large batches that can wait, use `search_volume/task_post` ($0.06) and `task_get` (free).
- Lowercase, trim and dedupe before sending. Drop keywords already in the cache.

**Keyword discovery**
- Run one `keyword_suggestions` / `keyword_ideas` / `related_keywords` call with filters and a sensible `limit`, not many small ones.
- Their results already include volume. Do not look those keywords up again.
- Leave `include_clickstream_data` off unless asked. It doubles the price.

**SERP and rank checks**
- **`resolve_poisoned_results` is on by default and adds one base price to every Google organic task**, so a 10-result call costs double. It repairs result pages where Google served fake organic listings. Keep it on when the organic URLs or positions matter (rank tracking, competitor lists). Send `false` when you only need SERP features or a rough look, and say that you did.
- Default `depth` is 10. Raise it only when the question needs it: each extra 10 results adds one base price.
- To find one domain's position deeper than page one, set `stop_crawl_on_match` so crawling ends when it is found.
- Each search operator (`site:`, `intitle:`, `inurl:`) multiplies the price by 5. Use a free web search or Search Console for index checks.
- `load_async_ai_overview`, `calculate_rectangles` each add a base price. Turn them on only when you will read that data.
- Scheduled or bulk checks use the standard queue (half price or better: $0.0012 against $0.004 with the default check). Post up to 100 tasks in one call, collect later.
- For plain organic links only, `search_param: "&udm=14"` (Google's Web filter) with `resolve_poisoned_results: false` is billed at the base price. Positions can differ from the normal results page and there are no SERP features.
- `regular` and `advanced` cost the same; `regular` returns less data, which saves model tokens.
- Track a short list of keywords that matter, weekly. Daily checks of every keyword rarely change a decision.

**Backlinks**
- Each request has a $0.024 entry fee and rows are very cheap. Prefer `bulk_*` endpoints (up to 1,000 targets) over one call per domain.
- Start with `summary`. Pull row-level data only for the domains that need a closer look.

**AI visibility**
- `llm_mentions` costs $0.10 per request before rows. Use it sparingly.
- `llm_responses` bills the model's own usage on top of the fee: pick a small model, cap `max_output_tokens`, enable `web_search` only when needed.
- For scheduled prompt tracking use `task_post` where the model supports it, with a fixed short prompt list.

**On-page, business data**
- Check `on_page` rendering options before enabling them; they multiply the per-page price. Fetch a page yourself when you only need its HTML.
- `my_business_info` through the standard queue is under a third of the live price.

## Helper script

`scripts/dfs.py` needs only Python 3. Live calls read `DATAFORSEO_LOGIN` and `DATAFORSEO_PASSWORD` from the environment. Never write them into files.

```bash
python3 scripts/dfs.py estimate serp --mode live --depth 50 --requests 40
python3 scripts/dfs.py volume keywords.txt --location 2840 --language en   # prints the cheapest plan
python3 scripts/dfs.py call /v3/dataforseo_labs/google/keyword_overview/live body.json --max-cost 0.05
python3 scripts/dfs.py audit idlist*.json                                  # where did the money go?
```

`call` returns a cached response for an identical request (7 days by default), refuses requests it estimates above `--max-cost`, and refuses endpoints it cannot estimate unless you pass `--unknown-ok`.

## Using a DataForSEO MCP server instead

The same rules apply. Ask for large results to be saved to a file, keep them in `.dataforseo-cache/` named by endpoint and request, and read only the fields you need.

## Auditing spend

Read `references/audit.md` when asked why the balance dropped.

## Account safety net

Ask the user to set a daily spending limit in the DataForSEO dashboard. Instructions in a skill can be ignored; an account limit cannot.
To develop or test code, use `https://sandbox.dataforseo.com/v3/...`, which is free and returns dummy data.
