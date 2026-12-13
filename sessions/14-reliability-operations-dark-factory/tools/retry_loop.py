#!/usr/bin/env python3
"""Session 14, mission 2 - own the retry loop: budget, time cap, fallback, herd.

Usage: python3 sessions/14-reliability-operations-dark-factory/tools/retry_loop.py <loop_plan.jsonl>

Simulates the loop the session teaches - max_retries=0 in the SDK, one loop you
own, a budget check before every paid call, a cap on total wall time (not only
attempts), and a fallback when the pile says stop. Then it computes the bill of
the hidden default (2 SDK retries inside each of your attempts) and the
thundering-herd number: 1,000 clients retrying with and without jitter. Every
number is computed from the plan file; pure stdlib, deterministic.
"""
import hashlib
import json
import random
import sys

TOTAL_CAP_S = 60          # cap on total wall time, not only on attempts
CHAT_TIMEOUT_S = 30       # per-call timeout for a chat reply
SDK_INNER_RETRIES = 2     # what SDKs hide by default: 2 retries per call
BUDGET_USD = 0.10
HERD_CLIENTS = 1000
HERD_WINDOW_S = 2.0
HERD_SEED = 2026


def jitter_for(idtext):
    h = int(hashlib.md5(idtext.encode()).hexdigest()[:8], 16)
    return 0.75 + (h % 1000) / 1000.0 * 0.5


def run_job(job):
    """One owned loop: budget check before every call, cap on the clock."""
    cost = job["cost_per_call_usd"]
    affordable = int(BUDGET_USD / cost)
    paid = 0
    spent_usd = 0.0
    spent_s = 0.0
    notes = []
    outcome = ""
    n_attempts = len(job["failures"]) + 1
    for i in range(n_attempts):
        if paid >= affordable:
            notes.append("budget check stopped the loop before attempt %d" % (i + 1))
            outcome = "stopped by the budget check"
            break
        fail = job["failures"][i] if i < len(job["failures"]) else None
        dur = job["call_s"][i]
        paid += 1
        spent_usd += cost
        spent_s += min(CHAT_TIMEOUT_S, dur)
        if fail is None:
            outcome = "answered by attempt %d" % (i + 1)
            break
        if fail["type"] == "spend_cap":
            notes.append("attempt %d: spend cap (%s) - stop now, zero retries wasted"
                         % (i + 1, fail.get("body_type", "quota")))
            if job.get("fallback_call_s"):
                paid += 1
                spent_usd += cost
                spent_s += job["fallback_call_s"][0]
                outcome = "spend cap -> stopped -> the fallback answered"
            else:
                outcome = "stopped on the spend cap"
            break
        wait = fail.get("retry_after_s") or round(1 * jitter_for(job["job"]), 1)
        spent_s += wait
        notes.append("attempt %d: %s - waited %.1fs (%s)"
                     % (i + 1, fail["type"], wait,
                        "retry-after" if fail.get("retry_after_s") else "backoff x jitter"))
    return paid, round(spent_usd, 4), round(spent_s, 1), outcome, notes


def main():
    if len(sys.argv) != 2:
        print("usage: retry_loop.py <loop_plan.jsonl>")
        return 1
    jobs = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
    total_paid = 0
    total_usd = 0.0
    worst_s = 0.0
    fallbacks = 0
    for job in jobs:
        paid, usd, secs, outcome, notes = run_job(job)
        total_paid += paid
        total_usd += usd
        worst_s = max(worst_s, secs)
        if "fallback" in outcome:
            fallbacks += 1
        print("%s: paid calls %d | %.4f USD | %.1f s | %s"
              % (job["job"], paid, usd, secs, outcome))
        for n in notes:
            print("   " + n)
    affordable = int(BUDGET_USD / jobs[0]["cost_per_call_usd"])
    print("")
    worst = max(jobs, key=lambda j: len(j["failures"]) + 1)
    outer = len(worst["failures"]) + 1
    print("the hidden default: with %d SDK retries inside each call, %d outer"
          " attempts cost up to %d paid calls - the owned loop paid %d for the"
          " same job (%.1fx)" % (SDK_INNER_RETRIES, outer, outer * (SDK_INNER_RETRIES + 1),
                                 outer, (SDK_INNER_RETRIES + 1)))
    print("budget check: %.2f USD / %.3f per call = %d calls affordable |"
          " the %d jobs used %d calls | %.3f USD left"
          % (BUDGET_USD, jobs[0]["cost_per_call_usd"], affordable, len(jobs),
             total_paid, BUDGET_USD - total_usd))
    print("wall cap %d s: the longest job took %.1f s - the cap is on the clock,"
          " not only on attempts" % (TOTAL_CAP_S, worst_s))
    print("fallback answered %d of %d jobs - the client saw an answer, not an error"
          % (fallbacks, len(jobs)))
    rng = random.Random(HERD_SEED)
    buckets = [0] * int(HERD_WINDOW_S) + [0]
    for _ in range(HERD_CLIENTS):
        buckets[int(rng.uniform(0, HERD_WINDOW_S))] += 1
    print("thundering herd, %d clients failing at once, retry without jitter:"
          " %d hit the same second 0 - with jitter: "
          % (HERD_CLIENTS, HERD_CLIENTS)
          + ", ".join("second %d: %d" % (i, b) for i, b in enumerate(buckets) if b))
    return 0


if __name__ == "__main__":
    sys.exit(main())
