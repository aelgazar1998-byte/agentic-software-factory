#!/bin/bash
# 6-train.sh -- add a LoRA part and train. At most 3 minutes. In fast mode: the saved one.
cd "$(dirname "$0")" || exit 1
. ./common.sh
if [ "$FAST" = 1 ]; then
  "$PY" - <<'PY'
import os
try:
    f = dict(l.strip().split("=", 1) for l in open("adapter/FACTS.txt") if "=" in l)
    open("adapter/adapters.safetensors", "rb").close()
except OSError:
    print("Fast mode needs a saved adapter, and there is none.")
    print("Training is step 6 without FAST, on the GPU of a Mac with Apple silicon.")
    print("Run the story without FAST to train now (about 3 minutes).")
    raise SystemExit(0)
d = f.get("saved_on", "?")
print("Fast mode: training is skipped.")
print(f"Using the adapter saved earlier, saved on {d}.")
v = lambda k: f.get(k, "?")
print(f"Loss recorded then: {v('loss_start')} at step {v('step_start')}, "
      f"{v('loss_mid')} at step {v('step_mid')}, {v('loss_end')} at step {v('step_end')}.")
PY
else
  "$PY" train_run.py || echo "Training hit a problem. The story goes on."
fi
