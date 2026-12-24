"""err8.py -- step 8 client: a busy error is tried again, no money stops at once."""
import json, sys, time
from urllib.request import urlopen
from urllib.error import HTTPError

def call(path):
    try:
        r = urlopen("http://127.0.0.1:%s%s" % (sys.argv[1], path), timeout=5)
        return r.status, json.load(r)["answer"]
    except HTTPError as e:
        try:
            return e.code, json.load(e)["answer"]
        except Exception:
            return e.code, "no text"
    except Exception:
        return 0, "the server did not answer"

def job(name, path):
    for t in (1, 2, 3):
        code, msg = call(path)
        print("call %s, try %d: server answers (http %d): %s" % (name, t, code, msg))
        if code == 200:
            return
        if code == 503:
            print("   busy can fix itself, so we try again" + (" after 1 second" if t < 3 else ""))
            time.sleep(1)
        elif code == 0:
            print("   the call did not reach the server, so there is nothing to retry here")
            return
        else:
            print("   this error will never fix itself, so we stop at once - no retry")
            return

print("this step talks to a small local server on this machine, not to a real AI")
print("first error: the server is busy. second error: no money left on the shop key.")
job("A (sort m01)", "/busy")
job("B (sort m02)", "/nomoney")
print("rule: retry an error that can fix itself (busy); stop on one that cannot (no money).")
