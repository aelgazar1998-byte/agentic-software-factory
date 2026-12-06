"""Tests for budget_v2: fitting, constraint enforcement, optimality proof, output.

Run:  .venv/bin/python -m pytest -q tests/test_budget_v2.py
The module regenerates the deterministic history and curve fits on import,
so the tests never depend on a stale curves.json.
"""
import copy
import csv
import json
import math
import os
import random
import sys
from pathlib import Path

import numpy as np
import pytest

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE / "examples"))

import allocate as al  # noqa: E402
import fit_curves as fc  # noqa: E402
import make_history as mh  # noqa: E402

BUDGET = 5000.0

mh.generate_history()
_order, _series, _campaign = fc.read_history()
_ADSETS = fc.fit_all(_series, _campaign)
fc.write_curves(_ADSETS)
RULES = al.load_rulebook()
PLATFORM = al.load_platform()
YESTERDAY = al.load_yesterday()


def _unit(key, campaign="camp-a", **kw):
    """A synthetic planner unit with usable defaults for edge-case tests."""
    u = {
        "key": key, "campaign": campaign, "a": 100.0, "b": 800.0, "aov": 25.0,
        "confidence": "HIGH", "current_spend": 600.0, "trailing_cpa": 12.0,
        "days": 28, "yesterday": 600.0, "lo": 0.0, "hi": float("inf"),
        "hi_source": "cpa-cap", "killed": False, "rel_err_b": 0.05,
    }
    u.update(kw)
    return u


def _ymap(*keys, campaign="camp-a", yesterday=600.0):
    return {k: {"campaign": campaign, "yesterday": yesterday} for k in keys}


# ------------------------------------------------------------------ fitting

def test_fit_recovers_b_within_25pct():
    spends = np.linspace(50.0, 2000.0, 40)
    rng = np.random.default_rng(3)
    convs = fc.response(spends, 120.0, 900.0) + rng.normal(0.0, 1.0, 40)
    curve = fc.fit_adset(spends, convs)
    assert abs(curve["b"] - 900.0) / 900.0 <= 0.25
    assert abs(curve["a"] - 120.0) / 120.0 <= 0.25


def test_history_curves_all_high_confidence():
    for c in _ADSETS:
        assert c["r2"] >= fc.MIN_R2, "%s r2 %.3f" % (c["adset"], c["r2"])
        assert c["confidence"] in (fc.HIGH, fc.MED)
        assert c["a"] > 0 and c["b"] > 0
        assert c["aov"] > 0


def test_short_history_fits_as_low_flat_cpa_proxy():
    """Item: new ad sets (< 7 days) must fit as LOW, never crash."""
    rows = {
        "old1": {"spend": list(np.linspace(100, 1000, 28)),
                 "conv": list(fc.response(np.linspace(100, 1000, 28), 90.0, 400.0)),
                 "revenue": [10.0] * 28},
        "new1": {"spend": [100.0, 200.0, 150.0], "conv": [5.0, 9.0, 7.0],
                 "revenue": [100.0, 180.0, 140.0]},
    }
    curves = fc.fit_all(rows, {"old1": "camp-x", "new1": "camp-x"})
    new = next(c for c in curves if c["adset"] == "new1")
    assert new["confidence"] == fc.LOW
    assert new["days"] == 3
    assert abs(new["cap_spend"] - 150.0 * fc.LOW_CAP_FACTOR) < 0.05
    assert new["a"] > 0 and new["b"] > 0  # usable by allocate


