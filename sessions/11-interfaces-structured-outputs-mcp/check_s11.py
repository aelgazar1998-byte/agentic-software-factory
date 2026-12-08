#!/usr/bin/env python3
"""Score the session 11 missions.

Usage: python3 check_s11.py <path-to-your-s11-folder>

Reads the deliverable files the exercise names (s11/t01-ask-nicely-vs-constrain.md, ...)
and checks each one holds the numbers and phrases its Answer standard requires.
Prints PASS or FAIL per mission. Exit 0 only if every mission passes;
exit 1 if the folder is missing, empty, or any mission fails.

Every requirement below comes from a script actually run on the repo files
(see SOLUTION/README.md for the exact commands and outputs).
"""
import os
import re
import sys

# Each requirement is a string that must appear, a tuple of accepted
# alternatives, or ("re", pattern) for a required regex.
MISSIONS = [
    ("mission 1 — asking nicely vs constraining", "t01-ask-nicely-vs-constrain.md", [
        "files=22",
        "total_lines=337",
        "bad_json=0",
        "missing_contract_key=0",
        "secnds",
        ("suggesting", "constrain"),
        "strict",
        ("json_schema", "JSON Schema"),
        "Responses",
    ]),
    ("mission 2 — mask the tokens yourself", "t02-mask-simulator.md", [
        '{"value":"-4.5"}',
        "42",
        ("16 steps", "16"),
        ("13",),
        "29",
        "26",
        "grammar",
        "stack",
    ]),
    ("mission 3 — schema, shape, truth", "t03-schema-shape-truth.md", [
        "rows validated=100",
        "violations=0",
        "999",
        "1991",
        "2990",
        ("shape, not the truth", "shape not truth", "shape is not truth", "not the truth"),
        ("12 deliveries", "12"),
        "88.6",
    ]),
    ("mission 4 — examples and prompt structure", "t04-prompt-structure.md", [
        "32",
        ("absent", "missing"),
        "example",
        "final reminder",
        ("@@", "diff"),
        "25841020",
    ]),
    ("mission 5 — the tool is a contract", "t05-tool-contract.md", [
        "Ran 11 tests",
        "OK",
        "list_files",
        "get_file",
        "search",
        "6001",
        "get_approved_price",
        ("config dict", "flat"),
    ]),
    ("mission 6 — errors are prompts, and curate", "t06-errors-are-prompts.md", [
        "look for the current version instead",
        "status=old",
        "2026-05-01",
        "24",
        "21",
        ("isError", "error as text"),
    ]),
    ("mission 7 — skills are folders", "t07-skills-folders.md", [
        "118",
        "32",
        "41",
        "progressive disclosure",
        "frontmatter",
        "calc_numbers.py",
        "6",
    ]),
    ("mission 8 — drive the MCP server by hand", "t08-mcp-by-hand.md", [
        "2024-11-05",
        "company_door",
        "1.0.0",
        ("3 tools", "three tools"),
        "stdio",
        "tools/list",
        "stateless",
        "host",
        "client",
        "OAuth",
    ]),
]


def met(text, req):
    if isinstance(req, tuple) and req and req[0] == "re":
        return re.search(req[1], text) is not None
    if isinstance(req, tuple):
        return any(alt in text for alt in req)
    return req in text


def main():
    if len(sys.argv) != 2:
        print("usage: python3 check_s11.py <your s11 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL — no folder at %s — make your s11 folder first." % folder)
        return 1
    files = os.listdir(folder)
    if not any(f.endswith(".md") for f in files):
        print("FAIL — %s is empty — no deliverable files in it." % folder)
        return 1
    all_ok = True
    for title, fname, reqs in MISSIONS:
        path = os.path.join(folder, fname)
        if not os.path.isfile(path):
            print("FAIL — %s: missing %s" % (title, fname))
            all_ok = False
            continue
        text = open(path, encoding="utf-8", errors="replace").read()
        missing = [
            r[1] if isinstance(r, tuple) and r[0] == "re" else
            " or ".join(r) if isinstance(r, tuple) else r
            for r in reqs if not met(text, r)
        ]
        if missing:
            print("FAIL — %s (%s): missing %s" % (title, fname, ", ".join(missing)))
            all_ok = False
        else:
            print("PASS — %s (%s)" % (title, fname))
    if all_ok:
        print("all eight missions PASS — session 11 done.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
