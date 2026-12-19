#!/usr/bin/env bash
# doctor.sh -- what the six labs need. One line per tool, always exits 0.
have() { command -v "$1" >/dev/null 2>&1; }
say() {
    if have "$1"; then s=OK; else s=MISSING; fi
    echo "$1 $s -- $2"
}
say python3 "labs 2, 3, 5, 6"
say git "labs 1 and 2 (keep the agent's work in a repo)"
say claude "lab 2 worker; any coding agent works for lab 1"
say docker "lab 4 only"
exit 0
