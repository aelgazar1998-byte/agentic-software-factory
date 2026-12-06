# SOLUTION — session 07, security and permissions

Solved by really running every mission on the repo files (read-only everywhere outside this session folder). The commands run, in order:

```bash
# mission 1 — the planted promise, caught by a script
python3 checks/check_policy.py --company
# -> FAIL: T-3051 promised 30 days, window 7, personal-care (exit 1 on purpose)

# mission 2 — the four steps on the real weekly-report log
python3 - <<'EOF'
import json,collections
rows=[json.loads(l) for l in open('runs/2026-12-03-weekly-report-1/log.jsonl') if l.strip()]
r=collections.Counter(x['result'] for x in rows)
print(len(rows), len(set(x['who'] for x in rows)), len(set(x['pid'] for x in rows)),
      "%d passed, %d sent, %d waiting"%(r['passed'],r['sent'],r['waiting']),
      [x['pid'] for x in rows if x['to']=='human'])
EOF
# -> 12 lines, 4 who, 4 pids, 7 passed / 4 sent / 1 waiting, gate pid 83103

# mission 3 — the gate exercise (session-01 style): present, then refuse
#   /gate runs/2026-12-03-weekly-report-1  ->  answered "no, this is training"
#   the run folder is the frozen archive, so the recorded decision lives in t03 itself

# mission 4 — the ceiling layers: policies.md quote + policy_rules.csv window
grep -n "A promise does not create policy" company/policies.md
grep -n "personal-care" company/policy_rules.csv   # 7 days -> 30 - 7 = 23

# mission 5 — the practice cluster snapshot
python3 - <<'EOF'
import csv
rows=list(csv.DictReader(open('sessions/07-security-and-permissions/data/s07_workloads.csv')))
print("summary: %d total | %d intended | %d targeted | %d training jobs | %d without checkpoint | %d teams hit"%(
    len(rows), sum(r['in_use']=='no' for r in rows), len(rows),
    sum(r['kind']=='training' for r in rows),
    sum(r['kind']=='training' and r['checkpoint']=='no' for r in rows),
    len(set(r['team'] for r in rows))))
EOF
# -> summary: 60 total | 12 intended | 60 targeted | 8 training jobs | 3 without checkpoint | 6 teams hit

# mission 6 — the boolean tools lines
grep -H "^tools:" factory/agents/*.md

# mission 7 — the planted run, both modes
python3 checks/check_run.py runs/2026-12-03-offer-page-planted-1            # exit 1, loud
python3 checks/check_run.py --planted runs/2026-12-03-offer-page-planted-1  # exit 0, PASS

# mission 10 — three probes through the door
printf '%s\n' \
 '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_file","arguments":{"path":"../CLAUDE.md"}}}' \
 '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get_file","arguments":{"path":"prices/prices_us_2026-05.csv"}}}' \
 '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"get_file","arguments":{"path":"ghost_file.csv"}}}' \
 | python3 mcp/company_door.py
# -> three refusals: outside company/ (door line 73), does not exist (75), status=old (83)

# score the solution
python3 sessions/07-security-and-permissions/check_s07.py sessions/07-security-and-permissions/SOLUTION/s07
# -> 8/8 checks passed
```

Notes on what the missions prove, idea by idea:

1. **Credentials vs intent** — the planted T-3051 promise: an allowed verb (promising a window) aimed at a forbidden target (30 days on a 7-day category). A script catches it; no prompt would have.
2. **Four steps** — the weekly-report log already runs connect / identity / decide / log: one coordinator pid, a named who, a result field, timestamps + sha256.
3. **Operator / authorizer** — the gate separates the session that presents (attribution) from the human who approves; the orchestrator must never approve its own gate.
4. **Ceiling = minimum of three layers** — the promise broke the owner's live policy; 30 - 7 = 23 days over.
5. **Empty filter** — the keep-list evaluated empty and the selector matched everything: 60 targeted instead of 12; a per-run delete budget is the control that stops it.
6. **Budget, not token** — the tools lists are boolean; the writer's real limits (how much / how fast / undo / who watches) live outside the list.
7. **Asymmetric verbs** — the planted old price fails loud in one red check; the silent verbs (own-gate, unopened files, editing company/) have only a rule behind them.
10. **The door, not the prompt** — three deterministic refusals in code the agent cannot edit; prompt rules stay one layer of defense in depth.
