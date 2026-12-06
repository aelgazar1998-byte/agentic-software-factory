#!/usr/bin/env python3
"""Measure an ad image: numbers from pixels, printed as MEASURE JSON.

Usage: measure.py IMAGE [--layers layers.json]

Reports width, height, aspect, mean luminance, contrast (luminance std),
dominant colors (deterministic k-means, hex + CIELab + share), and, when a
layers JSON gives boxes ([x, y, w, h] with name/z/role/font_px), per-layer
size, area share, mean color and Lab.
Exit 0 on success, 1 on bad input.
"""
import argparse
import json
import sys

from imgtools import box_stats, kmeans_dominant, load_rgb, luminance, to_lab


def load_layers(path):
    """Read a layers JSON ({canvas, layers}) or raise ValueError."""
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    if not isinstance(doc.get("layers"), list):
        raise ValueError("layers file needs a layers list")
    for layer in doc["layers"]:
        box = layer.get("box")
        if not isinstance(box, list) or len(box) != 4:
            raise ValueError("layer %r needs box [x, y, w, h]" % layer.get("name"))
        if not isinstance(layer.get("name"), str) or not isinstance(layer.get("z"), int):
            raise ValueError("layer needs a name and integer z order")
    return doc


def measure(image_path, layers_path=None):
    """Build the full measurement dict for one image (and optional layers)."""
    rgb = load_rgb(image_path)
    height, width = rgb.shape[:2]
    lum = luminance(rgb)
    centers, shares = kmeans_dominant(rgb, k=5)
    result = {
        "file": str(image_path),
        "width": width,
        "height": height,
        "aspect": round(width / height, 4),
        "mean_luminance": round(float(lum.mean()), 2),
        "contrast_std": round(float(lum.std()), 2),
        "dominant_colors": [
            {
                "hex": "#%02x%02x%02x" % tuple(center),
                "lab": [round(float(v), 2) for v in
                        to_lab(center.reshape(1, 1, 3) / 255.0)[0, 0]],
                "share": round(float(share), 4),
            }
            for center, share in zip(centers, shares)
        ],
        "layers": [],
    }
    if layers_path:
        doc = load_layers(layers_path)
        for layer in doc["layers"]:
            stats = box_stats(rgb, layer["box"])
            result["layers"].append({
                "name": layer["name"],
                "z": layer["z"],
                "role": layer.get("role"),
                "font_px": layer.get("font_px"),
                **stats,
            })
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("image", help="image file, e.g. examples/reference.png")
    parser.add_argument("--layers", help="layers JSON with boxes (optional)")
    args = parser.parse_args(argv)
    try:
        result = measure(args.image, args.layers)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    print("MEASURE " + json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
