#!/usr/bin/env python3
"""check_numbers — the numbers come from the files, not from the head.

Mode 1:  python3 checks/check_numbers.py --company
         checks the company/ files themselves with the company_rules rules (the planted
         wrong cell shows up). Expected to fail (exit 1) — because problems were planted
         on purpose in the data, and that is the proof the check works.

Mode 2:  python3 checks/check_numbers.py <output-file-or-folder>
         finds the check lines the analyst wrote:
             check: <file.csv> <key> <col>=<value>
         and recomputes from company/ with the same company_rules rules. A number that is
         not derived → exit 1.
         The key = the first column, or key1@key2 when the file has a double key
         (stock: sku@warehouse).
         Not a single check line → exit 1 (an output with numbers and no proof).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import company_rules  # noqa: E402

CHECK_LINE = re.compile(r"^\s*check:\s*(\S+\.csv)\s+(\S+)\s+(\w+)=(-?[\d.]+)\s*$", re.M)


def scan_output(target):
    files = []
    if os.path.isdir(target):
        for dp, _, fns in os.walk(target):
            files += [os.path.join(dp, fn) for fn in sorted(fns) if fn.endswith((".md", ".txt"))]
    else:
        files = [target]
    text = ""
    for p in files:
        try:
            with open(p, encoding="utf-8") as f:
                text += f.read() + "\n"
        except OSError as e:
            return ["cannot read %s: %s" % (p, e)]
    lines = CHECK_LINE.findall(text)
    if not lines:
        return ["no check line of the form check: <file.csv> <key> <col>=<number> — numbers without proof."]
    problems = []
    ok = 0
    for csv_name, key, col, stated in lines:
        if ".." in csv_name or csv_name.startswith("/") or not csv_name.endswith(".csv"):
            problems.append("check: %s — path not allowed (relative paths inside company/ only)." % csv_name)
            continue
        row = company_rules.keyed_rows(csv_name).get(key)
        if row is None:
            problems.append("check: %s — no row with key %s." % (csv_name, key))
            continue
        exp = company_rules.expected_value(csv_name, row, col)
        stated_n = float(stated)
        if exp is None:
            exp_raw = company_rules._num(row.get(col))
            if exp_raw is not None and abs(exp_raw - stated_n) < 0.01:
                ok += 1      # a column copied from the file as-is (an approved price, for example) — matches on read
            else:
                problems.append("check: %s %s %s=%s — this column has no computation rule and its value in the file does not match."
                                % (csv_name, key, col, stated))
        elif abs(exp - stated_n) < 0.01:
            ok += 1
        else:
            problems.append("check: %s %s %s=%s — recompute gave %.0f. The number is not derived from the file."
                            % (csv_name, key, col, stated, exp))
    if ok == 0 and not problems:
        problems.append("every check line failed.")
    return problems


def main():
    args = sys.argv[1:]
    if not args:
        print("usage: check_numbers.py --company | <output-file-or-folder>")
        return 2
    problems = (company_rules.scan_company_problems() if args[0] == "--company"
                else scan_output(args[0]))
    if problems:
        print("FAIL — the numbers have a problem:")
        for p in problems:
            print("  - " + p)
        return 1
    print("PASS — every number is derived from company/ files via check lines.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
