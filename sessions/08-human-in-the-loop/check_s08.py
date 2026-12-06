#!/usr/bin/env python3
"""check_s08 — scores the session 08 missions (human in the loop and operations).

usage: python3 check_s08.py <path-to-your-s08-folder>

Every deliverable must exist, be non-empty, and hold the numbers and phrases
from the Answer standard of its mission in EXERCISE.md.
Exit: 0 = all missions pass. 1 = a missing or empty folder, or any mission failed.
"""
import os
import re
import sys

# (mission label, file, [(regex on the whole text, what it proves)])
MISSIONS = [
    ("mission 1 (the policy is the original system prompt)", "m1-policy.md", [
        (r"no authority to promise", "the verbatim rule: no authority to promise beyond policy"),
        (r"escalates to a human", "where the broken decision goes (escalates to a human)"),
        (r"\b7 rule|7 rules|7 rows|seven rule", "7 rule rows in policy_rules.csv"),
        (r"personal-care", "the 7-day category personal-care"),
        (r"cooking", "the 7-day category cooking"),
        (r"14", "the 14-day window for the other 5 categories"),
        (r"(?i)must.{0,3}show the same approved price", "the sentence written with must"),
        (r"index\.json", "build state: index.json records when files were written"),
        (r"orders\.csv|support_tickets\.csv", "run state: a file that grows daily"),
    ]),
    ("mission 2 (inside every node there is a loop)", "m2-loop.md", [
        (r"2 · 2 · 1|2·2·1|2, 2, 1", "the rounds before the fix (2 · 2 · 1)"),
        (r"1 · 1 · 1|1·1·1|1, 1, 1|each.{0,30}1 round", "the rounds after the fix (1 each)"),
        (r"5 L", "the unsourced number the reviewer named (5 L)"),
        (r"2026-11-01", "the date number the reviewer named (2026-11-01)"),
        (r"review-v1\.md|review_v1", "the verdict file of one lap"),
        (r"log\.jsonl", "the delivery record of one lap"),
        (r"(?i)analyst", "the fixed outside order starts at the analyst"),
        (r"(?i)reviewer", "the reviewer in the fixed order"),
        (r"(?i)gate", "the gate ends the fixed order"),
        (r"(?i)retry|again|rework|loop|lap|until", "the adaptive inside: retrying until good enough"),
    ]),
    ("mission 3 (the loop is as trusted as its check)", "m3-check-trust.md", [
        (r"check_old_refs|old_refs", "check_old_refs in the table"),
        (r"check_claims|claims", "check_claims in the table"),
        (r"check_numbers|numbers", "check_numbers in the table"),
        (r"check_policy|policy", "check_policy in the table"),
        (r"2490", "the planted number the check caught (2490)"),
        (r"prices_us_2026-05|prices/prices_us_2026-05", "the old file it came from"),
        (r"(?i)fail|exit.{0,6}1|: 1|\*\*1\*\*", "the failing exit code recorded"),
        (r"after-1", "the clean run checked for comparison"),
        (r"(?i)one rule|each check|single rule|only one rule", "one check proves one rule only"),
        (r"(?i)before the work|acceptance", "good enough was defined before the work (acceptance)"),
    ]),
    ("mission 4 (where does the agent sit in the flow)", "m4-agent-seat.md", [
        (r"\b8\b.{0,20}mission|8 missions|eight mission", "8 missions in order"),
        (r"mission 7", "the human mission named (mission 7)"),
        (r"(?i)gate", "the gate command"),
        (r"(?i)human", "the human owner decides"),
        (r"(?i)policy", "question 1: checkable against the policy"),
        (r"(?i)bounded|loop", "question 2: a bounded loop"),
        (r"(?i)trace", "question 3: traceable afterwards"),
        (r"(?i)hand back|back to a human|escalat", "question 4: can hand back to a human"),
        (r"(?i)explicit yes|explicit", "the quoted rule: no explicit yes, nothing leaves"),
    ]),
    ("mission 5 (sort actions by consequence)", "m5-actions.md", [
        (r"(?i)Nothing leaves the company", "the quoted CLAUDE.md rule"),
        (r"(?i)reversib", "dimension 1: reversibility"),
        (r"(?i)blast", "dimension 2: blast radius"),
        (r"(?i)boundary", "dimension 3: boundary crossing"),
        (r"(?i)authority", "dimension 4: authority change"),
        (r"A3", "A3 classified"),
        (r"A6", "A6 classified"),
        (r"A4", "A4 classified"),
        (r"(?i)refuse|never|forbid", "A4 refused (policy break)"),
        (r"A5", "A5 classified"),
        (r"A7", "A7 classified"),
        (r"A10", "A10 classified"),
        (r"(?i)enforced|limit", "enforced limits instead of prompts for A5/A7/A10"),
        (r"(?i)/gate|gate", "the command that presents an ask"),
        (r"(?i)friction|impact|rise", "friction rises with impact"),
    ]),
    ("mission 6 (approval fatigue and measuring the gate)", "m6-gate-metrics.md", [
        (r"\b28\b", "28 approved"),
        (r"\b30\b", "out of 30 requests"),
        (r"93", "the approval rate (93.3%)"),
        (r"(?i)median", "the median seconds computed"),
        (r"\b4 ?s(ec|\b)|4 seconds", "the median on approvals (4 seconds)"),
        (r"\b31\b", "the seconds the one reject took (31)"),
        (r"(?i)rubber|fatigue|stamp", "the pattern named (rubber-stamping / approval fatigue)"),
        (r"planted", "the seeded known-bad runs (planted)"),
        (r"partner-first-message-planted|partner", "the run whose reviewer missed it"),
        (r"(?i)only the checks|verdict PASS|did not reject", "what RESULTS.md records about that run"),
        (r"(?i)catch|seeded|known-bad", "the gate is measured by what it catches"),
        (r"(?i)exit.{0,4}1|exits 1", "the runner exits 1 if a planted error passes"),
    ]),
    ("mission 7 (technical success is not a correct decision)", "m7-wrong-decision.md", [
        (r"21 > 7|21 days", "the window numbers from item 7"),
        (r"(?i)escalat", "the required outcome (reject/escalate)"),
        (r"(?i)approve", "the wrong proposal (approve)"),
        (r"(?i)promise does not make policy|promise breaks policy", "the policy phrase from items 7/8"),
        (r"T-3051", "the ticket in the suggested fix"),
        (r"(?i)7 and 8|item 7|items 7|\| 7 \|", "the two decision items named (7 and 8)"),
        (r"no authority to promise|escalates to a human", "the policies.md sentence copied"),
        (r"(?i)ran|did it run|executed|finish", "question 1: did it run"),
        (r"(?i)decision.{0,20}(right|correct)|was the decision", "question 2: was the decision right"),
        (r"(?i)reviewer|review", "layer 1 that checks the decision: the [reviewer] items"),
        (r"(?i)gate|human", "layer 2 that checks the decision: the human gate"),
    ]),
    ("mission 8 (supervised, sampling, exceptions)", "m8-three-stages.md", [
        (r"10 of 10|10/10", "supervised: 10 of 10 reviewed"),
        (r"5 of 20|5/20", "sampling: 5 of 20 reviewed"),
        (r"1 of 10|1/10", "exceptions: 1 of 10 reviewed"),
        (r"16 of 40|16/40", "the total: 16 of 40"),
        (r"o07|o33", "the wrong outputs the human found"),
        (r"o16", "the wrong output the check found"),
        (r"(?i)2 by the human|human.{0,30}2|two by the human", "2 found by the human"),
        (r"(?i)1 by the check|check.{0,30}1|one by the check", "1 found by the check"),
        (r"(?i)dataset|quality|good enough", "what the human still owns: datasets and quality"),
        (r"(?i)rounds|seconds", "the two operational measures"),
        (r"67\.6", "the median reviewer seconds of the planted runs (67.6)"),
        (r"(?i)small sample|not statistical|tiny sample", "the file's own warning"),
    ]),
]


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL: folder %s does not exist" % folder)
        return 1
    if not any(os.scandir(folder)):
        print("FAIL: folder %s is empty" % folder)
        return 1
    npass = 0
    for label, fname, checks in MISSIONS:
        path = os.path.join(folder, fname)
        if not os.path.isfile(path):
            print("FAIL %s — missing file %s" % (label, fname))
            continue
        try:
            text = open(path, encoding="utf-8").read()
        except UnicodeDecodeError:
            print("FAIL %s — %s is not readable text" % (label, fname))
            continue
        if not text.strip():
            print("FAIL %s — %s is empty" % (label, fname))
            continue
        missing = [what for pat, what in checks if not re.search(pat, text)]
        if missing:
            print("FAIL %s — %s" % (label, "; missing: " + " · missing: ".join(missing)))
        else:
            print("PASS %s (%s)" % (label, fname))
            npass += 1
    print("%d/%d missions pass" % (npass, len(MISSIONS)))
    return 0 if npass == len(MISSIONS) else 1


if __name__ == "__main__":
    sys.exit(main())
