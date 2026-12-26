#!/usr/bin/env python3.11
"""Draw a chart as a vector page from datdir/bands.csv and datdir/colors.csv.

usage: render.py datdir out.html

Text positions are in the coordinates of a 1568-wide view of the original.
"""
import csv
import sys
from html import escape

STEP = 100
GRID = True              # draw the gridlines and year labels
S = 2730 / 1568          # view coordinates to original pixels
X0, X1 = 191.5, 2291.0
Y0, Y1 = 389, 3887

# x, y, size, text ; "d" marks dark text
LABELS = """
353 254 30 ANCIENT EGYPT
749 255 30 MESOPOTAMIA
158 290 15.5 Caral
701 298 15.5 Sumer
1102 306 21 INDUS VALLEY
276 348 15.5 Old Kingdom
570 348 15.5 Akkad
291 413 15.5 Middle Kingdom
606 431 20 BABYLON
427 490 15.5 New Kingdom
760 499 15.5 Hittites
149 506 12 Olmec
1210 507 20 SHANG
1026 524 20 VEDIC INDIA
687 591 20 ASSYRIA
1175 591 20 ZHOU
137 599 15.5 Kush
828 625 15.5 Mahajanapadas
949 629 12 Scythians
593 637 21 PERSIAN EMPIRE
1147 659 15.5 Warring States
593 663 12.5 . 27% share, 500 BC
382 678 17 ALEXANDER & HEIRS
772 681 21 MAURYA EMPIRE
1157 699 31 HAN DYNASTY
382 700 12.5 . 19% share, 250 BC
603 727 15.5 Parthians
1157 736 17 . 25% share, AD 1
370 759 30 ROMAN EMPIRE
956 771 15.5 Kushans
370 797 17 . 34% share, 117
1167 880 15.5 Six Dynasties
817 887 21 GUPTA EMPIRE
379 921 19 BYZANTINE EMPIRE
570 932 12.5 SASANIAN EMPIRE
570 948 12.5 . 11% share, 500
167 978 15.5 Maya
1082 1005 20 TANG
509 1017 21 ISLAMIC CALIPHATE
509 1043 12.5 . 24% share, 750
251 1058 15.5 d Franks
762 1065 14.5 Chola, Pala & Rashtrakuta
347 1111 13 Byzantium
422 1133 15.5 Fatimids
1083 1137 20 SONG
842 1161 15.5 Seljuk Turks
484 1172 12 Seljuks
613 1211 15.5 Delhi Sultanate
893 1232 22 MONGOL EMPIRE & KHANATES
432 1250 15.5 Mamluks
893 1259 13 . 31% share, 1300
1284 1271 11 Majapahit
316 1279 15 d Medieval kingdoms
627 1280 15 Vijayanagara & Sultanates
875 1289 15 Timurids
1097 1296 20 MING
325 1306 15 d Renaissance
142 1308 13 Songhai
303 1383 20 d SPANISH EMPIRE
481 1399 11.5 OTTOMAN EMPIRE
303 1409 12.5 d . 19% share (all Europe), 1580
481 1413 11.5 . 10% share, 1580
684 1425 25 MUGHAL EMPIRE
839 1446 15 Muscovy
684 1457 15.5 . 17% share, 1700
311 1475 15 d Dutch Golden Age
325 1528 15 d Louis XIV's France
864 1579 13 RUSSIAN EMPIRE
864 1596 12 . 12% share, 1750
1080 1603 30 QING DYNASTY
1080 1641 16.5 . 24% share, 1820
495 1643 15 d Napoleon
292 1668 15 Industrial Revolution
683 1751 15 d Industrialising Europe
1173 1850 15 Century of humiliation
512 1855 31 BRITISH EMPIRE
512 1894 17 . 20% share, 1913
857 1917 27 d EUROPEAN IMPERIALISM
857 1951 16.5 d . 31% share, 1913
867 1986 15 d World War I & II
369 2018 31 UNITED STATES
1196 2035 12 Mao era
369 2056 17 . 30% share (incl. Canada), 1950
1109 2064 13 SOVIET UNION
1028 2134 13 Russia
1192 2137 17 d JAPAN & KOREA
1192 2160 12 d . 17% share, 1994
379 2190 20 UNITED STATES
721 2190 20 d EUROPE
1084 2195 20 CHINA
556 2211 20 UK
379 2216 12 . 28% share (incl. Canada), 2024
721 2216 12 d . 18% share, 2024
1085 2222 12 . 18% share, 2024
"""

