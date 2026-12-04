#!/bin/sh
# export.sh — the publishable copy of the factory in <dest>.
# usage:  bash tools/export.sh <dest>
# what happens:
#   1) a full copy without: .git / .claude / .mcp.json / __pycache__ / runs/archive-*
#   2) inside runs/: any local path before the factory folder is replaced with <repo>/ in text files only,
#      and every redacted file is recorded in <dest>/runs/REDACTED.md (path + what changed + why).
#   3) the evidence (mtimes and files) stays like the source — the run check walks the copy the way it
#      walks the original, and the only allowed difference is what is recorded in REDACTED.md verbatim
#      (see checks/check_run.py).
set -eu
[ $# -eq 1 ] || { echo "usage: bash tools/export.sh <dest>"; exit 2; }
REPO=$(cd "$(dirname "$0")/.." && pwd)
DEST=$1
case "$DEST" in /*) ;; *) DEST="$PWD/$DEST" ;; esac
mkdir -p "$DEST"

# 1) copy: rsync keeps mtimes and permissions — the evidence check needs them like the original
rsync -a \
  --exclude='.git' --exclude='.git/' \
  --exclude='.claude' --exclude='.claude/' \
  --exclude='.mcp.json' --exclude='.mcp.json.new' \
  --exclude='__pycache__' \
  --exclude='runs/archive-*' \
  "$REPO/" "$DEST/"

# 2) redaction of the local path inside runs/ -> <repo>/ + the REDACTED.md record
REPO="$REPO" DEST="$DEST" python3 - <<'PY'
import os

repo = os.environ["REPO"]
dest = os.environ["DEST"]
from_prefix = repo + os.sep          # the local path before the factory folder (every path to redact starts with it)
marker = "<repo>/"
runs = os.path.join(dest, "runs")
lines = []
for dp, dirs, fns in os.walk(runs):
    dirs.sort()
    for fn in sorted(fns):
        p = os.path.join(dp, fn)
        try:
            with open(p, encoding="utf-8") as f:
                text = f.read()
        except (OSError, UnicodeDecodeError):
            continue                 # not a text file — we do not touch it
        n = text.count(from_prefix)
        if not n:
            continue
        st = os.stat(p)              # keep the mtime — the evidence check compares against it
        with open(p, "w", encoding="utf-8") as f:
            f.write(text.replace(from_prefix, marker))
        os.utime(p, (st.st_atime, st.st_mtime))
        rel = os.path.relpath(p, dest).replace(os.sep, "/")
        lines.append((rel, n))

out = os.path.join(runs, "REDACTED.md")
with open(out, "w", encoding="utf-8") as f:
    f.write("# REDACTED — what was changed in the runs/ copy here\n\n")
    f.write("this copy was exported for publishing: any local path before the factory folder in the text files of runs/ ")
    f.write("was replaced with \"<repo>/\".\nthe run check accepts only the difference recorded here verbatim ")
    f.write("(recorded + the marker present in the file) — any other difference it rejects, like the original.\n\n")
    if not lines:
        f.write("no file was redacted — runs/ is clean as built.\n")
        print("export: no local paths inside runs/")
    else:
        f.write("| File | What changed | Why |\n|---|---|---|\n")
        for rel, n in lines:
            f.write("| %s | local path before the factory folder replaced with \"<repo>/\" (%d places) | " % (rel, n))
            f.write("the publishable copy without machine paths |\n")
        print("export: redacted paths in %d files — the record is in runs/REDACTED.md" % len(lines))
PY
echo "export: copy ready in $DEST"
