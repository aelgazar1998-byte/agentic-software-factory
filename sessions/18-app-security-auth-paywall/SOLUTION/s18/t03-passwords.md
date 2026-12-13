# t03 — passwords: the rules and the storage

## Script output

```
$ python3 audit_t03.py   (reads data/password_store.csv + data/common_passwords.txt)

users in store: 24
plaintext rows: 6
unsalted MD5 rows: 5
unsalted SHA-1 rows: 4
unsafely stored (plain + md5 + sha1): 15
argon2id rows: 9
identical hash pairs (same password proven): 1
unsafe rows whose password is on the breached list: 14
argon2 params in every safe row: {'m=19456,t=2,p=1'}
```

The duplicated value: users C-107 and C-108 hold the exact same 32-char MD5 —
same hash, so same password (`password12`), known with zero cracking, exactly
like Meera = Sita in the talk.

## Policy rules NIST SP 800-63B-4 rejects

| Atlas Shop policy says | NIST SP 800-63B-4 says |
|---|---|
| minimum 8 characters | 15 characters minimum when the password is the only factor; 8 is acceptable only with MFA |
| maximum 20 characters | allow at least 64 characters — people need room for passphrases |
| forced upper + digit + symbol | forced mixtures are explicitly discouraged |
| rotate every 90 days | no periodic rotation — change only on evidence of compromise |
| recovery via security questions | knowledge-based recovery questions are banned |
| no breach-list check | check each new password against common and breached lists and reject it — this store alone would have blocked 14 of the 15 unsafe passwords |

## The sentence

With plaintext rows and unsalted MD5/SHA-1 in the table, this store repeats
RockYou 2009 (32 million plaintext passwords) and LinkedIn 2012 (unsalted
SHA-1, ~117 million accounts, 90% cracked in days) — the two breaches from the
talk — while the 9 argon2id rows (`$argon2id$v=19$m=19456,t=2,p=1$...`, the
OWASP minimum: 19 MiB, 2 passes, 1 thread) would survive the same theft.
