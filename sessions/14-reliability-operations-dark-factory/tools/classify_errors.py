#!/usr/bin/env python3
"""Session 14, mission 1 - sort recorded provider errors into the two piles.

Usage: python3 sessions/14-reliability-operations-dark-factory/tools/classify_errors.py <errors.jsonl>

Reads one JSON object per line and classifies every event the way the session
teaches: wait-and-retry (rate limit, overloaded/5xx, timeout, and a 200 that
failed mid-stream) or stop-now (bad request, auth, and the spend cap that only
looks like a rate limit - waiting never returns the credit). For the retry pile
it prints the wait: retry-after from the provider wins; otherwise exponential
backoff (1, 2, 4, 8 seconds, capped at 8) times a jitter factor seeded per
event id, so the output is deterministic. Pure stdlib.
"""
import hashlib
import json
import random
import sys
from collections import Counter

BACKOFF_CAP_S = 8
ORDER = ["rate_limit", "overloaded_5xx", "timeout", "stream_200_error",
         "bad_request", "auth", "spend_cap"]


def jitter_for(idtext):
    """Deterministic jitter in [0.75, 1.25), seeded by the event id."""
    h = int(hashlib.md5(idtext.encode()).hexdigest()[:8], 16)
    return 0.75 + (h % 1000) / 1000.0 * 0.5


def classify(ev):
    body = ev.get("body") or {}
    btype = (body.get("type") or "").lower()
    code = (body.get("code") or "").lower()
    if ev.get("stream_event"):
        return "stream_200_error", "retry"
    if "quota" in btype or "quota" in code or "credit" in code or "billing" in btype:
        return "spend_cap", "stop"
    st = ev.get("status")
    if st == 429:
        return "rate_limit", "retry"
    if st in (500, 502, 503, 529):
        return "overloaded_5xx", "retry"
    if st == 598:
        return "timeout", "retry"
    if st == 400:
        return "bad_request", "stop"
    if st == 401:
        return "auth", "stop"
    return "unknown", "stop"


def wait_for(ev):
    """First wait before the retry: retry-after wins, else backoff x jitter."""
    if ev.get("retry_after_s"):
        return ev["retry_after_s"], "retry-after"
    return min(BACKOFF_CAP_S, 1 * jitter_for(ev["id"])), "backoff x jitter"


def main():
    if len(sys.argv) != 2:
        print("usage: classify_errors.py <errors.jsonl>")
        return 1
    events = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
    kinds = Counter()
    piles = Counter()
    spend_caps = []
    stream_traps = []
    total_wait = 0.0
    for ev in events:
        kind, pile = classify(ev)
        kinds[kind] += 1
        piles[pile] += 1
        wait = ""
        if pile == "retry":
            w, src = wait_for(ev)
            total_wait += w
            wait = "%.1fs (%s)" % (w, src)
        else:
            w, src = None, None
        if pile == "stop":
            why = "stop: sending it again changes nothing"
            if kind == "spend_cap":
                why = "NEVER retry - a spend cap: waiting never returns the credit"
                spend_caps.append(ev)
            if kind == "bad_request":
                why = "stop: fix the request, the same body fails the same way"
            if kind == "auth":
                why = "stop: the key is wrong or revoked - no wait fixes it"
        else:
            why = ""
        if kind == "stream_200_error":
            stream_traps.append(ev)
            why = "retry: status 200 was a lie - the stream died mid-way"
        print("%-4s status %-3s -> %-16s %-5s %s %s" % (
            ev["id"], ev.get("status"), kind, pile, wait, why))
    print("")
    print("kinds: " + " | ".join("%s %d" % (k, kinds[k]) for k in ORDER))
    print("retry pile %d | stop pile %d" % (piles["retry"], piles["stop"]))
    caps = Counter("status %s" % e.get("status") for e in spend_caps)
    print("spend caps hiding in the error pile: %d (%s) - read the type and code"
          " in the body, not the status alone" % (
              len(spend_caps), ", ".join("%s x%d" % (k, v) for k, v in caps.items())))
    print("stream traps (200 then an error event): %d - a 200 alone is not success"
          % len(stream_traps))
    print("total wait if each retry-pile event is retried once: %.1f s"
          % total_wait)
    return 0


if __name__ == "__main__":
    sys.exit(main())
