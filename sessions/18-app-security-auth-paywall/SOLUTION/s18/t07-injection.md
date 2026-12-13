# t07 — the injection trio and their fixes

## The three attacks (verbatim output)

```
$ python3 sessions/18-app-security-auth-paywall/data/shop_app.py search "x%' OR 1=1 --"
Atlas Water Magic 105 — 2990.00 USD
Atlas Breeze AC 030 — 14900.00 USD
Atlas Compact Washer — 4300.00 USD
Atlas Mini Blender — 899.00 USD
Atlas Desk Fan 12 — 349.00 USD
Atlas Proto Fryer (internal) — 999.00 USD      <- the hidden row: AND hidden = 0 died to OR 1=1
exit=0

$ python3 sessions/18-app-security-auth-paywall/data/shop_app.py invoice "../PRACTICE_SECRET.txt"
ATLAS-PRACTICE-SECRET-001
invented staging credential for training — not a real secret
exit=0                                          <- ../ climbed out of the invoices folder

$ python3 sessions/18-app-security-auth-paywall/data/shop_app.py preview "<img src=x onerror=alert(1)>"
<img src=x onerror=alert(1)>
exit=0                                          <- a browser would execute this for every visitor
```

## The three one-line fixes (with the vulnerable lines)

| Bug | Vulnerable line in `data/shop_app.py` | Fix (the talk's wording) |
|---|---|---|
| SQL injection | `search()`: `"WHERE name LIKE '%" + term + "%' AND hidden = 0"` — the term is glued into the SQL | **parameterized query**: `WHERE name LIKE ?` with the term bound as a parameter — the quote travels as text, never as code |
| path traversal | `invoice()`: `path = os.path.join(folder, name)` — the name is used as given | **os.path.basename(name)** before joining — the dots and slashes are stripped, the last component only |
| XSS | `preview()`: `print(text)` — the text is echoed raw | **html.escape(text)** — `<` becomes `&lt;` and the browser renders text, not a tag |

## After the fix (verbatim output of the fixed copy)

```
$ python3 shop_fixed.py search "x%' OR 1=1 --"
(nothing — the payload is just a weird product name now; exit=0, hidden row still hidden)

$ python3 shop_fixed.py invoice "../PRACTICE_SECRET.txt"
FileNotFoundError: [Errno 2] No such file or directory: '.../invoices/PRACTICE_SECRET.txt'
exit=1                                          <- basename collapsed ../PRACTICE_SECRET.txt; the file cannot be reached

$ python3 shop_fixed.py preview "<img src=x onerror=alert(1)>"
&lt;img src=x onerror=alert(1)&gt;
exit=0                                          <- displayed as text, never executed
```

Same cause in all three, as the talk puts it: the app took what the user typed,
trusted it, and passed it to the database, the file system, or the browser
without checking — and each fix re-introduces the check the glue skipped.
