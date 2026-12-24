#!/bin/bash
# 8-errors.sh -- two errors side by side, from a small local server on this machine
cd "$(dirname "$0")" || exit 1
mkdir -p out
rm -f out/srv8.port
python3 srv8.py >/dev/null 2>&1 &
SPID=$!
for i in $(seq 1 25); do [ -f out/srv8.port ] && break; sleep 0.2; done
if [ -s out/srv8.port ]; then
  python3 err8.py "$(cat out/srv8.port)"
else
  python3 nosrv8.py
fi
kill "$SPID" 2>/dev/null
wait "$SPID" 2>/dev/null