# x, y, band (its color is the border), width, text
PILLS = [
    (231, 499, "Greece", 76, "Mycenaeans"),
    (268, 650, "Greece", 100, "Classical Greece"),
    (855, 1106, "Russia and steppe", 73, "Kievan Rus'"),
    (263, 1137, "Western Europe", 118, "Holy Roman Empire"),
    (1265, 1172, "Southeast Asia and Australia", 86, "Khmer Empire"),
    (153, 1238, "Africa", 72, "Mali Empire"),
    (199, 1284, "Americas", 76, "Aztec & Inca"),
    (1237, 1470, "Japan and Korea", 101, "Tokugawa Japan"),
    (159, 1903, "Americas", 83, "Latin America"),
    (1260, 1903, "Japan and Korea", 98, "Empire of Japan"),
    (952, 2145, "Mesopotamia and Middle East", 72, "Middle East"),
    (136, 2186, "Africa", 40, "Africa"),
    (944, 2202, "India", 34, "India"),
    (1253, 2199, "Southeast Asia and Australia", 117, "SE Asia & Australia"),
]

# true y, text y (they differ where the original bends the leader line)
EVENTS = [
    (223, 223, "c. 3100 BC", "Writing invented (Sumer)"),
    (296, 296, "c. 2560 BC", "Great Pyramid of Giza"),
    (431, 431, "c. 1754 BC", "Code of Hammurabi"),
    (524, 524, "c. 1200 BC", "Bronze Age collapse"),
    (595, 595, "776 BC", "First Olympic Games"),
    (671, 671, "323 BC", "Alexander the Great dies"),
    (688, 688, "221 BC", "China unified"),
    (721, 721, "27 BC", "Augustus, first Roman emperor"),
    (811, 811, "220", "Han dynasty falls"),
    (910, 910, "476", "Fall of Western Rome"),
    (967, 967, "622", "Rise of Islam"),
    (1124, 1124, "1024", "Song China: paper money"),
    (1195, 1195, "1206", "Genghis Khan"),
    (1214, 1214, "1258", "Mongols sack Baghdad"),
    (1249, 1249, "1347", "Black Death"),
    (1290, 1290, "1453", "Fall of Constantinople"),
    (1301, 1306, "1492", "Columbus reaches the Americas"),
    (1331, 1331, "1521", "Conquest of the Americas"),
    (1416, 1416, "1600", "East India Company"),
    (1509, 1509, "1687", "Newton's Principia"),
    (1584, 1584, "1757", "Battle of Plassey"),
    (1605, 1605, "1776", "US independence"),
    (1735, 1735, "1839", "Opium Wars"),
    (1816, 1816, "1869", "Suez Canal"),
    (1822, 1829, "1871", "German unification"),
    (1857, 1857, "1884", "Berlin Conference"),
    (1937, 1937, "1914", "World War I"),
    (2005, 2005, "1939", "World War II"),
    (2021, 2021, "1945", "Atomic bomb"),
    (2026, 2034, "1947", "India independent"),
    (2031, 2047, "1949", "People's Republic of China"),
    (2109, 2109, "1978", "China opens up"),
    (2144, 2144, "1991", "USSR collapses"),
    (2228, 2228, "2022", "ChatGPT"),
]

YEARS = [(223, "3,000 BC"), (307, "2,500 BC"), (391, "2,000 BC"),
         (475, "1,500 BC"), (559, "1,000 BC"), (642, "500 BC"),
         (726, "AD 1"), (822, "250"), (920, "500"), (1017, "750"),
         (1114, "1000"), (1211, "1250"), (1309, "1500"), (1363, "1550"),
         (1416, "1600"), (1470, "1650"), (1523, "1700"), (1577, "1750"),
         (1631, "1800"), (1698, "1825"), (1766, "1850"), (1832, "1875"),
         (1900, "1900"), (1967, "1925"), (2034, "1950"), (2102, "1975"),
         (2169, "2000"), (2234, "2024")]


