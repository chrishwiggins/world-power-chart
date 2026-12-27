#!/usr/bin/env python3.11
"""Check the band of known states, and of each label on the split page.

usage: check_bands.py ROOT

Reads dat/polity_bands*.csv and world-power-split.html, so run it after
a rebuild and a render. Exit status 1 if anything is in the wrong band.
"""
import csv
import json
import re
import sys

# polity: its band in the 29-band table, its band in the 16-band table
STATES = {
    "Roman Empire": ("Rome", "Rome and Byzantium"),
    "Macedonian Empire": ("Greece", "Greece"),
    "Former Yugoslav Republic of Macedonia": ("Other Europe",
                                              "Western Europe"),
    "United Kingdom": ("Britain", "Britain"),
    "British Raj": ("Britain", "Britain"),
    "United Kingdoms of Sweden and Norway": ("Other Europe",
                                             "Western Europe"),
    "United States of America": ("United States", "United States"),
    "Canada": ("Canada", "United States"),
    "Estado Novo": ("Portugal", "Western Europe"),
    "Beylik of Tunis": ("Africa", "Africa"),
    "Duchy of Athens": ("Other Europe", "Western Europe"),
    "English Colonial Empire": ("Britain", "Britain"),
    "Kingdom of Axum": ("Africa", "Africa"),
    "Assyrian Egypt": ("Mesopotamia, Arab caliphates and Middle East",
                       "Mesopotamia and Middle East"),
    "Zengid Dynasty": ("Mesopotamia, Arab caliphates and Middle East",
                       "Mesopotamia and Middle East"),
    "Khanate of Khiva": ("Central Asia and Mongols", "Central Asia"),
    "Khanate of Kokand": ("Central Asia and Mongols", "Central Asia"),
    "Kazakh Khanate": ("Central Asia and Mongols", "Central Asia"),
    "Ghaznavid Empire": ("Persia", "Persia"),
    "Ghurid Dynasty": ("Persia", "Persia"),
    "Scythia": ("Russia and steppe", "Russia and steppe"),
    "Indo-Scythians": ("India", "India"),
    "Songhai Empire": ("Africa", "Africa"),
    "Ming Dynasty": ("China (Han-ruled)", "China"),
    "Qing Dynasty": ("Non-Han dynasties and Tibet", "China"),
}
PILLS = {
    "Mycenaeans": "Greece",
    "Kievan Rus'": "Rus'", "Holy Roman Empire": "German lands and Habsburgs",
    "Khmer Empire": "Southeast Asia and Australia", "Mali Empire": "Africa",
    "Tokugawa Japan": "Japan and Korea", "Latin America": "South America",
    "Empire of Japan": "Japan and Korea",
    "Middle East": "Mesopotamia, Arab caliphates and Middle East",
    "Africa": "Africa", "India": "India", "Canada": "Canada",
    "SE Asia & Australia": "Southeast Asia and Australia",
}


def main(root):
    wrong = []
    for i, tag in enumerate(("_split", "")):
        have = {}
        with open(f"{root}/dat/polity_bands{tag}.csv") as f:
            for r in csv.DictReader(f):
                have.setdefault(r["polity"], set()).add(r["band"])
        for state, want in STATES.items():
            if have.get(state) != {want[i]}:
                wrong.append(f"polity_bands{tag}: {state} is in "
                             f"{have.get(state)}, not {want[i]}")
    with open(f"{root}/world-power-split.html") as f:
        data = json.loads(re.search(r"^const D = (\{.*\});$", f.read(),
                                    re.M).group(1))
    got = {p["s"]: data["bands"][p["lo"]] for p in data["pills"]}
    for s in sorted(PILLS.keys() | got.keys()):
        if got.get(s) != PILLS.get(s):
            wrong.append(f"label {s} is on {got.get(s)}, not {PILLS.get(s)}")
    for w in wrong:
        print("WRONG:", w)
    print(f"{2 * len(STATES)} states and {len(got)} labels checked, "
          f"{len(wrong)} wrong")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
