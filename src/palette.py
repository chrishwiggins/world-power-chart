"""The rebuilt charts' own colors, one per band.

Chosen for these pages, not taken from the original chart. Europe is a
run of greens; elsewhere neighbors differ in hue or lightness.
"""

SPLIT = {
    "Africa": "#a4492f",
    "South America": "#e08a3c",
    "North and Central America": "#f3cf8e",
    "United States": "#24656b",
    "Canada": "#e2583e",
    "Britain": "#7b2d43",
    "Portugal": "#dcebc0",
    "Spain": "#a3c76d",
    "France": "#43854a",
    "Franks": "#86bfa0",
    "German lands and Habsburgs": "#23573a",
    "Netherlands": "#dfe06a",
    "Other Europe": "#b4cdb9",
    "Rome": "#b8323f",
    "Byzantium": "#e79aa2",
    "Greece": "#2f74b5",
    "Egypt": "#e6b91e",
    "Mesopotamia, Arab caliphates and Middle East": "#1c4a66",
    "Turks (Seljuks, Ottomans, Turkey)": "#7cc0d0",
    "Persia": "#b03a78",
    "India": "#687a22",
    "Rus'": "#f2bfa5",
    "Ukraine": "#6aa5e0",
    "Russia and steppe": "#36508a",
    "Central Asia and Mongols": "#b08a62",
    "Non-Han dynasties and Tibet": "#c3b1e1",
    "China (Han-ruled)": "#7a45ad",
    "Japan and Korea": "#efc75e",
    "Southeast Asia and Australia": "#8a5a2b",
}

# the 16-band chart: each band takes the color of its largest part
ORIGINAL16 = {
    "Africa": "Africa", "Americas": "South America",
    "United States": "United States", "Britain": "Britain",
    "Western Europe": "France", "Rome and Byzantium": "Rome",
    "Greece": "Greece", "Egypt": "Egypt",
    "Mesopotamia and Middle East":
        "Mesopotamia, Arab caliphates and Middle East",
    "Persia": "Persia", "India": "India",
    "Russia and steppe": "Russia and steppe",
    "Central Asia": "Central Asia and Mongols",
    "China": "China (Han-ruled)", "Japan and Korea": "Japan and Korea",
    "Southeast Asia and Australia": "Southeast Asia and Australia",
}
COLORS16 = {band: SPLIT[like] for band, like in ORIGINAL16.items()}


def luminance(color):
    def linear(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (linear(int(color[i:i + 2], 16)) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def dark_text(color):
    """True when near-black text reads better than white on the color."""
    lum = luminance(color)
    return (lum + 0.05) / (luminance("#1d1d1b") + 0.05) > 1.05 / (lum + 0.05)


def write(path, colors, top, bottom):
    """A colors.csv as render.main reads it, one flat color per band."""
    with open(path, "w") as f:
        f.write("y_px,band,color\n")
        for band, color in colors.items():
            for y in (top, bottom):
                f.write(f'{y},"{band}",{color}\n')
