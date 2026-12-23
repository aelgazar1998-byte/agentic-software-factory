#!/bin/bash
cd "$(dirname "$0")" || exit 1
echo "CUT THE FILES INTO SMALL PIECES (one sentence each)"
echo
python3 rag.py count
