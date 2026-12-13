# SOLUTION — the session 16 model deliverables

Every deliverable in `s16/` was produced by really running the commands on this repo and on the
session's practice tables — nothing typed from memory. Score them all at once:

```
python3 sessions/16-creative-production-image-video-audio/check_s16.py \
        sessions/16-creative-production-image-video-audio/SOLUTION/s16
```

It must print PASS on all seven missions.

## The practice tables (`data/`, invented for training)

- `image_prices_2026-11-16.csv` — a price snapshot: 4 credit-platform rows, 5 API rows, 3 plan
  rows, 1 app row with no number. One credit = 0.05 USD on the platform.
- `gpt_image2_quality.csv` — the gpt-image-2 token ladder: low / medium / high, image output
  tokens and seconds for the same prompt.
- `video_arena_snapshots.csv` — two arena snapshots (2026-06-09 and 2026-12-08), five tests,
  720p, 8 seconds, plus cost per 10-second video.
- `vision_qa_checklist.md` — 12 visual QA items: 8 with a `measure:` hook, 4 with an `eyes:` hook.

## How each mission was solved

- **t02 — one unit of measure.** A csv script converted every row of
  `data/image_prices_2026-11-16.csv` to USD per image (credits x 0.05 for platform rows, the
  price column for API rows, monthly price / images for plans), skipped the ChatGPT row that
  carries no number, and printed the sorted table: cheapest 0.003 (Z Image Turbo), most
  expensive 0.291 (Nano Banana Pro via the platform), gap 97.0x; Nano Banana Pro doors 0.134
  (api) vs 0.291 (platform) = 2.17x.
- **t04 — the ladder and the trick.** Script A: image_output_tokens x 30 / 1M on
  `data/gpt_image2_quality.csv` = 0.006 / 0.053 / 0.211 USD, so high = 35.2x the price and 6.5x
  the time of low. Script B on the price snapshot: 11 finals on premium = 64.02 credits =
  3.201 USD; 10 cheap drafts + 1 premium final = 6.42 credits = 0.321 USD; saved 2.880 USD =
  90.0%. `factory/agents/routing.md` quoted for the tier language ("the cheapest tier that
  passes the acceptance criteria", "Any check fails → the work moves up one tier").
- **t05 — the character sheet.** The discipline phrase copied from the first line of
  `factory/skills/offer-page/acceptance.md` ("written before the work, counted after the
  work"); a 360 sheet for an invented persona: 4 full shots + 3 close-ups; the 6 compositionally
  neutral library prompts; the ingredient rule (sheet + start image), the single-headshot
  mistake, the spin test, two for two.
- **t07 — the video prompt.** `grep "ATL-RF-001" company/prices_us.csv` = ATL-RF-001,20990,2026-10-01;
  the prompt written with labeled Subject / Action / Style / Context fields, a "He says:" line,
  and an explicit Audio line ending "no background music"; settings 1080p / 16:9; first frame
  and last frame generated before the video; up to 3 ingredients; `wc -w` = 70 words against
  the guide's about-80 mid-range; `company/tone.md` respected.
- **t08 — prose first, then tags.** The spoken line written as plain prose (zero brackets), then
  the directed version with 5 audio tags; counted by
  `sed -n "/\[door pops\] A father/,/swings shut/p" s16/t08-voice-music.md | grep -oE "\[[a-z ]+\]" | sort | uniq -c`
  (the range lifts the directed block out so the listing itself does not pollute the count);
  the model decisions: Eleven v4 for made content (Turbo for real-time and voice agents),
  Suno v6 Wild first against generic output with flagship v6 for the final idea, ElevenLabs
  Music v2.5 as the licensed commercial fallback, strongest at dance genres.
- **t09 — the fair arena.** A csv script summed the five tests per model per snapshot:
  2026-06-09 winner Seedance 2.0 (42 pts), 2026-12-08 winner Seedance 2.5 (44 pts) — the winner
  changed; costs sorted from 0.30 to 5.40 USD per 10-second video = an 18x spread.
- **t11 — the vision loop.** `python3 checks/check_run.py runs/2026-12-03-offer-page-1` = PASS
  (exit 0); the checklist counted by grep = 12 items, 8 measure, 4 eyes; all 12 items classified
  [auto] / [reviewer] with the ownership pattern of `factory/skills/offer-page/acceptance.md`;
  the vision caveats named (image tokens, VLM hallucination); the factory spec shape
  (`factory/specs/_template.spec.md`) filled for a "recreate this layout" mission with the 70%
  rule and dark mode as a one-word variant; the gate line quoted from
  `runs/2026-12-03-offer-page-1/gate.md` and the decision written: "no, this is training".

Nothing outside `sessions/16-creative-production-image-video-audio/` was created or modified;
the company files were only read.
