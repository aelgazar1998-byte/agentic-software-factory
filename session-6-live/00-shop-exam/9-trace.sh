#!/bin/bash
# 9-trace.sh -- step 9: a written trace (policy never opened), then the real cause in our prompt.
cd "$(dirname "$0")" || exit 1
python3 lib.py trace
