# Session 10 exercise — repo missions

The full lesson: your course page for session 10 (study notes + script). Here are the repo missions only — a script scores them, not guesswork. Deliverable files go in the `s10` folder next to the repo.

Two of the missions use practice files shipped with this exercise (`data/` — every one is marked "PRACTICE DATA - invented for training"); the rest use real files of this repo and its real commands.

## Mission 2 — idea 1: the latent is where generation happens
**Inputs:** no file — this is a computation you run. The facts from the lesson: Stable Diffusion compresses a 256×256 RGB image (3 channels) to a 32×32 latent grid with 8 channels; raw 1080p video is 1920×1080 pixels, 3 bytes per pixel, 30 frames per second.
**Do this:** in Claude Code ask: "Write a Python script that computes (1) the number of values in a 256×256×3 image and in a 32×32×8 latent grid and the ratio between them, (2) the bytes of one 30-second 1080p 30 fps RGB training clip. Run it and show me the output." Then write two sentences: why the diffusion model is trained on the latents and not on the pixels, and why nobody trains on raw video — naming the learned compressor by its real name.
**Deliverable:** `s10/t02-latents.md`: the script output, and the two sentences.
**Answer standard:** the pixel count is 196,608 values, the latent count is 8,192 values, the ratio is 24. The raw clip is 5,598,720,000 bytes ≈ 5.6 GB for one training example. One sentence says the model trains on the compressed latent grid (24× fewer numbers), and the other says raw video is infeasible at gigabytes per example, so they learn a compressor — an autoencoder — and train the diffusion model on its output.

## Mission 4 — idea 2: the guidance scale trades diversity for quality
**Inputs:** `sessions/10-creative-ai/data/guidance_runs.csv` (PRACTICE DATA - invented for training). 20 rows: 4 guidance levels × 5 seeds, each with a judge quality score (1-10), the mean pairwise distance between the batch's images (diversity), and a saturation flag.
**Do this:** in Claude Code ask: "Write a script that groups data/guidance_runs.csv (in sessions/10-creative-ai/) by guidance and prints mean quality, mean diversity, and the saturated count per level. Run it and show me the output." Then write two sentences: what happens to diversity as guidance rises, and what the flag at the highest level tells you.
**Deliverable:** `s10/t04-guidance.md`: the script output and the two sentences.
**Answer standard:** diversity falls 0.820 → 0.616 → 0.302 → 0.116 while quality rises 5.02 → 6.88 → 8.94 and then falls back to 8.20 at guidance 12 — the peak is at 8, not at the top. The saturated flag appears only at guidance 12, on 3 of the 5 rows, and nowhere below. The sentences say: pushing guidance up buys sample quality by spending diversity, and past the peak quality drops and colors saturate.

## Mission 5 — idea 8: the benchmark is the unit test of a line
**Inputs:** the offer-page line, and the old-price trap. The command `factory/commands/run-planted.md`.
**Do this:** (1) in Claude Code run `/run-planted offer-page old-price`. (2) Open the run folder that got created (`runs/<date>-offer-page-planted`). (3) Read `check-v1.txt` and find the check that failed — copy its command and exit code verbatim. (4) Write the mapping in your own words: this repo script is to this line what Google Photos called their benchmark — the unit test of the model — and one more sentence: what this run proves and what it does not (a scripted check proves one known error class is caught every time; it does not prove the page is good — that judgment stays with the reviewer and the human gate, the 5% versus 80% rule).
**Deliverable:** `s10/t05-unit-test.md`: the run folder name, the failing check verbatim, and the two sentences.
**Answer standard:** a folder `runs/<date>-offer-page-planted` exists. The failing check is `python3 checks/check_old_refs.py v1.md` with exit=1, and the planted number is 2490 traced to the old file `prices/prices_us_2026-05.csv` while the current price is 2990. One sentence says the benchmark lives as a check script that fails the whole line on this error class every single time; the other says a green check on one planted class is not a reliability number for the product — that is what the reviewer and the human gate are for.

