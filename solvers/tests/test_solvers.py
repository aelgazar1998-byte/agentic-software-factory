"""End-to-end checks for every solver in the toolbox."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "visual"))

import budget_ortools
import compare_ref
import layout_z3
import placement_pysat
import rules_z3
import schedule_cpsat

EXAMPLES = ROOT / "examples"


def _ensure_examples():
    if not (EXAMPLES / "reference.png").exists():
        subprocess.run([sys.executable, str(EXAMPLES / "make_examples.py")], check=True)


# ---------------------------------------------------------------- rules_z3

def test_contradiction_different_actions():
    data = rules_z3.load(EXAMPLES / "rules.json")
    contradictions = rules_z3.find_contradictions(data)
    assert contradictions, "seeded rule set must contain a contradiction"
    action_pairs = [set(c["actions"]) for c in contradictions]
    assert {"kill", "scale"} in action_pairs
    assert {"hold", "scale"} in action_pairs, "hold vs scale is a contradiction too"
    assert all(c["state"] for c in contradictions)


def test_hold_vs_kill_contradiction():
    data = {
        "metrics": {"roas": [0.0, 6.0], "hours_live": [0, 72]},
        "types": {"hours_live": "int"},
        "rules": [
            {"id": "kill_rule", "action": "kill",
             "when": [["roas", "<", 1.0], ["hours_live", ">", 12]]},
            {"id": "hold_rule", "action": "hold",
             "when": [["hours_live", ">=", 24]]},
        ],
    }
    found = rules_z3.find_contradictions(data)
    assert len(found) == 1
    assert set(found[0]["actions"]) == {"kill", "hold"}
    assert found[0]["state"]["hours_live"] >= 24


def test_same_action_not_contradiction():
    data = {
        "metrics": {"roas": [0.0, 6.0]},
        "rules": [
            {"id": "scale_a", "action": "scale", "when": [["roas", ">", 2.0]]},
            {"id": "scale_b", "action": "scale", "when": [["roas", ">", 2.0]]},
        ],
    }
    assert rules_z3.find_contradictions(data) == []


def test_metric_types_from_json():
    data = rules_z3.load(EXAMPLES / "rules.json")
    assert data["types"]["hours_live"] == "int"
    typed = rules_z3._metric_var("hours_live", data["types"])
    untyped = rules_z3._metric_var("roas", {})
    assert typed.is_int(), "hours_live must be an Int per the types map"
    assert not untyped.is_int(), "metrics default to Real"


def test_metric_types_validated(tmp_path):
    bad = tmp_path / "rules.json"
    bad.write_text(json.dumps({
        "metrics": {"roas": [0.0, 6.0]},
        "types": {"roas": "bool"},
        "rules": [{"id": "r", "action": "hold", "when": [["roas", ">", 1.0]]}],
    }), encoding="utf-8")
    with pytest.raises(ValueError):
        rules_z3.load(bad)


def test_gap_found():
    data = rules_z3.load(EXAMPLES / "rules.json")
    gaps = rules_z3.find_gaps(data)
    assert gaps, "seeded rule set must contain an uncovered state"
    assert "state" in gaps[0]


# ---------------------------------------------------------- budget_ortools

def test_allocation_sums_to_budget():
    data = budget_ortools.load(EXAMPLES / "budget.json")
    allocations, skipped, objective = budget_ortools.solve(data)
    assert abs(sum(allocations.values()) - data["daily_budget"]) < 1e-6
    by_id = {c["id"]: c for c in data["campaigns"]}
    for cid, amount in allocations.items():
        assert by_id[cid]["min_daily"] - 1e-6 <= amount <= by_id[cid]["max_daily"] + 1e-6
    assert skipped == ["advantage_plus_broad"]  # CPA 40 > cap 25
    assert objective > 0


def test_all_over_cap_solve_raises():
    data = budget_ortools.load(ROOT / "tests" / "fixtures" / "all_over_cap.json")
    with pytest.raises(RuntimeError, match="no campaign has CPA at or under the cap"):
        budget_ortools.solve(data)


def test_all_over_cap_main_exits_1(capsys):
    rc = budget_ortools.main(["tests/fixtures/all_over_cap.json"])
    err = capsys.readouterr().err
    assert rc == 1
    assert err.startswith("INFEASIBLE: no campaign has CPA at or under the cap 10.00")


def test_unplaceable_budget_exits_1(tmp_path, capsys):
    # cap 15 keeps only the two cheap campaigns, whose minima (100+30) already
    # exceed the 100 budget - the money cannot be placed, so exit 1.
    budget = json.loads((EXAMPLES / "budget.json").read_text())
    budget["daily_budget"], budget["cpa_cap"] = 100.0, 15.0
    path = tmp_path / "tight.json"
    path.write_text(json.dumps(budget), encoding="utf-8")
    rc = budget_ortools.main([str(path)])
    err = capsys.readouterr().err
    assert rc == 1
    assert err.startswith("INFEASIBLE: eligible minimum spends sum to 130.00")


# ------------------------------------------------------------ placement_pysat

def test_placement_gap_found():
    data = placement_pysat.load(EXAMPLES / "placements.json")
    matrix = placement_pysat.build_matrix(data)
    assert "marketplace_feed" in placement_pysat.placement_gaps(matrix)
    assert any(matrix[(c, "reels")] for c in data["creatives"])  # sanity: reels reachable


def test_clause_encoding_shape():
    data = placement_pysat.load(EXAMPLES / "placements.json")
    pool, clauses, pair_var, cover_var = placement_pysat.build_formula(data)
    creatives = list(data["creatives"])
    for (cid, pid), var in pair_var.items():
        reqs = placement_pysat.requirements(
            data["creatives"][cid], data["placements"][pid])
        for name, ok in reqs.items():
            fact = pool.id(("fact", cid, pid, name))
            assert [-var, fact] in clauses, \
                "pair -> requirement-must-hold implication clause missing"
            assert [fact if ok else -fact] in clauses, \
                "measured requirement must be pinned by a unit clause"
    for pid in data["placements"]:
        alo = [-cover_var[pid]] + [pair_var[(c, pid)] for c in creatives]
        assert alo in clauses, "at-least-one-valid-creative clause missing"


def test_clause_cover_core_proves_gap():
    data = placement_pysat.load(EXAMPLES / "placements.json")
    blocked, matrix = placement_pysat.blocked_placements(data)
    assert blocked == ["marketplace_feed"], "UNSAT core must name the blocked placement"
    assert placement_pysat.placement_gaps(matrix) == blocked


def test_clause_fixed_data_covers_all():
    data = placement_pysat.load(EXAMPLES / "placements.json")
    data["placements"]["marketplace_feed"]["max_text_share"] = 0.35
    blocked, matrix = placement_pysat.blocked_placements(data)
    assert blocked == []
    assert matrix[("promo_slideshow", "marketplace_feed")] is True


# ------------------------------------------------------------ schedule_cpsat

def test_schedule_valid():
    data = schedule_cpsat.load(EXAMPLES / "schedule.json")
    schedule = schedule_cpsat.solve(data)
    assert set(schedule) == {t["id"] for t in data["tests"]}
    assert schedule_cpsat.verify(schedule, data) == []


def test_schedule_overloaded_infeasible():
    data = {
        "days": ["mon", "tue", "wed", "thu", "fri", "sat", "sun"],
        "slots_per_day": 2,   # 14 slots, so load() passes...
        "max_tests_per_day": 1,  # ...but capacity is only 7 tests per week
        "tests": [{"id": "t%d" % i, "audience": "a%d" % (i % 3)} for i in range(8)],
    }
    with pytest.raises(RuntimeError):
        schedule_cpsat.solve(data)


# ------------------------------------------------------------------ visual

def test_delta_e_positive_for_candidate():
    _ensure_examples()
    result = compare_ref.compare_images(
        EXAMPLES / "reference.png",
        EXAMPLES / "candidate.png",
        layers_path=EXAMPLES / "candidate_layers.json")
    assert result["dominant_delta_e_mean"] > 0
    assert result["dominant_delta_e_max"] > 0


def test_own_box_per_layer_sampling(tmp_path):
    _ensure_examples()
    spec = json.loads((EXAMPLES / "ref_spec.json").read_text())
    collar = next(l for l in spec["reference_layers"] if l["name"] == "collar")
    collar["box"] = [500, 700, 40, 40]  # inside the dark product photo, on purpose
    spec_path = tmp_path / "spec.json"
    spec_path.write_text(json.dumps(spec), encoding="utf-8")
    result = compare_ref.compare_images(
        EXAMPLES / "reference.png",
        EXAMPLES / "candidate.png",
        layers_path=EXAMPLES / "candidate_layers.json",
        spec_path=spec_path)
    entry = next(e for e in result["layer_color_delta_e"] if e["layer"] == "collar")
    assert entry["ref_box"] == [500, 700, 40, 40], "reference must use its own spec box"
    assert entry["cand_box"] == [370, 440, 180, 90], "candidate must use its own box"
    assert entry["delta_e"] > 5, "dark navy vs near-white collar must show a big delta-E"


def test_whole_image_layer_excluded_from_mean():
    _ensure_examples()
    result = compare_ref.compare_images(
        EXAMPLES / "reference.png",
        EXAMPLES / "candidate.png",
        layers_path=EXAMPLES / "candidate_layers.json",
        spec_path=EXAMPLES / "ref_spec.json")
    entries = result["layer_color_delta_e"]
    background = next(e for e in entries if e["layer"] == "background")
    assert background["scope"] == "whole image"
    per_layer = [e for e in entries if e["scope"] == "layer box"]
    expected = round(sum(e["delta_e"] for e in per_layer) / len(per_layer), 2)
    assert result["layer_color_delta_e_mean"] == expected
    assert all(e["scope"] == "layer box" for e in per_layer)


def test_layout_fails_on_small_logo():
    _ensure_examples()
    spec = layout_z3.load_spec(EXAMPLES / "ref_spec.json")
    candidate = layout_z3.load_candidate(EXAMPLES / "candidate_layers.json")
    results = layout_z3.check(spec, candidate)
    assert "min_logo_px" in results
    assert results["min_logo_px"]["pass"] is False
    assert all(res["pass"] for rid, res in results.items() if rid != "min_logo_px")


# ----------------------------------------------------------------- scripts

def test_run_all_regenerates_only_when_missing():
    script = (ROOT / "run_all.sh").read_text()
    assert "--regen" in script, "run_all.sh must support --regen"
    assert script.count("make_examples.py") == 1
    gen = script.find("make_examples.py")
    guard, done = script.find('"--regen"'), script.find("\nfi", gen)
    assert 0 <= guard < gen < done, "make_examples must sit inside the regen/missing guard"
    if (ROOT / ".venv").exists():  # skipped in bare copies without a virtualenv
        out = subprocess.run(["bash", "run_all.sh"], cwd=ROOT,
                             capture_output=True, text=True, timeout=300)
        assert out.returncode == 0, out.stdout[-300:] + out.stderr[-300:]
        assert "== generating" not in out.stdout, "shipped examples must not be redrawn"


def test_minizinc_dzn_exact_cents():
    text = (ROOT / "minizinc" / "budget.dzn").read_text()

    def arr(name):
        line = next(l for l in text.splitlines() if l.startswith(name + " = ["))
        return [int(v) for v in line.split("[")[1].split("]")[0].split(",")]

    def scalar(name):
        line = next(l for l in text.splitlines() if l.startswith(name + " = "))
        return int(line.split("=")[1].strip().rstrip(";"))

    cpa, weight = arr("cpa_cents"), arr("weight")
    lcm = scalar("lcm_cents")
    assert len(cpa) == len(weight) == scalar("NC")
    assert all(c > 0 for c in cpa), "CPAs stay in integer cents, never rounded away"
    assert all(w * c == lcm for w, c in zip(weight, cpa)), \
        "weights must scale the objective exactly (lcm_cents is a common multiple)"
