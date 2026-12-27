"""rule4.py -- step 4: the free keyword rule. It either knows or says not sure."""
import json, sys, lib
REFUND = ("refund", "money back")
DELIVERY = ("package", "tracking", "ship", "deliver")
QUESTION = ("can i", "how ", "which ", "difference", "is it", "wash", "safe")

def rule_label(t):
    t = " " + t.lower() + " "
    cats = set()
    if any(w in t for w in REFUND):
        cats.add("refund")
    if any(w in t for w in DELIVERY):
        cats.add("delivery")
    if any(w in t for w in QUESTION):
        cats.add("question")
    return cats.pop() if len(cats) == 1 else "not sure"

def results():
    sure, right, notsure = 0, 0, []
    for m in lib.messages():
        lab = rule_label(m["text"])
        if lab == "not sure":
            notsure.append(m["id"])
        else:
            sure += 1
            right += (lab == m["truth"])
    return {"sure": sure, "sure_right": right, "notsure_ids": notsure}

if __name__ == "__main__":
    r = results()
    if len(sys.argv) > 1 and sys.argv[1] == "json":
        json.dump(r, open("out/step4.json", "w"))
        raise SystemExit(0)
    if len(sys.argv) > 1 and sys.argv[1] == "notsure":
        print(" ".join(str(i) for i in r["notsure_ids"]))
        raise SystemExit(0)
    words = lambda group: ", ".join(w.strip() for w in group)
    print("the rule looks for these words in the text:")
    print("%s -> refund; %s -> delivery" % (words(REFUND), words(DELIVERY)))
    print("%s -> question" % words(QUESTION))
    print("no word at all, or words from two groups -> the rule says: not sure")
    print("sure: %d messages, not sure: %d messages (numbers %s)" %
          (r["sure"], len(r["notsure_ids"]), ", ".join(str(i) for i in r["notsure_ids"])))
    print("of the %d sure ones, %d have the right label (checked against the owner's labels)" %
          (r["sure"], r["sure_right"]))
    print("the rule is just words on this machine: it costs $0.00 and answers at once")
