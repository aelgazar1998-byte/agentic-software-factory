# m8 - the progress file that resumes the work

## Goal

All eight session 12 missions PASS in one learner s12 folder, scored by the
session's own checker - the retrieval arc from BM25 to the reranker, plus the
context budget and the resumption file.

## Missions in order

| # | mission | deliverable | check (exact command) | status |
|---|---|---|---|---|
| 1 | BM25 exact on identifiers | s12/m1-bm25.md | `python3 sessions/12-retrieval-memory-rag-compaction/check_s12.py s12` | done |
| 2 | dense matches the meaning | s12/m2-dense.md | same command, one verdict for all | done |
| 3 | fuse the ranks (RRF, k=60) | s12/m3-rrf.md | same command | done |
| 4 | the judge reads the pair | s12/m4-rerank.md | same command | done |
| 5 | chunks and their context | s12/m5-chunks.md | same command | done |
| 6 | eval set + bake-off + re-index | s12/m6-eval.md | same command | done |
| 7 | context budget + smart truncation | s12/m7-context.md | same command | done |
| 8 | this progress file | s12/m8-progress.md | same command | done |

Waits for: mission N waits for nothing - each mission is one tool run and one
file - but the final verdict waits for all eight files to exist.

## Resume

- A fresh session reads this file first, then sessions/12-retrieval-memory-rag-compaction/EXERCISE.md.
- It runs next: `python3 sessions/12-retrieval-memory-rag-compaction/check_s12.py s12` - the FAIL lines name the only missions to redo.
- todo: none left - the todo column holds any mission whose check has not
  printed PASS yet; today every row is done.
- It must not redo: the corpus or the toy vector table (data/ is fixed), the
  tools in tools/, or any mission whose line already prints PASS.

One sentence on why compaction cannot replace this file: compaction lives and
dies with one window - the summary is gone when the session ends - while this
file is on disk and carries the pointers to the next session.
