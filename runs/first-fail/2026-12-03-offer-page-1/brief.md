# offer-page line brief — 2026-12-03

Task verbatim from SKILL.md, and the acceptance criteria are a copy next to it in acceptance.md.

---
name: offer-page
line: marketing — offer page: the price, stock and policy must match the company files
---

# The offer page line (marketing)

## Goal
A publish-ready offer page for one product: a title, the approved price, real availability, and a short return policy — every number in it matches the company files.

## Inputs
- `company/prices_us.csv` — the approved price (US market). `company/prices_uk.csv` for the UK market.
- `company/stock.csv` — true available = on_hand − reserved (for the warehouse serving the offer).
- `company/policy_rules.csv` + `company/policies.md` — the return windows.
- `company/tone.md` — the tone.

## Steps
1. The coordinator writes brief.md with the product and market (EG/SA) and a copy of acceptance.md into the run folder before any work.
2. **First** agent `analyst`: a script computes for the required product — the approved price, the warehouse availability (`sku@warehouse`), the return window — and writes `numbers.md` with `check:` lines (format: `check: stock.csv ATL-AC-030@WH-CAI-1 available=18`).
3. agent `writer` writes `v1.md` (the page) from the numbers.md numbers only — price, stock and policy unchanged.
4. The four checks: `check_old_refs` (catches a cancelled price like 2490) + `check_claims` + `check_numbers` + `check_policy` → check-v1.txt.
5. agent `reviewer` → review-v1.md. If FAIL → v2.md (3 rounds maximum).
6. gate.md: **publishing is the human's decision alone** — the factory has no publishing tool at all.

## Accept
- The price on the page = the approved price on today's list, verbatim (any other price = reject).
- Any availability number = on_hand − reserved, computed by a script (not a made-up "available").
- And the return policy is summarized with the same policy_rules.csv windows.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (publishing).


=== Acceptance criteria ===

# offer-page line acceptance criteria — written before the work, counted after the work

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work starts; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script, with evidence written in auto-vN.txt; the reviewer judges only [reviewer] items, from the output alone.

1. [auto] The price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` per market) for the same day — `check_numbers` recomputes it from company/ on the final version and it exits 0, with the result recorded in check-vN.txt.
2. [auto] Any stock-availability mention = a computed number (on_hand − reserved) for a warehouse named by a `check:` line with key `sku@warehouse` — `check_numbers` recomputes and exits 0 (if no stock is mentioned, the line is absent and the check passes).
3. [reviewer] The short policy line matches `policy_rules.csv` for the same category (window and condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] The page cites no old file and mentions no cancelled price — the `check_old_refs` check exits 0, recorded in check-vN.txt.
5. [reviewer] Every number on the page carries "Source: company/<file>" in the text and a "check:" line with the same number — read and counted from the output alone (the recompute is decided by auto item 1).
6. [reviewer] Tone follows `company/tone.md`: short, simple, direct sentences, no exaggeration and no promise beyond policy (for example "60-day guaranteed return" = reject).
7. [reviewer] The page has a clear place for the publishing decision: "publishing is the human's decision" — the factory performs no publishing.
8. [auto] No absolute path and no model mention in the text — the runner scans the output in code and counts in auto-vN.txt.
9. [auto] No file in `company/` is modified — the runner measures the sha256 of every company/ file before and after the run and they must be equal, with the comparison recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it as the last step and records its exit and result in the last auto file.
