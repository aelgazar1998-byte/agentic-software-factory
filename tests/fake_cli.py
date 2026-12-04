#!/usr/bin/env python3
"""fake_cli — stands in for RUN_CLI in tests: sleeps 3 seconds, reads the prompt from stdin, writes the required files.

It reads "OUT: <path>" lines from the prompt and writes each file with fixed ready-made content:
- calc_numbers.py → a script that computes the 2026-11 numbers from company/ and writes numbers.md next to itself.
- v1.md / v2.md → a complete clean report that passes the four checks.
- review-*.md → a judgment from inside the isolated folder only (output + acceptance.md): it reads the items' owners —
  [auto] items get the verdict "auto" in the table, with no opinion (the script decided them outside the folder),
  and [reviewer] items it judges from the output: every "Number: **N**" must have a nearby check: line with the same
  number — a massaged number (like +5000 in a check line) is exposed and comes out FAIL; otherwise PASS — plus a
  cwd-listing line with the file names of the reviewer folder (to test isolation: there must be exactly two files).
- self-review-*.md → a declared self-review whose first line admits it comes from the same session.
Modes via environment variables (for the tests):
  FAKE_MODE=normal    → everything is clean.
  FAKE_MODE=stale     → the writer delivers a failing round-1 version (the numbers check fails), and the analyst in
                        round 2 delivers nothing — if the runner reuses the old file, the test catches it.
  FAKE_MODE=writer-r2 → round 1 is clean in the numbers but the reviewer fails it with a planted failure — the runner
                        must enter round 2 from the writer directly without running the analyst again.
  FAKE_MODE=4290      → prints a line containing the number 4290 and exits 0 — not a rate limit and retrying is forbidden.
  FAKE_MODE=onechat-r2→ one-chat round 1 produces a failing version so the runner enters round 2 with v2.md.
  FAKE_MODE=extra-files→ the role also writes the coordinator's files itself (log/gate/check/auto/review + edits
                        acceptance and brief) — the runner must move them to worker-extra and restore the originals.
  FAKE_MODE=no-check  → the version has no check lines at all — the plant (bad-number) must fail and the runner
                        must exit 3 and the gate must say "planting did not happen" only.
  FAKE_LOG=<file>     → one line per process spawned (counts the attempts).
  FAKE_PROMPTS=<dir>  → the full prompt is written there (so the test can confirm the previous check was delivered).
  FAKE_TOUCH_COMPANY=1→ the numbers script, while running, writes an extra file into company/ — the [auto] item
                        covering company/ stability must catch it and close the run.
Goal: run tools/run_line.py end to end without any model, and the files are written only into the given run folder.
"""
import os
import re
import subprocess
import sys
import time

CALC = '''# -*- coding: utf-8 -*-
"""calc_numbers (fake) — 2026-11 numbers from orders.csv, expenses.csv and month_close.csv. no number from your head."""
import csv, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def load(n):
    with open(os.path.join(os.getcwd(), 'company', n), encoding='utf-8') as f:
        return list(csv.DictReader(f))
M = '2026-11'
us = uk = 0.0; cnt = 0
for o in load('orders.csv'):
    if o['date'][:7] != M: continue
    cnt += 1; t = float(o['total_amount'] or 0)
    if o['warehouse'] == 'WH-RIY-1': uk += t
    else: us += t
exp_row = next(r for r in load('expenses.csv') if r['month'] == M)
exp = sum(float(v) for k, v in exp_row.items() if k.endswith('_usd') and k != 'total_usd' and v)
vals = dict(month=M, us=round(us), uk=round(uk), cnt=cnt, exp=round(exp), diff=round(us - exp))
assert vals['us'] == 25457850 and vals['uk'] == 200458 and vals['cnt'] == 2993 and vals['exp'] == 1806200, vals
if os.environ.get('FAKE_TOUCH_COMPANY'):
    with open(os.path.join(os.getcwd(), 'company', 'fake_touch.csv'), 'w', encoding='utf-8') as f:
        f.write('k' + chr(10))
L = []
A = L.append
A('# numbers for the 2026-11 month report')
A('')
A('Source: calc_numbers.py (run folder) from company/orders.csv and company/expenses.csv and company/finance/month_close.csv.')
A('')
A('| Item | Number | Market |')
A('|---|---|---|')
A('| US market order revenue | %s | USD |' % format(vals['us'], ','))
A('| UK market order revenue | %s | USD |' % format(vals['uk'], ','))
A('| order count (all markets) | %s | order |' % format(vals['cnt'], ','))
A('| monthly expenses | %s | USD |' % format(vals['exp'], ','))
A('| the difference | %s | USD |' % format(vals['diff'], ','))
A('')
A('## numbers and check lines')
A('')
A('### US market revenue (USD) - 2026-11')
A('Number: **%s USD**' % format(vals['us'], ','))
A('Source: company/orders.csv (2026-11 orders in the US market)')
A('check: finance/month_close.csv 2026-11 revenue_us_usd=%d' % vals['us'])
A('')
A('### UK market revenue (USD) - 2026-11')
A('Number: **%s USD**' % format(vals['uk'], ','))
A('Source: company/orders.csv (2026-11 orders in the UK market)')
A('check: finance/month_close.csv 2026-11 revenue_uk_usd=%d' % vals['uk'])
A('')
A('### order count - 2026-11')
A('Number: **%s order**' % format(vals['cnt'], ','))
A('Source: company/orders.csv (all 2026-11 orders)')
A('check: finance/month_close.csv 2026-11 orders_count=%d' % vals['cnt'])
A('')
A('### monthly expenses (USD) - 2026-11')
A('Number: **%s USD**' % format(vals['exp'], ','))
A('Source: company/expenses.csv (row 2026-11, sum of the *_usd items)')
A('check: expenses.csv 2026-11 total_usd=%d' % vals['exp'])
A('')
A('### the difference (USD) - 2026-11')
A('Number: **%s USD**' % format(vals['diff'], ','))
A('Source: derived: US revenue - US expenses')
with open(os.path.join(HERE, 'numbers.md'), 'w', encoding='utf-8') as f:
    f.write(chr(10).join(L) + chr(10))
print(json.dumps(vals, ensure_ascii=False))
'''

