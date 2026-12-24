# Session 7 live: a small model learns the shop codes

The same kitchen-tools shop as every session. A person labels every customer
message with a code (RF-1, RF-2, DL-1, ...). A small language model that runs on
this Mac does not know the codes. In ten steps, played live by pressing Enter,
the audience sees: the job, the model failing, a better prompt, the training
data, bad data caught by a check, 3 minutes of LoRA training, what training
added, the same exam passed, a question outside the job, and the decision.

## How to run

```
bash doctor.sh        # one line per need, ends with READY
bash go.sh            # press Enter through the 10 steps
bash go.sh 5          # start at step 5 (earlier files are still made first)
FAST=1 bash go.sh     # skip training, reuse the saved adapter in adapter/
```

Playing it twice gives the same story: the data is generated from fixed
patterns, and the model answers greedily (temperature 0).

## Make the adapter (step 6 without FAST=1)

The trained part in `adapter/` is not kept in git. A student makes it by
running step 6 without `FAST=1`, on the one machine that can train: a Mac with
Apple silicon, because training uses the GPU of that Mac (mlx):

```
FAST=0 bash go.sh 6      # about 3 minutes, then adapter/ holds the trained part
```

Every other machine plays the story with `FAST=1`, which only reads the saved
part and says so on the screen.

## What you need

- macOS with Apple silicon (mlx), Python 3, uv, and the Python package mlx-lm.
- The model `mlx-community/Qwen2.5-1.5B-Instruct-4bit` already in the local
  Hugging Face cache. Nothing is downloaded; nothing is sent outside the machine.
- A Python environment in the place written in `env.local` (this machine keeps
  it on the external disk, because the internal disk is nearly full). If the
  environment is missing, `0-start.sh` builds it with uv.
- About 3 minutes of patience the first time step 6 runs: that is real LoRA
  training (batch size 2, at most 3 minutes), which saves `adapter/`. Later runs
  can use `FAST=1`, which reuses the saved adapter and says so on the screen,
  with the date it was saved.

## Honest numbers

Every number on the screen is computed by the script that prints it: scores
come from running the model on the 40 locked messages, sizes come from the
files, hashes from the model file, and the final choice follows a rule that is
printed on the screen. When a value is recorded instead of measured live, the
screen says so, with the date. The only key used anywhere in examples is the
fake one: `shop-key-123-demo`.
