# Session 18 — app security: passwords, login, access control and paid access

The full lesson text: your course page for session 18 (study notes + script). The hands-on exercise: `EXERCISE.md`.

The ideas, each with its place in the repo:

1. **Start from the map, not from fear** — the OWASP Top 10 2025: broken access control is still number 1, misconfiguration jumped to number 2, supply chain and exceptional conditions are the new entries. In the repo: `company/` — what a public bucket would leak (`company/index.json`, `products.csv`, `staff.csv`, `customers.csv`).
2. **Authenticated is not authorized** — IDOR: the bank-site demo (change the id in the URL, see someone else's account). In the repo: `sessions/18-app-security-auth-paywall/data/idor_requests.csv` — 60 authenticated requests, 17 of them reading other people's orders.
3. **Password rules moved on** — NIST SP 800-63B-4: length over complexity (15 without MFA, allow 64), no forced rotation, check breach lists. In the repo: `data/password_policy.md` — a policy that breaks every one of those rules.
4. **Store a hash, never the password** — salted, slow, memory-hard: Argon2id with the parameters inside the stored string. In the repo: `data/password_store.csv` — 15 unsafe rows next to 9 good ones.
5. **The right password is not enough** — credential stuffing: 23andMe lost 6.9 million people's data from ~14,000 reused passwords plus one sharing feature. In the repo: `data/stuffing_log.csv` + `data/relatives.csv` — 30 takeovers multiply into 9,825 exposed people.
6. **Buy login, do not build it** — a trusted authentication provider beats a hand-rolled one; passkeys make automated attacks nearly impossible (no mission — lesson text only).
7. **The JWT trap** — signed, not encrypted; `none` algorithm; parse is not verify; logout needs server-side revocation. In the repo: `data/tokens/customer.jwt` and `data/tokens/forged.jwt` — a real token and its forged twin.
8. **Paid access runs on webhooks** — verify the signature or you are consuming forgeries, and be idempotent or you refund twice (a duplicated event cost 149.00 USD in the practice data). In the repo: `data/webhook_events.jsonl` + `data/webhook_secret.txt`.
9. **The injection trio never died** — SQL injection, path traversal, XSS share one cause: trusted user input; the fixes are one line each. In the repo: `data/shop_app.py` — a vulnerable mini shop to attack and then fix.
10. **Generated code is guilty until verified** — AI-written code carries vulnerabilities at ~40% in the quoted study, and the executor never flags its own work; the scan belongs in the pipeline, on every change. In the repo: `runs/2026-12-03-weekly-report-planted-1/` — a planted wrong number the checks and reviewer caught.

The missions (each proves one idea on real repo files or clearly-marked practice data, one deliverable file per mission in your `s18` folder): t01 the public bucket · t02 IDOR · t03 passwords — rules and storage · t04 stuffing and the multiplier · t05 the JWT · t06 the webhook that lies · t07 the injection trio · t08 the planted number. Full steps: `EXERCISE.md`.

**To start:** make your `s18` folder next to the repo, do the missions in `EXERCISE.md`, then score yourself: `python3 sessions/18-app-security-auth-paywall/check_s18.py <your s18 folder>` — it must print PASS on all eight.