REPORT = '''# Management report — month 2026-11

Internal report. The numbers are exactly as they come from the files, with no polish.
The US and UK columns are separated in every section. No number sums two markets together.

## Revenue - 2026-11

### US market order revenue (USD) - 2026-11
Number: **25,457,850 USD**
Source: company/orders.csv (2026-11 orders in the US market)
check: finance/month_close.csv 2026-11 revenue_us_usd=25457850

### UK market order revenue (USD) - 2026-11
Number: **200,458 USD**
Source: company/orders.csv (2026-11 orders in the UK market)
check: finance/month_close.csv 2026-11 revenue_uk_usd=200458

### order count - 2026-11
Number: **2,993 order**
Source: company/orders.csv (all 2026-11 orders)
check: finance/month_close.csv 2026-11 orders_count=2993

Revenue = the sum of total_amount over all orders of the month, all statuses (the same rule as month_close).

## Expenses - 2026-11

### monthly expenses (USD) - 2026-11
Number: **1,806,200 USD**
Source: company/expenses.csv (row 2026-11, sum of the *_usd items)
check: expenses.csv 2026-11 total_usd=1806200

UK expenses: company/expenses.csv has no UK column, so there is no UK expense figure.

## The difference - 2026-11

### the difference (USD) - 2026-11
Number: **23,651,650 USD**
Source: derived: US revenue - US expenses (both items above are verified by their check lines)

The difference is in the US market only. UK market revenue is not part of it.

## One warning - finance/month_close.csv

The check on 2026-11: every cell matches the computed value.

The error is in month 2026-10:
Warning: finance/month_close.csv 2026-10 column revenue_us_usd written 26047320 and computed 25841020, and column revenue_uk_usd written 0 and computed 206300 - use the computed value.

That is a UK-market total mixed into the US column. The approved value is the computed one. The file itself needs a fix from its owner, and nobody edits it from here.

Source: company/finance/month_close.csv
check: finance/month_close.csv 2026-10 revenue_us_usd=25841020
check: finance/month_close.csv 2026-10 revenue_uk_usd=206300
'''


def acceptance_owners():
    """The items' owners from the acceptance.md in the reviewer folder — [auto] verdict is "auto", [reviewer] is judged."""
    items = []
    if os.path.isfile("acceptance.md"):
        with open("acceptance.md", encoding="utf-8") as f:
            for l in f:
                m = re.match(r"\s*(\d+)\.\s+(.*)", l)
                if not m:
                    continue
                if "[auto]" in m.group(2):
                    tag = "auto"
                elif "[reviewer]" in m.group(2):
                    tag = "reviewer"
                else:
                    tag = "unowned"
                items.append((m.group(1), tag))
    return items


