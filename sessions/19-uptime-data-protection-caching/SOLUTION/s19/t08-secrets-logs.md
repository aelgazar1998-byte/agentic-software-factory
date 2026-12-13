# t08 — no secrets in the code, safe logs

## Script output (the real repo, read-only)

```
files scanned: 76
secret-like matches: 0
log entries total: 337
result counts: {"passed": 170, "planted": 8, "rejected": 33, "sent": 109, "waiting": 16, "worker wrote a runner file": 1}
entries carrying an email-like string: 0
entries carrying a token-like string: 0
```

The scan covered `company/`, `factory/`, `checks/` and `mcp/` (76 files, `__pycache__` and `.pyc` skipped) for sk- keys, AKIA keys, ghp_ tokens, slack tokens, api keys set with `=` or `:`, and hard-coded passwords — and found none of them. The log numbers come from the 22 `log.jsonl` files, one inside every saved run folder.

## The two repo rules that keep it that way

1. Keys live in `.env` — you type the values by hand; the setup tool inventories and applies choices but never touches a key's value.
2. `.gitignore` keeps `.env` out of git entirely — the file is ignored, so a commit can never carry it.

## The verbatim line from the planted run

From `runs/2026-12-03-offer-page-planted-1/check-v1.txt`:

```
FAIL — old data in the output:
```

(The planted trap was `old-price`; `planted.md` records: `- 2026-12-03 — tools/plant.py planted: old-price (output: v1.md)`.)

## Why the rejection being IN the log is the good news

33 of the 337 entries carry result=rejected — the failures are visible, counted, and attributable (who, to, what, why, result, seconds, sha256). The planted error was seen and refused before leaving. The dangerous log is the silent one: the talk's lesson is that missing logs are themselves a risk — failed login attempts and rejected outputs must be logged or a credential-stuffing wave and a planted error both pass unnoticed. And this log leaks nothing while doing it: 0 email-like strings, 0 token-like strings — the log records events and file fingerprints, never secrets.