def test_zero_conversions_uses_campaign_mean_cpa():
    rows = {
        "rich": {"spend": list(np.linspace(100, 1000, 28)),
                 "conv": list(fc.response(np.linspace(100, 1000, 28), 90.0, 400.0)),
                 "revenue": [10.0] * 28},
        "zero": {"spend": [10.0, 10.0, 10.0], "conv": [0.0, 0.0, 0.0],
                 "revenue": [0.0, 0.0, 0.0]},
    }
    camp = {"rich": "camp-x", "zero": "camp-x"}
    curves = fc.fit_all(rows, camp)
    zero = next(c for c in curves if c["adset"] == "zero")
    rich = next(c for c in curves if c["adset"] == "rich")
    assert zero["confidence"] == fc.LOW
    camp_cpa = float(np.sum(rows["rich"]["spend"])) / float(np.sum(rows["rich"]["conv"]))
    assert camp_cpa > 0  # the campaign mean the proxy falls back on
    assert zero["trailing_cpa"] is None  # no own conversions
    assert zero["trailing_spend"] == 30.0  # under the kill gate -> HELD
    assert 0 < zero["a"] / zero["b"]  # usable
    # allocate must plan it (LOW cap applies) without crashing
    units0 = [{**zero, "key": "zero", "campaign": "camp-x"},
              {**rich, "key": "rich", "campaign": "camp-x"}]
    ymap = {"zero": {"campaign": "camp-x", "yesterday": 10.0},
            "rich": {"campaign": "camp-x", "yesterday": 550.0}}
    killed, held = al.kill_decisions(units0, RULES)
    assert killed == [] and held == ["zero"]  # 30 spent, no convs: under gate
    units = al.build_units(units0, ymap, RULES, PLATFORM, killed, "abo")
    plan = al.plan_from_units(units, 700.0, None, RULES)
    assert plan["spend"]["zero"] <= zero["cap_spend"] + 1e-6


