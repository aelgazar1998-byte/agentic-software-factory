"""grade5.py -- step 5: the AI sorts only the not sure ones; the rule answers stay free."""
import json, lib
r4 = json.load(open("out/step4.json"))
tot = {"in": 0, "cached": 0, "write": 0, "out": 0}
price = 0.0
ai_right = 0
priced = 0
print("only the %d not sure messages go to the AI (their calls run at once):" % len(r4["notsure_ids"]))
for mid in r4["notsure_ids"]:
    m = [x for x in lib.messages() if x["id"] == mid][0]
    u = lib.parse_raw("out/raw5_%d.txt" % mid)
    got = lib.label(u)
    ok = got == m["truth"]
    ai_right += ok
    if u:
        priced += 1
        price += lib.cost(u)
        for k in tot:
            tot[k] += u[k]
    mark = "right" if ok else "wrong (right label: %s)" % m["truth"]
    print("m%02d the AI said: %s - %s" % (mid, got, mark))
total = r4["sure_right"] + ai_right
print("right: %d of 12 (%d came free from the rule + %d from the AI)" % (total, r4["sure_right"], ai_right))
print("AI calls: %d instead of 12" % len(r4["notsure_ids"]))
handled = len(lib.messages())  # the rule sorted some for free, the AI the rest: all 12 count
if priced == len(r4["notsure_ids"]):
    print("bill for this pass: %s (%s)" % (lib.money(price), lib.m10k(price, handled)))
else:
    print("only %d of the %d AI calls got an answer, so the bill of this pass is not complete" %
          (priced, len(r4["notsure_ids"])))
json.dump({"right": total, "price": price, "tokens": tot, "calls": len(r4["notsure_ids"]),
           "priced": priced}, open("out/step5.json", "w"))
