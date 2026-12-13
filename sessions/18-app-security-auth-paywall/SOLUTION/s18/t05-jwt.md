# t05 — the JWT: signed, not secret

## Script output

```
$ python3 audit_t05.py   (reads data/tokens/customer.jwt and data/tokens/forged.jwt)

customer.jwt: segments=3 signature_chars=43
  header : {"alg": "HS256", "typ": "JWT"}
  payload: {"sub": "C-104", "role": "customer", "exp": 1798752000}
  exp    : 2026-12-31
forged.jwt: segments=3 signature_chars=0
  header : {"alg": "none", "typ": "JWT"}
  payload: {"sub": "C-104", "role": "admin", "exp": 1798752000}
  exp    : 2026-12-31
readable without the key: yes — base64 only, nothing encrypted
```

## The three answers

**1. What could you read without the key?** Everything — both headers and both
payloads decode with plain base64url, no key needed. That proves the token is
**signed, not encrypted**: the signature protects the text against tampering,
it does not hide it (the talk's demo read the whole payload the same way).

**2. What is different in the forged token?** The algorithm flipped to `none`
(no signature at all — 0 signature characters) and the role claim flipped from
`customer` to `admin`, while keeping the same subject C-104 and the same exp.
A server that only decodes the payload would hand C-104 the admin role.

**3. Parse or verify — and what does real logout need?** The server must call
**verify** (check the signature against the algorithm it expects, and never
accept `none`), not parse — parse only decodes. And real logout needs
**server-side revocation**: clearing the token from the browser storage leaves
it perfectly valid until exp, so the server must track logged-out tokens.
