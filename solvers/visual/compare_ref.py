#!/usr/bin/env python3
"""Diff a candidate ad against the reference: REF_DIFF JSON.

Usage: compare_ref.py REF CAND [--layers layers.json] [--spec ref_spec.json]

Compares dominant colors (CIEDE2000 via scikit-image), whole-image
luminance, per-layer mean colors, and - with --spec - layer size/ratio
diffs against the spec geometry tolerance.

Per-layer delta-E samples each layer from its OWN box in each image: the
reference at the spec's reference_layers box, the candidate at the layers
file's box. Without a spec the reference falls back to the candidate's
boxes and says so. A background layer spanning the whole canvas is labeled
"whole image" and excluded from layer_color_delta_e_mean (it would dilute
every per-layer number).
Exit 0 on success, 1 on bad input.
"""
import argparse
import json
import os
import sys

import numpy as np
from skimage.color import deltaE_ciede2000

from imgtools import box_stats, kmeans_dominant, load_rgb, luminance, to_lab

DEFAULT_K = 5


def _dominant_labs(rgb, k=DEFAULT_K):
    centers, shares = kmeans_dominant(rgb, k=k)
    labs = to_lab(centers.reshape(-1, 1, 3) / 255.0).reshape(-1, 3)
    return centers, shares, labs


def _nearest_delta_e(labs_ref, labs_cand):
    """For each ref color, the delta-E to the nearest candidate color."""
    if len(labs_ref) == 0 or len(labs_cand) == 0:
        return []
    matrix = deltaE_ciede2000(labs_ref[:, None, :], labs_cand[None, :, :])
    return [round(float(v), 2) for v in matrix.min(axis=1)]


def _is_whole_image(layer, width, height):
    """True when a layer's box spans the full canvas (or is role=background):
    its delta-E is a whole-image number, not a per-layer one."""
    role = layer.get("role")
    if role == "background":
        return True
    x, y, w, h = layer["box"]
    return x <= 0 and y <= 0 and w >= width and h >= height


def compare_images(ref_path, cand_path, layers_path=None, spec_path=None):
    """Build the REF_DIFF dict; raises ValueError on unreadable input."""
    ref = load_rgb(ref_path)
    cand = load_rgb(cand_path)
    _, _, labs_ref = _dominant_labs(ref)
    _, _, labs_cand = _dominant_labs(cand)
    deltas = _nearest_delta_e(labs_ref, labs_cand)
    result = {
        "reference": str(ref_path),
        "candidate": str(cand_path),
        "dominant_delta_e": deltas,
        "dominant_delta_e_mean": round(float(np.mean(deltas)), 2) if deltas else None,
        "dominant_delta_e_max": round(float(np.max(deltas)), 2) if deltas else None,
        "luminance_diff": round(
            abs(float(luminance(ref).mean()) - float(luminance(cand).mean())), 2),
        "layer_color_delta_e": [],
        "geometry_diffs": [],
    }

    spec = None
    if spec_path:
        with open(spec_path, encoding="utf-8") as fh:
            spec = json.load(fh)
    cand_layers = None
    if layers_path:
        with open(layers_path, encoding="utf-8") as fh:
            cand_layers = {l["name"]: l for l in json.load(fh)["layers"]}
        ref_layers = ({l["name"]: l for l in spec.get("reference_layers", [])}
                      if spec else {})
        height, width = ref.shape[:2]
        layer_entries = []
        for name, cand_layer in cand_layers.items():
            ref_layer = ref_layers.get(name)
            # each image is sampled from its OWN box for this layer
            ref_box = ref_layer["box"] if ref_layer else cand_layer["box"]
            cand_box = cand_layer["box"]
            ref_stats = box_stats(ref, ref_box)
            cand_stats = box_stats(cand, cand_box)
            de = deltaE_ciede2000(
                np.array(ref_stats["mean_lab"], dtype=np.float64).reshape(1, 1, 3),
                np.array(cand_stats["mean_lab"], dtype=np.float64).reshape(1, 1, 3))[0, 0]
            whole = (_is_whole_image(cand_layer, width, height)
                     or (ref_layer is not None
                         and _is_whole_image(ref_layer, width, height)))
            layer_entries.append({
                "layer": name,
                "scope": "whole image" if whole else "layer box",
                "ref_box": list(ref_box),
                "cand_box": list(cand_box),
                "delta_e": round(float(de), 2),
                "ref_hex": ref_stats["mean_hex"],
                "cand_hex": cand_stats["mean_hex"],
            })
        per_layer = [e["delta_e"] for e in layer_entries
                     if e["scope"] == "layer box"]
        result["layer_box_source"] = (
            "reference: spec reference_layers; candidate: layers file"
            if spec else
            "reference: candidate boxes (no spec given); candidate: layers file")
        result["layer_color_delta_e"] = layer_entries
        result["layer_color_delta_e_mean"] = (
            round(float(np.mean(per_layer)), 2) if per_layer else None)

    if spec and cand_layers:
        ref_layers = {l["name"]: l for l in spec.get("reference_layers", [])}
        tol_pct = spec.get("rules", {}).get("geometry_tolerance_pct", 10)
        for name, ref_layer in ref_layers.items():
            cand_layer = cand_layers.get(name)
            if cand_layer is None:
                result["geometry_diffs"].append({"layer": name, "missing": True})
                continue
            rw, rh = ref_layer["box"][2:]
            cw, ch = cand_layer["box"][2:]
            size_diff_pct = round(abs(cw * ch - rw * rh) / (rw * rh) * 100.0, 2)
            ratio_diff = round(abs(cw / ch - rw / rh), 4)
            result["geometry_diffs"].append({
                "layer": name,
                "size_diff_pct": size_diff_pct,
                "ratio_diff": ratio_diff,
                "exceeds_tolerance": size_diff_pct > tol_pct,
                "tolerance_pct": tol_pct,
            })
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("reference", help="reference image, e.g. examples/reference.png")
    parser.add_argument("candidate", help="candidate image, e.g. examples/candidate.png")
    parser.add_argument("--layers",
                        help="layers JSON with boxes (default: candidate_layers.json "
                             "next to the candidate image)")
    parser.add_argument("--spec", help="ref_spec.json for geometry diffs")
    args = parser.parse_args(argv)
    layers_path = args.layers or os.path.join(
        os.path.dirname(os.path.abspath(args.candidate)), "candidate_layers.json")
    try:
        result = compare_images(args.reference, args.candidate, layers_path, args.spec)
    except (OSError, ValueError, json.JSONDecodeError, KeyError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    print("REF_DIFF " + json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
