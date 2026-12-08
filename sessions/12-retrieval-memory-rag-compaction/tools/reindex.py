#!/usr/bin/env python3
"""reindex.py - "embeddings are cached compute": what a re-index actually redoes.

Reading company/index.json (the repo's own asset register), this prints:
  - the files you keep indexed (status current),
  - the files you must never index or fetch (status old),
  - the files updated after a cutoff date - the ONLY ones you re-embed.
That last line is the bill for the cache: like Cursor's Merkle trees, you pay
for what changed, not for the whole corpus, every time.

Usage: python3 tools/reindex.py [cutoff-date]   (default 2026-10-15)
"""
import json
import os
import sys

from common import ROOT


def main():
    cutoff = sys.argv[1] if len(sys.argv) > 1 else "2026-10-15"
    idx = json.load(open(os.path.join(ROOT, "company", "index.json"), encoding="utf-8"))
    files = idx["files"]
    current = {k: v for k, v in files.items() if v.get("status") == "current"}
    old = {k: v for k, v in files.items() if v.get("status") == "old"}
    changed = {k: v for k, v in current.items() if v.get("updated", "") > cutoff}
    print("company/index.json - %d files registered" % len(files))
    print("indexed (status current): %d files" % len(current))
    print("old, refused with a reason: %d files -> %s" % (len(old), ", ".join(sorted(old))))
    print("cutoff for the re-index: %s" % cutoff)
    print("updated after the cutoff - the only files you re-embed: %d of %d indexed (%.0f%%)"
          % (len(changed), len(current), 100.0 * len(changed) / len(current)))
    for k in sorted(changed):
        print("   %-32s updated %s" % (k, changed[k].get("updated")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
