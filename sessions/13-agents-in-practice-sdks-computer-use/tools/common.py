#!/usr/bin/env python3
"""Shared helpers for the session 13 tools (stdlib only).

Paths are resolved from this file's location, so every tool works from any
folder - no absolute paths are stored anywhere.
"""
import os
import re

TOOLS = os.path.dirname(os.path.abspath(__file__))
SESSION = os.path.dirname(TOOLS)
DATA = os.path.join(SESSION, "data")
ROOT = os.path.dirname(os.path.dirname(SESSION))  # the business-factory repo root

# The repo rule (CLAUDE.md): model names live only in factory/models.conf and the
# agent frontmatter. Session files write the routing tier instead, so the map
# below keys on the first letter of the engine token in the conf line
# (o = strong tier, s = mid tier, h = cheap tier) and the tools print the tier,
# never the name.
TIER_BY_INITIAL = {"o": "strong", "s": "mid", "h": "cheap"}


def tier_of(engine):
    """Map an engine command line from models.conf to its routing tier."""
    m = re.search(r"--model\s+(\S+)", engine)
    token = m.group(1) if m else engine
    return TIER_BY_INITIAL.get(token[:1].lower(), "strong")


def conf_roles():
    """[(role, engine line, tier)] for every role line in factory/models.conf."""
    rows = []
    path = os.path.join(ROOT, "factory", "models.conf")
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"([a-z-]+)=(.+)", line)
        if m:
            role, engine = m.groups()
            rows.append((role, engine.strip(), tier_of(engine)))
    return rows


def independence_rule():
    """The conf line that forbids writer and reviewer sharing one engine."""
    path = os.path.join(ROOT, "factory", "models.conf")
    for line in open(path, encoding="utf-8"):
        if "reviewer must differ from writer" in line:
            return line.strip().lstrip("# ").strip()
    return None
