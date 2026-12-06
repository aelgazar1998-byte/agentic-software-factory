#!/usr/bin/env python3
"""Prove CONTRADICTION and GAP in an ad-rule set with Z3 SMT.

Input JSON (see examples/rules.json):
  metrics: {name: [low, high]} - the valid domain of every metric
  rules:   [{id, action, when: [[metric, op, value], ...]}]

CONTRADICTION = a valid metric state where two rules with DIFFERENT actions
(kill / hold / scale - any two of them) both fire; the solver prints the
state as a counterexample. GAP = a valid metric state where no rule fires
at all.

Metric kinds: optional "types" map {metric: "int" | "real"}; metrics not
named there default to "real".

Exit codes: 0 = proof produced, 1 = bad input.
"""
import argparse
import json
import sys

from z3 import (And, BoolVal, Int, Not, Or, Real, Solver, sat)

OP_FUNCS = {
    "<": lambda v, x: v < x,
    ">": lambda v, x: v > x,
    "<=": lambda v, x: v <= x,
    ">=": lambda v, x: v >= x,
    "==": lambda v, x: v == x,
}
OP_NAMES = {"<": "less than", ">": "greater than", "<=": "at most",
            ">=": "at least", "==": "equal to"}
METRIC_TYPES = ("int", "real")


def load(path):
    """Read and validate a rules JSON file. Raises ValueError on bad input."""
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    metrics = data.get("metrics")
    rules = data.get("rules")
    if not isinstance(metrics, dict) or not metrics:
        raise ValueError("metrics must be a non-empty {name: [low, high]} map")
    for name, bounds in metrics.items():
        if (not isinstance(bounds, list) or len(bounds) != 2
                or not all(isinstance(b, (int, float)) for b in bounds)
                or bounds[0] > bounds[1]):
            raise ValueError("metric %r needs bounds [low, high]" % name)
    types = data.get("types", {})
    if not isinstance(types, dict):
        raise ValueError('types must be a {metric: "int"|"real"} map')
    for name, kind in types.items():
        if name not in metrics:
            raise ValueError("types names unknown metric %r" % name)
        if kind not in METRIC_TYPES:
            raise ValueError("metric %r has type %r, expected int or real"
                             % (name, kind))
    if not isinstance(rules, list) or not rules:
        raise ValueError("rules must be a non-empty list")
    for rule in rules:
        if not isinstance(rule.get("id"), str) or not isinstance(rule.get("action"), str):
            raise ValueError("every rule needs id and action")
        when = rule.get("when")
        if not isinstance(when, list):
            raise ValueError("rule %r needs when: [[metric, op, value], ...]" % rule["id"])
        for cond in when:
            if (not isinstance(cond, list) or len(cond) != 3
                    or cond[0] not in metrics or cond[1] not in OP_FUNCS):
                raise ValueError("rule %r has bad condition %r" % (rule["id"], cond))
    return data


def _metric_var(name, types):
    """Int for metrics typed "int" in the JSON, Real for everything else."""
    return Int(name) if types.get(name) == "int" else Real(name)


def _domain_constraints(data):
    types = data.get("types", {})
    cons = []
    for name, (low, high) in data["metrics"].items():
        var = _metric_var(name, types)
        cons.append(var >= low)
        cons.append(var <= high)
    return And(cons)


def _rule_condition(data, rule):
    types = data.get("types", {})
    cons = []
    for metric, op, value in rule["when"]:
        cons.append(OP_FUNCS[op](_metric_var(metric, types), value))
    return And(cons) if cons else BoolVal(True)


def _state_from_model(data, model):
    types = data.get("types", {})
    state = {}
    for name in data["metrics"]:
        value = model.eval(_metric_var(name, types), model_completion=True)
        try:
            num = value.numerator_as_long() / value.denominator_as_long()
        except AttributeError:
            num = float(value.as_string())
        state[name] = int(num) if types.get(name) == "int" else round(num, 4)
    return state


def _fmt_state(state):
    return ", ".join("%s=%s" % (k, v) for k, v in state.items())


def find_contradictions(data):
    """All pairs of rules with different actions that can fire together."""
    out = []
    domain = _domain_constraints(data)
    rules = data["rules"]
    for i in range(len(rules)):
        for j in range(i + 1, len(rules)):
            r1, r2 = rules[i], rules[j]
            if r1["action"] == r2["action"]:
                continue  # same action - firing together is not a conflict
            solver = Solver()
            solver.add(domain)
            solver.add(_rule_condition(data, r1))
            solver.add(_rule_condition(data, r2))
            if solver.check() == sat:
                state = _state_from_model(data, solver.model())
                out.append({"rules": [r1["id"], r2["id"]],
                            "actions": [r1["action"], r2["action"]],
                            "state": state})
    return out


def find_gaps(data):
    """Valid states that no rule covers (up to one counterexample)."""
    domain = _domain_constraints(data)
    fired = Or(*[_rule_condition(data, r) for r in data["rules"]])
    solver = Solver()
    solver.add(domain)
    solver.add(Not(fired))
    if solver.check() == sat:
        return [{"state": _state_from_model(data, solver.model())}]
    return []


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("rules", help="rules JSON file, e.g. examples/rules.json")
    args = parser.parse_args(argv)
    try:
        data = load(args.rules)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1

    contradictions = find_contradictions(data)
    if contradictions:
        for c in contradictions:
            print("CONTRADICTION: %s(%s) vs %s(%s)" % (
                c["rules"][0], c["actions"][0], c["rules"][1], c["actions"][1]))
            print("  counterexample state: %s" % _fmt_state(c["state"]))
    else:
        print("CONTRADICTION: none - no two different actions can fire together")

    gaps = find_gaps(data)
    if gaps:
        for g in gaps:
            print("GAP: no rule covers state %s" % _fmt_state(g["state"]))
    else:
        print("GAP: none - the rules cover the whole valid domain")
    return 0


if __name__ == "__main__":
    sys.exit(main())
