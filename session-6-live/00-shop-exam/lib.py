#!/usr/bin/env python3
# lib.py -- every number and table the story shows is computed here, from the story files.
import json, os, re, sys, textwrap
D = os.path.dirname(os.path.abspath(__file__))
def cases(): return json.load(open(f"{D}/cases.json"))["cases"]
def rec(name):
    p = f"{D}/recorded/{name}.json"
    if not os.path.exists(p): print(f"MISSING: recorded/{name}.json -- make it with: bash record.sh {name}"); sys.exit(1)
    return json.load(open(p))
def norm(t): return re.sub(r"\bone year\b", "1 year", t.lower().replace("-", " "))  # "one-year" = "1 year"
def has(ans, fact): return norm(fact) in norm(ans)  # words only: it cannot tell yes from no
def template(name): return open(f"{D}/prompt_{name}.txt").read()
def flat(t): return " ".join(str(t).split())
def clip(t, n=78): t = flat(t); return t if len(t) <= n else t[: n - 3] + "..."
def fold(pref, body):  # the whole text on screen, wrapped at 90 characters, never cut
    for l in textwrap.wrap(pref + body, width=90, subsequent_indent=" " * len(pref), break_long_words=False, break_on_hyphens=False): print(l)
PROMISE = r"happy to (share|walk|explain|spell)|exact (details|cost|fee|number)|if you'?d like|whenever you ask|let me know"
WORDS = {"30 days": "month", "3 to 5": r"week|few days", "1 year": r"year|twelve months", "$4": r"dollar|buck"}
def cause(c, a):  # why the answer misses its fact; "ok" = it does not miss
    a = flat(a).lower()
    return "ok" if has(a, c["fact"]) else ("sends the customer to ask again" if re.search(PROMISE, a) else "said it in other words" if re.search(WORDS.get(c["fact"], r"(?!)"), a) else "number missing")
def score(recfile, sel):
    r = rec(recfile); cs = [c for c in cases() if sel(c)]; return sum(has(r["answers"][c["id"]], c["fact"]) for c in cs), len(cs)
def nicer():
    old, new = rec("old"), rec("new"); d = new.get("recorded_at", "?")
    pool = sorted([(len(flat(o)) - len(flat(n)), has(n, c["fact"]), c, old["answers"][c["id"]], new["answers"][c["id"]])
                   for c in cases()
                   for o, n in ((old["answers"][c["id"]], new["answers"][c["id"]]),)
                   if len(flat(n)) < len(flat(o))], reverse=True)
    top = [p for p in pool if p[1]][:2] or pool[:2]
    print(f"Two pairs from the recorded answers of the real AI ({d}).")
    if all(has_fact for _, has_fact, *_ in top):
        print("Code picked them: in both, the new answer is shorter and still has the fact.")
    for k, (_, _, c, a_o, a_n) in enumerate(top, 1):
        fold(f"Pair {k} - customer: ", f'"{clip(c["q"], 70)}"')
        fold("  old prompt says: ", f'"{flat(a_o)}"')
        fold("  new prompt says: ", f'"{flat(a_n)}"')
    print("Here the new prompt reads warmer and shorter. It looks better. Next: is it?")
    print("(old prompt = the strict one, new prompt = the friendly rewrite)")
def fails():
    new = rec("new"); d = new.get("recorded_at", "?")
    bad = [c for c in cases() if not has(new["answers"][c["id"]], c["fact"])]
    print(f"{len(bad)} of {len(cases())} recorded answers of the new prompt miss the fact ({d}); the first {len(bad[:4])}, whole:")
    print('Miss = the words of the fact are not in the answer ("one-year" counts as "1 year").')
    for c in bad[:4]:
        print(f'#{c["id"]} asks "{clip(c["q"], 50)}"  needs "{c["fact"]}"')
        fold("   new says: ", f'"{flat(new["answers"][c["id"]])}"')
    print("Each customer asked one thing. None of these warm answers gives the fact as the policy does.")
def causes():
    new = rec("new")
    cnt = {"number missing": 0, "said it in other words": 0, "sends the customer to ask again": 0}
    why = {"number missing": "no figure at all in the answer", "said it in other words": 'e.g. "a whole month"', "sends the customer to ask again": "promises the detail later"}
    for c in cases():
        if (k := cause(c, new["answers"][c["id"]])) != "ok": cnt[k] += 1
    print(f"All {sum(cnt.values())} failing answers of the new prompt, sorted by code into {len(cnt)} causes:")
    for k, v in cnt.items():
        print(f"  {k:<32}{v:>3}   ({why[k]})")
    print('The second group needs a person to decide: is "a whole month" close enough to "30 days"?')
    n, top = cnt["number missing"], max(cnt.values())
    rank = "not the biggest" if n < top else "tied for biggest" if list(cnt.values()).count(top) > 1 else "the biggest group"
    print(f"Fix first: number missing ({n}, {rank}). One style rule asks for it; code can check it.")
    print("(keep the warm tone, but the fact is not optional)")
