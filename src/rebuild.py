#!/usr/bin/env python3.11
"""Recompute the band shares from the sources the chart cites.

usage: rebuild.py ROOT population.nc ne_countries.geojson cliopatria.geojson
       [TAG]   (TAG "_split" uses src/bandmap_split.py, writes *_split.csv)

ROOT holds raw/ (downloads) and dat/ (output). Every population cell gets
a polity from Cliopatria's borders for the year, so colonies follow their
empire. See doc/rebuild-method.md.
"""
import csv
import json
import sys
from collections import defaultdict

import h5py
import numpy as np
import openpyxl
from PIL import Image, ImageDraw



H, W = 2160, 4320
CELL = 1 / 12


def load_bandmap(root, tag=""):
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "bandmap", f"{root}/src/bandmap{tag}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def polygons(geometry):
    g = geometry["coordinates"]
    return [g] if geometry["type"] == "Polygon" else g


def fill(grid, geometry, value):
    """Paint value into grid cells whose centers fall in the geometry."""
    for poly in polygons(geometry):
        rings = [np.asarray(r, float) for r in poly]
        px = [((r[:, 0] + 180) / CELL - 0.5, (90 - r[:, 1]) / CELL - 0.5)
              for r in rings]
        x0 = max(int(px[0][0].min()), 0)
        x1 = min(int(px[0][0].max()) + 2, W)
        y0 = max(int(px[0][1].min()), 0)
        y1 = min(int(px[0][1].max()) + 2, H)
        if x1 <= x0 or y1 <= y0:
            continue
        mask = Image.new("L", (x1 - x0, y1 - y0), 0)
        draw = ImageDraw.Draw(mask)
        for i, (x, y) in enumerate(px):
            pts = list(zip((x - x0).tolist(), (y - y0).tolist()))
            if len(pts) >= 3:
                draw.polygon(pts, fill=0 if i else 1)
        grid[y0:y1, x0:x1][np.asarray(mask) == 1] = value


class Countries:
    def __init__(self, path):
        with open(path) as f:
            feats = json.load(f)["features"]
        fix = {"SDS": "SSD", "PSX": "PSE", "KOS": "XKX", "SAH": "ESH"}
        self.grid = np.zeros((H, W), np.int16)
        self.iso, self.region, self.sub = [""], [""], [""]
        for f in feats:
            p = f["properties"]
            iso = fix.get(p["ADM0_A3"], p["ADM0_A3"])
            self.iso.append(iso)
            self.region.append(p["REGION_UN"])
            self.sub.append(p["SUBREGION"])
            fill(self.grid, f["geometry"], len(self.iso) - 1)
        # Coastal cells just outside an outline take a neighbor's country.
        for _ in range(4):
            for shift, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
                near = np.roll(self.grid, shift, axis)
                if axis == 0:      # longitude wraps, the poles do not
                    near[0 if shift == 1 else -1] = 0
                gap = self.grid == 0
                self.grid[gap] = near[gap]


def series(points, year):
    """Log-linear interpolation inside the observed span, else None."""
    if not points:
        return None
    ys = sorted(points)
    if year < ys[0] or year > ys[-1]:
        return None
    return float(np.exp(np.interp(year, ys, [np.log(points[y]) for y in ys])))


