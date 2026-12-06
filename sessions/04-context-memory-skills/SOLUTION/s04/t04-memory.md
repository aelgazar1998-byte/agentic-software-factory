# Mission 4 — the company brain needs pruning

Command run (from the repo root):

```
python3 - <<'EOF'
import json,collections
f=json.load(open('company/index.json'))['files']
c=collections.Counter(v['status'] for v in f.values())
print('files:',len(f),'current:',c['current'],'old:',c['old'])
for k in sorted(f):
    if f[k]['status']=='old': print('old:',k)
EOF
python3 mcp/test_company_door.py
python3 -c "import sys; sys.path.insert(0,'mcp'); import company_door as d; print(d.tool_get_file({'path':'prices/prices_us_2026-05.csv'})['content'][0]['text'])"
```

Output:

```
files: 24 current: 21 old: 3
old: pages/offer-fryer-2026-10.md
old: prices/prices_us_2026-05.csv
old: support/claim-cl-0914.md
Ran 11 tests in 0.032s

OK
🚫 refused: prices/prices_us_2026-05.csv is marked status=old (last updated 2026-05-01), reason: cancelled price list (May) — closed on 2026-10-01. None of its prices is approved; ATL-WM-105 was 2490 there, the approved price is now 2990. — look for the current version instead (search or list_files).
```

**The sentence:** a brain that only searches serves a cancelled 2490 price with total confidence — search without pruning surfaces old facts as if they were current; what makes this memory trustworthy is provenance on every file (owner + updated + status in `company/index.json`), the refusal with the reason (`status=old`) at the only door, and the guard itself tested (`test_company_door.py`, 11 tests OK).
