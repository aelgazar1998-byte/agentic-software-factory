#!/bin/bash
# 10-decision.sh -- one table, one rule written out, one choice computed by that rule.
cd "$(dirname "$0")" || exit 1
. ./common.sh
"$PY" - <<'PY'
import json


def get(path):
    try:
        return json.load(open(path))
    except OSError:
        return None


names = [("before", "out/score2.json"), ("better prompt", "out/score3.json"),
         ("trained", "out/score8.json")]
rows, missing = [], []
for name, path in names:
    s = get(path)
    if s:
        rows.append((name, s["score"], s["prompt_tokens"], s["seconds"] / max(s["total"], 1)))
    else:
        missing.append(name)
print("The same 40 locked messages, three ways:")
print(f"  {'way':<15}{'right of 40':>13}{'prompt tokens':>15}{'sec/msg':>9}")
for n, sc, tk, sp in rows:
    print(f"  {n:<15}{sc:>13}{tk:>15}{sp:>9.1f}")
for n in missing:
    print(f"  {n:<15}- no number this time")
print()
print("The rule, written out: the most right answers wins; a tie goes to the way")
print("without training; if still tied, the shorter prompt wins.")
if missing:
    print("No choice this time: the rule needs all three ways. The story goes on.")
    raise SystemExit(0)
best = max(r[1] for r in rows)
cand = [r for r in rows if r[1] == best]
winner = min(cand, key=lambda r: (r[0] == "trained", r[2]))
print(f"THE CHOICE: {winner[0]} -- {winner[1]} of 40 right, {winner[2]} prompt tokens, "
      f"{winner[3]:.1f} s per message.")
if winner[0] == "better prompt":
    print("The better prompt won. No training was needed for this job.")
elif winner[0] == "trained":
    print("Training won: the most right answers of the three, on these 40 messages.")
    print("A fresh locked test should confirm it before the shop relies on it.")
else:
    print("The plain model did as well as any way here. The extra work added no right answers.")
PY
