"""bill2.py -- step 2: what one AI call really costs (real usage, prices from prices.json)."""
import lib
m = [x for x in lib.messages() if x["id"] == 1][0]
u = lib.parse_raw("out/raw2.txt")
p = lib.prices()
if not u:
    print("the AI did not answer (it may be down), so there is no real bill to show. The story goes on.")
    print("this step would show the real input, cached and output tokens of one call, and each price")
    print("recorded prices per million tokens: input $%.2f, cached $%.2f, output $%.2f (prices.json)" %
          (p["input_per_million"], p["cached_input_per_million"], p["output_per_million"]))
    est = lib.estimate_call()
    print("from those recorded prices, one message of about %s is about" % lib.est_sizes())
    print("%s for that one message (%s) - an estimate, not a real bill" %
          (lib.money(est), lib.m10k(est, 1)))
    print("the prices are the recorded ones: " + p["note"])
    raise SystemExit(0)
print("one message, one bill: the AI sorted message m01. Its real usage and its bill:")
print("m01: " + m["text"])
print("input tokens: %d at $%.2f per million = %s" % (u["in"], p["input_per_million"], lib.money(u["in"] * p["input_per_million"] / 1e6)))
print("cached input tokens: %d at $%.2f per million = %s" % (u["cached"], p["cached_input_per_million"], lib.money(u["cached"] * p["cached_input_per_million"] / 1e6)))
print("output tokens: %d at $%.2f per million = %s" % (u["out"], p["output_per_million"], lib.money(u["out"] * p["output_per_million"] / 1e6)))
print("bill for this one message: %s (%s)" % (lib.money(lib.cost(u)), lib.m10k(lib.cost(u), 1)))
print("prices are the recorded ones from prices.json: " + p["note"])