class Gdp:
    FORMER = {
        "SUN": "ARM AZE BLR EST GEO KAZ KGZ LTU LVA MDA RUS TJK TKM UKR UZB",
        "CSK": "CZE SVK",
        "YUG": "BIH HRV MKD MNE SRB SVN XKX",
    }
    REGIONS = ["East Asia", "Eastern Europe", "Latin America",
               "Middle East and North Africa", "South and South East Asia",
               "Sub Saharan Africa", "Western Europe", "Western Offshoots"]

    def __init__(self, raw):
        wb = openpyxl.load_workbook(f"{raw}/maddison/mpd2023_web.xlsx",
                                    read_only=True)
        self.pc, self.region = defaultdict(dict), {}
        self.mpop = defaultdict(dict)
        rows = wb["Full data"].iter_rows(min_row=2, values_only=True)
        for code, _, region, year, pc, mpop in rows:
            self.region[code] = region
            if mpop:
                self.mpop[code][year] = float(mpop) * 1000
            if pc:
                self.pc[code][year] = float(pc)
        self.regional = defaultdict(dict)
        year = None
        for row in wb["Regional data"].iter_rows(min_row=3,
                                                 values_only=True):
            if row[0] is None:
                continue
            # the year column is written as "=A4+10" after the first rows
            year = (year + 10 if isinstance(row[0], str) else row[0])
            for name, v in zip(self.REGIONS, row[1:9]):
                if v:
                    self.regional[name][year] = float(v)
        self.former = {c: k for k, v in self.FORMER.items()
                       for c in v.split()}
        with open(f"{raw}/worldbank/gdp.json") as f:
            self.wb = {(r["countryiso3code"], int(r["date"])): r["value"]
                       for r in json.load(f)[1] if r["value"]}

        # Countries the World Bank lacks in a year get Maddison's GDP,
        # put on the World Bank's scale: k is the year's ratio of the two
        # sources over countries both cover, c the country's own ratio
        # in the first year both have it (else its region's median).
        self.last = max(y for p in self.pc.values() for y in p)

        def both(code, year):
            m = min(year, self.last)
            w = self.wb.get((code, year))
            if w and m in self.pc[code] and m in self.mpop[code]:
                return w, self.pc[code][m] * self.mpop[code][m]
            return None

        self.k = {}
        for year in range(1970, 2025):
            pairs = [p for p in (both(c, year) for c in list(self.pc)) if p]
            self.k[year] = sum(w for w, _ in pairs) / sum(m for _, m in pairs)
        self.c = {}
        by_region = defaultdict(list)
        for code in list(self.pc):
            for year in range(1970, 2025):
                p = both(code, year)
                if p:
                    self.c[code] = p[0] / (p[1] * self.k[year])
                    by_region[self.region[code]].append(self.c[code])
                    break
        self.c_region = {k: float(np.median(v)) for k, v in by_region.items()}

    def estimate(self, iso, year):
        """GDP per head on the World Bank's scale, from Maddison."""
        m = min(year, self.last)
        for code in (iso, self.former.get(iso)):
            v = series(self.pc.get(code), m)
            if v:
                scale = self.c.get(iso) or self.c_region.get(
                    self.region.get(iso), 1.0)
                return v * self.k[year] * scale
        return 0.0

    def multiplier(self, year):
        """Before 1820: GDP per head relative to the median observed."""
        marks = [1, 1000, 1500, 1600, 1700, 1820]
        table = []
        for m in marks:
            have = {c: p[m] for c, p in self.pc.items() if m in p}
            med = np.median(list(have.values()))
            table.append({c: v / med for c, v in have.items()})

        def get(iso):
            return float(np.interp(year, marks,
                                   [t.get(iso, 1.0) for t in table]))
        return get

    def per_head(self, iso, region, sub, year):
        """1820 to 1969: Maddison, else the region's average."""
        for code in (iso, self.former.get(iso)):
            v = series(self.pc.get(code), year)
            if v:
                return v
        name = self.region.get(iso)
        if name not in self.REGIONS:
            name = guess_region(region, sub)
        pts = self.regional[name]
        ys = sorted(pts)
        return float(np.interp(year, ys, [pts[y] for y in ys]))


def guess_region(region, sub):
    if region == "Africa":
        return ("Middle East and North Africa" if sub == "Northern Africa"
                else "Sub Saharan Africa")
    if region == "Americas":
        return ("Western Offshoots" if sub == "Northern America"
                else "Latin America")
    if region == "Europe":
        return "Eastern Europe" if sub == "Eastern Europe" else \
            "Western Europe"
    if sub == "Eastern Asia":
        return "East Asia"
    if sub in ("Western Asia", "Central Asia"):
        return "Middle East and North Africa"
    return "South and South East Asia"


