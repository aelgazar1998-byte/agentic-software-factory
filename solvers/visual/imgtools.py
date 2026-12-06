"""Shared pixel math for the visual solvers.

Luminance, deterministic k-means dominant colors, RGB->Lab, and per-box
statistics. All functions take/return plain numpy arrays so the solver
scripts stay thin.
"""
import numpy as np
from PIL import Image
from skimage.color import rgb2lab

# Rec. 709 luminance weights (linear approximation on sRGB bytes is fine
# for comparing ads; we never claim colorimetric accuracy here).
_LUMA = np.array([0.2126, 0.7152, 0.0722])


def load_rgb(path):
    """Image file -> HxWx3 uint8 RGB array. Raises ValueError on failure."""
    try:
        with Image.open(path) as img:
            return np.asarray(img.convert("RGB"))
    except (OSError, ValueError) as exc:
        raise ValueError("cannot read image %s: %s" % (path, exc)) from exc


def luminance(rgb):
    """Per-pixel luminance 0..255, same shape as the image minus channels."""
    return rgb.astype(np.float64) @ _LUMA


def kmeans_dominant(rgb, k=5, seed=42, max_iter=30):
    """Deterministic k-means over downsampled pixels.

    Returns (centers RGB ints sorted by share desc, shares).
    """
    img = Image.fromarray(rgb)
    w, h = img.size
    scale = min(1.0, 140.0 / max(w, h))
    small = np.asarray(
        img.resize((max(1, int(w * scale)), max(1, int(h * scale)))),
        dtype=np.float64)
    pixels = small.reshape(-1, 3)
    rng = np.random.default_rng(seed)
    centers = pixels[rng.choice(len(pixels), size=k, replace=False)]
    labels = np.zeros(len(pixels), dtype=int)
    for _ in range(max_iter):
        dists = ((pixels[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
        labels = dists.argmin(axis=1)
        new_centers = []
        for c in range(k):
            members = pixels[labels == c]
            new_centers.append(members.mean(axis=0) if len(members) else centers[c])
        new_centers = np.array(new_centers)
        if np.allclose(new_centers, centers, atol=0.5):
            centers = new_centers
            break
        centers = new_centers
    shares = np.array([(labels == c).mean() for c in range(k)])
    order = np.argsort(-shares)
    return centers[order].round().astype(int), shares[order]


def to_hex(rgb):
    """(r, g, b) ints -> '#rrggbb'."""
    return "#%02x%02x%02x" % tuple(int(v) for v in rgb)


def to_lab(rgb01):
    """RGB 0..1 array (..., 3) -> CIELab via skimage."""
    return rgb2lab(np.asarray(rgb01, dtype=np.float64))


def clamp_box(box, width, height):
    """[x, y, w, h] -> clamped integer box fully inside the canvas."""
    x, y, w, h = box
    x = max(0, min(int(x), width - 1))
    y = max(0, min(int(y), height - 1))
    w = max(1, min(int(w), width - x))
    h = max(1, min(int(h), height - y))
    return x, y, w, h


def box_stats(rgb, box):
    """Mean color and size of one [x, y, w, h] box on an RGB image."""
    height, width = rgb.shape[:2]
    x, y, w, h = clamp_box(box, width, height)
    region = rgb[y:y + h, x:x + w].astype(np.float64)
    mean_rgb = region.reshape(-1, 3).mean(axis=0)
    return {
        "box": [x, y, w, h],
        "size": {"w": w, "h": h},
        "area_share": round((w * h) / (width * height), 4),
        "mean_rgb": [int(v) for v in mean_rgb.round()],
        "mean_hex": to_hex(mean_rgb.round()),
        "mean_lab": [round(float(v), 2)
                     for v in to_lab(mean_rgb.reshape(1, 1, 3) / 255.0)[0, 0]],
    }
