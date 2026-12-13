# Session 18 — how the solution was produced

Every deliverable in `s18/` was produced by really running the mission: each
number below came out of a script executed on the repo (or on the clearly
marked practice files), not from memory. All scripts were plain `python3`
stdlib one-off readers, run from the repo root (the folder that contains
`company/`).

## What was run, per mission

- **t01 public bucket** — a script read `company/index.json` (printed 24 files,
  3 with status=old and their names) and counted rows in `company/products.csv`
  (401, header column `unit_cost_usd`), `company/staff.csv` (120),
  `company/customers.csv` (1800, columns `name` + `email`). Then the
  public/internal split was written by hand from those headers.
- **t02 IDOR** — a script read `data/idor_requests.csv` (PRACTICE DATA): 60
  requests, all authenticated; 17 order requests whose `object_owner` differs
  from the caller, touching 9 victims by 17 callers; 4 admin-endpoint calls
  from non-admin roles; `app_decision` = `allowed` on every leaked row.
- **t03 passwords** — a script classified the 24 rows of
  `data/password_store.csv`: 6 plaintext, 5 unsalted MD5 (32 chars), 4 unsalted
  SHA-1 (40 chars) = 15 unsafe; 9 argon2id rows sharing
  `$argon2id$v=19$m=19456,t=2,p=1$`; 1 duplicated stored value (C-107 = C-108,
  same password, no cracking); 14 of the 15 unsafe passwords matched
  `data/common_passwords.txt` by hashing the list words with MD5/SHA-1 and
  comparing. The NIST table was written from the talk's SP 800-63B-4 rules.
- **t04 stuffing** — a script read `data/stuffing_log.csv` (1,200 attempts, 312
  distinct IPs, 1,164 failed, 36 successes on 30 accounts) and joined the
  taken-over accounts to `data/relatives.csv` (9,795 matches) — total exposed
  30 + 9,795 = 9,825.
- **t05 JWT** — a script split each token on dots and base64url-decoded the
  first two segments: `customer.jwt` = 3 segments, 43-char signature, HS256,
  role customer, exp 2026-12-31; `forged.jwt` = alg none, 0-char signature,
  role admin, same sub C-104. Nothing was encrypted — everything read without
  the key.
- **t06 webhooks** — a script recomputed HMAC-SHA256 over
  `event_id|type|amount_usd` with the secret in `data/webhook_secret.txt`:
  37 events; 28 valid; 4 missing sig; 5 bad sig; 9 to reject; `evt_ref_0003`
  appears twice (298.00 USD refunded where 149.00 USD is correct — extra
  149.00 USD).
- **t07 injection** — the three attacks were run against
  `data/shop_app.py` from the repo root and the output copied verbatim (hidden
  product `Atlas Proto Fryer (internal)` at 999.00 USD leaked by
  `OR 1=1`; `ATLAS-PRACTICE-SECRET-001` read through `../`; the `<img ...>`
  echoed raw). A fixed copy (parameterized `?`, `os.path.basename`,
  `html.escape`) was written outside the session folder and the same three
  attacks re-run: empty search, FileNotFoundError + exit 1, escaped preview.
- **t08 planted** — `python3 checks/check_run.py
  runs/2026-12-03-weekly-report-planted-1` printed FAIL and exited 1 (the
  `8007` vs `3007` bullet is quoted verbatim from `check-v1.txt`); the same
  command with `--planted` printed PASS and exited 0. `planted.md` and
  `gate.md` supplied the two other verbatim quotes.

## Notes

- `data/` and everything in it is PRACTICE DATA invented for training — the
  Atlas Shop, its tokens (signed with the practice secret `atlas-dev-secret`),
  and `shop_app.py` are deliberately wrong and must never be copied anywhere
  real.
- The fixed shop copy from mission 7 was intentionally kept out of the session
  folder: writing the fix is the learner's job; the solution only records its
  output.
- Checker: `python3 sessions/18-app-security-auth-paywall/check_s18.py
  sessions/18-app-security-auth-paywall/SOLUTION/s18` → all eight PASS.
