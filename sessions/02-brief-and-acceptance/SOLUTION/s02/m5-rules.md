# Mission 5 — the rule in words, and WHEN / SHALL

**The rule and its example** (`factory/skills/offer-page/task.md`): the numbers rule says every number on the page must carry a "Source: company/<file>" line and a "check:" line with the same number, and a number missing either is removed from the page. The example rides with it — and it is a wrong one too:

> A wrong headline: "Atlas Digital Air Fryer 5 L" (the number 5 has no source and no check line in `company/` — it is removed).

The rule is written in words first; the example only pins it down. An executor left with just the correct headline might never notice the rule — the wrong headline shows exactly where the line falls.

**C2 rewritten (WHEN / SHALL):**
- WHEN the login page takes longer than 2,000 ms to answer after the learner submits, SHALL show a retry message with the wait time.

**C3 rewritten (WHEN / SHALL):**
- WHEN a form is submitted with an empty email field, SHALL show an error next to that field and send nothing.

Each line: a condition anyone can set up, an observable behavior anyone can see — and a number, so no interpreter gets to decide what "fast" or "properly" means.
