# Rebuild method

Written 2026-12-13, before any rebuilt number was computed. The goal is
an independent estimate from the sources the chart cites, under the
method its author states, to compare with the widths measured from the
posted image. Changes made after seeing results are listed at the end.

## What the author states

- Before 1800: average of a power's share of world GDP, territory and
  city population.

- Since 1850: share of world GDP, at market exchange rates since 1970.

## Choices the author does not state

- GDP before 1820 is population times GDP per head, using Maddison's
  per-head ratios where it has them and a ratio of 1 elsewhere. Its
  first ratios are for AD 1, and every BC year uses those.

- Territory share is a polity's area over the area of all polities in
  that year. The share of all world land is reported beside it, since
  the chart does not say which was used.

- City share is a polity's city population over all listed city
  population in that year. A city is interpolated only between its
  first and last recorded years.

- People and cities outside any polity go to the band of the region
  they are in, so each component sums to 100%.

- A polity belongs to the band of its core region: where most of
  its people lived, unless it is placed by name. Empires the chart
  names go where the chart puts them. The mapping is fixed before
  results are compared.

- From 1800 to 1850 the two methods are blended linearly.

- Shares are computed every 25 years to 1800, every 10 to 1970 and
  every 2 after that, plus the years of the printed shares.

- The drawn widths are interpolated between those years and lightly
  smoothed along the time axis, so a width can differ a little from
  the computed share. Printed percentages are not smoothed.

## Known gaps

- World Bank current-dollar GDP has no Soviet Union series.

- A jump is expected at 1970, where the measure changes from purchasing
  power to market exchange rates. Since 2026-12-26 the 29-band page
  marks it with a dashed line.

## Changes after first results

None to the method, and none to the band mapping until 2026-12-25
("Band corrections" and "One band per state", below). One name-matching bug (Songhai,
Tangier and Mingrelia read as China) was fixed before any share was
looked at.

Made after seeing results: a city record now holds for up to 100
years either side, since cities recorded once appeared in a single
sample. Earlier numbers are in `dat/compare_before_city_fix.csv`.
Rome moved from 29.8 to 30.9 and Alexander from 19.6 to 19.3.

## Results

Full table: `dat/compare.csv`. Median gap from the 19 printed shares is
1.0 points and 12 are within 3. The gaps over 3 points:

- Mongols 1300: 40.2 against 31.

- Persia 500 BC: 33.9 against 27.

- Sasanian 500: 6.9 against 11.

- US and Canada 1950: 33.3 against 30.

- Spain (all Europe) 1580: 22.2 against 19.

- Caliphate 750: 20.8 against 24.

- Rome 117: 30.9 against 34.

The 12 callouts up to 1820 have a median gap of 2.5 points with
territory taken as a share of all polity area, and 6.7 as a share of
all world land. That the author used the former is an inference. The
7 later callouts, plain GDP sums, have a median gap of 0.4.

World Bank figures are missing for 11 to 13% of people in 1970 to
1980 (Russia, Vietnam, Ukraine, Poland, Taiwan and others), about 4%
in 1988 and 1 to 2% from 1990. Until 2026-12-13 those countries were
left out, so the Soviet band nearly vanished from 1970 to 1987.

Gap fill (2026-12-13): a country with no World
Bank figure in a year gets Maddison's GDP per head times two factors.
The first is that year's ratio of World Bank to Maddison GDP over the
countries both cover. The second is the country's own ratio in the
first year both sources have it, or its region's median when the World
Bank never has it (Taiwan). This is rough: it carries a country's
market-to-PPP ratio of about 1990 back to 1970. The Soviet band is now
5.3% in 1970, 4.8% in 1980 and 4.4% in 1986, after 9.6% in 1960 under
Maddison's PPP measure; that fall is mostly the change of measure.
North Korea is estimated too, but Maddison has no figure for it from
1944 to 1989, so 1970 to 1989 is interpolated across that gap.
With the fill the callouts have a median gap of 1.0 points and 12 of
19 are within 3 (before: 1.1 and 11).

## Band corrections (2026-12-25)

Found in review and changed after seeing results,
in both band maps. Largest effect on the 28 bands:

- United Kingdoms of Sweden and Norway: Britain to Other Europe. The
  name pattern for the United Kingdom matched it. Britain falls 0.69
  points in 1900 (23.09 to 22.41); 1820 to 1900 are affected.

- Indo-Scythians: Russia and steppe to India, where they ruled. Russia
  and steppe falls 4.73 points in 25 BC (4.98 to 0.24); 125 BC to 275
  are affected.

