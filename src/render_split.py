#!/usr/bin/env python3.11
"""Draw dat/rebuilt_split.csv (the finer bands) in the replica's style.

usage: render_split.py ROOT

Labels keep their height from the original chart and move to the middle
of their new band. Printed percentages are recomputed. A label whose band
is too thin is dropped and listed. A bar across the Greek band marks
Alexander's death.
"""
import csv
import json
import os
import re
import shutil
import sys
import tempfile

import numpy as np

import bandmap_split as bm
import palette
import render
import wiki
from check import y_of
from render import S, X0, X1, Y0, Y1

EUROPE = (bm.PT, bm.OE)          # contiguous run of bands
REPO = "https://github.com/chrishwiggins/world-power-chart"
SITE = "https://world-power-split.pages.dev/"
ABOUT = ("Who ran the world, 3000 BC to 2024, rebuilt from public data. "
         "Weigh economy, land, cities or people yourself and watch history "
         "change.")
# phone layout, and what a shared link shows (preview.png, 1200 x 627)
HEAD = f'''<meta name="viewport" content="width=device-width">
<meta name="description" content="{ABOUT}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}">
<meta property="og:title" content="5,000 years of world power">
<meta property="og:description" content="{ABOUT}">
<meta property="og:image" content="{SITE}preview.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="627">
<meta name="twitter:card" content="summary_large_image">
'''
# On a phone the chart keeps a readable size and swipes sideways, under a
# title of its own (the chart's title is as wide as the chart).
PHONE = (
    "<style>#phone{display:none}@media(max-width:700px){"
    "body{padding-left:46px}#mini{width:44px}"
    "#w{position:static;font-size:13px;gap:8px;padding:8px}"
    "#eras{flex-wrap:wrap}#eras strong{width:100%}"
    "#w button{min-height:36px}#w label{width:100%}"
    "#w label input{flex:1;min-width:0;height:28px}"
    "#c{overflow-x:auto;overflow-y:hidden}"
    "#c>svg{width:820px;margin-top:-66px}"
    "#phone{display:block;padding:8px;font:13px Arial,sans-serif;"
    "color:#444}#phone h1{font-size:22px;margin:0 0 4px;color:#161616}"
    "}</style>")
# Chrome origin trial token for WebMCP on the hosted address; when empty,
# Chrome offers the page's tools only with its WebMCP flag on
TRIAL_TOKEN = (
    "AhuKpwHGAIO49VUqqPXYU/xqVzZaODPIBgS5XqicFlK/nONAQLfqG1XJRh3I"
    "chH7JCYUllnZj7KsB9GmfcI3Zw0AAABbeyJvcmlnaW4iOiJodHRwczovL3dv"
    "cmxkLXBvd2VyLXNwbGl0LnBhZ2VzLmRldjo0NDMiLCJmZWF0dXJlIjoiV2Vi"
    "TUNQIiwiZXhwaXJ5IjoxODExMjAzMjAwfQ==")

