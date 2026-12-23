#!/bin/bash
cd "$(dirname "$0")" || exit 1
echo "OUR SHOP FILES: $(ls docs | wc -l | tr -d ' ')"
echo
ls docs | awk '{printf "  %-22s", $0; if (NR%3==0) print ""} END {if (NR%3) print ""}'
echo
echo "The AI has never seen these."
