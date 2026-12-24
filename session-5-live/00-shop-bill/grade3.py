"""grade3.py -- step 3: grade the 12 AI answers, print the real result and the real bill."""
import json, lib
tot = {"in": 0, "cached": 0, "out": 0}
right = 0
price = 0.0
calls = 0
priced = 0
for m in lib.messages():
    u = lib.parse_raw("out/raw3_%d.txt" % m["id"])
    got = lib.label(u)
    ok = got == m["truth"]
    right += ok
    if u:
        calls += 1
        priced += 1
        price += lib.cost(u)
        for k in tot:
            tot[k] += u[k]
    mark = "right" if ok else "wrong (right label: %s)" % m["truth"]
    print("m%02d the AI said: %s - %s" % (m["id"], got, mark))
print("right: %d of 12" % right)
print("tokens used: input %d, cached %d, output %d" % (tot["in"], tot["cached"], tot["out"]))
handled = len(lib.messages())  # every message was sent to the AI, so it shares the bill
print("bill for all 12 with the AI: %s (%s)" % (lib.money(price), lib.m10k(price, handled)))
json.dump({"right": right, "price": price, "tokens": tot, "calls": 12, "priced": priced},
          open("out/step3.json", "w"))
