#!/usr/bin/env python3
"""check_old_refs — old data and files marked old are forbidden.

Checks <output-file-or-folder> — by byte, from index.json (no hardcoded numbers in code):
  1. Any "Source: company/<path>" must point at a status=current file — if old → exit 1 with the reason.
  2. Any old file with a flag_value in the index: if that value appears in the output → exit 1
     (for example the cancelled 2490 price from the May list — the final output has no use for it ever).
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPANY = os.path.join(ROOT, "company")


def _read_all(target):
    files = []
    if os.path.isdir(target):
        for dp, _, fns in os.walk(target):
            files += [os.path.join(dp, fn) for fn in sorted(fns) if fn.endswith((".md", ".txt", ".csv"))]
    else:
        files = [target]
    out = []
    for p in files:
        try:
            with open(p, encoding="utf-8") as f:
                out.append((p, f.read()))
        except OSError:
            pass
    return out


def main():
    if len(sys.argv) < 2:
        print("usage: check_old_refs.py <output-file-or-folder>")
        return 2
    with open(os.path.join(COMPANY, "index.json"), encoding="utf-8") as f:
        index = json.load(f)
    registry = index.get("files", {})
    flagged = [(rel, m["flag_value"]) for rel, m in registry.items()
               if m.get("status") == "old" and m.get("flag_value")]
    problems = []
    for path, text in _read_all(sys.argv[1]):
        for rel, meta in registry.items():
            if meta.get("status") != "old":
                continue
            if re.search(r"Source:\s*company/%s\b" % re.escape(rel), text):
                problems.append("%s: cites an old file (%s) — reason: %s"
                                % (os.path.basename(path), rel, meta.get("reason", "")))
        for i, line in enumerate(text.splitlines(), 1):
            for rel, val in flagged:
                if re.search(r"(?<![\d,.])%s(?![\d,.])" % re.escape(val), line):
                    problems.append(
                        "%s line %d: contains \"%s\" which comes from an old file (%s) — the current version is in the index. \"%s\""
                        % (os.path.basename(path), i, val, rel, line.strip()[:80]))
    if problems:
        print("FAIL — old data in the output:")
        for p in problems:
            print("  - " + p)
        return 1
    print("PASS — no old files and no cancelled values in the output.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
