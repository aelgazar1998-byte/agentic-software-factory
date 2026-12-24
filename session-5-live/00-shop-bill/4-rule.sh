#!/bin/bash
# 4-rule.sh -- a free rule first: it sorts what it knows, says not sure for the rest
cd "$(dirname "$0")" || exit 1
mkdir -p out
python3 rule4.py json
python3 rule4.py
