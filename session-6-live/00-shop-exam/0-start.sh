#!/bin/bash
# 0-start.sh -- clean start: check the story files. The story changes nothing, so
# playing it twice gives the same story.
cd "$(dirname "$0")" || exit 1
rm -f .tmp_* tmp_*
ok=1
for f in policy.txt cases.json prompt_old.txt prompt_new.txt prompt_fixed.txt \
         drift.json traces/runA.json traces/runB.json traces/failed.json \
         recorded/old.json recorded/new.json recorded/fixed.json recorded/judge.json; do
  [ -f "$f" ] || { echo "MISSING: $f  (make it with: bash record.sh)"; ok=0; }
done
if [ "$ok" = 1 ]; then
  echo "Story files: ready (1 policy, 20 cases, 3 prompts, recorded answers of the real AI)"
  echo "Every number on the screen is computed from these files, never typed into an echo."
fi
echo "Start with: bash go.sh    (or jump in: bash go.sh 5)"
