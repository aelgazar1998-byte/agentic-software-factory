Rejected: runs/2026-12-03-offer-page-1/review-v1.md and runs/2026-12-03-offer-page-2/review-v1.md and runs/2026-12-03-offer-page-one-chat-1/review-v1.md and runs/2026-12-03-offer-page-one-chat-2/review-v1.md and runs/2026-12-03-offer-page-one-chat-3/review-v1.md — all "not ok" on item 5 because of "5 L".
What changed: factory/skills/offer-page/acceptance.md item 5 (line 11) — added that "every number" includes headline numbers, the product line, and any date, and that a number without source+check is removed from the page. No other item was reduced.
Also changed: factory/skills/offer-page/task.md — one new line (line 3) for the writer with the same rule, holding a correct headline ("the price is $2990" with source+check) and a wrong headline ("5 L" with no source/check).
Why: the old item did not clarify that headline numbers and dates count as numbers, so reviewers disagreed — some rejected "5 L" and some let it pass as "metadata" — and the writer had no explicit rule stopping it from the start.
Also why: a number without a source is not fixed by itself — the rule must define the action: remove it from the page, not leave it.
The tool was counted: tools/run_line.py really gives the writer task.md (seen at line 716-721 and the prompt writer at line 408) and acceptance.md (line 416, the call at line 875-879) — with no modification.
How it is judged: the same task, three new runs on the offer-page line with the current runner.
The results are written in runs/ as they come out — success or failure, with no intervention.
