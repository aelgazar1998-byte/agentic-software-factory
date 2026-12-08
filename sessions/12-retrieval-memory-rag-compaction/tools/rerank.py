#!/usr/bin/env python3
"""rerank.py - the second look: a two-stage funnel over the hybrid results.

Stage 1 (fast): RRF over BM25 + the toy dense model, keep the top 5.
Stage 2 (slow, only 5 candidates): the judge reads the query and the document
TOGETHER - sentence by sentence, like a cross-encoder does for the pair
(query, doc) in one input. The pair score for a sentence:
    2.0 * (exact query words in the sentence)  +  4.0 * cosine(query, sentence)
The document score = its best sentence. Exact tokens catch identifiers the
toy model cannot see; cosine catches the paraphrases the counter cannot.

Usage: python3 tools/rerank.py "return window for a blender"
"""
import re
import sys

from common import kb_docs, tokens, load_vectors, vec, cosine
from rrf import rrf_table, fuse

STOP = set(("a an the to of for in on at is are was were do does did can could should "
            "would i me my you your and or with how what when where why it its not no "
            "will this that these those be been being by from as if after before into "
            "has have had there then than so such but we they them out up down over "
            "under again very just about any some all off every").split())


def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [p.strip() for p in parts if p.strip()]


def judge(query, text, table):
    """Best-sentence pair score: exact content-word overlap + cosine.

    The query and the document go in together (one pair, like a cross-encoder):
    exact content words catch what the toy model cannot see (identifiers), the
    cosine catches what the counter cannot see (paraphrases).
    """
    qv = vec(table, query)
    q = [t for t in tokens(query) if t not in STOP]
    best, best_s = 0.0, ""
    for s in sentences(text):
        overlap = len(set(q) & (set(tokens(s)) - STOP))
        sv = vec(table, s)
        cos = cosine(qv, sv) if (qv is not None and sv is not None) else 0.0
        score = 1.0 * overlap + 5.0 * cos
        if score > best:
            best, best_s = score, s
    return best, best_s


def main():
    if len(sys.argv) < 2:
        print('usage: python3 tools/rerank.py "query"')
        return 2
    query = sys.argv[1]
    docs = kb_docs()
    table = load_vectors()
    bm, de, k = rrf_table(query, docs)
    stage1 = fuse(bm, de, k)[:5]
    print("stage 1 - RRF top 5 (the fast retrievers):")
    for i, (doc, s, br, dr) in enumerate(stage1, 1):
        print(" %2d. %-24s rrf=%.4f" % (i, doc, s))
    print("stage 2 - the judge reads query + doc together (only 5 docs, so it can afford to be slow):")
    rows = []
    for doc, _, _, _ in stage1:
        score, best_s = judge(query, docs[doc], table)
        rows.append((doc, score, best_s))
    rows.sort(key=lambda r: (-r[1], r[0]))
    for i, (doc, score, best_s) in enumerate(rows, 1):
        print(" %2d. %-24s pair=%.3f  best sentence: %s" % (i, doc, score, best_s[:80]))
    moved = "unchanged"
    if rows and stage1 and rows[0][0] != stage1[0][0]:
        moved = "%s moved from stage-1 rank %d to 1" % (
            rows[0][0], [d for d, _, _, _ in stage1].index(rows[0][0]) + 1)
    print("result: %s" % moved)
    return 0


if __name__ == "__main__":
    sys.exit(main())
