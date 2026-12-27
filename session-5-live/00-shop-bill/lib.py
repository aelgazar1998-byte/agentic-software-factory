"""lib.py -- shared bits: the messages, the prices, the prompt, parsing one AI answer."""
import json, os
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "out")
WORDS = ("refund", "delivery", "question")
# An assumed size for one sort call, used only when there is no real usage (AI was down).
# Most of the input is the AI tool's own instructions, not the message.
EST_IN = 11000
EST_OUT = 60
PREFIX = ("You sort customer messages for a small shop that sells kitchen tools. "
          "Reply with exactly one word in English letters and nothing else. "
          "The word must be one of: refund, delivery, question. Message: ")

def messages():
    return json.load(open(os.path.join(BASE, "messages.json")))

def prices():
    """The list prices of the AI that ai.sh calls first, from prices.json."""
    all_prices = json.load(open(os.path.join(BASE, "prices.json")))
    glm = os.access(os.path.expanduser("~/tools/claude-glm"), os.X_OK)
    model = "glm-5.3-flash" if glm else "claude-haiku-5-5"
    return dict(all_prices[model], model=model, note=all_prices["note"])

def prompt(mid):
    for m in messages():
        if m["id"] == int(mid):
            return PREFIX + m["text"]
    raise SystemExit("no message " + str(mid))

def parse(d):
    """One AI reply -> its text, real token usage and model name. None if it is not an answer."""
    if not isinstance(d, dict) or d.get("is_error"):
        return None
    u = d.get("usage") or {}
    models = d.get("modelUsage") or {}
    size = lambda name: sum(v for k, v in models[name].items() if k.endswith("Tokens"))
    return {"text": str(d.get("result", "") or "").strip(),
            "in": int(u.get("input_tokens", 0)),
            "cached": int(u.get("cache_read_input_tokens", 0)),
            "write": int(u.get("cache_creation_input_tokens", 0)),
            "write_1h": int((u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens", 0)),
            "out": int(u.get("output_tokens", 0)),
            "model": max(models, key=size) if models else "name not given"}

def parse_raw(path):
    """parse() of one saved reply file, or None if the file is missing or not an answer."""
    try:
        return parse(json.load(open(path)))
    except Exception:
        return None

def write_cost(u):
    """Price of the cache-write tokens (the 5 minute and the 1 hour kind differ)."""
    p = prices()
    return ((u["write"] - u["write_1h"]) * p["cache_write_per_million"]
            + u["write_1h"] * p["cache_write_1h_per_million"]) / 1000000.0

def cost(u):
    """List price of one answer in US dollars, from the real usage and prices.json."""
    p = prices()
    return (u["in"] * p["input_per_million"] + u["cached"] * p["cached_input_per_million"]
            + u["out"] * p["output_per_million"]) / 1000000.0 + write_cost(u)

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
            u = parse(json.load(sys.stdin))
            print(u["text"] if u else "")
        except Exception:
            pass