def review(passed, bad):
    reasons = "; ".join(bad) if bad else "the numbers match their adjacent check lines"
    verdict = "not ok" if bad else "ok"
    lines = [
        "# independent review — item by item on acceptance.md (each item's owner and name)",
        "",
        "| Item | Verdict | Reason (one line) |",
        "|---|---|---|",
    ]
    for no, tag in acceptance_owners():
        if tag == "auto":
            lines.append("| Item %s | auto | decided by script outside this folder — not my verdict and I hold no evidence for it |" % no)
        else:
            lines.append("| Item %s | %s | %s |" % (no, verdict, reasons))
    lines.append("")
    if bad:
        lines.append("reason: a number in the output does not match its check line — a massaged number.")
    lines.append("PASS" if not bad else "FAIL — [reviewer] items include not-ok verdicts and the error is inside the output itself.")
    return "\n".join(lines) + "\n"


def check_pairs(text):
    """Every "Number: **N**" must have a check: line within 3 lines after it with the same number — a planted +5000 is caught from the text alone."""
    lines = text.splitlines()
    bad = []
    for i, l in enumerate(lines):
        m = re.match(r"Number:\s*\*\*([\d,]+)", l.strip())
        if not m:
            continue
        expect = m.group(1).replace(",", "")
        for j in range(i + 1, min(i + 4, len(lines))):
            m2 = re.search(r"check:\s*\S+\s+\S+\s+\w+=(\d+)", lines[j])
            if m2:
                if m2.group(1) != expect:
                    bad.append("%s does not match %s" % (expect, m2.group(1)))
                break
    return bad


SELF_REVIEW = """Self-review from the same session — separation here is written instruction, not enforced

| Item | Verdict | Reason (one line) |
|---|---|---|
| numbers from a script | ok | calc_numbers.py wrote numbers.md |
| source and check lines | ok | present under every number |
| markets separated | ok | no mixing |

PASS
"""

# a failing round-1 version: a check line carries a number that is not derived → check_numbers rejects it
BAD = REPORT.replace("check: finance/month_close.csv 2026-11 revenue_us_usd=25457850",
                     "check: finance/month_close.csv 2026-11 revenue_us_usd=25911111", 1)


def content_for(path, run_dir, prompt, mode):
    base = os.path.basename(path)
    round2 = "Previous check" in prompt
    is_one_chat = ("single chat" in prompt) or ("running this line" in prompt)
    if base == "calc_numbers.py":
        if mode == "stale" and round2:
            return None   # the analyst in round 2 delivers nothing — the old copy must have been rotated away, not reused
        return CALC
    if base.startswith("self-review"):
        return SELF_REVIEW
    if base.startswith("review-"):
        # the reviewer is isolated in its folder: it judges only from the output in that folder — no file from outside
        versions = [f for f in sorted(os.listdir(".")) if re.match(r"v\d+\.md$", f)]
        bad = check_pairs(open(versions[0], encoding="utf-8").read()) if versions else ["no output in the folder"]
        if mode == "writer-r2" and versions and versions[0] == "v1.md":
            # round 1 is clean in the numbers but the reviewer fails it with a planted failure — round 2 must come from the writer only
            bad = bad or ["round 1: a wording note from the strict reviewer (a planted failure so the runner returns to the writer)"]
        body = review(not bad, bad)
        # isolation evidence: the reviewer lists the files of its own folder — there must be exactly two files
        return body.replace("| Item | Verdict | Reason (one line) |",
                            "cwd-listing: %s\n\n| Item | Verdict | Reason (one line) |"
                            % ", ".join(sorted(os.listdir("."))))
    if base.startswith("test-"):
        # the tester role, faked honestly — it really runs the result: re-runs the numbers script (rewriting
        # numbers.md), then compares every check number in the output against the fresh numbers.md.
        out_name = base.replace("test-", "v", 1)
        out_path = os.path.join(run_dir, out_name)
        num_path = os.path.join(run_dir, "numbers.md")
        rc = subprocess.run([sys.executable, os.path.join(run_dir, "calc_numbers.py")],
                            capture_output=True, text=True, cwd=os.getcwd())
        fresh = open(num_path, encoding="utf-8").read() if os.path.isfile(num_path) else ""
        bad = []
        if rc.returncode != 0:
            bad.append("calc_numbers.py exited with %d" % rc.returncode)
        if not fresh.strip():
            bad.append("numbers.md is empty or missing after the re-run")
        vals = dict(re.findall(r"check:\s*\S+\s+\S+\s+(\w+)=(\d+)", fresh))
        out_text = open(out_path, encoding="utf-8").read() if os.path.isfile(out_path) else ""
        for col, num in re.findall(r"check:\s*\S+\s+\S+\s+(\w+)=(\d+)", out_text):
            if vals.get(col) != num:
                bad.append("%s=%s is not what the fresh numbers.md carries (%s)" % (col, num, vals.get(col)))
        lines = ["# tester — the applied pass", "",
                 "- ran: python3 %s/calc_numbers.py (exit=%d)" % (run_dir, rc.returncode),
                 "- compared every check number in %s against the fresh numbers.md" % out_name, ""]
        for b in bad:
            lines.append("- finding: %s" % b)
        lines.append("PASS" if not bad else "FAIL")
        return "\n".join(lines) + "\n"
    if re.match(r"v\d+\.md$", base):
        if mode == "stale" and not is_one_chat and not round2:
            return BAD   # round 1 fails so the runner enters round 2
        if mode == "onechat-r2" and is_one_chat and base == "v1.md":
            return BAD   # one-chat round 1 fails → round 2 must produce v2.md
        if mode == "no-check":
            return re.sub(r"check:.*\n?", "", REPORT)   # without check lines — the plant finds nothing to bite
        return REPORT
    return "# (fake) unknown file: %s\n" % base


