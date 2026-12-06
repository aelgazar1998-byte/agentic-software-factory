#!/usr/bin/env python3
"""check_s06 — scores the session 06 missions (QC and evals).

usage: python3 check_s06.py <path-to-your-s06-folder>

Every deliverable must exist, be non-empty, and hold the numbers and phrases
from the Answer standard of its mission in EXERCISE.md.
Exit: 0 = all missions pass. 1 = a missing or empty folder, or any mission failed.
"""
import os
import re
import sys

# (mission label, file, [(regex on the whole text, what it proves)])
MISSIONS = [
    ("mission 1 (the three error types and the verdict)", "m1-verdict.md", [
        (r"(?i)exaggerat", "the first error type named (exaggeration)"),
        (r"(?i)fact error", "the second error type named (fact error)"),
        (r"(?i)inference error", "the third error type named (inference error)"),
        (r"level 1", "the level that blocks exaggeration"),
        (r"level 2", "the level that blocks fact errors"),
        (r"level 3", "the level that blocks inference errors"),
        (r"[a-f0-9]{64}", "the 64-hex fingerprint of v1.md"),
        (r"9a84fe74f81799b87d8a649d25be3773ccbb9ae8c14dd9fcb5995159e0ab0b61",
         "the fingerprint matches the sha256 in log.jsonl"),
        (r"PASS", "the check_run.py verdict (PASS)"),
        (r"(?i)artifact verified", "the allowed ending: artifact verified"),
        (r"(?i)not an answer|not accepted|is not enough|not a verdict",
         "why 'done' alone is not an accepted ending"),
    ]),
    ("mission 2 (control totals and the third agent)", "m2-compare.md", [
        (r"(?i)control total", "the anchor named: the control total"),
        (r"13,240|13240", "September control total (13,240)"),
        (r"10,400|10400", "October control total (10,400)"),
        (r"12,870|12870", "November control total (12,870)"),
        (r"7,560|7560", "what A says for T-302 (7,560)"),
        (r"7,650|7650", "what B and the source say for T-302 (7,650)"),
        (r"(?i)social ads", "the source note for T-201 (social ads)"),
        (r"(?i)search ads", "the wrong note B wrote (search ads)"),
        (r"2026-10-02", "the date that decides where T-203 belongs"),
        (r"15,150|15150", "B September total before resolving (15,150)"),
        (r"8,490|8490", "B October total before resolving (8,490)"),
        (r"12,780|12780", "A November total before resolving (12,780)"),
        (r"(?i)never see|without seeing|cannot see|can not see|independen",
         "the sentence: the extractors must never see each other's work"),
    ]),
    ("mission 3 (the cold reviewer)", "m3-cold-review.md", [
        (r"(?i)renews automatically", "Clause 3 quoted (renews automatically)"),
        (r"(?i)30 days", "the notice window (30 days)"),
        (r"(?i)measured", "the tag for C1 and C4 (measured)"),
        (r"(?i)assumption", "the tag for C2 (assumption)"),
        (r"(?i)checked against the source", "the tag for C3 (checked against the source)"),
        (r"(?i)do not send", "the litigator verdict (do not send)"),
        (r"(?i)2027-11-30|2027", "the renewed end date (2027-11-30)"),
        (r"(?i)deleted|removed|stale", "why the self-audit passed (the stale deleted note)"),
        (r"(?i)cold", "the cold reviewer named"),
    ]),
    ("mission 4 (fan-out on the real books)", "m4-reconcile.md", [
        (r"(?i)\b18\b", "18 invoices"),
        (r"8,159,490|8159490", "the total billed (8,159,490)"),
        (r"8,135,490|8135490", "the PO control total (8,135,490)"),
        (r"24,000|24000", "the difference (24,000 USD)"),
        (r"INV-3110", "the invoice that causes it (INV-3110)"),
        (r"PO-2081", "its purchase order (PO-2081)"),
        (r"2,350|2350", "the billed unit cost (2,350)"),
        (r"2,150|2150", "the ordered unit cost (2,150)"),
        (r"(?i)control total", "the control total named"),
        (r"(?i)\b100\b", "the received quantity (100 of 120)"),
    ]),
    ("mission 5 (a script instead of a paragraph)", "m5-script.md", [
        (r"check_numbers", "the deciding command (checks/check_numbers.py)"),
        (r"good_report", "run on the good report"),
        (r"bad_report", "run on the bad report"),
        (r"(?i)exit(s|ed)? 0|exit code 0|: 0", "the good report exits 0"),
        (r"(?i)exit(s|ed)? 1|exit code 1|: 1", "the bad report exits 1"),
        (r"(?i)exits? 0|exit code 0", "the outcome line: done when the command exits 0"),
        (r"(?i)not deterministic|non-deterministic",
         "the sentence: the model is not deterministic"),
        (r"(?i)please|pleasing|confabulat", "the sentence: it tries to please"),
    ]),
    ("mission 6 (the red pen)", "m6-red-pen.md", [
        (r"12,870|12870", "the control total the trace should have written"),
        (r"12,900|12900", "the invented value (12,900)"),
        (r"(?i)retry|repeat|three times|3 times", "the repeated failing step"),
        (r"(?i)wrong tool|browser", "the wrong tool"),
        (r"(?i)close enough", "the thought that turned 12,870 into 12,900"),
        (r"(?i)assertion", "the assertions list"),
        (r"(?i)yes/no|yes or no", "each assertion is a yes/no question"),
        (r"(?i)fingerprint|artifact verified", "the reply proves nothing (no fingerprint)"),
        (r"(?i)[Ll]ine (2|4|6|11|12|14)", "flaws carry line numbers"),
    ]),
    ("mission 7 (the rubric and kappa)", "m7-kappa.md", [
        (r"(?i)kappa", "Cohen's kappa computed"),
        (r"(?i)0\.2\b|0\.20\b|= 0\.2", "kappa equals 0.2"),
        (r"(?i)6 of 10|6/10|60", "agreement on 6 of 10 samples"),
        (r"S5", "disagreement S5"),
        (r"S6", "disagreement S6"),
        (r"S8", "disagreement S8"),
        (r"S9", "disagreement S9"),
        (r"(?i)ambigu", "kappa 0.2 means the criterion is ambiguous"),
        (r"(?i)anchor", "fix 1: rewrite the criterion with anchors"),
        (r"(?i)reason", "fix 2: the reason behind every score"),
        (r"(?i)ceiling", "human agreement is the ceiling"),
        (r"(?i)degradat", "the degradation test (idea 18)"),
        (r"(?i)only the S1|only S1|exactly the S1|only.*S1.*verdict",
         "only the S1 verdict moves"),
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