- Estado Novo: always Portugal. Its later years had gone to Africa,
  where most of its people lived. Portugal rises 0.46 points in 1974
  (0.01 to 0.47); 1970 to 1974 are affected.

- Former Yugoslav Republic of Macedonia: Greece to Other Europe, at
  most 0.02 points.

- United States of Colombia (1863 to 1865): United States to South
  America. It falls between sampled years, so nothing changes.

The gap from the 19 printed shares is unchanged: median 1.0, 12 within
3. Labels in white boxes had been placed by their position on the
original image, which put five on a neighbouring band; each band is
now named in the render scripts. `src/check_bands.py` tests both.

## One band per state (2026-12-26)

Changed after seeing results, in both band maps, after an outside
review found states split between bands.

- A state not placed by name now has one band for its whole life: that
  of the modern country where most of its people lived, counted over
  all its outlines and years. Before, each outline was placed alone,
  so 54 states were split across the 28 bands. Twelve still change
  band. Those changed overlord, and a member state goes with the
  empire it belonged to (Bohemia and Milan with the Holy Roman Empire,
  Kuwait with Britain).

- Where the seat and heartland were elsewhere, the state is placed by
  name: Axum in Africa, the Zengids and Yarubids in the Middle East,
  Greco-Bactria, the Ghaznavids and the Ghurids in Persia, Mrauk U in
  Southeast Asia, the Hunnic
  Empire in other Europe. The 16-band map also names the Yuezhi,
  Uyghurs, Kara-Khanids and early Seljuks as Central Asia, as the
  28-band map does.

- Matched by the wrong name pattern before: Beylik of Tunis (Turks, now
  Africa), Duchy of Athens (Greece, now other Europe). The English
  Colonial Empire is now all Britain.

- The Central Asian khanates (Bukhara, Khiva, Kokand, Kazakh) stay with
  Central Asia after 1800, until Russia's own borders take them in.

- The step that gives coastal cells to the nearest country no longer
  wraps from the North Pole to Antarctica.

Largest effects on the 28 bands, in points:

- Kush now keeps Egypt's 25th dynasty: Africa rises 9.17 in 700 BC
  (2.00 to 11.17) and Egypt falls 9.39.

- The Ghaznavids and Ghurids are now Persia throughout. Most of their
  people lived in India, but the Ghaznavids ruled from Ghazni until
  1163 and only then from Lahore, and the Ghurids came from Ghor; both
  places are in today's Afghanistan, which is in the Persia band, and
  both courts were Persian in culture. India falls 4.53 in 1025 (23.43
  to 18.90) and Persia rises 4.16 in 1200 (0.78 to 4.94). The Delhi
  Sultanate, from 1206, is India. This one is arguable. Capitals
  and dates: https://en.wikipedia.org/wiki/Ghaznavids and
  https://en.wikipedia.org/wiki/Ghurid_dynasty

- Greco-Bactria: India falls 5.03 in 150 BC (25.10 to 20.06).

- Zengids: the Middle East rises 4.90 in 1175 (2.08 to 6.98).

- Almoravids, now all Africa: Spain falls 4.54 in 1125 (5.48 to 0.94).

- Kimeks and Kipchaks: Central Asia rises 3.28 in 1150 (0.07 to 3.35)
  and Russia and steppe falls as much.

The page had two faults fixed the same day: it contained its data twice,
and with every chosen measure missing in a year the sliders could fall
back to People. The colors are now this project's own.

## Canada apart from the United States (2026-12-26)

A reader from Canada objected to being bundled with the United States,
as the original chart does. In the finer bands Canada is now its own
band, between the United States and Britain. The rule was set before
the new shares were seen:

- The border data has Canada as a state from 1932. Before that its land
  is British and counts as Britain, like every other colony, so the
  band is nearly empty from 1867 to 1931.

- Land in Canada that the border data gives to no state is North and
  Central America until Confederation in 1867, and Canada after. Until
  now it was the United States from 1776.

The United States in 1950 is 31.45 (33.31 with Canada) and in 2024 it
is 26.44 (28.40). Canada is 1.86 and 1.96. From 1776 to 1866 about
0.1 points at most pass from the United States to North and Central
America. No other band changes. The 16-band page keeps the two together,
so that it can be compared with the original's printed shares.

## Assyria while it held Egypt (2026-12-26)

A reader asked why Assyria looked smaller than Sumer. Part of the answer
was a mistake here: from 650 to 616 BC the border data calls the empire
"Assyrian Egypt", and the name rule for Egypt matched it first. It is
now in the Middle East band, in both band maps. That band rises from
9.01 to 28.68 in 650 BC and from 5.20 to 28.45 in 625 BC, and Egypt
falls by as much (19.67 and 23.25 to about zero). No other year or band
changes. Every other state whose name matches the rules of two bands was
looked at, and each is in the band intended.

