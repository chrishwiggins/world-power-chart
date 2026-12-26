#!/usr/bin/env python3.11
"""Compare digitized widths with the shares printed on the original, and the
rendered PNG with the original image.

usage: check.py datdir original.jpg replica.png
"""
import csv
import sys

import numpy as np
from PIL import Image

from render import S, YEARS


def y_of(year):
    """Pixel row for a year (negative = BC), piecewise linear in the axis."""
    ys, xs = [], []
    for y, label in YEARS:
        n = float(label.replace(",", "").replace("AD ", "").replace(" BC", ""))
        xs.append(-n if "BC" in label else n)
        ys.append(y * S)
    return float(np.interp(year, xs, ys))


# printed label, year, printed percent, band
CALLOUTS = [
    ("Persia", -500, 27, "Persia"),
    ("Alexander and heirs", -250, 19, "Greece"),
    ("Han", 1, 25, "China"),
    ("Rome", 117, 34, "Rome and Byzantium"),
    ("Sasanian", 500, 11, "Persia"),
    ("Caliphate", 750, 24, "Mesopotamia and Middle East"),
    ("Mongols", 1300, 31, "Central Asia"),
    ("Spain (all Europe)", 1580, 19, "Western Europe"),
    ("Ottomans", 1580, 10, "Mesopotamia and Middle East"),
    ("Mughals", 1700, 17, "India"),
    ("Russia", 1750, 12, "Russia and steppe"),
    ("Qing", 1820, 24, "China"),
    ("British Empire", 1913, 20, "Britain"),
    ("European imperialism", 1913, 31, "Western Europe"),
    ("US and Canada", 1950, 30, "United States"),
    ("Japan and Korea", 1994, 17, "Japan and Korea"),
    ("US and Canada", 2024, 28, "United States"),
    ("Europe", 2024, 18, "Western Europe"),
    ("China", 2024, 18, "China"),
]


def main(datdir, original, replica):
    with open(f"{datdir}/bands.csv") as f:
        rows = list(csv.DictReader(f))
    at = np.array([float(r["y_px"]) for r in rows])
    print(f"{'label':22}{'year':>6}{'printed':>9}{'measured':>10}{'diff':>7}")
    for label, year, pct, band in CALLOUTS:
        y = min(max(y_of(year), at[0]), at[-1])
        got = 100 * np.interp(y, at, [float(r[band]) for r in rows])
        print(f"{label:22}{year:6}{pct:9}{got:10.1f}{got - pct:7.1f}")
    a, b = (np.asarray(Image.open(p).convert("RGB"), float)[389:3887, 193:2289]
            for p in (original, replica))
    off = np.linalg.norm(a - b, axis=2) > 40
    print(f"plot pixels differing visibly: {100 * off.mean():.1f}%")


if __name__ == "__main__":
    main(*sys.argv[1:])
