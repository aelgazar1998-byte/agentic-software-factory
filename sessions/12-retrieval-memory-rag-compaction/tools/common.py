#!/usr/bin/env python3
"""Shared helpers for the session 12 retrieval tools (stdlib only).

Paths are resolved from this file's location, so every tool works from any
folder - no absolute paths are stored anywhere.
"""
import glob
import os
import re

TOOLS = os.path.dirname(os.path.abspath(__file__))
SESSION = os.path.dirname(TOOLS)
DATA = os.path.join(SESSION, "data")
KB_DIR = os.path.join(DATA, "kb")
ROOT = os.path.dirname(os.path.dirname(SESSION))  # the business-factory repo root

TOKEN_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def tokens(text):
    """Lowercase word tokens; 'KB-403' stays one token."""
    return TOKEN_RE.findall(text.lower())


def kb_docs():
    """The practice corpus: {doc name: text}, sorted by name - deterministic."""
    docs = {}
    for p in sorted(glob.glob(os.path.join(KB_DIR, "*.md"))):
        docs[os.path.basename(p)] = open(p, encoding="utf-8").read()
    return docs


def company_docs():
    """A small real-file corpus from the repo's company/ (Atlas Home data)."""
    rel = [
        "company/policies.md",
        "company/policy_rules.csv",
        "company/tone.md",
        "company/index.json",
    ]
    docs = {}
    for r in rel:
        docs[r] = open(os.path.join(ROOT, r), encoding="utf-8").read()
    return docs


def load_vectors():
    """The toy embedding model: {word: [floats]} from data/mini_vectors.tsv."""
    path = os.path.join(DATA, "mini_vectors.tsv")
    rows = [l.rstrip("\n").split("\t") for l in open(path, encoding="utf-8") if l.strip()]
    head = rows[0]
    table = {}
    for r in rows[1:]:
        table[r[0]] = [float(x) for x in r[1:len(head)]]
    return table


def vec(table, text):
    """Mean of the known word vectors; unknown words are invisible to the model."""
    vs = [table[t] for t in tokens(text) if t in table]
    if not vs:
        return None
    n = len(vs[0])
    return [sum(v[i] for v in vs) / len(vs) for i in range(n)]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = sum(x * x for x in a) ** 0.5
    nb = sum(x * x for x in b) ** 0.5
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def rank_with_scores(scores):
    """[(doc, score)] sorted by score desc, name asc - stable and reproducible."""
    return sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))


def print_ranking(header, ranked, limit=None):
    print(header)
    rows = ranked if limit is None else ranked[:limit]
    for i, (doc, s) in enumerate(rows, 1):
        print("%2d. %-24s %.3f" % (i, doc, s))
