# Session 10 — creative AI: image, video, voice without slop

The full lesson text: your course page for session 10 (study notes + script). The hands-on exercise: `EXERCISE.md`.

What the session teaches, and the missions that prove each idea on real files:

1. **The latent is where generation happens** — diffusion compresses to a latent grid and denoises from coarse to fine; raw video is gigabytes per example. Mission 2 computes the 24× compression and the 5.6 GB clip.
2. **The guidance scale trades diversity for quality** — push it up and images converge, then saturate. Mission 4 measures the collapse on a practice run log.
3. **The benchmark is the unit test of a line** — Google Photos ran Magic Eraser as a system of models with the benchmark as its unit test, and shipped at 80% reliability, not 5%. Mission 5 runs the repo's own rejection reel: `/run-planted offer-page old-price`.
4. **The latency budget of a voice agent** — 300 ms human reply budget, STT → LLM → TTS, each stage with its number; co-location alone cuts ~30%. Mission 7 computes the 710 ms → 500 ms turn.
5. **Slop is the mean** — the most likely output is the average of the training distribution, and greatness lives in the tails. Mission 9 counts the convergence in ten real blurbs and rewrites one with facts from `company/`.
6. **The brand is a checkable spec** — decompose taste into rules and "make it great" becomes something a script can count, with the human judging the rest. Mission 11 scores a draft against `company/tone.md`.
7. **The slop tells** — purple gradients, italic headlines, emoji spam: a known list you codify and forbid. Mission 13 scans a planted landing page and fixes it with real references.

**To start:** make your `s10` folder next to the repo, do the missions in `EXERCISE.md`, then score yourself: `python3 sessions/10-creative-ai/check_s10.py <your s10 folder>` — it must print PASS on all seven.
