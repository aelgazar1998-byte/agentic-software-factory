#!/usr/bin/env python3
"""mk.py -- helpers for record.sh: build prompts, merge raw answers, judge setup."""
import glob, io, json, os, re, sys
D = os.path.dirname(os.path.abspath(__file__))

sys.dont_write_bytecode = True
sys.path.insert(0, D)
from lib import has  # one grader for record.sh and the story

def cases():
    return json.load(open(f"{D}/cases.json"))["cases"]

def load_rec(name):
    return json.load(open(f"{D}/recorded/{name}.json"))

def message(name, cid):
    pol = open(f"{D}/policy.txt").read()
    tpl = open(f"{D}/prompt_{name}.txt").read()
    q = {c["id"]: c for c in cases()}[cid]["q"]
    print(tpl.replace("{{POLICY}}", pol).replace("{{QUESTION}}", q), end="")

def questions():
    for c in cases():
        print(f'{c["id"]}\t{c["q"]}')

def merge(name, workdir, model, date):
    ans = {}
    for f in sorted(glob.glob(f"{workdir}/*.txt"), key=lambda p: int(os.path.basename(p)[:-4])):
        ans[os.path.basename(f)[:-4]] = io.open(f, encoding="utf-8", errors="replace").read().strip()
    ok = sum(1 for c in cases() if ans.get(c["id"]) and has(ans[c["id"]], c["fact"]))
    out = f"{D}/recorded/{name}.json"
    json.dump({"recorded_at": date, "model": model, "answers": ans}, open(out, "w"),
              indent=1, ensure_ascii=False)
    print(f"{name}: {ok} of {len(ans)} answers contain the fact -> {out}")

def judge_pick():
    # 6 answers for the judge: 2 easy passes, 2 hard ones (the fact said in other
    # words, e.g. "a whole month" for 30 days), 2 plain misses.
    import lib
    new = load_rec("new"); ok, hard, miss = [], [], []
    for c in cases():
        a = new["answers"][c["id"]]
        if has(a, c["fact"]): ok.append(c["id"])
        elif lib.cause(c, a) == "said it in other words": hard.append((c["fact"] != "30 days", c["id"]))
        else: miss.append(c["id"])
    return ok[:2] + [i for _, i in sorted(hard)[:2]] + miss[:2]

def judge_prompt():
    new = load_rec("new"); ids = {c["id"]: c for c in cases()}
    lines = ["You check answers of a shop assistant. For each numbered answer, one question:",
             "does this answer give the customer the fact?",
             "Reply with exactly one line per answer, format:  1: yes   (or 1: no). Nothing else.", ""]
    for k, cid in enumerate(judge_pick(), 1):
        c = ids[cid]
        ans = " ".join(new["answers"][cid].split())[:300]
        lines += [f'{k}) Fact it must contain: "{c["fact"]}"',
                  f'   Customer asked: "{c["q"]}"',
                  f'   Answer: "{ans}"', ""]
    print("\n".join(lines), end="")

def merge_judge(rawfile, model, date):
    ids = judge_pick()
    txt = io.open(rawfile, encoding="utf-8", errors="replace").read()
    got = {}
    for m in re.finditer(r"(\d+)\s*[:.)-]\s*(yes|no)", txt, re.I):
        k = int(m.group(1))
        if 1 <= k <= len(ids) and k not in got:
            got[k] = m.group(2).lower()
    if len(got) < len(ids):
        print(f"judge: read only {len(got)} of {len(ids)} verdicts -- run: bash record.sh judge")
        sys.exit(1)
    items = [{"id": ids[k - 1], "ai": got[k]} for k in sorted(got)]
    out = f"{D}/recorded/judge.json"
    json.dump({"recorded_at": date, "model": model,
               "question": "does this answer give the customer the fact?", "items": items},
              open(out, "w"), indent=1, ensure_ascii=False)
    print(f"judge: {len(items)} verdicts -> {out}")

if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
