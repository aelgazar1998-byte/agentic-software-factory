#!/usr/bin/env python3
# run.py -- run one agent task the honest way: check ACCEPT before, run the worker, check ACCEPT after.
# How to run: python3 run.py brief_good.txt --with 'python3 worker_offline.py'
import argparse, csv, os, shlex, shutil, subprocess, sys, time

CHECK_TMO, WORK_TMO = 60, 600
KEEP = ("run.py", "README.md", "worker_offline.py")

def die2(lines):
    for line in lines: print(line)
    print("spent: 0 tokens (worker never ran)")
    sys.exit(2)

def sh(cmd, stdin_text=None, tmo=CHECK_TMO):
    # Run one shell command, return (rc, output). Any failure reports as rc 1.
    try:
        p = subprocess.run(cmd, shell=True, input=stdin_text, text=True,
                           capture_output=True, timeout=tmo)
        return (0 if p.returncode == 0 else 1), (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return 1, "timeout after %ds" % tmo
    except OSError as e:
        return 1, str(e)

def first_tool(cmd):
    try: toks = shlex.split(cmd)
    except ValueError: return None
    return toks[0] if toks else None

ap = argparse.ArgumentParser(description="Check before, run worker, check after.")
ap.add_argument("brief", help="brief file with TASK, RESULT and ACCEPT lines")
ap.add_argument("--with", dest="worker", default="claude -p --permission-mode acceptEdits",
                help="worker command; the brief goes in on stdin")
args = ap.parse_args()

if not os.path.isfile(args.brief):
    die2(["missing file: %s" % args.brief])
text = open(args.brief, encoding="utf-8").read()
lines = text.splitlines()

# 1. The brief needs an ACCEPT line that is a real runnable command, not prose.
acc = next((l for l in lines if l.strip().startswith("ACCEPT:")), None)
reasons = []
if acc is None:
    reasons.append("reason: no ACCEPT line in %s" % args.brief)
else:
    cmd = acc.split(":", 1)[1].strip()
    tool = first_tool(cmd)
    if tool is None:
        reasons.append("reason: ACCEPT is not a runnable command: %s" % (cmd or "(empty)"))
    elif not shutil.which(tool):
        reasons.append("reason: ACCEPT is prose, not a command: %s" % cmd)
if "RESULT:" not in text:
    reasons.append("reason: no RESULT line in the brief")
if reasons:
    die2(["REJECTED"] + reasons)

# 2. The worker must exist before anything is touched.
tool = first_tool(args.worker)
if tool is None or not shutil.which(tool):
    die2(["missing tool: %s" % (tool or args.worker),
          "install it first, e.g. npm install -g @anthropic-ai/claude-code"])

# 3. Clean slate: remove the files the brief says the worker must produce.
targets = []
res = next((l for l in lines if l.strip().startswith("RESULT:")), None)
if res:
    for tok in res.split(":", 1)[1].replace(",", " ").split():
        if (os.path.basename(tok) == tok and tok not in (".", "..")
                and tok not in KEEP and not tok.startswith("brief_")):
            targets.append(tok)
removed = [t for t in targets if os.path.exists(t)]
for t in removed:
    os.remove(t)
    print("clean: removed %s (worker builds from zero)" % t)
if targets and not removed:
    print("clean: nothing to remove")

# 4. Before: the check must fail while the work is missing.
before, _ = sh(cmd)
print("before: rc=%d" % before)
if before == 0:
    print("passes before any work: the ACCEPT check proves nothing, fix it")
    sys.exit(2)

# 5. Run the worker with the brief on stdin.
wrc, wout = sh(args.worker, stdin_text=text, tmo=WORK_TMO)
head = wout.strip().splitlines()
if head: print("worker> %s" % head[0][:100])
print("worker: rc=%d" % wrc)

# 6. After: the same check must pass now, or the run failed.
after, _ = sh(cmd)
print("after: rc=%d" % after)
verdict = "DONE" if after == 0 else "FAILED"

new = not os.path.exists("ledger.csv")
with open("ledger.csv", "a", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    if new: w.writerow(["when", "brief", "worker", "before", "after", "verdict"])
    w.writerow([time.strftime("%Y-%m-%d %H:%M"), args.brief, args.worker, before, after, verdict])
rows = sum(1 for _ in open("ledger.csv")) - 1
print("ledger: row %d in ledger.csv" % rows)
print(verdict)
sys.exit(0 if after == 0 else 1)
