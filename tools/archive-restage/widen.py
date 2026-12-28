"""Archive's standing picture that lies in a wide cell (029's meerkat): its own ground carried on past the
edge, the picture itself untouched. Writes assets/images/archive/<id>-wide.jpg.

    python3 tools/archive-restage/widen.py
"""
import os
import numpy as np
from PIL import Image

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/images/archive/")
RATIO = 1.1  # a hair wider than the cell, which trims it
rng = np.random.default_rng(2)


def ground(edge, width):  # each row's edge tone, smoothed down the picture, with the picture's grain
    rows = edge.mean(axis=1)
    k = 81
    pad = np.pad(rows, ((k // 2, k // 2), (0, 0)), mode="edge")
    smooth = np.stack([np.convolve(pad[:, c], np.ones(k) / k, "valid") for c in range(3)], axis=1)
    grain = rng.normal(0, edge.mean(axis=2).std(axis=1).mean(), (len(rows), width, 1))
    return np.clip(smooth[:, None] + grain, 0, 255)


def widen(src, out, left):  # left: the share of the new ground that goes to the left
    im = np.asarray(Image.open(A + src).convert("RGB")).astype(float)
    h, w = im.shape[:2]
    more = round(h * RATIO) - w
    l = round(more * left)
    parts = [ground(im[:, :12], l), im] + ([ground(im[:, -12:], more - l)] if more > l else [])
    Image.fromarray(np.concatenate(parts, axis=1).round().astype("uint8")).save(A + out, quality=93, subsampling=0)


widen("029-clean.jpg", "029-wide.jpg", 1)  # its tail leaves by the right edge
