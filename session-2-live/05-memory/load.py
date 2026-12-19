# Shows the newest 20 lessons in LEARNINGS.md and copies older ones to archive.md.
# Run it from this folder: python3 load.py  (nothing is deleted, so it can run again)
import os
import sys

KEEP = 20
FILE = "LEARNINGS.md"
ARCHIVE = "archive.md"

if not os.path.exists(FILE):
    print("missing file: LEARNINGS.md")
    sys.exit(2)
with open(FILE, encoding="utf-8") as f:
    lessons = [l.rstrip("\n") for l in f if l.strip()]
shown = lessons[-KEEP:]
old = lessons[:-KEEP] if len(lessons) > KEEP else []
already = set()
if os.path.exists(ARCHIVE):
    with open(ARCHIVE, encoding="utf-8") as f:
        already = {l.rstrip("\n") for l in f if l.strip()}
new = [l for l in old if l not in already]
if new:
    with open(ARCHIVE, "a", encoding="utf-8") as f:
        f.write("\n".join(new) + "\n")
for l in shown:
    print(l)
print("loaded %d, archived %d" % (len(shown), len(old)))
