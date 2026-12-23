#!/bin/bash
# 6-open.sh -- open the page in the browser
cd "$(dirname "$0")" || exit 1
[ -f index.html ] || { echo "No page yet. Run: bash 5-build.sh"; exit 1; }
echo "Opening the page..."
if command -v open >/dev/null; then open index.html; else xdg-open index.html; fi
