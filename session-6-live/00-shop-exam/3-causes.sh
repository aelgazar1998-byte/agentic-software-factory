#!/bin/bash
# 3-causes.sh -- step 3: count the failures by cause, pick the one to fix first.
cd "$(dirname "$0")" || exit 1
python3 lib.py causes
