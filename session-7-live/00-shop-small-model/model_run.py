#!/usr/bin/env python3
"""model_run.py -- the small model on this machine. Nothing is sent outside.
  ask   --prompt TEXT [--adapter DIR]   one question in, one answer out
  eval  --prompt short|full --data FILE --out FILE [--adapter DIR]
        one exam of 40 messages: right answers, seconds, prompt tokens, strange answers."""
import argparse, json, os, re, sys, time

os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prompts import MODEL, SHORT, FULL, CODES  # noqa: E402

CODE_RE = re.compile(r"(RF|DL|DM|PR|OT)-\d")


def wrap(tok, content):
    """The chat template comes from the tokenizer, the same way the trainer does it."""
    return tok.apply_chat_template(
        [{"role": "user", "content": content}], add_generation_prompt=True)


def load_model(adapter):
    try:
        from mlx_lm import load
    except ImportError:
        print("mlx-lm is missing in the venv. Run: bash 0-start.sh", file=sys.stderr)
        raise SystemExit(3)
    return load(MODEL, adapter_path=adapter) if adapter else load(MODEL)


def sampler():
    from mlx_lm.sample_utils import make_sampler
    return make_sampler(temp=0.0)


def do_ask(a):
    model, tok = load_model(a.adapter)
    ids = wrap(tok, a.prompt)
    out = generate_text(model, tok, ids, 48).strip()
    if not out:
        sys.exit(4)  # no answer at all: ai.sh counts it as not answered, never as text
    print(out[:400])


def do_eval(a):
    head = FULL if a.prompt == "full" else SHORT
    rows = [json.loads(l) for l in open(a.data)]
    model, tok = load_model(a.adapter)
    right = weird = ptoks = silent = 0
    t0 = time.time()
    for r in rows:
        text = r.get("text", "")
        ids = wrap(tok, head + text)
        ptoks += len(ids)
        out = generate_text(model, tok, ids, 6)
        silent += not out
        m = CODE_RE.search(out)
        if m and m.group(0) in CODES and m.group(0) == r.get("label"):
            right += 1
        elif not m:
            weird += 1
    secs = time.time() - t0
    if rows and silent == len(rows):
        sys.exit(4)  # not one answer: that is "no score", never "0 right"
    res = {"score": right, "total": len(rows), "seconds": round(secs),
           "prompt_tokens": round(ptoks / max(len(rows), 1)), "weird": weird}
    with open(a.out, "w") as f:
        json.dump(res, f)
    print(f"{right} of {len(rows)} right in {round(secs)} seconds, on this machine.")


def generate_text(model, tok, ids, max_tokens):
    try:
        from mlx_lm import generate
        return generate(model, tok, prompt=ids, max_tokens=max_tokens, sampler=sampler()) or ""
    except Exception as e:
        print(f"The model failed to answer: {type(e).__name__}. The story goes on.")
        return ""


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(required=True)
    ask = sub.add_parser("ask")
    ask.add_argument("--prompt", required=True)
    ask.add_argument("--adapter", default="")
    ev = sub.add_parser("eval")
    ev.add_argument("--prompt", choices=["short", "full"], required=True)
    ev.add_argument("--data", required=True)
    ev.add_argument("--out", required=True)
    ev.add_argument("--adapter", default="")
    a = ap.parse_args()
    (do_ask if sys.argv[1] == "ask" else do_eval)(a)


if __name__ == "__main__":
    main()
