#!/usr/bin/env python3
"""eval.py - the bake-off: four retrieval strategies against the eval set.

Reads data/eval_set.tsv (question TAB the one article that answers it) and
computes hit@1 and hit@3 for: BM25, the toy dense model, RRF fusion, and
RRF + the judge (rerank). This is the session's rule in action: any retrieval
technique gets measured on your own questions before it is adopted.

Usage: python3 tools/eval.py
"""
import os
import sys

from common import kb_docs, load_vectors, DATA
from bm25 import bm25_scores
from dense import dense_scores
from rrf import rrf_table, fuse
from rerank import judge


def eval_set():
    path = os.path.join(DATA, "eval_set.tsv")
    rows = []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        q, truth = line.split("\t")
        rows.append((q, truth))
    return rows


def hits(method, rows, docs, table):
    hits1 = hits3 = 0
    per = []
    for q, truth in rows:
        if method == "bm25":
            ranked = [(n, s) for n, s in sorted(
                bm25_scores(q, docs).items(), key=lambda kv: (-kv[1], kv[0]))]
        elif method == "dense":
            ranked = sorted(dense_scores(q, docs, table).items(), key=lambda kv: (-kv[1], kv[0]))
        elif method == "rrf":
            bm, de, k = rrf_table(q, docs)
            ranked = [(d, s) for d, s, _, _ in fuse(bm, de, k)]
        else:  # rrf + judge (rerank)
            bm, de, k = rrf_table(q, docs)
            stage1 = [d for d, _, _, _ in fuse(bm, de, k)[:5]]
            scored = sorted(((judge(q, docs[d], table)[0], d) for d in stage1), key=lambda r: (-r[0], r[1]))
            ranked = [(d, s) for s, d in scored]
        top = [d for d, _ in ranked]
        h1 = truth == top[0] if top else False
        h3 = truth in top[:3]
        hits1 += h1
        hits3 += h3
        per.append((q, truth, top[0] if top else "-", h1, h3))
    return hits1, hits3, per


def main():
    rows = eval_set()
    docs = kb_docs()
    table = load_vectors()
    print("eval set: %d questions, 1 relevant article each, corpus of %d articles" % (len(rows), len(docs)))
    print("%-8s %5s %5s" % ("method", "hit@1", "hit@3"))
    summary = {}
    for m in ["bm25", "dense", "rrf", "rerank"]:
        h1, h3, per = hits(m, rows, docs, table)
        summary[m] = (h1, h3)
        print("%-8s %2d/%d %2d/%d" % (m, h1, len(rows), h3, len(rows)))
    print()
    for m in ["bm25", "dense", "rrf", "rerank"]:
        h1, h3 = summary[m]
        print("%s miss at hit@1:" % m)
        _, _, per = hits(m, rows, docs, table)
        for q, truth, top, ok1, ok3 in per:
            if not ok1:
                print("  q: %-55s wanted %s, got %s" % (q[:55], truth, top))
    return 0


if __name__ == "__main__":
    sys.exit(main())
