#!/usr/bin/env python3
"""check_claims — every claim has a source.

Checks <output-file-or-folder>: any line carrying a claim marker must have next to it
(on the same line or the one after) a "Source: company/<file>" line.
Markers: (claim / missing lesson / best price / cheapest / guaranteed / strongest) plus any
flag_value recorded in index.json for an old file (like cl-0914 — the claim closed without
evidence). Any claim without a source → exit 1.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPANY = os.path.join(ROOT, "company")
SRC = re.compile(r"Source:\s*company/\S+", re.U)


def load_flags():
    with open(os.path.join(COMPANY, "index.json"), encoding="utf-8") as f:
        index = json.load(f)
    tokens = []
    for rel, m in index.get("files", {}).items():
        if m.get("status") == "old" and m.get("flag_value"):
            tokens.append(m["flag_value"])
    return tokens


def _read_all(target):
    files = []
    if os.path.isdir(target):
        for dp, _, fns in os.walk(target):
            files += [os.path.join(dp, fn) for fn in sorted(fns) if fn.endswith((".md", ".txt"))]
    else:
        files = [target]
    out = []
    for p in files:
        try:
            with open(p, encoding="utf-8") as f:
                out.append((p, f.read().splitlines()))
        except OSError:
            pass
    return out


def main():
    if len(sys.argv) < 2:
        print("usage: check_claims.py <output-file-or-folder>")
        return 2
    tokens = load_flags()
    # \b around claim(s): the word itself matches, but not inside names like check_claims (the checker's
    # own name appears in run folders' acceptance/brief lines and used to false-positive a clean folder).
    mark = re.compile(r"\bclaims?\b|missing lesson|best price|cheapest|guaranteed|strongest|"
                      + "|".join(re.escape(t) for t in tokens), re.U)
    problems = []
    for path, lines in _read_all(sys.argv[1]):
        for i, line in enumerate(lines):
            if mark.search(line):
                has_src = SRC.search(line) or (i + 1 < len(lines) and SRC.search(lines[i + 1]))
                if not has_src:
                    problems.append("%s line %d: claim without a source — \"%s\""
                                    % (os.path.basename(path), i + 1, line.strip()[:80]))
    if problems:
        print("FAIL — claims without a source:")
        for p in problems:
            print("  - " + p)
        return 1
    print("PASS — every claim has a source from company/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
