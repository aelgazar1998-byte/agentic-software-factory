# Mission 2 — the wait is engineering: backoff, jitter, budget, cap, fallback

Command run, from the repo root:

```
python3 sessions/14-reliability-operations-dark-factory/tools/retry_loop.py sessions/14-reliability-operations-dark-factory/data/loop_plan.jsonl
```

Pasted output:

```
j1-chat: paid calls 3 | 0.0360 USD | 5.6 s | answered by attempt 3
   attempt 1: rate_limit - waited 1.2s (retry-after)
   attempt 2: rate_limit - waited 2.7s (retry-after)
j2-chat: paid calls 2 | 0.0240 USD | 31.7 s | answered by attempt 2
   attempt 1: timeout - waited 1.1s (backoff x jitter)
j3-classify: paid calls 2 | 0.0240 USD | 0.7 s | spend cap -> stopped -> the fallback answered
   attempt 1: spend cap (insufficient_quota) - stop now, zero retries wasted

the hidden default: with 2 SDK retries inside each call, 3 outer attempts cost up to 9 paid calls - the owned loop paid 3 for the same job (3.0x)
budget check: 0.10 USD / 0.012 per call = 8 calls affordable | the 3 jobs used 7 calls | 0.016 USD left
wall cap 60 s: the longest job took 31.7 s - the cap is on the clock, not only on attempts
fallback answered 1 of 3 jobs - the client saw an answer, not an error
thundering herd, 1000 clients failing at once, retry without jitter: 1000 hit the same second 0 - with jitter: second 0: 495, second 1: 505
```

The four one-line answers:

- The hidden SDK default: with 2 retries inside each call, the 3 outer attempts of j1 cost up to 9 paid calls instead of the 3 the owned loop paid — 3.0x the bill for the same answer.
- The budget check: 0.10 USD at 0.012 per call buys 8 calls; the three jobs used 7 and left 0.016 USD — an eighth call could still have been afforded, a ninth would have been refused before it was spent.
- j3 wasted zero retries because its failure was a spend cap (`insufficient_quota`): it went straight to the stop pile, no waiting, and the fallback answered in its place.
- The 60 s cap is a cap on the clock — total wall time — not only on attempts; the longest job, j2, took 31.7 s (a 30 s per-call timeout on the attempt that timed out, 1.1 s of backoff, 0.6 s to answer).

The sentence on the herd: without jitter all 1,000 clients re-hammered the provider in the same second 0 — the short hiccup becomes a full outage; with jitter the same 1,000 retries landed 495 in second 0 and 505 in second 1, spreading the load the provider has to absorb.
