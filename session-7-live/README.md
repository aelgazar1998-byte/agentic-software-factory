# Session 7 live: a small model learns the shop codes

The same kitchen-tools shop as every session. A person labels every customer
message with a code (RF-1, RF-2, DL-1, ...). A small language model that runs on
this Mac does not know the codes. In ten steps, played live by pressing Enter,
the audience sees: the job, the model failing, a better prompt, the training
data, bad data caught by a check, LoRA training (capped at 3 minutes), what
training added, the same exam again, a question outside the job, and the decision.

## How to run

```
bash doctor.sh        # one line per need, ends with READY
bash go.sh            # press Enter through the 10 steps
bash go.sh 5          # start at step 5 (earlier exams run first, quietly)
FAST=1 bash go.sh     # skip training, reuse the saved adapter in adapter/
```

Starting later than step 1 first runs the exams of the steps you skip (2, 3 and
8), so the decision table has its numbers. Training is not repeated for a skipped
step 6: the saved adapter is used.

The data is generated from fixed patterns and the model answers greedily
(temperature 0), so with the same saved adapter the scores repeat. Times vary.

## Make the adapter (step 6 without FAST=1)

The trained part in `adapter/` is not kept in git. A student makes it by
running step 6 without `FAST=1`, on a Mac with Apple silicon: this practical
trains with mlx, on the GPU of that Mac:

```
FAST=0 bash go.sh 6      # about 3 minutes, then adapter/ holds the trained part
```

`FAST=1` does not train: step 6 reads the saved part and says so on the screen.
Without Apple silicon, the steps that run the model print no score and say so.

## What you need

- macOS with Apple silicon (mlx), Python 3, uv, and the Python package mlx-lm.
- The model `mlx-community/Qwen2.5-1.5B-Instruct-4bit` already in the local
  Hugging Face cache. The scripts run it offline: the model is not downloaded and
  no message is sent outside the machine.
- A Python environment: `00-shop-small-model/.venv`, or the place an optional
  `env.local` file there gives as `ASF_VENV`. If the environment is missing,
  `0-start.sh` builds it with uv, which downloads Python packages.
- Patience each time step 6 runs without `FAST=1`: that is real LoRA training
  (batch size 2, capped at 3 minutes; the saved run took 98 seconds), which saves
  `adapter/`. `FAST=1` reuses the saved adapter and says so on the screen, with
  the date it was saved.

## Honest numbers

Every number on the screen is computed by the script that prints it: scores
come from running the model on the 40 locked messages, sizes come from the
files, hashes from the model file, and the final choice follows a rule that is
printed on the screen. When a value is recorded instead of measured live, the
screen says so, with the date. No step needs a key.
