# Mission 6 — errors are prompts, and curate

## 1. Trigger the refusal by hand

`s11/ask_refusal.jsonl` (initialize, then tools/call):

```
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get_file","arguments":{"path":"prices/prices_us_2026-05.csv"}}}
```

```
python3 mcp/company_door.py < s11/ask_refusal.jsonl
```

The refusal text, verbatim from the `text` field (isError: true):

```
🚫 refused: prices/prices_us_2026-05.csv is marked status=old (last updated 2026-05-01), reason: cancelled price list (May) — closed on 2026-10-01. None of its prices is approved; ATL-WM-105 was 2490 there, the approved price is now 2990. — look for the current version instead (search or list_files).
```

## 2. Judged as "errors are prompts"

The agent never sees HTTP 400 — the door returns the error as text into the agent's context, and this text does everything the talks ask of an actionable error:

- **Names the offending input:** the exact path `prices/prices_us_2026-05.csv`.
- **Gives the reason:** status=old, last updated 2026-05-01, and the business reason (cancelled price list; ATL-WM-105 was 2490 there, approved price now 2990).
- **Points to the next step:** "look for the current version instead (search or list_files)" — the failure becomes the next action. Not scary, so the agent will not quarantine the tool; not vague like "invalid params".

## 3. The counts

- `company/index.json` registers **24 files**.
- **3 files with status old**: `prices/prices_us_2026-05.csv`, `pages/offer-fryer-2026-10.md`, `support/claim-cl-0914.md`.
- **21 files with status current.**
- The door exposes **3 tools** — far under the ~50-tools line where tool-choice quality starts dropping; the right size per the curate rule.

## 4. The curation sentence

Honest answer: nothing in this repo records real tool usage — `runs/*/log.jsonl` logs deliveries between roles, not door calls, so there is no transcript to prune with; the door would need to append one usage line per call (tool name, arguments, hit/refusal) to its own log file, and then a curation pass could merge or cut tools the logs show nobody calling.
