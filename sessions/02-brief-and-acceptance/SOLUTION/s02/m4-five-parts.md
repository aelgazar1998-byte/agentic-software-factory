# Mission 4 — the five parts, on the real spec

**Word count:** `wc -w factory/specs/weekly-report.spec.md` → **775** words. Longer than the 97–159 the source blog used, but most of it is the missions table with exact commands; the skeleton is still short-spec shaped.

**The five-part map:**

| part | where it lives in the real repo |
|---|---|
| intent | a section: "## Goal" in the spec — one paragraph on what the report must say |
| acceptance criteria | a section: "## Acceptance" — it points at `factory/skills/weekly-report/acceptance.md`, written before the work |
| one worked example | not in this spec. The offer-page line keeps its example in `factory/skills/offer-page/task.md`: a correct headline and a wrong headline, with reasons |
| constraints | a sentence, not a section: "without anyone editing any `company/` file" |
| out of scope | missing — nothing names what the line must not touch |

**The repo's own brief-fix measurement** (from `RESULTS.md`, section "Before / after the brief fix"): before the fix **1 of 3** runs passed their first version (rounds 2 · 2 · 1); after the fix **3 of 3** (rounds 1 · 1 · 1). Three runs against three — a tiny sample, exactly as the file itself warns, and still the direction is unmistakable: the paper was corrected, and the rejections stopped.
