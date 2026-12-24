"""limit10.py -- step 10: the same 12 messages, but with a money limit for the AI."""
import glob, sys, lib

def full(u):
    """Every token at the full price: (input + cached) at the input price, output at the output
    price. No cached discount, so the limit does not lean on a discount that may or may not come."""
    p = lib.prices()
    return ((u["in"] + u["cached"]) * p["input_per_million"]
            + u["out"] * p["output_per_million"]) / 1000000.0

def limit_from():
    """The limit and where it came from: 60 percent of step 3 at the full price, or an estimate.
    Fewer than 12 answers saved counts as if all 12 cost that average."""
    saved = [u for u in (lib.parse_raw(f) for f in sorted(glob.glob("out/raw3_*.txt"))) if u]
    if not saved:
        return round(lib.estimate_call() * 12 * 0.6, 6), "estimate"
    total = sum(full(u) for u in saved)
    if len(saved) < 12:
        total = total / len(saved) * 12
    return round(total * 0.6, 6), "real"

def spent_now():
    s, worst = 0.0, 0.0
    for f in sorted(glob.glob("out/raw10_*.txt")):
        u = lib.parse_raw(f)
        if u:
            c = full(u)
            s += c
            worst = max(worst, c)
    return s, worst

if sys.argv[1] == "limit":
    lim, _ = limit_from()
    print("%.6f" % lim)
elif sys.argv[1] == "spent":
    # exit 0 = stop before the next call, exit 1 = there is still room, keep going
    limit = float(sys.argv[2])
    s, worst = spent_now()
    raise SystemExit(1 if worst == 0 or s + worst <= limit else 0)
else:
    limit = float(sys.argv[2])
    _, kind = limit_from()
    spent, done = 0.0, 0
    for f in sorted(glob.glob("out/raw10_*.txt")):
        u = lib.parse_raw(f)
        if u:
            done += 1
            spent += full(u)
            mid = int(f.split("_")[-1].split(".")[0])
            m = [x for x in lib.messages() if x["id"] == mid][0]
            print("m%02d the AI said: %s (cost so far %s)" % (mid, lib.label(u), lib.money(spent)))
    if done < 12:
        print("stopped after %d of 12 messages - the next call could cross the limit" % done)
    else:
        print("all 12 messages were done - the limit was not crossed")
    rate = lib.m10k(spent, done) if done else lib.m10k(limit, 12)
    print("spent %s of the %s limit (%s)" % (lib.money(spent), lib.money(limit), rate))
    if kind == "estimate":
        print("step 3 had no price (the AI was down), so this limit is an estimate, not a real bill")
        print("the estimate: one call is %s, at the recorded prices in prices.json" % lib.est_sizes())
    print("this limit counts every token at the full price, with no cached discount:\nso it stops early, not late")
    if done < 12:
        print("the other %d messages went to a person: the shop called a person to finish" % (12 - done))
