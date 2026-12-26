#!/usr/bin/env python3.11
"""Checks on the rebuild: spikes, city records, missing countries, scores.

usage: diagnose.py ROOT population.nc ne_countries.geojson
"""
import csv
import sys
from collections import Counter

import h5py
import numpy as np

sys.path.append(sys.path[0])


def load(root, name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name,
                                                  f"{root}/src/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(root, nc, ne):
    rb = load(root, "rebuild")
    dat = f"{root}/dat"
    with open(f"{dat}/rebuilt_parts.csv") as f:
        rows = list(csv.reader(f))
    bands = rows[0][2:]
    by = {}
    for r in rows[1:]:
        by.setdefault(r[1], {})[int(r[0])] = np.array(r[2:], float)
    print("== one-sample spikes of 2+ points, BC and AD to 1800")
    for m in ("gdp", "territory", "cities"):
        ys = sorted(y for y in by[m] if y % 25 == 0 and y <= 1800)
        n = Counter()
        for a, b, c in zip(ys, ys[1:], ys[2:]):
            x, y, z = by[m][a], by[m][b], by[m][c]
            hit = (np.minimum(y - x, y - z) > .02) | \
                  (np.minimum(x - y, z - y) > .02)
            for j in np.flatnonzero(hit):
                n[bands[j]] += 1
        print(f"  {m:10}{sum(n.values()):5}  {dict(n.most_common(4))}")

    town = rb.cities(f"{root}/raw")
    one = [next(iter(p)) for _, _, p in town if len(p) == 1]
    off = sum(y % 25 != 0 for y in one)
    print(f"== cities {len(town)}; single record {len(one)}; of those, "
          f"never sampled (off the 25-year grid) {off}")

    print("== countries with people but no World Bank GDP")
    co = rb.Countries(ne)
    wb = rb.Gdp(f"{root}/raw").wb
    hyde = h5py.File(nc)
    years = np.rint(hyde["time"][:] / 365).astype(int) + 1
    for year in (1970, 1980, 1988, 1990, 2000, 2010, 2024):
        i = int(min(np.searchsorted(years, year), len(years) - 1))
        a = np.nan_to_num(hyde["population"][i])
        a[(a < 0) | (a > 1e8)] = 0
        people = np.bincount(co.grid.ravel(), a.ravel(), len(co.iso))
        miss = {}
        for c in range(1, len(co.iso)):
            if not wb.get((co.iso[c], year)):
                miss[co.iso[c]] = miss.get(co.iso[c], 0) + people[c]
        world = people[1:].sum()
        big = sorted(miss.items(), key=lambda kv: -kv[1])
        print(f"  {year}: {len(miss)} missing, "
              f"{100 * sum(miss.values()) / world:.1f}% of people: " +
              " ".join(f"{k} {100 * v / world:.1f}" for k, v in big if
                       v / world >= .001))


def scores(root):
    with open(f"{root}/dat/compare.csv") as f:
        rows = list(csv.DictReader(f))
    early = [r for r in rows if int(r["year"]) <= 1820]
    late = [r for r in rows if int(r["year"]) > 1850]
    for label, group in (("to 1820", early), ("after 1850", late)):
        gap = [abs(float(r["rebuilt"]) - float(r["printed"]))
               for r in group]
        print(f"== {label}: n={len(gap)} median gap {np.median(gap):.1f}, "
              f"{sum(g <= 3 for g in gap)} within 3")
    alt = [abs(np.mean([float(r[k]) for k in
                        ("gdp", "territory_world", "cities")])
               - float(r["printed"]))
           for r in early if r["gdp"]]
    print(f"== to 1820, territory as share of world land instead: median "
          f"gap {np.median(alt):.1f}")


if __name__ == "__main__":
    scores(sys.argv[1])
    main(*sys.argv[1:])
