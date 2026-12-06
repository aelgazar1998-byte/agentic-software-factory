#!/usr/bin/env python3
"""Plan the daily budget across ad sets from fitted response curves.

Reads (same folder):
  curves.json          fitted per-ad-set curves          (fit_curves.py)
                       refused if older than examples/history.csv
  experiments.json     test results that shift a curve; entries for unknown
                       ad sets are skipped with a WARNING, not an error
  rulebook.json        team rules (kill gate, CPA cap, floors, ceiling,
                       optional cost_per_result_goal)
  platform_rules.json  sourced platform rules (learning 50/week, 5x
                       cost-per-result floor); unverified values stay null
  examples/history.csv per-ad-set spend; "yesterday" = spend on the last
                       date; an ad set with no row on the last date is
                       "paused" and uses the mean daily spend of its last
                       active days as the baseline

Modes (--mode, all take --budget N, optional --margin M):
  abo      solver picks each ad set's daily budget
  cbo      solver picks campaign totals; the split inside a campaign is
           simulated by equal marginal return (the platform's job)
  compare  both plans side by side + a VERDICT line with numbers.
           The VERDICT is a model comparison, not a platform experiment.
           Fit uncertainty is bootstrapped (>= 200 resamples of each ad
           set's history days, fixed seed) into a conversions interval per
           plan; overlapping intervals print as tie / inconclusive. The
           CBO model is an upper bound (a relaxation of ABO), so it can
           never lose inside the model - only a real A/B test on the
           platform can decide.

Objective: maximize expected conversions; with --margin M (unit profit per
conversion) maximize profit = sum(conversions * M - spend), and the budget
becomes a CAP: the solver prints the optimal spend and the unspent rest.
A unit whose TOTAL profit is already negative at its floor (revenue -
spend at floor spend) is dropped to 0 ("dropped below floor (losing
money)") instead of being forced to the floor; a unit still profitable in
total keeps its floor even when its marginal profit there is negative.

Constraints, identical for ABO and CBO except where the raise cap applies:
  sum(spend) == budget                            daily budget (== unless
                                                  --margin, where it is <=)
  spend >= team floor + 5x cost_per_result_goal   both modes
  spend <= fitted CPA cap                         rulebook cpa_cap
  spend <= LOW-confidence cap                     current_spend * 1.20
  spend <= baseline * (1 + max_increase_pct)      ABO only, per ad set
                                                  (baseline = last-date
                                                  spend, or trailing avg
                                                  for paused units)
  campaign total <= sum(baselines) * (1+max_pct)  CBO campaign envelope
  kills -> 0   judged only after min_hours_before_judging of data, then:
               trailing CPA >= kill gate -> KILL (losing money)
               no conversions and trailing spend > kill gate -> KILL
               (spending with no results)
  budget <= daily_ceiling
  A cap below a floor is never silently resolved: a WARNING names the unit.

Learning rule (platform_rules.json, quoted): an ad set exits learning after
about 50 results in the week after its last significant edit - any funded
unit projecting fewer than 50 expected weekly conversions at its planned
spend is flagged LEARNING RISK.

Optimality proof: with a concave saturating objective the optimum equalizes
marginal conversions per unit of spend across all units not pinned to a
bound. Every funded unit prints its marginal CPA; units where equality is
impossible name the active bound; equalized units match within 5%.

Exit 0 = plan produced; 1 = bad input, infeasible, or ALL ad sets killed
(the kill list is printed) - factory ACCEPT gate.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import sys
from pathlib import Path

import numpy as np

import fit_curves as fc

BASE = Path(__file__).resolve().parent
HISTORY = BASE / "examples" / "history.csv"

EPS = 1e-6
EQ_TARGET_PCT = 5.0  # free units may not deviate more than this from each other
BOOTSTRAP_RESAMPLES = 200   # fit-uncertainty resamples per ad set
BOOTSTRAP_SEED = 20261206   # fixed: same input -> same interval
BOOTSTRAP_PCT = 90.0        # interval coverage


class Infeasible(Exception):
    """Constraints cannot be satisfied for this budget."""


# ---------------------------------------------------------------- inputs

def _load_json(path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def load_rulebook():
    out = {}
    for r in _load_json(BASE / "rulebook.json")["rules"]:
        v = r["value"]
        out[r["id"]] = float(v) if v is not None else None
    return out


def load_platform():
    return {r["id"]: r["value"] for r in _load_json(BASE / "platform_rules.json")["rules"]}


def load_experiments():
    return _load_json(BASE / "experiments.json")["experiments"]


def load_curves():
    curves, hist = BASE / "curves.json", HISTORY
    if not curves.exists():
        raise ValueError("curves.json not found - run fit_curves.py first")
    if (hist.exists() and curves.stat().st_mtime < hist.stat().st_mtime):
        raise ValueError("curves.json is older than history.csv - rerun fit_curves.py")
    return _load_json(curves)["adsets"]


def load_yesterday(trailing_days=7):
    """Baseline daily spend per ad set (the raise-cap base), from history.

    The baseline is the ad set's spend on the LAST date in the file. An ad
    set with NO row on the last date is "paused": its baseline is the mean
    daily spend of its last `trailing_days` active days - never 0 - so the
    max-increase cap still applies to it. Duplicate dates keep the last
    row, matching fit_curves.read_history. Returns
    {adset: {"campaign", "yesterday", "paused"}}.
    """
    with HISTORY.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise ValueError("history file is empty")
    last = max(r["date"] for r in rows)
    per = {}
    for r in rows:
        try:
            s = float(r["spend"])
        except (KeyError, TypeError, ValueError):
            raise ValueError("history row %s ad set %s: spend is not a number"
                             % (r.get("date"), r.get("adset")))
        if not math.isfinite(s) or s < 0.0:
            raise ValueError("history row %s ad set %s: spend is nan or negative"
                             % (r.get("date"), r.get("adset")))
        per.setdefault(r["adset"], {})[r["date"]] = (s, r["campaign"])
    out = {}
    for adset, by_date in per.items():
        entries = sorted((d, v[0], v[1]) for d, v in by_date.items())
        date_last, spend_last, camp = entries[-1]
        if date_last == last:
            out[adset] = {"campaign": camp, "yesterday": spend_last, "paused": False}
        else:
            tail = entries[-trailing_days:]
            base = sum(s for _, s, _ in tail) / len(tail)
            out[adset] = {"campaign": camp, "yesterday": base, "paused": True}
    return out


# ------------------------------------------------------------- experiments

def apply_experiments(adsets, experiments):
    """Shift fitted curves by test results, scaled by confidence (mag*conf).

    Returns the adjusted ad-set dicts and human-readable notes. An entry
    targeting an unknown ad set is skipped with a WARNING note (the file may
    mention a test on an ad set that was deleted); bad param/direction or
    out-of-range confidence/magnitude on a known ad set is still an error.
    """
    by_key = {a["adset"]: a for a in adsets}
    notes = []
    for e in experiments:
        adset = e.get("adset")
        if adset not in by_key:
            notes.append("WARNING: experiment %s targets unknown ad set %s - skipped"
                         % (e.get("id"), adset))
            continue
        param, direction = e.get("param"), e.get("direction")
        mag, conf = float(e.get("magnitude_pct", 0.0)), float(e.get("confidence", 0.0))
        if param not in ("a", "b"):
            raise ValueError("experiment %s: param must be a or b" % e.get("id"))
        if direction not in ("lift", "cut"):
            raise ValueError("experiment %s: direction must be lift or cut" % e.get("id"))
        if not (0.0 <= conf <= 1.0) or mag < 0.0:
            raise ValueError("experiment %s: confidence in [0,1], magnitude >= 0" % e.get("id"))
        shift = mag * conf
        unit = by_key[adset]
        unit[param] *= (1.0 + shift) if direction == "lift" else (1.0 - shift)
        notes.append("%s %s %+.1f%% (%s conf %.1f)"
                     % (adset, param, 100 * shift if direction == "lift" else -100 * shift,
                        e.get("id"), conf))
    return adsets, notes


# ----------------------------------------------------------------- curves

def conv_at(unit, spend):
    return unit["a"] * (1.0 - math.exp(-spend / unit["b"]))


def marginal_conv(unit, spend):
    """Conversions per additional unit of spend at this spend level."""
    return (unit["a"] / unit["b"]) * math.exp(-spend / unit["b"])


def cpa_cap_spend(unit, cap):
    """Largest spend whose predicted CPA(s) <= cap (CPA rises with spend).

    CPA(s) = s / conv(s) tends to b/a as s -> 0 and to infinity as s grows,
    so every curve has a finite cap point; b/a >= cap means no spend at all.
    """
    if unit["b"] / unit["a"] >= cap:
        return 0.0
    lo, hi = 0.0, unit["b"]
    while _cpa(unit, hi) <= cap and hi < 1e9:
        hi *= 2.0
    for _ in range(100):  # bisect to the first spend where CPA exceeds cap
        mid = (lo + hi) / 2.0
        if _cpa(unit, mid) <= cap:
            lo = mid
        else:
            hi = mid
    return hi


def _cpa(unit, spend):
    c = conv_at(unit, spend)
    return spend / c if c > 0 else float("inf")


# ---------------------------------------------------------------- solver

def _spend_at(lam, unit, margin):
    """Spend where the unit's marginal objective value equals lam.

    margin None: marginal conversions = lam.  With margin: marginal profit
    (M * marginal conversions - 1) = lam.  Monotone decreasing in lam.
    """
    b = unit["b"]
    if margin is None:
        m0 = unit["a"] / b
        return 0.0 if lam >= m0 else b * math.log(m0 / lam)
    x = (margin * unit["a"] / b) / (lam + 1.0)
    return 0.0 if x <= 1.0 else b * math.log(x)


def _clip(lam, unit, margin):
    return min(max(_spend_at(lam, unit, margin), unit["lo"]), unit["hi"])


def _gt(rate, units, margin):
    """Total spend of a unit set at internal rate `rate` (bounds applied)."""
    return sum(_clip(rate, u, margin) for u in units)


def _group_solution(lam, g, margin, lam_floor):
    """Resolve one group at outer rate `lam`, honoring its [lo, hi] envelope.

    Returns (state, {key: spend}). A pinned group re-solves at its own
    internal rate so its free members still equalize marginal returns.
    """
    units, lo_g, hi_g = g["units"], g["lo"], g["hi"]
    raw = _gt(lam, units, margin)
    if lo_g - EPS <= raw <= hi_g + EPS:
        return "free", {u["key"]: _clip(lam, u, margin) for u in units}
    if raw > hi_g:  # envelope binds: raise the group's internal rate above lam
        r_lo, r_hi = lam, max(lam, 0.0) + 1.0
        while _gt(r_hi, units, margin) > hi_g and r_hi < 1e18:
            r_hi = r_hi * 2.0 + 1.0
        for _ in range(120):
            mid = (r_lo + r_hi) / 2.0
            if _gt(mid, units, margin) > hi_g:
                r_lo = mid
            else:
                r_hi = mid
        return "envelope", {u["key"]: _clip(r_hi, u, margin) for u in units}
    # below the floor: lower the group's internal rate until total == lo
    r_hi, r_lo = lam, lam_floor
    for _ in range(120):
        mid = (r_lo + r_hi) / 2.0
        if _gt(mid, units, margin) < lo_g:
            r_hi = mid
        else:
            r_lo = mid
    return "floor", {u["key"]: _clip(r_lo, u, margin) for u in units}


def water_fill(specs, budget, groups=None, margin=None):
    """Exact water-filling for a sum of concave increasing curves.

    specs:  [{key, a, b, lo, hi}] with hi >= lo >= 0 (killed units: lo=hi=0)
    groups: optional campaign envelopes [{keys, lo, hi}] (CBO), else None
    margin: None -> maximize conversions, else maximize profit (unit margin).
            With margin the budget is a cap: if the profit optimum (marginal
            profit rate 0) sits below the cap, the plan stops there and the
            rest stays unspent.

    Returns ({key: spend}, {campaign: state}) where state is "free",
    "envelope" (pinned at its max) or "floor" (pinned at its min).
    """
    lam_floor = -1.0 + 1e-9 if margin is not None else 1e-12
    lam_hi = 1e12  # every unit pinned at its minimum
    if groups is None:
        groups = [{"campaign": "*", "keys": sorted(s["key"] for s in specs),
                   "lo": 0.0, "hi": float("inf")}]
    glist = []
    for g in groups:
        keys = set(g["keys"])
        glist.append({**g, "units": [s for s in specs if s["key"] in keys]})

    def grand(lam):
        # Total the planner would settle at: raw where free, else the pin.
        t = 0.0
        for g in glist:
            raw = _gt(lam, g["units"], margin)
            if raw > g["hi"] + EPS:
                t += g["hi"]
            elif raw < g["lo"] - EPS:
                t += g["lo"]
            else:
                t += raw
        return t

    if margin is not None and grand(0.0) <= budget:
        final_lam = 0.0  # profit optimum under the cap: leave the rest unspent
    else:
        lo_lam = 0.0 if margin is not None else lam_floor
        hi_lam = lam_hi
        for _ in range(140):
            mid = math.sqrt(lo_lam * hi_lam) if margin is None else (lo_lam + hi_lam) / 2.0
            if grand(mid) >= budget:
                lo_lam = mid
            else:
                hi_lam = mid
        final_lam = lo_lam

    spends, states = {}, {}
    for g in glist:
        state, gs = _group_solution(final_lam, g, margin, lam_floor)
        states[g.get("campaign", "*")] = state
        spends.update(gs)
    return spends, states


# ------------------------------------------------------------ plan build

def kill_decisions(units, rules):
    """Return (killed, held) key lists per the rulebook, with reasons.

    Each unit gets a kill_reason or hold_reason. Judging starts only after
    min_hours_before_judging of data (min_days). After that:
      trailing CPA >= kill_gate_cpa                    -> KILL (losing money)
      no conversions in the trailing window
        and trailing spend > kill_gate_cpa             -> KILL (spending
                                                          with no results)
      no conversions, trailing spend <= kill_gate_cpa  -> HELD (still under
                                                          the gate)
    A zero-conversion ad set can never be HELD forever: once its trailing
    spend passes the gate it is killed.
    """
    min_days = rules["min_hours_before_judging"] / 24.0
    gate = rules["kill_gate_cpa"]
    killed, held = [], []
    for u in units:
        trailing_spend = u.get("trailing_spend") or 0.0
        if u["days"] < min_days:
            u["hold_reason"] = ("data < %g days of the %g-day minimum"
                                % (u["days"], min_days))
            held.append(u["key"])
        elif u["trailing_cpa"] is None:
            if trailing_spend > gate:
                u["kill_reason"] = ("no conversions in the trailing window but "
                                    "spent %.2f > kill gate %.2f"
                                    % (trailing_spend, gate))
                killed.append(u["key"])
            else:
                u["hold_reason"] = ("no conversions yet; trailing spend %.2f <= "
                                    "kill gate %.2f" % (trailing_spend, gate))
                held.append(u["key"])
        elif u["trailing_cpa"] >= gate:
            u["kill_reason"] = ("trailing CPA %.2f >= kill gate %.2f"
                                % (u["trailing_cpa"], gate))
            killed.append(u["key"])
    return killed, held


def build_units(adsets, yesterday_map, rules, platform, killed, mode):
    """Attach bounds to every unit for the requested mode.

    Floors and caps are identical for ABO and CBO (team floor, 5x
    cost-per-result floor, CPA cap, LOW-fit cap). The single difference is
    where the daily raise cap applies: per ad set under ABO; on the campaign
    envelope under CBO (build_groups).
    """
    cpa_cap = rules["cpa_cap"]
    max_up = rules["max_increase_pct"]
    floor = rules["min_daily_budget_abo"]
    cprg = rules.get("cost_per_result_goal")
    units = []
    for a in adsets:
        key = a["adset"]
        y = yesterday_map[key]["yesterday"]
        u = {
            "key": key, "campaign": a["campaign"], "a": a["a"], "b": a["b"],
            "aov": float(a.get("aov", 0.0)), "confidence": a["confidence"],
            "current_spend": a["current_spend"], "trailing_cpa": a["trailing_cpa"],
            "trailing_spend": a.get("trailing_spend"),
            "days": a["days"], "yesterday": y,
            "paused": bool(yesterday_map[key].get("paused")),
            "lo": 0.0, "hi": 0.0,
            "hi_source": "", "killed": key in killed,
            "rel_err_b": a.get("rel_err_b"),
            # Experiment shift factors (adjusted / raw curve), carried so the
            # bootstrap refits resample the SAME shifted curve the plan uses.
            "exp_factor_a": a.get("exp_factor_a", 1.0),
            "exp_factor_b": a.get("exp_factor_b", 1.0),
        }
        if u["killed"]:
            units.append(u)
            continue
        # CPA cap: fitted curve may not be pushed past the rulebook CPA cap.
        hi = cpa_cap_spend(u, cpa_cap)
        u["hi_source"] = "cpa-cap"
        # LOW-confidence fits may not grow past current_spend * 1.20.
        if a["confidence"] == "LOW" and a.get("cap_spend") is not None:
            if a["cap_spend"] < hi:
                hi, u["hi_source"] = float(a["cap_spend"]), "low-cap"
        if mode == "abo":
            # ABO edits each ad set budget: respect the daily raise cap,
            # measured against the baseline - the last-date spend, or the
            # trailing-average daily spend for a paused ad set (no row on
            # the last date). A brand-new ad set with no spend at all has
            # nothing to raise from: the LOW-fit cap still bounds it.
            if y > EPS and y * (1.0 + max_up) < hi:
                hi, u["hi_source"] = y * (1.0 + max_up), "max-change"
        u["lo"] = floor
        u["floor_source"] = "team floor"
        if cprg:
            # Platform rule (quoted in platform_rules.json): a cost-per-result
            # goal bid strategy needs a daily budget >= 5x the goal.
            if 5.0 * cprg > u["lo"]:
                u["lo"] = 5.0 * cprg
                u["floor_source"] = "5x cost-per-result minimum"
        u["hi"] = hi
        if u["hi"] < u["lo"]:
            # Cap below floor: never silent. Name the unit in a WARNING.
            u["cap_below_floor"] = {"floor": u["lo"], "cap": u["hi"],
                                    "floor_source": u["floor_source"],
                                    "cap_source": u["hi_source"]}
            u["lo"] = u["hi"]
        units.append(u)
    return units


def build_groups(units, yesterday_map, rules):
    """CBO campaign envelopes: total <= sum(yesterday) * (1 + max_increase)."""
    max_up = rules["max_increase_pct"]
    camps = sorted({u["campaign"] for u in units})
    groups = []
    for camp in camps:
        members = [u for u in units if u["campaign"] == camp]
        groups.append({
            "campaign": camp,
            "keys": [u["key"] for u in members],
            "lo": sum(u["lo"] for u in members),
            "hi": sum(u["yesterday"] for u in members) * (1.0 + max_up),
        })
    return groups


def plan_from_units(units, budget, margin, rules, groups=None):
    """Validate feasibility, solve, round, and produce plan diagnostics."""
    if budget <= 0:
        raise Infeasible("budget must be positive")
    if budget > rules["daily_ceiling"] + EPS:
        raise Infeasible("budget %.2f exceeds the daily ceiling %.2f"
                         % (budget, rules["daily_ceiling"]))
    if margin is not None:
        # A unit whose TOTAL profit is negative at its floor loses money even
        # funded there: drop it to 0 instead of forcing the floor. The test is
        # total profit at the floor (revenue - spend at floor spend), not
        # marginal profit: a unit still profitable in total keeps its floor
        # even when its marginal profit there is negative.
        for u in units:
            if u["killed"]:
                continue
            if margin * conv_at(u, u["lo"]) - u["lo"] < -1e-12:
                u["profit_dropped"] = True
                u["lo"] = 0.0
                u["hi"] = 0.0
    lo_sum = sum(u["lo"] for u in units)
    hi_sum = sum(u["hi"] for u in units)
    all_killed = bool(units) and all(u["killed"] for u in units)
    if budget < lo_sum - EPS:
        raise Infeasible("budget %.2f below the sum of unit minimums %.2f" % (budget, lo_sum))
    if groups is None:
        # Without --margin the budget must be fully spendable; with --margin
        # it is only a cap, so a budget above the caps just leaves unspent.
        # An all-killed plan is the honest exception: it spends 0.
        if margin is None and budget > hi_sum + EPS and not all_killed:
            raise Infeasible("budget %.2f above the sum of unit caps %.2f "
                             "(max-change/cpa caps bind)" % (budget, hi_sum))
    else:
        for g in groups:
            if g["lo"] > g["hi"] + EPS:
                raise Infeasible("campaign %s floor %.2f above envelope %.2f"
                                 % (g["campaign"], g["lo"], g["hi"]))
        env_sum = sum(g["hi"] for g in groups)
        unit_cap_sum = sum(min(g["hi"], sum(u["hi"] for u in units
                                            if u["key"] in set(g["keys"]))) for g in groups)
        if (margin is None and not all_killed
                and (budget > env_sum + EPS or budget > unit_cap_sum + EPS)):
            raise Infeasible("budget %.2f above campaign envelope capacity %.2f"
                             % (budget, min(env_sum, unit_cap_sum)))

    spends, states = water_fill(units, budget, groups=groups, margin=margin)

    # Round to cents and put the (sub-cent) residual on the roomiest unit.
    # Under --margin the plan may deliberately underspend, so no fill.
    if margin is None:
        residual = round(budget - sum(spends.values()), 2)
        if abs(residual) >= 0.01:
            roomy = max((u for u in units if not u["killed"]
                         and u["hi"] - spends[u["key"]] >= residual),
                        key=lambda u: u["hi"] - spends[u["key"]], default=None)
            if roomy is not None:
                spends[roomy["key"]] = round(spends[roomy["key"]] + residual, 2)

    return _diagnose(units, spends, budget, margin, groups, states)


def _diagnose(units, spends, budget, margin, groups, states):
    """Attach conv/CPA/ROAS per unit and find the equalized set (proof)."""
    plan = {"budget": budget, "margin": margin, "spend": {}, "conv": {}, "cpa": {},
            "roas": {}, "profit": {}, "bound": {}, "marginal": {}, "weekly_conv": {},
            "units": units, "states": states or {}, "equalized": [],
            "group_bound": set()}
    if groups is not None:
        for g in groups:
            if states.get(g.get("campaign", "*")) == "envelope":
                plan["group_bound"].update(g["keys"])
    eq_vals = []
    for u in units:
        k = u["key"]
        s = spends[k]
        plan["spend"][k] = s
        c = conv_at(u, s)
        plan["conv"][k] = c
        plan["weekly_conv"][k] = 7.0 * c
        plan["cpa"][k] = s / c if c > EPS else float("inf")
        rev = c * u["aov"]
        plan["roas"][k] = rev / s if s > EPS else 0.0
        plan["profit"][k] = c * margin - s if margin is not None else None
        plan["marginal"][k] = marginal_conv(u, s)
        if u["killed"]:
            plan["bound"][k] = "killed"
        elif u.get("profit_dropped"):
            plan["bound"][k] = "dropped below floor (losing money)"
        elif s <= u["lo"] + EPS and u["lo"] > 0:
            plan["bound"][k] = "min"
        elif s >= u["hi"] - EPS:
            plan["bound"][k] = u["hi_source"]
        elif k in plan["group_bound"]:
            plan["bound"][k] = "campaign-envelope"
        else:
            plan["bound"][k] = ""
            plan["equalized"].append(k)
            obj = (margin * marginal_conv(u, s) - 1.0) if margin is not None \
                else 1.0 / max(marginal_conv(u, s), 1e-12)
            eq_vals.append(obj)
    plan["eq_spread_pct"] = None
    if len(eq_vals) >= 2:
        lo_v, hi_v = min(eq_vals), max(eq_vals)
        denom = max(abs(lo_v), 1e-12)
        plan["eq_spread_pct"] = 100.0 * (hi_v - lo_v) / denom
    total_s = sum(plan["spend"].values())
    total_c = sum(plan["conv"].values())
    total_rev = sum(plan["conv"][u["key"]] * u["aov"] for u in units)
    plan["totals"] = {
        "spend": total_s, "conv": total_c,
        "cpa": total_s / total_c if total_c > EPS else float("inf"),
        "roas": total_rev / total_s if total_s > EPS else 0.0,
        "profit": sum(v for v in plan["profit"].values() if v is not None)
        if margin is not None else None,
    }
    return plan


def flag_learning_risk(plan, threshold):
    """Mark funded units unlikely to exit the learning phase.

    Platform rule (quoted in platform_rules.json): an ad set exits learning
    after about 50 results in the week after its last significant edit, so a
    unit whose expected weekly conversions at its planned spend are below
    `threshold` is flagged LEARNING RISK.
    """
    plan["learning_threshold"] = threshold
    plan["learning_risk"] = sorted(
        u["key"] for u in plan["units"]
        if not u["killed"] and not u.get("profit_dropped")
        and plan["weekly_conv"][u["key"]] < threshold)


# ------------------------------------------------------------- reporting

def _fmt_bound(b):
    return b if b else "equalized"


def print_plan(plan, title, killed, held, exp_notes):
    margin = plan["margin"]
    print("=" * 100)
    print("PLAN %s | budget=%.2f%s | objective=%s" % (
        title, plan["budget"], " (cap)" if margin is not None else "",
        "profit (margin %.2f/conversion)" % margin if margin is not None else "conversions"))
    print("EXPERIMENTS applied: %s" % ("; ".join(exp_notes) if exp_notes else "none"))
    kill_reasons = plan.get("kill_reasons", {})
    hold_reasons = plan.get("hold_reasons", {})
    if killed:
        print("KILLS: %s" % "; ".join(
            "%s (%s)" % (k, kill_reasons[k]) if kill_reasons.get(k) else k
            for k in killed))
    else:
        print("KILLS: none")
    units = plan["units"]
    if killed and len(killed) == len(units):
        print("ALL-KILLED: every ad set is killed (%s) - the plan spends 0.00; "
              "the kills are named above." % ", ".join(killed))
    if held:
        print("HELD (not judged): %s" % ", ".join(
            "%s (%s)" % (k, hold_reasons.get(k) or "data < %dh"
                         % plan.get("min_hours", 72))
            for k in held))
    paused = [u["key"] for u in units if u.get("paused") and not u["killed"]]
    if paused:
        print("PAUSED (no row on the last date; yesterday column = trailing "
              "average daily spend of its last active days; raise cap applies "
              "to that baseline): %s" % ", ".join(paused))
    dropped = [u["key"] for u in units if u.get("profit_dropped")]
    if margin is not None:
        if dropped:
            print("DROPPED BELOW FLOOR (total profit negative at the floor "
                  "with margin %.2f - dropped below floor (losing money), "
                  "funded 0): %s" % (margin, ", ".join(dropped)))
        else:
            print("DROPPED BELOW FLOOR: none (every funded unit's total "
                  "profit at its floor is >= 0)")
    for u in units:
        c = u.get("cap_below_floor")
        if c:
            print("WARNING: %s: cap %.2f (%s) sits below its floor %.2f (%s) "
                  "- funded at the cap, not the floor"
                  % (u["key"], c["cap"], c["cap_source"], c["floor"],
                     c["floor_source"]))
    header = "%-7s %-7s %10s %10s %9s %8s %7s %s" % (
        "adset", "camp", "yesterday", "plan", "conv", "CPA", "ROAS", "bound")
    print(header)
    print("-" * len(header))
    for u in units:
        k = u["key"]
        bound = _fmt_bound(plan["bound"][k])
        if u.get("paused"):
            bound += " (paused)"
        if k in plan.get("learning_risk", ()):
            bound += "  LEARNING RISK"
        print("%-7s %-7s %10.2f %10.2f %9.2f %8.2f %7.2f %s" % (
            k, u["campaign"], u["yesterday"], plan["spend"][k], plan["conv"][k],
            plan["cpa"][k], plan["roas"][k], bound))
    t = plan["totals"]
    print("-" * len(header))
    print("%-7s %-7s %10s %10.2f %9.2f %8.2f %7.2f" % (
        "TOTAL", "", "", t["spend"], t["conv"], t["cpa"], t["roas"]))
    if margin is not None:
        print("TOTAL PROFIT: %.2f" % t["profit"])
        print("OPTIMAL SPEND: %.2f | UNSPENT (budget is a cap under --margin): %.2f"
              % (t["spend"], plan["budget"] - t["spend"]))
    lr = plan.get("learning_risk") or []
    if lr:
        print("LEARNING RISK (expected weekly results < %d, platform learning rule): %s"
              % (plan.get("learning_threshold", 50),
                 ", ".join("%s %.1f/wk" % (k, plan["weekly_conv"][k]) for k in lr)))
    elif plan.get("learning_threshold") is not None:
        print("LEARNING RISK: none (all funded units project >= %d results/week)"
              % plan["learning_threshold"])
    if plan.get("campaign_totals"):
        print("CAMPAIGN TOTALS (cbo: solver sets the envelope, delivery splits inside):")
        for name, ct in plan["campaign_totals"].items():
            print("  %-7s y-cap %10.2f | total %10.2f | conv %8.2f | CPA %7.2f | %s" % (
                name, ct["envelope"], ct["spend"], ct["conv"], ct["cpa"],
                plan["states"].get(name, "free")))
    print("MARGINAL CPA PER FUNDED UNIT (optimality proof: equal within 5% unless a bound is active):")
    for u in units:
        k = u["key"]
        if plan["spend"][k] <= EPS:
            continue
        line = "  %-7s marginal CPA %9.2f" % (k, 1.0 / max(plan["marginal"][k], 1e-12))
        if margin is not None:
            line += " | marginal profit %+.4f" % (margin * plan["marginal"][k] - 1.0)
        b = plan["bound"][k]
        line += "  [%s]" % (b if b else "equalized")
        print(line)
    eq = plan["equalized"]
    if len(eq) >= 2:
        print("MARGINAL PROOF: %d equalized units, spread %.4f%% (target <= %.0f%%); "
              "bound-active: %s" % (
                  len(eq), plan["eq_spread_pct"], EQ_TARGET_PCT,
                  ", ".join("%s=%s" % (k, plan["bound"][k])
                            for k in (u["key"] for u in units)
                            if plan["bound"][k] and plan["spend"][k] > EPS) or "none"))
    elif eq:
        print("MARGINAL PROOF: 1 free unit (%s); all others bound-limited" % eq[0])
    else:
        print("MARGINAL PROOF: no free units - every unit sits on a named bound")


def add_campaign_totals(plan, groups):
    """Per-campaign rollup for CBO plans."""
    ct = {}
    for g in groups:
        keys = g["keys"]
        spend = sum(plan["spend"][k] for k in keys)
        conv = sum(plan["conv"][k] for k in keys)
        ct[g["campaign"]] = {
            "envelope": g["hi"], "spend": spend, "conv": conv,
            "cpa": spend / conv if conv > EPS else float("inf"),
        }
    plan["campaign_totals"] = ct


def metrics(plan):
    t = plan["totals"]
    return {"spend": t["spend"], "conv": t["conv"], "cpa": t["cpa"], "roas": t["roas"]}


# ------------------------------------------------------------------ main

def build_plan(mode, budget, margin=None):
    """Load real inputs and produce the plan for a mode (used by main + tests)."""
    rules = load_rulebook()
    platform = load_platform()
    raw_curves = load_curves()
    adsets, exp_notes = apply_experiments(load_curves(), load_experiments())
    raw = {a["adset"]: a for a in raw_curves}
    yesterday_map = load_yesterday()
    units0 = []
    for a in adsets:
        if a["adset"] not in yesterday_map:
            # Brand-new ad set with no spend on the last day: starts from 0.
            yesterday_map[a["adset"]] = {"campaign": a["campaign"],
                                         "yesterday": 0.0, "paused": False}
        units0.append({**a, "key": a["adset"], "campaign": a["campaign"],
                       "exp_factor_a": a["a"] / raw[a["adset"]]["a"],
                       "exp_factor_b": a["b"] / raw[a["adset"]]["b"]})
    killed, held = kill_decisions(units0, rules)
    units = build_units(units0, yesterday_map, rules, platform, killed, mode)
    groups = build_groups(units, yesterday_map, rules) if mode == "cbo" else None
    plan = plan_from_units(units, budget, margin, rules, groups=groups)
    plan["killed"], plan["held"], plan["exp_notes"] = killed, held, exp_notes
    plan["kill_reasons"] = {u["key"]: u["kill_reason"] for u in units0
                            if u.get("kill_reason")}
    plan["hold_reasons"] = {u["key"]: u["hold_reason"] for u in units0
                            if u.get("hold_reason")}
    plan["min_hours"] = rules["min_hours_before_judging"]
    threshold = platform.get("learning_phase_exit_events")
    flag_learning_risk(plan, float(threshold) if threshold is not None else 50.0)
    if mode == "cbo":
        add_campaign_totals(plan, groups)
    return plan


def _run_mode(mode, budget, margin):
    plans = {}
    for m in ([mode] if mode != "compare" else ["abo", "cbo"]):
        plans[m] = build_plan(m, budget, margin)
    for m, plan in plans.items():
        print_plan(plan, "mode=%s" % m, plan["killed"], plan["held"], plan["exp_notes"])
    if mode == "compare":
        _print_compare(plans["abo"], plans["cbo"], budget, margin)
    check = plans["abo"] if mode == "compare" else plans[mode]
    if check["units"] and all(u["killed"] for u in check["units"]):
        # An all-killed plan spends 0: fail the run instead of emitting it.
        print("ALL-KILLED: every ad set is killed - the plan spends 0.00. "
              "Kills: %s" % "; ".join(
                  "%s (%s)" % (k, check["kill_reasons"].get(k, ""))
                  for k in check["killed"]), file=sys.stderr)
        return 1
    return 0


def _bootstrap_unit_samples(unit, series, resamples, rng):
    """Resample one ad set's history days with replacement; refit each time.

    Returns >= 1 (a, b) samples (experiment shift applied). Degenerate
    resamples that cannot be fitted are skipped; if none can be fitted
    (tiny history, flat-CPA fallback curve) the fitted point itself is the
    only sample (a point mass - honest: no fit uncertainty to estimate).
    """
    spends = np.asarray(series["spend"], dtype=float)
    convs = np.asarray(series["conv"], dtype=float)
    n = len(spends)
    fa = unit.get("exp_factor_a", 1.0)
    fb = unit.get("exp_factor_b", 1.0)
    out = []
    if n >= fc.MIN_DAYS and float(np.sum(convs)) > 0.0:
        for _ in range(resamples):
            idx = np.array([rng.randrange(n) for _ in range(n)])
            try:
                c = fc.fit_adset(spends[idx], convs[idx])
                out.append((c["a"] * fa, c["b"] * fb))
            except (ValueError, RuntimeError):
                pass  # degenerate resample: skipped
    if not out:
        out = [(unit["a"], unit["b"])]
    return out


def bootstrap_conv_interval(plan, resamples=BOOTSTRAP_RESAMPLES,
                            seed=BOOTSTRAP_SEED, pct=BOOTSTRAP_PCT):
    """Conversions interval of THIS plan under fit uncertainty.

    Every funded unit's history days are resampled with replacement and its
    curve refitted `resamples` times (fixed seed -> reproducible). Replicate
    i's total is each unit's conv_at(planned spend) under its i-th refit.
    Returns (lo, hi, used_resamples); (None, None, 0) when nothing is funded
    or the history is unreadable.
    """
    try:
        _order, series, _camp = fc.read_history()
    except (OSError, ValueError, RuntimeError):
        return None, None, 0
    rng = random.Random(seed)
    units = [u for u in plan["units"]
             if not u["killed"] and not u.get("profit_dropped")
             and plan["spend"][u["key"]] > EPS]
    per = {}
    for u in units:
        if u["key"] in series:
            per[u["key"]] = _bootstrap_unit_samples(u, series[u["key"]],
                                                    resamples, rng)
    used = min((len(v) for v in per.values()), default=0)
    if used == 0:
        return None, None, 0
    totals = []
    for i in range(used):
        t = 0.0
        for u in units:
            s = plan["spend"][u["key"]]
            if u["key"] in per:
                a, b = per[u["key"]][i]
                t += a * (1.0 - math.exp(-s / b))
            else:
                t += plan["conv"][u["key"]]
        totals.append(t)
    tail = (100.0 - pct) / 2.0
    return (float(np.percentile(totals, tail)),
            float(np.percentile(totals, 100.0 - tail)), used)


def _rel(new, old):
    return (new - old) / old * 100.0 if abs(old) > 1e-12 else 0.0


def _print_compare(abo, cbo, budget, margin):
    ma, mc = metrics(abo), metrics(cbo)
    print("=" * 100)
    print("COMPARE (budget=%.2f, objective=%s) - a MODEL COMPARISON, not a "
          "platform experiment" % (
              budget, "profit, margin %.2f" % margin if margin is not None else "conversions"))
    header = "%-10s %12s %12s %12s" % ("metric", "abo", "cbo", "delta")
    print(header)
    print("-" * len(header))
    rows = [("spend", ma["spend"], mc["spend"]), ("conv", ma["conv"], mc["conv"]),
            ("cpa", ma["cpa"], mc["cpa"]), ("roas", ma["roas"], mc["roas"])]
    if margin is not None:
        rows.append(("profit", abo["totals"]["profit"], cbo["totals"]["profit"]))
    for name, va, vc in rows:
        print("%-10s %12.2f %12.2f %+11.1f%%" % (name, va, vc, _rel(vc, va)))
    alo, ahi, used = bootstrap_conv_interval(abo)
    clo, chi, _ = bootstrap_conv_interval(cbo)
    if alo is None:
        alo, ahi, clo, chi = (ma["conv"], ma["conv"], mc["conv"], mc["conv"])
    key = "profit" if margin is not None else "conv"
    va, vc = abo["totals"][key], cbo["totals"][key]
    rel = _rel(vc, va)
    overlap = not (ahi < clo or chi < alo)
    if overlap:
        winner = ("tie / inconclusive - the bootstrap conversions intervals "
                  "overlap (abo [%.2f, %.2f] vs cbo [%.2f, %.2f])"
                  % (alo, ahi, clo, chi))
    else:
        winner = "%s wins beyond the fit uncertainty" % ("cbo" if vc > va else "abo")
    print("VERDICT: %s | %s %.2f vs %.2f (%+.1f%%) | CPA %.2f vs %.2f (%+.1f%%) | "
          "ROAS %.2f vs %.2f (%+.1f%%)" % (
              winner, key, va, vc, rel, ma["cpa"], mc["cpa"],
              _rel(mc["cpa"], ma["cpa"]), ma["roas"], mc["roas"],
              _rel(mc["roas"], ma["roas"])))
    print("BOOTSTRAP: %d resamples (seed %d) of each ad set's history days, "
          "refitted per resample on the experiment-shifted curves; %.0f%% "
          "conversions intervals: abo [%.2f, %.2f], cbo [%.2f, %.2f]. "
          "Overlapping intervals = tie."
          % (used, BOOTSTRAP_SEED, BOOTSTRAP_PCT, alo, ahi, clo, chi))
    print("INTERVAL SCOPE: the interval is conditional on the model - it "
          "assumes the fitted curves are the truth and resamples only the "
          "history days behind them - and it excludes experiment uncertainty "
          "(experiments.json shifts are applied to every refit, not "
          "resampled). It also sits slightly below the point estimate by the "
          "optimiser's curse: the plan is placed where the point fit is "
          "best, so refits of that same plan average slightly lower.")
    print("CBO MODEL = UPPER BOUND: the CBO model is a relaxation of the ABO "
          "model - every plan that is feasible per ad set under ABO is also "
          "feasible for CBO - so the CBO model can never lose inside this "
          "model. Only a real A/B test on the platform can decide.")
    print("ASSUMPTIONS: this VERDICT compares two plans built by the same fitted "
          "model; the CBO side assumes the platform splits each campaign by "
          "fitted marginal return, and real delivery can differ. The fit error "
          "is carried as a bootstrap conversions interval (%d resamples, seed "
          "%d), so differences inside overlapping intervals are reported as "
          "tie / inconclusive." % (used, BOOTSTRAP_SEED))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mode", required=True, choices=["abo", "cbo", "compare"],
                        help="abo: per-ad-set budgets; cbo: campaign totals; "
                             "compare: both + VERDICT")
    parser.add_argument("--budget", type=float, required=True, help="total daily budget")
    parser.add_argument("--margin", type=float, default=None,
                        help="unit profit per conversion; switches the objective to "
                             "profit and turns the budget into a cap")
    args = parser.parse_args(argv)
    if not math.isfinite(args.budget) or args.budget <= 0:
        print("error: --budget must be a finite number > 0", file=sys.stderr)
        return 1
    if args.margin is not None and (not math.isfinite(args.margin) or args.margin <= 0):
        print("error: --margin must be a finite number > 0", file=sys.stderr)
        return 1
    try:
        return _run_mode(args.mode, args.budget, args.margin)
    except (Infeasible, ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        print("INFEASIBLE: %s" % exc if isinstance(exc, Infeasible)
              else "error: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