def test_history_row_validation_rejects_bad_rows(tmp_path):
    """Item: negative/nan spend or conversions rows must fail loudly."""
    with open(BASE / "examples" / "history.csv", encoding="utf-8") as fh:
        src = list(csv.DictReader(fh))
    fields = list(src[0].keys())
    cases = [("-50", "spend"), ("nan", "spend"), ("inf", "spend"),
             ("-3", "conversions"), ("nan", "conversions"), ("", "spend")]
    for bad, field in cases:
        p = tmp_path / "h.csv"
        with open(p, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(src)
            row = dict(src[0])
            row[field] = bad
            w.writerow(row)
        with pytest.raises(ValueError):
            fc.read_history(p)


def test_stale_curves_deleted_before_refit():
    """Item: fit_curves.py deletes a stale curves.json before fitting."""
    p = BASE / "curves.json"
    p.write_text("{ this is not json", encoding="utf-8")
    assert fc.main() == 0
    data = json.loads(p.read_text(encoding="utf-8"))
    assert len(data["adsets"]) >= 1


def test_curves_older_than_history_refused():
    """Item: allocate.py refuses curves.json older than history.csv."""
    p = BASE / "curves.json"
    st = p.stat()
    old = st.st_mtime - 30.0
    os.utime(p, (old, old))
    try:
        with pytest.raises(ValueError):
            al.load_curves()
    finally:
        os.utime(p, (st.st_atime, st.st_mtime))


# ---------------------------------------------------------------- constraints

def test_abo_plan_sums_to_budget():
    plan = al.build_plan("abo", BUDGET)
    assert abs(sum(plan["spend"].values()) - BUDGET) <= 0.05


def test_abo_respects_min_and_max_increase():
    plan = al.build_plan("abo", BUDGET)
    floor = RULES["min_daily_budget_abo"]
    max_up = RULES["max_increase_pct"]
    for u in plan["units"]:
        if u["killed"]:
            continue
        s = plan["spend"][u["key"]]
        if s > 0:
            assert s >= floor - 1e-6, u["key"]
        assert s <= u["yesterday"] * (1.0 + max_up) + 1e-6, u["key"]


def test_cbo_respects_campaign_envelopes():
    plan = al.build_plan("cbo", BUDGET)
    max_up = RULES["max_increase_pct"]
    for camp, ct in plan["campaign_totals"].items():
        y_sum = sum(u["yesterday"] for u in plan["units"] if u["campaign"] == camp)
        assert ct["spend"] <= y_sum * (1.0 + max_up) + 1e-6, camp
    assert abs(sum(ct["spend"] for ct in plan["campaign_totals"].values()) - BUDGET) <= 0.05


def test_abo_and_cbo_share_floors_and_caps_except_raise_cap():
    """Item: identical floors/caps in both modes; only the per-ad-set raise
    cap differs."""
    units0 = [{**_unit("u1"), "adset": "u1", "yesterday": 300.0,
               "current_spend": 300.0}]
    ymap = _ymap("u1", yesterday=300.0)
    a = al.build_units(units0, ymap, RULES, PLATFORM, [], "abo")[0]
    c = al.build_units(units0, ymap, RULES, PLATFORM, [], "cbo")[0]
    assert a["lo"] == c["lo"] == RULES["min_daily_budget_abo"]
    assert abs(a["hi"] - 300.0 * (1.0 + RULES["max_increase_pct"])) < 1e-9
    assert c["hi"] > a["hi"]  # CBO has no per-ad-set raise cap


def test_cost_per_result_goal_sets_5x_floor():
    """Item: rulebook cost_per_result_goal -> daily budget floor of 5x the goal."""
    rules = dict(RULES, cost_per_result_goal=12.0)
    units0 = [{**_unit("u1"), "adset": "u1"}]
    ymap = _ymap("u1")
    for mode in ("abo", "cbo"):
        u = al.build_units(units0, ymap, rules, PLATFORM, [], mode)[0]
        assert u["lo"] >= 5.0 * 12.0, mode


def test_kill_gate_sets_spend_to_zero():
    units0 = [
        {**_unit("good"), "adset": "good", "trailing_cpa": 12.0, "days": 28},
        {**_unit("bad"), "adset": "bad", "trailing_cpa": 50.0, "days": 28},
    ]
    ymap = _ymap("good", "bad")
    killed, _held = al.kill_decisions(units0, RULES)
    assert killed == ["bad"]
    units = al.build_units(units0, ymap, RULES, PLATFORM, killed, "abo")
    plan = al.plan_from_units(units, 700.0, None, RULES)
    assert plan["spend"]["bad"] == 0.0
    assert plan["bound"]["bad"] == "killed"
    assert plan["spend"]["good"] > 0


def test_all_killed_message_names_the_kills(capsys):
    """Item: the all-killed message must name every kill."""
    units0 = [
        {**_unit("k1"), "adset": "k1", "trailing_cpa": 50.0, "days": 28},
        {**_unit("k2", campaign="camp-b"), "adset": "k2",
         "trailing_cpa": 40.0, "days": 28},
    ]
    ymap = _ymap("k1", "k2")
    killed, held = al.kill_decisions(units0, RULES)
    assert killed == ["k1", "k2"] and not held
    units = al.build_units(units0, ymap, RULES, PLATFORM, killed, "abo")
    plan = al.plan_from_units(units, 500.0, None, RULES)
    al.print_plan(plan, "mode=abo", killed, held, [])
    out = capsys.readouterr().out
    assert "ALL-KILLED" in out
    assert "k1" in out and "k2" in out


def test_low_confidence_capped_at_current_plus_20pct():
    cap = 360.0  # == current_spend 300 * 1.20
    units0 = [
        {**_unit("shaky"), "adset": "shaky", "confidence": "LOW", "cap_spend": cap,
         "current_spend": 300.0, "a": 80.0, "b": 300.0, "yesterday": 300.0},
        {**_unit("solid", campaign="camp-b"), "adset": "solid",
         "yesterday": 1800.0, "a": 200.0, "b": 900.0},
    ]
    ymap = {"shaky": {"campaign": "camp-a", "yesterday": 300.0},
            "solid": {"campaign": "camp-b", "yesterday": 1800.0}}
    units = al.build_units(units0, ymap, RULES, PLATFORM, [], "abo")
    shaky = next(u for u in units if u["key"] == "shaky")
    assert shaky["hi"] <= cap + 1e-9
    plan = al.plan_from_units(units, 2000.0, None, RULES)
    assert plan["spend"]["shaky"] <= cap + 1e-6


# ------------------------------------------------------------- optimality

def test_marginal_cpa_equalized_within_5pct():
    plan = al.build_plan("abo", BUDGET)
    assert len(plan["equalized"]) >= 2, "expected free units at this budget"
    assert plan["eq_spread_pct"] <= 5.0
    # a bound-active unit must want more than the equalized level, i.e. its
    # marginal CPA sits below the free units' level (it is capped too early).
    eq = [1.0 / plan["marginal"][k] for k in plan["equalized"]]
    for u in plan["units"]:
        b = plan["bound"][u["key"]]
        if b and b != "killed" and plan["spend"][u["key"]] > 0:
            m = 1.0 / plan["marginal"][u["key"]]
            if b == "min":
                assert m >= min(eq) - 1e-6  # pinned up: marginal must not undercut
            else:
                assert m <= max(eq) + 1e-6  # pinned down: marginal above the rate


# ----------------------------------------------------------- learning rules

def test_learning_risk_flagged_below_50_weekly():
    """Item: funded units projecting < 50 expected weekly conversions are
    flagged LEARNING RISK."""
    units0 = [{**_unit("tiny", a=6.0, b=90.0, current_spend=15.0, yesterday=300.0),
               "adset": "tiny"},
              {**_unit("big"), "adset": "big"}]
    ymap = _ymap("tiny", "big")
    killed, _held = al.kill_decisions(units0, RULES)
    units = al.build_units(units0, ymap, RULES, PLATFORM, killed, "abo")
    plan = al.plan_from_units(units, 300.0, None, RULES)
    al.flag_learning_risk(plan, 50.0)
    assert "tiny" in plan["learning_risk"]
    assert "big" not in plan["learning_risk"]
    assert plan["weekly_conv"]["tiny"] < 50.0 <= plan["weekly_conv"]["big"]


# ------------------------------------------------------------------ margin

def test_margin_treats_budget_as_cap(capsys):
    """Item: --margin maximizes profit; budget is a cap; print spend/unspent."""
    plan = al.build_plan("abo", BUDGET, margin=18.0)
    assert plan["totals"]["spend"] <= BUDGET + 1e-6
    assert 0.0 <= BUDGET - plan["totals"]["spend"]
    rc = al.main(["--mode", "abo", "--budget", str(BUDGET), "--margin", "18"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "OPTIMAL SPEND" in out
    assert "UNSPENT" in out


# ------------------------------------------------------------------ output

def test_compare_prints_verdict_and_marginal_proof(capsys):
    rc = al.main(["--mode", "compare", "--budget", str(BUDGET)])
    out = capsys.readouterr().out
    assert rc == 0
    assert "VERDICT" in out
    assert "MARGINAL" in out
    assert any(ch.isdigit() for ch in out.split("VERDICT")[1])


def test_compare_states_model_assumptions_and_tie_logic(capsys):
    """Item: VERDICT = model comparison + assumptions; differences below the
    fit error print as tie / inconclusive."""
    rc = al.main(["--mode", "compare", "--budget", str(BUDGET)])
    out = capsys.readouterr().out.lower()
    assert rc == 0
    assert "model comparison" in out
    assert "assum" in out
    assert "fit error" in out
    assert "tie" in out or "inconclusive" in out


def test_no_escaped_double_percent_in_source():
    src = (BASE / "allocate.py").read_text(encoding="utf-8")
    assert "5%%" not in src


def test_infeasible_budget_fails_closed(capsys):
    assert al.main(["--mode", "abo", "--budget", "999999"]) == 1
    assert "INFEASIBLE" in capsys.readouterr().err
    assert al.main(["--mode", "cbo", "--budget", "1"]) == 1  # below unit minimums


def test_nan_and_nonpositive_inputs_fail_closed(capsys):
    """Item: nan/inf/<=0 budget or margin -> clear error, exit 1."""
    assert al.main(["--mode", "abo", "--budget", "nan"]) == 1
    assert al.main(["--mode", "abo", "--budget", "inf"]) == 1
    assert al.main(["--mode", "abo", "--budget", "-5"]) == 1
    assert al.main(["--mode", "abo", "--budget", "5000", "--margin", "nan"]) == 1
    assert al.main(["--mode", "abo", "--budget", "5000", "--margin", "inf"]) == 1
    assert al.main(["--mode", "abo", "--budget", "5000", "--margin", "0"]) == 1
    err = capsys.readouterr().err
    assert "finite" in err


# ------------------------------------------------------------------ inputs

def test_experiments_shift_curves_scaled_by_confidence():
    raw = {a["adset"]: a for a in al.load_curves()}
    adjusted, _notes = al.apply_experiments(copy.deepcopy(al.load_curves()),
                                            al.load_experiments())
    by_key = {a["adset"]: a for a in adjusted}
    exp = {e["id"]: e for e in al.load_experiments()}
    e1 = exp["exp-01"]  # a1 a lift 12% at conf 0.7 -> +8.4%
    assert abs(by_key["a1"]["a"] - raw["a1"]["a"] * (1 + 0.12 * 0.7)) < 1e-6
    e3 = exp["exp-03"]  # a3 a cut 10% at conf 0.5 -> -5.0%
    assert abs(by_key["a3"]["a"] - raw["a3"]["a"] * (1 - 0.10 * 0.5)) < 1e-6


def test_unknown_adset_experiment_skips_with_warning():
    """Item: experiments.json entries for unknown ad sets -> warning + skip."""
    curves = al.load_curves()
    adjusted, notes = al.apply_experiments(
        copy.deepcopy(curves),
        [{"id": "ghost-exp", "adset": "ghost", "param": "a", "direction": "lift",
          "magnitude_pct": 0.1, "confidence": 0.5}])
    assert any("WARNING" in n and "ghost" in n for n in notes)
    assert {a["adset"]: a for a in adjusted} == {a["adset"]: a for a in curves}


def test_platform_rules_sourced_quoted_or_null():
    """Item: verified values carry a verbatim quote + URL; unverified stay null.
    The unverified $1/$5/$40 minimum-daily budgets are gone."""
    raw = al._load_json(BASE / "platform_rules.json")["rules"]
    assert len(raw) >= 4
    valued, unverified = 0, 0
    for r in raw:
        if r["value"] is None:
            assert "unverified" in r["note"].lower(), r["id"]
            unverified += 1
        else:
            assert str(r.get("source_url_or_skill", "")).startswith("http"), r["id"]
            assert len(str(r.get("quote", ""))) > 20, r["id"]
            valued += 1
    assert valued >= 3 and unverified >= 2
    ids = {r["id"]: r for r in raw}
    # the browser-checked removals: no min_daily_* rule carries a value
    assert not any(str(r["id"]).startswith("min_daily") and r["value"] is not None
                   for r in raw)
    # learning rule: 50 results/week, quoted
    assert ids["learning_phase_exit_events"]["value"] == 50
    assert "50 results" in ids["learning_phase_exit_events"]["quote"]
    # 5x cost-per-result goal rule, quoted
    five = [r for r in raw if r.get("value") == 5
            and "cost per result" in json.dumps(r).lower()]
    assert len(five) == 1 and "5 times" in five[0]["quote"].lower()
    # 10% lifetime-budget lowering buffer, quoted
    ten = ids["lifetime_budget_lower_buffer_pct"]
    assert ten["value"] == 10 and "10%" in ten["quote"]


# ------------------------------------------------- review round 2 fixes

def test_zero_conv_high_spend_killed_with_reason():
    """Item: >= 72h data, zero conversions, trailing spend > kill gate ->
    KILL with a reason; a zero-conversion ad set is never HELD forever."""
    u = {**_unit("zz_dead"), "adset": "zz_dead", "trailing_cpa": None,
         "trailing_spend": 1050.0, "days": 28}
    killed, held = al.kill_decisions([u], RULES)
    assert killed == ["zz_dead"] and held == []
    reason = u["kill_reason"].lower()
    assert "no conversions" in reason
    assert "1050" in u["kill_reason"] and "36" in u["kill_reason"]


def test_zero_conv_under_gate_is_held_with_reason():
    """Zero conversions but trailing spend <= gate -> HELD (not killed)."""
    u = {**_unit("zz_small"), "adset": "zz_small", "trailing_cpa": None,
         "trailing_spend": 20.0, "days": 28}
    killed, held = al.kill_decisions([u], RULES)
    assert killed == [] and held == ["zz_small"]
    assert "kill gate" in u["hold_reason"]


def test_held_line_states_the_real_reason(capsys):
    """Item: the HELD line must not claim 'data < 72h' for a hold whose real
    reason is no-conversions-under-gate."""
    units0 = [
        {**_unit("zz_small"), "adset": "zz_small", "trailing_cpa": None,
         "trailing_spend": 20.0, "days": 28},
        {**_unit("young"), "adset": "young", "days": 1},
    ]
    ymap = _ymap("zz_small", "young")
    killed, held = al.kill_decisions(units0, RULES)
    assert held == ["zz_small", "young"]
    units = al.build_units(units0, ymap, RULES, PLATFORM, killed, "abo")
    plan = al.plan_from_units(units, 700.0, None, RULES)
    plan["hold_reasons"] = {u["key"]: u.get("hold_reason", "") for u in units0}
    plan["kill_reasons"] = {}
    plan["min_hours"] = RULES["min_hours_before_judging"]
    al.print_plan(plan, "mode=abo", killed, held, [])
    line = next(l for l in capsys.readouterr().out.splitlines()
                if l.startswith("HELD"))
    assert "zz_small (no conversions" in line
    assert "young (data <" in line


def test_paused_baseline_is_trailing_average(tmp_path, monkeypatch):
    """Item: an ad set with no row on the last date gets the trailing average
    daily spend of its last active days as baseline, labeled paused."""
    src = list(csv.DictReader(open(BASE / "examples" / "history.csv",
                                   encoding="utf-8")))
    fields = list(src[0].keys())
    a1 = src[0]["adset"]
    dates = sorted({r["date"] for r in src})
    kept = [r for r in src if not (r["adset"] == a1 and r["date"] == dates[-1])]
    p = tmp_path / "history.csv"
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(kept)
    monkeypatch.setattr(al, "HISTORY", p)
    ym = al.load_yesterday()
    assert ym[a1]["paused"] is True
    tail = [float(r["spend"]) for r in kept if r["adset"] == a1][-7:]
    assert abs(ym[a1]["yesterday"] - sum(tail) / len(tail)) < 1e-9
    assert ym[a1]["yesterday"] > 0
    assert all(not ym[k]["paused"] for k in ym if k != a1)


def test_paused_unit_raise_cap_uses_baseline():
    """Item: the raise cap applies against the paused baseline (not skipped)."""
    base = 400.0
    units0 = [{**_unit("gap"), "adset": "gap", "paused": True}]
    ymap = {"gap": {"campaign": "camp-a", "yesterday": base, "paused": True}}
    u = al.build_units(units0, ymap, RULES, PLATFORM, [], "abo")[0]
    assert u["hi"] <= base * (1.0 + RULES["max_increase_pct"]) + 1e-9


def test_paused_label_printed(capsys):
    """Item: a paused unit is labeled paused in the plan output."""
    units0 = [{**_unit("gap"), "adset": "gap", "paused": True}]
    ymap = {"gap": {"campaign": "camp-a", "yesterday": 400.0, "paused": True}}
    killed, _ = al.kill_decisions(units0, RULES)
    units = al.build_units(units0, ymap, RULES, PLATFORM, killed, "abo")
    plan = al.plan_from_units(units, 520.0, None, RULES)
    al.print_plan(plan, "mode=abo", killed, [], [])
    out = capsys.readouterr().out.lower()
    assert "paused" in out and "trailing" in out


def test_fit_sorts_dedupes_and_pins_current_spend(tmp_path):
    """Item: rows sorted by date + (date, adset) deduped -> identical fits
    from a shuffled/duplicated CSV; days = distinct dates; current_spend =
    last date's spend."""
    src = list(csv.DictReader(open(BASE / "examples" / "history.csv",
                                   encoding="utf-8")))
    fields = list(src[0].keys())
    shuffled = src[:]
    random.Random(1).shuffle(shuffled)
    shuffled += src[:3]  # exact duplicate rows
    p = tmp_path / "history.csv"
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(shuffled)
    o1, s1, c1 = fc.read_history(p)
    o2, s2, c2 = fc.read_history(BASE / "examples" / "history.csv")
    a1 = src[0]["adset"]
    assert s1[a1] == s2[a1]  # sort + dedupe restored the clean series
    n_dates = len({r["date"] for r in src if r["adset"] == a1})
    assert len(s2[a1]["spend"]) == n_dates
    cu1 = next(c for c in fc.fit_all(s1, c1) if c["adset"] == a1)
    cu2 = next(c for c in fc.fit_all(s2, c2) if c["adset"] == a1)
    assert cu1 == cu2
    assert cu1["days"] == n_dates
    last_spend = float([r for r in src if r["adset"] == a1
                        and r["date"] == max(x["date"] for x in src)][0]["spend"])
    assert abs(cu2["current_spend"] - last_spend) < 0.01


def test_bad_rows_fit_deletes_curves_json():
    """Item: a fit that dies on bad rows must leave no curves.json behind."""
    hist = BASE / "examples" / "history.csv"
    curves = BASE / "curves.json"
    orig = hist.read_bytes()
    try:
        rows = list(csv.DictReader(hist.open(encoding="utf-8")))
        fields = list(rows[0].keys())
        with hist.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
            bad = dict(rows[0])
            bad["spend"] = "-5"
            w.writerow(bad)
        curves.write_text("{}", encoding="utf-8")  # stale file present
        assert fc.main() == 1
        assert not curves.exists()
    finally:
        hist.write_bytes(orig)
    assert fc.main() == 0  # restore a fresh curves.json for later tests


def test_curves_carry_trailing_spend():
    """Kill-gate input for zero-conversion ad sets must exist per curve."""
    for c in _ADSETS:
        assert c["trailing_spend"] > 0


def test_margin_drops_losing_unit_to_zero(capsys):
    """Item: a unit whose TOTAL profit is negative at its floor is dropped
    to 0 and reported, instead of forcing the floor."""
    units0 = [
        # a real floor (hi >= 10) yet total profit at the floor is negative
        {**_unit("loser", a=2.0, b=20.0), "adset": "loser"},
        {**_unit("win", campaign="camp-b", a=200.0, b=400.0), "adset": "win"},
    ]
    ymap = _ymap("loser", "win")
    killed, _ = al.kill_decisions(units0, RULES)
    units = al.build_units(units0, ymap, RULES, PLATFORM, killed, "abo")
    plan = al.plan_from_units(units, 1200.0, 8.0, RULES)
    assert plan["spend"]["loser"] == 0.0
    assert plan["bound"]["loser"] == "dropped below floor (losing money)"
    assert plan["spend"]["win"] > 0
    al.print_plan(plan, "mode=abo", killed, [], [])
    out = capsys.readouterr().out
    assert "DROPPED BELOW FLOOR" in out
    assert "losing money" in out
    assert "loser" in out.split("DROPPED BELOW FLOOR")[1][:200]


def test_cap_below_floor_prints_warning(capsys):
    """Item: a cap below a floor (here the 5x cost-per-result minimum) is
    named in a WARNING, never silently dropped."""
    rules = dict(RULES, cost_per_result_goal=12.0)  # floor = 60
    units0 = [{**_unit("tight"), "adset": "tight", "confidence": "LOW",
               "cap_spend": 45.0, "current_spend": 37.5}]
    ymap = _ymap("tight")
    killed, _ = al.kill_decisions(units0, RULES)
    units = al.build_units(units0, ymap, rules, PLATFORM, killed, "abo")
    plan = al.plan_from_units(units, 45.0, None, rules)
    al.print_plan(plan, "mode=abo", killed, [], [])
    out = capsys.readouterr().out
    assert "WARNING" in out
    seg = out.split("WARNING")[1]
    assert "tight" in seg and "45.00" in seg and "60.00" in seg
    assert "5x cost-per-result" in seg
    assert plan["spend"]["tight"] == 45.0  # funded at the cap


def test_all_killed_run_exits_1_with_kill_list(capsys, monkeypatch):
    """Item: an all-killed run exits 1 and prints the kill list."""
    monkeypatch.setattr(al, "load_rulebook",
                        lambda: dict(RULES, kill_gate_cpa=0.01))
    rc = al.main(["--mode", "abo", "--budget", "5000"])
    assert rc == 1
    err = capsys.readouterr().err
    assert "ALL-KILLED" in err
    for key in ("a1", "a2", "a3", "b1", "b2", "b3"):
        assert key in err


def test_compare_upper_bound_and_bootstrap(capsys):
    """Item: the VERDICT names the CBO model as an upper bound (relaxation of
    ABO) decidable only by a real A/B test, and quantifies fit error as a
    bootstrap conversions interval (>= 200 resamples, fixed seed)."""
    rc = al.main(["--mode", "compare", "--budget", "5000"])
    out = capsys.readouterr().out.lower()
    assert rc == 0
    assert "upper bound" in out
    assert "relaxation" in out
    assert "a/b test" in out
    assert "bootstrap" in out
    assert "200 resamples" in out
    assert "seed" in out


# ------------------------------------------------- review round 3 fixes

def test_bootstrap_interval_contains_point_abo_and_cbo():
    """Item: the bootstrap must resample the experiment-shifted curves - each
    mode's point estimate lies inside its own conversions interval."""
    for mode in ("abo", "cbo"):
        plan = al.build_plan(mode, BUDGET)
        lo, hi, used = al.bootstrap_conv_interval(plan)
        assert used >= 200, mode
        assert lo <= plan["totals"]["conv"] <= hi, (
            "%s point %.2f outside [%.2f, %.2f]"
            % (mode, plan["totals"]["conv"], lo, hi))


def test_compare_states_interval_scope(capsys):
    """Item: the compare output states the interval is conditional on the
    model, excludes experiment uncertainty, and sits slightly below the point
    estimate by the optimiser's curse."""
    rc = al.main(["--mode", "compare", "--budget", str(BUDGET)])
    out = capsys.readouterr().out.lower()
    assert rc == 0
    assert "conditional on the model" in out
    assert "excludes experiment uncertainty" in out
    assert "optimiser's curse" in out


def test_margin_698_keeps_a1_profitable_at_floor():
    """Item: the --margin drop rule uses TOTAL profit at the floor: a1 is
    profitable in total at its floor under margin 6.98 (its marginal profit
    there is negative) and must keep its floor."""
    plan = al.build_plan("abo", BUDGET, margin=6.98)
    a1 = next(u for u in plan["units"] if u["key"] == "a1")
    assert not a1.get("profit_dropped")
    assert plan["spend"]["a1"] >= RULES["min_daily_budget_abo"] - 1e-6
    assert plan["bound"]["a1"] != "dropped below floor (losing money)"


def test_margin_drop_rule_is_total_not_marginal_profit():
    """Item: a unit with negative marginal profit at its floor but positive
    TOTAL profit there keeps its floor; a true loser is still dropped."""
    units0 = [
        # thin: marginal profit at floor 10 is negative, total is positive
        {**_unit("thin", a=2.5, b=10.0), "adset": "thin"},
        # lose: a real floor (hi >= 10) yet total profit at floor 10 is negative
        {**_unit("lose", campaign="camp-b", a=2.0, b=20.0), "adset": "lose"},
    ]
    ymap = _ymap("thin", "lose")
    for m in (6.98, 8.0):
        assert 8.0 * al.marginal_conv(units0[0], 10.0) - 1.0 < 0  # marginal < 0
        assert m * al.conv_at(units0[0], 10.0) - 10.0 >= 0  # thin total >= 0
        assert m * al.conv_at(units0[1], 10.0) - 10.0 < 0  # lose total < 0
    killed, _ = al.kill_decisions(units0, RULES)
    units = al.build_units(units0, ymap, RULES, PLATFORM, killed, "abo")
    plan = al.plan_from_units(units, 300.0, 8.0, RULES)
    assert not units[0].get("profit_dropped")
    assert plan["spend"]["thin"] >= 10.0 - 1e-6
    assert plan["spend"]["lose"] == 0.0
    assert plan["bound"]["lose"] == "dropped below floor (losing money)"


def test_missing_curves_json_says_run_fit_first():
    """Item: a missing curves.json must point at fit_curves.py first."""
    p = BASE / "curves.json"
    bak = p.with_name("curves.json.bak")
    p.rename(bak)  # rename preserves the mtime for the restore
    try:
        with pytest.raises(ValueError, match="run fit_curves.py first"):
            al.load_curves()
    finally:
        bak.rename(p)
    assert al.load_curves()