def cities(raw):
    """[(lat, lon, {year: population})], each record held over a window.

    A record stands for the time up to halfway to the neighboring column
    year, at most 100 years, so a city recorded once does not vanish
    between samples.
    """
    out, marks = {}, set()
    for name in ("chandlerV2", "modelskiAncientV2", "modelskiModernV2"):
        with open(f"{raw}/reba/{name}.csv", encoding="latin-1") as f:
            for r in csv.DictReader(f):
                try:
                    lat, lon = float(r["Latitude"]), float(r["Longitude"])
                except (ValueError, KeyError):
                    continue
                key = (r["City"].strip().lower(), round(lat), round(lon))
                pops = out.setdefault(key, (lat, lon, {}))[2]
                for col, v in r.items():
                    era, _, num = (col or "").partition("_")
                    if era not in ("BC", "AD") or not num.isdigit() or not v:
                        continue
                    try:
                        n = float(v.replace(",", ""))
                    except ValueError:
                        continue
                    year = -int(num) if era == "BC" else int(num)
                    marks.add(year)
                    if n > 0:
                        pops.setdefault(year, n)
    marks = sorted(marks)
    for _, _, pops in out.values():
        if not pops:
            continue
        first, last = min(pops), max(pops)
        i, j = marks.index(first), marks.index(last)
        if i > 0:
            back = min((first - marks[i - 1]) / 2, 100)
            pops[first - back] = pops[first]
        if j + 1 < len(marks):
            pops[last + min((marks[j + 1] - last) / 2, 100)] = pops[last]
    return list(out.values())


