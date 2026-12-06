#!/usr/bin/env python3
"""Fit a saturating response curve per ad set from spend history.

Reads examples/history.csv, sorts the rows by (date, adset) and drops
duplicate (date, adset) rows (the last occurrence wins), then fits
conv = a * (1 - exp(-spend / b)) per ad set with scipy curve_fit and writes
curves.json for allocate.py. curves.json is deleted BEFORE anything else
runs, so a failed refit (bad rows included) never leaves stale curves
behind. Rows with a negative or nan spend/conversions (or non-numeric
fields) are a clear error, exit 1. The fit is identical however the CSV
rows are ordered.

Per ad set it reports:
  a, b            fitted curve parameters (a = asymptotic daily conversions,
                  b = spend that buys ~63% of a)
  days            number of DISTINCT calendar dates fitted (after dedupe)
  r2              coefficient of determination of the fit
  confidence      HIGH / MED / LOW from fit quality (thresholds below)
  current_spend   spend on the LAST date (the operating point)
  marginal_cpa    cost of the NEXT conversion at current_spend:
                  1 / ((a/b) * exp(-current_spend/b))
  trailing_cpa    actual blended CPA of the trailing 7 days (kill-gate input)
  trailing_spend  total spend of the trailing 7 days (kill-gate input for
                  ad sets with zero conversions)
  cap_spend       LOW-confidence fits may not be planned above
                  current_spend * 1.20 (rule mirrored by allocate.py)

Confidence: HIGH if r2 >= 0.75 and stderr(b)/b <= 0.25; MED if r2 >= 0.6 and
stderr(b)/b <= 0.5; LOW otherwise. Fewer than 7 days of history or r2 < 0.5
is always LOW.

New or tiny ad sets never crash the fit: fewer than 7 days of history, a
failed curve fit, or zero conversions produce a LOW-confidence flat-CPA
proxy curve instead - blended CPA of the ad set's own days, or the campaign
mean (then the account mean) when its own conversions are zero - pinned so
its predicted CPA at the current spend equals that CPA, capped at
current_spend * 1.20 like every LOW fit.

Prints a CURVES table. Exit 1 on missing or unusable history.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import curve_fit

BASE = Path(__file__).resolve().parent
HISTORY = BASE / "examples" / "history.csv"
CURVES_OUT = BASE / "curves.json"

TRAILING_DAYS = 7
MIN_DAYS = 7          # fewer days than this = LOW, no exceptions
MIN_R2 = 0.5          # below this = LOW
LOW_CAP_FACTOR = 1.20  # LOW-confidence fits may grow at most 20% over current spend

HIGH, MED, LOW = "HIGH", "MED", "LOW"


def response(spend, a, b):
    """Saturating response curve: conv(spend) = a * (1 - exp(-spend / b))."""
    return a * (1.0 - np.exp(-np.asarray(spend, dtype=float) / b))


def _r2(convs, fitted):
    convs = np.asarray(convs, dtype=float)
    ss_res = float(np.sum((convs - fitted) ** 2))
    ss_tot = float(np.sum((convs - np.mean(convs)) ** 2))
    return 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0


def _confidence(days, r2, rel_err_b):
    if days < MIN_DAYS or r2 < MIN_R2 or not math.isfinite(rel_err_b):
        return LOW
    if r2 >= 0.75 and rel_err_b <= 0.25:
        return HIGH
    if r2 >= 0.6 and rel_err_b <= 0.5:
        return MED
    return LOW


def fit_adset(spends, convs):
    """Fit one ad set; returns its curve dict. Raises ValueError if unusable."""
    spends = np.asarray(spends, dtype=float)
    convs = np.asarray(convs, dtype=float)
    if len(spends) < MIN_DAYS:
        raise ValueError("need at least %d days of history, got %d" % (MIN_DAYS, len(spends)))
    if np.all(spends <= 0) or np.sum(convs) <= 0:
        raise ValueError("history has no positive spend or no conversions")

    p0 = [max(float(np.max(convs)) * 1.4, 1.0), max(float(np.mean(spends)), 1.0)]
    params, cov = curve_fit(response, spends, convs, p0=p0, maxfev=20000)
    a, b = float(params[0]), float(params[1])
    if not (math.isfinite(a) and math.isfinite(b)) or a <= 0 or b <= 0:
        raise ValueError("fit produced non-finite or non-positive parameters")

    r2 = _r2(convs, response(spends, a, b))
    err_b = math.sqrt(float(cov[1][1]))
    rel_err_b = err_b / b if math.isfinite(err_b) else float("inf")
    days = len(spends)  # distinct calendar dates: read_history dedupes
    conf = _confidence(days, r2, rel_err_b)

    current = float(spends[-1])  # spend on the last date = operating point
    marginal = (a / b) * math.exp(-current / b)
    marginal_cpa = 1.0 / marginal if marginal > 0 else float("inf")
    tail_spend = float(np.sum(spends[-TRAILING_DAYS:]))
    tail_conv = float(np.sum(convs[-TRAILING_DAYS:]))
    trailing_cpa = tail_spend / tail_conv if tail_conv > 0 else None

    return {
        "days": days,
        "a": round(a, 4),
        "b": round(b, 4),
        "r2": round(r2, 4),
        "rel_err_b": round(rel_err_b, 4) if math.isfinite(rel_err_b) else None,
        "confidence": conf,
        "current_spend": round(current, 2),
        "marginal_cpa": round(marginal_cpa, 4),
        "trailing_cpa": round(trailing_cpa, 2) if trailing_cpa is not None else None,
        "trailing_spend": round(tail_spend, 2),
        "cap_spend": round(current * LOW_CAP_FACTOR, 2) if conf == LOW else None,
    }


def fallback_curve(spends, convs, revenues, fallback_cpa):
    """LOW-confidence flat-CPA proxy when the saturating fit is impossible.

    Used for brand-new ad sets (< MIN_DAYS days), failed fits, or histories
    with zero conversions. The CPA is the blended CPA of the ad set's own
    trailing days, or the supplied campaign/account mean when its own
    conversions are zero. Exact math: with s0 = spend on the last date
    (1.0 when s0 <= 0), b = s0 and a = (s0 / cpa) / (1 - exp(-s0 / b)), so
    conv(s0) = s0 / cpa and the predicted CPA at the current spend equals
    `cpa` exactly. Capped at current_spend * 1.20 like every LOW fit.
    Raises ValueError when no CPA exists at all.
    """
    spends = np.asarray(spends, dtype=float)
    convs = np.asarray(convs, dtype=float)
    current = float(spends[-1]) if len(spends) else 0.0
    if not math.isfinite(current) or current <= 0.0:
        current = 1.0
    tail_spend = float(np.sum(spends[-TRAILING_DAYS:]))
    tail_conv = float(np.sum(convs[-TRAILING_DAYS:]))
    own_cpa = tail_spend / tail_conv if tail_conv > 0 else None
    cpa = own_cpa if own_cpa is not None else fallback_cpa
    if cpa is None or not math.isfinite(cpa) or cpa <= 0.0:
        raise ValueError("ad set has no usable CPA: its own conversions and the "
                         "campaign/account means are all zero")
    b = current
    conv_at_cur = current / cpa
    a = conv_at_cur / (1.0 - math.exp(-current / b))
    marginal = (a / b) * math.exp(-current / b)
    marginal_cpa = 1.0 / marginal if marginal > 0 else float("inf")
    tail_rev = float(np.sum(np.asarray(revenues, dtype=float)[-TRAILING_DAYS:]))
    return {
        "days": len(spends),
        "a": round(a, 4),
        "b": round(b, 4),
        "r2": 0.0,
        "rel_err_b": None,
        "confidence": LOW,
        "current_spend": round(current, 2),
        "marginal_cpa": round(marginal_cpa, 4),
        "trailing_cpa": round(own_cpa, 2) if own_cpa is not None else None,
        "trailing_spend": round(tail_spend, 2),
        "cap_spend": round(current * LOW_CAP_FACTOR, 2),
        "aov": round(tail_rev / tail_conv, 2) if tail_conv > 0 else 0.0,
    }


def fit_adset_with_revenue(spends, convs, revenues):
    """fit_adset + an average order value from the trailing window."""
    curve = fit_adset(spends, convs)
    tail_rev = float(np.sum(np.asarray(revenues, dtype=float)[-TRAILING_DAYS:]))
    tail_conv = float(np.sum(np.asarray(convs, dtype=float)[-TRAILING_DAYS:]))
    curve["aov"] = round(tail_rev / tail_conv, 2) if tail_conv > 0 else 0.0
    return curve


def read_history(path=HISTORY):
    """Read the history CSV into per-ad-set series: sorted and deduplicated.

    Rows are sorted by (date, adset) and a duplicate (date, adset) pair keeps
    its LAST occurrence, so every later step (fit, trailing windows, days,
    current_spend) sees one clean series per ad set and the result never
    depends on the file's row order. Dates are ISO (yyyy-mm-dd), so string
    order is calendar order. Every kept row must carry finite, non-negative
    spend and conversions; a bad row is a clear ValueError (fit/allocate
    exit 1), never a silent number.
    """
    if not path.exists():
        raise OSError("%s missing - run examples/make_history.py first" % path.name)
    with path.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise ValueError("history file is empty")
    keyed = {}
    for r in rows:
        keyed[(r["date"], r["adset"])] = r  # duplicate (date, adset): last wins
    order, series, campaign = [], {}, {}
    for r in (keyed[k] for k in sorted(keyed)):
        try:
            spend, conv, rev = float(r["spend"]), float(r["conversions"]), float(r["revenue"])
        except (KeyError, TypeError, ValueError):
            raise ValueError("history row %s ad set %s: spend/conversions/revenue "
                             "is not a number" % (r.get("date"), r.get("adset")))
        if not (math.isfinite(spend) and spend >= 0.0):
            raise ValueError("history row %s ad set %s: spend must be finite and >= 0, "
                             "got %s" % (r.get("date"), r.get("adset"), r["spend"]))
        if not (math.isfinite(conv) and conv >= 0.0):
            raise ValueError("history row %s ad set %s: conversions must be finite and "
                             ">= 0, got %s" % (r.get("date"), r.get("adset"), r["conversions"]))
        if not math.isfinite(rev):
            raise ValueError("history row %s ad set %s: revenue is not finite"
                             % (r.get("date"), r.get("adset")))
        adset = r["adset"]
        if adset not in series:
            order.append(adset)
            series[adset] = {"spend": [], "conv": [], "revenue": []}
            campaign[adset] = r["campaign"]
        series[adset]["spend"].append(spend)
        series[adset]["conv"].append(conv)
        series[adset]["revenue"].append(rev)
    return order, series, campaign


def _blended_cpa(spend_total, conv_total):
    return spend_total / conv_total if conv_total > 0 else None


def fit_all(rows_by_adset, campaign):
    """Fit every ad set; returns the curves.json 'adsets' list (ordered).

    A set the saturating fit cannot handle (< MIN_DAYS days, failed fit,
    zero conversions) falls back to a LOW flat-CPA proxy curve - never a
    crash: its own blended CPA first, then the campaign mean, then the
    account mean.
    """
    camp_s, camp_c = {}, {}
    for adset, s in rows_by_adset.items():
        c = campaign[adset]
        camp_s[c] = camp_s.get(c, 0.0) + float(np.sum(s["spend"]))
        camp_c[c] = camp_c.get(c, 0.0) + float(np.sum(s["conv"]))
    tot_s, tot_c = sum(camp_s.values()), sum(camp_c.values())
    out = []
    for adset in rows_by_adset:
        s = rows_by_adset[adset]
        camp = campaign[adset]
        try:
            curve = fit_adset_with_revenue(s["spend"], s["conv"], s["revenue"])
        except (ValueError, RuntimeError):
            camp_cpa = _blended_cpa(camp_s[camp], camp_c[camp])
            acct_cpa = _blended_cpa(tot_s, tot_c)
            curve = fallback_curve(s["spend"], s["conv"], s["revenue"],
                                   camp_cpa if camp_cpa is not None else acct_cpa)
        out.append({"adset": adset, "campaign": camp, **curve})
    return out


def write_curves(adsets):
    payload = {
        "model": "conv = a * (1 - exp(-spend / b))",
        "currency": "units",
        "source": "examples/history.csv",
        "trailing_days": TRAILING_DAYS,
        "low_cap_factor": LOW_CAP_FACTOR,
        "adsets": adsets,
    }
    CURVES_OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return CURVES_OUT


def main() -> int:
    # Delete any stale curves.json FIRST, before reading or fitting: whether
    # this run fails on bad rows or succeeds, allocate.py must never see
    # yesterday's curves.
    if CURVES_OUT.exists():
        CURVES_OUT.unlink()
    try:
        order, series, campaign = read_history()
    except (OSError, ValueError, RuntimeError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    try:
        adsets = fit_all(series, campaign)
    except (ValueError, RuntimeError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1

    write_curves(adsets)
    n_low = sum(1 for c in adsets if c["confidence"] == LOW)
    n_fb = sum(1 for c in adsets if c.get("rel_err_b") is None
               and c["confidence"] == LOW and c["r2"] == 0.0)
    print("CURVES (model conv = a*(1-exp(-spend/b)), trailing %dd, currency: units)"
          % TRAILING_DAYS)
    header = "%-6s %-7s %4s %8s %8s %7s %7s %-4s %10s %9s %9s %8s" % (
        "adset", "camp", "days", "a", "b", "r2", "err_b%", "conf",
        "cur_spend", "mcpa@cur", "tail_cpa", "cap")
    print(header)
    print("-" * len(header))
    for c in adsets:
        print("%-6s %-7s %4d %8.2f %8.1f %7.4f %7s %-4s %10.2f %9.2f %9s %8s" % (
            c["adset"], c["campaign"], c["days"], c["a"], c["b"], c["r2"],
            "-" if c["rel_err_b"] is None else "%.1f" % (100 * c["rel_err_b"]),
            c["confidence"], c["current_spend"], c["marginal_cpa"],
            "-" if c["trailing_cpa"] is None else "%.2f" % c["trailing_cpa"],
            "-" if c["cap_spend"] is None else "%.2f" % c["cap_spend"]))
    print("CURVES OK: %d fitted, %d LOW (%d flat-CPA fallback; "
          "LOW = <%dd or r2<%.1f; capped at current*%.2f)"
          % (len(adsets), n_low, n_fb, MIN_DAYS, MIN_R2, LOW_CAP_FACTOR))
    print("wrote %s" % CURVES_OUT.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
