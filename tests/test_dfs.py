import json, os, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "dataforseo-cost-optimizer", "scripts"))
import dfs

SV = "/v3/keywords_data/google_ads/search_volume/live"


class Prices(unittest.TestCase):
    def test_serp_matches_published_figures(self):
        self.assertAlmostEqual(dfs.serp_cost("live", 10), 0.004)
        self.assertAlmostEqual(dfs.serp_cost("live", 10, poison_check=False), 0.002)
        self.assertAlmostEqual(dfs.serp_cost("standard", 100), 0.0066)
        self.assertAlmostEqual(dfs.serp_cost("live", 100), 0.022)
        self.assertAlmostEqual(dfs.serp_cost("live", 10, "site:example.com", poison_check=False), 0.01)
        self.assertAlmostEqual(dfs.serp_cost("live", 50, ai_overview=True), 0.014)
        self.assertAlmostEqual(dfs.serp_cost("live", 10, "site:example.com"), 0.02)

    def test_web_filter_skips_poison_check(self):
        body = [{"keyword": "x", "search_param": "&udm=14"}]
        self.assertAlmostEqual(dfs.estimate("/v3/serp/google/organic/live/regular", body), 0.002)

    def test_volume_breakeven(self):
        self.assertIn("labs", dfs.volume_plan(["k"] * 100)[0][0])
        self.assertIn("task_post", dfs.volume_plan(["k"] * 900)[0][0])
        self.assertEqual(dfs.volume_plan([]), [])

    def test_clean_and_unknown(self):
        self.assertEqual(dfs.clean(["SEO  Tool\n", "seo tool", ""]), ["seo tool"])
        self.assertIsNone(dfs.estimate("/v3/merchant/x", [{}]))


class Audit(unittest.TestCase):
    def test_repeats_and_batching(self):
        row = lambda i, kw: {"id": i, "url": SV[1:], "cost": 0.09, "datetime_posted": "2026-01-01 00:00:00",
                             "metadata": {"keywords": kw, "location_code": 1, "language_code": "en"}}
        out = dfs.audit([row("a", ["x"]), row("b", ["x"]), row("c", ["y"])])
        self.assertEqual(out["identical_repeats"]["requests"], 1)
        self.assertEqual(out["search_volume_batching"]["needed_if_batched_per_day"], 1)


class Call(unittest.TestCase):
    def test_cache_guard_and_errors(self):
        hits, reply = [], {"status_code": 20000, "tasks_error": 0, "cost": 0.09}

        class H(BaseHTTPRequestHandler):
            def do_POST(self):
                hits.append(self.rfile.read(int(self.headers["Content-Length"])))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(reply).encode())

            def log_message(self, *a):
                pass

        srv = HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        os.environ.update(DATAFORSEO_HOST=f"http://127.0.0.1:{srv.server_port}", DATAFORSEO_LOGIN="a",
                          DATAFORSEO_PASSWORD="b", no_proxy="127.0.0.1")
        with tempfile.TemporaryDirectory() as d:
            body = os.path.join(d, "b.json")
            with open(body, "w") as f:
                json.dump([{"keywords": ["x"]}], f)
            args = ["call", SV, body, "--cache", os.path.join(d, "c")]

            def run(extra=()):
                try:
                    dfs.main(args + list(extra))
                    return 0
                except SystemExit as e:
                    return e.code

            self.assertNotEqual(run(["--max-cost", "0.01"]), 0)
            self.assertEqual(len(hits), 0)  # guard stops before sending
            reply["tasks_error"] = 1
            self.assertEqual(run(), 1)
            reply["tasks_error"] = 0
            self.assertEqual(run(), 0)  # error was not cached
            self.assertEqual(run(), 0)  # second time comes from cache
            self.assertEqual(len(hits), 2)
        srv.shutdown()


if __name__ == "__main__":
    unittest.main()
