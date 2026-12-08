# Session 12 solution — how this was solved

This folder holds the model deliverables: one file per mission in `s12/`, produced by really running the tools in `sessions/12-retrieval-memory-rag-compaction/tools/` and pasting their output. Every number in these files is the verbatim output of the command shown above it. The checker scores them:

    python3 sessions/12-retrieval-memory-rag-compaction/check_s12.py sessions/12-retrieval-memory-rag-compaction/SOLUTION/s12
    → all eight missions PASS — session 12 done.

## The two corpora

- The practice KB: `sessions/12-retrieval-memory-rag-compaction/data/kb/` — 12 invented articles for Cedarhome Supply (KB-401 to KB-412), PRACTICE DATA - invented for training. It is built with traps the tools must expose: a paraphrase question ("change the hour" vs "turn the dial to move the hours"), an identifier (KB-403), a wrong-sense word (window in kb12 = air-conditioner opening, not "return window"), a cross-cut bullet that splits badly when chunked (the personal-care "7 days").
- The real repo files: `company/` (policies.md, policy_rules.csv, tone.md, index.json) and the real run `runs/2026-12-03-weekly-report-1` — read-only, no file outside the session folder was touched.

## The commands, in mission order

    cd sessions/12-retrieval-memory-rag-compaction

    # m1 - BM25: exact on the identifier, blind to paraphrase
    python3 tools/bm25.py "KB-403"
    python3 tools/bm25.py "gas oven return window after installation" --corpus company

    # m2 - dense: matches the meaning, silent on the unknown word
    python3 tools/bm25.py "how to change the hour on my machine"
    python3 tools/dense.py "how to change the hour on my machine"
    python3 tools/dense.py "KB-403"

    # m3 - RRF fusion (k=60), plus the hand computation
    python3 tools/rrf.py "how to change the hour on my machine"
    python3 tools/rrf.py "KB-403"

    # m4 - the judge (rerank) over the top 5 candidates
    python3 tools/rerank.py "how do I put my new oven in place"
    python3 tools/rerank.py "return window for a blender"

    # m5 - chunking + the contextual header
    python3 tools/chunk.py
    python3 tools/chunk.py --query "gas oven return window after installation"

    # m6 - the bake-off on the 8-question eval set + the re-index bill
    python3 tools/eval.py
    python3 tools/reindex.py
    python3 tools/reindex.py 2026-11-15

    # m7 - the context budget + smart truncation
    python3 tools/context_cost.py
    python3 checks/check_run.py runs/2026-12-03-weekly-report-1      # from the repo root
    python3 tools/compact.py data/long_trace.log

    # m8 - the progress file: written by hand, no tool.

## What each answer came out to

| mission | the decisive number | what it proves |
|---|---|---|
| m1 | kb03-warranty.md 2.031, "1 of 12"; policy_rules.csv 4.805, tone.md 0.000 | BM25 is exact on identifiers, word-blind otherwise |
| m2 | kb11-account.md 3.061 vs kb05-timer.md rank 6 at 1.211 (bm25); dense puts kb05-timer.md first at 0.810; "KB-403" → all 0.000 | dense matches meaning, drops unknown words |
| m3 | kb05-timer.md fuses to 0.0315 = 1/(60+6) + 1/(60+1); kb01-shipping.md 0.0325 edges kb03 0.0323 | fusion needs only ranks; buys recall, not precision |
| m4 | kb04-install-gas.md rank 3 → 1 (3.873); kb12-ac-window.md rank 2 → 5 | the judge catches what the fast stage missed |
| m5 | 269 words → 8 chunks; chunk-02 first at 6.928; top chunk 55 words = 4.9x smaller | chunks retrieve cheap but need their context header |
| m6 | bm25 6/8 · dense 5/8 · rrf 5/8 (8/8 hit@3) · rerank 8/8; re-embed 86% → 43% with the fresher cutoff | measure on your own questions; embeddings are cached compute |
| m7 | 25 files ≈ 209,921 tokens; run check PASS; 200 of 6,554 chars kept (3.1%), round trip True | the high-signal set is small; head+tail keeps the id retrievable |
| m8 | the progress file itself | a fresh session resumes from disk, not from a dead window |

## Honest notes

- The toy dense model (`data/mini_vectors.tsv`, ~107 words in 10 one-hot clusters) is a stand-in for a real embedding model, so its cosine numbers are small and coarse — that is fine: the mission is to see the *behavior* (meaning match, unknown-word silence), not to reproduce vendor scores.
- In the KB-403 fusion (m3) the fusion genuinely picks kb01-shipping.md over the right answer, because the dense retriever emitted an alphabetical ranking of zero scores and RRF bet on it. We kept the trap in the deliverable instead of hiding it — fusion buys recall, not precision, and this shows its exact failure mode.
- The judge in `tools/rerank.py` is a stand-in cross-encoder (content-word overlap + cosine, best sentence per pair). Same argument as the toy vectors: the two-stage shape is what the mission proves (fast stage over all docs, expensive judge over 5 candidates).
- Tools are pure Python stdlib, deterministic, and resolve their paths from `__file__` — run them from the session folder (or anywhere; the corpora paths are fixed). No file outside `sessions/12-retrieval-memory-rag-compaction/` was created or modified; nothing was committed.
