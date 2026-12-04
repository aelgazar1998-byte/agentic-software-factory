#!/usr/bin/env python3
"""End-to-end tests of the runner itself with a fake RUN_CLI — no model, real data.

- tests/fake_cli.py runs as a separate process per role (3 s sleep + ready-made files).
- we confirm: every role gets its own pid (different from the runner and from each other), seconds >= 2, evidence complete in the log,
  check_run passes the output, the plant gets caught (rejection reel), one-chat keeps both verdicts (self + independent),
  reviewer isolation is real (a temp folder holding two files only), a stale file is refused in a new round,
  4290 in the reply is not a rate limit, one-chat round 2 produces v2.md, the plant line records caught_by,
  an acceptance item without an owner = the run refuses to start, company/ changed during the run = rejected,
  and round 2 does not run the analyst again when its numbers passed.
All output goes into a temp folder — **no fake run may ever be created inside runs/**.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RUNNER = os.path.join(ROOT, "tools", "run_line.py")
CHECK = os.path.join(ROOT, "checks", "check_run.py")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def run_runner(out_dir, *flags, timeout=420, cwd=ROOT, mode=None, fake_log=None, prompts_dir=None, extra_env=None):
    env = dict(os.environ)
    env["RUN_CLI"] = "python3 tests/fake_cli.py"   # relative path — must resolve from any cwd
    for k, v in (("FAKE_MODE", mode), ("FAKE_LOG", fake_log), ("FAKE_PROMPTS", prompts_dir)):
        env.pop(k, None)
        if v:
            env[k] = v
    for k, v in (extra_env or {}).items():
        env[k] = v
    t0 = time.monotonic()
    p = subprocess.run([sys.executable, RUNNER, "weekly-report", *flags, "--out", out_dir],
                       capture_output=True, text=True, cwd=cwd, env=env, timeout=timeout)
    return p, time.monotonic() - t0


def read_log(run_dir):
    entries = []
    with open(os.path.join(run_dir, "log.jsonl"), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                entries.append(json.loads(line))
    return entries


def check_dir(run_dir, planted=False):
    args = [sys.executable, CHECK]
    if planted:
        args.append("--planted")
    args.append(run_dir)
    p = subprocess.run(args, capture_output=True, text=True, cwd=ROOT)
    return p.returncode, p.stdout + p.stderr


class TestRunner(unittest.TestCase):
    def test_normal_run(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "run-normal")
            p, _secs = run_runner(out)
            self.assertEqual(p.returncode, 0, "the runner failed:\n%s\n%s" % (p.stdout[-800:], p.stderr[-800:]))
            for f in ("acceptance.md", "brief.md", "calc_numbers.py", "numbers.md", "v1.md",
                      "check-v1.txt", "auto-v1.txt", "review-v1.md", "gate.md", "log.jsonl",
                      "flow.mmd", "flow.svg"):
                self.assertTrue(os.path.isfile(os.path.join(out, f)), "missing %s" % f)
            with open(os.path.join(out, "auto-v1.txt"), encoding="utf-8") as f:
                auto_body = f.read()
            self.assertIn("all [auto] items passed", auto_body, "missing the [auto] summary: %s" % auto_body[:200])
            self.assertIn("item check_run", auto_body, "check_run evidence not recorded in the last auto file")
            rc, cout = check_dir(out)
            self.assertEqual(rc, 0, "check_run rejected: %s" % cout)
            entries = read_log(out)
            roles = [e for e in entries if e["who"] in ("analyst", "writer", "reviewer", "tester")]
            self.assertEqual({e["who"] for e in roles}, {"analyst", "writer", "reviewer", "tester"})
            pids = [e["pid"] for e in roles]
            runner_pid = [e["pid"] for e in entries if e["who"] == "coordinator"][0]
            self.assertEqual(len(set(pids)), len(pids), "two roles in one process: %s" % pids)
            self.assertNotIn(runner_pid, pids, "a role ran inside the coordinator's own process")
            for e in roles:
                self.assertGreaterEqual(float(e["seconds"]), 2.0, "a role with fake seconds: %s" % e)
                for k in ("start", "end", "exit_code", "sha256", "attempts"):
                    self.assertTrue(e.get(k) not in (None, ""), "role line missing %s" % k)
                self.assertEqual(int(e["attempts"]), 1, "extra attempts without a rate limit: %s" % e)
            self.assertEqual(entries[-1]["what"], "gate.md", "the single gate line must be the last move after check_run")
            self.assertEqual(entries[-2]["what"], "check_run", "the final check is not before the gate: %s" % [e["what"] for e in entries[-3:]])
            self.assertEqual(len([e for e in entries if e["what"] == "gate.md"]), 1, "more than one gate line")
            with open(os.path.join(out, "gate.md"), encoding="utf-8") as f:
                self.assertIn("Waiting for human approval", f.read())

    def test_reviewer_isolation_two_files_only(self):
        # real isolation: the reviewer works in a temp folder holding nothing but the output + acceptance.md —
        # and the runner itself runs from another cwd with a relative RUN_CLI (it must resolve from the factory root)
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "run-iso")
            cwd = os.path.join(d, "elsewhere")
            os.makedirs(cwd, exist_ok=True)   # a cwd completely different from the factory — the runner must work from it normally
            p, _secs = run_runner(out, cwd=cwd)
            self.assertEqual(p.returncode, 0, "the runner from another cwd failed:\n%s\n%s" % (p.stdout[-800:], p.stderr[-800:]))
            with open(os.path.join(out, "review-v1.md"), encoding="utf-8") as f:
                body = f.read()
            listing = [l for l in body.splitlines() if l.startswith("cwd-listing:")]
            self.assertEqual(len(listing), 1, "the reviewer did not record its folder: %s" % body[:200])
            names = {x.strip() for x in listing[0].split(":", 1)[1].split(",")}
            self.assertEqual(names, {"acceptance.md", "v1.md"}, "the reviewer folder has extra or missing files: %s" % names)
            self.assertNotIn("brief.md", body, "the reviewer saw files it must not see")
            self.assertNotIn("numbers.md", body, "the reviewer saw the numbers — isolation is broken")

    def test_stale_file_rejected(self):
        # round 2 and the analyst delivered nothing: it must be rejected — the previous round's
        # script/numbers must never be reused
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "run-stale")
            p, _secs = run_runner(out, mode="stale")
            self.assertNotEqual(p.returncode, 0, "the runner accepted a stale file and counted it as new round output")
            entries = read_log(out)
            self.assertTrue(any("the analyst did not deliver calc_numbers.py" in (e.get("why") or "") for e in entries),
                             "the rejection was not recorded: %s" % [e.get("why") for e in entries])
            self.assertFalse(os.path.isfile(os.path.join(out, "calc_numbers.py")),
                             "the old round's script is still in place — it could have been reused")
            self.assertTrue(os.path.isfile(os.path.join(out, "calc_numbers-r2.py")), "the old file was not rotated to an -r2 copy")
            self.assertTrue(os.path.isfile(os.path.join(out, "numbers-r2.md")), "the old numbers were not rotated to -r2")
            self.assertFalse(os.path.isfile(os.path.join(out, "v2.md")), "a version was written from stale numbers?")

    def test_4290_is_not_a_retry(self):
        # the number 4290 in the reply with exit 0 — not a rate limit: no sleep and no second attempt
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "run-4290")
            logf = os.path.join(d, "invocations.txt")
            p, elapsed = run_runner(out, mode="4290", fake_log=logf)
            self.assertEqual(p.returncode, 0, "the runner failed:\n%s\n%s" % (p.stdout[-800:], p.stderr[-800:]))
            entries = read_log(out)
            writer = [e for e in entries if e["who"] == "writer"]
            self.assertEqual(len(writer), 1, "the writer was recorded more than once")
            self.assertEqual(int(writer[0]["attempts"]), 1, "4290 was retried — that is not a rate limit")
            n_inv = sum(1 for l in open(logf, encoding="utf-8") if l.strip() == "=== invocation ===")
            self.assertEqual(n_inv, 4, "extra invocations (retry without a reason): %d" % n_inv)  # analyst + writer + reviewer + tester
            self.assertLess(elapsed, 100, "the runner slept on a fake rate limit: %.0f seconds" % elapsed)

    def test_one_chat_round2_versions(self):
        # a failed one-chat round 1 -> round 2 must produce v2.md and self-review-v2.md, with the previous check and review delivered
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "run-onechat-r2")
            pdir = os.path.join(d, "prompts")
            p, _secs = run_runner(out, "--one-chat", mode="onechat-r2", prompts_dir=pdir)
            self.assertEqual(p.returncode, 0, "one-chat round 2 failed:\n%s\n%s" % (p.stdout[-800:], p.stderr[-800:]))
            for f in ("v2.md", "self-review-v2.md", "review-v2.md", "check-v1.txt", "check-v2.txt"):
                self.assertTrue(os.path.isfile(os.path.join(out, f)), "missing %s" % f)
            self.assertTrue(os.path.isfile(os.path.join(out, "calc_numbers-r2.py")),
                            "the round-1 script was not rotated to an -r2 copy before round 2")
            rc, cout = check_dir(out)
            self.assertEqual(rc, 0, "check_run rejected: %s" % cout)
            entries = read_log(out)
            self.assertTrue(any(e["who"] == "reviewer" and e["what"] == "review-v2.md" for e in entries),
                            "the reviewer did not judge v2")
            r2_prompts = [f for f in os.listdir(pdir) if "Previous check" in
                          open(os.path.join(pdir, f), encoding="utf-8").read()]
            self.assertTrue(r2_prompts, "no round-2 prompt carries the previous check")
            with open(os.path.join(pdir, sorted(r2_prompts)[0]), encoding="utf-8") as f:
                prompt = f.read()
            self.assertIn("OUT:", prompt)
            self.assertIn("v2.md", prompt, "the round-2 prompt does not use the new version names")
            self.assertIn("self-review-v2.md", prompt, "the new self-review is not in the prompt")
            self.assertIn("exit=1", prompt, "the previous check was not delivered into the round-2 prompt")

    def test_planted_run_rejected_with_caught_by(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "run-planted")
            p, _secs = run_runner(out, "--planted")
            self.assertEqual(p.returncode, 0, "the rejection reel is incomplete:\n%s\n%s" % (p.stdout[-800:], p.stderr[-800:]))
            self.assertTrue(os.path.isfile(os.path.join(out, "planted.md")))
            self.assertTrue(os.path.isfile(os.path.join(out, "v1-before-plant.md")),
                            "the version before the plant was not saved")
            rc, cout = check_dir(out, planted=True)
            self.assertEqual(rc, 0, "check_run --planted rejected the reel: %s" % cout)
            entries = read_log(out)
            self.assertTrue(any("reject" in (e.get("result") or "") for e in entries),
                            "no rejection recorded in the log")
            writer = [e for e in entries if e["who"] == "writer" and e["what"] == "v1-before-plant.md"]
            planted_line = [e for e in entries if e["who"] == "script" and e["what"] == "v1.md"]
            caught = [e for e in entries if e.get("what") == "planted-result"]
            self.assertTrue(writer and planted_line and caught, "plant lines missing: %s" % [e.get("what") for e in entries])
            self.assertEqual(writer[0]["sha256"], sha(os.path.join(out, "v1-before-plant.md")),
                             "the writer line does not carry the pre-plant sha256")
            self.assertEqual(planted_line[0]["sha256"], sha(os.path.join(out, "v1.md")),
                             "the plant line does not carry the post-plant sha256")
            self.assertEqual(caught[-1].get("caught_by"), "both", "the recorded result is not both: %s" % caught[-1])
            with open(os.path.join(out, "gate.md"), encoding="utf-8") as f:
                self.assertIn("rejected", f.read())
            with open(os.path.join(out, "check-v1.txt"), encoding="utf-8") as f:
                self.assertIn("exit=1", f.read(), "the checks did not reject the planted error")

    def test_one_chat_keeps_both_verdicts(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "run-one-chat")
            p, _secs = run_runner(out, "--one-chat")
            self.assertEqual(p.returncode, 0, "one-chat failed:\n%s\n%s" % (p.stdout[-800:], p.stderr[-800:]))
            self.assertTrue(os.path.isfile(os.path.join(out, "self-review-v1.md")), "no self verdict")
            self.assertTrue(os.path.isfile(os.path.join(out, "review-v1.md")), "no independent reviewer verdict")
            rc, cout = check_dir(out)
            self.assertEqual(rc, 0, "check_run rejected: %s" % cout)
            entries = read_log(out)
            one_pids = [e["pid"] for e in entries if e["who"] == "one-chat"]
            rev_pids = [e["pid"] for e in entries if e["who"] == "reviewer"]
            self.assertTrue(one_pids and rev_pids)
            self.assertFalse(set(one_pids) & set(rev_pids), "the reviewer is not in a process of its own")
            self.assertTrue(any(e.get("what") == "mode:one-chat-process-plus-reviewer" for e in entries),
                            "the one-chat mode was not declared in the log")
            with open(os.path.join(out, "self-review-v1.md"), encoding="utf-8") as f:
                self.assertIn("Self-review from the same session", f.read().splitlines()[0])
            with open(os.path.join(out, "review-v1.md"), encoding="utf-8") as f:
                body = f.read()
            listing = [l for l in body.splitlines() if l.startswith("cwd-listing:")]
            names = {x.strip() for x in listing[0].split(":", 1)[1].split(",")}
            self.assertEqual(names, {"acceptance.md", "v1.md"}, "the one-chat reviewer is not isolated in its folder: %s" % names)


    def test_missing_owner_refuses_to_start(self):
        # an acceptance item without a single owner = the run refuses to start at all — no folder and not a single process
        with tempfile.TemporaryDirectory() as d:
            fac = os.path.join(d, "fac")
            shutil.copytree(ROOT, fac, ignore=shutil.ignore_patterns("runs", ".git", "__pycache__"))
            acc = os.path.join(fac, "factory", "skills", "weekly-report", "acceptance.md")
            with open(acc, encoding="utf-8") as f:
                body = f.read().replace("1. [auto]", "1. ", 1)   # strip the owner from one item only
            with open(acc, "w", encoding="utf-8") as f:
                f.write(body)
            out = os.path.join(d, "run-no-owner")
            env = dict(os.environ, RUN_CLI="python3 tests/fake_cli.py")
            p = subprocess.run([sys.executable, os.path.join(fac, "tools", "run_line.py"),
                                "weekly-report", "--out", out],
                               capture_output=True, text=True, cwd=fac, env=env, timeout=120)
            self.assertNotEqual(p.returncode, 0, "the run started despite an ownerless item: %s" % p.stdout[-300:])
            self.assertFalse(os.path.exists(out), "a run folder was created despite the pre-start rejection")
            combined = p.stdout + p.stderr
            self.assertIn("owner", combined, "the rejection message does not explain the item-owner problem: %s" % combined[:400])

    def test_company_change_rejected(self):
        # the numbers script wrote an extra file into company/ — the [auto] stability item catches it and the run closes immediately
        probe = os.path.join(ROOT, "company", "fake_touch.csv")
        if os.path.isfile(probe):
            os.remove(probe)   # stability is measured by sha256 — we must start with no leftovers from an old run
        try:
            with tempfile.TemporaryDirectory() as d:
                out = os.path.join(d, "run-company")
                p, _secs = run_runner(out, mode="company-touch", extra_env={"FAKE_TOUCH_COMPANY": "1"})
                self.assertNotEqual(p.returncode, 0, "the run passed despite company/ changing during the work")
                with open(os.path.join(out, "auto-v1.txt"), encoding="utf-8") as f:
                    auto_body = f.read()
                self.assertIn("fail", auto_body, "auto-v1 did not record the company item failing: %s" % auto_body[:300])
                self.assertIn("company/ changed", auto_body, "the change evidence is not in auto-v1: %s" % auto_body[:400])
                entries = read_log(out)
                self.assertTrue(any("company/ changed" in (e.get("why") or "") for e in entries),
                                "the shutdown reason was not recorded in the log")
                self.assertFalse(os.path.isfile(os.path.join(out, "v2.md")), "it entered a second round after a company breach?")
                with open(os.path.join(out, "gate.md"), encoding="utf-8") as f:
                    self.assertIn("not ready", f.read(), "the gate did not record that the run is not ready")
        finally:
            if os.path.isfile(probe):
                os.remove(probe)   # the test cleans up after itself — company/ stays as it was

    def test_round2_skips_analyst_when_numbers_passed(self):
        # round 1: its numbers passed but the reviewer failed it artificially -> round 2 must start straight from the writer —
        # the analyst must not run again and the numbers script must not be rotated
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "run-writer-r2")
            pdir = os.path.join(d, "prompts")
            logf = os.path.join(d, "invocations.txt")
            p, _secs = run_runner(out, mode="writer-r2", prompts_dir=pdir, fake_log=logf)
            self.assertEqual(p.returncode, 0, "the run failed:\n%s\n%s" % (p.stdout[-600:], p.stderr[-600:]))
            entries = read_log(out)
            analysts = [e for e in entries if e["who"] == "analyst"]
            self.assertEqual(len(analysts), 1, "the analyst ran more than once although its numbers passed")
            self.assertFalse(os.path.isfile(os.path.join(out, "calc_numbers-r2.py")),
                             "the numbers script was rotated to -r2 — meaning the analyst ran again")
            self.assertTrue(any(e.get("what") == "analyst-skip" for e in entries),
                             "the analyst skip was not recorded in the log")
            writers = [e for e in entries if e["who"] == "writer"]
            self.assertEqual(len(writers), 2, "the writer must write both rounds: %s" % [e.get("what") for e in writers])
            with open(os.path.join(out, "review-v1.md"), encoding="utf-8") as f:
                last1 = f.read().strip().splitlines()[-1]
            self.assertTrue(last1.startswith("FAIL"), "round 1 must be FAIL from the reviewer: %s" % last1)
            with open(os.path.join(out, "review-v2.md"), encoding="utf-8") as f:
                last2 = f.read().strip().splitlines()[-1]
            self.assertTrue(last2.startswith("PASS"), "round 2 must pass the reviewer: %s" % last2)
            self.assertTrue(os.path.isfile(os.path.join(out, "auto-v2.txt")), "no [auto] item evidence for round 2")
            analyst_prompts = writer_prompts = r2_writers = 0
            for fn in os.listdir(pdir):
                with open(os.path.join(pdir, fn), encoding="utf-8") as f:
                    body = f.read()
                if 'You are the "analyst" role' in body:
                    analyst_prompts += 1
                if 'You are the "writer" role' in body:
                    writer_prompts += 1
                    out_line = [l for l in body.splitlines() if l.startswith("OUT:")]
                    if any(l.strip().endswith("v2.md") for l in out_line):
                        r2_writers += 1
                        self.assertIn("Review of the previous version", body,
                                      "the round-2 writer did not receive the previous round's review")
            self.assertEqual(analyst_prompts, 1, "more than one analyst prompt")
            self.assertEqual(writer_prompts, 2, "the writer prompts are not two rounds")
            self.assertEqual(r2_writers, 1, "no clear round-2 writer prompt")
            n_inv = sum(1 for l in open(logf, encoding="utf-8") if l.strip() == "=== invocation ===")
            self.assertEqual(n_inv, 6, "wrong process count (an extra or missing analyst): %d" % n_inv)  # analyst + 2 writers + 2 reviewers + tester


    def test_worker_extra_files_moved_and_restored(self):
        # a role wrote the coordinator's files itself (a fake log line, a gate, a check, someone else's review, an acceptance/brief edit)
        # -> they all move to worker-extra/ with one log line, acceptance/brief are restored from the coordinator's copies, and the run passes
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "run-extra")
            p, _secs = run_runner(out, mode="extra-files")
            self.assertEqual(p.returncode, 0, "the run failed with the role's extra files:\n%s\n%s" % (p.stdout[-600:], p.stderr[-600:]))
            extra = os.path.join(out, "worker-extra")
            self.assertTrue(os.path.isdir(extra), "no worker-extra folder")
            names = set(os.listdir(extra))
            for fn in ("log.jsonl", "gate.md", "check-v1.txt", "auto-v1.txt", "review-v7.md"):
                self.assertIn(fn, names, "the role's fake file was not moved to worker-extra: %s" % names)
            entries = read_log(out)
            wlines = [e for e in entries if e.get("result") == "worker wrote a runner file"]
            self.assertTrue(wlines, "no log line for the extra files: %s" % [e.get("what") for e in entries])
            for ln in wlines:
                self.assertEqual(ln["who"], "coordinator", "the extra-files line is not from the coordinator: %s" % ln)
            with open(os.path.join(out, "acceptance.md"), encoding="utf-8") as f:
                acc = f.read()
            with open(os.path.join(ROOT, "factory", "skills", "weekly-report", "acceptance.md"), encoding="utf-8") as f:
                self.assertEqual(acc, f.read(), "acceptance.md was not restored from the coordinator's copy (it still holds the role's fake item)")
            with open(os.path.join(out, "brief.md"), encoding="utf-8") as f:
                brief = f.read()
            self.assertNotIn("the writer edited", brief, "brief.md stayed in the role's version")
            self.assertNotIn("fake item", acc, "acceptance.md stayed in the role's version")
            with open(os.path.join(out, "log.jsonl"), encoding="utf-8") as f:
                final_log = f.read()
            self.assertNotIn("fake line", final_log, "the role's fake log is still inside the official log")
            rc, cout = check_dir(out)
            self.assertEqual(rc, 0, "check_run rejected after cleaning the extra files: %s" % cout)

    def test_plant_failure_exit3_and_gate_honest(self):
        # a version without check lines -> the plant finds nothing to break -> exit 3, and the gate says only "planting did not happen"
        # — it must not claim that checks or a reviewer rejected anything (they never ran)
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "run-plant-fail")
            p, _secs = run_runner(out, "--planted", mode="no-check")
            self.assertEqual(p.returncode, 3, "a plant failure must exit with 3: rc=%s\n%s" % (p.returncode, p.stderr[-400:]))
            with open(os.path.join(out, "gate.md"), encoding="utf-8") as f:
                gate = f.read()
            self.assertIn("planting did not happen", gate, "the gate did not record that the planting did not happen: %s" % gate)
            self.assertNotIn("by design", gate, "the gate claimed a rejection reel that never happened: %s" % gate)
            self.assertNotIn("rejected", gate, "the gate attributed a rejection to checks/reviewer that never ran: %s" % gate)
            entries = read_log(out)
            gates = [e for e in entries if e["what"] == "gate.md"]
            self.assertEqual(len(gates), 1, "the gate line is not exactly one: %d" % len(gates))
            checks = [i for i, e in enumerate(entries) if e["what"] == "check_run"]
            self.assertTrue(checks and entries.index(gates[0]) > checks[-1], "the gate line is not after the final check")
            self.assertFalse([e for e in entries if e.get("what") == "planted-result"],
                             "a plant result exists with no plant performed")
            plant_lines = [e for e in entries if e.get("what") == "planted.md"]
            self.assertTrue(plant_lines and plant_lines[-1].get("result") == "plant-failed",
                            "the plant failure was not recorded honestly in the log: %s" % plant_lines)

    def test_task_md_default_and_override(self):
        # every line has a fixed non-empty task.md, and --task replaces it in this run only:
        # the task enters the first lines of brief.md and reaches the analyst and the writer, and the default task.md stays untouched
        for line_name in ("offer-page", "weekly-report", "partner-first-message", "return-decision"):
            tp = os.path.join(ROOT, "factory", "skills", line_name, "task.md")
            self.assertTrue(os.path.isfile(tp) and os.path.getsize(tp) > 0, "no task.md for %s" % line_name)
        with open(os.path.join(ROOT, "factory", "skills", "offer-page", "task.md"), encoding="utf-8") as f:
            self.assertIn("ATL-WM-105", f.read(), "the offer-page task.md does not name the fixed product")
        task_txt = "custom task from --task for the test only"
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "run-task")
            pdir = os.path.join(d, "prompts")
            p, _secs = run_runner(out, "--task", task_txt, prompts_dir=pdir)
            self.assertEqual(p.returncode, 0, "the run with --task failed:\n%s\n%s" % (p.stdout[-600:], p.stderr[-600:]))
            with open(os.path.join(out, "brief.md"), encoding="utf-8") as f:
                head = "\n".join(f.read().splitlines()[:6])
            self.assertIn(task_txt, head, "the task is not in the first lines of the brief: %s" % head)
            roles_with_task = 0
            for fn in os.listdir(pdir):
                with open(os.path.join(pdir, fn), encoding="utf-8") as f:
                    body = f.read()
                if 'You are the "analyst" role' in body or 'You are the "writer" role' in body:
                    self.assertIn(task_txt, body, "the task did not reach the role: %s" % fn)
                    roles_with_task += 1
            self.assertGreaterEqual(roles_with_task, 2, "the analyst and the writer did not both get the task: %d" % roles_with_task)
            with open(os.path.join(ROOT, "factory", "skills", "weekly-report", "task.md"), encoding="utf-8") as f:
                self.assertNotIn("custom task", f.read(), "--task modified the default task.md?")


if __name__ == "__main__":
    unittest.main(verbosity=1)
