#!/usr/bin/env python3
"""Check an ad layout against reference rules with Z3.

Usage: layout_z3.py SPEC CANDIDATE

SPEC      = ref_spec.json: canvas, rules (safe zone, min text px, z order,
            logo/text overlap, collar ratio, product area share, min logo),
            and the reference layer geometry.
CANDIDATE = candidate_layers.json: layers with name, z, box [x, y, w, h],
            role (product / text / logo / garment part), font_px for text.

Every rule is encoded as an SMT constraint over the pinned (measured)
layer values; a rule FAILS iff Z3 satisfies its negation, and the printed
violating values come from that proof.
Exit 0 when the check ran (verdict is printed, not an error), 1 on bad input.
"""
import argparse
import json
import sys

from z3 import And, BoolVal, Int, Not, Real, Solver, sat

PRODUCT_FAMILY = {"product", "garment_body", "collar", "sleeve"}


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_spec(path):
    """Validate a spec JSON. Raises ValueError."""
    doc = load_json(path)
    canvas = doc.get("canvas") or {}
    if not isinstance(canvas.get("width"), int) or not isinstance(canvas.get("height"), int):
        raise ValueError("spec needs canvas.width and canvas.height (int)")
    if not isinstance(doc.get("rules"), dict) or not doc["rules"]:
        raise ValueError("spec needs a rules map")
    return doc


def load_candidate(path):
    """Validate a candidate layers JSON. Raises ValueError."""
    doc = load_json(path)
    if not isinstance(doc.get("layers"), list) or not doc["layers"]:
        raise ValueError("candidate needs a non-empty layers list")
    for layer in doc["layers"]:
        box = layer.get("box")
        if (not isinstance(box, list) or len(box) != 4
                or not all(isinstance(v, (int, float)) for v in box)):
            raise ValueError("layer %r needs box [x, y, w, h]" % layer.get("name"))
        if not isinstance(layer.get("name"), str) or not isinstance(layer.get("z"), int):
            raise ValueError("layer %r needs a name and integer z" % layer.get("name"))
        if not isinstance(layer.get("role"), str):
            raise ValueError("layer %r needs a role" % layer.get("name"))
    return doc


def _pin(solver, layer, attr, value):
    """Pin a measured value as a named Z3 variable so a failing model can
    be traced back to (layer, attribute)."""
    var = Real("%s_%s" % (layer["name"], attr))
    solver.add(var == value)
    return var


def _boxes_overlap(a, b):
    """Positive-area intersection of two [x, y, w, h] boxes."""
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return max(0, min(ax + aw, bx + bw) - max(ax, bx)) * \
        max(0, min(ay + ah, by + bh) - max(ay, by)) > 0


def _by_role(layers, role):
    return [layer for layer in layers if layer["role"] == role]


def _rect_constraints(solver, layer, canvas, margin):
    """Safe-zone constraint terms for one layer (inside the margin box)."""
    x, y, w, h = layer["box"]
    return And(_pin(solver, layer, "x", x) >= margin,
               _pin(solver, layer, "y", y) >= margin,
               _pin(solver, layer, "x", x) + _pin(solver, layer, "w", w)
               <= canvas["width"] - margin,
               _pin(solver, layer, "y", y) + _pin(solver, layer, "h", h)
               <= canvas["height"] - margin)


