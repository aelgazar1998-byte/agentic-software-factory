#!/usr/bin/env python3
"""Generate 28 days of synthetic ad-set history with diminishing returns.

Writes examples/history.csv (date,campaign,adset,spend,conversions,revenue)
for 2 campaigns x 3 ad sets over 28 fixed days. Daily conversions follow

    conv = a * (1 - exp(-spend / b)) + noise

so every ad set saturates: early dollars convert better than late ones.
The draw is seeded, so the file is byte-for-byte reproducible, and the true
(a, b) per ad set are printed so fitted curves can be judged against
ground truth.

Currency is a generic unit; no real account, client or campaign is implied.
"""
from __future__ import annotations

import csv
from datetime import date, timedelta
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
OUT = BASE / "history.csv"

SEED = 7
N_DAYS = 28
START = date(2026, 11, 8)  # fixed 28-day window ending 2026-12-05: reproducible

# a: asymptotic daily conversions; b: spend that buys ~63% of a (saturation
# speed); aov: revenue per conversion; base: mid daily spend.
TRUE_PARAMS = {
    "a1": {"campaign": "camp-a", "a": 120.0, "b": 900.0, "aov": 26.0, "base": 640.0},
    "a2": {"campaign": "camp-a", "a": 105.0, "b": 1100.0, "aov": 31.0, "base": 720.0},
    "a3": {"campaign": "camp-a", "a": 70.0, "b": 600.0, "aov": 22.0, "base": 500.0},
    "b1": {"campaign": "camp-b", "a": 150.0, "b": 1300.0, "aov": 28.0, "base": 900.0},
    "b2": {"campaign": "camp-b", "a": 90.0, "b": 520.0, "aov": 24.0, "base": 560.0},
    "b3": {"campaign": "camp-b", "a": 140.0, "b": 1500.0, "aov": 35.0, "base": 1030.0},
}

NOISE_SD = 1.0          # observation noise on daily conversions
SPEND_JITTER = 0.35     # days 1..27 spend varies +/-35% around BASE_FACTOR*base
BASE_FACTOR = 0.85      # mean operating level of the first 27 days
REVENUE_JITTER = 0.05   # revenue varies +/-5% around conversions * aov

COLUMNS = ["date", "campaign", "adset", "spend", "conversions", "revenue"]


def generate_history():
    """Return the history rows and write examples/history.csv. Deterministic."""
    rng = np.random.default_rng(SEED)
    rows = []
    for day in range(N_DAYS):
        d = (START + timedelta(days=day)).isoformat()
        for adset, p in TRUE_PARAMS.items():
            # Yesterday (last day) sits exactly at base so the daily-raise cap
            # stays feasible for a plan up to ~30% above total base spend.
            factor = 1.0 if day == N_DAYS - 1 else BASE_FACTOR + rng.uniform(-SPEND_JITTER, SPEND_JITTER)
            spend = p["base"] * factor
            true_conv = p["a"] * (1.0 - np.exp(-spend / p["b"]))
            conv = max(0.0, true_conv + rng.normal(0.0, NOISE_SD))
            revenue = conv * p["aov"] * (1.0 + rng.uniform(-REVENUE_JITTER, REVENUE_JITTER))
            rows.append({
                "date": d,
                "campaign": p["campaign"],
                "adset": adset,
                "spend": round(spend, 2),
                "conversions": round(conv, 2),
                "revenue": round(revenue, 2),
            })
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main() -> int:
    rows = generate_history()
    print("HISTORY: wrote %s (%d rows = %d days x %d ad sets, seed %d)"
          % (OUT.name, len(rows), N_DAYS, len(TRUE_PARAMS), SEED))
    for adset, p in TRUE_PARAMS.items():
        print("TRUE %s campaign=%s a=%.1f b=%.1f" % (adset, p["campaign"], p["a"], p["b"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
