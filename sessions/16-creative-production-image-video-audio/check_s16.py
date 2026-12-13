#!/usr/bin/env python3
"""Score the session 16 missions.

Usage: python3 check_s16.py <path-to-your-s16-folder>

Reads the deliverable files the exercise names (s16/t02-price-per-image.md, ...)
and checks each one holds the numbers and phrases its Answer standard requires.
Prints PASS or FAIL per mission. Exit 0 only if every mission passes;
exit 1 if the folder is missing, empty, or any mission fails.

Every number below was produced by a script actually run on the session's data
files and on the repo (see SOLUTION/README.md for the exact commands and outputs).
"""
import os
import re
import sys

# Each requirement is: a string that must appear, a tuple of accepted
# alternatives, ("re", pattern) for a required regex, or
# ("count", pattern, minimum) for a regex that must match at least N times.
MISSIONS = [
    ("mission 2 — one unit of measure", "t02-price-per-image.md", [
        "USD per image",
        "0.06", "5.82",
        ("97.0x", "97x", "97.0"),
        ("0.003", "$0.003"),
        ("0.291", "$0.291"),
        ("0.134", "$0.134"),
        "2.17",
        "Z Image Turbo",
        "Nano Banana Pro",
        ("stays out", "skipped", "no number"),
        "from your head",
    ]),
    ("mission 4 — the quality ladder and the draft trick", "t04-quality-ladder.md", [
        "0.006", "0.053", "0.211",
        ("35.2x", "35.2"),
        ("6.5x", "6.5"),
        "64.02",
        ("3.201", "$3.201"),
        "6.42",
        ("0.321", "$0.321"),
        ("2.880", "$2.880", "2.88"),
        ("90.0%", "90%"),
        "cheapest tier that passes",
        ("routing.md", "cheap tier", "mid tier"),
        "up one tier",
    ]),
    ("mission 5 — the character sheet is an acceptance sheet", "t05-character-sheet.md", [
        "360",
        "front", "left profile", "right profile", "back",
        ("re", r"(?i)4 full"),
        ("re", r"(?i)3 close"),
        ("close-up", "close up", "closeups", "close-ups"),
        "compositionally neutral",
        "ingredient",
        ("headshot", "one image"),
        ("spin", "turn", "rotation"),
        ("two for two", "2 for 2", "two-for-two"),
        "written before the work",
        ("start image", "start frame"),
    ]),
    ("mission 7 — the video prompt has an Audio field", "t07-video-prompt.md", [
        "Subject", "Action", "Style", "Context",
        "Audio:",
        "no background music",
        "1080p", "16:9",
        ("first frame", "first-frame"),
        ("last frame", "last-frame"),
        ("up to 3", "3 images"),
        "ATL-RF-001",
        ("20990", "20,990"),
        "2026-10-01",
        "Source: company/prices_us.csv",
        "80",
        ("wc -w", "word count", "words"),
        "tone.md",
    ]),
    ("mission 8 — prose first, then tags", "t08-voice-music.md", [
        "prose",
        ("re-count", r"\[[a-z][a-z -]{1,24}\]", 4),
        ("4", "four"),
        "Turbo",
        "real-time",
        "voice agents",
        "flagship",
        "Wild",
        "Mini",
        "generic",
        "v2.5",
        ("licensed", "partnership"),
        ("dance"),
    ]),
    ("mission 9 — the fair comparison and the unstable ranking", "t09-video-arena.md", [
        "720p",
        ("8 seconds", "8s"),
        ("five tests", "5 tests"),
        "Seedance 2.0",
        "Seedance 2.5",
        "42", "44",
        "changed",
        ("0.30", "$0.30"),
        ("5.40", "$5.40"),
        ("18x", "18x "),
        ("re", r"(?i)(10-second|10 second)"),
    ]),
    ("mission 11 — the vision review loop", "t11-vision-loop.md", [
        ("re", r"2026-12-03-offer-page"),
        "PASS",
        "check_run.py",
        "[auto]",
        "[reviewer]",
        "12",
        "8",
        "4",
        "measure:",
        "eyes:",
        "bounding box",
        "tokens",
        ("hallucination", "hallucinate", "hallucinations"),
        "_template.spec.md",
        "recreate this layout",
        "70",
        "dark mode",
        "Goal",
        "Gate",
        "nothing leaves without it",
        "no, this is training",
    ]),
]


def met(text, req):
    if req[0] == "re":
        return re.search(req[1], text) is not None
    if req[0] == "re-count":
        return len(re.findall(req[1], text)) >= req[2]
    low = text.lower()
    if isinstance(req, tuple):
        return any(alt.lower() in low for alt in req)
    return req.lower() in low


def main():
    if len(sys.argv) != 2:
        print("usage: python3 check_s16.py <your s16 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL — no folder at %s — make your s16 folder first." % folder)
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
        missing = []
        for req in reqs:
            if not met(text, req):
                if req[0] == "re":
                    missing.append(req[1])
                elif req[0] == "re-count":
                    missing.append("%s (at least %d times)" % (req[1], req[2]))
                elif isinstance(req, tuple):
                    missing.append(" or ".join(req))
                else:
                    missing.append(req)
        if missing:
            print("FAIL — %s (%s): missing %s" % (title, fname, ", ".join(missing)))
            all_ok = False
        else:
            print("PASS — %s (%s)" % (title, fname))
    if all_ok:
        print("all seven missions PASS — session 16 done.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
