# t01 — valid credentials, no valid intent

Command run:

```bash
python3 checks/check_policy.py --company
```

Output verbatim:

```
FAIL — policy has a problem:
  - support_tickets.csv T-3051: agent promised 30 days and the window is 7 days (category personal-care) — a promise against policy.
```

The valid credential: promising a return window is a normal, allowed part of a support employee's job — the verb itself was in scope, exactly like the incident's valid key.

The invalid intent: 30 days for personal-care is beyond that category's 7-day window — the credential authorized an action, but the intent behind this particular action broke the owner's policy. And who catches it: a script catches it (`checks/check_policy.py --company` refuses, exit 1) — not a polite instruction in a prompt.
