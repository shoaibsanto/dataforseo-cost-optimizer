# Auditing DataForSEO spend

1. `GET /v3/appendix/user_data` (free): total deposited, balance, limits, price list.
2. `POST /v3/<api>/id_list` (free) for each of: serp, keywords_data, dataforseo_labs, backlinks, on_page, ai_optimization, business_data, domain_analytics, content_analysis, merchant.
   Body: `[{"datetime_from":"YYYY-MM-DD 00:00:00 +00:00","datetime_to":"YYYY-MM-DD 00:00:00 +00:00","limit":1000,"offset":0,"include_metadata":true}]`
   Page with `offset` until fewer than 1,000 rows come back. An "Invalid Field: datetime_from" error means the date is too old; in our testing the log reached back about a month.
3. Save each response to a file and run `python3 scripts/dfs.py audit <files>`.
4. Report: cost by API and endpoint, small Google Ads batches, identical repeats, SERPs deeper than 10, then group by project using the keywords and targets in `metadata`. Say that project grouping is an estimate.

The log does not record which app or agent sent a request. Add a `tag` such as `project:job` to every task so the next audit can.
