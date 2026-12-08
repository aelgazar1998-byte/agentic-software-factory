#!/usr/bin/env python3
"""rrf.py - hybrid retrieval: run both searches, fuse the ranks (RRF, k=60).

The two retrievers score in different spaces (BM25 points vs cosine), so the
raw scores cannot be averaged - comparing them is comparing apples and
oranges. Reciprocal Rank Fusion bets only on the position in each ranking:
  rrf(d) = sum over retrievers of 1 / (k + rank_d),  k = 60

Usage: python3 tools/rrf.py "return window for a blender"
"""
import sys

from common import kb_docs, tokens, rank_with_scores, load_vectors, vec, cosine
from bm25 import bm25_scores


def rrf_table(query, docs, k=60):
    bm = rank_with_scores(bm25_scores(query, docs))
    table = load_vectors()
    qv = vec(table, query)
    de_scores = {}
    for name, text in docs.items():
        dv = vec(table, text)
        de_scores[name] = cosine(qv, dv) if (qv is not None and dv is not None) else 0.0
    de = rank_with_scores(de_scores)
    return bm, de, k


def fuse(bm, de, k=60):
    """[(doc, rrf, bm25 rank, dense rank)] sorted by rrf desc."""
    b_rank = {name: i + 1 for i, (name, _) in enumerate(bm)}
    d_rank = {name: i + 1 for i, (name, _) in enumerate(de)}
    rows = []
    for doc in set(b_rank) | set(d_rank):
        s = 0.0
        if doc in b_rank:
            s += 1.0 / (k + b_rank[doc])
        if doc in d_rank:
            s += 1.0 / (k + d_rank[doc])
        rows.append((doc, s, b_rank.get(doc), d_rank.get(doc)))
    rows.sort(key=lambda r: (-r[1], r[0]))
    return rows


def main():
    if len(sys.argv) < 2:
        print('usage: python3 tools/rrf.py "query"')
        return 2
    query = sys.argv[1]
    docs = kb_docs()
    bm, de, k = rrf_table(query, docs)
    print("BM25 top 5:")
    for i, (name, s) in enumerate(bm[:5], 1):
        print(" %2d. %-24s %.3f" % (i, name, s))
    print("dense top 5:")
    for i, (name, s) in enumerate(de[:5], 1):
        print(" %2d. %-24s %.3f" % (i, name, s))
    rows = fuse(bm, de, k)
    print("RRF fusion (k=%d): rrf = 1/(60+bm25 rank) + 1/(60+dense rank)" % k)
    for i, (doc, s, br, dr) in enumerate(rows[:8], 1):
        print(" %2d. %-24s rrf=%.4f  (bm25 rank %s, dense rank %s)"
              % (i, doc, s, br if br else "-", dr if dr else "-"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
