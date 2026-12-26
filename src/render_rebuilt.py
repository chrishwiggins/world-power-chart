#!/usr/bin/env python3.11
"""Draw dat/rebuilt.csv in the replica's style, on the same axes.

usage: render_rebuilt.py ROOT

Labels keep their year from the original and move to the middle of their
band in the rebuilt numbers. Printed percentages are replaced by rebuilt
ones. A label whose band is too thin is dropped and listed.
"""
import csv
import os
import shutil
import sys
import tempfile

import numpy as np

import bandmap as bm
import palette
import render
from check import CALLOUTS, y_of
from render import S, X0, X1, Y0, Y1

# Several pills sit beside their thin band on the original, so a lookup
# by position gives the neighbour; each band is named here instead.
PILL_BAND = {
    "Mycenaeans": bm.GR, "Classical Greece": bm.GR, "Kievan Rus'": bm.RU,
    "Holy Roman Empire": bm.EU, "Khmer Empire": bm.SE,
    "Mali Empire": bm.AF, "Aztec & Inca": bm.AM, "Tokugawa Japan": bm.JK,
    "Latin America": bm.AM, "Empire of Japan": bm.JK,
    "Middle East": bm.ME, "Africa": bm.AF, "India": bm.IN,
    "SE Asia & Australia": bm.SE,
}


def read(path):
    with open(path) as f:
        rows = list(csv.reader(f))
    return rows[0], np.array(rows[1:], float)


def main(root):
    dat = f"{root}/dat"
    names = bm.BANDS
    head, new = read(f"{dat}/rebuilt.csv")
    assert head[1:] == names, "band order differs"

    rows = np.arange(Y0 + 2, Y1 - 1, 2)
    at = [y_of(1 if y == 0 else y) for y in new[:, 0]]
    shares = np.stack([np.interp(rows, at, new[:, j + 1])
                       for j in range(len(names))], axis=1)
    sigma, reach = 2.5, 7
    kernel = np.exp(-0.5 * (np.arange(-reach, reach + 1) / sigma) ** 2)
    kernel /= kernel.sum()
    shares = np.stack([np.convolve(np.pad(c, reach, mode="edge"), kernel,
                                   mode="valid") for c in shares.T], axis=1)
    shares /= shares.sum(axis=1, keepdims=True)

    span = (X1 - X0) / S          # plot width in view units
    left = X0 / S

    def edges(table, ys, y):
        row = np.array([np.interp(y * S, ys, table[:, j])
                        for j in range(table.shape[1])])
        return left + span * np.r_[0, np.cumsum(row)]

    rebuilt = {int(r[0]): r[1:] for r in new}
    value = {(str(pct), year, names.index(band)):
             100 * rebuilt[year][names.index(band)]
             for _, year, pct, band in CALLOUTS}

    labels, dropped, titles = [], [], []
    for raw in render.LABELS.strip().splitlines():
        x, y, size, s = raw.split(" ", 3)
        x, y, size = float(x), float(y), float(size)
        flags = ""
        while s[:2] in ("d ", ". "):
            flags, s = flags + s[:2], s[2:]
        if ". " in flags:
            above = [(n, j) for ox, oy, n, j in titles
                     if abs(ox - x) <= 2 and 0 < y - oy <= 50]
            if not above:
                continue
            x, band = above[-1]
            printed, _, rest = s.partition("% share")
            year = rest.rsplit(", ", 1)[-1]
            year = -int(year[:-3]) if year.endswith(" BC") else \
                int(year.replace("AD ", ""))
            s = f"{value[(printed, year, band)]:.0f}% share{rest}"
        else:
            e = edges(shares, rows, y)
            j = names.index(render.HOME[s])
            wide = e[j + 1] - e[j]
            fit = min(size, (wide - 4) / (0.6 * len(s)))
            if fit < 8.5:
                dropped.append(s)
                continue
            mid = (e[j] + e[j + 1]) / 2
            titles.append((x, y, mid, j))
            x, size = mid, fit
        sub = ". " in flags
        ink = palette.COLORS16[names[band if sub else j]]
        flags = ("d " if palette.dark_text(ink) else "") + (". " if sub else "")
        labels.append(f"{x:.0f} {y:.0f} {size:.1f} {flags}{s}")

    pills = []
    for x, y, band, w, s in render.PILLS:
        e = edges(shares, rows, y)
        j = PILL_BAND[s]
        if e[j + 1] - e[j] < 0.004 * span:
            dropped.append(s)
            continue
        mid = (e[j] + e[j + 1]) / 2
        pills.append((float(np.clip(mid, left + w / 2, left + span - w / 2)),
                      y, band, w, s))

    render.LABELS, render.PILLS = "\n".join(labels), pills
    tmp = tempfile.mkdtemp()
    with open(f"{tmp}/bands.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["y_px"] + names)
        for y, row in zip(rows, shares):
            w.writerow([y] + [f"{v:.5f}" for v in row])
    palette.write(f"{tmp}/colors.csv", palette.COLORS16, Y0, Y1)
    out = f"{root}/world-power-rebuilt.html"
    render.main(tmp, out)
    shutil.rmtree(tmp)

    with open(out) as f:
        page = f.read()
    for a, b in (
            ("World Bank. Ancient figures are rough estimates.",
             "World Bank, Natural Earth. Ancient figures are rough estimates."),
            ("economy, land and cities*", "economy, state-held land and cities*"),
            ("territory and city population.",
             "land under any state and city population."),
            ("Replica digitized from @GLBinvestor&#x27;s chart posted on X, "
             "2026-12-08.",
             "Independent rebuild after @GLBinvestor, not the author&#x27;s "
             "data. Where the World Bank has no figures (Soviet republics "
             "before 1987 to 1995; Vietnam before 1985; Poland before "
             "1990; Taiwan; North Korea), GDP is "
             "estimated from Maddison."),
            ("A line every 100 years:",
             "16 bands, as in the original. A line every 100 years:"),
            ("Since 1850:", "1800 to 1850: a blend. Since 1850:"),
            ("(replica)", "(rebuilt from sources)")):
        assert page.count(a) == 1, a
        page = page.replace(a, b)
    with open(out, "w") as f:
        f.write(page)
    print(os.path.basename(out), "written; labels dropped:",
          "; ".join(dropped) or "none")


if __name__ == "__main__":
    main(*sys.argv[1:])
