# Price reference (USD)

Checked December 2026 against an account price list (`/v3/appendix/user_data`, free) and DataForSEO's documentation.
Prices change. For exact current figures call `user_data` and read `price`, or see https://dataforseo.com/pricing

| Endpoint | Price | Unit |
|---|---|---|
| Google Ads search volume, keywords for keywords / site, live | 0.09 | request, up to 1,000 keywords for search volume |
| Google Ads search volume, standard queue | 0.06 | task |
| Labs Google endpoints such as keyword overview | 0.012 + 0.00012 | request + result |
| Clickstream bulk search volume | 0.012 + 0.00012 | request + result |
| Google organic SERP, first 10 results: standard / priority / live | 0.0006 / 0.0012 / 0.002 (base) | task |
| `resolve_poisoned_results` (**default true**) | + 1 base price (0.0012 / 0.0024 / 0.004 in total) | task |
| Each further 10 results | + 1 base price | page |
| Search operators in the keyword | pages (including the poisoned-results one) x 5 per operator | |
| `resolve_goto_urls` | no extra charge, slower | |
| `load_async_ai_overview`, `calculate_rectangles` | + 1 base price each | |
| `people_also_ask_click_depth` | + 0.00015 | click |
| Backlinks live | 0.024 + 0.000036 | request + row |
| LLM mentions live | 0.10 + 0.001 | request + row |
| LLM responses live / standard | 0.0006 / 0.0002 + model usage | request |
| LLM scraper live / standard | 0.004 / 0.0012 | request |
| AI keyword search volume | 0.01 + 0.0001 | request + keyword |
| Google My Business info live / standard | 0.0054 / 0.0015 | request |
| On-page instant pages | 0.00015 | page, before rendering options |
| Lighthouse | 0.005 | page |
| Whois overview | 0.12 + 0.0012 | request + result |

Free: `appendix/user_data`, `*/id_list`, location and language lists, `tasks_ready`, `task_get` for tasks already paid for, the sandbox.

Sources:
- https://docs.dataforseo.com/v3/keywords_data/google_ads/search_volume/live/
- https://docs.dataforseo.com/v3/serp/google/organic/live/advanced/
- https://dataforseo.com/pricing/serp/google-organic-serp-api
- https://dataforseo.com/help-center/serp-api-cost-explained
- https://dataforseo.com/blog/google-serp-api-pricing-and-cost-optimization-2027

Older articles and tools may still quote the price without the poisoned-results check, or 75% for extra pages. The figures above match December 2026 billing records.
