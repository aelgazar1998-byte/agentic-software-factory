#!/usr/bin/env python3
"""tiny_bpe.py — a byte-pair-encoding (BPE) trainer you can read in one minute.

Session 09, idea 1: a model does not see letters — it sees token IDs from a
fixed vocabulary, built by BPE: start from the 256 byte tokens and repeatedly
merge the most frequent adjacent pair into a new token. This script is that
algorithm, small enough to read whole, run on a real repo file:

    python3 sessions/09-models-local-finetuning/tools/tiny_bpe.py company/tone.md --merges 60 --probe "returns policy"

It prints the corpus stats, the vocab size, the first merges, the compression,
and the probe text split into tokens with IDs. It is deterministic: a tie on
frequency breaks to the pair with the smaller IDs, so rerunning on the same
file and flags always gives the exact numbers the Answer standards expect.

Standard library only. English output only.
"""
import argparse
import os


def merge_once(ids, pair, new_id):
    out, i = [], 0
    n = len(ids)
    while i < n:
        if i < n - 1 and ids[i] == pair[0] and ids[i + 1] == pair[1]:
            out.append(new_id)
            i += 2
        else:
            out.append(ids[i])
            i += 1
    return out


def train(text, n_merges):
    ids = list(text.encode("utf-8"))
    merges = []  # ((a, b), new_id, count)
    for _ in range(n_merges):
        counts = {}
        for p in zip(ids, ids[1:]):
            counts[p] = counts.get(p, 0) + 1
        if not counts:
            break
        top = max(counts.values())
        pair = min(p for p, c in counts.items() if c == top)  # deterministic tie-break
        new_id = 256 + len(merges)
        merges.append((pair, new_id, top))
        ids = merge_once(ids, pair, new_id)
    return ids, merges


def encode(text, merges):
    ids = list(text.encode("utf-8"))
    for (pair, new_id, _c) in merges:
        ids = merge_once(ids, pair, new_id)
    return ids


def token_bytes(token, vocab):
    return vocab[token]


def show_bytes(b):
    return repr(b.decode("utf-8", "replace"))


def main():
    ap = argparse.ArgumentParser(description="train a tiny BPE tokenizer on a text file")
    ap.add_argument("corpus", help="text file to train on (a real repo file)")
    ap.add_argument("--merges", type=int, default=60, help="how many merges to learn (default 60)")
    ap.add_argument("--probe", default="returns policy", help="text to tokenize with the learned vocab")
    args = ap.parse_args()

    with open(args.corpus, encoding="utf-8") as f:
        text = f.read()

    raw = list(text.encode("utf-8"))
    ids, merges = train(text, args.merges)
    vocab = {i: bytes([i]) for i in range(256)}
    for (pair, new_id, _c) in merges:
        vocab[new_id] = vocab[pair[0]] + vocab[pair[1]]

    words = len(text.split())
    print("corpus file: %s" % args.corpus)
    print("corpus chars: %d   words: %d   utf-8 bytes: %d" % (len(text), words, len(raw)))
    print("raw byte tokens (the starting point, one token per byte): %d" % len(raw))
    print("merges learned: %d" % len(merges))
    print("vocab size: %d = 256 byte tokens + %d learned merges" % (256 + len(merges), len(merges)))
    print("corpus tokens after BPE: %d" % len(ids))
    if ids:
        print("compression: %.2f chars per token (a byte-level start is 1.00)" % (len(text) / len(ids)))
    print("first 5 merges (left token + right token -> new id, times it occurred):")
    for n, ((a, b), new_id, c) in enumerate(merges[:5], 1):
        print("  %d) %s (id %d) + %s (id %d) -> id %d   count %d" % (n, show_bytes(vocab[a]), a, show_bytes(vocab[b]), b, new_id, c))
    probe_ids = encode(args.probe, merges)
    pieces = [show_bytes(vocab[t]) for t in probe_ids]
    print('probe text: "%s"' % args.probe)
    print("probe ids: %s" % probe_ids)
    print("probe tokens: %d   pieces: %s" % (len(probe_ids), "|".join(pieces)))


if __name__ == "__main__":
    main()