def main(root, nc, ne, clio, tag=""):
    raw = f"{root}/raw"
    bm = load_bandmap(root, tag)
    K = len(bm.BANDS)
    print("countries", flush=True)
    co = Countries(ne)
    gdp = Gdp(raw)
    town = cities(raw)
    print(f"{len(town)} cities", flush=True)
    with open(clio) as f:
        feats = [x for x in json.load(f)["features"]
                 if x["properties"]["Type"] == "POLITY"
                 and not x["properties"]["Name"].startswith("(")]
    feats.sort(key=lambda x: -x["properties"]["Area"])

    hyde = h5py.File(nc)
    days = hyde["time"][:]
    hy = np.rint(days / 365).astype(int) + 1

    cache = {}

    def grid(i):
        if i not in cache:
            a = np.nan_to_num(hyde["population"][i].astype(np.float32))
            a[(a < 0) | (a > 1e8)] = 0
            cache[i] = a
            for k in list(cache):
                if k < i - 2:
                    del cache[k]
        return cache[i]

    def population(year):
        if year >= hy[-1]:
            return grid(len(hy) - 1)
        i = int(np.searchsorted(hy, year, side="right")) - 1
        t = (year - hy[i]) / (hy[i + 1] - hy[i])
        return grid(i) if t == 0 else (1 - t) * grid(i) + t * grid(i + 1)

    lat = 90 - (np.arange(H) + 0.5) * CELL
    area = np.repeat((np.cos(np.radians(lat)) * (111.2 * CELL) ** 2)
                     [:, None], W, 1).astype(np.float32)

    log = defaultdict(float)
    n_country = len(co.iso)

    def home_bands():
        """Name: band of the country where most of its people lived.

        One band for a polity's whole life. People are counted on the
        HYDE slice at or before each outline's middle year and weighted
        by the years the outline lasts.
        """
        weight, first = {}, {}
        jobs = []
        for x in feats:
            p = x["properties"]
            if bm.named(p["Name"]) is None:
                mid = (p["FromYear"] + p["ToYear"]) / 2
                i = int(np.searchsorted(hy, mid, side="right")) - 1
                jobs.append((i, p["Name"], p, x["geometry"]))
        for i, name, p, geometry in sorted(jobs, key=lambda j: j[0]):
            mask = np.zeros((H, W), np.uint8)
            fill(mask, geometry, 1)
            cells = np.flatnonzero(mask)
            people = np.bincount(co.grid.ravel()[cells],
                                 grid(i).ravel()[cells] + 1e-3, n_country)
            people[0] = 0
            weight[name] = weight.get(name, 0) + people * (
                p["ToYear"] - p["FromYear"] + 1)
            first[name] = min(first.get(name, 9999), p["FromYear"])
        out = {}
        for name, w in weight.items():
            c = int(w.argmax())
            assert c, f"{name} touches no country"
            out[name] = bm.place(co.iso[c], co.region[c], co.sub[c],
                                 first[name])
        return out

    home_band = home_bands()
    cache.clear()
    print(f"{len(home_band)} polities placed by population", flush=True)

    def polity_band(fi):
        p = feats[fi]["properties"]
        for parent in (p.get("MemberOf") or "").split(";"):
            b = bm.named(parent.strip("() "))
            if b is not None:
                return b
        b = bm.named(p["Name"])
        if b is not None:
            return b
        return home_band[p["Name"]]

    def shares(year):
        pop = population(year)
        flat = pop.ravel()
        ids = np.zeros((H, W), np.int32)
        for fi, x in enumerate(feats):
            p = x["properties"]
            if p["FromYear"] <= year <= p["ToYear"]:
                fill(ids, x["geometry"], fi + 1)
        place = np.array([0] + [
            bm.place(co.iso[c], co.region[c], co.sub[c], year)
            for c in range(1, n_country)], np.int8)
        cband = place[co.grid]
        band = cband.ravel().copy()
        inside = np.flatnonzero(ids.ravel())
        owner = ids.ravel()[inside]
        order = np.argsort(owner, kind="stable")
        inside, owner = inside[order], owner[order]
        starts = np.flatnonzero(np.r_[True, np.diff(owner) != 0])
        for a, z in zip(starts, np.r_[starts[1:], len(owner)]):
            fi = owner[a] - 1
            b = polity_band(fi)
            band[inside[a:z]] = b
            log[(feats[fi]["properties"]["Name"], bm.BANDS[b])] += \
                float(flat[inside[a:z]].sum())

        # GDP per head by country, under the measure of the period
        if year < 1820:
            get = gdp.multiplier(year)
            head = np.array([get(c) for c in co.iso])
        elif year < 1970:
            head = np.array([
                gdp.per_head(co.iso[c], co.region[c], co.sub[c], year)
                if c else 0 for c in range(n_country)])
        else:
            people = np.bincount(co.grid.ravel(), flat, n_country)
            total = defaultdict(float)
            for c in range(1, n_country):
                total[co.iso[c]] += people[c]
            head = np.array([
                0 if not total.get(i) else
                gdp.wb[(i, year)] / total[i] if gdp.wb.get((i, year))
                else gdp.estimate(i, year) for i in co.iso])
        value = flat * head[co.grid.ravel()]

        def split(weights, where=band):
            s = np.bincount(where, weights, K)[:K]
            return s / s.sum() if s.sum() else s

        out = {"gdp": split(value)}
        if year <= 1850:
            out["pop"] = split(flat)
            a = area.ravel()
            out["territory"] = split(a[inside], band[inside])
            land = a[(co.grid.ravel() > 0)].sum()
            out["territory_world"] = np.bincount(
                band[inside], a[inside], K)[:K] / land
            total = np.zeros(K)
            for la, lo, pops in town:
                v = series(pops, year)
                if not v:
                    continue
                r = min(max(int((90 - la) / CELL), 0), H - 1)
                c = min(max(int((lo + 180) / CELL), 0), W - 1)
                total[band[r * W + c]] += v
            out["cities"] = (total / total.sum() if total.sum()
                             else total)
        return out

    callouts = [-500, -323, -250, 1, 117, 500, 750, 1300, 1580, 1700, 1750]
    years = sorted(set(
        list(range(-3000, 1800, 25)) + list(range(1800, 1970, 10))
        + list(range(1970, 2025, 2)) + callouts
        + [1820, 1850, 1913, 1950, 1994, 2024]))
    parts = ["gdp", "territory", "cities", "territory_world", "pop"]
    rows, detail = [], []
    for year in years:
        y = year or 1
        s = shares(y)
        if year < 1970:
            have = [s[k] for k in ("gdp", "territory", "cities")
                    if k in s and s[k].sum()]
        if year <= 1800:
            result = np.mean(have, axis=0)
        elif year < 1850:
            t = (year - 1800) / 50
            result = (1 - t) * np.mean(have, axis=0) + t * s["gdp"]
        else:
            result = s["gdp"]
        rows.append([year] + [f"{v:.5f}" for v in result])
        for k in parts:
            if k in s:
                detail.append([year, k] + [f"{v:.5f}" for v in s[k]])
        if year % 500 == 0:
            print(year, flush=True)

    dat = f"{root}/dat"
    for name, head, body in (
            (f"rebuilt{tag}.csv", ["year"], rows),
            (f"rebuilt_parts{tag}.csv", ["year", "measure"], detail)):
        with open(f"{dat}/{name}", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(head + bm.BANDS)
            w.writerows(body)
    with open(f"{dat}/polity_bands{tag}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["polity", "band", "people_years"])
        for (p, b), v in sorted(log.items(), key=lambda kv: -kv[1]):
            w.writerow([p, b, f"{v:.0f}"])
    print("done")


if __name__ == "__main__":
    main(*sys.argv[1:])
