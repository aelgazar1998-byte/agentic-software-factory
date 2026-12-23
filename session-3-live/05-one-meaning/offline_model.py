#!/usr/bin/env python3
# offline_model.py -- a scripted stand-in for the real model: picks metric and dimension from key words, no tokens used.
# Run it like a model command: python3 offline_model.py '<prompt>'   (prints one JSON object)
import json
import re
import sys

prompt = sys.argv[1] if len(sys.argv) > 1 else ""
# Judge only the question, not the catalog text around it.
m = re.search(r"Question: (.*)", prompt)
q = (m.group(1) if m else prompt).lower()

metric = None
if any(w in q for w in ("revenue", "sales", "money", "made", "earn", "income")):
    metric = "revenue"

dimension = None
if "month" in q:
    dimension = "month"
elif "customer" in q:
    dimension = "customer"

print(json.dumps({"metric": metric, "dimension": dimension}))
