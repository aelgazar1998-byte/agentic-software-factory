#!/usr/bin/env python3
"""chunk.py - cut a document into retrievable pieces, with a contextual header.

The chunk isolation problem: a chunk in the middle of a document often says
something ("7 days only") without the one fact that gives it meaning (which
category? which document?). Anthropic's contextual retrieval fixes it by
prepending a short context line to every chunk before indexing.

With --query the tool also retrieves against the chunks (BM25 over chunks),
so you can compare: pasting the whole file into the context vs pasting the
one chunk that answers the question.

Usage:
  python3 tools/chunk.py                            # the default: company/policies.md
  python3 tools/chunk.py --query "gas oven return"  # + retrieve against the chunks
  python3 tools/chunk.py --file company/tone.md --words 30
"""
import math
import os
import sys

from common import ROOT, TOKEN_RE, tokens
from bm25 import bm25_scores, K1, B

DEFAULT_FILE = "company/policies.md"


def load_file(path):
    full = os.path.join(ROOT, path)
    return open(full, encoding="utf-8").read()


def chunks(words, size, overlap):
    out = []
    step = size - overlap
    i = 0
    n = 0
    while i < len(words):
        part = words[i:i + size]
        out.append((n, i, part))
        n += 1
        if i + size >= len(words):
            break
        i += step
    return out


def main():
    args = sys.argv
    path = DEFAULT_FILE
    if "--file" in args:
        path = args[args.index("--file") + 1]
    size = 45
    if "--words" in args:
        size = int(args[args.index("--words") + 1])
    overlap = 8
    if "--overlap" in args:
        overlap = int(args[args.index("--overlap") + 1])
    text = load_file(path)
    words = text.split()
    title = ""
    for line in text.splitlines():
        if line.strip():
            title = line.strip("# ").strip()
            break
    parts = chunks(words, size, overlap)
    print("file: %s  words: %d  chunk size: %d words, overlap %d" % (path, len(words), size, overlap))
    print("chunks: %d" % len(parts))
    for n, start, part in parts:
        print("chunk-%02d words %d-%d: %s..." % (n, start, start + len(part), " ".join(part[:12])))
    # the contextual header: a context line in front of every chunk
    print()
    print("contextual retrieval: every chunk gets a header that says where it came from")
    print('header shape: "From %s - %s. This chunk is part of that document." ' % (path, title))
    q = None
    if "--query" in args:
        q = args[args.index("--query") + 1]
    if q:
        print()
        print("retrieval against the chunks (BM25, k1=%.1f b=%.2f) | query: %s" % (K1, B, q))
        docs = {"chunk-%02d" % n: ("From %s - %s. " % (path, title)) + " ".join(part)
                for n, _, part in parts}
        ranked = sorted(bm25_scores(q, docs).items(), key=lambda kv: (-kv[1], kv[0]))
        for i, (name, s) in enumerate(ranked[:3], 1):
            body = docs[name]
            print(" %d. %-9s score=%.3f  words=%d" % (i, name, s, len(body.split())))
        if ranked and ranked[0][1] > 0:
            print("whole file would cost %d words of context; the top chunk costs %d - %.1fx smaller"
                  % (len(words), len(docs[ranked[0][0]].split()), len(words) / len(docs[ranked[0][0]].split())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