# band (of the original 16) that each title in LABELS belongs to
HOME = {
    'ANCIENT EGYPT': 'Egypt',
    'MESOPOTAMIA': 'Mesopotamia and Middle East',
    'Caral': 'Americas',
    'Sumer': 'Mesopotamia and Middle East',
    'INDUS VALLEY': 'India',
    'Old Kingdom': 'Egypt',
    'Akkad': 'Mesopotamia and Middle East',
    'Middle Kingdom': 'Egypt',
    'BABYLON': 'Mesopotamia and Middle East',
    'New Kingdom': 'Egypt',
    'Hittites': 'Mesopotamia and Middle East',
    'Olmec': 'Americas',
    'SHANG': 'China',
    'VEDIC INDIA': 'India',
    'ASSYRIA': 'Mesopotamia and Middle East',
    'ZHOU': 'China',
    'Kush': 'Africa',
    'Mahajanapadas': 'India',
    'Scythians': 'Russia and steppe',
    'PERSIAN EMPIRE': 'Persia',
    'Warring States': 'China',
    'ALEXANDER & HEIRS': 'Greece',
    'MAURYA EMPIRE': 'India',
    'HAN DYNASTY': 'China',
    'Parthians': 'Persia',
    'ROMAN EMPIRE': 'Rome and Byzantium',
    'Kushans': 'Central Asia',
    'Six Dynasties': 'China',
    'GUPTA EMPIRE': 'India',
    'BYZANTINE EMPIRE': 'Rome and Byzantium',
    'SASANIAN EMPIRE': 'Persia',
    'Maya': 'Americas',
    'TANG': 'China',
    'ISLAMIC CALIPHATE': 'Mesopotamia and Middle East',
    'Franks': 'Western Europe',
    'Chola, Pala & Rashtrakuta': 'India',
    'Byzantium': 'Rome and Byzantium',
    'Fatimids': 'Egypt',
    'SONG': 'China',
    'Seljuk Turks': 'Central Asia',
    'Seljuks': 'Mesopotamia and Middle East',
    'Delhi Sultanate': 'India',
    'MONGOL EMPIRE & KHANATES': 'Central Asia',
    'Mamluks': 'Egypt',
    'Majapahit': 'Southeast Asia and Australia',
    'Medieval kingdoms': 'Western Europe',
    'Vijayanagara & Sultanates': 'India',
    'Timurids': 'Central Asia',
    'MING': 'China',
    'Renaissance': 'Western Europe',
    'Songhai': 'Africa',
    'SPANISH EMPIRE': 'Western Europe',
    'OTTOMAN EMPIRE': 'Mesopotamia and Middle East',
    'MUGHAL EMPIRE': 'India',
    'Muscovy': 'Russia and steppe',
    'Dutch Golden Age': 'Western Europe',
    "Louis XIV's France": 'Western Europe',
    'RUSSIAN EMPIRE': 'Russia and steppe',
    'QING DYNASTY': 'China',
    'Napoleon': 'Western Europe',
    'Industrial Revolution': 'Britain',
    'Industrialising Europe': 'Western Europe',
    'Century of humiliation': 'China',
    'BRITISH EMPIRE': 'Britain',
    'EUROPEAN IMPERIALISM': 'Western Europe',
    'World War I & II': 'Western Europe',
    'UNITED STATES': 'United States',
    'Mao era': 'China',
    'SOVIET UNION': 'Russia and steppe',
    'Russia': 'Russia and steppe',
    'JAPAN & KOREA': 'Japan and Korea',
    'EUROPE': 'Western Europe',
    'CHINA': 'China',
    'UK': 'Britain',
}

def text(x, y, size, s, fill="#222", anchor="middle", bold=False):
    w = ' font-weight="bold"' if bold else ""
    return (f'<text x="{x * S:.1f}" y="{y * S:.1f}" font-size="{size * S:.1f}"'
            f' fill="{fill}" text-anchor="{anchor}"{w}>{escape(s)}</text>')


def line(x1, y1, x2, y2, stroke, width=1.5, opacity=1.0):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"'
            f' stroke="{stroke}" stroke-width="{width}"'
            f' stroke-opacity="{opacity}"/>')


