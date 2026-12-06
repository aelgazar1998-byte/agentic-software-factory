#!/usr/bin/env python3
"""check_s03.py — score the session 03 exercise (orchestration and workers).

Usage: python3 check_s03.py <path-to-your-s03-folder>

Each mission must have its file in the folder and the answer standard inside it
(the numbers and phrases the exercise asks for). Prints PASS/FAIL per mission.
Exit 0 only if every mission passes; exit 1 on a missing or empty folder.
"""
import os
import sys

# (label, filename, required substrings, one-of groups)
MISSIONS = [
    ("Mission 1 — idea 1: the loop is a control system", "t01-control-loop.md",
     ["set point", "sensor", "controller", "actuator", "acceptance.md",
      "check_numbers.py", "check_claims.py", "run_line.py",
      "factory/agents/writer.md", "11"],
     []),
    ("Mission 2 — idea 2: the loop runs on files", "t02-workflow-files.md",
     ["runs/2026-12-03-weekly-report-1", "brief.md", "numbers.md", "v1.md",
      "check-v1.txt", "review-v1.md", "gate.md", "12"],
     []),
    ("Mission 3 — idea 3: output is untrusted input", "t03-untrusted-output.md",
     ["good_report.md", "bad_report.md", "check_old_refs", "check_claims",
      "check_numbers", "exit 0", "exit 1"],
     [["recompute gave 1806200", "cites an old file", "claim without a source"],
      ["after the checks", "checks pass", "pass the checks"]]),
    ("Mission 4 — idea 4: specialists or one employee with playbooks", "t04-cast.md",
     ["analyst", "writer", "brief-check", "reviewer", "tester", "routing.md",
      "orchestrator", "5", "6"],
     [["differ from the writer", "must differ", "different from the writer",
       "not the same engine"]]),
    ("Mission 5 — idea 5: one loop, named owners", "t05-handoffs.md",
     ["8", "12", "coordinator", "analyst", "writer", "reviewer", "human",
      "gate.md"],
     [["before the writer", "line 5 before line 6", "line 6"],
      ["log entries", "only log", "no real handoff", "nothing after"]]),
    ("Mission 6 — idea 6: test before trust", "t06-test-before-trust.md",
     ["check_run.py", "exit 0", "exit 1", "a run without evidence is not a run",
      "every check passed and the real runs are present", "test.sh", "0"],
     []),
]


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: python3 check_s03.py <your s03 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL — folder not found: %s" % folder)
        return 1
    if not any(os.scandir(folder)):
        print("FAIL — the folder is empty: %s" % folder)
        return 1
    failures = 0
    for label, name, required, groups in MISSIONS:
        path = os.path.join(folder, name)
        problems = []
        if not os.path.isfile(path):
            problems.append("missing file %s" % name)
        else:
            text = open(path, encoding="utf-8", errors="replace").read()
            if not text.strip():
                problems.append("empty file %s" % name)
            for token in required:
                if token not in text:
                    problems.append("missing %r" % token)
            for group in groups:
                if not any(token in text for token in group):
                    problems.append("missing one of %s" % group[0])
        if problems:
            failures += 1
            print("FAIL — %s" % label)
            for p in problems:
                print("    - %s" % p)
        else:
            print("PASS — %s" % label)
    if failures:
        print("%d of %d missions failed — fix the files above and rerun."
              % (failures, len(MISSIONS)))
        return 1
    print("all %d missions pass — session 03 exercise complete." % len(MISSIONS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
