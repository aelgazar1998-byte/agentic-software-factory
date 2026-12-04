#!/usr/bin/env python3
"""Run-evidence tests for check_run — a run without evidence is not a run.

- rejects a real folder from runs/archive-scripted (a script wrote and passed itself in the same second).
- catches each evidence fault alone: seconds less than 2, two roles in one pid, sha256 mismatch,
  end before start, and a non-independent review (same pid as the version without a later line).
- and confirms mtime does not matter: every file at the same moment (like a git clone) with an independent log = pass.
The tests build a synthetic run in a temp folder — nothing is written into runs/.
"""
import glob
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHECK = os.path.join(ROOT, "checks", "check_run.py")

EVIDENCE_FAILS = ("run evidence", "less than 2", "same process", "sha256 mismatch",
                  "end before start", "same second")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def entry(who, what, pid, seconds=5.0, start="2026-12-03T10:00:00", end="2026-12-03T10:00:05", sha256=None):
    return {"who": who, "to": "coordinator", "what": what, "why": "delivery", "result": "sent",
            "seconds": seconds, "start": start, "end": end, "pid": pid, "exit_code": 0,
            "attempts": 1, "sha256": sha256 if sha256 is not None else ""}


def build_run(d, entries, v1="# output\n", review="# review\nPASS\n"):
    for name, text in (("numbers.md", "# numbers\n"), ("v1.md", v1), ("review-v1.md", review)):
        with open(os.path.join(d, name), "w", encoding="utf-8") as f:
            f.write(text)
    for name in ("numbers.md", "v1.md", "review-v1.md"):
        p = os.path.join(d, name)
        os.utime(p, (1700000000, 1700000000))
    with open(os.path.join(d, "review-v1.md"), "a", encoding="utf-8") as f:   # later review — different second
        f.write("(the review finished after the version)\n")
    os.utime(os.path.join(d, "review-v1.md"), (1700000005, 1700000005))
    for e in entries:
        if not e.get("sha256"):
            p = os.path.join(d, e["what"])
            if os.path.isfile(p):
                e["sha256"] = sha(p)
    with open(os.path.join(d, "log.jsonl"), "w", encoding="utf-8") as f:
        for e in entries:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")


