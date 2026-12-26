#!/usr/bin/env python3.11
"""Printed share and rebuilt share at the 19 callouts.

usage: compare.py ROOT
"""
import csv
import sys

import numpy as np

from check import CALLOUTS


def table(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def main(root):
    rebuilt = {int(r["year"]): r for r in table(f"{root}/dat/rebuilt.csv")}
    parts = {(int(r["year"]), r["measure"]): r
             for r in table(f"{root}/dat/rebuilt_parts.csv")}
    out = [["label", "year", "printed", "rebuilt", "gdp", "territory", "cities", "territory_world"]]
    for label, year, pct, band in CALLOUTS:
        row = [label, year, pct,
               "%.1f" % (100 * float(rebuilt[year][band]))]
        for k in ("gdp", "territory", "cities", "territory_world"):
            p = parts.get((year, k))
            row.append("%.1f" % (100 * float(p[band])) if p else "")
        out.append(row)
    with open(f"{root}/dat/compare.csv", "w", newline="") as f:
        csv.writer(f).writerows(out)
    for r in out:
        print(f"{r[0]:22}" + "".join(f"{str(v):>11}" for v in r[1:]))
    gap = [abs(float(r[3]) - r[2]) for r in out[1:]]
    print(f"rebuilt vs printed: median gap {np.median(gap):.1f} points, "
          f"{sum(g <= 3 for g in gap)} of {len(gap)} within 3")


if __name__ == "__main__":
    main(*sys.argv[1:])
