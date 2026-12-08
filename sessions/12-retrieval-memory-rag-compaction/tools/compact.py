#!/usr/bin/env python3
"""compact.py - smart truncation with a retrievable middle.

Naive truncation keeps the first N characters and drops the rest - the agent
forgets everything. Smart truncation keeps the head and the tail in the
context and stores the middle OUTSIDE it (the memory store), where the agent
can fetch it back by id when it needs to.

Usage: python3 tools/compact.py <file> [head_chars] [tail_chars]
Default: head 100, tail 100. The middle is written next to the input as
<file>.mid, and the tool proves the original can be rebuilt from the three
pieces.
"""
import os
import sys


def main():
    if len(sys.argv) < 2:
        print("usage: python3 tools/compact.py <file> [head_chars] [tail_chars]")
        return 2
    path = sys.argv[1]
    head_n = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    tail_n = int(sys.argv[3]) if len(sys.argv) > 3 else 100
    text = open(path, encoding="utf-8").read()
    total = len(text)
    head = text[:head_n]
    tail = text[-tail_n:]
    middle = text[head_n:total - tail_n]
    mid_path = path + ".mid"
    with open(mid_path, "w", encoding="utf-8") as fh:
        fh.write(middle)
    kept = len(head) + len(tail)
    rebuilt = head + open(mid_path, encoding="utf-8").read() + tail
    print("file: %s" % path)
    print("chars total: %d" % total)
    print("kept in context (head %d + tail %d): %d chars = %.1f%%" % (head_n, tail_n, kept, 100.0 * kept / total))
    print("stored outside (id: %s): %d chars" % (os.path.basename(mid_path), len(middle)))
    print("round trip head + middle + tail == original: %s" % (rebuilt == text))
    return 0


if __name__ == "__main__":
    sys.exit(main())
