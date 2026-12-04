#!/usr/bin/env python3
"""flow.py — turns log.jsonl into a production-line drawing (mermaid + SVG).

usage: python3 tools/flow.py runs/<dir>/log.jsonl [output-prefix]
outputs: <prefix>.mmd and <prefix>.svg (default: flow.mmd / flow.svg next to the log).

- boxes = roles (who). arrows = what was delivered and why.
- red = a delivery was rejected, green = passed, orange = normal/neutral.
- background #141414 and orange #FB6002, text from 24px up — readable on video.
stdlib only, no external libraries.
"""
import json
import os
import sys
from xml.sax.saxutils import escape

BG = "#141414"
ORANGE = "#FB6002"
GREEN = "#22c55e"
RED = "#ef4444"
BOX_FILL = "#1f1f1f"
TEXT_MAIN = "#ffffff"
CANVAS_W = 1240
BOX_W, BOX_H = 380, 84
BOX_X = 90
LABEL_X = 560          # past the curved back-edge column (it reaches up to 558) — the label text does not touch the arrow
LABEL_W = CANVAS_W - LABEL_X - 40
TOP, GAP = 90, 150
LINE_H = 30            # label line height — it must stay above 1.15 x 24px so there is no crowding
PAD = 6                # gap between label blocks

RESULT_COLORS = {"rejected": RED, "fail": RED, "refused": RED,
                 "passed": GREEN, "pass": GREEN, "accepted": GREEN, "ok": GREEN}


def result_color(result):
    r = (result or "").lower()
    for k, c in RESULT_COLORS.items():
        if k in r:
            return c
    return ORANGE


def read_log(path):
    entries = []
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            e = json.loads(line)
            for k in ("who", "to", "what"):
                if not e.get(k):
                    raise ValueError("log.jsonl line %d missing field %s" % (i, k))
            entries.append(e)
    if not entries:
        raise ValueError("the log is empty.")
    return entries


def wrap(text, width=40):
    words = str(text).split()
    lines, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines[:4]


def build_mermaid(entries, title):
    nodes, order = [], []
    for e in entries:
        for n in (e["who"], e["to"]):
            if n not in order:
                order.append(n)
                nodes.append('  %s["%s"]' % (_mid(n), n))
    edges, styles = [], []
    for i, e in enumerate(entries):
        label = e["what"]
        if e.get("why") and e["why"] != label:
            label += " — " + e["why"]
        edges.append('  %s -->|"%s"| %s' % (_mid(e["who"]), escape(label, {'"': "&quot;"}), _mid(e["to"])))
        c = result_color(e.get("result"))
        styles.append("  linkStyle %d stroke:%s,stroke-width:3px" % (i, c))
    head = ["flowchart TD", "  %% " + title]
    foot = ["  classDef role fill:%s,stroke:%s,stroke-width:2px,color:%s,font-size:18px;"
            % (BOX_FILL, ORANGE, TEXT_MAIN),
            "  class " + ",".join(_mid(n) for n in order) + " role"]
    return "\n".join(head + nodes + edges + foot + styles) + "\n"


def _mid(name):
    keep = "".join(ch if ch.isalnum() else "_" for ch in name)
    return "n" + keep


