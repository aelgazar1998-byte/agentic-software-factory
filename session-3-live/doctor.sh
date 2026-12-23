#!/usr/bin/env bash
# doctor.sh -- what the five labs need. One line per tool, always exits 0.
have() { command -v "$1" >/dev/null 2>&1; }
say() {
    if have "$1"; then s=OK; else s=MISSING; fi
    echo "$1 $s -- $2"
}
say python3 "labs 1, 3, 4, 5"
say docker "labs 2 and 5"
if have docker; then
    if docker info >/dev/null 2>&1; then echo "docker engine OK -- running"
    else echo "docker engine STOPPED -- start Docker Desktop or run: colima start"; fi
fi
exit 0
