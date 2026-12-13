#!/usr/bin/env python3
"""cache_sim.py — PRACTICE TOOL, invented for training (session 19).

A deliberately WRONG mini edge cache used to prove the web cache deception
idea: it decides what to cache from the URL extension (.css / .js / .png)
and ignores the response's Cache-Control header. Do NOT copy this logic
anywhere — it is wrong on purpose.

Usage:
  python3 cache_sim.py request <path>          the flawed edge (default)
  python3 cache_sim.py request <path> --safe   the fixed edge (honors no-store)
  python3 cache_sim.py reset                   empty the cache store

Paths under /vault/<doc> map to vault/<doc>.txt — private account documents.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(HERE, "cache_store.json")
CACHEABLE_EXT = (".css", ".js", ".png")


def load_store():
    if os.path.exists(STORE):
        with open(STORE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_store(store):
    with open(STORE, "w", encoding="utf-8") as f:
        json.dump(store, f)


def main():
    if len(sys.argv) < 3 or sys.argv[1] != "request":
        if len(sys.argv) >= 2 and sys.argv[1] == "reset":
            if os.path.exists(STORE):
                os.remove(STORE)
            print("cache emptied")
            return 0
        print(__doc__)
        return 1
    path = sys.argv[2]
    safe = "--safe" in sys.argv[3:]
    store = load_store()

    # route: strip any static-looking extension suffix, then serve the doc
    stem = path
    for ext in CACHEABLE_EXT:
        if stem.endswith(ext):
            stem = stem[: -len(ext)]
            break
    doc = os.path.join(HERE, "vault", stem.split("/")[-1] + ".txt")
    if not os.path.exists(doc):
        print("404 Not Found")
        return 1
    with open(doc, encoding="utf-8") as f:
        body = f.read()

    # the origin always says: this is private, never store it
    headers = {"Cache-Control": "private, no-store", "Content-Type": "text/plain"}

    if safe:
        # the fixed edge: the response header decides, not the URL
        if "no-store" in headers["Cache-Control"] or "private" in headers["Cache-Control"]:
            headers["X-Cache"] = "BYPASS"
            print("GET %s -> 200" % path)
            for k, v in headers.items():
                print("%s: %s" % (k, v))
            print("cached: no (the response header said private, no-store)")
            return 0

    # the flawed edge: the URL extension decides, headers ignored
    if path.endswith(CACHEABLE_EXT):
        if path in store:
            headers["X-Cache"] = "HIT"
            print("GET %s -> 200" % path)
            for k, v in headers.items():
                print("%s: %s" % (k, v))
            print("cached: yes (served from the edge cache — no sign-in was asked)")
            print("--- body ---")
            print(body, end="")
        else:
            store[path] = body
            save_store(store)
            headers["X-Cache"] = "MISS (stored)"
            print("GET %s -> 200" % path)
            for k, v in headers.items():
                print("%s: %s" % (k, v))
            print("cached: YES — the extension rule stored a private response (Cache-Control ignored)")
    else:
        headers["X-Cache"] = "MISS"
        print("GET %s -> 200" % path)
        for k, v in headers.items():
            print("%s: %s" % (k, v))
        print("cached: no (no cacheable extension on the URL)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
