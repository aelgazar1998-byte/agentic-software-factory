#!/usr/bin/env python3
"""Generate the example images and layer/spec JSONs used by every solver.

Draws a reference ad PNG and a candidate ad PNG with Pillow. The candidate
has a known warm color shift on every pixel and a smaller logo, so the
visual solvers have real numbers to find. Also writes ref_spec.json (the
reference rules + geometry) and candidate_layers.json (the candidate's
layer boxes). Deterministic: same output on every run.
"""
import copy
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1080, 1350

BACKGROUND = (235, 232, 228)
PRODUCT = (28, 42, 74)
BODY = (38, 56, 98)
COLLAR = (240, 240, 240)
TEXT = (20, 20, 20)
LOGO = (200, 30, 45)
LOGO_TEXT = (245, 245, 245)
HEADLINE = "SUMMER DROP - TEAM TEES"
LOGO_MARK = "TC"

# Candidate shift: warm cast + smaller logo box.
CAND_SHIFT = np.array([18, 6, -14])
REF_LOGO_BOX = [860, 100, 160, 90]
CAND_LOGO_BOX = [880, 110, 90, 70]

REFERENCE_LAYERS = [
    {"name": "background", "z": 0, "box": [0, 0, WIDTH, HEIGHT], "role": "background"},
    {"name": "product_photo", "z": 1, "box": [240, 420, 600, 560], "role": "product"},
    {"name": "garment_body", "z": 2, "box": [260, 440, 560, 520], "role": "garment_body"},
    {"name": "collar", "z": 3, "box": [370, 440, 180, 90], "role": "collar"},
    {"name": "headline", "z": 4, "box": [120, 1060, 840, 120], "role": "text", "font_px": 44},
    {"name": "logo", "z": 5, "box": REF_LOGO_BOX, "role": "logo"},
]

SPEC_RULES = {
    "safe_zone": {"margin_px": 60},
    "min_text_px": 32,
    "text_above_product_z": True,
    "logo_no_text_overlap": True,
    "collar_ratio": {"target": 0.30, "tolerance": 0.08},
    "product_area_share": {"min": 0.15, "max": 0.55},
    "min_logo_px": 120,
    "geometry_tolerance_pct": 12,
}


def _font(size_px):
    return ImageFont.load_default(size=size_px)


def _draw_ad(logo_box):
    """Render one ad as RGB array; layout identical, logo box parameterized."""
    img = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(img)
    draw.rectangle([240, 420, 840, 980], fill=PRODUCT)        # product_photo
    draw.rectangle([260, 440, 820, 960], fill=BODY)           # garment_body
    draw.rectangle([370, 440, 550, 530], fill=COLLAR)         # collar
    draw.text((128, 1085), HEADLINE, fill=TEXT, font=_font(44))
    x, y, w, h = logo_box
    draw.rectangle([x, y, x + w, y + h], fill=LOGO)
    draw.text((x + w // 2 - 24, y + h // 2 - 20), LOGO_MARK,
              fill=LOGO_TEXT, font=_font(36))
    return np.asarray(img)


def make_all(out_dir):
    """Write reference.png, candidate.png, ref_spec.json, candidate_layers.json."""
    ref = _draw_ad(REF_LOGO_BOX)
    cand = np.clip(_draw_ad(CAND_LOGO_BOX).astype(np.int64) + CAND_SHIFT, 0, 255)
    Image.fromarray(ref.astype(np.uint8)).save(os.path.join(out_dir, "reference.png"))
    Image.fromarray(cand.astype(np.uint8)).save(os.path.join(out_dir, "candidate.png"))

    spec = {
        "canvas": {"width": WIDTH, "height": HEIGHT},
        "rules": SPEC_RULES,
        "reference_layers": REFERENCE_LAYERS,
    }
    with open(os.path.join(out_dir, "ref_spec.json"), "w", encoding="utf-8") as fh:
        json.dump(spec, fh, indent=2)
        fh.write("\n")

    cand_layers = copy.deepcopy(REFERENCE_LAYERS)
    for layer in cand_layers:
        if layer["name"] == "logo":
            layer["box"] = CAND_LOGO_BOX
    with open(os.path.join(out_dir, "candidate_layers.json"), "w", encoding="utf-8") as fh:
        json.dump({"canvas": {"width": WIDTH, "height": HEIGHT},
                   "layers": cand_layers}, fh, indent=2)
        fh.write("\n")
    print("WROTE reference.png, candidate.png, ref_spec.json, candidate_layers.json")


def main():
    make_all(os.path.dirname(os.path.abspath(__file__)))


if __name__ == "__main__":
    main()
