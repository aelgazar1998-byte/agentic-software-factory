#!/bin/bash
# 1-nicer.sh -- step 1: two recorded pairs where the new prompt reads nicer.
cd "$(dirname "$0")" || exit 1
python3 lib.py nicer
