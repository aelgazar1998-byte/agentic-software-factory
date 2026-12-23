#!/usr/bin/env python3
# stuck_model.py: a scripted broken model - it always asks for list_files and never answers, so the loop hits its turn limit.
# Run: python3 stuck_model.py  (reads one JSON context on stdin, prints one JSON object)
import json, sys

print("stuck_model.py: scripted, always asks list_files, no tokens", file=sys.stderr)
sys.stdin.read()
print(json.dumps({"tool": "list_files", "args": []}))
