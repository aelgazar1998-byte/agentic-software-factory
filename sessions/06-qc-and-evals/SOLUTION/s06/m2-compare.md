# Mission 2 — control totals, two extractions, and the third agent

## (1) The anchor: the printed control totals

From `data/source_ledger.md`:

- Control total September 2026: 13,240 USD
- Control total October 2026: 10,400 USD
- Control total November 2026: 12,870 USD

## (2) The diff between extraction A and extraction B

Exactly three differences:

| entry | A says | B says |
|---|---|---|
| T-302 (printer service contract) | 7,560 | 7,650 |
| T-203 (courier fees October) | in October | in September |
| T-201 (marketing) | "marketing — social ads" | "marketing — search ads" |

## (3) Each difference resolved against the source

- T-302: the source row says 7,650 — B is right. A swapped digits (7,560).
- T-203: the source row for T-203 carries date 2026-10-02 and sits in the October table — A is right. B placed it in September.
- T-201: the source row says "marketing — social ads" — A is right. B invented "search ads".

## (4) Which months fail before resolving (against the control totals)

- A November: 12,780 against control 12,870 — fails (by the 90 USD the digit swap cost).
- B September: 15,150 against control 13,240 — fails (it absorbed T-203).
- B October: 8,490 against control 10,400 — fails (it lost T-203).

A's September and October balance; B's November balances. The totals point at the month with the problem before any line is compared.

## (5) Final totals after resolving

September 13,240 · October 10,400 · November 12,870 — all three match their printed control totals.

## Why the extractors must never see each other's work

Two agents given the same instructions who never see each other's work make different mistakes — that is what makes the diff between them informative; if the second could see the first, it would copy it, the diff would be empty, and the control total would be the only line left standing between the run and a quietly wrong ledger.
