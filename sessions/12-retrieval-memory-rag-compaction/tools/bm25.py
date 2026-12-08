#!/usr/bin/env python3
"""bm25.py - sparse retrieval: count the query words in each document.

Okapi BM25 with k1=1.5, b=0.75 and the standard idf, computed over the
practice KB (data/kb) or over a small real-file corpus from company/.
No stemming, no stopword list - the plain 50-year-old keyword counter.

Usage:
  python3 tools/bm25.py "how many days to send an item back"
  python3 tools/bm25.py "KB-403"
  python3 tools/bm25.py "gas oven return window" --corpus company
"""
import math
import sys

from common import kb_docs, company_docs, tokens, rank_with_scores, print_ranking

K1 = 1.5
B = 0.75


def bm25_scores(query, docs):
    q = tokens(query)
    d = {name: tokens(text) for name, text in docs.items()}
    N = len(d)
    avgdl = sum(len(v) for v in d.values()) / N
    df = {}
    for toks in d.values():
        for t in set(toks):
            df[t] = df.get(t, 0) + 1
    out = {}
    for name, toks in d.items():
        s, dl = 0.0, len(toks)
        counts = {}
        for t in toks:
            counts[t] = counts.get(t, 0) + 1
        for t in q:
            if t not in counts:
                continue
            idf = math.log(1 + (N - df[t] + 0.5) / (df[t] + 0.5))
            tf = counts[t]
            s += idf * (tf * (K1 + 1)) / (tf + K1 * (1 - B + B * dl / avgdl))
        out[name] = s
    return out


def main():
    if len(sys.argv) < 2:
        print('usage: python3 tools/bm25.py "query" [--corpus kb|company]')
        return 2
    query = sys.argv[1]
    corpus = "kb"
    if "--corpus" in sys.argv:
        corpus = sys.argv[sys.argv.index("--corpus") + 1]
    docs = kb_docs() if corpus == "kb" else company_docs()
    ranked = rank_with_scores(bm25_scores(query, docs))
    matched = [name for name, s in ranked if s > 0]
    print("BM25 (k1=%.1f, b=%.2f) over %d docs | query: %s" % (K1, B, len(docs), query))
    print_ranking("rank  doc                        score", ranked)
    print("docs scoring > 0: %d of %d" % (len(matched), len(docs)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
