#!/usr/bin/env python3
# worker_offline.py -- a stand-in agent with no model: it builds offer.html with plain code only.
# How to run: it is called by run.py; alone, try: echo "RESULT: offer.html" | python3 worker_offline.py
import sys

text = sys.stdin.read()
print("offline worker: no model here, plain code only")

name = ""
for line in text.splitlines():
    if line.strip().startswith("RESULT:"):
        name = line.split(":", 1)[1].strip()
        break

if name != "offer.html":
    print("offline worker: I only know how to build offer.html, brief asked for: %s" % (name or "nothing"))
    sys.exit(1)

page = """<!doctype html>
<html>
<head><title>Course store</title></head>
<body>
<h1>Starter pack</h1>
<p>Price: $49</p>
<p>Free returns within 30 days.</p>
</body>
</html>
"""
with open("offer.html", "w", encoding="utf-8") as f:
    f.write(page)
print("offline worker: wrote offer.html ($49, free returns)")
