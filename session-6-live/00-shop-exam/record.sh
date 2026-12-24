#!/bin/bash
# record.sh -- ask the real AI once for every case and save the answers with the date.
# The story steps replay these files and say on screen that they are recorded.
# Never edit a recorded answer. To refresh one set: bash record.sh new  (or old/fixed/judge)
set -u
cd "$(dirname "$0")" || exit 1
. ./ai.sh
WORK=$(mktemp -d /tmp/s6rec.XXXXXX); trap 'rm -rf "$WORK"' EXIT
mkdir -p recorded
MODEL="claude"; [ -x "$HOME/tools/claude-glm" ] && MODEL="glm-5.3-flash"
TODAY=$(date +%F)

record_set() {                                   # $1 = prompt name (old / new / fixed)
  local name="$1" id q msg out tries f
  mkdir -p "$WORK/$name"
  python3 mk.py questions > "$WORK/$name/list.tsv"
  export GLM_SLOT_DIR="/tmp/glm-live-rec-$name"
  while IFS=$'\t' read -r id q; do
    f="$WORK/$name/$id.txt"
    msg=$(python3 mk.py message "$name" "$id")
    out=""
    for tries in 1 2 3; do
      out=$(AI_SECONDS=50 ai -p "$msg")
      [ -n "$out" ] && break
      echo "case $id ($name): no answer, retry $tries"
      sleep 3
    done
    printf '%s' "$out" > "$f"
    [ -n "$out" ] || echo "case $id ($name): the AI gave no answer, saved empty (run again later)"
  done < "$WORK/$name/list.tsv"
  python3 mk.py merge "$name" "$WORK/$name" "$MODEL" "$TODAY"
}

judge_run() {
  local out tries
  export GLM_SLOT_DIR="/tmp/glm-live-rec-judge"
  for tries in 1 2 3; do
    out=$(AI_SECONDS=50 ai -p "$(python3 mk.py judge_prompt)")
    [ -n "$out" ] && break
    sleep 3
  done
  printf '%s' "$out" > "$WORK/judge.txt"
  python3 mk.py merge_judge "$WORK/judge.txt" "$MODEL" "$TODAY" \
    || echo "judge: strange answer, saved nothing -- read it: cat $WORK/judge.txt (kept 5 s)"
  [ -f "$WORK/judge.txt" ] && cp "$WORK/judge.txt" recorded/judge_raw.txt 2>/dev/null
}

case "${1:-all}" in
  all)   record_set old & record_set new & record_set fixed & wait; judge_run ;;
  judge) judge_run ;;
  old|new|fixed) record_set "$1" ;;
  *) echo "usage: bash record.sh [all|old|new|fixed|judge]"; exit 1 ;;
esac