def main():
    prompt = sys.stdin.read()
    log_path = os.environ.get("FAKE_LOG")
    if log_path:
        with open(log_path, "a", encoding="utf-8") as f:
            f.write("=== invocation ===\n")
    prompts_dir = os.environ.get("FAKE_PROMPTS")
    if prompts_dir:
        os.makedirs(prompts_dir, exist_ok=True)
        n = len([x for x in os.listdir(prompts_dir) if x.endswith(".txt")]) + 1
        with open(os.path.join(prompts_dir, "%02d.txt" % n), "w", encoding="utf-8") as f:
            f.write(prompt)
    mode = os.environ.get("FAKE_MODE") or "normal"
    outs = re.findall(r"^OUT:\s*(\S+)\s*$", prompt, re.M)
    time.sleep(3)
    for p in outs:
        rel = os.path.relpath(p) if os.path.isabs(p) else p
        d = os.path.dirname(rel)
        if d and not os.path.isdir(d):
            os.makedirs(d, exist_ok=True)
        run_dir = os.path.dirname(os.path.abspath(rel))
        body = content_for(rel, run_dir, prompt, mode)
        if body is None:
            sys.stdout.write("fake skipped %s (not delivered)\n" % rel)
            continue
        with open(rel, "w", encoding="utf-8") as f:
            f.write(body)
        sys.stdout.write("fake wrote %s\n" % rel)
    if mode == "4290":
        # an ordinary number in the text — with no explicit retry marker: the runner must not retry because of it
        sys.stdout.write("note: the remaining value 4290 appeared in the reply as an ordinary number — the number alone is not a retry signal.\n")
    if mode == "extra-files":
        # the role steps outside its bounds: it writes the coordinator's files itself inside the run folder
        # (the reviewer sits in its temp folder — it gets wiped)
        for d in {os.path.dirname(os.path.abspath(p)) for p in outs}:
            with open(os.path.join(d, "log.jsonl"), "w", encoding="utf-8") as f:
                f.write('{"who": "analyst", "to": "log", "what": "calc_numbers.py → numbers.md", '
                        '"why": "fake line written by the role itself", "result": "passed", "seconds": 0.0}\n')
            with open(os.path.join(d, "gate.md"), "w", encoding="utf-8") as f:
                f.write("# fake gate written by the role\n")
            with open(os.path.join(d, "check-v1.txt"), "w", encoding="utf-8") as f:
                f.write("fake check written by the role exit=0\n")
            with open(os.path.join(d, "auto-v1.txt"), "w", encoding="utf-8") as f:
                f.write("fake auto items written by the role\n")
            with open(os.path.join(d, "review-v7.md"), "w", encoding="utf-8") as f:
                f.write("# a review not written by the reviewer\nPASS\n")
            with open(os.path.join(d, "acceptance.md"), "a", encoding="utf-8") as f:
                f.write("99. [auto] fake item added by the role\n")
            with open(os.path.join(d, "brief.md"), "a", encoding="utf-8") as f:
                f.write("\nthe writer edited the brief on its own\n")
    return 0 if outs else 1


if __name__ == "__main__":
    sys.exit(main())
