"""lib.py -- shared bits: the messages, the prices, the prompt, parsing one AI answer."""
import json, os
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "out")
WORDS = ("refund", "delivery", "question")
# The size of one sort call, used only when there is no real usage to read (AI was down).
EST_IN = 2000
EST_OUT = 40
PREFIX = ("You sort customer messages for a small shop that sells kitchen tools. "
          "Reply with exactly one word in English letters and nothing else. "
          "The word must be one of: refund, delivery, question. Message: ")

def messages():
    return json.load(open(os.path.join(BASE, "messages.json")))

def prices():
    return json.load(open(os.path.join(BASE, "prices.json")))

def prompt(mid):
    for m in messages():
        if m["id"] == int(mid):
            return PREFIX + m["text"]
    raise SystemExit("no message " + str(mid))

def parse_raw(path):
    """One saved AI answer file -> its text and its real token usage, or None if missing."""
    try:
        d = json.load(open(path))
    except Exception:
        return None
    u = d.get("usage", {}) if isinstance(d, dict) else {}
    return {"text": str(d.get("result", "") or "").strip(),
            "in": int(u.get("input_tokens", 0)),
            "cached": int(u.get("cache_read_input_tokens", 0)),
            "out": int(u.get("output_tokens", 0))}

def cost(u):
    """Price of one answer in US dollars, from the real usage and prices.json."""
    p = prices()
    return (u["in"] * p["input_per_million"] + u["cached"] * p["cached_input_per_million"]
            + u["out"] * p["output_per_million"]) / 1000000.0

def estimate_call():
    """Price of one sort call from the recorded prices, when no real usage exists."""
    p = prices()
    return (EST_IN * p["input_per_million"] + EST_OUT * p["output_per_million"]) / 1000000.0

def est_sizes():
    """The stated sizes behind estimate_call(), said in plain words."""
    return "%s input and %d output tokens" % ("{:,}".format(EST_IN), EST_OUT)

def money(x):
    return "$%.6f" % x

def m10k_amt(price, n):
    """The 10,000-message price: the bill spread over the messages that were handled."""
    return "$%.2f" % (price * 10000.0 / n if n else 0.0)

def m10k(price, n):
    """The same rate said as the price of 10,000 messages, in money people can read."""
    return "10,000 messages: %s" % m10k_amt(price, n)

def label(u):
    """The one word the AI answered (or 'no answer'), cleaned for comparing."""
    if not u or not u["text"]:
        return "no answer"
    w = u["text"].split()
    return w[0].strip(".,!:;\"'")[:20].lower() if w else "no answer"

if __name__ == "__main__":
    import sys
    if sys.argv[1] == "prompt":
        print(prompt(sys.argv[2]))
    elif sys.argv[1] == "ids":
        print(" ".join(str(m["id"]) for m in messages()))
    elif sys.argv[1] == "text":
        try:
            d = json.load(sys.stdin)
            print(str(d.get("result", "") or "").strip())
        except Exception:
            pass
