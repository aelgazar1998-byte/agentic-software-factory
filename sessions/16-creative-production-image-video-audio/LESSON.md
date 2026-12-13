# Session 16 — creative production: images, video, audio and vision review

The full lesson text: your course page for session 16 (study notes + script). The hands-on exercise: `EXERCISE.md`. Practice tables live in `data/` (invented for training).

The ideas, each with its place in the repo:

1. **One unit before any comparison** — every price converted to USD per image, and the row without a number stays out. In the repo: `company/tone.md` — never a number from your head.
2. **The same model, many doors** — platform credits, developer API, or a plan; the api beat the platform 2.17x on the premium model. In the repo: `factory/agents/routing.md` — the cheapest door that passes.
3. **Tokens, not images** — gpt-image-2 charges for the output tokens that draw the picture: a 35.2x ladder from low to high.
4. **A prompt has a structure** — subject, action, style, context; and a video prompt has an Audio field of its own: "no background music", written, not implied.
5. **Draft cheap, final premium** — 10 drafts on the cheap model + 1 final on the premium model = 90.0% saved; one credit wallet.
6. **Characters are acceptance criteria** — the 360 reference sheet (4 full shots + 3 close-ups) written before the work, used as an ingredient, proven by the spin test.
7. **The arena is read on the day** — same 720p, same 8 seconds, same five tests; six months later the winner changed. A ranking is a snapshot, not a fact.
8. **Prose first, then tags** — the script reads as plain prose, then audio tags direct the performance; v4 for made content, Turbo for real-time.
9. **Music has a licensed branch** — flagship for a clear idea, Wild first against generic output, and the licensed model for anything commercial.
10. **Vision review is a loop** — images enter the model as many tokens and a VLM can hallucinate, so every visual check gets a countable hook (fetch status, OCR, bounding box), and judgment stays with the reviewer. In the repo: `checks/` + the [auto]/[reviewer] owners in `factory/skills/offer-page/acceptance.md`.
11. **The screenshot is a spec** — "recreate this layout" fills the factory spec shape (`factory/specs/_template.spec.md`); about 70% match = iterate, a lost layout = regenerate; dark mode is one word.

**The missions** (one deliverable file per mission in your `s16` folder): t02 one unit of measure · t04 the quality ladder and the draft trick · t05 the character sheet · t07 the video prompt with an Audio field · t08 prose first, then tags · t09 the fair arena · t11 the vision review loop. Full steps: `EXERCISE.md`.

**To start:** make your `s16` folder next to the repo, do the missions in `EXERCISE.md`, then score yourself: `python3 sessions/16-creative-production-image-video-audio/check_s16.py <your s16 folder>` — it must print PASS on all seven.
