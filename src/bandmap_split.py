"""Finer bands than the original chart's 16.

Splits: France, Franks, German lands, Spain, Portugal and other Europe;
Rome from Byzantium; Turks (Seljuks, Ottomans) from the Arab caliphates;
Han-ruled China from non-Han dynasties; South from North America;
Canada from the United States.
"""
import re

BANDS = [
    "Africa", "South America", "North and Central America",
    "United States", "Canada", "Britain", "Portugal", "Spain", "France", "Franks",
    "German lands and Habsburgs", "Netherlands", "Other Europe", "Rome", "Byzantium",
    "Greece", "Egypt", "Mesopotamia, Arab caliphates and Middle East",
    "Turks (Seljuks, Ottomans, Turkey)", "Persia", "India",
    "Rus'", "Ukraine", "Russia and steppe", "Central Asia and Mongols",
    "Non-Han dynasties and Tibet", "China (Han-ruled)", "Japan and Korea",
    "Southeast Asia and Australia",
]
(AF, SA, NA, US, CD, BR, PT, ES, FR, FK, DE, NL, OE, RO, BY, GR, EG, ME, TU, PE,
 IN, RS, UA, RU, CA, NH, CN, JK, SE) = range(29)

# First match wins.
NAMED = [
    (r"^(Eastern Roman|Byzantine)\b|Nicaean Empire|Trebizond", BY),
    (r"^(Roman|Western Roman)\b|^Rome$", RO),
    (r"^Macedon|Seleucid|Ptolema|Greek City|Antigonid|Athenian|Spart", GR),
    (r"Duchy of Athens", OE),
    # the border data's name for Assyria while it held Egypt
    (r"Assyrian Egypt", ME),
    (r"Fatimid|Mamluk Sultanate|Ayyubid|Egypt|Ramess|Ptah", EG),
    (r"Seljuk|Sultanate of Rum|Ottoman|Turkey|Turkish|Beylik(?! of Tunis)|Germiyanids|"
     r"Danishmendids|Eshrefids|Ramadanid|Kastamonu|Ahi Republic|Qoyunlu", TU),
    (r"Umayyad|Abbasid|Rashidun|Assyria|Babylon|Akkad|Sumer|"
     r"Hittit|Mitanni|Elam", ME),
    (r"Achaemenid|Parthia|Sasan|Sassan|Safavid|Qajar|Afsharid|Median|"
     r"^Iran|Pahlavi", PE),
    (r"Indo-Scythians|Mughal|Maurya|Gupta|Delhi Sultanate|Vijayanagar|Chola|Maratha", IN),
    # Rus' is one band until the Mongol conquest, like the Franks; its
    # heirs on Ukrainian land are Ukraine, not an early Russia.
    (r"Kievan Rus", RS),
    (r"Ukrain|Zaporozh|Hetmanate|Volhynia|Principality of Kiev|Halych|"
     r"Pereyaslavl|Peremyshl|Terebovlia|Chernigov", UA),
    (r"(?<!Indo-)Scyth|Muscovy|Russia|Soviet|USSR|Crimea|Khazar|Pecheneg|Cuman", RU),
    (r"Mongol|Yuan|Golden Horde|Ilkhan|Chagatai|Timurid|Kushan|Xiongnu|"
     r"Xianbei|G[oö]kt[uü]rk|Turkic Khaganate|Dzungar|Oirat|Khoshut|"
     r"Moghulistan|Türgesh|Uyghur Khaganate|Rouran|Yuezhi|Tümed|"
     r"Kara-Khanid|Karakhanid", CA),
    # Seat and heartland differ from where most of the people lived.
    (r"Kingdom of Axum", AF),
    (r"Zengid|Yarubid", ME),
    (r"Greco-Bactrian|Ghaznavid|Ghurid", PE),
    (r"Mrauk U", SE),
    (r"Hunnic Empire", OE),
    (r"English Colonial|British|United Kingdom\b|Great Britain|Kingdom of England", BR),
    (r"United States of America", US),
    (r"\bFrench\b|\bFrance\b|West Franks", FR),
    (r"East Franks|German|Holy Roman|Habsburg|Austria|Prussia|Weimar", DE),
    (r"\bFranks\b", FK),
    (r"Spanish|Spain|Castil|Aragon", ES),
    (r"Portug|Estado Novo", PT),
    (r"Netherlands|Dutch|Holland|Batavian", NL),
    (r"Lithuania|Poland|Polish|Viking|Belgi|Ital|Danish|Denmark|Swed|Venice|Papal|"
     r"Sicil|Naples|Latin Empire|County of Edessa|Principality of Antioch|"
     r"Kingdom of Jerusalem|County of Tripoli|Kingdom of Cyprus", OE),
    (r"Japan|Korea|Joseon|Goryeo|Goguryeo|Silla|Baekje|Tokugawa", JK),
    (r"^(Northern Wei|Eastern Wei|Western Wei|Northern Zhou|Liao Dynasty|"
     r"Great Jin|Western Xia|Kara-Khitans|Qing Dynasty|Later Jin Dynasty|"
     r"Tibet|Tibetans|Tibetan Empire|Nanzhao|Kingdom of Dali|Balhae|"
     r"Former Qin|Former Yan|Later Yan|Later Zhao|Former Zhao|Later Qin|"
     r"Western Qin|Cheng Han|Northern Liang|Southern Liang|Tuyuhun|"
     r"Qocho Kingdom|Ganzhou Kingdom|Kingdom of Khotan|Northern Han)$", NH),
    (r"\b(Han Dynasty|Tang|Song|Ming|Shang|Zhou|Qin|China|Sui)\b|"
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
    if iso == "USA":
        return NA if year < 1776 else US
    if iso == "CAN":            # Confederation; British land is BR
        return NA if year < 1867 else CD
    if iso == "GBR":
        return BR
    if iso == "EGY":
        return EG
    if iso in ("IRN", "AFG"):
        return PE
    if iso == "CYP":
        return ME
    if iso == "TUR":
        return ME
    if iso == "GRC":
        return GR if year < 500 else OE
    if iso == "UKR" and year >= 1991:
        return UA
    if iso in ("RUS", "BLR"):
        return RU
    if iso in ("KAZ", "UZB", "TKM", "KGZ", "TJK"):
        return RU if year >= 1800 else CA
    if iso == "MNG":
        return RU if year >= 1920 else CA
    if iso in ("CHN", "TWN", "HKG", "MAC"):
        return CN
    if iso in ("JPN", "KOR", "PRK"):
        return JK
    if iso == "FRA":
        return FR
    if iso in ("DEU", "AUT"):
        return DE
    if iso == "ESP":
        return ES
    if iso == "PRT":
        return PT
    if iso == "NLD":
        return NL
    if subregion == "Western Asia":
        return ME
    if subregion == "Southern Asia":
        return IN
    if subregion == "South-Eastern Asia" or region == "Oceania":
        return SE
    if region == "Europe":
        return OE
    if region == "Americas":
        return SA if subregion == "South America" else NA
    if region == "Africa":
        return AF
    return CA
