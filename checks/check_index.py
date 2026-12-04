#!/usr/bin/env python3
"""check_index — the company/index.json index must match the files on disk exactly.
Exit: 0 = clean, 1 = a file missing from the index or an indexed file missing on disk.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPANY = os.path.join(ROOT, "company")
TEXT_EXT = (".md", ".csv", ".json", ".txt")


def main():
    with open(os.path.join(COMPANY, "index.json"), encoding="utf-8") as f:
        index = json.load(f)
    indexed = set(index.get("files", {}))
    on_disk = set()
    for dirpath, dirnames, filenames in os.walk(COMPANY):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for name in filenames:
            if not name.endswith(TEXT_EXT):
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), COMPANY)
            if rel != "index.json":
                on_disk.add(rel.replace(os.sep, "/"))
    problems = []
    for rel in sorted(on_disk - indexed):
        problems.append("not registered in the index (will not open): %s" % rel)
    for rel in sorted(indexed - on_disk):
        problems.append("registered in the index but missing on disk: %s" % rel)
    for rel, meta in index.get("files", {}).items():
        for key in ("owner", "updated", "status"):
            if key not in meta:
                problems.append("missing field %s in record: %s" % (key, rel))
    if problems:
        print("FAIL — index is wrong:")
        for p in problems:
            print("  - " + p)
        return 1
    print("PASS — index matches disk: %d files, all with owner/updated/status." % len(on_disk))
    return 0


if __name__ == "__main__":
    sys.exit(main())
