# Mission 1 — from asking nicely to constraining

## 1. The scanner on the whole repo (from the repo root)

```
python3 sessions/11-interfaces-structured-outputs-mcp/tools/scan_logs.py .
```

last lines of the output:

```
files=22 total_lines=337 bad_json=0 missing_contract_key=0
contract keys (from CLAUDE.md): who, to, what, why, result, seconds
all keys seen in the logs: attempts, caught_by, end, exit_code, pid, result, seconds, sha256, start, to, what, who, why
```

Every one of the 337 delivery lines in the 22 run folders carries the full contract: who, to, what, why, result, seconds. Zero bad JSON, zero missing keys.

## 2. The experiment: what a politely-asked model lets slip

I copied the second log line of `runs/2026-12-03-weekly-report-1/log.jsonl` into `s11/log_doctored.jsonl` and renamed its `"seconds"` key to `"secnds"` — the kind of near-miss a model produces when the format is only requested, not enforced:

```
python3 sessions/11-interfaces-structured-outputs-mcp/tools/scan_logs.py s11/log_doctored.jsonl
```

```
files=1 total_lines=1 bad_json=0 missing_contract_key=1
contract keys (from CLAUDE.md): who, to, what, why, result, seconds
all keys seen in the logs: attempts, end, exit_code, pid, result, secnds, sha256, start, to, what, who, why
```

The line still parses as valid JSON (`bad_json=0`) — JSON validity was never the problem. The contract key `seconds` is gone and only the check notices, after generation.

## 3. The two sentences

**Suggesting vs constraining:** asking nicely ("please return JSON with who, to, what, why, result, seconds") is a suggestion the model can honor or approximate — the `secnds` experiment shows the failure survives JSON validity, and here it was caught only by a checker that runs after generation; constraining means the format is enforced on generation itself, so the model doesn't have to be asked nicely at all.

**Today's answer:** on the current OpenAI Responses API you pass `text.format` with type `json_schema` and a standard JSON Schema, and the `"strict": true` line is what turns that description into a real constraint inside inference instead of a validation after the fact (the old `json_object` mode guarantees valid JSON but not schema match — the talks rate it "don't use" for work that needs a fixed shape).
