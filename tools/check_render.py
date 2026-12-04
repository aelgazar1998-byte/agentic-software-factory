#!/usr/bin/env python3
"""check_render — checks the flow.svg render with no external libraries: text without crowding,
boxes wide enough, font at 24px or more.

usage: python3 tools/check_render.py <file.svg> [<file2.svg> ...]   (or folders — it looks for flow.svg inside them)

The checks (approximate but conservative — character width ~= 0.62 x font size):
1. every text has font-size >= 24.
2. every text is inside the canvas borders.
3. box text (text-anchor=middle inside a rect) must fit inside the box with an 8px margin.
4. no two texts on top of each other: if their lines are close (same x) -> vertical gap >= 1.15 x font;
   if in the same vertical band -> their horizontal ranges must not intersect.
Exit: 0 = all clean, 1 = a violation was found (printed with the reason).
"""
import os
import sys
import xml.etree.ElementTree as ET

CHAR_W = 0.62          # estimated character width factor (conservative)
MIN_FONT = 24
NS = "{http://www.w3.org/2000/svg}"


def est_width(text, font):
    return len(text) * font * CHAR_W


def check_svg(path, problems):
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        problems.append("%s: broken XML (%s)" % (path, e))
        return
    w_attr = root.get("width")
    if not w_attr:
        problems.append("%s: no canvas width." % path)
        return
    canvas_w = float(w_attr)
    texts, rects = [], []
    for el in root.iter():
        tag = el.tag.replace(NS, "")
        if tag == "text":
            font = el.get("font-size")
            if font is None:
                problems.append("%s: text without font-size: %r" % (path, el.text))
                continue
            font = float(font)
            if font < MIN_FONT:
                problems.append("%s: font smaller than %d (found %.0f) in: %r" % (path, MIN_FONT, font, (el.text or "")[:30]))
            texts.append({"x": float(el.get("x", 0)), "y": float(el.get("y", 0)),
                          "f": font, "t": el.text or "",
                          "anchor": el.get("text-anchor", "start")})
        elif tag == "rect":
            rw = el.get("width") or ""
            if rw.isdigit() and float(rw) < canvas_w:  # skip the canvas background
                rects.append((float(el.get("x", 0)), float(el.get("y", 0)), float(rw), float(el.get("height", 0))))
    for t in texts:
        tw = est_width(t["t"], t["f"])
        x0 = t["x"] - tw / 2 if t["anchor"] == "middle" else t["x"]
        x1 = x0 + tw
        if x0 < -1 or x1 > canvas_w - 4:
            problems.append("%s: text outside the canvas: %r (estimated width %.0f)" % (path, t["t"][:30], tw))
        if t["anchor"] == "middle":
            box = next((r for r in rects if r[0] <= t["x"] <= r[0] + r[2] and r[1] <= t["y"] <= r[1] + r[3]), None)
            if box and tw > box[2] - 16:
                problems.append("%s: box too narrow for text %r (needs %.0f, box is %.0f)"
                                % (path, t["t"][:30], tw + 16, box[2]))
    # vertical crowding: texts with the same x must keep their distance
    cols = {}
    for t in texts:
        cols.setdefault(t["x"], []).append(t)
    for x, group in cols.items():
        group.sort(key=lambda t: t["y"])
        for a, b in zip(group, group[1:]):
            if b["y"] - a["y"] < max(a["f"], b["f"]) * 1.15:
                problems.append("%s: two texts overlapping at x=%.0f: %r and %r" % (path, x, a["t"][:20], b["t"][:20]))
    # horizontal intersection: texts in the same vertical band
    for i, a in enumerate(texts):
        aw = est_width(a["t"], a["f"])
        ax0 = a["x"] - aw / 2 if a["anchor"] == "middle" else a["x"]
        ax1 = ax0 + aw
        for b in texts[i + 1:]:
            if abs(a["y"] - b["y"]) >= max(a["f"], b["f"]):
                continue
            bw = est_width(b["t"], b["f"])
            bx0 = b["x"] - bw / 2 if b["anchor"] == "middle" else b["x"]
            bx1 = bx0 + bw
            if ax0 < bx1 - 4 and bx0 < ax1 - 4:
                problems.append("%s: two texts covering each other: %r and %r" % (path, a["t"][:20], b["t"][:20]))


def collect(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, _dirs, files in os.walk(p):
                for f in files:
                    if f.endswith(".svg"):
                        yield os.path.join(root, f)
        elif p.endswith(".svg"):
            yield p


def main():
    paths = sys.argv[1:]
    if not paths:
        print("usage: check_render.py <file.svg | folder> ...")
        return 2
    problems = []
    svgs = list(collect(paths))
    if not svgs:
        print("FAIL — no SVG file found in: %s" % ", ".join(paths))
        return 1
    for svg in svgs:
        check_svg(svg, problems)
    if problems:
        print("FAIL — %d render problems:" % len(problems))
        for p in problems:
            print("  - " + p)
        return 1
    print("PASS — %d SVG files: font >= %dpx, nothing outside the canvas, no crowding." % (len(svgs), MIN_FONT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
