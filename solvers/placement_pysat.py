#!/usr/bin/env python3
"""Check creative x placement validity as a SAT problem (PySAT).

Input JSON (see examples/placements.json):
  placements: {id: {aspect: [w, h], aspect_tol, duration_s: [lo, hi],
                    static_ok, requires_captions, safe_zone_text, max_text_share}}
  creatives:  {id: {aspect, duration_s (0 = static image), has_captions,
                    text_in_safe_zone, text_share}}

CNF encoding (build_formula):
  - one Boolean variable per (creative, placement) pair;
  - every measured requirement predicate is pinned by a unit clause
    (true or false - it is data, not something the solver may choose) and
    turned into an implication clause [-pair, fact]: a valid pair must
    satisfy every requirement;
  - one "cover" assumption variable per placement, tied to the pair
    variables by [-cover, pair(c1,p), ..., pair(cn,p)]: cover claims the
    placement keeps at least one valid creative.

A pair is valid iff the solver satisfies its variable under that
assumption. Asking all cover assumptions at once either stays SAT (every
placement is covered) or goes UNSAT, and the UNSAT core names exactly the
placements that cannot be covered - that core IS the proof of a gap.
Prints the PLACEMENT matrix and every placement with no valid creative.
Exit 0 on success, 1 on bad input.
"""
import argparse
import json
import sys

from pysat.formula import IDPool
from pysat.solvers import Glucose3


def load(path):
    """Read and validate a placements JSON file. Raises ValueError."""
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    for kind in ("placements", "creatives"):
        if not isinstance(data.get(kind), dict) or not data[kind]:
            raise ValueError("%s must be a non-empty map" % kind)
    for pid, p in data["placements"].items():
        if not isinstance(p.get("aspect"), list) or len(p["aspect"]) != 2:
            raise ValueError("placement %r needs aspect [w, h]" % pid)
        if not isinstance(p.get("duration_s"), list) or len(p["duration_s"]) != 2:
            raise ValueError("placement %r needs duration_s [lo, hi]" % pid)
        for key in ("static_ok", "requires_captions", "safe_zone_text"):
            if not isinstance(p.get(key), bool):
                raise ValueError("placement %r needs boolean %s" % (pid, key))
        if not isinstance(p.get("max_text_share"), (int, float)):
            raise ValueError("placement %r needs numeric max_text_share" % pid)
    for cid, c in data["creatives"].items():
        if not isinstance(c.get("aspect"), list) or len(c["aspect"]) != 2:
            raise ValueError("creative %r needs aspect [w, h]" % cid)
        if not isinstance(c.get("duration_s"), (int, float)) or c["duration_s"] < 0:
            raise ValueError("creative %r needs duration_s >= 0" % cid)
        for key in ("has_captions", "text_in_safe_zone"):
            if not isinstance(c.get(key), bool):
                raise ValueError("creative %r needs boolean %s" % (cid, key))
        if not isinstance(c.get("text_share"), (int, float)):
            raise ValueError("creative %r needs numeric text_share" % cid)
    return data


def requirements(creative, placement):
    """The concrete requirement checklist of one (creative, placement) pair."""
    cr_w, cr_h = creative["aspect"]
    pl_w, pl_h = placement["aspect"]
    target = pl_w / pl_h
    aspect_ok = abs(cr_w / cr_h - target) <= placement["aspect_tol"] * target
    duration = creative["duration_s"]
    if duration == 0:  # static image creative
        duration_ok = placement["static_ok"]
    else:
        lo, hi = placement["duration_s"]
        duration_ok = lo <= duration <= hi
    captions_ok = (not placement["requires_captions"]) or creative["has_captions"]
    safe_ok = (not placement["safe_zone_text"]) or creative["text_in_safe_zone"]
    text_ok = creative["text_share"] <= placement["max_text_share"]
    return {
        "aspect": aspect_ok,
        "duration": duration_ok,
        "captions": captions_ok,
        "safe_zone": safe_ok,
        "text_share": text_ok,
    }


