#!/usr/bin/env python3
"""Assign creative tests to weekly slots with CP-SAT (OR-Tools).

Input JSON (see examples/schedule.json):
  days:             list of day names
  slots_per_day:    slots per day
  max_tests_per_day: capacity per day
  tests:            [{id, audience}]

Constraints: every test gets exactly one slot, tests aimed at the same
audience never share a slot, and no day exceeds its capacity.
Prints the SCHEDULE grid. Exit 0 on success, 1 on bad input or if no
schedule exists.
"""
import argparse
import json
import sys

from ortools.sat.python import cp_model


def load(path):
    """Read and validate a schedule JSON file. Raises ValueError."""
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    days = data.get("days")
    if not isinstance(days, list) or not days or not all(isinstance(d, str) for d in days):
        raise ValueError("days must be a non-empty list of names")
    slots = data.get("slots_per_day")
    cap = data.get("max_tests_per_day")
    if not isinstance(slots, int) or slots <= 0:
        raise ValueError("slots_per_day must be a positive integer")
    if not isinstance(cap, int) or cap <= 0:
        raise ValueError("max_tests_per_day must be a positive integer")
    tests = data.get("tests")
    if not isinstance(tests, list) or not tests:
        raise ValueError("tests must be a non-empty list")
    ids = set()
    for t in tests:
        tid = t.get("id")
        if not isinstance(tid, str) or tid in ids:
            raise ValueError("each test needs a unique id")
        ids.add(tid)
        if not isinstance(t.get("audience"), str):
            raise ValueError("test %r needs an audience" % tid)
    if len(tests) > len(days) * slots:
        raise ValueError("more tests than weekly slots")
    return data


def solve(data):
    """Return {test_id: (day, slot)} or raise RuntimeError if infeasible."""
    days, slots_per_day = data["days"], data["slots_per_day"]
    n_slots = len(days) * slots_per_day
    tests = data["tests"]

    model = cp_model.CpModel()
    slot_of = {t["id"]: model.NewIntVar(0, n_slots - 1, t["id"]) for t in tests}
    picks = {}  # (test_id, slot) -> bool
    for t in tests:
        lits = []
        for k in range(n_slots):
            lit = model.NewBoolVar("%s_slot%d" % (t["id"], k))
            picks[(t["id"], k)] = lit
            lits.append(lit)
        model.AddExactlyOne(lits)
        model.Add(slot_of[t["id"]] == sum(k * picks[(t["id"], k)] for k in range(n_slots)))

    # same audience: never the same slot
    for i in range(len(tests)):
        for j in range(i + 1, len(tests)):
            if tests[i]["audience"] == tests[j]["audience"]:
                for k in range(n_slots):
                    model.Add(picks[(tests[i]["id"], k)] + picks[(tests[j]["id"], k)] <= 1)

    # daily capacity
    for d in range(len(days)):
        model.Add(sum(picks[(t["id"], k)]
                      for t in tests
                      for k in range(d * slots_per_day, (d + 1) * slots_per_day))
                  <= data["max_tests_per_day"])

    solver = cp_model.CpSolver()
    # Single worker: the printed schedule must be reproducible run to run.
    solver.parameters.num_workers = 1
    status = solver.Solve(model)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise RuntimeError("no valid schedule exists for these constraints")
    schedule = {}
    for t in tests:
        k = solver.Value(slot_of[t["id"]])
        schedule[t["id"]] = (days[k // slots_per_day], k % slots_per_day)
    return schedule


def verify(schedule, data):
    """Check a schedule against every constraint; returns list of violations."""
    errors = []
    slots_per_day = data["slots_per_day"]
    tests = {t["id"]: t for t in data["tests"]}
    seen = {}
    for tid, (day, slot) in schedule.items():
        if day not in data["days"] or not 0 <= slot < slots_per_day:
            errors.append("%s: bad slot %s/%s" % (tid, day, slot))
            continue
        audience = tests[tid]["audience"]
        key = (day, slot)
        if key in seen:
            if seen[key][1] == audience:
                errors.append("audience %s twice in slot %s/%s (%s, %s)"
                              % (audience, day, slot, seen[key][0], tid))
        else:
            seen[key] = (tid, audience)
    if set(schedule) != set(tests):
        errors.append("not every test is scheduled")
    for d in data["days"]:
        count = sum(1 for day, _ in schedule.values() if day == d)
        if count > data["max_tests_per_day"]:
            errors.append("%s has %d tests (max %d)"
                          % (d, count, data["max_tests_per_day"]))
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("schedule", help="schedule JSON, e.g. examples/schedule.json")
    args = parser.parse_args(argv)
    try:
        data = load(args.schedule)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1

    try:
        schedule = solve(data)
    except RuntimeError as exc:
        print("INFEASIBLE: %s" % exc, file=sys.stderr)
        return 1

    errors = verify(schedule, data)
    if errors:
        print("SCHEDULE INVALID: %s" % "; ".join(errors), file=sys.stderr)
        return 1

    print("SCHEDULE (max %d tests/day, same audience never shares a slot)" % data["max_tests_per_day"])
    width = max(len(t) for t in schedule)
    for d in data["days"]:
        row = []
        for s in range(data["slots_per_day"]):
            names = [tid for tid, (day, slot) in schedule.items()
                     if day == d and slot == s]
            row.append(",".join(names) if names else "-")
        print("%-*s | %s" % (width, d, " | ".join("%-*s" % (width, c) for c in row)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
