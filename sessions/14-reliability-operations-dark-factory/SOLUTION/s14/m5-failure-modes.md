# Mission 5 — when multi-agent helps, and how it fails here

Command run, from the repo root:

```
python3 sessions/14-reliability-operations-dark-factory/tools/failure_audit.py
```

Pasted output:

```
reviewed first versions: 22 -> reviewer verdict FAIL 8, PASS 14

MAST-style buckets on this factory's own record:
  specification (broke a written rule): 4 planted parts - every one rejected by the mold (check_run.py exit=1): 2026-12-03-offer-page-planted-1, 2026-12-03-partner-first-message-planted-1, 2026-12-03-return-decision-planted-1, 2026-12-03-weekly-report-planted-1
  inter-agent (off-spec handoff): 2 writer versions died in the reviewer's hands: 2026-12-03-offer-page-1, 2026-12-03-offer-page-2
  verification (builder said done, judge disagreed): 3 one-chat rounds where the self-review passed and the reviewer failed: 2026-12-03-offer-page-one-chat-1, 2026-12-03-offer-page-one-chat-2, 2026-12-03-offer-page-one-chat-3

line-level retries (rounds needed to a pass, from RESULTS.md):
   separate roles (analyst · writer · reviewer): rounds 2 · 2 · 1 (median 2)
   one-chat (a single session + an independent reviewer): rounds 2 · 2 · 3 (median 2)

error amplification, computed (not quoted): 3 workers each 10% wrong, no checking -> 27.1% of answers wrong (1 - 0.9^3); with a checker catching 70% -> 8.1%
```

The bucket mapping (this factory's record, sorted into the session's three columns):

- **Specification — 4.** The four planted parts each broke a written rule (a cancelled price, a number without a computation rule, an approval without a ticket, a claim without its source); every one was rejected by the mold, not by a mood — the acceptance sheet existed before the work.
- **Inter-agent — 2.** The writer versions of offer-page-1 and offer-page-2 came off-spec across the writer→reviewer handoff and died in review; the handoff is the lossy place, and the reviewer is what catches the loss.
- **Verification — 3.** The dangerous one: in three one-chat rounds the same session that wrote the work certified it as done (self-review PASS) and the independent reviewer still failed it — the builder sees what it wants to see, so an unverifying or self-verifying team ships its own errors. This is why the repo spends a separate process on the judge.

The two lines applying the scaling rule to this factory:

- The routing table already encodes the lead's rule — easy work to the cheap tier, the strong tier bought only where judgment is bought — so a simple line runs on one cheap role and never spawns a team; teams are bought where the task is genuinely wide, and the bill (more calls, more hand-offs) is measured in seconds per run, not assumed.
- The repo's written single-writer rule, quoted from `CLAUDE.md`: "The coordinator never writes the final output itself." — decisions and writing stay in one hand, helpers read; exactly the session's "split the reading, not the deciding".

The checklist sentence: teams earn their keep only below the headroom — the session quotes above 45% for a strong single agent, adding workers starts to hurt (and three 10%-wrong workers with no checking are wrong 27.1% of the time, still 8.1% even with a checker catching 70%) — so below the headroom split the reading, above it keep one agent, and when you do split, keep one writer.
