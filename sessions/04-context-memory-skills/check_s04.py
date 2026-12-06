#!/usr/bin/env python3
"""check_s04.py — scores the session 04 exercise folder (s04/).

Usage: python3 check_s04.py <path-to-s04-folder>
PASS/FAIL per mission; exit 0 only if every mission passes, exit 1 if the
folder is missing/empty or any mission fails. Python stdlib only.
"""
import os, re, sys, glob

def has(text, *needles):
    return [n for n in needles if n not in text]

def main(folder):
    if not os.path.isdir(folder):
        print("FAIL — folder not found: %s" % folder)
        return 1
    results = []

    # Mission 1 — wiring counts
    p = os.path.join(folder, "t01-wiring.md")
    if not os.path.exists(p):
        results.append(("Mission 1", ["missing t01-wiring.md"]))
    else:
        t = open(p, encoding="utf-8").read()
        miss = has(t, "roles with a command: 4", "distinct commands: 3",
                    "skill files: 5", "production lines: 4",
                    "Acceptance: 2", "Accept: 3",
                    "Goal", "Inputs", "Steps", "Handoffs", "wiring")
        results.append(("Mission 1", miss))

    # Mission 2 — the hired line
    p = os.path.join(folder, "t02-new-line.md")
    skills = glob.glob(os.path.join(folder, "*", "SKILL.md"))
    miss = []
    if not os.path.exists(p):
        miss.append("missing t02-new-line.md")
    if not skills:
        miss.append("missing the hired line folder: s04/<name>/SKILL.md")
    else:
        sk = open(skills[0], encoding="utf-8").read()
        if "name:" not in sk:
            miss.append("SKILL.md lost the frontmatter name:")
        for h in ("## Goal", "## Inputs", "## Steps", "## Handoffs"):
            if h not in sk:
                miss.append("SKILL.md missing section %s" % h)
        if "## Acceptance" not in sk and "## Accept" not in sk:
            miss.append("SKILL.md missing the acceptance section (Acceptance or Accept)")
        for ph in ("<line-name>", "<the task verbatim>", "<who must approve",
                    "<file.csv or md>", "<what this line produces", "<analyst",
                    "<content condition", "<executable check", "<section:"):
            if ph in sk:
                miss.append("SKILL.md still holds the template placeholder %s" % ph)
        if "company/" not in sk:
            miss.append("SKILL.md inputs are not company/ files")
        if "human gate" not in sk:
            miss.append("SKILL.md handoffs do not end at the human gate")
    if os.path.exists(p):
        t = open(p, encoding="utf-8").read()
        miss += has(t, "SKILL.md", "human gate", "Steps")
    results.append(("Mission 2", miss))

    # Mission 3 — deterministic vs latent
    p = os.path.join(folder, "t03-two-spaces.md")
    if not os.path.exists(p):
        results.append(("Mission 3", ["missing t03-two-spaces.md"]))
    else:
        t = open(p, encoding="utf-8").read()
        miss = has(t, "good_report.md", "bad_report.md", "exit 0", "exit 1",
                    "--company", "check_numbers.py", "auto: 6", "reviewer: 4",
                    "deterministic", "latent")
        results.append(("Mission 3", miss))

    # Mission 4 — the pruned company brain
    p = os.path.join(folder, "t04-memory.md")
    if not os.path.exists(p):
        results.append(("Mission 4", ["missing t04-memory.md"]))
    else:
        t = open(p, encoding="utf-8").read()
        miss = has(t, "files: 24", "current: 21", "old: 3",
                    "prices/prices_us_2026-05.csv", "pages/offer-fryer-2026-10.md",
                    "support/claim-cl-0914.md", "11 tests", "status=old",
                    "test_company_door.py", "provenance")
        results.append(("Mission 4", miss))

    # Mission 5 — skillify
    p = os.path.join(folder, "t05-skillify.md")
    if not os.path.exists(p):
        results.append(("Mission 5", ["missing t05-skillify.md"]))
    else:
        t = open(p, encoding="utf-8").read()
        miss = has(t, "before: 10", "after: 10", "changed lines: 2", "item 5",
                    "headline numbers", "acceptance.before.md", "CHANGE.md",
                    "Rejected line: 5")
        results.append(("Mission 5", miss))

    # Mission 6 — pass-fail evals
    p = os.path.join(folder, "t06-evals.md")
    if not os.path.exists(p):
        results.append(("Mission 6", ["missing t06-evals.md"]))
    else:
        t = open(p, encoding="utf-8").read()
        miss = has(t, "offer-page: 10 items", "weekly-report: 11 items",
                    "partner-first-message: 12 items", "return-decision: 13 items")
        if "## My pass-fail checks" not in t:
            miss.append("missing the '## My pass-fail checks' section")
        n = len([l for l in t.splitlines() if l.strip().startswith("- PASS if")])
        if n < 3:
            miss.append("only %d '- PASS if' checks (need 3)" % n)
        results.append(("Mission 6", miss))

    ok = True
    for name, miss in results:
        if miss:
            ok = False
            print("%s FAIL — %s" % (name, "; ".join(miss)))
        else:
            print("%s PASS" % name)
    return 0 if ok else 1

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: python3 check_s04.py <path-to-s04-folder>")
        sys.exit(1)
    sys.exit(main(sys.argv[1]))
