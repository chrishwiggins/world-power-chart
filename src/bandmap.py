"""Which of the chart's 16 bands a polity or a place belongs to.

Fixed from the chart's labels before any rebuilt share was computed.
"""
import re

BANDS = [
    "Africa", "Americas", "United States", "Britain", "Western Europe",
    "Rome and Byzantium", "Greece", "Egypt", "Mesopotamia and Middle East",
    "Persia", "India", "Russia and steppe", "Central Asia", "China",
    "Japan and Korea", "Southeast Asia and Australia",
]
AF, AM, US, BR, EU, RO, GR, EG, ME, PE, IN, RU, CA, CN, JK, SE = range(16)

# Polities the chart places by name. First match wins.
NAMED = [
    (r"^(Roman|Western Roman|Eastern Roman|Byzantine)\b|^Rome$", RO),
    (r"^Macedon|Seleucid|Ptolema|Greek City|Antigonid|Athenian|Spart", GR),
    (r"Duchy of Athens", EU),
    # the border data's name for Assyria while it held Egypt
    (r"Assyrian Egypt", ME),
    (r"Fatimid|Mamluk Sultanate|Ayyubid|Egypt|Ramess|Ptah", EG),
    (r"Umayyad|Abbasid|Rashidun|Ottoman|Assyria|Babylon|Akkad|Sumer|"
     r"Hittit|Mitanni|Elam", ME),
    (r"Achaemenid|Parthia|Sasan|Sassan|Safavid|Qajar|Afsharid|Median|"
     r"^Iran|Pahlavi", PE),
    (r"Indo-Scythians|Mughal|Maurya|Gupta|Delhi Sultanate|Vijayanagar|Chola|Maratha", IN),
    (r"(?<!Indo-)Scyth|Kiev|Muscovy|Russia|Soviet|USSR", RU),
    (r"Mongol|Yuan|Golden Horde|Ilkhan|Chagatai|Timurid|Seljuk Empire|"
     r"Great Seljuk|Seljuk Dynasty|Yuezhi|Uyghur Khaganate|Kara-Khanid|"
     r"Kushan|Xiongnu|Xianbei|G[oö]kt[uü]rk|Turkic Khaganate",
     CA),
    # Seat and heartland differ from where most of the people lived.
    (r"Kingdom of Axum", AF),
    (r"Zengid|Yarubid", ME),
    (r"Greco-Bactrian|Ghaznavid|Ghurid", PE),
    (r"Mrauk U", SE),
    (r"Hunnic Empire", EU),
    (r"English Colonial|British|United Kingdom\b|Great Britain|Kingdom of England", BR),
    (r"United States of America", US),
    (r"Spanish|Spain|French|France|Frank|Holy Roman|Portug|Estado Novo|Netherlands|"
     r"Dutch|German|Italian|Habsburg|Austria|Belgi", EU),
    (r"Japan|Korea|Joseon|Goryeo|Goguryeo|Silla|Baekje|Tokugawa", JK),
    (r"\b(Han Dynasty|Tang|Song|Ming|Qing|Shang|Zhou|Qin|China|Sui)\b|"
     r"Spring and Autumn|Warring", CN),
]
NAMED = [(re.compile(p), b) for p, b in NAMED]


def named(name):
    for pattern, band in NAMED:
        if pattern.search(name):
            return band
    return None


def place(iso, region, subregion, year):
    """Band of a modern country's territory when no polity decides it."""
    if iso in ("USA", "CAN"):
        return AM if year < 1776 else US
    if iso == "GBR":
        return BR
    if iso == "EGY":
        return EG
    if iso in ("IRN", "AFG"):
        return PE
    if iso == "CYP":
        return ME
    if iso == "GRC":
        return GR if year < 500 else EU
    if iso in ("RUS", "UKR", "BLR"):
        return RU
    if iso in ("KAZ", "UZB", "TKM", "KGZ", "TJK"):
        return RU if year >= 1800 else CA
    if iso == "MNG":
        return RU if year >= 1920 else CA
    if iso in ("CHN", "TWN", "HKG", "MAC"):
        return CN
    if iso in ("JPN", "KOR", "PRK"):
        return JK
    if subregion == "Western Asia":
        return ME
    if subregion == "Southern Asia":
        return IN
    if subregion == "South-Eastern Asia" or region == "Oceania":
        return SE
    if region == "Europe":
        return EU
    if region == "Americas":
        return AM
    if region == "Africa":
        return AF
    return CA
