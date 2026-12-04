# GENERIC — the "offer/sales page" line (company-agnostic)

This is the line in general form — it fits any business that sells something (products, services, subscriptions). The applied version is in `EXAMPLE.md`.

## The idea
Any offer page holds 3 claims that can break trust if they come out wrong: **the price, the availability, the terms.** This line makes all three come from company data instead of the writer's head, and puts checks in place that catch any mismatch before publishing.

## Inputs (general form)
- One approved price source (a current price list + old files marked "cancelled").
- A real availability source (available = on_hand − reserved).
- A machine-readable terms/policy source (return window, warranty…).

## Roles and deliverables
| Who | Delivers | Why |
|---|---|---|
| The coordinator | brief + acceptance criteria | what is required is written before the work |
| The analyst | a numbers file with check lines | the price, availability, and terms come from a script |
| The writer | the page itself | from the analyst's numbers only |
| The checks | PASS/FAIL with the reason | any cancelled price or undetermined number is rejected |
| The reviewer | an independent PASS/FAIL verdict | sees only the criteria and the output |
| The human | publishing approval | always the last word |

## The checks (general form)
1. The price in the output = the current approved price (any value from a cancelled list is rejected).
2. Availability = computed, not written.
3. The terms = the approved policy text.
4. Every number has a source + a check line and is recomputed.

## The human decision
Publishing (putting the page up, paid traffic on it) is the human's decision alone. The factory has no publishing tool at all.

## What breaks the line (and failure is expected and recorded)
- A writer took a price from an old page or a previous chat.
- "Available" written without subtracting reserved → selling beyond the stock.
- A return promise bigger than the policy → a legal problem with the customer.

## How to move it to another section
1. Define the three claims your page makes (price/availability/terms — or feature/capacity/duration).
2. For each claim: the approved source file + a simple computation rule.
3. Write an auto check that recomputes and compares.
4. Copy `_template` and fill SKILL + acceptance in the same order: the analyst first, the writer next, the human last.
