#!/usr/bin/env python3
"""check_s02 — scores the session 02 missions (brief and acceptance criteria).

usage: python3 check_s02.py <path-to-your-s02-folder>

Every deliverable must exist, be non-empty, and hold the numbers and phrases
from the Answer standard of its mission in EXERCISE.md.
Exit: 0 = all missions pass. 1 = a missing or empty folder, or any mission failed.
"""
import os
import re
import sys

# (mission label, file, [(regex on the whole text, what it proves)])
MISSIONS = [
    ("mission 1 (the contradiction pair)", "m1-contradiction.md", [
        (r"R2", "the first rule of the pair (R2)"),
        (r"R5", "the second rule of the pair (R5)"),
        (r"back order", "the words they disagree about (back order)"),
        (r"(?i)conflict|contradic|both cannot|can not both|cannot both",
         "the sentence that says both cannot hold together"),
    ]),
    ("mission 2 (conflict against gap)", "m2-gap.md", [
        (r"R1", "the shipping rule (R1)"),
        (r"R2", "the fraud-hold rule (R2)"),
        (r"packed", "the uncovered state packed"),
        (r"shipped", "the uncovered state shipped"),
        (r"returned", "the uncovered state returned"),
        (r"(?i)gap|uncovered|no rule|not covered", "the gap named as a gap"),
        (r"(?i)owner|user", "the only oracle (the user / the owner)"),
        (r"(?i)ask", "the ending: ask the user"),
    ]),
    ("mission 3 (spec or no spec)", "m3-spec-or-not.md", [
        (r"T1", "task T1"),
        (r"T2", "task T2"),
        (r"T3", "task T3"),
        (r"T4", "task T4"),
        (r"T5", "task T5"),
        (r"T6", "task T6"),
        (r"(?i)infer|from the work itself", "the rule: only what cannot be inferred"),
        (r"(?i)spec", "the word spec"),
    ]),
    ("mission 4 (the five parts)", "m4-five-parts.md", [
        (r"775", "the word count of the spec (775)"),
        (r"(?i)intent|\bGoal\b", "the intent part (the Goal section)"),
        (r"(?i)acceptance", "the acceptance criteria part"),
        (r"(?i)constraint", "the constraints part"),
        (r"(?i)out of scope", "the out of scope part"),
        (r"task\.md", "where the worked example lives (task.md)"),
        (r"1 of 3|1/3", "before the fix: 1 of 3 runs passed their first version"),
        (r"3 of 3|3/3", "after the fix: 3 of 3 runs passed their first version"),
    ]),
    ("mission 5 (rule in words, WHEN/SHALL)", "m5-rules.md", [
        (r"5 L", "the wrong headline quoted (Atlas Digital Air Fryer 5 L)"),
        (r"(?i)no source|no check", "the reason: no source and no check line"),
        (r"WHEN", "a WHEN (count them: at least 2)"),
        (r"SHALL", "a SHALL (count them: at least 2)"),
        (r"(?i)login|easy|fast", "criteria C2 rewritten"),
        (r"(?i)form|validat|email", "criteria C3 rewritten"),
    ]),
    ("mission 6 (vague against verifiable)", "m6-verifiable.md", [
        (r"(?i)\b10\b", "10 numbered items"),
        (r"(?i)\b6\b", "6 tagged [auto]"),
        (r"(?i)\b4\b", "4 tagged [reviewer]"),
        (r"\[auto\]", "the [auto] tag quoted"),
        (r"\[reviewer\]", "the [reviewer] tag quoted"),
        (r"headline numbers", "the words item 5 gained"),
        (r"(?i)tone|exaggerat", "the human item (the tone, item 6)"),
        (r"(?i)before the work", "criteria are written before the work"),
    ]),
    ("mission 7 (the executor does not grade itself)", "m7-checks.md", [
        (r"good_report\.md", "the good report in the table"),
        (r"bad_report\.md", "the bad report in the table"),
        (r"check_policy", "check_policy in the table"),
        (r"check_old_refs|old_refs", "check_old_refs in the table"),
        (r"check_claims|claims", "check_claims in the table"),
        (r"check_numbers|numbers", "check_numbers in the table"),
        (r"(?i)PASS|exit 0|: 0", "a passing result recorded"),
        (r"(?i)FAIL|exit 1|: 1", "a failing result recorded"),
        (r"(?i)separate|outside|not.*own|cannot grade|can not grade",
         "the answer: the checks run outside the executor"),
        (r"(?i)diff|full (repository|repo)|whole (repository|repo)|company/",
         "the answer: the reviewer sees the full repository, not the diff"),
    ]),
    ("mission 8 (Given-When-Then)", "m8-gwt.md", [
        (r"Given", "a Given"),
        (r"When", "a When"),
        (r"Then", "a Then"),
        (r"(?i)500|24|20", "a number from the practice facts (500 / 24 / 20)"),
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
