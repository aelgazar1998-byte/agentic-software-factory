"""table6.py -- step 6: the number that matters, computed from steps 3 and 5."""
import json, lib
a = json.load(open("out/step3.json"))
b = json.load(open("out/step5.json"))
print("the same 12 messages, two ways to run them (numbers computed from steps 3 and 5):")
print("%-12s %-9s %-11s %-22s %-8s %s" %
      ("way", "right", "bill", "bill per right answer", "AI calls", "10,000 messages"))
handled = len(lib.messages())
for name, r in (("AI for all", a), ("rule first", b)):
    per = r["price"] / r["right"] if r["right"] else 0.0
    print("%-12s %-9s %-11s %-22s %-8d %s" % (name, "%d of 12" % r["right"], lib.money(r["price"]),
                                              lib.money(per), r["calls"],
                                              lib.m10k_amt(r["price"], handled)))
if a["price"] > 0:
    print("rule first paid %d%% of what AI for all paid, with %d right answers against %d." %
          (round(100 * b["price"] / a["price"]), b["right"], a["right"]))
else:
    print("the AI answered nothing this run, so there is no saving to compare.")
