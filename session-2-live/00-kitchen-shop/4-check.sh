#!/bin/bash
# 4-check.sh -- opens index.html and looks for what the client asked for
cd "$(dirname "$0")" || exit 1
price=$(grep -oE '\$[0-9]+' brief.txt 2>/dev/null | head -1)
bad=0
look() {  # look <name> <text to find>
  if [ -f index.html ] && grep -qiF -- "$2" index.html; then echo "  YES   $1"
  else echo "  NO    $1"; bad=1; fi
}
echo "Checking the page..."
if [ -f index.html ]; then echo "  YES   the page exists"; else echo "  NO    the page exists"; bad=1; fi
look "the price is ${price:-\$49}" "${price:-\$49}"
look "the Order Now button" "Order Now"
look "free delivery" "free delivery"
echo
if [ $bad = 0 ]; then echo "RESULT: PASS"; else echo "RESULT: FAIL"; fi
exit $bad
