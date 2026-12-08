#!/usr/bin/env python3
"""dense.py - semantic retrieval with a toy embedding model.

data/mini_vectors.tsv is the "model": each known word maps to a 10-dimension
vector, and words that mean similar things share a dimension. A document
vector = the mean of its known word vectors; ranking = cosine similarity.
Words the model does not know are invisible to it - exactly the blind spot a
real embedding model has on rare jargon and identifiers.

Usage:
  python3 tools/dense.py "how to change the hour on my machine"
  python3 tools/dense.py "KB-403"
"""
import sys

from common import kb_docs, load_vectors, vec, cosine, tokens, rank_with_scores, print_ranking


def dense_scores(query, docs, table):
    q = vec(table, query)
    unknown = [t for t in tokens(query) if t not in table]
    if q is None:
        print("query words the model does not know: %s" % ", ".join(unknown))
        print("-> the query vector is empty; every similarity is 0.0")
        return {name: 0.0 for name in docs}
    out = {}
    for name, text in docs.items():
        dv = vec(table, text)
        out[name] = cosine(q, dv) if dv is not None else 0.0
    return out


def main():
    if len(sys.argv) < 2:
        print('usage: python3 tools/dense.py "query"')
        return 2
    query = sys.argv[1]
    table = load_vectors()
    docs = kb_docs()
    ranked = rank_with_scores(dense_scores(query, docs, table))
    print("dense (toy embedding model, cosine) over %d docs | query: %s" % (len(docs), query))
    print_ranking("rank  doc                        cosine", ranked)
    return 0


if __name__ == "__main__":
    sys.exit(main())
