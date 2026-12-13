# Mission 3 — the batch: half the money, matched by id, idempotent

Command run, from the repo root:

```
python3 sessions/14-reliability-operations-dark-factory/tools/batch_sim.py sessions/14-reliability-operations-dark-factory/data/batch_requests.jsonl sessions/14-reliability-operations-dark-factory/data/batch_results.jsonl sessions/14-reliability-operations-dark-factory/data/pricing.csv
```

Pasted output:

```
submit: batch id bch-practice-001 persisted first, with all 24 custom ids anchored - without it the results have no way home
requests 24 | results 24
matched by custom_id: 24 of 24 | matched by position: 1 - results come back shuffled, the id is the only safe join
states: succeeded 20 | failed 1 | canceled 1 | expired 2
paid for the 20 succeeded only: 17,820 in / 5,300 out tokens | full price 0.1330 USD -> batch 0.0665 USD (saved 50.0%)
store apply pass 1: 24 rows | duplicates 0
store apply pass 2: 24 rows | duplicates 0
idempotent: applying the same results twice leaves 24 rows - a retry or a resubmit cannot double the effect
resubmit plan: expired 2 as-is (tck-3019,tck-3003) | canceled 1 as-is (tck-3007) | failed 1 diagnosed first (tck-3011) -> resubmit now: 3, not the whole batch again
```

The three one-line answers:

- The submit step persists the batch id (`bch-practice-001`) before anything else, with all 24 custom ids anchored — if the process dies right after submit, the id is the only thing that lets the results come home; lose it and the finished work is unreachable.
- Exactly one response (tck-3016) happens to sit in its original position, which proves nothing — 23 of 24 arrived shuffled, so matching by order would have corrupted 23 of 24 records; the custom_id is the only join that works every time.
- The store's second pass changed nothing: 24 rows before, 24 rows after, duplicates 0 — applying the same results twice is idempotent, so a retry of the apply step (or a resubmitted batch re-applied) cannot double-count anything.

The sentence on the resubmit plan: the 2 expired and the 1 canceled go back now as a small new batch of 3, while the 1 failed (tck-3011) is diagnosed first — its request may be the broken thing, and in no case does the whole batch of 24 get sent again.

The quoted provider limit: the lesson quotes a 24-hour processing window for the batch API — and warns that most batches finishing sooner is an observation from the providers' guides, not a guaranteed completion time, so the numbers differ per provider and a pipeline checks the provider's own page before building on them.