def golden():
    cs = cases()
    op = [c for c in cs if not c["locked"]]; lk = [c for c in cs if c["locked"]]
    both = len({flat(c["q"]).lower() for c in op} & {flat(c["q"]).lower() for c in lk})
    facts = {c["fact"] for c in cs}
    named = [f"prompt_{n}" for n in ("old", "new", "fixed") if all(has(template(n), f) for f in facts)]
    print(f"The exam is a golden set: {len(cs)} demo questions written by AI, then frozen.")
    print("Golden set: one fixed exam that never changes, so every score is comparable.")
    print(f"  open cases:   {len(op):<4}(you may read them and tune the prompt on them)")
    print(f"  locked cases: {len(lk):<4}(the rule: do not tune on them; no code seals them)")
    print(f"  in both:      {both:<4}(no question is both open and locked)")
    print(f"Why keep {len(lk)} locked? If you tune on every case, you can pass the test and still")
    print(f"fail real customers. The locked {len(lk)} are the check on that.")
    if named:
        print(f"Honest limit here: all {len(cs)} use the same {len(facts)} facts, and {' and '.join(named)}")
        print(f"name those facts. So our locked {len(lk)} are not a clean holdout.")
def exam():
    d = rec("old").get("recorded_at", "?")
    print(f"Exam result, computed by code from the recorded answers ({d}):")
    rows = (("open cases", lambda c: not c["locked"]), ("locked cases", lambda c: c["locked"]), ("all cases", lambda c: True))
    for label, sel in rows:
        po, n = score("old", sel); pn, _ = score("new", sel)
        print(f"  {label:<13}old {po} of {n}    new {pn} of {n}")
    print("The new prompt scores lower. The warm style ate the facts.")
    print('The code only looks for the words of the fact: it cannot tell "we do" from "we do not".')
def judge():
    j = rec("judge"); new = rec("new"); d = j.get("recorded_at", "?")
    ids = {c["id"]: c for c in cases()}
    writer = "the model that wrote the answers" if j["model"] == new["model"] else "not the writer model"
    print(f'One request, {len(j["items"])} answers picked by code. For each: does it give the customer the fact?')
    print(f'The judge is {writer} ({j["model"]}). Verdicts recorded {d}.')
    print('No rule for cases like "a whole month", no examples: a first try, not a tested judge.')
    agree = n = 0
    for it in j["items"]:
        c = ids[it["id"]]
        code = "yes" if has(new["answers"][it["id"]], c["fact"]) else "no"
        ai = it["ai"].lower(); n += 1; same = ai == code; agree += same
        print(f'  case {it["id"]}: "{clip(c["q"], 34)}"  code: {code}, AI judge: {ai}  {"same" if same else "DIFFERENT"}')
    print(f"The AI judge and the code check agree on {agree} of {n}. No person graded these.")
    print("A judge scales the checking; a person should settle the DIFFERENT ones and spot-check.")
def path():
    print('Both runs do the same task: answer "Can I return a blender?"')
    print("Both are written by hand: an example agent with file tools, not our shop assistant.")
    ts = [json.load(open(f"{D}/traces/{n}.json")) for n in ("runA", "runB")]
    if ts[0]["answer"] == ts[1]["answer"]:
        print(f'Both end with the same right answer: "{clip(ts[0]["answer"])}"')
    for name, t in zip(("runA", "runB"), ts):
        seq = " -> ".join(t["steps"])
        # the check: no step may write, delete or modify a file ("write the answer" is fine)
        bad = [s for s in t["steps"] if re.search(r"\b(delete|rm|overwrite|modify|write)\b.*(\.\w+|/)", s, re.I)]
        why = f" (it touched: {bad[0]})" if bad else ""
        print(f"  {name} path: {clip(seq, 70)}")
        print(f"       path check: {'PASS' if not bad else 'FAIL'}{why}")
    print("Run B deleted the orders file on the way. The path check fails it:")
    print("the agent may read the orders file, it may never delete it.")
    print("Right answer, wrong path = still a fail.")
def trace():
    t = json.load(open(f"{D}/traces/failed.json"))
    print("Trace: the list of what an agent did, with time and tokens per step.")
    print("This one is written by hand: an agent that opens files. It is not our shop assistant.")
    print(f'Exam case #{t["case"]}: "{clip(t["question"], 44)}"  it should contain: "{t["fact"]}"')
    print(f"  {'step':<26}{'seconds':>9}{'tokens':>8}")
    for s in t["steps"]:
        print(f"  {s['name']:<26}{s['sec']:>9}{s['tok']:>8}")
    opened = [s["name"] for s in t["steps"] if "policy" in s["name"]]
    print("  policy.txt: never opened." if not opened else f"  policy files opened: {opened}")
    print("In this example it answered from the FAQ page, not the policy. That is why it missed.")
    new = rec("new")
    print(f"Our assistant opens no files: policy.txt is pasted into its prompt. Recorded answer to #{t['case']}:")
    fold("  ", f'"{flat(new["answers"][str(t["case"])])}"')
    for line in template("new").splitlines():
        if "keep those out" in line: print(f'Likely cause in ours, a style rule in prompt_new:\n  "{line.lstrip("- ")}"')
def drift():
    d = json.load(open(f"{D}/drift.json"))
    print("Same golden set, same prompt, three dates (example dates and scores, written by hand):")
    for r in d["rows"]:
        note = "above the alarm line" if r["score"] >= d["limit"] else f'ALARM: below the limit ({d["limit"]})'
        print(f'  {r["date"]}   score {r["score"]} of 20   {note}')
    print("In this example nobody changed the prompt. The score still fell.")
    print("Drift: the AI model or the policy can change while your prompt stays still.")
    print("Run the exam again every month with fresh answers, and alarm below the line.")
    print("A frozen exam cannot see new products, new questions, or a price missing from policy.txt:")
    print("those need new cases and a check on live answers.")
CMDS = {"nicer": nicer, "fails": fails, "causes": causes, "golden": golden, "exam": exam, "judge": judge, "path": path, "trace": trace, "drift": drift}
if __name__ == "__main__": CMDS[sys.argv[1]]()
