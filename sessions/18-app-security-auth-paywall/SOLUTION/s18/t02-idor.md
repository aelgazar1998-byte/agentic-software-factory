# t02 — IDOR: authenticated is not authorized

## Script output

```
$ python3 audit_t02.py   (reads sessions/18-app-security-auth-paywall/data/idor_requests.csv)

total requests: 60
authenticated (auth_ok=yes): 60
order-page requests: 53
IDOR leaks (owner != caller): 17
distinct victims: 9
callers abusing: 17
admin-endpoint calls: 7 | by non-admin roles: 4
app_decision on every leaked row: {'allowed'}
```

## The two sentences

The app did the authentication half: all 60 requests came from logged-in users
with a valid session (auth_ok = yes on every row). It never did the
authorization half: it never asked "does this user own this object?" or "is
this role allowed on this endpoint?" — so 17 order lookups returned other
people's data and 4 non-admin roles reached the admin refund function, and the
app_decision column still says `allowed` on every one of them.

## The one-line fix

On every request check object-level authorization (caller == object_owner
before returning the order) and function-level authorization (role == admin
before the admin endpoint) — authorization at the object and the function, not
more login screens.
