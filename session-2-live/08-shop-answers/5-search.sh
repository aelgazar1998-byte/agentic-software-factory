#!/bin/bash
cd "$(dirname "$0")" || exit 1
echo "SEARCH: every chunk gets a score against the question."
echo "Code only, no AI. TOP 3:"
echo
python3 rag.py search question.txt
