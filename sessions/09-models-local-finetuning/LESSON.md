# Session 09 — models: how they work, open-weight, local, fine-tuning

The full lesson text: your course page for session 09 (study notes + script). The hands-on exercise: `EXERCISE.md`.

The six ideas, each with its place in the repo:

1. **Tokens and BPE** — the model sees token IDs from a learned vocabulary, never letters; context and cost are counted in tokens. In the repo: `tools/tiny_bpe.py` — a real BPE trainer run on `company/tone.md` (505 bytes -> 282 tokens, vocab 316).
2. **Hallucination is structural** — the parameters are a vague recollection, the context window is the working memory; the fix is a tool that fetches facts, not a promise. In the repo: `checks/check_numbers.py` refusing an invented number ("not derived from the file").
3. **Blurting versus thinking** — one forward pass cannot carry the arithmetic; spread the work over steps and every step becomes checkable. In the repo: `factory/agents/analyst.md` — "numbers come from a script, not from your head".
4. **Model choice** — the problem first, benchmarks as a first map only (they can be gamed), the eval on your own task is the judge. In the repo: `factory/agents/routing.md` tiers + the `RUN_CLI_<ROLE>` override in `factory/ROLES.md` — try the candidate on your real line.
5. **Open weights and local** — air-gapped data that must not leave the machine, $0 per token paid in wall-clock time. In the repo: `factory/delegation/local.md` — mechanical roles first, never the reviewer.
6. **Small tuned models on device** — a narrow task, synthetic data from a big model, fine-tune, quantize, ship; 16 bits -> 2 bits is 8 times smaller. In the repo: the fine-tuning bar in `factory/ROLES.md` + `tools/edge_math.py`.

**The missions** (one deliverable file per mission in your `s09` folder): t01 tokens and IDs · t02 the invented number the tool catches · t03 arithmetic by script · t04 the engine chosen by the problem · t05 what stays home · t06 the on-device plan and the size math. Full steps: `EXERCISE.md`.

**To start:** make your `s09` folder next to the repo, do the missions in `EXERCISE.md`, then score yourself: `python3 sessions/09-models-local-finetuning/check_s09.py <your s09 folder>` — it must print PASS on all six.