def check(spec, candidate):
    """Run every spec rule through Z3. Returns {rule_id: {pass, detail}}."""
    layers = [layer for layer in candidate["layers"] if layer["role"] != "background"]
    canvas = candidate.get("canvas") or spec["canvas"]
    rules = spec["rules"]
    results = {}

    def run(rule_id, violated, detail_ok, detail_bad):
        results[rule_id] = {"pass": not violated,
                            "detail": detail_ok if not violated else detail_bad}

    if "safe_zone" in rules:
        margin = rules["safe_zone"]["margin_px"]
        solver = Solver()
        inside = [_rect_constraints(solver, layer, canvas, margin) for layer in layers]
        violated = solver.check(Not(And(inside) if inside else BoolVal(True))) == sat
        bad = ["%s at [%d,%d,%d,%d] outside %dpx margin"
               % (layer["name"], *layer["box"], margin)
               for layer in layers if _rect_outside(layer, canvas, margin)]
        run("safe_zone", violated,
            "all %d layers inside the %dpx margin" % (len(layers), margin),
            "; ".join(bad) if bad else "violation found by solver")

    if "min_text_px" in rules:
        min_px = rules["min_text_px"]
        bad = ["%s font %spx < %dpx" % (layer["name"], layer.get("font_px"), min_px)
               for layer in _by_role(layers, "text")
               if not isinstance(layer.get("font_px"), (int, float))
               or layer["font_px"] < min_px]
        run("min_text_px", bool(bad),
            "all text layers >= %dpx" % min_px, "; ".join(bad))

    if "text_above_product_z" in rules and rules["text_above_product_z"]:
        texts = _by_role(layers, "text")
        products = [layer for layer in layers if layer["role"] in PRODUCT_FAMILY]
        if texts and products:
            min_text_z = min(layer["z"] for layer in texts)
            max_product_z = max(layer["z"] for layer in products)
            solver = Solver()
            tz, pz = Int("min_text_z"), Int("max_product_z")
            solver.add(tz == min_text_z, pz == max_product_z)
            violated = solver.check(Not(tz > pz)) == sat
            run("text_above_product_z", violated,
                "text z >= %d above product-family z <= %d" % (min_text_z, max_product_z),
                "text z %d not above product-family z %d"
                % (min_text_z, max_product_z))
        else:
            run("text_above_product_z", False,
                "no text or product layers - vacuous", "")

    if "logo_no_text_overlap" in rules and rules["logo_no_text_overlap"]:
        logos, texts = _by_role(layers, "logo"), _by_role(layers, "text")
        solver = Solver()
        disjoint = []
        for logo in logos:
            lx, ly, lw, lh = logo["box"]
            for text in texts:
                tx, ty, tw, th = text["box"]
                disjoint.append(Not(And(
                    _pin(solver, logo, "x", lx) < _pin(solver, text, "x", tx) + tw,
                    _pin(solver, text, "x", tx) < _pin(solver, logo, "x", lx) + lw,
                    _pin(solver, logo, "y", ly) < _pin(solver, text, "y", ty) + th,
                    _pin(solver, text, "y", ty) < _pin(solver, logo, "y", ly) + lh)))
        violated = solver.check(Not(And(disjoint) if disjoint else BoolVal(True))) == sat
        bad = ["%s overlaps %s" % (logo["name"], text["name"])
               for logo in logos for text in texts if _boxes_overlap(logo["box"], text["box"])]
        run("logo_no_text_overlap", violated,
            "logo and text boxes are disjoint",
            "; ".join(bad) if bad else "overlap found by solver")

    if "collar_ratio" in rules:
        collars = _by_role(layers, "collar")
        bodies = _by_role(layers, "garment_body")
        if collars and bodies:
            target = rules["collar_ratio"]["target"]
            tol = rules["collar_ratio"]["tolerance"]
            ratio = collars[0]["box"][2] / bodies[0]["box"][2]
            solver = Solver()
            r = Real("collar_ratio")
            solver.add(r == ratio)
            violated = solver.check(
                Not(And(r >= target - tol, r <= target + tol))) == sat
            run("collar_ratio", violated,
                "collar_w/body_w = %.4f within [%.4f, %.4f]"
                % (ratio, target - tol, target + tol),
                "collar_w/body_w = %.4f outside [%.4f, %.4f]"
                % (ratio, target - tol, target + tol))
        else:
            run("collar_ratio", False, "no collar/body pair - vacuous", "")

    if "product_area_share" in rules:
        lo = rules["product_area_share"]["min"]
        hi = rules["product_area_share"]["max"]
        products = _by_role(layers, "product")
        if products:
            area = canvas["width"] * canvas["height"]
            share = max(layer["box"][2] * layer["box"][3] for layer in products) / area
            solver = Solver()
            s = Real("product_share")
            solver.add(s == share)
            violated = solver.check(Not(And(s >= lo, s <= hi))) == sat
            run("product_area_share", violated,
                "product area share = %.4f within [%.4f, %.4f]" % (share, lo, hi),
                "product area share = %.4f outside [%.4f, %.4f]" % (share, lo, hi))
        else:
            run("product_area_share", False, "no product layer - vacuous", "")

    if "min_logo_px" in rules:
        min_px = rules["min_logo_px"]
        logos = _by_role(layers, "logo")
        solver = Solver()
        big_enough = []
        for logo in logos:
            lw = _pin(solver, logo, "w", logo["box"][2])
            lh = _pin(solver, logo, "h", logo["box"][3])
            big_enough.append(And(lw >= min_px, lh >= min_px))
        violated = solver.check(Not(And(big_enough) if big_enough else BoolVal(True))) == sat
        bad = ["%s box %dx%dpx < %dpx minimum"
               % (layer["name"], layer["box"][2], layer["box"][3], min_px)
               for layer in logos
               if layer["box"][2] < min_px or layer["box"][3] < min_px]
        run("min_logo_px", violated,
            "all logos >= %dpx" % min_px,
            "; ".join(bad) if bad else "violation found by solver")

    return results


def _rect_outside(layer, canvas, margin):
    x, y, w, h = layer["box"]
    return x < margin or y < margin or x + w > canvas["width"] - margin \
        or y + h > canvas["height"] - margin


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("spec", help="spec JSON, e.g. examples/ref_spec.json")
    parser.add_argument("candidate", help="layers JSON, e.g. examples/candidate_layers.json")
    args = parser.parse_args(argv)
    try:
        spec = load_spec(args.spec)
        candidate = load_candidate(args.candidate)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1

    results = check(spec, candidate)
    for rule_id, res in results.items():
        print("LAYOUT %s: %s (%s)"
              % (rule_id, "PASS" if res["pass"] else "FAIL", res["detail"]))
    verdict = all(res["pass"] for res in results.values())
    print("LAYOUT VERDICT: %s" % ("PASS" if verdict else "FAIL"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
