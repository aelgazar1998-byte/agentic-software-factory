#!/bin/bash
# 10-drift.sh -- step 10: example scores on three dates. The score falls. The alarm prints.
cd "$(dirname "$0")" || exit 1
python3 lib.py drift