# old band -> new band, when the label text is not listed below
DEFAULT = {
    "Africa": bm.AF, "Americas": bm.SA, "United States": bm.US,
    "Britain": bm.BR, "Western Europe": bm.OE, "Rome and Byzantium": bm.RO,
    "Greece": bm.GR, "Egypt": bm.EG, "Mesopotamia and Middle East": bm.ME,
    "Persia": bm.PE, "India": bm.IN, "Russia and steppe": bm.RU,
    "Central Asia": bm.CA, "China": bm.CN, "Japan and Korea": bm.JK,
    "Southeast Asia and Australia": bm.SE,
}
MOVE = {
    "Caral": bm.SA, "Olmec": bm.NA, "Maya": bm.NA, "Franks": None,
    "Medieval kingdoms": None, "Renaissance": None,
    "Industrial Revolution": None, "Six Dynasties": None,
    "Mao era": None,
    "SPANISH EMPIRE": bm.ES, "Dutch Golden Age": None,
    "Louis XIV's France": bm.FR, "Napoleon": None,
    "Industrialising Europe": None, "EUROPEAN IMPERIALISM": None,
    "World War I & II": None, "EUROPE": EUROPE,
    "BYZANTINE EMPIRE": bm.BY, "Byzantium": bm.BY,
    "Seljuks": None, "Seljuk Turks": bm.TU, "OTTOMAN EMPIRE": bm.TU,
    "QING DYNASTY": bm.NH, "Century of humiliation": None,
}
# year, size, text, band: labels the original does not have
EXTRA = [
    (790, 12, "Franks", bm.FK),
    (1660, 12, "Dutch Republic", bm.NL),
    (1920, 12, "Netherlands & East Indies", bm.NL),
    (1320, 12, "France", bm.FR),
    (1850, 14, "France", bm.FR),
    (1880, 14, "Germany & Austria", bm.DE),
    (470, 13, "Northern Wei", bm.NH),
    (1130, 13, "Liao, Xia & Jin", bm.NH),
    (780, 12, "Tibet", bm.NH),
    (1500, 12, "Inca", bm.SA),
    (1500, 12, "Aztecs", bm.NA),
]
# year, band, place across the band (0 to 1), text. Dates are traditional
# or approximate; Zoroaster's is disputed by a thousand years.
FOUNDERS = [
    (-1000, bm.PE, 0.5, "Zoroaster (date disputed)", "start"),
    (-550, bm.CN, 0.08, "Laozi (traditional)", "start"),
    (-450, bm.IN, 0.08, "Buddha", "start"),
    (-430, bm.GR, 0.5, "Socrates", "end"),
    (30, bm.RO, 0.06, "Jesus", "start"),
    (622, bm.ME, 0.08, "Muhammad", "start"),
]
DROP_EVENTS = {"ChatGPT", "Atomic bomb"}
# true y, text y, year, text: events the original does not have
ADD_EVENTS = [
    (1289, 1276, "c. 1450", "Gutenberg's printing press"),
    (1468, 1468, "1648", "Peace of Westphalia"),
    # the measure changes here; interactive.js draws a line across the chart
    (2088, 2088, "1970", "GDP now at market rates"),
]
# "Classical Greece" would print over Socrates
DROP_PILLS = {"Aztec & Inca", "Classical Greece"}
# year, width, text: pills the original does not have
ADD_PILLS = [(1960, 52, "Canada")]
# Several pills sit beside their thin band on the original, so a lookup
# by position gives the neighbour; each band is named here instead.
PILL_BAND = {
    "Mycenaeans": bm.GR, "Kievan Rus'": bm.RS,
    "Holy Roman Empire": bm.DE, "Khmer Empire": bm.SE,
    "Mali Empire": bm.AF, "Tokugawa Japan": bm.JK,
    "Latin America": bm.SA, "Empire of Japan": bm.JK,
    "Middle East": bm.ME, "Africa": bm.AF, "India": bm.IN,
    "SE Asia & Australia": bm.SE, "Canada": bm.CD,
}

COLORS = [palette.SPLIT[b] for b in bm.BANDS]
DARK = {j for j, c in enumerate(COLORS) if palette.dark_text(c)}


def read(path):
    with open(path) as f:
        rows = list(csv.reader(f))
    return rows[0], np.array(rows[1:], float)


def span_of(band):
    return band if isinstance(band, tuple) else (band, band)


