"""down7.py -- step 7: model 1 is unreachable (wrong address), model 2 takes the message."""
import json, sys, time
from urllib.request import urlopen
import lib
BAD = "http://127.0.0.1:9/sort"

def tries():
    print("model 1 is the main AI. Here we call it at a wrong address on purpose:")
    print(BAD + " - nothing listens there, so each try really fails")
    for t, wait in ((1, 1), (2, 2), (3, 0)):
        why = "no answer"
        try:
            urlopen(BAD, data=lib.prompt(12).encode(), timeout=2).read()
            why = "unexpected success"
        except Exception as e:
            why = type(e).__name__
        then = "wait %d second%s" % (wait, "" if wait == 1 else "s") if wait else "no more tries"
        print("try %d: failed (%s) -> %s" % (t, why, then))
        time.sleep(wait)
    print("3 tries, all failed. the story gives up on model 1.")
    print("fallback: model 2 takes message m12. asking it now, up to 45 seconds...", flush=True)

def done():
    try:
        u = lib.parse(json.load(sys.stdin))
    except Exception:
        u = None
    a = u["text"].strip().strip(".").lower() if u else ""
    if a in ("refund", "delivery", "question"):
        print("model 2 (%s) sorted message m12 and said: %s" % (u["model"], a))
        if a == "refund":
            print("the right label for m12 is refund - the fallback saved the message")
        else:
            print("the right label for m12 is refund - model 2 was wrong, the story goes on")
        first, second = lib.prices()["model"], u["model"]
        if second == first:
            print("careful: model 2 is the same model as model 1, not an independent backup")
        elif second.split("-")[0] == first.split("-")[0]:
            print("model 1 is %s: model 2 is another model from the same company" % first)
        elif second != "name not given":
            print("model 1 is %s: model 2 is from another company, on its own path" % first)
    else:
        print("model 2 did not answer either. the story goes on anyway.")
    print("fallback = a second prepared choice that takes over when the first one is down.")

if __name__ == "__main__":
    if sys.argv[1] == "tries":
        tries()
    else:
        done()