## Mission 7 — idea 12: the latency budget of a voice agent
**Inputs:** `sessions/10-creative-ai/data/voice_pipeline.csv` (PRACTICE DATA - invented for training): the engine time of one turn (STT, turn detection, LLM, TTS, in ms). From the lesson: the human reply budget is about 300 ms; a turn crosses 3 network hops; a hop costs 75 ms distributed and 5 ms co-located; and the TTS real-time factor = processing seconds ÷ audio seconds, which must stay under 1.
**Do this:** in Claude Code ask: "Write a script that reads sessions/10-creative-ai/data/voice_pipeline.csv, prints the engine total, then the turn total with 3 hops of 75 ms and with 3 hops of 5 ms, the ms saved and the percentage, and the RTF for a TTS that renders 10 s of audio in 5 s of processing. Run it." Then answer: which single component decides whether the agent feels human, and which budget number it must fit.
**Deliverable:** `s10/t07-latency.md`: the script output and the answer.
**Answer standard:** engine total 485 ms; distributed turn 710 ms; co-located turn 500 ms; saved 210 ms ≈ 29.6% (about 30%, matching the lesson's co-location claim); RTF = 5/10 = 0.5, under 1. The answer: the LLM is the component that decides it (its TTFT must fit the ~300 ms human reply budget — 200-300 ms is the working range).

## Mission 9 — idea 14: slop is the mean
**Inputs:** `sessions/10-creative-ai/data/blurbs.txt` (PRACTICE DATA - invented for training): ten blurbs a chat model wrote for "an air fryer". And the real product row in `company/products.csv` for ATL-WM-105 with the current price in `company/prices_us.csv`.
**Do this:** (1) in Claude Code ask: "Write a script over sessions/10-creative-ai/data/blurbs.txt that counts the lines, how many start with the word Introducing, how many contain seamless and everyday (case-insensitive), and how many contain any digit. Run it." (2) Write one sentence on what these counts prove about regression to the mean. (3) Rewrite one blurb so it breaks the pattern on purpose: use the real product name of ATL-WM-105 and its real current price with a `Source: company/...` line — a fact instead of an adjective.
**Deliverable:** `s10/t09-mean.md`: the script output, the sentence, and the rewritten blurb with its source line.
**Answer standard:** 10 lines; 7 of 10 start with "Introducing"; seamless appears in 10 of 10 and everyday in 10 of 10 (case-insensitive); not one line carries a digit. The sentence says the most likely output is the average of the training distribution, and greatness lives in the tails, not in the average. The rewrite names "Atlas Digital Air Fryer 5 L" and 2,990 USD with `Source: company/prices_us.csv`.

## Mission 11 — idea 15: the brand is a checkable spec
**Inputs:** `company/tone.md` — this repo's brand, already decomposed into rules — and `sessions/10-creative-ai/data/ad_draft.md` (PRACTICE DATA - invented for training), a draft ad copy scored against it. For reference, the same idea enforced for real in this repo: `checks/check_claims.py`.
**Do this:** (1) read `company/tone.md` and list its rules in your file. (2) In Claude Code ask: "Write a script that scores sessions/10-creative-ai/data/ad_draft.md against tone.md: sentences over 25 words (rule 1), numbers above 99 with no Source: company/ line (rule 2), and the exaggeration patterns best deal/price, guaranteed, cannot afford to miss (rule 3). Print one line per violation and the total. Run it." (3) Fix the draft so the same script prints zero, and paste the fixed text. (4) One sentence: what the brand decomposition turned an impossible instruction ("make it great") into, and who still judges the part no rule reaches.
**Deliverable:** `s10/t11-brand.md`: the rules, the script output before and after, the fixed draft, and the sentence.
**Answer standard:** the scorer prints 5 violations on the draft: 2 sentences over 25 words (longest 52), the numbers 12,000 and 2,990 with no `Source: company/` line, and 3 exaggeration hits (best deal/price claim, guaranteed, cannot afford to miss). After the fix it prints 0, and the fixed draft carries `Source: company/prices_us.csv` for the price and keeps the real returns rule (kitchen-small, unused, 14 days) from policy. The sentence says the decomposition turned "great" into codified rules a script can count, and the human still judges the style part — exactly the repo's split between `checks/` and the gate.

## Mission 13 — idea 16: the slop tells
**Inputs:** `sessions/10-creative-ai/data/landing_draft.html` (PRACTICE DATA - invented for training): a landing-page draft with planted AI-slop tells.
**Do this:** (1) In Claude Code ask: "Write a script that scans sessions/10-creative-ai/data/landing_draft.html for the known slop tells: a purple linear-gradient background, a gradient logo, an italic headline, emoji in the headline, a letter-spaced all-caps pill, the phrase Scroll to explore, and a decorative blob svg. Print each tell found and the total. Run it." (2) Make the fix table: tell → concrete replacement (a real color, a plain headline, and so on). (3) Close with the talk's one rule: what you hand the agent instead of adjectives.
**Deliverable:** `s10/t13-tells.md`: the script output, the fix table, and the closing rule.
**Answer standard:** the scanner finds 7 tells: purple gradient background, gradient logo, italic headline, emoji in the headline, letter-spaced all-caps pill, "Scroll to explore", and the decorative blob. Each tell has a concrete replacement in the table. The closing sentence says: hand the agent real references and screenshots of what you want — not adjectives.

## Commands used from the repo
`/run-planted` (mission 5) — everything else is a script you ask Claude Code to write, plus real files: `company/tone.md`, `company/products.csv`, `company/prices_us.csv`, `checks/check_claims.py`.

## Before you deliver
- Every mission has one file with the name written above, all in `s10/`.
- Every number comes out of a script you ran, not from your head.
- Score yourself: `python3 sessions/10-creative-ai/check_s10.py <your s10 folder>`.
