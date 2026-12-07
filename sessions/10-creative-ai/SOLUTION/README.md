# SOLUTION — the saved session 10 solution

Every deliverable in `s10/` was produced by really running the numbers on this repo and
on the practice data — nothing typed from memory. Score them all at once:

    python3 sessions/10-creative-ai/check_s10.py sessions/10-creative-ai/SOLUTION/s10

- **t02 — the latent.** A script computed 256×256×3 = 196,608 values against
  32×32×8 = 8,192 latents (ratio 24) and the raw 30 s 1080p 30 fps RGB clip =
  5,598,720,000 bytes ≈ 5.6 GB for one training example.
- **t04 — the guidance scale.** A group-by over `data/guidance_runs.csv` printed mean
  quality and diversity per level (diversity 0.820 → 0.116, quality peaking at 8 with
  8.94 and falling to 8.20 at 12, saturated 3/5 only at 12).
- **t05 — the unit test.** Read from the recorded planted run
  `runs/2026-12-03-offer-page-planted-1` (a frozen archive, not modified): the
  `checks/check_old_refs.py` exit=1 block copied verbatim out of `check-v1.txt`, the
  reviewer's blocking item, and the gate's "output rejected by design". Running
  `/run-planted offer-page old-price` makes a fresh folder with the same verdict.
- **t07 — the latency budget.** A script over `data/voice_pipeline.csv`: engine total
  485 ms, + 3 hops × 75 ms = 710 ms distributed, + 3 × 5 ms = 500 ms co-located, saved
  210 ms = 29.6%, and RTF = 5/10 = 0.5.
- **t09 — the mean.** A script over `data/blurbs.txt`: 7 of 10 start with "Introducing",
  seamless and everyday in 10 of 10, no digit anywhere; the rewrite anchors on the real
  ATL-WM-105 row of `company/products.csv` (Atlas Digital Air Fryer 5 L) and the real
  2,990 USD price from `company/prices_us.csv`.
- **t11 — the brand spec.** A scorer written against the rules of `company/tone.md`
  printed 5 violations on `data/ad_draft.md` (2 long sentences, longest 52 words;
  12,000 and 2,990 with no source line; 3 exaggeration hits) and 0 on the fixed draft,
  which carries `Source: company/prices_us.csv` and the real kitchen-small returns rule
  from `company/policy_rules.csv` (14 days, unused).
- **t13 — the slop tells.** A scanner over `data/landing_draft.html` found all 7 planted
  tells (purple gradient background, gradient logo, italic headline, emoji in the
  headline, letter-spaced all-caps pill, "Scroll to explore", decorative blob), and the
  fix table replaces each with a concrete choice.

The practice files under `data/` are marked "PRACTICE DATA - invented for training" —
they exist only for these missions and nothing in `company/` or `factory/` was touched.
