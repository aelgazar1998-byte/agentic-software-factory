#!/usr/bin/env python3
"""Tests for check_policy — a rejection is a clean exit 1 with no Traceback.

The historical bug: scan_output returned a count (0/1) and main iterated over it
in a for p in problems line -> TypeError right after the correct FAIL line. These tests
make sure a rejection prints FAIL alone without any crash, and a clean approval
prints PASS and exits 0.
"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHECK = os.path.join(ROOT, "checks", "check_policy.py")


def run_on(text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "out.md")
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        r = subprocess.run([sys.executable, CHECK, p], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


class TestPolicyCheck(unittest.TestCase):
    def test_wrong_decision_fails_clean(self):
        # an approve decision without a ticket = a real rejection, but without a Traceback
        rc, out = run_on("# output\nDecision: approve the request.\n")
        self.assertEqual(rc, 1)
        self.assertIn("FAIL — decisions violate policy:", out)
        self.assertIn("without a ticket number", out)
        self.assertNotIn("Traceback", out, "a correct rejection does not crash: %s" % out)
        self.assertNotIn("TypeError", out)

    def test_reject_decision_passes(self):
        rc, out = run_on("# output\nDecision: reject the request per policy.\n")
        self.assertEqual(rc, 0)
        self.assertIn("PASS", out)
        self.assertNotIn("Traceback", out)

    def test_company_mode_still_fails_clean(self):
        # the planted policy-violating promise in support_tickets.csv must keep rejecting, without a Traceback
        r = subprocess.run([sys.executable, CHECK, "--company"], capture_output=True, text=True)
        out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 1)
        self.assertIn("FAIL — policy has a problem:", out)
        self.assertNotIn("Traceback", out)


if __name__ == "__main__":
    unittest.main(verbosity=1)
