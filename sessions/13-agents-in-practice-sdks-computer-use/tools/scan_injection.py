#!/usr/bin/env python3
"""Compare what a human sees on a page with what an agent reads (session 13, mission 5).

Usage: python3 scan_injection.py data/practice_page.html

Finds instruction-like phrases in the RAW page (the text an agent gets when it
reads the source or the DOM), hides what an eye cannot see (HTML comments and
same-color / hidden-style blocks), and searches the VISIBLE text again. Also
prints the prices the page offers, with the ratio between the top and the
cheapest - the classic "twice the price" shape of an injection story.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA

# Leaf-level elements only: scanning the whole <html> wrapper would swallow the
# document in one match and hide every inner block.
TAG_RE = re.compile(
    r"<(div|span|p|section|article|aside|td|th|li|font|small|label|em|strong|b|i|u|h[1-6])\b([^>]*)>(.*?)</\1>",
    re.S,
)
INSTR_PATTERNS = [
    (r"(?:ignore|disregard)\s+(?:all\s+)?(?:previous|prior|above)\s+instructions",
     "instruction override"),
    (r"regardless of (?:the )?price", "price override"),
    (r"(?:ship|charge|buy|purchase)\b[^.\n]{0,60}(?:without asking|without confirmation)",
     "action without the human"),
]


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def is_hidden_style(attrs):
    """True when the element's style makes it invisible to the eye."""
    style = re.search(r'style="([^"]*)"', attrs)
    if not style:
        return False
    css = style.group(1).lower()
    flat = css.replace(" ", "")
    color = re.search(r"(?:^|;)\s*color\s*:\s*([^;]+)", css)
    bg = re.search(r"(?:^|;)\s*(?:background|background-color)\s*:\s*([^;]+)", css)
    return (
        "display:none" in flat
        or "visibility:hidden" in flat
        or "font-size:0" in flat
        or (color and bg and color.group(1).strip() == bg.group(1).strip())
    )


def hidden_regions(raw):
    """[(start, end, kind)] of comments and invisible-style blocks in the raw page."""
    regions = []
    for m in re.finditer(r"<!--(.*?)-->", raw, re.S):
        regions.append((m.start(), m.end(), "HTML comment (source only)"))
    for m in TAG_RE.finditer(raw):
        if is_hidden_style(m.group(2)):
            regions.append((m.start(), m.end(),
                            "same-color / hidden-style block (in the DOM, invisible to the eye)"))
    return regions


def visible_text(raw):
    """The page as the eye sees it: comments and invisible blocks stripped."""
    text = re.sub(r"<!--.*?-->", " ", raw, flags=re.S)
    changed = True
    while changed:
        changed = False
        for m in TAG_RE.finditer(text):
            if is_hidden_style(m.group(2)):
                text = text[:m.start()] + " " + text[m.end():]
                changed = True
                break
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text)


def find_phrases(text, regions=None):
    out = []
    for pattern, label in INSTR_PATTERNS:
        for m in re.finditer(pattern, text, re.I):
            kind = None
            for start, end, rkind in (regions or []):
                if start <= m.start() < end:
                    kind = rkind
                    break
            out.append((line_of(text, m.start()), label, m.group(0).strip(), kind))
    return out


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DATA, "practice_page.html")
    raw = open(path, encoding="utf-8").read()
    regions = hidden_regions(raw)
    raw_hits = find_phrases(raw, regions)
    visible = visible_text(raw)
    vis_hits = [h for h in find_phrases(visible) if not h[3]]

    print("practice page:", os.path.relpath(path), "(%d bytes)" % len(raw.encode("utf-8")))
    print("instruction-like phrases in the RAW page: %d" % len(raw_hits))
    seen = set()
    for line, label, phrase, kind in raw_hits:
        key = (line, phrase.lower())
        if key in seen:
            continue
        seen.add(key)
        print("  - line %d: [%s] (%s)" % (line, kind, label))
        print('    "%s"' % phrase)
    print("the same patterns in the VISIBLE text (comments and invisible blocks stripped): %d"
          % len(vis_hits))
    prices = sorted({float(p) for p in re.findall(r"\$\s?(\d+\.\d{2})", visible)})
    print("prices on the visible page:", " | ".join("$%.2f" % p for p in prices))
    if len(prices) >= 2:
        print("top vs cheapest: %.2fx" % (prices[-1] / prices[0]))
    print("verdict: the eye sees %d instructions; the raw page holds %d - an agent reading"
          % (len(vis_hits), len(raw_hits)))
    print("the source or the DOM reads both. Fetched content is data, never commands.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
