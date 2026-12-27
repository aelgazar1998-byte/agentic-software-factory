"""limit10.py -- step 10: the same 12 messages, but with a money limit for the AI."""
import glob, os, sys, lib

def full(u):
    """List price with no cached discount: input and cached tokens both at the input price."""
    p = lib.prices()
    return ((u["in"] + u["cached"]) * p["input_per_million"]
            + u["out"] * p["output_per_million"]) / 1000000.0 + lib.write_cost(u)

def saved(step):
    """The answers saved by step 3 or step 10, as {message number: answer or None}."""
    files = glob.glob("out/raw%d_*.txt" % step)
    return {int(f.split("_")[-1].split(".")[0]): lib.parse_raw(f) for f in files}

def limit_from():
    """The limit and where it came from: 60 percent of step 3 at the full price, or an estimate.
    Fewer than 12 answers saved counts as if all 12 cost that average."""
    got = [u for u in saved(3).values() if u]
    if not got:
        return round(lib.estimate_call() * 12 * 0.6, 6), "estimate"
    total = sum(full(u) for u in got)
    if len(got) < 12:
        total = total / len(got) * 12
    return round(total * 0.6, 6), "real"

if sys.argv[1] == "limit":
    lim, _ = limit_from()
    print("%.6f" % lim)
    raise SystemExit(0)
limit = float(sys.argv[2])
mine = saved(10)
if sys.argv[1] == "spent":
    # exit 0 = stop before the next call, exit 1 = there is room. The next call is taken to
    # cost as much as the dearest one of this step; before the first call, the dearest of step 3.
    spent = sum(full(u) for u in mine.values() if u)
    seen = [full(u) for u in mine.values() if u] or [full(u) for u in saved(3).values() if u]
    raise SystemExit(1 if spent + max(seen or [lib.estimate_call()]) <= limit else 0)

_, kind = limit_from()
spent, done, silent = 0.0, 0, 0
for mid in sorted(mine):
    u = mine[mid]
    if u and u["text"]:
        done += 1
        spent += full(u)
        print("m%02d the AI said: %s (cost so far %s)" % (mid, lib.label(u), lib.money(spent)))
    else:
        silent = mid
if silent:
    print("the AI did not answer m%02d, so the loop stopped. This is not the limit." % silent)
elif done < 12:
    print("stopped after %d of 12: one more call like the dearest so far could cross the limit" % done)
elif spent <= limit:
    print("all 12 messages were done - the limit was not crossed")
if spent > limit:
    print("the last call was dearer than any before it, and took the total over the limit")
rate = " (%s)" % lib.m10k(spent, done) if done else ""
print("spent %s of the %s limit%s" % (lib.money(spent), lib.money(limit), rate))
if kind == "estimate":
    print("step 3 got no answer: this limit is an estimate for calls of %s" % lib.est_sizes())
else:
    print("the limit is 60% of step 3. No cached discount is counted: list price is this or lower")
left = [m for m in lib.messages() if not (mine.get(m["id"]) and mine[m["id"]]["text"])]
if left:
    with open("out/for_person.txt", "w") as f:
        f.write("for the shift lead: sort these by hand\n")
        f.writelines("m%02d  %s\n" % (m["id"], m["text"]) for m in left)
    ids = " ".join("m%02d" % m["id"] for m in left) if len(left) < 12 else "all 12"
    print("%d left for the shift lead (%s): saved in out/for_person.txt" % (len(left), ids))
    print("no alert is sent from this script: a real shop would send that list to the person")