def main(datdir, out):
    with open(f"{datdir}/bands.csv") as f:
        rows = list(csv.reader(f))
    names = rows[0][1:]
    data = [[float(v) for v in r] for r in rows[1:]]
    stops = {}
    with open(f"{datdir}/colors.csv") as f:
        for r in csv.DictReader(f):
            stops.setdefault(r["band"], []).append(
                (int(r["y_px"]), r["color"]))

    ys = [Y0] + [r[0] for r in data] + [Y1]
    edges = []
    for r in [data[0]] + data + [data[-1]]:
        acc, e = X0, [X0]
        for share in r[1:]:
            acc += share * (X1 - X0)
            e.append(min(acc, X1))
        edges.append(e)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2730 4096" '
           'font-family="Liberation Sans, Arimo, Arial, sans-serif">',
           '<rect width="2730" height="4096" fill="#f8f8f4"/>', "<defs>"]
    for j, name in enumerate(names):
        svg.append(f'<linearGradient id="g{j}" gradientUnits="userSpaceOnUse"'
                   f' x1="0" y1="{Y0}" x2="0" y2="{Y1}">')
        svg += [f'<stop offset="{(y - Y0) / (Y1 - Y0):.4f}" stop-color="{c}"/>'
                for y, c in stops[name]]
        svg.append("</linearGradient>")
    svg.append("</defs>")

    for j, name in enumerate(names):
        right = [(e[j + 1], y) for e, y in zip(edges, ys)]
        left = [(e[j], y) for e, y in zip(edges, ys)][::-1]
        d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in right + left) + "Z"
        svg.append(f'<path d="{d}" fill="url(#g{j})">'
                   f"<title>{escape(name)}</title></path>")
    for j in range(len(names) - 1):
        # hairline between neighbors, only where both bands have width
        d, pen = "", False
        for e, y in zip(edges, ys):
            x = e[j + 1]
            if x - e[j] > 1.5 and e[j + 2] - x > 1.5:
                d += f"{'L' if pen else 'M'}{x:.1f} {y:.1f}"
                pen = True
            else:
                pen = False
        svg.append(f'<path d="{d}" fill="none" stroke="#fff" '
                   'stroke-width="1.6" stroke-opacity="0.8"/>')

    # One line every STEP years: the changing gap between lines shows how
    # much the time axis is stretched.
    anchors = [(float(lab.replace(",", "").replace("AD ", "")
                      .replace(" BC", "")) * (-1 if "BC" in lab else 1), y)
               for y, lab in YEARS]
    at, px = zip(*anchors)

    def y_of(year):
        for i in range(len(at) - 1):
            if at[i] <= year <= at[i + 1]:
                f = (year - at[i]) / (at[i + 1] - at[i])
                return px[i] + f * (px[i + 1] - px[i])
        raise ValueError(year)

    for year in (list(range(-3000, 2001, STEP)) + [2024]) if GRID else []:
        y = y_of(year or 1)
        major = year % 500 == 0
        label = (f"{-year:,} BC" if year < 0 else
                 "AD 1" if year == 0 else str(year))
        svg.append(line(X0 - 10, y * S, X1, y * S, "#fff",
                        3 if major else 1.3, 0.85 if major else 0.5))
        svg.append(text(102, y + 4, 13.5 if major else 10.5, label,
                        "#222" if major else "#666", "end", major))

    for i, pct in enumerate(["0%", "25%", "50%", "75%", "100%"]):
        x = (X0 + i * (X1 - X0) / 4) / S
        svg.append(line(x * S, 368, x * S, Y0, "#333", 2.5))
        svg.append(line(x * S, Y1, x * S, Y1 + 22, "#333", 2.5))
        svg.append(text(x, 205, 13.5, pct, "#444"))
        svg.append(text(x, 2261, 13.5, pct, "#444"))

    for y, ty, year, what in EVENTS:
        svg.append(line(X1, y * S, 1323 * S, y * S, "#555", 2))
        svg.append(line(1323 * S, y * S, 1332 * S, ty * S, "#555", 2))
        svg.append(text(1334, ty + 5, 13.5, f"{year}\u00a0\u00a0{what}", "#333",
                        "start"))

    for raw in LABELS.strip().splitlines():
        x, y, size, s = raw.split(" ", 3)
        dark = s.startswith("d ")
        if dark:
            s = s[2:]
        sub = s.startswith(". ")
        if sub:
            s = s[2:]
        svg.append(text(float(x), float(y) + float(size) * 0.35, float(size),
                        s, "#1d1d1b" if dark else "#fff", bold=not sub))

    for x, y, band, w, s in PILLS:
        border = min(stops[band], key=lambda c: abs(c[0] - y * S))[1]
        svg.append(f'<rect x="{(x - w / 2) * S:.1f}" y="{(y - 9) * S:.1f}" '
                   f'width="{w * S:.1f}" height="{18 * S:.1f}" rx="10" '
                   f'fill="#fff" fill-opacity="0.92" stroke="{border}" '
                   'stroke-width="3"/>')
        svg.append(text(x, y + 4, 12, s, bold=True))

    svg += [
        text(784, 55, 60, "5,000 YEARS OF WORLD POWER", "#161616", bold=True),
        text(784, 93, 22, "Width = each power's share of the world's economy, "
             "land and cities*", "#444"),
        text(784, 116, 15.5, f"A line every {STEP} years: the time scale stretches "
             "toward the present", "#777"),
        text(713, 182, 13.5, "SHARE OF WORLD POWER", "#333", bold=True),
        text(63, 2304, 14, "*Before 1800: average of shares of world GDP, "
             "territory and city population. Since 1850: share of world GDP "
             "(at market exchange rates since 1970).", "#666", "start"),
        text(63, 2320, 14, "Sources as cited: Maddison Project, HYDE 3.3, "
             "Seshat Cliopatria, Chandler & Modelski (Reba et al. 2016), "
             "World Bank. Ancient figures are rough estimates.", "#666",
             "start"),
        text(63, 2340, 14, "Replica digitized from @GLBinvestor's chart "
             "posted on X, 2026-12-08.", "#666", "start"),
        "</svg>",
    ]
    with open(out, "w") as f:
        f.write("<!DOCTYPE html><meta charset='utf-8'>"
                "<title>5,000 years of world power (replica)</title>"
                "<style>body{margin:0;background:#f8f8f4}"
                "svg{display:block;width:100%;height:auto}</style>"
                + "\n".join(svg))


if __name__ == "__main__":
    main(*sys.argv[1:])
