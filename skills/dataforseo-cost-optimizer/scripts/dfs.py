#!/usr/bin/env python3
"""Cost helper for the DataForSEO API: estimate, plan, cache, audit. Standard library only."""
import argparse, base64, collections, hashlib, json, math, os, sys, time, urllib.request

SERP_BASE = {"standard": 0.0006, "priority": 0.0012, "live": 0.002}
OPERATORS = ("site:", "intitle:", "inurl:", "intext:", "allintitle:", "allinurl:", "allintext:",
             "filetype:", "inanchor:", "allinanchor:", "link:", "related:", "define:", "info:", "id:")


def serp_cost(mode="live", depth=10, keyword="", ai_overview=False, rectangles=False, poison_check=True):
    base = SERP_BASE[mode]
    pages = max(1, math.ceil(depth / 10))
    operators = sum(w.lstrip("-(").startswith(OPERATORS) for w in keyword.lower().split())
    # resolve_poisoned_results is on by default and costs one extra page; operators multiply that page too
    return base * ((pages + bool(poison_check)) * 5 ** operators + bool(ai_overview) + bool(rectangles))


def estimate(path, tasks):
    """Upper estimate in USD for a POST body, or None when the endpoint is not covered."""
    total = 0.0
    for t in tasks:
        n = len(t.get("keywords") or t.get("targets") or [])
        if path.startswith("/v3/serp/google/organic/"):
            if "/task_get" in path:
                continue
            mode = "live" if "/live/" in path else "priority" if t.get("priority") == 2 else "standard"
            depth = t.get("depth") or (t.get("max_crawl_pages", 1) * 10)
            web_filter = any(u in str(t.get("search_param", "")) + str(t.get("url", ""))
                             for u in ("udm=14", "udm=web"))
            total += serp_cost(mode, depth, t.get("keyword", ""), t.get("load_async_ai_overview"),
                               t.get("calculate_rectangles"),
                               t.get("resolve_poisoned_results", True) and not web_filter)
            total += 0.00015 * t.get("people_also_ask_click_depth", 0)
        elif path.startswith("/v3/keywords_data/google_ads/") and path.endswith("/live"):
            total += 0.09
        elif path == "/v3/keywords_data/google_ads/search_volume/task_post":
            total += 0.06
        elif path.startswith("/v3/dataforseo_labs/google/") and path.endswith(
                ("keyword_overview/live", "keyword_suggestions/live", "keyword_ideas/live",
                 "related_keywords/live", "ranked_keywords/live", "bulk_keyword_difficulty/live")):
            rows = n if path.endswith(("overview/live", "difficulty/live")) else t.get("limit", 100)
            cost = 0.012 + 0.00012 * rows
            total += cost * (2 if t.get("include_clickstream_data") else 1)
        elif path.startswith("/v3/backlinks/") and path.endswith("/live"):
            total += 0.024 + 0.000036 * max(n, t.get("limit", 100))
        else:
            return None
    return total


def clean(words):
    return list(dict.fromkeys(w for w in (" ".join(x.lower().split()) for x in words) if w))


def volume_plan(words):
    """Cheapest way to get volume for a keyword list: Labs overview (<=700 each) or Google Ads (<=1000)."""
    n = len(words)
    if not n:
        return []
    labs = math.ceil(n / 700) * 0.012 + n * 0.00012
    ads_live, ads_std = math.ceil(n / 1000) * 0.09, math.ceil(n / 1000) * 0.06
    return sorted([("labs keyword_overview/live", labs), ("google_ads search_volume/live", ads_live),
                   ("google_ads search_volume/task_post (queued)", ads_std)], key=lambda p: p[1])


def cache_key(path, body):
    body = [{k: v for k, v in t.items() if k != "tag"} for t in body]
    return hashlib.sha256((path + json.dumps(body, sort_keys=True)).encode()).hexdigest()[:24]


