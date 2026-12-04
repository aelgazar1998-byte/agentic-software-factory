#!/usr/bin/env python3
"""check_run — checks a whole run folder: file structure + run evidence + content checks on the final version.

Usage:
  python3 checks/check_run.py runs/<date>-<line>-<n>               → a normal run must pass
  python3 checks/check_run.py --planted runs/<date>-<line>-planted → a run with a planted error must be fully rejected

A normal run must have: brief.md, acceptance.md, log.jsonl (JSON lines with who/to/what/why/result fields),
gate.md, at least one check (check-*.txt), at least one review (review-*.md), flow.mmd and flow.svg,
and a final version (v2.md or v1.md). Then it runs the four checks (old_refs / claims / numbers / policy) on it.

**The tester step** (the applied reviewer that runs the result for real, test-*.md) is required ONLY for runs
whose log.jsonl already carries a tester line — old runs recorded before the step existed stay valid. When the
line is there it must carry full run evidence like any role, and its test file's last line must be PASS or FAIL.

**Run evidence is mandatory** — the role line (analyst / writer / reviewer / one-chat) must carry:
seconds (measured by the runner, below 2 seconds = not real work), start and end as ISO timestamps, pid, exit_code,
attempts (number of process attempts), and a sha256 of the delivered file matching the file itself — or one of its
`-rN` copies in the same folder (before every new round the old files are rotated to an -rN copy, so a sha256 from
an older round is looked up in that copy, not in the current file; otherwise no leniency). One more constraint:
two roles must not share the same pid — the only exception is one-chat lines (one process playing many roles),
and only when the log carries a mode:one-chat line. The independent review is read from the log itself (not from
file mtimes — a git clone writes every file at the same moment): the review line must belong to a different
process (different pid) or at least come after the final-version line; without the review or the version
recorded in the log there is no independence evidence.
Folders written by a script in the same second (a runner judging itself) are rejected here — see runs/archive-scripted/README.md.

The only other exception: an exported copy (tools/export.sh) replaces the local path with <repo>/ inside runs/
and records every redacted file in runs/REDACTED.md. If a role line's sha256 does not match the file, it is accepted only if:
the file is recorded in REDACTED.md next to the runs folder with its path, and the file itself carries the "<repo>/" marker —
any other difference is still rejected. No REDACTED.md = no exception at all.

A planted run (--planted): the planted error is still in place, the log has a planted-result line saying who caught it
(caught_by = checks / reviewer / both / none — none is an honest record but the run fails), the checks or the
reviewer actually caught it, and the gate recorded that it was rejected. This is the "rejection reel" — being
rejected is not a flaw in it; the flaw would be passing.
"""
import datetime
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT_CHECKS = ("check_old_refs.py", "check_claims.py", "check_numbers.py", "check_policy.py")
ROLE_WHOS = ("analyst", "writer", "reviewer", "one-chat", "tester")
ROLE_FIELDS = ("seconds", "start", "end", "pid", "exit_code", "attempts", "sha256")
ONE_CHAT_MODE = "mode:one-chat-process-plus-reviewer"


