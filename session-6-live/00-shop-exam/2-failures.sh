#!/bin/bash
# 2-failures.sh -- step 2: six recorded answers of the new prompt that miss the fact.
cd "$(dirname "$0")" || exit 1
python3 lib.py fails
