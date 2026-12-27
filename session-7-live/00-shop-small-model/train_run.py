#!/usr/bin/env python3
"""train_run.py -- add a LoRA part to the small model and train, at most 3 minutes.
Writes out/train.json and adapter/FACTS.txt (the facts steps 6 and 7 put on the screen)."""
import glob, json, os, re, shutil, subprocess, sys, time
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prompts import MODEL  # noqa: E402

ITERS = 120          # steps of training
LIMIT = 170          # seconds; the story promises at most 3 minutes
NEW = "out/new_adapter"  # train here; adapter/ changes only when a run has a part to keep


def sha(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()[:8]


def weights_file():
    root = os.path.expanduser(os.path.join("~", ".cache", "huggingface", "hub",
                                           "models--mlx-community--Qwen2.5-1.5B-Instruct-4bit"))
    files = []
    for snap in glob.glob(os.path.join(root, "snapshots", "*")):
        files += glob.glob(os.path.join(snap, "**", "*.safetensors"), recursive=True)
    if not files:
        raise SystemExit("The model files are not in the local cache of this machine.")
    return max(files, key=os.path.getsize), sum(os.path.getsize(p) for p in files) / 1e6


def main():
    os.makedirs("out", exist_ok=True)
    wfile, model_mb = weights_file()
    hash_before = sha(wfile)
    print(f"Found the model files ({model_mb:.0f} MB) in the local cache of this machine.")
    print("LoRA = a small added part with few numbers. The big model file stays frozen.")
    cmd = [sys.executable, "-m", "mlx_lm", "lora", "--train", "--model", MODEL, "--data", "data",
           "--fine-tune-type", "lora", "--batch-size", "2", "--iters", str(ITERS),
           "--learning-rate", "1e-4", "--adapter-path", NEW, "--steps-per-eval", "200",
           "--save-every", "10", "--seed", "0"]
    shutil.rmtree(NEW, ignore_errors=True)
    t0 = time.time()
    cut = ""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=LIMIT,
                           env=dict(os.environ, HF_HUB_OFFLINE="1"))
        log, rc = (p.stdout or "") + (p.stderr or ""), p.returncode
    except subprocess.TimeoutExpired as e:
        out = e.stdout or b""
        err = e.stderr or b""
        if isinstance(out, bytes):
            out, err = out.decode(errors="replace"), err.decode(errors="replace")
        log, rc, cut = out + err, 0, "Stopped at the time limit and kept the last save."
    with open("out/train_log.txt", "w") as f:
        f.write(re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", log)[-8000:])
    vals = []
    for line in re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", log).splitlines():
        if "val" in line:
            continue
        m = re.match(r"\s*(\d+)\s+([\d.]+)\s", line + " ")
        if m:
            vals.append((int(m.group(1)), float(m.group(2))))
    if not vals or not os.path.exists(NEW + "/adapters.safetensors"):
        print("Training saved no new part. An earlier saved part, if any, is unchanged.")
        print("The log is in out/train_log.txt. The story goes on.")
        return
    if rc != 0:
        cut = "The trainer hit an error; last save kept."
    os.makedirs("adapter", exist_ok=True)
    for name in ("adapters.safetensors", "adapter_config.json"):
        shutil.copy(os.path.join(NEW, name), os.path.join("adapter", name))
    done, secs = vals[-1][0], time.time() - t0
    mid = min(vals, key=lambda v: abs(v[0] - done / 2))
    adapter_mb = 0.0
    apath = glob.glob("adapter/*.safetensors")
    if apath:
        adapter_mb = sum(os.path.getsize(p) for p in apath) / 1e6
    hash_after = sha(wfile)
    facts = {"saved_on": str(date.today()), "loss_start": f"{vals[0][1]:.2f}",
             "loss_mid": f"{mid[1]:.2f}", "loss_end": f"{vals[-1][1]:.2f}",
             "step_start": str(vals[0][0]), "step_mid": str(mid[0]), "step_end": str(done),
             "hash_before": hash_before, "hash_after": hash_after,
             "iters_done": str(done), "seconds": str(round(secs)),
             "model_mb": f"{model_mb:.0f}", "adapter_mb": f"{adapter_mb:.1f}"}
    for place in ("adapter/FACTS.txt", "out/train.json"):
        with open(place, "w") as f:
            if place.endswith(".txt"):
                f.write("\n".join(f"{k}={v}" for k, v in facts.items()) + "\n")
            else:
                json.dump(facts, f)
    print(f"loss near the start: {facts['loss_start']}  (step {facts['step_start']})")
    print(f"loss in the middle: {facts['loss_mid']}  (step {facts['step_mid']})")
    print(f"loss at the end: {facts['loss_end']}  (step {facts['step_end']})")
    print(f"Trained {done} steps in {int(secs) // 60}:{int(secs) % 60:02d} (limit 3 minutes). {cut}".rstrip())
    same = "unchanged" if hash_before == hash_after else "CHANGED -- that should not happen"
    print(f"The model file hash: {hash_before} before, {hash_after} after -- {same}.")
    print("The added part is saved in adapter/. Steps 8 and 9 will use it.")


if __name__ == "__main__":
    main()