def check_output(d):
    p = subprocess.run([sys.executable, CHECK, d], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


class TestEvidence(unittest.TestCase):
    def test_rejects_scripted_archive(self):
        cands = sorted(glob.glob(os.path.join(ROOT, "runs", "archive-scripted", "*-1")))
        if not cands:
            self.skipTest("the exported version excludes runs/archive-* — no scripted archive here")
        self.assertTrue(cands, "no folders in runs/archive-scripted to test against")
        target = cands[0]
        self.assertTrue(os.path.isfile(os.path.join(target, "log.jsonl")))
        rc, out = check_output(target)
        self.assertNotEqual(rc, 0, "an archived folder (written by a script) passed the evidence check: %s" % out)

    def base_entries(self, d):
        return [
            {"who": "coordinator", "to": "log", "what": "mode:separate-processes", "why": "mechanical separation",
             "result": "passed", "seconds": 0.0},
            entry("analyst", "numbers.md", 111),
            entry("writer", "v1.md", 222),
            entry("reviewer", "review-v1.md", 333),
        ]

    def assert_clean(self, out):
        for marker in EVIDENCE_FAILS:
            self.assertNotIn(marker, out, "evidence failure in a clean run: %s — %s" % (marker, out))

    def test_valid_evidence_has_no_evidence_problems(self):
        with tempfile.TemporaryDirectory() as d:
            build_run(d, self.base_entries(d))
            rc, out = check_output(d)
            self.assert_clean(out)

    def test_rejects_fast_role(self):
        with tempfile.TemporaryDirectory() as d:
            es = self.base_entries(d)
            es[1]["seconds"] = 1.5
            build_run(d, es)
            rc, out = check_output(d)
            self.assertIn("less than 2", out)
            self.assertNotEqual(rc, 0)

    def test_rejects_shared_pid(self):
        with tempfile.TemporaryDirectory() as d:
            es = self.base_entries(d)
            es[2]["pid"] = es[1]["pid"]
            build_run(d, es)
            rc, out = check_output(d)
            self.assertIn("same process", out)
            self.assertNotEqual(rc, 0)

    def test_rejects_wrong_sha(self):
        with tempfile.TemporaryDirectory() as d:
            es = self.base_entries(d)
            es[2]["sha256"] = "0" * 64
            build_run(d, es)
            rc, out = check_output(d)
            self.assertIn("sha256 mismatch", out)
            self.assertNotEqual(rc, 0)

    def test_rejects_missing_attempts(self):
        with tempfile.TemporaryDirectory() as d:
            es = self.base_entries(d)
            del es[1]["attempts"]
            build_run(d, es)
            rc, out = check_output(d)
            self.assertIn("missing run evidence: attempts", out)
            self.assertNotEqual(rc, 0)

    def test_one_chat_shared_pid_needs_mode_line(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "calc_numbers.py"), "w", encoding="utf-8") as f:
                f.write("# calc\n")   # so the sha256 gets filled and the role line passes the evidence check
            es = [
                entry("one-chat", "calc_numbers.py", 700),
                entry("one-chat", "v1.md", 700),
            ]
            build_run(d, es)
            rc, out = check_output(d)
            self.assertIn("mode not declared", out, "sharing without a mode line must be rejected")
            self.assertNotEqual(rc, 0)
            # and once the mode line is in place: the same pid rule no longer rejects
            es.insert(0, {"who": "coordinator", "to": "log", "what": "mode:one-chat-process-plus-reviewer",
                          "why": "one process", "result": "passed", "seconds": 0.0})
            build_run(d, es)
            rc, out = check_output(d)
            self.assertNotIn("same process", out)
            self.assertNotIn("mode not declared", out)

    def test_round_copy_sha_accepted_and_wrong_sha_still_rejected(self):
        # a role line pointing at a file rotated to an -rN copy before a new round — its sha256
        # matches the old copy, not the current file: that is correct and is not rejected.
        # and a sha256 matching none of them is still rejected.
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "calc_numbers.py"), "w", encoding="utf-8") as f:
                f.write("# calc round 2 — the current file\n")
            with open(os.path.join(d, "calc_numbers-r2.py"), "w", encoding="utf-8") as f:
                f.write("# calc round 1 — the one whose sha256 was recorded in the log\n")
            es = self.base_entries(d)
            es[1]["what"] = "calc_numbers.py"
            es[1]["sha256"] = sha(os.path.join(d, "calc_numbers-r2.py"))
            build_run(d, es)
            rc, out = check_output(d)
            self.assertNotIn("sha256 mismatch", out,
                             "an old-round sha256 against its -rN copy was rejected: %s" % out)
            es[1]["sha256"] = "0" * 64   # neither the current file nor any -rN — still wrong
            build_run(d, es)
            rc, out = check_output(d)
            self.assertIn("sha256 mismatch", out)
            self.assertNotEqual(rc, 0)

    def redaction_case(self, listed, with_marker):
        """synthetic run in runs/r1 next to REDACTED.md — simulates an exported copy where the writer-role file had its path replaced."""
        with tempfile.TemporaryDirectory() as top:
            runs = os.path.join(top, "runs")
            d = os.path.join(runs, "r1")
            os.makedirs(d)
            es = self.base_entries(d)
            build_run(d, es)
            body = "# output\npath: <repo>/checks/x.py\n" if with_marker else "# output\nanother change entirely, with no redaction.\n"
            with open(os.path.join(d, "v1.md"), "w", encoding="utf-8") as f:
                f.write(body)
            if listed:
                with open(os.path.join(runs, "REDACTED.md"), "w", encoding="utf-8") as f:
                    f.write("# files redacted in the export\n- runs/r1/v1.md — local path replaced with <repo>/.\n")
            rc, out = check_output(d)
        return rc, out

    def test_redacted_file_listed_is_accepted(self):
        # the only allowed difference: a file listed in REDACTED.md carrying the <repo>/ marker
        rc, out = self.redaction_case(listed=True, with_marker=True)
        self.assertNotIn("sha256 mismatch", out, "a file listed in REDACTED.md with the redaction difference was rejected: %s" % out)
        self.assertNotIn("missing run evidence", out)

    def test_unlisted_change_still_rejected(self):
        # the same kind of change without a REDACTED.md entry = still rejected (no leniency)
        rc, out = self.redaction_case(listed=False, with_marker=True)
        self.assertIn("sha256 mismatch", out)
        self.assertNotEqual(rc, 0)

    def test_listed_but_not_redaction_still_rejected(self):
        # listed in REDACTED.md but the file lacks the <repo>/ marker = a difference that is not a redaction -> still rejected
        rc, out = self.redaction_case(listed=True, with_marker=False)
        self.assertIn("sha256 mismatch", out)
        self.assertNotEqual(rc, 0)

    def test_real_rounded_runs_pass(self):
        # the real runs whose earlier rounds were rotated to -rN must pass the check after the fix
        for name in ("2026-12-03-offer-page-one-chat-2", "2026-12-03-offer-page-one-chat-3"):
            target = os.path.join(ROOT, "runs", name)
            if not os.path.isdir(target):
                continue
            rc, out = check_output(target)
            self.assertEqual(rc, 0, "a real run with -rN rounds was rejected: %s — %s" % (name, out))

    def test_rejects_end_before_start(self):
        with tempfile.TemporaryDirectory() as d:
            es = self.base_entries(d)
            es[3]["end"] = "2026-12-03T09:59:00"
            build_run(d, es)
            rc, out = check_output(d)
            self.assertIn("end before start", out)
            self.assertNotEqual(rc, 0)

    def test_rejects_review_not_independent(self):
        # independence comes from the log: same pid as whoever wrote the version and the reviewer line not after it = no independent review
        # (mtime here is set identical too — the failure must come from the log, not from timing)
        with tempfile.TemporaryDirectory() as d:
            es = [
                entry("coordinator", "mode:separate-processes", 1, seconds=0.0),
                entry("reviewer", "review-v1.md", 555),
                entry("coordinator", "v1.md", 555),
            ]
            build_run(d, es)
            t = 1700000007
            os.utime(os.path.join(d, "v1.md"), (t, t))
            os.utime(os.path.join(d, "review-v1.md"), (t, t))
            rc, out = check_output(d)
            self.assertIn("same second", out)
            self.assertNotEqual(rc, 0)

    def test_rejects_review_without_log_evidence(self):
        # a review file present with no log record = no independence evidence -> rejected
        with tempfile.TemporaryDirectory() as d:
            es = [e for e in self.base_entries(d) if e.get("who") != "reviewer"]
            build_run(d, es)
            rc, out = check_output(d)
            self.assertIn("same second", out)
            self.assertNotEqual(rc, 0)

    def test_same_mtime_clone_passes_with_independent_log(self):
        # a git clone writes every file at the same moment — mtimes all identical, and the log independent (different pid + a later line):
        # it must pass without "same second"
        with tempfile.TemporaryDirectory() as d:
            build_run(d, self.base_entries(d))
            t = 1700000007
            for name in os.listdir(d):
                os.utime(os.path.join(d, name), (t, t))
            rc, out = check_output(d)
            self.assertNotIn("same second", out, "a clone with identical mtime was rejected: %s" % out)
            self.assert_clean(out)


if __name__ == "__main__":
    unittest.main(verbosity=1)
