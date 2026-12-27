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
    print("for an assumed call of %s, those prices give" % lib.est_sizes())
    print("%s for one message (%s) - an estimate, not a real bill" %
          (lib.money(est), lib.m10k(est, 1)))
    print("prices.json: " + p["note"])
    raise SystemExit(0)
print("one message, one bill: %s sorted m01. Its real token counts, at list prices:" % p["model"])
print("m01: " + m["text"])
print("input tokens: %d at $%.2f per million = %s" % (u["in"], p["input_per_million"], lib.money(u["in"] * p["input_per_million"] / 1e6)))
print("cached input tokens: %d at $%.2f per million = %s" % (u["cached"], p["cached_input_per_million"], lib.money(u["cached"] * p["cached_input_per_million"] / 1e6)))
if u["write"]:
    print("cache write tokens: %d at $%.3f per million = %s" %
          (u["write"], lib.write_cost(u) * 1e6 / u["write"], lib.money(lib.write_cost(u))))
print("output tokens: %d at $%.2f per million = %s" % (u["out"], p["output_per_million"], lib.money(u["out"] * p["output_per_million"] / 1e6)))
print("bill for this one message: %s (%s)" % (lib.money(lib.cost(u)), lib.m10k(lib.cost(u), 1)))
print("list prices from prices.json, typed on 2026-12-27. A flat monthly plan bills differently.")
