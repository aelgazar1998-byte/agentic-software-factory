#!/usr/bin/env python3
"""pr_check_install - the practice install hook for session 15 (PRACTICE TOOL - invented for training).

The layer-1 defence against slopsquatting, in one small script: read a package
install command, pull every package name out of it, and decide

    RUN - the name is in data/pr_packages.txt (the project's dependency list)
    ASK - the name is not in the list: a human reads it before anything runs

Usage:
    python3 pr_check_install.py "npm install requests"
    python3 pr_check_install.py "pip install fastjson-utils"
    python3 pr_check_install.py "npx some-name"

Handles pip / pip3 / npm / npx, chained commands ("a && b"), and any package
name the command mentions. Exit 0 = RUN, exit 1 = ASK.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KNOWN = os.path.join(HERE, "pr_packages.txt")
INSTALL = re.compile(r"\b(?:pip3?|npm|npx)\s+install(?:\s+-[A-Za-z-]+)*\s+([A-Za-z0-9@/._-]+)")
NPX_RUN = re.compile(r"\bnpx\s+(?!install)([A-Za-z0-9@/._-]+)")


def known():
    with open(KNOWN, encoding="utf-8") as f:
        return {ln.strip() for ln in f if ln.strip() and not ln.startswith("#")}


def main():
    if len(sys.argv) != 2:
        print('usage: python3 pr_check_install.py "<install command>"')
        return 2
    cmd = sys.argv[1]
    names = []
    for m in INSTALL.finditer(cmd):
        names.append(m.group(1).strip('"\''))
    for m in NPX_RUN.finditer(cmd):
        names.append(m.group(1).strip('"\''))
    if not names:
        print("no install command found in: %s" % cmd)
        return 2
    ok = known()
    bad = [n for n in names if n not in ok]
    if bad:
        print("ASK - not in this project's dependencies: %s" % ", ".join(bad))
        print("     check each name is a real, well-known package before approving.")
        return 1
    print("RUN - known name: %s (all in data/pr_packages.txt)" % ", ".join(names))
    return 0


if __name__ == "__main__":
    sys.exit(main())