## Rerun

Sources and checksums are in `raw/MANIFEST.tsv`. All inputs are in
`raw/` (the HYDE grid is 660 MB).

    python3.11 -I src/rebuild.py "$PWD" raw/hyde/population.nc \
        raw/naturalearth/countries.geojson raw/seshat/cliopatria.geojson
    python3.11 -E src/compare.py .
    python3.11 -E src/render_rebuilt.py .

## Finer bands (2026-12-13)

world-power-split.html uses 29 bands in place of the chart's 16; the
assignment rules are in src/bandmap_split.py. Changes:

- Western Europe becomes Portugal, Spain, France, Franks, German lands
  and Habsburgs, and other Europe (Italy is in the last, unlabeled).

- The Franks are one band until 843; West Franks then count as France
  and East Franks as German lands.

- Byzantium is its own band, apart from Rome. Other successor states
  fall where they sat: the Visigothic Kingdom (from 426) in Spain,
  Ostrogoths and Lombards in other Europe, the Vandal Kingdom (from
  439) in Africa. Before those kingdoms the border data has the peoples
  as separate entries, placed by where most of them lived: the Vandals
  in Spain, the Visigoths in other Europe.

- Seljuks, Rum, the Anatolian beyliks, Ottomans and Turkey are one
  Turkish band, apart from the Arab caliphates. It closes about 1300
  and reopens with the Ottomans.

- China is split into Han-ruled states and non-Han dynasties (Northern
  Wei, Liao, Western Xia, Jurchen Jin, Qing, Tibet, Nanzhao and others
  listed in the file). Yuan stays with the Mongols.

- The Americas are split into South America and North and Central
  America.

- A bar across the Greek band marks Alexander's death in 323 BC.

- The Netherlands (with its colonies) is its own band.

- Kievan Rus' is its own band until it breaks up. Ukraine is a band of
  the principalities on Ukrainian land (Kiev, Chernigov, Pereyaslavl,
  Halych, Volhynia), the Zaporozhian Cossacks and Ukraine since 1991.
  Land under the Russian Empire and USSR stays with Russia and
  steppe. Peoples who crossed that land go where most of their
  people lived: the Avars, Magyars and Huns to other Europe.

- Zoom in time (built 2026-12-13). Fitting the zoomed chart to the
  window was dropped because the text became unreadably small. A strip at the
  left edge shows all 5,000 years on an even scale: drag its window
  to pan, its ends to resize, click elsewhere to jump. Era buttons
  set fixed spans, dragging down the chart zooms to that stretch and
  a double-click returns to the whole. A zoomed span is drawn on an
  even time scale. The span goes in the address with the weights:
  world-power-split.html#w=50,50,50,0&t=-600,-200. Every name links
  to its Wikipedia article (src/wiki.py, checked by
  src/check_wiki.py).

- The subtitle and footnote state the weights the sliders are set to,
  and a label that would print over a larger one is left out.

- Founders' dates checked by search on 2026-12-13: Zoroaster has no
  consensus (c. 1500 to 1000 BC is now common, 7th to 6th century BC
  the older view), and the Buddha's death is put anywhere from 483 to
  about 370 BC. Laozi's date was not confirmed.

- Dots mark Zoroaster, Laozi, Buddha, Socrates, Jesus and Muhammad.
  The dates are approximate. Only the first three were searched for
  (above); no check of the other three is recorded.

- Events: the atomic bomb is removed; Gutenberg's press (c. 1450) and
  the Peace of Westphalia (1648) are added.

- A fourth slider, People (HYDE population share), starts at zero so
  the default view is the original's three-way average;
  #w=0,0,0,100 is people alone.

- The other three sliders set the weights of GDP, land and cities
  before 1850, fading out from 1800.
  The page holds the three measures separately and redraws in the
  browser (src/interactive.js). Weights can be preset in the address:
  world-power-split.html#w=100,0,0 is GDP alone.

- The crusader states (Latin Empire, Edessa, Antioch, Jerusalem,
  Tripoli, Kingdom of Cyprus) count as other Europe.

- Era captions from the original (Renaissance, Industrial Revolution,
  Napoleon, World War I & II and the like) and the 2022 ChatGPT event
  are left off, so every label names a state or a people.

Rerun:

    python3.11 -I src/rebuild.py "$PWD" raw/hyde/population.nc \
        raw/naturalearth/countries.geojson raw/seshat/cliopatria.geojson \
        _split
    python3.11 -E src/render_split.py "$PWD"
