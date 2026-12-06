# Mission 6 — vague against verifiable

**The counts** (`factory/skills/offer-page/acceptance.md`): **10** numbered items — **6** tagged [auto] (a script decides, with the evidence recorded) and **4** tagged [reviewer] (a human judge decides from the output alone).

**What item 5 gained** (from diffing `acceptance.before.md` against `acceptance.md` — item 5 is the only line that changed): "headline numbers, the product line, and any written date, with no exceptions" — plus the ending: a number without a source and a check line is removed from the page, not left there.

That is the vague-to-verifiable move in the repo's own history: the before version said "every number", and the writer read "every number" as the numbers it had already covered — two runs rejected v1 over the "5 L" in the title. The after version enumerates where numbers hide, with no exceptions, and every run after it passed at v1.

**The human item:** item 6 — the tone follows `company/tone.md`: short direct sentences, no exaggeration and no promise beyond policy. No rule can judge a promise; a human reads it. It is tagged [reviewer], so it cannot hide inside the automatic items.

**Where criteria live:** inside the acceptance file itself (`acceptance.md`), written **before the work**, and a copy travels inside the run folder so the reviewer counts them after — the criteria travel with the work instead of staying in the reviewer's head, and they expose drift when the work changes.