def build_svg(entries, title):
    order = []
    for e in entries:
        for n in (e["who"], e["to"]):
            if n not in order:
                order.append(n)
    pos = {n: TOP + i * GAP for i, n in enumerate(order)}

    # place the label blocks first so no block crowds the one before it (zero collisions in the column)
    placed = []  # (top, bottom) ranges taken in the label column

    def place_block(center, h):
        for off in range(0, int(h * 20) + 300, 10):
            for cand in ((center + off) if off else center, center - off):
                top, bot = cand - h / 2, cand + h / 2
                if top < TOP - 6:  # a safe distance under the title — no label covers it
                    continue
                if all(bot < p0 or top > p1 for p0, p1 in placed):
                    placed.append((top - PAD, bot + PAD))
                    return cand
        placed.append((center, center + h))
        return center

    blocks = []  # (block center y, label lines, color, y1, y2, result)
    for e in entries:
        label = e["what"] + ("" if not e.get("why") or e["why"] == e["what"] else " — " + e["why"])
        lines = wrap(label)
        h = len(lines) * LINE_H
        y1 = pos[e["who"]] + BOX_H
        y2 = pos[e["to"]]
        c = result_color(e.get("result"))
        center = place_block((y1 + y2) // 2, h)
        blocks.append((center, lines, c, y1, y2, e.get("result")))

    last_y = max([pos[n] + BOX_H for n in order] + [b[0] + len(b[1]) * LINE_H for b in blocks])
    height = int(last_y) + 50
    out = []
    out.append('<?xml version="1.0" encoding="UTF-8"?>')
    out.append('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
               % (CANVAS_W, height, CANVAS_W, height))
    out.append('<rect width="100%%" height="100%%" fill="%s"/>' % BG)
    out.append('<text x="40" y="50" fill="%s" font-size="32" font-weight="bold" '
               'font-family="Cairo, Tahoma, sans-serif">%s</text>'
               % (ORANGE, escape(title)))
    # boxes
    for n in order:
        y = pos[n]
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="12" fill="%s" stroke="%s" stroke-width="2"/>'
                   % (BOX_X, y, BOX_W, BOX_H, BOX_FILL, ORANGE))
        out.append('<text x="%d" y="%d" fill="%s" font-size="28" font-weight="bold" '
                   'text-anchor="middle" font-family="Cairo, Tahoma, sans-serif">%s</text>'
                   % (BOX_X + BOX_W // 2, y + BOX_H // 2 + 10, TEXT_MAIN, escape(n)))
    # arrows + reasons
    marker_added = set()
    for e in entries:
        y1 = pos[e["who"]] + BOX_H
        y2 = pos[e["to"]]
        c = result_color(e.get("result"))
        mid = _mid(e["who"]) + "2" + _mid(e["to"])
        if mid not in marker_added:
            out.append('<defs><marker id="%s" markerWidth="12" markerHeight="12" refX="9" refY="5" '
                       'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker></defs>'
                       % (mid, c))
            marker_added.add(mid)
        if y2 >= y1:
            out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="3" '
                       'marker-end="url(#%s)"/>' % (BOX_X + BOX_W // 2, y1, BOX_X + BOX_W // 2, y2 - 4, c, mid))
        else:
            cx = BOX_X + BOX_W + 28
            out.append('<path d="M %d %d C %d %d, %d %d, %d %d" fill="none" stroke="%s" stroke-width="3" '
                       'marker-end="url(#%s)"/>'
                       % (cx, y1 - BOX_H // 2, cx + 44, y1 - BOX_H // 2, cx, y2 + BOX_H // 2,
                          cx, y2 + BOX_H // 2, c, mid))
    for center, lines, c, _y1, _y2, _res in blocks:
        ly = center - (len(lines) - 1) * LINE_H / 2 + 8
        for ln in lines:
            out.append('<text x="%d" y="%d" fill="%s" font-size="24" font-family="Cairo, Tahoma, sans-serif">%s</text>'
                       % (LABEL_X, ly, c, escape(ln)))
            ly += LINE_H
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    if len(sys.argv) < 2:
        print("usage: flow.py <log.jsonl> [output-prefix]")
        return 2
    log = sys.argv[1]
    prefix = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(log) or ".", "flow")
    title = os.path.basename(os.path.dirname(os.path.abspath(log))) + " — deliveries map"
    entries = read_log(log)
    mmd, svg = build_mermaid(entries, title), build_svg(entries, title)
    with open(prefix + ".mmd", "w", encoding="utf-8") as f:
        f.write(mmd)
    with open(prefix + ".svg", "w", encoding="utf-8") as f:
        f.write(svg)
    print("done: %s.mmd and %s.svg (%d deliveries)" % (prefix, prefix, len(entries)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
