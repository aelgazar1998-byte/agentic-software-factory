# Session 12 — retrieval and memory: RAG, embeddings and compaction

The full lesson text: your course page for session 12 (study notes + script). The hands-on exercise: `EXERCISE.md`.

What the session teaches: an agent that cannot find the right fact will invent it, so retrieval is measured, not guessed. Sparse keyword search (BM25) is exact but literal; dense embeddings match meaning but drop rare identifiers; hybrid retrieval with rank fusion (RRF, k=60) keeps the recall; a reranker that reads query and document together buys the precision; chunks need their context or they retrieve wrong; and whatever you adopt gets measured on your own questions first. The same discipline rules the context window: traces pile up and the model decays with them, so compaction, tool-result clearing and an external memory keep only the high-signal tokens — and a progress file carries the work across sessions.

The eight missions (each proves one idea on the practice KB under `data/` or on real repo files; one deliverable per mission in your `s12` folder):

1. Mission 1 — idea 1: BM25, the old keyword counter — exact on identifiers, blind to paraphrase.
2. Mission 2 — idea 2: dense embeddings match the meaning — and stay silent on what they do not know.
3. Mission 3 — idea 3: run both searches and fuse the ranks with RRF (k=60).
4. Mission 4 — idea 4: the second look — a judge that reads query and document together.
5. Mission 5 — ideas 5 and 7: chunking, the chunk isolation problem, and the contextual header.
6. Mission 6 — ideas 6, 8 and 10: the eval set, the four-way bake-off, and what a re-index redoes.
7. Mission 7 — ideas 12, 13 and 14: the context budget of a real run, and smart truncation with a retrievable middle.
8. Mission 8 — idea 15: the progress file that lets a fresh session resume the work.

Ideas 9 (the open embedding and reranker families) and 11 (GraphRAG and LightRAG) have no hands-on proof in this repo — the lesson covers them, and the session rule applies to them too: measure on your own data before you adopt, and count the build cost first (mission 6's re-index is the cheap side of that bill).

**To start:** make your `s12` folder next to the repo, run `python3 sessions/12-retrieval-memory-rag-compaction/tools/eval.py` once — the whole session in one table — then do the missions in `EXERCISE.md` and score yourself: `python3 sessions/12-retrieval-memory-rag-compaction/check_s12.py <your s12 folder>` — it must print PASS on all eight.
