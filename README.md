# 5,000 years of world power

An interactive stacked-band chart of how the world's power was shared
among empires and regions from 3000 BC to 2024, rebuilt from public
data.

## Credit

The idea, the design and the method are from an infographic by
Global Investor (@GLBinvestor on X), "5,000 YEARS OF WORLD POWER",
posted 2026-12-08:

https://x.com/GLBinvestor/status/2130257680468185228

This repository is an independent replication and extension. It does
not contain the author's data, and nothing here is endorsed by them.
Neither the original image nor the replica measured from it is
included; see the post. The label wording and layout follow it; the
colors are this project's own (`src/palette.py`).

## What is here

The main chart is at https://world-power-split.pages.dev/.

Two charts, each a single self-contained HTML file. Open one in a
browser; nothing needs to be installed or served.

- `world-power-split.html`: the main chart. 28 bands, recomputed from
  the sources the infographic cites, with controls (below).

- `world-power-rebuilt.html`: the same recomputation in the original's
  16 bands, for comparing against the original.

The `.png` beside each is a screenshot of its default view.

## Using the main chart

- Weights. Four sliders set how much the economy (GDP), land, cities and
  people count before 1850, fading out from 1800. The default is the
  original's rule: an equal average of GDP, land and cities. From 1850
  the chart is GDP alone, so only the earlier part moves.

- Zoom in time. The strip on the left edge shows all 5,000 years.
  Drag its window to pan, drag the window's ends to resize, or click
  elsewhere on it to jump. The era buttons set fixed spans. Dragging
  down across the chart zooms to that stretch; a double-click returns
  to the whole.

- Links. Every name opens its English Wikipedia article.

- Address. The state is in the address, so a view can be reopened:
  `world-power-split.html#w=50,50,50,0&t=-600,-200` is the default
  weights, zoomed to 600 BC to 200 BC.

## Method in one paragraph

Each cell of a population grid (HYDE 3.3) is assigned, at sampled years
(every 25 before 1800), to the polity whose borders contain it (Seshat
Cliopatria), and each polity to a band. A band's share before 1800 is
the average of three shares: GDP (people times Maddison income),
territory (share of all land under any polity) and city population
(Chandler and Modelski lists). The two rules are blended from 1800 to
1850. From 1850 it is the share of world GDP: Maddison to 1969, World
Bank market-rate dollars from 1970. The full account, every choice made
where the infographic is silent, and how close the result comes to the
19 shares printed on the original are in `doc/rebuild-method.md`.

## How far to trust it

- It is a second estimate under the stated method, not a correction
  of the original. Against the original's 19 printed shares the
  16-band rebuild has a median gap of 1.0 points; 12 are within 3.

- The one-third weights are arbitrary, which is why the sliders exist.

- Before AD 1 the inputs are thin: population is modelled at
  1,000-year steps, income ratios are those of AD 1, and city lists
  are sparse, so the early bands are jagged.

- The drawn widths are lightly smoothed; the printed percentages are
  not.

- Which states count as which band is a judgment. The rules are
  readable in `src/bandmap_split.py`.

## Sources

The first six are under CC BY 4.0 as listed by the hosts below, and
Natural Earth is in the public domain. The files in `raw/` are
unmodified; the tables in `dat/` are computed from them.

- Maddison Project Database 2023, Bolt and van Zanden (GDP per head and
  population): https://doi.org/10.34894/INZBF2

- HYDE 3.3, Klein Goldewijk and others (gridded population):
  https://doi.org/10.24416/UU01-94FNH0, read from a mirror at
  https://zenodo.org/records/23208896

- Our World in Data (population by country), combining HYDE, Gapminder
  and UN World Population Prospects, whose own terms also apply:
  https://ourworldindata.org/grapher/population

- Cliopatria, Seshat Global History Databank (polity borders through
  time): https://github.com/Seshat-Global-History-Databank/cliopatria

- Reba, Reitsma and Seto 2016, digitizing Chandler and Modelski (city
  populations): https://doi.org/10.6084/m9.figshare.2059494,
  https://doi.org/10.6084/m9.figshare.2059497 and
  https://doi.org/10.6084/m9.figshare.2059500

- World Bank, World Development Indicators, GDP in current US dollars:
  https://data.worldbank.org/indicator/NY.GDP.MKTP.CD

- Natural Earth, 1:50m country outlines (not cited by the original;
  added here): https://www.naturalearthdata.com

Download addresses, byte counts and SHA-256 checksums are in
`raw/MANIFEST.tsv`. Each source keeps its own license.

## Getting the inputs

Two inputs are too large for the repository. From the repository
root:

    curl -L -o raw/hyde/population.nc \
      https://zenodo.org/api/records/23208896/files/population.nc/content
    unzip -o raw/seshat/cliopatria.geojson.zip -d raw/seshat

Check `population.nc` against the checksum in `raw/MANIFEST.tsv`.

## Rebuilding

Needs Python 3.11 with numpy, pillow, h5py and openpyxl. Each rebuild
takes about two minutes.

    python3.11 -I src/rebuild.py "$PWD" raw/hyde/population.nc \
      raw/naturalearth/countries.geojson raw/seshat/cliopatria.geojson \
      _split
    python3.11 -E -B src/render_split.py "$PWD"

Leave off `_split` and run `src/render_rebuilt.py` for the 16-band
chart. `AGENTS.md` has the full map of scripts and the checks to run.

## License

- Code (`src/`, and the script in the built pages): MIT, see `LICENSE`.

- Tables in `dat/` and the documents: CC BY 4.0,
  https://creativecommons.org/licenses/by/4.0/, by
  Chris Wiggins (chris.wiggins@gmail.com).

- Neither covers the chart's idea, design, title, label text or
  printed shares, which are from @GLBinvestor's infographic, or the
  files in `raw/`, which keep their own terms.