def cmd_call(a):
    if not a.path.startswith("/v3/"):
        sys.exit("path must start with /v3/")
    with open(a.body) as f:
        body = json.load(f)
    body = body if isinstance(body, list) else [body]
    host = os.environ.get("DATAFORSEO_HOST", "https://sandbox.dataforseo.com" if a.sandbox
                          else "https://api.dataforseo.com")
    os.makedirs(a.cache, exist_ok=True)
    cached = os.path.join(a.cache, cache_key(host + a.path, body) + ".json")
    if os.path.exists(cached) and time.time() - os.path.getmtime(cached) < a.ttl * 86400:
        print(f"cache hit, $0: {cached}")
        return
    cost = 0.0 if a.sandbox else estimate(a.path, body)
    if cost is None and not a.unknown_ok:
        sys.exit("no estimate for this endpoint. Check the price, then pass --unknown-ok")
    if cost is not None and cost > a.max_cost:
        sys.exit(f"estimated ${cost:.4f} is above --max-cost ${a.max_cost}")
    if a.dry_run:
        print("estimate: " + ("unknown" if cost is None else f"${cost:.4f}"))
        return
    try:
        auth = base64.b64encode(f"{os.environ['DATAFORSEO_LOGIN']}:{os.environ['DATAFORSEO_PASSWORD']}".encode())
    except KeyError:
        sys.exit("set DATAFORSEO_LOGIN and DATAFORSEO_PASSWORD")
    req = urllib.request.Request(host + a.path, json.dumps(body).encode(),
                                 {"Authorization": "Basic " + auth.decode(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.load(r)
    ok = data.get("status_code") == 20000 and not data.get("tasks_error")
    target = cached if ok else cached + ".error"  # never serve an error from the cache
    with open(target, "w") as f:
        json.dump(data, f)
    print(f"{'ok' if ok else 'FAILED'}, charged ${data.get('cost', 0)}: {target}")
    sys.exit(0 if ok else 1)


def audit(rows):
    by, seen = collections.defaultdict(lambda: [0, 0.0]), set()
    repeats, ads, deep, groups = [0, 0.0], [], [0, 0.0], collections.Counter()
    poison = 0
    for r in rows:
        url, cost, m = r["url"], r.get("cost") or 0, r.get("metadata") or {}
        by[url][0] += 1
        by[url][1] += cost
        key = cache_key(url, [m])
        if key in seen:
            repeats[0] += 1
            repeats[1] += cost
        seen.add(key)
        if "google_ads/search_volume" in url:
            ads.append(len(m.get("keywords") or []))
            groups[(r.get("datetime_posted", "")[:10], str(m.get("location_code") or m.get("location_name")
                    or m.get("location_coordinate")), m.get("language_code") or m.get("language_name"), url)] += ads[-1]
        if "serp/google/organic" in url and m.get("resolve_poisoned_results"):
            poison += 1
        if "serp/" in url and (m.get("depth") or 10) > 10:
            deep[0] += 1
            deep[1] += cost
    return {
        "requests": len(rows),
        "cost": round(sum(c for _, c in by.values()), 4),
        "by_endpoint": {u: {"requests": n, "cost": round(c, 4)}
                        for u, (n, c) in sorted(by.items(), key=lambda x: -x[1][1])},
        "identical_repeats": {"requests": repeats[0], "cost": round(repeats[1], 4)},
        "search_volume_batching": {"requests": len(ads), "with_10_or_fewer_keywords": sum(n <= 10 for n in ads),
                                   "needed_if_batched_per_day": sum(max(1, math.ceil(n / 1000)) for n in groups.values())},
        "serp_deeper_than_10": {"requests": deep[0], "cost": round(deep[1], 4)},
        "serp_with_poison_check": poison,
    }


def load_rows(files):
    rows = {}
    for name in files:
        with open(name) as f:
            data = json.load(f)
        items = data.get("items")  # compact MCP (.ai) responses
        if items is None:
            items = [r for t in data.get("tasks") or [] for r in t.get("result") or []]
        for r in items:
            rows[r["id"]] = r
    return list(rows.values())


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="cmd", required=True)
    e = s.add_parser("estimate", help="price a SERP job")
    e.add_argument("kind", choices=["serp"])
    e.add_argument("--mode", choices=SERP_BASE, default="live")
    e.add_argument("--depth", type=int, default=10)
    e.add_argument("--requests", type=int, default=1)
    e.add_argument("--ai-overview", action="store_true")
    e.add_argument("--no-poison-check", action="store_true")
    v = s.add_parser("volume", help="cheapest plan for a keyword file, one keyword per line")
    v.add_argument("file")
    v.add_argument("--location", type=int, required=True)
    v.add_argument("--language", required=True)
    c = s.add_parser("call", help="POST with cache and cost guard")
    c.add_argument("path")
    c.add_argument("body")
    c.add_argument("--max-cost", type=float, default=0.5)
    c.add_argument("--ttl", type=float, default=7, help="cache lifetime in days")
    c.add_argument("--cache", default=".dataforseo-cache")
    for flag in ("--dry-run", "--sandbox", "--unknown-ok"):
        c.add_argument(flag, action="store_true")
    d = s.add_parser("audit", help="summarise saved id_list responses")
    d.add_argument("files", nargs="+")
    a = p.parse_args(argv)
    if a.cmd == "estimate":
        one = serp_cost(a.mode, a.depth, ai_overview=a.ai_overview, poison_check=not a.no_poison_check)
        print(f"${one:.5f} per request, ${one * a.requests:.4f} total")
    elif a.cmd == "volume":
        with open(a.file, encoding="utf-8") as f:
            words = clean(f)
        print(f"{len(words)} unique keywords, location {a.location}, language {a.language}")
        for name, cost in volume_plan(words):
            print(f"  ${cost:.4f}  {name}")
    elif a.cmd == "call":
        cmd_call(a)
    else:
        print(json.dumps(audit(load_rows(a.files)), indent=2))


if __name__ == "__main__":
    main()
