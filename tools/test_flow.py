#!/usr/bin/env python3
"""Tests for flow.py — run: python3 tools/test_flow.py"""
import json
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_render  # noqa: E402
import flow  # noqa: E402

GREEN, RED = "#22c55e", "#ef4444"

LOG = [
    {"who": "main", "to": "writer", "what": "brief.md", "why": "the task", "result": "sent", "seconds": 2},
    {"who": "writer", "to": "checks", "what": "v1.md", "why": "numbers check", "result": "rejected", "seconds": 40},
    {"who": "writer", "to": "reviewer", "what": "v2.md", "why": "independent review", "result": "passed", "seconds": 55},
    {"who": "reviewer", "to": "human", "what": "gate.md", "why": "human gate", "result": "waiting", "seconds": 3},
]


class TestFlow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.log = os.path.join(self.tmp, "log.jsonl")
        with open(self.log, "w", encoding="utf-8") as f:
            for e in LOG:
                f.write(json.dumps(e, ensure_ascii=False) + "\n")
        self.prefix = os.path.join(self.tmp, "flow")
        entries = flow.read_log(self.log)
        with open(self.prefix + ".mmd", "w", encoding="utf-8") as f:
            f.write(flow.build_mermaid(entries, "test"))
        with open(self.prefix + ".svg", "w", encoding="utf-8") as f:
            f.write(flow.build_svg(entries, "test"))

    def test_files_written(self):
        self.assertTrue(os.path.exists(self.prefix + ".mmd"))
        self.assertTrue(os.path.exists(self.prefix + ".svg"))

    def test_svg_valid_xml(self):
        root = ET.parse(self.prefix + ".svg").getroot()
        self.assertTrue(root.tag.endswith("svg"))

    def test_svg_colors_and_text(self):
        svg = open(self.prefix + ".svg", encoding="utf-8").read()
        self.assertIn("#141414", svg)
        self.assertIn("#FB6002", svg)
        self.assertIn(GREEN, svg)
        self.assertIn(RED, svg)
        for size in ("font-size=\"24\"", "font-size=\"28\"", "font-size=\"32\""):
            self.assertIn(size, svg)
        self.assertNotIn("font-size=\"1", svg)

    def test_mermaid_structure(self):
        mmd = open(self.prefix + ".mmd", encoding="utf-8").read()
        self.assertTrue(mmd.startswith("flowchart TD"))
        self.assertIn('nwriter', mmd)
        self.assertIn('nhuman', mmd)
        self.assertIn("v2.md", mmd)

    def test_missing_field_raises(self):
        bad = os.path.join(self.tmp, "bad.jsonl")
        with open(bad, "w", encoding="utf-8") as f:
            f.write(json.dumps({"who": "a", "to": "b"}, ensure_ascii=False) + "\n")
        with self.assertRaises(ValueError):
            flow.read_log(bad)

    def test_render_check_passes_on_generated_svg(self):
        problems = []
        check_render.check_svg(self.prefix + ".svg", problems)
        self.assertEqual(problems, [])

    def test_render_check_catches_violations(self):
        bad = os.path.join(self.tmp, "bad.svg")
        with open(bad, "w", encoding="utf-8") as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200">'
                    '<text x="10" y="40" font-size="12" font-family="x">' + "x" * 100 + "</text></svg>")
        problems = []
        check_render.check_svg(bad, problems)
        self.assertTrue(any("smaller than" in p for p in problems), problems)
        self.assertTrue(any("outside the canvas" in p for p in problems), problems)

    def test_render_check_catches_narrow_box(self):
        log = os.path.join(self.tmp, "long.jsonl")
        with open(log, "w", encoding="utf-8") as f:
            f.write(json.dumps({"who": "role-with-a-very-long-name-that-will-never-fit-in-the-box",
                                "to": "human", "what": "x.md", "why": "t", "result": "sent"},
                               ensure_ascii=False) + "\n")
        entries = flow.read_log(log)
        svg = os.path.join(self.tmp, "long.svg")
        with open(svg, "w", encoding="utf-8") as f:
            f.write(flow.build_svg(entries, "test"))
        problems = []
        check_render.check_svg(svg, problems)
        self.assertTrue(any("too narrow" in p for p in problems), problems)


if __name__ == "__main__":
    unittest.main(verbosity=1)
