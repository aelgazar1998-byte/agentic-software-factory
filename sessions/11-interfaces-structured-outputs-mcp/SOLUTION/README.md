# Session 11 — how this solution was produced

Every deliverable in `s11/` was produced by actually running the commands against the repo, from the repo root. The commands and their outputs, mission by mission. Nothing is quoted from memory.

## Mission 1 — asking nicely vs constraining (`t01-ask-nicely-vs-constrain.md`)

```
python3 sessions/11-interfaces-structured-outputs-mcp/tools/scan_logs.py .
# files=22 total_lines=337 bad_json=0 missing_contract_key=0
```

Then the second log line of `runs/2026-12-03-weekly-report-1/log.jsonl` was copied to `s11/log_doctored.jsonl` and its `seconds` key renamed to `secnds`:

```
python3 sessions/11-interfaces-structured-outputs-mcp/tools/scan_logs.py s11/log_doctored.jsonl
# files=1 total_lines=1 bad_json=0 missing_contract_key=1
```

## Mission 2 — mask the tokens yourself (`t02-mask-simulator.md`)

```
python3 sessions/11-interfaces-structured-outputs-mcp/tools/mask_sim.py
# vocabulary: 42 tokens ... RESULT: generated {"value":"-4.5"} in 16 steps —
# 0 schema-violating outputs possible ...
```

The whole step table is pasted in the deliverable.

## Mission 3 — schema, shape, truth (`t03-schema-shape-truth.md`)

```
python3 sessions/11-interfaces-structured-outputs-mcp/tools/check_orders.py company/orders.csv 100
# rows validated=100 violations=0
head -1 company/orders.csv > s11/orders_doctored.csv
sed -n '2,11p' company/orders.csv | sed '5s/,2490,/,999,/' >> s11/orders_doctored.csv
python3 sessions/11-interfaces-structured-outputs-mcp/tools/check_orders.py s11/orders_doctored.csv 10
# rows validated=10 violations=0
grep ATL-WM-105 company/prices_us.csv
# ATL-WM-105,2990,2026-11-01      ->  2990 - 999 = 1991 USD understated per unit
wc -l < runs/2026-12-03-weekly-report-1/log.jsonl
# 12                              ->  0.99^12 = 88.6%
```

## Mission 4 — examples and prompt structure (`t04-prompt-structure.md`)

```
wc -l factory/skills/weekly-report/SKILL.md          # 32
grep -ci example factory/skills/weekly-report/SKILL.md   # 0
grep -c '^## ' factory/skills/weekly-report/SKILL.md     # 5
grep 'check:' runs/2026-12-03-weekly-report-1/numbers.md | sed -n '2p'
# check: finance/month_close.csv 2026-10 revenue_us_usd=25841020
diff factory/skills/weekly-report/SKILL.md s11/weekly-report-annotated.md   # 32a33,41 (9 lines added)
```

## Mission 5 — the tool contract (`t05-tool-contract.md`)

```
python3 mcp/test_company_door.py      # Ran 11 tests ... OK
wc -l company/orders.csv              # 6001 company/orders.csv
```

The three tool names and arguments were read from the TOOLS list in `mcp/company_door.py`.

## Mission 6 — errors are prompts (`t06-errors-are-prompts.md`)

```
python3 mcp/company_door.py < s11/ask_refusal.jsonl
# {"jsonrpc": "2.0", "id": 2, "result": {"content": [{"type": "text", "text":
#  "🚫 refused: prices/prices_us_2026-05.csv is marked status=old (last updated 2026-05-01), reason: ... — look for the current version instead (search or list_files)."}], "isError": true}}
python3 - <<'PY'
import json; d=json.load(open('company/index.json')); fs=d['files']
print(len(fs), sum(1 for v in fs.values() if v['status']=='old'),
      sum(1 for v in fs.values() if v['status']=='current'))
# 24 3 21
PY
```

## Mission 7 — skills are folders (`t07-skills-folders.md`)

```
wc -l factory/skills/offer-page/*     # 8+41+32+16+16+3+2 = 118
ls checks/check_*.py | wc -l          # 6
```

The quoted script-ordering line is step 2 of `factory/skills/weekly-report/SKILL.md` (line 19).

## Mission 8 — MCP by hand (`t08-mcp-by-hand.md`)

```
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' > s11/ask_door.jsonl
python3 mcp/company_door.py < s11/ask_door.jsonl > s11/door_out.jsonl   # 2 reply lines
# protocolVersion 2024-11-05, serverInfo company_door 1.0.0, 3 tools declared
```

## Files in this folder

- the eight mission deliverables `t01…t08`
- `orders_doctored.csv`, `log_doctored.jsonl` — the doctored practice copies (mission 1 and 3)
- `weekly-report-annotated.md` — the skill copy with the example + final reminder (mission 4)
- `ask_door.jsonl`, `door_out.jsonl`, `ask_refusal.jsonl` — the hand-driven JSON-RPC exchanges (missions 6 and 8)

Score it: `python3 sessions/11-interfaces-structured-outputs-mcp/check_s11.py <this s11 folder>` — all eight PASS.
