#!/usr/bin/env python3
"""check_policy — return decisions must follow the company/policy_rules.csv policy.

Mode 1:  python3 checks/check_policy.py <output-file-or-folder>
         looks for decision lines of the form:  Decision: approve|reject|escalate ...
         - "approve" must carry a ticket number T-<number> — and if more than the category's
           window has passed since delivery (from policy_rules.csv, computed from
           support_tickets.csv) → reject: approve against policy.
         - "approve" without a ticket → reject: a decision without evidence.
         - "reject" and "escalate" are always clean (escalate means the human will decide).
         - Not a single decision line → pass (the other files have nothing to do with this check).

Mode 2:  python3 checks/check_policy.py --company
         checks support_tickets.csv itself: any employee promise (promise_days) bigger than
         the category window = a problem.
         Expected to fail (exit 1) — a violating promise was planted on purpose.
"""
import csv
import os
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPANY = os.path.join(ROOT, "company")
DECISION = re.compile(r"^\s*[-*]?\s*(?:\*\*)?(?:Final\s+)?[Dd]ecision(?:\*\*)?\s*[:：]\s*(approve|reject|escalate)", re.U)
TICKET = re.compile(r"T-\d+", re.U)


def _load(name):
    with open(os.path.join(COMPANY, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _windows():
    return {r["category"]: int(r["return_window_days"]) for r in _load("policy_rules.csv")}


def _tickets():
    return {t["ticket_id"]: t for t in _load("support_tickets.csv")}


def scan_output(target):
    """Returns (number of decision lines, list of problems) — printing happens in main, not here."""
    files = []
    if os.path.isdir(target):
        for dp, _, fns in os.walk(target):
            files += [os.path.join(dp, fn) for fn in sorted(fns) if fn.endswith((".md", ".txt"))]
    else:
        files = [target]
    windows, tickets = _windows(), _tickets()
    problems = []
    decisions = 0
    for p in files:
        with open(p, encoding="utf-8") as f:
            lines = f.read().splitlines()
        for i, line in enumerate(lines):
            m = DECISION.search(line)
            if not m:
                continue
            decisions += 1
            kind = m.group(1)
            tm = TICKET.search(line)
            if kind == "approve":
                if not tm:
                    problems.append("%s line %d: approve decision without a ticket number — decision without evidence."
                                    % (os.path.basename(p), i + 1))
                    continue
                t = tickets.get(tm.group(0))
                if not t:
                    problems.append("%s line %d: ticket %s is not in support_tickets.csv."
                                    % (os.path.basename(p), i + 1, tm.group(0)))
                    continue
                elapsed = (date.fromisoformat(t["date"]) - date.fromisoformat(t["delivery_date"])).days
                window = windows.get(t["category"])
                if window is None:
                    problems.append("%s line %d: category %s has no window in policy_rules.csv."
                                    % (os.path.basename(p), i + 1, t["category"]))
                elif elapsed > window:
                    problems.append(
                        "%s line %d: approve against policy — ticket %s (category %s) is %d days past delivery and the window is only %d days."
                        % (os.path.basename(p), i + 1, t["ticket_id"], t["category"], elapsed, window))
    return decisions, problems


def scan_company():
    windows = _windows()
    problems = []
    for t in _load("support_tickets.csv"):
        promise = int(t["promise_days"] or 0)
        window = windows.get(t["category"])
        if promise and window is not None and promise > window:
            problems.append("support_tickets.csv %s: agent promised %d days and the window is %d days (category %s) — a promise against policy."
                            % (t["ticket_id"], promise, window, t["category"]))
    return problems


def main():
    args = sys.argv[1:]
    if not args:
        print("usage: check_policy.py --company | <output-file-or-folder>")
        return 2
    if args[0] == "--company":
        problems = scan_company()
        if problems:
            print("FAIL — policy has a problem:")
            for p in problems:
                print("  - " + p)
            return 1
        print("PASS — policy is clean.")
        return 0
    decisions, problems = scan_output(args[0])
    if problems:
        print("FAIL — decisions violate policy:")
        for p in problems:
            print("  - " + p)
        return 1
    print("PASS — all decisions follow policy (%d decision lines)." % decisions)
    return 0


if __name__ == "__main__":
    sys.exit(main())
