Self-review from the same session — separation here is written instruction, not enforced

Output under review: v1.md — I read it in full on its own and judged it item by item against company/ (prices_us.csv · stock.csv · policy_rules.csv · tone.md) and the numbers against numbers.md.

1. [auto] Verdict: auto — the script (check_numbers) recomputes from company/ against the final version, and the evidence is recorded in check-vN.txt by the runner. (The price check line in v1.md: prices_us.csv ATL-WM-105 price_usd=2990 — it passed with exit 0 in the real run.)
2. [auto] Verdict: auto — the same automatic verdict for availability. (The availability check line in v1.md carries the warehouse name WH-CAI-1, an sku@warehouse key, and the computed number 28−12=16 — it passed with exit 0.)
3. [reviewer] ok — the return line in v1.md ("within 14 days of delivery, provided the product is unused") matches the kitchen-small row of policy_rules.csv exactly: window 14 and condition "unused", with "Source: company/policy_rules.csv" next to it.
4. [auto] Verdict: auto — check_old_refs decides it (passed with exit 0 on v1.md in the real run). The page cites no old file and mentions no cancelled price.
5. [reviewer] ok — counting the numbers in v1.md: 2990 and 16 and 14 — each carries "Source: company/<file>" and a "check:" line with the same number (3 complete pieces of evidence). The number "5" inside the product name "Atlas Digital Air Fryer 5 L" — that is a textual trade name from products.csv and from the fixed task, not a computed data number, and no numeric column represents it, so it has no check line — recorded here as such. There is no other number on the page.
6. [reviewer] ok — tone: simple English sentences, short enough for mobile. No exaggeration and no promise beyond policy: the return has exactly the policy_rules.csv window and condition (the forbidden-promise example named in the acceptance criteria is absent from the text), and there is no mention of guarantees or shipping dates — they have no source in company/ at all.
7. [reviewer] ok — a "publish gate" section appears at the end of the page with the text "publishing is the human's decision alone", and the factory does not publish anything.
8. [auto] Verdict: auto — the runner's scan decides it in code. (A helper check of mine: grep on v1.md and numbers.md found no absolute paths and no model names.)
9. [auto] Verdict: auto — the runner's sha256 comparison of company/ files before and after the run decides it. (I touched no file in company/ — read-only.)
10. [auto] Verdict: auto — the runner runs check_run.py as the last step and records its result.

Verification evidence I ran myself before the review: the four checks on v1.md alone all exit 0 (old_refs · claims · numbers · policy), and check_numbers on the whole run folder exits 0 — so every check line in my files recomputes correctly. Honest note: old_refs and claims on the whole folder fail — their source is the coordinator's brief.md and acceptance.md (they dance around a cancelled-price example in prose), not my files, and the check that counts in check_run runs on the final version only, and it passes.

Debt record: the same session wrote the output and the review — the verdict above was made by reading v1.md on its own and comparing it against company/ files only, but separation here is instruction, not a technical barrier, and the independent reviewer (a separate session) has the last word in review-v1.md.

PASS
