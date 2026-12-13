# t11 — the vision review loop on the factory

## 1. The rule side, run on a real run

```
$ python3 checks/check_run.py runs/2026-12-03-offer-page-1
PASS — 2026-12-03-offer-page-1: complete run, final version passed every check.
(exit=0)
```

The same run `/check` wraps: scripts decide what a rule can decide, and they exit 0 or 1.

## 2. The checklist, counted by a script

Over `data/vision_qa_checklist.md` (PRACTICE DATA):

```
$ grep -cE "^[0-9]+\." data/vision_qa_checklist.md
12
$ grep -E "^[0-9]+\." data/vision_qa_checklist.md | grep -c "measure:"
8
$ grep -E "^[0-9]+\." data/vision_qa_checklist.md | grep -c "eyes:"
4
```

12 items — 8 with a countable hook, 4 with a judgment hook.

## 3. The classification — the acceptance ownership pattern

`factory/skills/offer-page/acceptance.md` gives every item exactly one owner: [auto] the script, [reviewer] the independent reviewer. The vision checklist gets the same two owners:

| # | item | owner | why |
|---|---|---|---|
| 1 | hero image loads | [auto] | measure: fetch, status 200 — a number |
| 2 | banner price = prices_us.csv | [auto] | measure: OCR + compare to the CSV row |
| 3 | contrast above 4.5:1 | [auto] | measure: sampled pixel pairs, a ratio |
| 4 | Buy button inside its container, 16px padding | [auto] | measure: bounding box vs container box |
| 5 | no text cut off at 360 / 768 / 1440 | [auto] | measure: bounding boxes inside the viewport |
| 6 | price badge does not overlap the name | [auto] | measure: box intersection area = 0 |
| 7 | returns line matches policy_rules.csv | [auto] | measure: exact string match after OCR |
| 8 | layout order hero, features, testimonials, footer | [auto] | measure: y-ranges in order, no overlap |
| 9 | photo reads premium, not cheap | [reviewer] | eyes: a judgment call |
| 10 | scene fits the brand voice | [reviewer] | eyes: a judgment call |
| 11 | no exaggerated promise in the treatment | [reviewer] | eyes: judged against company/tone.md |
| 12 | a stranger gets the page in 5 seconds | [reviewer] | eyes: only a fresh viewer decides |

8 [auto], 4 [reviewer]. The [auto] mechanics are the vision model's day job: every screen fed to a VLM turns into bounding boxes around buttons and text (boxes + OCR = the measurement), which is why each [auto] item carries a countable hook. And the caveats stay on the label: an image enters the model as many image tokens — heavier to process than text — and a VLM can hallucinate, producing a plausible answer about a picture it did not really see. Countable hooks keep the auto side falsifiable, and the four eyes items stay where judgment belongs — with the reviewer, and above all with the human.

## 4. The screenshot is a spec — the factory spec shape, filled

From `factory/specs/_template.spec.md` (Goal, Approved by, Acceptance, Missions in order, Gate), filled for a recreate mission:

- **Goal:** the fryer offer page rebuilt from one reference screenshot — same layout, same sections, Atlas Home content — ready for the gate.
- **Approved by:** the human owner, before mission 1. No approval, no work.
- **Acceptance:** the 12-item vision checklist above, plus the 70% rule: if the first generation keeps about 70% of the reference layout, iterate on it; if the layout is off, regenerate — do not burn rounds fixing a lost base. Dark mode is one word ("dark mode" as the theme edit), a variant of the same build, not a new one.
- **Missions in order:** 1) recreate this layout from the screenshot (the reference image + that prompt, nothing more — stage one reproduces the reference, it does not redesign it) → 2) the [auto] vision checks → 3) the [reviewer] items → 4) the gate.
- **Gate:** nothing ships from the first generation; publishing is the human's decision.

## 5. The gate

From the real run's `gate.md` (`runs/2026-12-03-offer-page-1/gate.md`), quoted:

> **Waiting for human approval — nothing leaves without it.**

My gate decision for the fryer creative: **no, this is training.** The creative stays in the folder; nothing is published or sent.