def run_check(name, target):
    p = subprocess.run([sys.executable, os.path.join(HERE, name), target],
                       capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def read_log(log_path, problems):
    entries = []
    for i, line in enumerate(open(log_path, encoding="utf-8"), 1):
        line = line.strip()
        if not line:
            continue
        try:
            e = json.loads(line)
        except ValueError:
            problems.append("log.jsonl line %d is not JSON." % i)
            continue
        missing = [k for k in ("who", "to", "what", "why", "result") if not e.get(k)]
        if missing:
            problems.append("log.jsonl line %d missing: %s" % (i, ",".join(missing)))
        else:
            entries.append(e)
    if not entries:
        problems.append("log.jsonl has no valid delivery record.")
    return entries


def final_version(run):
    for name in ("v2.md", "v3.md", "v1.md"):
        if os.path.isfile(os.path.join(run, name)):
            return os.path.join(run, name)
    return None


def _parse_iso(t):
    return datetime.datetime.fromisoformat(str(t))


def sha_matches_round_copy(run, name, sha_hex):
    """A sha256 from an older round matches the -rN copy of the same file in the same folder (a rotate
    output) — that is correct, no leniency needed."""
    stem, ext = os.path.splitext(name)
    pattern = os.path.join(run, "%s-r[0-9]*%s" % (glob.escape(stem), ext))
    for copy in sorted(glob.glob(pattern)):
        h = hashlib.sha256()
        with open(copy, "rb") as f:
            h.update(f.read())
        if h.hexdigest() == sha_hex:
            return True
    return False


def matches_redacted(run, name):
    """The one allowed redaction difference: the file is recorded in runs/REDACTED.md (an exported copy)
    and carries the <repo>/ marker. Both conditions together — a listing alone or a marker alone accepts nothing."""
    marker = os.path.join(os.path.dirname(os.path.abspath(run)), "REDACTED.md")
    if not os.path.isfile(marker):
        return False
    try:
        listed = open(marker, encoding="utf-8").read()
    except OSError:
        return False
    needle = os.path.basename(os.path.abspath(run)) + "/" + name
    if needle not in listed:
        return False
    try:
        with open(os.path.join(run, name), encoding="utf-8") as f:
            return "<repo>/" in f.read()
    except (OSError, UnicodeDecodeError):
        return False


def check_evidence(run, entries, problems):
    """Run evidence: every role in its own process, with real timing, pid and sha256 — anything else is not a run.
    The only exception: one-chat lines sharing a pid, and only when the log carries a mode:one-chat line."""
    pid_owner = {}
    one_chat_shared = False
    for i, e in enumerate(entries, 1):
        who = e.get("who") or ""
        # any line carrying timestamps: end before start = a fabricated log
        if e.get("start") and e.get("end"):
            try:
                if _parse_iso(e["end"]) < _parse_iso(e["start"]):
                    problems.append("log.jsonl line %d: end before start (%s is after %s)." % (i, e["end"], e["start"]))
            except ValueError:
                problems.append("log.jsonl line %d: start/end are not valid ISO timestamps." % i)
        if who not in ROLE_WHOS:
            continue
        missing = [k for k in ROLE_FIELDS if e.get(k) in (None, "")]
        if missing:
            problems.append("log.jsonl line %d (role %s) missing run evidence: %s — a run without evidence is not a run."
                            % (i, who, ",".join(missing)))
            continue
        try:
            if float(e["seconds"]) < 2:
                problems.append("log.jsonl line %d (role %s): seconds=%.2f less than 2 — this is a written line, not real work."
                                % (i, who, float(e["seconds"])))
        except ValueError:
            problems.append("log.jsonl line %d (role %s): seconds is not a number." % (i, who))
        pid = str(e["pid"])
        owner = pid_owner.get(pid)
        if owner is not None and owner != who:
            problems.append("log.jsonl line %d: roles %s and %s share the same process (pid=%s) — no separation."
                            % (i, owner, who, pid))
        elif owner == who and who == "one-chat":
            one_chat_shared = True
        pid_owner.setdefault(pid, who)
        fpath = os.path.join(run, str(e["what"]))
        if not os.path.isfile(fpath):
            problems.append("log.jsonl line %d (role %s): file %s does not exist in the run folder." % (i, who, e["what"]))
            continue
        h = hashlib.sha256()
        with open(fpath, "rb") as f:
            h.update(f.read())
        digest = h.hexdigest()
        if digest != e["sha256"] and not sha_matches_round_copy(run, str(e["what"]), e["sha256"]) \
                and not matches_redacted(run, str(e["what"])):
            problems.append("log.jsonl line %d (role %s): sha256 mismatch for file %s and none of its -rN copies — the log is not from this file."
                            % (i, who, e["what"]))
    if one_chat_shared and not any(e.get("what") == ONE_CHAT_MODE for e in entries):
        problems.append("one-chat lines share a pid without a %s line in the log — mode not declared." % ONE_CHAT_MODE)
        return


def check_review_independence(run, entries, problems):
    """Review independence is read from the log record — not from file mtimes (a clone puts them all at the
    same moment): the review line must belong to a different process (different pid) or at least come after the final-version line."""
    final = final_version(run)
    if not final:
        return
    m = re.search(r"(v\d)\.md$", final)
    review = os.path.join(run, "review-%s.md" % (m.group(1) if m else "v1"))
    if not os.path.isfile(review):
        return
    fname, rname = os.path.basename(final), os.path.basename(review)
    w = [i for i, e in enumerate(entries) if e.get("what") == fname]
    r = [i for i, e in enumerate(entries) if e.get("what") == rname and e.get("who") == "reviewer"]
    if not w or not r:
        problems.append("the final version and its review were written in the same second — the review is not an independent process.")
        return
    wi, ri = w[-1], r[-1]
    wpid = str(entries[wi].get("pid") or "")
    rpid = str(entries[ri].get("pid") or "")
    later_line = ri > wi
    other_process = bool(wpid) and bool(rpid) and wpid != rpid
    if not (later_line or other_process):
        problems.append("the final version and its review were written in the same second — the review is not an independent process.")


def check_tester(run, entries, problems):
    """The tester line is required only for runs whose log already has one (old runs stay valid). When it is
    there: the test file must exist with full evidence (checked in check_evidence via ROLE_WHOS) and its last
    line must be the word PASS or the word FAIL — a test without a verdict is not a test."""
    for i, e in enumerate(entries, 1):
        if e.get("who") != "tester":
            continue
        f = os.path.join(run, str(e.get("what")))
        if os.path.isfile(f) and verdict_of_file(f) is None:
            problems.append("log.jsonl line %d (tester): %s does not end in PASS or FAIL — a test without a verdict."
                            % (i, e.get("what")))


def check_normal(run, problems):
    for f in ("brief.md", "acceptance.md", "log.jsonl", "gate.md", "flow.mmd", "flow.svg"):
        if not os.path.isfile(os.path.join(run, f)):
            problems.append("missing file: %s" % f)
    if not glob.glob(os.path.join(run, "check-*.txt")):
        problems.append("missing an auto check (check-*.txt).")
    if not glob.glob(os.path.join(run, "review-*.md")):
        problems.append("missing an independent review (review-*.md).")
    log_path = os.path.join(run, "log.jsonl")
    if os.path.isfile(log_path):
        entries = read_log(log_path, problems)
        check_evidence(run, entries, problems)
        check_review_independence(run, entries, problems)
        check_tester(run, entries, problems)
    final = final_version(run)
    if not final:
        problems.append("no final version (v2.md or v1.md).")
    else:
        for name in OUTPUT_CHECKS:
            code, out = run_check(name, final)
            if code != 0:
                problems.append("%s rejected the final version:\n    %s" % (name, out.replace("\n", "\n    ")))


def check_planted(run, problems):
    """The correct rejection reel: the error still in place + a planted-result line saying who caught it + the catch actually happened."""
    for f in ("brief.md", "log.jsonl", "gate.md", "flow.mmd", "flow.svg", "planted.md"):
        if not os.path.isfile(os.path.join(run, f)):
            problems.append("missing file: %s" % f)
    if not glob.glob(os.path.join(run, "check-*.txt")):
        problems.append("missing an auto check recording the rejection (check-*.txt).")
    if not glob.glob(os.path.join(run, "review-*.md")):
        problems.append("missing an independent review recording the rejection (review-*.md).")
    if not os.path.isfile(os.path.join(run, "v1-before-plant.md")):
        problems.append("missing v1-before-plant.md — the version before the plant must be preserved with its sha256 evidence.")
    final = final_version(run)
    rejected_by_checks = 0
    if not final:
        problems.append("missing the version holding the planted error (v1.md or v2.md).")
    else:
        for name in OUTPUT_CHECKS:
            code, _ = run_check(name, final)
            if code == 1:
                rejected_by_checks += 1
    caught = None
    log_path = os.path.join(run, "log.jsonl")
    entries = []
    if os.path.isfile(log_path):
        entries = read_log(log_path, problems)
        check_evidence(run, entries, problems)
        check_review_independence(run, entries, problems)
        results = [e for e in entries if e.get("what") == "planted-result"]
        if not results:
            problems.append("no planted-result line — the reel has no recorded result.")
        else:
            caught = results[-1].get("caught_by")
            if caught not in ("checks", "reviewer", "both", "none"):
                problems.append("planted-result line: caught_by=%s is not one of checks/reviewer/both/none." % caught)
            elif caught == "none":
                problems.append("caught_by=none — nobody caught the plant. honest record, failed run.")
        if entries and not any("reject" in (e.get("result") or "").lower() for e in entries):
            problems.append("log.jsonl has no recorded rejection — the reel is incomplete.")
    # consistency of the recorded result with what actually happened
    if caught in ("checks", "both") and rejected_by_checks == 0:
        problems.append("caught_by says the checks caught it but the checks passed the planted version — inconsistent record.")
    if caught in ("reviewer", "both") and final:
        m = re.search(r"(v\d)\.md$", final)
        review = os.path.join(run, "review-%s.md" % (m.group(1) if m else "v1"))
        if os.path.isfile(review) and verdict_of_file(review) != "FAIL":
            problems.append("caught_by says the reviewer caught it but the final review is not FAIL.")
    if caught == "reviewer" and rejected_by_checks != 0:
        problems.append("caught_by says only the reviewer caught it but the checks rejected it too — say both.")
    gate = os.path.join(run, "gate.md")
    if os.path.isfile(gate):
        g = open(gate, encoding="utf-8").read()
        if "rejected" not in g.lower():
            problems.append("gate.md does not record that the output was rejected.")


def verdict_of_file(review_path):
    """The last non-empty line of a review file = PASS or FAIL."""
    try:
        lines = [l.strip() for l in open(review_path, encoding="utf-8") if l.strip()]
    except OSError:
        return None
    if not lines:
        return None
    last = lines[-1].upper()
    if last.startswith("PASS"):
        return "PASS"
    if last.startswith("FAIL"):
        return "FAIL"
    return None


def main():
    args = sys.argv[1:]
    planted = False
    if args and args[0] == "--planted":
        planted = True
        args = args[1:]
    if len(args) < 1 or not os.path.isdir(args[0]):
        print("usage: check_run.py [--planted] runs/<folder>")
        return 2
    run = args[0]
    problems = []
    if planted:
        check_planted(run, problems)
    else:
        check_normal(run, problems)
    if problems:
        print("FAIL — the run is incomplete or the output is rejected:")
        for p in problems:
            print("  - " + p)
        return 1
    kind = "planted run (full rejection reel)" if planted else "complete run, final version passed every check"
    print("PASS — %s: %s." % (os.path.basename(run), kind))
    return 0


if __name__ == "__main__":
    sys.exit(main())
