#!/usr/bin/env python3
"""company_door tests — run them: python3 mcp/test_company_door.py"""
import json
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import company_door  # noqa: E402


def call(name, args):
    resp = company_door.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                "params": {"name": name, "arguments": args}})
    return resp["result"]


class TestCompanyDoor(unittest.TestCase):
    def test_initialize(self):
        r = company_door.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                                 "params": {"protocolVersion": "2024-11-05"}})
        self.assertEqual(r["result"]["serverInfo"]["name"], "company_door")

    def test_tools_listed(self):
        r = company_door.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = {t["name"] for t in r["result"]["tools"]}
        self.assertEqual(names, {"list_files", "get_file", "search"})

    def test_list_files_shows_status(self):
        out = call("list_files", {})["content"][0]["text"]
        self.assertIn("prices_us.csv", out)
        self.assertIn("status=current", out)

    def test_get_file_current(self):
        out = call("get_file", {"path": "products.csv"})
        self.assertFalse(out["isError"])
        self.assertIn("owner=", out["content"][0]["text"])

    def test_get_file_old_refused_with_reason(self):
        out = call("get_file", {"path": "prices/prices_us_2026-05.csv"})
        self.assertTrue(out["isError"])
        self.assertIn("old", out["content"][0]["text"])
        self.assertIn("reason", out["content"][0]["text"])

    def test_get_file_unindexed_refused(self):
        open(os.path.join(company_door.COMPANY, "_ghost_test.tmp"), "w").close()
        try:
            out = call("get_file", {"path": "_ghost_test.tmp"})
            self.assertTrue(out["isError"])
            self.assertIn("index.json", out["content"][0]["text"])
        finally:
            os.remove(os.path.join(company_door.COMPANY, "_ghost_test.tmp"))

    def test_traversal_refused(self):
        out = call("get_file", {"path": "../mcp/company_door.py"})
        self.assertTrue(out["isError"])

    def test_missing_file(self):
        out = call("get_file", {"path": "nope.md"})
        self.assertTrue(out["isError"])

    def test_search(self):
        out = call("search", {"pattern": "Washing Machine"})["content"][0]["text"]
        self.assertGreater(len(out.splitlines()), 1)

    def test_unknown_method(self):
        r = company_door.handle({"jsonrpc": "2.0", "id": 9, "method": "bogus"})
        self.assertEqual(r["error"]["code"], -32601)

    def test_stdio_roundtrip(self):
        """the stdin/stdout path works for real (the way Claude Code drives it)."""
        msgs = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
             "params": {"name": "get_file", "arguments": {"path": "prices/prices_us_2026-05.csv"}}},
        ]
        stdin = "\n".join(json.dumps(m) for m in msgs) + "\n"
        p = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "company_door.py")],
                           input=stdin, capture_output=True, text=True, timeout=30)
        lines = [json.loads(l) for l in p.stdout.splitlines() if l.strip()]
        self.assertEqual(len(lines), 2)  # the notification gets no reply
        self.assertEqual(lines[0]["result"]["serverInfo"]["name"], "company_door")
        self.assertTrue(lines[1]["result"]["isError"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
