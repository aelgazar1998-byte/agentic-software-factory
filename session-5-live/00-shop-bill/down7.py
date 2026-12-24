"""down7.py -- step 7: model 1 is really down (wrong address), model 2 takes over."""
import sys, time
from urllib.request import urlopen
BAD = "http://127.0.0.1:9/sort"

def tries():
    print("model 1 lives at " + BAD)
    print("that address is a wrong one on this machine (the port is closed), so the call really fails")
    for t, w in ((1, 1), (2, 2), (3, 4)):
        why = "no answer"
        try:
            urlopen(BAD, timeout=2).read()
            why = "unexpected success"
        except Exception as e:
            why = type(e).__name__
        print("try %d: failed (%s) -> wait %d second%s" % (t, why, w, "" if w == 1 else "s"))
        if t < 3:
            time.sleep(w)
    print("3 tries, all failed. the story gives up on model 1.")

def done(ans):
    print("fallback: the second model, on a working address, takes the same call")
    a = ans.strip().lower()
    if a in ("refund", "delivery", "question"):
        print("model 2 sorted message m12 and said: " + a)
        if a == "refund":
            print("the right label for m12 is refund - the fallback saved the message")
        else:
            print("the right label for m12 is refund - model 2 was wrong, the story goes on")
    else:
        print("model 2 did not answer either. the story goes on anyway.")
    print("fallback = a second prepared choice that takes over when the first one is down.")

if __name__ == "__main__":
    if sys.argv[1] == "tries":
        tries()
    else:
        done(sys.argv[2] if len(sys.argv) > 2 else "")