def main(root):
    dat = f"{root}/dat"
    head, new = read(f"{dat}/rebuilt_split.csv")
    assert head[1:] == bm.BANDS, "band order differs"
    K = len(bm.BANDS)

    rows = np.arange(Y0 + 2, Y1 - 1, 2)
    at = [y_of(1 if y == 0 else y) for y in new[:, 0]]
    shares = np.stack([np.interp(rows, at, new[:, j + 1])
                       for j in range(K)], axis=1)
    sigma, reach = 2.5, 7
    kernel = np.exp(-0.5 * (np.arange(-reach, reach + 1) / sigma) ** 2)
    kernel /= kernel.sum()
    shares = np.stack([np.convolve(np.pad(c, reach, mode="edge"), kernel,
                                   mode="valid") for c in shares.T], axis=1)
    shares /= shares.sum(axis=1, keepdims=True)

    width = (X1 - X0) / S          # plot width in view units
    left = X0 / S

    def edges(table, ys, y):
        row = np.array([np.interp(y * S, ys, table[:, j])
                        for j in range(table.shape[1])])
        return left + width * np.r_[0, np.cumsum(row)]

    def new_band(s):
        return MOVE[s] if s in MOVE else DEFAULT[render.HOME[s]]

    def room(band, y):
        lo, hi = span_of(band)
        e = edges(shares, rows, y)
        return e[lo], e[hi + 1]

    rebuilt = {int(r[0]): r[1:] for r in new}
    anchor_years = [(-1 if "BC" in lab else 1) * float(
        lab.replace(",", "").replace("AD ", "").replace(" BC", ""))
        for _, lab in render.YEARS]

    def year_at(y):
        """Year at a height given in view units (inverse of y_of)."""
        return round(float(np.interp(y, [v for v, _ in render.YEARS],
                                     anchor_years)), 1)

    def value(band, year):
        lo, hi = span_of(band)
        return 100 * rebuilt[year][lo:hi + 1].sum()

    labels, dropped, titles = [], [], []

    def title(x, y, size, s, band):
        """Record a title; the page places it mid-band (interactive.js)."""
        lo, hi = span_of(band)
        titles.append({"x": x, "y": round(y, 1), "yr": year_at(y),
                       "size": size, "s": s, "lo": lo, "hi": hi,
                       "dark": lo in DARK, "sub": None})

    for raw in render.LABELS.strip().splitlines():
        x, y, size, s = raw.split(" ", 3)
        x, y, size = float(x), float(y), float(size)
        flags = ""
        while s[:2] in ("d ", ". "):
            flags, s = flags + s[:2], s[2:]
        if s.startswith("ALEXANDER") or "250 BC" in s:
            y += 12          # clear the bar at 323 BC
        if ". " in flags:
            above = [t for t in titles
                     if abs(t["x"] - x) <= 2 and 0 < y - t["y"] <= 50]
            if not above:
                continue
            _, _, rest = s.partition("% share")
            year = rest.rsplit(", ", 1)[-1]
            year = -int(year[:-3]) if year.endswith(" BC") else \
                int(year.replace("AD ", ""))
            rest = rest.replace(" (all Europe)", "").replace(
                " (incl. Canada)", "")
            assert year in rebuilt, year
            above[-1]["sub"] = {"dy": round(y - above[-1]["y"], 1),
                                "size": size, "rest": rest, "year": year}
        else:
            band = new_band(s)
            if band is None:
                continue
            title(x, y, size, s, band)
    for year, size, s, band in EXTRA:
        title(-1, y_of(year) / S, size, s, band)

    pills = []
    for y, w, s in [(y, w, s) for _, y, _, w, s in render.PILLS] + [
            (y_of(year) / S, w, s) for year, w, s in ADD_PILLS]:
        if s in DROP_PILLS:
            continue
        pills.append({"yr": year_at(y), "border": COLORS[PILL_BAND[s]],
                      "w": w, "s": s,
                      "lo": PILL_BAND[s]})

    # The page draws labels, gridlines and events itself (interactive.js),
    # so they follow the sliders and the zoom.
    events = []
    for _, _, when, what in sorted(
            [e for e in render.EVENTS if e[3] not in DROP_EVENTS]
            + ADD_EVENTS):
        n = int(re.search(r"\d+", when).group())
        events.append({"yr": -n if "BC" in when else n, "label": when,
                       "s": what})
    render.LABELS, render.PILLS, render.EVENTS = "", [], []
    render.GRID = False
    tmp = tempfile.mkdtemp()
    with open(f"{tmp}/bands.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["y_px"] + bm.BANDS)
        for y, row in zip(rows, shares):
            w.writerow([y] + [f"{v:.5f}" for v in row])
    palette.write(f"{tmp}/colors.csv", palette.SPLIT, Y0, Y1)
    out = f"{root}/world-power-split.html"
    render.main(tmp, out)
    shutil.rmtree(tmp)

    # The page draws labels, pills, the bar at Alexander's death and the
    # founders' dots itself, so they follow the weight sliders.
    parts = {"gdp": {}, "territory": {}, "cities": {}, "pop": {}}
    with open(f"{dat}/rebuilt_parts_split.csv") as f:
        rd = csv.reader(f)
        assert next(rd)[2:] == bm.BANDS
        for r in rd:
            if r[1] in parts:
                parts[r[1]][int(r[0])] = [round(float(v), 5) for v in r[2:]]
    years = [int(y) for y in new[:, 0]]
    data = {
        "S": S, "X0": X0, "X1": X1, "Y0": Y0, "Y1": Y1, "K": K,
        "bands": bm.BANDS,
        "years": years, "at": [round(float(v), 2) for v in at],
        "gdp": [parts["gdp"][y] for y in years],
        "ter": [parts["territory"].get(y) for y in years],
        "cit": [parts["cities"].get(y) for y in years],
        "pop": [parts["pop"].get(y) for y in years],
        "titles": titles, "pills": pills, "events": events,
        "anchors": [[a, round(y_of(a), 2)] for a in anchor_years],
        "colors": COLORS,
        "wiki": {k: wiki.url(v) for k, v in wiki.WIKI.items()},
        "bar": {"yr": -323, "band": bm.GR, "s": "Alexander dies, 323 BC"},
        "founders": [{"yr": year, "band": band,
                      "across": across, "s": name, "anchor": anchor}
                     for year, band, across, name, anchor in FOUNDERS],
    }
    bar = ('<g id="dyn"></g>'
           f'<rect id="sel" x="{X0}" y="0" width="{X1 - X0}" height="0" '
           'fill="#fff" fill-opacity="0.35" stroke="#111" stroke-width="3" '
           'pointer-events="none"/>')

    def linked(svg_text, name):
        """Wrap a drawn name in a link to its Wikipedia article."""
        return (f'<a href="{wiki.url(wiki.WIKI[name])}" target="_blank" '
                f'rel="noopener">{svg_text}</a>')

    # key to the bands the original chart does not have
    key = [(bm.NA, "N & C America"), (bm.CD, "Canada"), (bm.PT, "Portugal"), (bm.ES, "Spain"),
           (bm.FR, "France"), (bm.FK, "Franks"), (bm.DE, "German lands"),
           (bm.NL, "Netherlands"),
           (bm.OE, "Other Europe"), (bm.BY, "Byzantium"), (bm.TU, "Turks"),
           (bm.RS, "Rus'"), (bm.UA, "Ukraine"),
           (bm.NH, "Non-Han dynasties & Tibet")]
    x = 45
    for j, name in key:
        bar += (f'<rect x="{x * S:.1f}" y="{138 * S:.1f}" '
                f'width="{14 * S:.1f}" height="{14 * S:.1f}" '
                f'fill="{COLORS[j]}" stroke="#888"/>')
        bar += linked(render.text(x + 19, 150, 13, name, "#333", "start"),
                      name)
        x += 30 + 7.0 * len(name)

    with open(out) as f:
        page = f.read()
    for old_text, new_text in (
            ("World Bank. Ancient figures are rough estimates.",
             "World Bank, Natural Earth. Ancient figures are rough estimates."),
            ("economy, land and cities*", "economy, state-held land and cities*"),
            ("territory and city population.",
             "land under any state and city population."),
            ("Replica digitized from @GLBinvestor&#x27;s chart posted on X, "
             "2026-12-08.",
             "Independent rebuild after @GLBinvestor, not "
             "the author&#x27;s data. Where the World Bank has no figures "
             "(Soviet republics before 1987 to 1995; Vietnam before 1985; "
             "Poland before 1990; Taiwan; North Korea), "
             "GDP is estimated from Maddison."),
            (" (replica)</title>", ": an interactive chart</title>" + HEAD),
            ("<!DOCTYPE html>", "<!DOCTYPE html><html lang='en'>"),
            (">Width = each power", ' id="sub">Width = each power'),
            (">*Before 1800:", ' id="foot">*Before 1800:'),
            (">A line every 100 years:", ' id="scale">A line every 100 years:'),
            ("Since 1850:", "1800 to 1850: a blend. Since 1850:"),
            ("</svg>", bar + "</svg>")):
        assert page.count(old_text) == 1, old_text
        page = page.replace(old_text, new_text)
    for _, _, year, what in render.EVENTS:
        drawn = render.text(1334, 0, 13.5, f"{year}\u00a0\u00a0{what}", "#333",
                            "start").split(">", 1)[1]
        hits = re.findall(r"<text [^>]*>" + re.escape(drawn), page)
        assert len(hits) == 1, what
        page = page.replace(hits[0], linked(hits[0], what))
    page = page.replace("</style>", "svg a:hover text{text-decoration:"
                        "underline}</style>", 1)
    for j in range(K):
        tag = f'fill="url(#g{j})">'
        assert page.count(tag) == 1, tag
        page = page.replace(tag, f'id="b{j}" {tag}')
    hair = iter(range(K))
    page, n = re.subn(r'<path (d="[^"]*" fill="none" stroke="#fff" '
                      r'stroke-width="1.6")',
                      lambda m: f'<path id="h{next(hair)}" {m.group(1)}', page)
    assert n == K - 1, n
    controls = (
        "<style>#w{position:sticky;top:0;z-index:2;background:#f8f8f4ee;"
        "border-bottom:1px solid #ccc;padding:8px 16px;font:14px Arial,"
        "sans-serif;display:flex;gap:22px;align-items:center;flex-wrap:wrap}"
        "#w label{display:flex;gap:6px;align-items:center}"
        "#w input{width:150px}#w b{min-width:3em}#w span{color:#666}"
        "body{padding-left:66px}svg{user-select:none}"
        "#mini{position:fixed;left:0;top:0;width:64px;height:100vh;"
        "z-index:3;background:#f8f8f4;border-right:1px solid #ccc;"
        "cursor:ns-resize;touch-action:none}"
        "#eras{display:flex;gap:4px;align-items:center}"
        "#eras button.on{background:#222;color:#fff}</style>" + PHONE +
        '<svg id="mini" preserveAspectRatio="none"></svg>'
        '<div id="phone"><h1>5,000 years of world power</h1>'
        '<div id="phonesub"></div>Swipe sideways for the rest of the '
        "chart.</div>"
        '<div id="w"><div id="eras"><strong>Years</strong>'
        + "".join(
            f'<button data-t="{t}">{name}</button>' if t else
            f"<button>{name}</button>"
            for name, t in (("All", ""), ("Bronze Age", "-3000,-1200"),
                            ("Classical", "-800,500"),
                            ("Medieval", "500,1500"),
                            ("Early modern", "1450,1800"),
                            ("Modern", "1800,2024")))
        + "</div><strong>Weights before 1850</strong>"
        + "".join(
            f'<label>{name}<input type="range" id="{i}" min="0" max="100" '
            f'value="{v}"><b id="{i}v"></b></label>'
            for i, name, v in (("wg", "Economy (GDP)", 50), ("wt", "Land", 50),
                               ("wc", "Cities", 50), ("wp", "People", 0)))
        + '<button id="wreset">Original weights</button>'
        "<span>From 1850 the chart is GDP alone, so only the earlier part "
        "moves.</span>"
        f'<a href="{REPO}" target="_blank" rel="noopener">'
        "Code and data on GitHub</a></div>")
    if TRIAL_TOKEN:
        controls = ('<meta http-equiv="origin-trial" '
                    f'content="{TRIAL_TOKEN}">') + controls
    with open(f"{root}/src/interactive.js") as f:
        script = f.read()
    assert script.count("__DATA__") == 1
    script = script.replace("__DATA__", json.dumps(data))
    assert page.count("<svg ") == 1
    page = page.replace(
        "<svg ", controls + '<div id="c"><svg ') + "</div>" \
        + "<script>" + script + "</script>"
    with open(out, "w") as f:
        f.write(page)
    print(os.path.basename(out), "written")


if __name__ == "__main__":
    main(*sys.argv[1:])
