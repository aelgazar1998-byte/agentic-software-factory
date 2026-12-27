#!/bin/bash
# 7-what-changed.sh -- the size of the model and of the added part, and the file hash.
cd "$(dirname "$0")" || exit 1
. ./common.sh
"$PY" - <<'PY'
import glob, hashlib, os
try:
    f = dict(l.strip().split("=", 1) for l in open("adapter/FACTS.txt") if "=" in l)
except OSError:
    print("No facts from training yet, so there is nothing to read here.")
    print("Step 6 saves them in adapter/FACTS.txt when it trains on a Mac with Apple silicon.")
    print("The story goes on.")
    raise SystemExit(0)
snap = os.path.expanduser("~/.cache/huggingface/hub/models--mlx-community--Qwen2.5-1.5B-Instruct-4bit")
files = glob.glob(snap + "/snapshots/*/**/*.safetensors", recursive=True)
model_mb = sum(os.path.getsize(p) for p in files) / 1e6
ada = glob.glob("adapter/*.safetensors")
if not files or not ada:
    print("The model or the added part is not on this machine: nothing to weigh.")
    print("The story goes on.")
    raise SystemExit(0)
ada_mb = sum(os.path.getsize(p) for p in ada) / 1e6
print(f"The model:      {model_mb:.0f} MB, read from the model files just now.")
print(f"The added part: {ada_mb:.1f} MB, read from the adapter file just now.")
print("LoRA adds a small part beside the model; the big file stays as it is.")
big = max(files, key=os.path.getsize)
h = hashlib.sha256()
with open(big, "rb") as fh:
    for chunk in iter(lambda: fh.read(1 << 24), b""):
        h.update(chunk)
now = h.hexdigest()[:8]
same = "the same short hash" if now == f.get("hash_before") else "a different hash, the cache changed"
kept = f.get("hash_before") == f.get("hash_after")
print(f"The model file {'did not change' if kept else 'CHANGED'} during training:")
print(f"  hash {f.get('hash_before','?')} before and {f.get('hash_after','?')} after "
      f"(facts saved on {f.get('saved_on','?')}).")
print(f"  hash now: {now} -- {same}.")
if not kept:
    print("WARNING: the model file changed. That should not happen.")
PY
