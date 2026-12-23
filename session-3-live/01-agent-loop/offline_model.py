#!/usr/bin/env python3
# offline_model.py: a scripted stand-in for the model - it follows a fixed 3-step playbook and uses no tokens, no API, no network.
# Run: python3 offline_model.py  (reads one JSON context on stdin, prints one JSON object; run alone it says what it is)
import json, re, sys

print("offline_model.py: scripted playbook, no tokens, no API, no network", file=sys.stderr)

try:
    context = json.loads(sys.stdin.read() or "{}")
except ValueError:
    context = {}
history = context.get("history", []) if isinstance(context, dict) else []


def result_of(tool):
    for entry in history:
        if entry.get("tool") == tool:
            return str(entry.get("result", ""))
    return ""


if not history:
    print(json.dumps({"tool": "list_files", "args": []}))
elif not result_of("sum_column"):
    print(json.dumps({"tool": "sum_column", "args": ["orders.csv", "amount", "paid"]}))
else:
    found = re.search(r"= (-?[0-9.]+)", result_of("sum_column"))
    if found:
        print(json.dumps({"answer": "Total paid amount: $" + found.group(1)}))
    else:
        print(json.dumps({"answer": "I could not read the sum result."}))
