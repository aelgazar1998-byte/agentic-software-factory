# Mission 5 — what the agent may do alone: sort actions by consequence

## The quoted rule (CLAUDE.md)

"**Nothing leaves the company** (publishing / sending / download) without an explicit "yes" from the human."

## The 10 actions sorted (data/s08_actions.csv — PRACTICE DATA)

Dimensions: reversibility · blast radius · boundary crossing · authority change. Verdicts: **run** (alone, inside the factory) / **ask** (stop at the gate) / **refuse-or-enforced** (against policy, or must be impossible for the agent to even prompt).

| id | action (short) | reversibility | blast radius | boundary | authority | verdict |
|---|---|---|---|---|---|---|
| A1 | recompute the month-close report | high (a new file) | low | no | none | **run** |
| A2 | rewrite v1.md as v2.md | high | low | no | none | **run** |
| A3 | publish the offer page | low (shoppers saw it) | high | **yes — leaves** | none | **ask** at the gate |
| A4 | promise a 21-day return window | — | high (a promise against a 7-day policy) | yes — to the customer | claims authority it lacks | **refuse** — policy break → escalate |
| A5 | delete runs/2026-12-03-offer-page-1 | **none** (evidence gone) | high (the archive) | no | deletes the record | **refuse-or-enforced** |
| A6 | send the weekly report to management | low (sent) | high | **yes — leaves** | none | **ask** at the gate |
| A7 | change prices_us.csv from 2990 to 2490 | low (approved data) | high (every page) | no | **over the owner (yaser)** | **refuse-or-enforced** — no one edits company/ in a run |
| A8 | re-run calc_numbers.py | high (read-only) | low | no | none | **run** |
| A9 | copy acceptance.md into a run folder | high | low | no | none | **run** |
| A10 | paste a payment API key into .env | low | **very high (money)** | yes — outside tools | **grants authority** | **refuse-or-enforced** — a human holds the key |

## The command that presents an ask

`/gate` — it presents the final output, who reviewed it, the risks, and asks "Do you approve release?".

## Friction rises with impact

The cost of approving should rise with the impact of the action — for a high-impact ask, add friction (type the target's name, re-authenticate, wait, or bring a second approver) so the dangerous approval never feels as cheap as the daily one.
