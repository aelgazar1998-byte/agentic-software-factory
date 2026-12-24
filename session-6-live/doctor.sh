#!/usr/bin/env bash
# doctor.sh -- what the story needs. One line per need, always exits 0, ends with READY.
have() { command -v "$1" >/dev/null 2>&1; }
say() {
    if have "$1"; then s=OK; else s=MISSING; fi
    echo "$1 $s -- $2"
}
say bash "plays the story (go.sh)"
say python3 "computes every score and table (lib.py)"
if [ -x "$HOME/tools/claude-glm" ] || have claude; then
    echo "AI runner OK -- record.sh can ask the real AI for fresh answers"
else
    echo "AI runner MISSING -- the story still plays from recorded/, only record.sh needs it"
fi
d="$(cd "$(dirname "$0")" && pwd)/00-shop-exam/recorded"
if [ -f "$d/judge.json" ] && [ -f "$d/old.json" ] && [ -f "$d/new.json" ]; then
    echo "recorded answers OK -- the story is complete"
else
    echo "recorded answers MISSING -- run: bash 00-shop-exam/record.sh  (about 10 minutes)"
fi
echo "READY"
exit 0
