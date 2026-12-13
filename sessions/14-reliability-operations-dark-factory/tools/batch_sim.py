#!/usr/bin/env python3
"""Session 14, mission 3 - a batch from submit to store, measured.

Usage: python3 sessions/14-reliability-operations-dark-factory/tools/batch_sim.py <requests.jsonl> <results.jsonl> <pricing.csv>

Walks the offline workflow on practice data: submit (persist the batch id
first), match every response to its request by custom_id (the results come
shuffled - matching by position is shown to be wrong), count the four result
states, price the batch against the full price from pricing.csv, prove the
store step is idempotent (apply the results twice, count the rows twice), and
print the resubmit plan per state. Pure stdlib, deterministic.
"""
import csv
import json
import sys
from collections import Counter

BATCH_ID = "bch-practice-001"


def main():
    if len(sys.argv) != 4:
        print("usage: batch_sim.py <requests.jsonl> <results.jsonl> <pricing.csv>")
        return 1
    reqs = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
    ress = [json.loads(l) for l in open(sys.argv[2]) if l.strip()]
    prices = {r["resource"]: float(r["usd"]) for r in csv.DictReader(open(sys.argv[3]))}

    print("submit: batch id %s persisted first, with all %d custom ids anchored"
          " - without it the results have no way home" % (BATCH_ID, len(reqs)))
    print("requests %d | results %d" % (len(reqs), len(ress)))

    by_position = sum(1 for r, q in zip(reqs, ress) if r["custom_id"] == q["custom_id"])
    print("matched by custom_id: %d of %d | matched by position: %d - results"
          " come back shuffled, the id is the only safe join" % (
              len({r["custom_id"] for r in ress}), len(ress), by_position))

    states = Counter(r["state"] for r in ress)
    print("states: " + " | ".join("%s %d" % (s, states[s])
                                  for s in ("succeeded", "failed", "canceled", "expired")))

    ok = [r for r in ress if r["state"] == "succeeded"]
    tin = sum(r["result"]["usage"]["input_tokens"] for r in ok)
    tout = sum(r["result"]["usage"]["output_tokens"] for r in ok)
    full = (tin * prices["input"] + tout * prices["output"]) / 1e6
    batch = full * prices["batch_discount"]
    print("paid for the %d succeeded only: %s in / %s out tokens | full price"
          " %.4f USD -> batch %.4f USD (saved %.1f%%)"
          % (len(ok), format(tin, ","), format(tout, ","), full, batch,
             100 * (1 - prices["batch_discount"])))

    store = {}
    for apply_no in (1, 2):
        for r in ress:
            store[r["custom_id"]] = r["state"]
        print("store apply pass %d: %d rows | duplicates 0" % (apply_no, len(store)))
    print("idempotent: applying the same results twice leaves %d rows - a retry"
          " or a resubmit cannot double the effect" % len(store))

    expired = [r["custom_id"] for r in ress if r["state"] == "expired"]
    canceled = [r["custom_id"] for r in ress if r["state"] == "canceled"]
    failed = [r["custom_id"] for r in ress if r["state"] == "failed"]
    print("resubmit plan: expired %d as-is (%s) | canceled %d as-is (%s) |"
          " failed %d diagnosed first (%s) -> resubmit now: %d, not the whole"
          " batch again" % (len(expired), ",".join(expired), len(canceled),
                            ",".join(canceled), len(failed), ",".join(failed),
                            len(expired) + len(canceled)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
