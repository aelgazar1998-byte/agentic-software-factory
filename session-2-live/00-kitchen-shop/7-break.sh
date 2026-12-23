#!/bin/bash
# 7-break.sh -- someone changes the price on the page by mistake
cd "$(dirname "$0")" || exit 1
price=$(grep -oE '\$[0-9]+' brief.txt | head -1)
[ -f index.html ] && [ -n "$price" ] || { echo "Run the earlier steps first"; exit 1; }
python3 - "$price" <<'PY'
import sys
t = open("index.html", encoding="utf-8").read()
open("index.html", "w", encoding="utf-8").write(t.replace(sys.argv[1], "$94"))
PY
echo "Someone changed the price on the page: $price became \$94"
echo "The page still opens and still looks fine."