def build_formula(data):
    """CNF over pair variables, pinned requirement facts, cover assumptions.

    Returns (pool, clauses, pair_var, cover_var) where
      pair_var[(cid, pid)] - Boolean: that pairing is valid,
      cover_var[pid]       - assumption literal: pid has >= 1 valid creative.
    """
    pool = IDPool()
    clauses = []
    pair_var, cover_var = {}, {}
    for pid in data["placements"]:
        cover_var[pid] = pool.id(("cover", pid))
    for cid, creative in data["creatives"].items():
        for pid, placement in data["placements"].items():
            var = pool.id(("pair", cid, pid))
            pair_var[(cid, pid)] = var
            for name, ok in requirements(creative, placement).items():
                fact = pool.id(("fact", cid, pid, name))
                clauses.append([fact if ok else -fact])  # pin the measurement
                clauses.append([-var, fact])  # pair valid -> requirement must HOLD
    for pid in data["placements"]:
        # cover -> at least one valid creative on the placement
        clauses.append([-cover_var[pid]] +
                       [pair_var[(cid, pid)] for cid in data["creatives"]])
    return pool, clauses, pair_var, cover_var


def build_matrix(data):
    """SAT-query every pair; returns {(creative, placement): valid}."""
    _, clauses, pair_var, _ = build_formula(data)
    solver = Glucose3(bootstrap_with=clauses)
    matrix = {}
    for (cid, pid), var in pair_var.items():
        matrix[(cid, pid)] = solver.solve(assumptions=[var])
    solver.delete()
    return matrix


def blocked_placements(data):
    """Ask every cover assumption at once; the UNSAT core names the gaps.

    Returns (core_pids, matrix): core_pids = placements proven uncovered;
    matrix = per-pair validity from assumption solves, as in build_matrix.
    """
    _, clauses, pair_var, cover_var = build_formula(data)
    solver = Glucose3(bootstrap_with=clauses)
    covers = list(cover_var.values())
    covers_ok = solver.solve(assumptions=covers)
    core = solver.get_core() if not covers_ok else []
    blocked = sorted(pid for pid, lit in cover_var.items() if lit in core)
    matrix = {}
    for (cid, pid), var in pair_var.items():
        matrix[(cid, pid)] = solver.solve(assumptions=[var])
    solver.delete()
    return blocked, matrix


def placement_gaps(matrix):
    """Placements where no creative is valid (read off the pair matrix)."""
    by_placement = {}
    for (cid, pid), ok in matrix.items():
        by_placement.setdefault(pid, []).append(ok)
    return sorted(pid for pid, oks in by_placement.items() if not any(oks))


def _report(data, matrix, blocked):
    """Print matrix, the UNSAT-core proof line, and the gap lines."""
    placements = list(data["placements"])
    width = max(len(c) for c in data["creatives"])
    print("PLACEMENT matrix (Y = valid pairing, . = invalid):")
    print("%-*s %s" % (width, "creative", "  ".join("%-*s" % (len(p), p) for p in placements)))
    for cid in data["creatives"]:
        cells = "  ".join(
            "%-*s" % (len(p), "Y" if matrix[(cid, p)] else ".") for p in placements)
        print("%-*s %s" % (width, cid, cells))

    if blocked:
        print("UNSAT core: %s - no creative covers %s (SAT proof of gap)"
              % (", ".join("cover(%s)" % pid for pid in blocked), blocked[0]))
        for pid in placement_gaps(matrix):
            print("PLACEMENT GAP: %s has no valid creative" % pid)
    else:
        print("UNSAT core: none - every placement cover assumption is satisfiable")
        print("PLACEMENT GAP: none - every placement has at least one valid creative")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("placements", help="placements JSON, e.g. examples/placements.json")
    args = parser.parse_args(argv)
    try:
        data = load(args.placements)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1

    blocked, matrix = blocked_placements(data)
    _report(data, matrix, blocked)
    return 0


if __name__ == "__main__":
    sys.exit(main())
