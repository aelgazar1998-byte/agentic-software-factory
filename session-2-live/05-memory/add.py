# Appends one lesson to LEARNINGS.md as one line: date | source | lesson.
# Run it from this folder: python3 add.py "the lesson" --source "where it came from"
import datetime
import os
import sys

FILE = "LEARNINGS.md"


def refuse(reason):
    print(reason)
    sys.exit(2)


args = sys.argv[1:]
if not args or not args[0].strip():
    refuse("usage: python3 add.py \"the lesson\" --source \"where\"")
if "--source" not in args:
    refuse("no source: add --source \"where it came from\" (rc 2)")
i = args.index("--source")
if i + 1 >= len(args) or not args[i + 1].strip():
    refuse("no source: --source needs a word or two after it")
if not os.path.exists(FILE):
    refuse("missing file: LEARNINGS.md")
lesson = args[0].strip()
source = args[i + 1].strip()
line = "%s | %s | %s" % (datetime.date.today().isoformat(), source, lesson)
with open(FILE, "a", encoding="utf-8") as f:
    f.write(line + "\n")
print("added: " + line)
