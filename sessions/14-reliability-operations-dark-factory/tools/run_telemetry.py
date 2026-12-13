#!/usr/bin/env python3
"""Session 14, mission 4 - turn the factory's own run log into the three signals.

Usage: python3 sessions/14-reliability-operations-dark-factory/tools/run_telemetry.py <run-folder>

Reads the run folder's log.jsonl (the same file /check reads) and prints the
three signals the session teaches: events (structured logs), metrics (counters
and a duration histogram, including the retry counter), and a trace (spans with
a parent). Then it proves the tokens rule on practice spans: summing token
attributes across spans double counts; aggregates belong in metrics. Pure
stdlib, deterministic; run from the repo root.
"""
import json
import os
import sys
from collections import Counter, defaultdict

SESSION_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_log(folder):
    path = os.path.join(folder, "log.jsonl")
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def main():
    if len(sys.argv) != 2:
        print("usage: run_telemetry.py <run-folder>")
        return 1
    spans = load_log(sys.argv[1])

    print("== events (structured logs) ==")
    print("events: %d - every one has a name (who->to: what), a timestamp"
          " (start) and attributes (why, result, seconds, attempts, exit_code)"
          % len(spans))

    print("")
    print("== metrics ==")
    work = [s for s in spans if (s.get("seconds") or 0) > 0]
    by_who = defaultdict(float)
    for s in work:
        by_who[s["who"]] += s["seconds"]
    total = sum(s.get("seconds") or 0 for s in spans)
    print("duration histogram by role (seconds):")
    for who, secs in sorted(by_who.items(), key=lambda kv: -kv[1]):
        print("   %-11s %7.2f" % (who, secs))
    print("   total       %7.2f over %d spans | mean %.1f s per span"
          % (total, len(spans), total / len(spans)))
    handoffs = Counter(s["to"] for s in spans)
    print("handoff counter (to whom): " + ", ".join("%s %d" % kv for kv in handoffs.most_common()))
    retried = sum(1 for s in spans if s.get("attempts", 1) > 1)
    print("retry counter (spans with attempts > 1): %d - nothing is retrying"
          " yet; the day this leaves zero you know before a client says it" % retried)

    print("")
    print("== trace ==")
    pids = Counter(s["pid"] for s in spans)
    root = pids.most_common(1)[0][0]
    children = [p for p in pids if p != root]
    print("1 trace, %d spans: the coordinator spans share pid %d (the root),"
          " the %d work roles ran as child processes %s"
          % (len(spans), root, len(children), ", ".join(str(c) for c in sorted(children))))
    slow = max(work, key=lambda s: s["seconds"])
    print("longest span: %s %.2f s (%s) - open this span first when the line"
          " feels slow" % (slow["who"], slow["seconds"], slow["what"]))

    print("")
    print("== the tokens rule (practice spans, PRACTICE DATA) ==")
    path = os.path.join(SESSION_DIR, "data", "genai_spans.jsonl")
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    naive_in = sum(r["attributes"].get("gen_ai.usage.input_tokens", 0) for r in rows)
    naive_out = sum(r["attributes"].get("gen_ai.usage.output_tokens", 0) for r in rows)
    roots = [r for r in rows if r["parent_span_id"] is None]
    true_in = sum(r["attributes"].get("gen_ai.usage.input_tokens", 0) for r in roots)
    true_out = sum(r["attributes"].get("gen_ai.usage.output_tokens", 0) for r in roots)
    print("spans in the conversation: %d under conversation id %s (the id links"
          " the turns of one conversation)" % (len(rows), rows[0]["conversation_id"]))
    print("summing input tokens across ALL spans: %d | root spans hold the turn"
          " aggregate: %d - the span sum is %.1fx (children repeat their share)"
          % (naive_in, true_in, naive_in / true_in))
    print("summing output tokens across ALL spans: %d | by root spans: %d"
          % (naive_out, true_out))
    print("rule: what you aggregate (tokens, cost) goes to metrics - %d in / %d"
          " out - never summed from spans" % (true_in, true_out))
    tr2 = [r for r in rows if r["turn"] == 2]
    root2 = [r for r in tr2 if r["parent_span_id"] is None][0]
    kids = [r for r in tr2 if r["parent_span_id"]]
    slowk = max(kids, key=lambda r: r["duration_s"])
    print("why is it slow? the turn-2 agent span holds %d tool calls in %.1f s;"
          " open the trace: the slowest child is %r at %.1f s of %.1f s total"
          % (root2["tool_calls"], root2["duration_s"], slowk["name"],
             slowk["duration_s"], root2["duration_s"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
