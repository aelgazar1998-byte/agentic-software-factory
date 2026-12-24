#!/usr/bin/env python3
"""make_data.py -- the shop's message sets: 320 practice, 40 validation, 40 locked test.
The same data every run: fixed shapes, fixed filler rule. The locked test uses sentence
shapes that the practice set never uses. Training files carry the exact chat text the
model sees in steps 2 and 8, so training and the exam match word for word."""
import json, os
from prompts import CODES

PRODUCTS = ["zorb kettle", "plim strainer", "krunk knife set", "vello bowl", "snorp peeler",
            "blam board", "qwist toaster", "marn grater", "fible mug set", "drob whisk",
            "kelpan scale", "tavok blender"]
PEOPLE = ["Tamar", "Yorick", "Selva", "Brina", "Osket", "Mave",
          "Doran", "Pella", "Rint", "Suvi", "Kato", "Lems"]
TOWNS = ["Nettleford", "Kravaska", "Dome Hollow", "Pellsville", "Brantmoor", "Skernwick"]


def fill(shape, k):
    v = dict(prod=PRODUCTS[k % 12], name=PEOPLE[(k // 3) % 12], town=TOWNS[k % 6],
             town2=TOWNS[(k + 3) % 6], day=1 + (k * 11) % 28,
             amt="$" + str(19 + 5 * ((k * 13) % 15)), ref="A" + str(1000 + (k * 17) % 9000))
    return shape.format(**v)


def emit(shapes, per_code, k0, seen):
    out = []
    for ci, code in enumerate(CODES):
        n_shapes = len(shapes[code])
        for si, shape in enumerate(shapes[code]):
            for j in range(per_code // n_shapes):
                k = k0 + ci * 1000 + si * 40 + j
                tries = 0
                while True:
                    text = fill(shape, k)
                    if text not in seen:
                        break
                    k += 97
                    tries += 1
                    if tries > 500:
                        raise SystemExit(f"this shape cannot make enough different "
                                         f"messages: {shape}")
                seen.add(text)
                out.append({"text": text, "label": code})
    return out


def dump(path, rows, chat):
    with open(path, "w") as f:
        for r in rows:
            if chat:
                # Plain text: the trainer and the exam both apply the chat template.
                row = {"prompt": SHORT + r["text"], "completion": r["label"]}
            else:
                row = {"text": r["text"], "label": r["label"]}
            f.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    from prompts import SHORT
    shapes = json.load(open("data/shapes.json"))
    empty = [(k, c, i) for k in ("TRAIN", "TEST") for c, a in shapes[k].items()
             for i, x in enumerate(a) if "{" not in x]
    if empty:
        raise SystemExit(f"shapes without a slot (they would repeat): {empty}")
    bad = [c for c in CODES if len(shapes["TRAIN"].get(c, [])) < 2 or len(shapes["TEST"].get(c, [])) < 1]
    if bad:
        raise SystemExit(f"shapes.json is broken for codes: {', '.join(bad)}")
    seen = set()
    train = emit(shapes["TRAIN"], 40, 0, seen)
    some_shapes = {c: shapes["TRAIN"][c][:5] for c in CODES}
    valid = emit(some_shapes, 5, 5000, seen)
    test = emit(shapes["TEST"], 5, 9000, seen)
    os.makedirs("data", exist_ok=True)
    dump("data/train.jsonl", train, True)
    dump("data/valid.jsonl", valid, True)
    dump("data/locked_test.jsonl", test, False)
    print(f"Data written: {len(train)} practice, {len(valid)} validation, {len(test)} locked test.")
