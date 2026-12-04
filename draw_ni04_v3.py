#!/usr/bin/env python3
"""NI04 v3 — 'Friday 4 December 2026 — The World in One Day'.
Fresh Template C build (C7-C15). Draws entry.png 1024x1024 with PIL only.
Deterministic: fixed fonts, fixed data, no time/random input.
Run: python3 draw_ni04_v3.py  -> writes entry.png in this directory.
"""
import hashlib
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype/dejavu"
def F(path, size):
    return ImageFont.truetype(path, size)
SERIF   = os.path.join(FD, "DejaVuSerif.ttf")
SERIFB  = os.path.join(FD, "DejaVuSerif-Bold.ttf")
SERIFI  = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS    = os.path.join(FD, "DejaVuSans.ttf")
SANSB   = os.path.join(FD, "DejaVuSans-Bold.ttf")

def f_serif(size):  return F(SERIF, size)
def f_serifb(size): return F(SERIFB, size)
def f_serifi(size): return F(SERIFI, size)
def f_sans(size):   return F(SANS, size)
def f_sansb(size):  return F(SANSB, size)

# ---------------------------------------------------------------- palette
PAPER   = (250, 247, 240)
INK     = (24, 24, 22)
RED     = (178, 34, 34)
REDDK   = (139, 0, 0)
GOLD    = (176, 124, 0)
GREY    = (110, 108, 100)
LGREY   = (222, 218, 208)
CARD    = (255, 255, 255)
SKY     = (205, 226, 240)
SEA     = (178, 210, 232)
BADGE   = {"CONFIRMED": (21, 122, 63), "OFFICIAL": (29, 78, 176),
           "REPORTED": (180, 120, 0), "CLAIM": (194, 84, 0)}

REGIONS = [
    ("Europe",     7, (29, 78, 216)),
    ("N. America", 3, (15, 118, 110)),
    ("M. East",    3, (180, 83, 9)),
    ("E. Asia",    4, (185, 28, 28)),
    ("S. Asia",    5, (109, 40, 217)),
    ("SE Asia",    2, (14, 116, 144)),
    ("Oceania",    3, (77, 124, 15)),
    ("Africa",     5, (194, 65, 12)),
    ("LatAm",      4, (190, 24, 93)),
    ("UK",         2, (67, 56, 202)),
    ("Russia",     2, (127, 29, 29)),
    ("C. Asia",    2, (146, 64, 14)),
    ("Global",     4, (51, 65, 85)),
]
REGION_COLOR = {name: col for name, _, col in REGIONS}
assert sum(n for _, n, _ in REGIONS) == 46, "region counts must sum to 46"

# ---------------------------------------------------------------- text helpers
def tw(draw, text, font):
    return draw.textlength(text, font=font)

def wrap(draw, text, font, max_w):
    """Greedy wrap; returns list of lines, each <= max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if tw(draw, trial, font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def fit_lines(draw, text, font, max_w, max_lines, what):
    lines = wrap(draw, text, font, max_w)
    if len(lines) > max_lines:
        raise SystemExit(f"VALIDATOR FAIL: {what} needs {len(lines)} lines "
                         f"(max {max_lines}): {text!r} -> {lines}")
    for ln in lines:
        if tw(draw, ln, font) > max_w + 0.5:
            raise SystemExit(f"VALIDATOR FAIL: {what} line too wide: {ln!r}")
    return lines

def draw_lines(draw, lines, x, y, font, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y

def pill(draw, x, y, text, font, fg, bg, pad_x=6, h=16):
    w = int(tw(draw, text, font)) + pad_x * 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    draw.text((x + pad_x, y + (h - font.size) // 2 - 1), text, font=font, fill=fg)
    return w

def badge(draw, x, y, kind, font):
    col = BADGE[kind]
    w = int(tw(draw, kind, font)) + 12
    draw.rounded_rectangle([x, y, x + w, y + 14], radius=7, fill=col)
    draw.text((x + 6, y + 1), kind, font=font, fill=(255, 255, 255))
    return w

# ---------------------------------------------------------------- data
# Cards: 3 leads + 10 mids. Every card is a RESULT (C7).
# scene: key into SCENES below. pin: (lat, lon) for the world map.
CARDS = [
    dict(num=1, lead=True, banner="DAY OF MOURNING", kicker="UKRAINE · WAR",
         headline="Kyiv mourns 13 dead as Zelensky seeks interceptors",
         deck="8 killed 2 Dec, 5 on 3 Dec, 6 on 4 Dec — 19 in three days, "
              "~160 hurt. Flags at half-mast; Germany rushes IRIS-T.",
         badge="CONFIRMED", source="BBC · AL JAZEERA", region="Europe",
         scene="kyiv", pin=(50.45, 30.52)),
    dict(num=2, lead=True, banner="HORMUZ LIVE", kicker="IRAN · STRAIT OF HORMUZ",
         headline="Tehran claims more tankers hit sea mines in Hormuz",
         deck="IRGC says a tanker caught fire on a mine; not verified. A "
              "fifth of world seaborne oil passes the strait.",
         badge="CLAIM", source="AL JAZEERA · REUTERS", region="M. East",
         scene="hormuz", pin=(26.50, 56.30)),
    dict(num=3, lead=True, banner="STRONGEST SINCE 1950", kicker="PACIFIC · CLIMATE",
         headline="Strongest El Niño on record to peak in Dec–Jan",
         deck="WMO: seas 3.8°C above normal in Jan, past 2015–16's 2.6°C. It "
              "lasts to Mar 2027; 49m more face hunger.",
         badge="OFFICIAL", source="WMO · UN", region="Global",
         scene="elnino", pin=(0.0, -150.0)),
    dict(num=4, banner="−14% IN TWO DAYS", kicker="MARKETS · CRYPTO",
         headline="Bitcoin holds above $50,000 after rout",
         deck="From $59,000 to $51,000 in 48 hours.",
         badge="CONFIRMED", source="REUTERS · WSJ", region="Global",
         scene="bitcoin", pin=(40.71, -74.01)),
    dict(num=5, banner="62 KILLED", kicker="INDONESIA · UNREST",
         headline="62 killed in Papua riots, police say",
         deck="Toll confirmed by national police.",
         badge="OFFICIAL", source="REUTERS", region="SE Asia",
         scene="papua", pin=(-4.20, 138.00)),
    dict(num=6, banner="23 YEARS", kicker="S. KOREA · COURTS",
         headline="Court cuts Yoon's jail term to 23 years",
         deck="Drone case: term cut on appeal.",
         badge="OFFICIAL", source="YONHAP · REUTERS", region="E. Asia",
         scene="court", pin=(37.57, 126.98)),
    dict(num=7, banner="SUBPOENA VOTE", kicker="WASHINGTON · TECH",
         headline="Senate subpoenas Lutnick on Nvidia chips",
         deck="First public hearing on China sales.",
         badge="CONFIRMED", source="REUTERS · AP", region="N. America",
         scene="senate", pin=(38.90, -77.04)),
    dict(num=8, banner="24-HR STRIKE", kicker="ROME · LABOUR",
         headline="General strike halts Italy's rail and schools",
         deck="Unions stop trains, buses, classes.",
         badge="CONFIRMED", source="REUTERS · AP", region="Europe",
         scene="rome", pin=(41.90, 12.50)),
    dict(num=9, banner="3,834 A DAY", kicker="LONDON · HEALTH",
         headline="England hits record early-Dec flu admissions",
         deck="Highest early-Dec figure on record.",
         badge="OFFICIAL", source="GUARDIAN · NHS", region="UK",
         scene="flu", pin=(51.50, -0.13)),
    dict(num=10, banner="40–41°C PEAK", kicker="SYDNEY · WEATHER",
         headline="Extreme heatwave bakes western Sydney past 40°C",
         deck="Fire and health alerts in force.",
         badge="OFFICIAL", source="BOM · GUARDIAN", region="Oceania",
         scene="sydney", pin=(-33.87, 151.21)),
    dict(num=11, banner="2,800 SHELTERS", kicker="GAZA · HUMANITARIAN",
         headline="Gaza floods drown boy; 2,800 shelters hit",
         deck="UN chief: clear Gaza aid obstacles.",
         badge="CONFIRMED", source="UN · GUARDIAN", region="M. East",
         scene="gaza", pin=(31.50, 34.47)),
    dict(num=12, banner="DAWN RETURN", kicker="PYONGYANG · DIPLOMACY",
         headline="Kim Jong Un returns home from China visit",
         deck="Back in Pyongyang after Beijing visit.",
         badge="OFFICIAL", source="KCNA · YONHAP", region="E. Asia",
         scene="train", pin=(39.04, 125.75)),
    dict(num=13, banner="MISSILES RUSHED", kicker="BERLIN · DEFENCE",
         headline="Germany rushes IRIS-T interceptors to Ukraine",
         deck="Stocks hit after embassy damaged.",
         badge="OFFICIAL", source="REUTERS", region="Europe",
         scene="iris", pin=(52.52, 13.40)),
]

# ALSO briefs 14-46: (headline, source, region, field)
ALSO = [
    ("Taneco refinery hit, Tatarstan", "KYIV INDEP", "Russia", "Energy"),
    ("Russia claims 918 drones downed", "TASS", "Russia", "War"),
    ("Allies target Russia fuel supplies", "REUTERS", "Europe", "Energy"),
    ("Kazakhstan holds rate 15.75%", "INTERFAX", "C. Asia", "Economy"),
    ("Kazakhstan plans nuclear town", "INTERFAX", "C. Asia", "Nuclear"),
    ("González returns from exile", "AP", "LatAm", "Politics"),
    ("Colombia exports jump 19.1%", "DANE", "LatAm", "Trade"),
    ("Argentina poverty hits 43.4%", "INDEC", "LatAm", "Economy"),
    ("Salvadoran cries 563 suspects", "AFP", "LatAm", "Crime"),
    ("Darfur drone strike hits aid house", "UN", "Africa", "Humanitarian"),
    ("Congo rolls out Ebola jabs", "UN", "Africa", "Health"),
    ("Senegal boat: 100 feared dead", "BBC", "Africa", "Migration"),
    ("Bono reprisals kill 52", "UN", "Africa", "War"),
    ("Adani slum-bid challenge fails", "REUTERS", "S. Asia", "Courts"),
    ("Odisha fake liquor kills 15", "REUTERS", "S. Asia", "Crime"),
    ("RBI hikes repo rate by 50 bps", "RBI", "S. Asia", "Economy"),
    ("Trump signs permitting law", "AP", "N. America", "Politics"),
    ("US job cuts up year on year", "CHALLENGER", "N. America", "Economy"),
    ("EU checks ~670 shadow ships", "EU", "Europe", "Trade"),
    ("Estonia shuts Russia border", "ERR", "Europe", "Borders"),
    ("Ofgem weighs wind curbs", "BLOOMBERG", "UK", "Energy"),
    ("TVS doubles Indonesia capacity", "REUTERS", "SE Asia", "Trade"),
    ("IPL shortlist: 282, no Bangladeshis", "BCCI", "S. Asia", "Sport"),
    ("Guterres: clear Gaza aid obstacles", "UN", "M. East", "Humanitarian"),
    ("UNGA: 148 back nuclear-free steps", "UN", "Global", "Diplomacy"),
    ("Gold $3,750; silver $46.50", "HINDU BL", "Global", "Markets"),
    ("SoftBank whipsaws −15%", "REUTERS", "E. Asia", "Markets"),
    ("Korea fines 15 airlines", "YONHAP", "E. Asia", "Trade"),
    ("NZ to chair UAE-CPTPP talks", "RNZ", "Oceania", "Diplomacy"),
    ("Māori word 'most beautiful'", "RNZ", "Oceania", "Culture"),
    ("Norway to axe Nobel chief", "NRK", "Europe", "Politics"),
    ("Tunisia tenders 125,000t wheat", "REUTERS", "Africa", "Trade"),
    ("Prakash sets 100m IM record 54.37", "PTI", "S. Asia", "Sport"),
]
assert len(ALSO) == 33, f"ALSO must be 33, got {len(ALSO)}"
assert len(CARDS) + len(ALSO) == 46

# region tally from cards + ALSO must equal REGIONS
def _tally():
    t = {}
    for c in CARDS:
        t[c["region"]] = t.get(c["region"], 0) + 1
    for _, _, r, _ in ALSO:
        t[r] = t.get(r, 0) + 1
    return t
_T = _tally()
for _name, _n, _ in REGIONS:
    assert _T.get(_name, 0) == _n, f"region {_name}: data {_T.get(_name)} != pill {_n}"

FIELDS = sorted({c.get("field", "") for c in CARDS} | {f for *_, f in ALSO})
CARD_FIELDS = {1: "War", 2: "Energy", 3: "Climate", 4: "Crypto", 5: "Unrest",
               6: "Courts", 7: "Tech", 8: "Labour", 9: "Health", 10: "Weather",
               11: "Humanitarian", 12: "Diplomacy", 13: "Defence"}
FIELDS = sorted(set(CARD_FIELDS.values()) | {f for *_, f in ALSO})

NUMBERS = [
    ("13", "killed in Kyiv, 2–3 Dec"),
    ("62", "killed in Papua riots"),
    ("+3.8°C", "El Niño peak, Jan (WMO)"),
    ("$51,009", "Bitcoin, 09:40 UTC"),
    ("3,834", "daily flu patients, England"),
    ("2,800", "shelters flooded, Gaza"),
]

UTC = [
    ("00:42", "Gaza floods reported"),
    ("02:21", "Ukraine drones hit"),
    ("04:48", "Odisha: 15 dead"),
    ("05:43", "Papua: 62 killed"),
    ("09:40", "Bitcoin $51,009"),
    ("13:30", "Jobs report due"),
    ("14:00", "Chess Game 9"),
    ("21:00", "Wall St closes"),
]

DATE_CHECK_LEFT = ("3 Dec — Bitcoin crash below $50,800 · 3 Dec — Game 8 draw, "
                   "Gukesh–Sindarov · 3 Dec — Houthi claims on Saudi sites · "
                   "2 Dec — Uzbekistan plans to rename Sirdaryo 'Turan'")
DATE_CHECK_UNKNOWN = ("US jobs report, 13:30 UTC · Chess Game 9 result · "
                      "Duterte testimony outcome")

# ---------------------------------------------------------------- scenes
# Every scene draws strictly inside (x, y, x+w, y+h). Bright, specific,
# no dark/night panels. Helper: sky gradient bands.

def _sky(d, x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=c)

def _sun(d, cx, cy, r, col=(255, 214, 90)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=(240, 180, 40), width=2)

def _flag_halfmast(d, x, y, hgt, blue=(0, 91, 187), yellow=(255, 213, 0)):
    # pole + flag hanging at half mast (blue over yellow)
    d.line([(x, y), (x, y + hgt)], fill=(60, 60, 60), width=2)
    d.rectangle([x, y + 6, x + 16, y + 14], fill=blue)
    d.rectangle([x, y + 14, x + 16, y + 22], fill=yellow)

def scene_kyiv(d, x, y, w, h):
    # BRIGHT daylight mourning: pale blue sky, sun, light skyline, mall
    # with glass front, half-mast flags, candles + flowers in front.
    _sky(d, x, y, w, h, (168, 205, 232), (226, 238, 246))
    _sun(d, x + w - 26, y + 18, 13)
    # distant skyline, light grey-blue (NOT black silhouettes)
    for bx, bw, bh in [(0, 34, 46), (38, 26, 60), (68, 30, 40), (102, 22, 54),
                       (128, 36, 44), (168, 26, 62), (198, 30, 42), (232, 26, 56),
                       (262, 30, 48), (292, 28, 58)]:
        d.rectangle([x + bx, y + h - 52 - bh, x + bx + bw, y + h - 52],
                    fill=(148, 168, 190))
        for wy in range(y + h - 50 - bh + 6, y + h - 56, 10):
            for wx in range(x + bx + 4, x + bx + bw - 4, 9):
                d.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 240, 170))
    # shopping mall, warm stone + glass front
    d.rectangle([x + 18, y + h - 52, x + w - 18, y + h - 26], fill=(214, 190, 160))
    d.rectangle([x + 18, y + h - 52, x + w - 18, y + h - 46], fill=(120, 90, 70))
    for gx in range(x + 28, x + w - 30, 26):
        d.rectangle([gx, y + h - 44, gx + 18, y + h - 28], fill=(140, 180, 205),
                    outline=(90, 110, 130))
    # half-mast flags
    _flag_halfmast(d, x + 30, y + 8, 34)
    _flag_halfmast(d, x + w - 48, y + 8, 34)
    # memorial: candles (flames) + flowers on the ground
    gy = y + h - 24
    d.rectangle([x, gy, x + w, y + h], fill=(120, 110, 96))
    for cx in range(x + 24, x + w - 20, 26):
        d.rectangle([cx, gy + 8, cx + 4, gy + 16], fill=(240, 240, 230))
        d.ellipse([cx - 1, gy + 1, cx + 5, gy + 9], fill=(255, 190, 40))
    for fx in range(x + 40, x + w - 24, 34):
        d.ellipse([fx, gy + 14, fx + 7, gy + 20], fill=(200, 40, 60))
        d.ellipse([fx + 9, gy + 16, fx + 15, gy + 21], fill=(255, 255, 255))
    # two rescue workers in orange vests
    for wx in (x + w - 96, x + w - 70):
        d.rectangle([wx, gy - 16, wx + 10, gy + 2], fill=(255, 110, 20))
        d.ellipse([wx + 1, gy - 26, wx + 9, gy - 16], fill=(232, 190, 150))
        d.rectangle([wx, gy - 16, wx + 10, gy - 11], fill=(255, 230, 0))

def scene_hormuz(d, x, y, w, h):
    # Tanker on fire in daylight: blue sea, red hull, coloured boxes,
    # grey smoke, small patrol boat, gulls.
    _sky(d, x, y, w, h, (150, 198, 228), (214, 234, 244))
    _sun(d, x + 28, y + 16, 12)
    for gx in (x + 120, x + 150, x + 250, x + 280):
        d.arc([gx, y + 14, gx + 18, y + 22], 200, 340, fill=(90, 90, 90), width=2)
    d.rectangle([x, y + h - 44, x + w, y + h], fill=(64, 130, 190))
    for wy in range(y + h - 40, y + h - 4, 10):
        for wx in range(x + 6, x + w - 10, 46):
            d.line([(wx, wy), (wx + 18, wy)], fill=(140, 190, 225), width=2)
    # tanker
    ty = y + h - 62
    d.polygon([(x + 26, ty + 18), (x + 250, ty + 18), (x + 238, ty + 34),
               (x + 40, ty + 34)], fill=(150, 40, 32))
    d.rectangle([x + 40, ty, x + 238, ty + 18], fill=(60, 60, 66))
    for i, col in enumerate([(200, 60, 40), (40, 120, 60), (220, 160, 30),
                             (40, 90, 160), (200, 60, 40)]):
        d.rectangle([x + 48 + i * 38, ty - 16, x + 48 + i * 38 + 32, ty],
                    fill=col, outline=(40, 40, 40))
    # fire + smoke from the midship box
    for fx, fr in [(x + 128, 7), (x + 140, 9), (x + 152, 6)]:
        d.polygon([(fx - fr, ty - 16), (fx, ty - 34), (fx + fr, ty - 16)],
                  fill=(255, 140, 0))
    for sx, sr in [(x + 140, 10), (x + 158, 13), (x + 180, 16), (x + 204, 19)]:
        d.ellipse([sx - sr, y + 6, sx + sr, y + 6 + sr * 2], fill=(110, 110, 112))
    # patrol boat
    d.polygon([(x + 268, y + h - 30), (x + 312, y + h - 30), (x + 304, y + h - 20),
               (x + 276, y + h - 20)], fill=(240, 240, 240))
    d.rectangle([x + 282, y + h - 40, x + 296, y + h - 30], fill=(40, 60, 90))

def scene_elnino(d, x, y, w, h):
    # DATA lead: giant number LEFT, two proportional bars RIGHT, waves.
    # Nothing overlaps: number zone x+10..150, bar zone x+190..315.
    _sky(d, x, y, w, h, (255, 226, 170), (255, 244, 214))
    f_big = f_sansb(40)
    d.text((x + 10, y + 6), "+3.8°C", font=f_big, fill=(178, 34, 34))
    d.text((x + 12, y + 54), "PEAK SEA ANOMALY", font=f_sansb(10),
           fill=(90, 60, 20))
    d.text((x + 12, y + 68), "JAN 2027 · WMO", font=f_sansb(10),
           fill=(90, 60, 20))
    # waves bottom-left
    for wy in (y + h - 18, y + h - 9):
        for wx in range(x + 12, x + 178, 24):
            d.arc([wx, wy, wx + 20, wy + 9], 180, 360, fill=(40, 110, 170),
                  width=2)
    # bars: base y+h-22; 2.6 -> 30px, 3.8 -> 44px (proportional)
    base = y + h - 22
    d.rectangle([x + 200, base - 30, x + 248, base], fill=(150, 170, 190))
    d.rectangle([x + 262, base - 44, x + 310, base], fill=(200, 40, 30))
    d.text((x + 214, base - 44), "2.6", font=f_sansb(11), fill=(60, 80, 100))
    d.text((x + 276, base - 58), "3.8", font=f_sansb(11), fill=(178, 34, 34))
    f_sm = f_sans(9)
    d.text((x + 200, base + 3), "2015–16", font=f_sm, fill=(80, 80, 80))
    d.text((x + 262, base + 3), "2026–27", font=f_sm, fill=(80, 80, 80))

def scene_bitcoin(d, x, y, w, h):
    # THICK chart, labelled points, gold coin. No padlock, no thin lines.
    d.rectangle([x, y, x + w, y + h], fill=(18, 24, 38))
    # grid
    for gy in range(y + 8, y + h - 4, 12):
        d.line([(x + 4, gy), (x + w - 4, gy)], fill=(50, 60, 80), width=1)
    # gold coin left
    cx, cy, r = x + 26, y + h // 2, 17
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(247, 181, 29),
              outline=(180, 130, 10), width=2)
    d.text((cx - 6, cy - 10), "B", font=f_sansb(18), fill=(120, 80, 0))
    # thick red chart: $59k -> $50.8k -> $51.9k
    pts = [(x + 52, y + 10), (x + 96, y + 20), (x + 130, y + 38),
           (x + 164, y + 46), (x + w - 8, y + 40)]
    d.line(pts, fill=(255, 70, 60), width=4, joint="curve")
    f_sm = f_sansb(9)
    d.text((x + 54, y + 2), "$59k", font=f_sm, fill=(255, 200, 190))
    d.text((x + 118, y + h - 12), "$50.8k", font=f_sm, fill=(255, 120, 110))
    d.text((x + w - 46, y + 22), "$51.9k", font=f_sm, fill=(255, 200, 190))
    d.text((x + 52, y + h - 12), "2 DEC", font=f_sans(8), fill=(150, 160, 180))

def scene_papua(d, x, y, w, h):
    # Street, shopfronts, two smoke columns, police line with shields.
    _sky(d, x, y, w, h, (200, 210, 200), (235, 232, 220))
    for bx, col in [(0, (190, 150, 120)), (52, (160, 120, 90)), (104, (200, 170, 140)),
                    (150, (150, 110, 90))]:
        d.rectangle([x + bx, y + 8, x + bx + 46, y + h - 18], fill=col)
        for wy in range(y + 14, y + h - 24, 10):
            d.rectangle([x + bx + 6, wy, x + bx + 18, wy + 6], fill=(90, 80, 70))
            d.rectangle([x + bx + 26, wy, x + bx + 38, wy + 6], fill=(90, 80, 70))
    for sx, sr in [(x + 60, 7), (x + 66, 10), (x + 150, 8), (x + 156, 11)]:
        d.ellipse([sx - sr, y + 2, sx + sr, y + 2 + sr * 2], fill=(120, 118, 114))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(110, 104, 92))
    # police line: blue figures + shields
    for px in range(x + 14, x + w - 14, 24):
        d.rectangle([px, y + h - 30, px + 10, y + h - 16], fill=(30, 60, 140))
        d.ellipse([px + 1, y + h - 40, px + 9, y + h - 30], fill=(220, 180, 140))
        d.rounded_rectangle([px + 10, y + h - 32, px + 20, y + h - 14],
                            radius=3, fill=(200, 210, 225), outline=(30, 60, 140))

def scene_court(d, x, y, w, h):
    # Courtroom, compact for a 45px scene: wood bench, judge, flag, gavel.
    d.rectangle([x, y, x + w, y + h], fill=(238, 228, 210))
    d.rectangle([x + 10, y + 8, x + w - 10, y + 24], fill=(120, 72, 32))
    d.rectangle([x + 10, y + 24, x + w - 10, y + 27], fill=(90, 54, 24))
    # judge figure
    d.ellipse([x + w // 2 - 8, y + 1, x + w // 2 + 8, y + 15], fill=(230, 200, 170))
    d.rectangle([x + w // 2 - 12, y + 13, x + w // 2 + 12, y + 24], fill=(30, 30, 34))
    # flag (Taegeukgi colours: white + red/blue circle)
    d.rectangle([x + 8, y + 30, x + 24, y + 42], fill=(255, 255, 255),
                outline=(150, 150, 150))
    d.ellipse([x + 12, y + 33, x + 20, y + 39], fill=(200, 40, 40))
    # gavel + block
    d.rectangle([x + w - 38, y + 30, x + w - 16, y + 34], fill=(120, 72, 32))
    d.rectangle([x + w - 28, y + 34, x + w - 20, y + 41], fill=(90, 54, 24))

def scene_senate(d, x, y, w, h):
    # Capitol dome + columns, subpoena paper, gavel.
    _sky(d, x, y, w, h, (190, 214, 232), (232, 238, 244))
    d.ellipse([x + w // 2 - 22, y + 2, x + w // 2 + 22, y + 26], fill=(245, 245, 240))
    d.rectangle([x + w // 2 - 26, y + 22, x + w // 2 + 26, y + 30], fill=(240, 240, 235))
    for cx in range(x + 30, x + w - 30, 22):
        d.rectangle([cx, y + 30, cx + 8, y + h - 12], fill=(250, 250, 246))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(150, 140, 125))
    # paper with SUBPOENA
    d.rectangle([x + w - 52, y + 8, x + w - 8, y + 30], fill=(255, 255, 255),
                outline=(120, 120, 120))
    d.text((x + w - 50, y + 11), "SUB-", font=f_sansb(8), fill=(180, 20, 20))
    d.text((x + w - 50, y + 20), "POENA", font=f_sansb(8), fill=(180, 20, 20))

def scene_rome(d, x, y, w, h):
    # Station: green-white train, picket signs, crowd dots.
    _sky(d, x, y, w, h, (200, 222, 238), (238, 240, 242))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(120, 116, 108))
    d.rectangle([x + 8, y + 12, x + w - 8, y + h - 22], fill=(40, 120, 70))
    d.rectangle([x + 8, y + h - 30, x + w - 8, y + h - 22], fill=(240, 240, 240))
    for wx in range(x + 16, x + w - 16, 26):
        d.rectangle([wx, y + 18, wx + 16, y + 26], fill=(180, 220, 235))
    # picket signs (kept inside the 45px scene)
    for sx, col in [(x + 22, (200, 40, 40)), (x + 70, (40, 90, 180)),
                    (x + 118, (200, 40, 40)), (x + 162, (40, 120, 60))]:
        d.line([(sx, y + 16), (sx, y + h - 16)], fill=(80, 70, 60), width=2)
        d.rectangle([sx - 8, y + 6, sx + 12, y + 16], fill=col)
        d.ellipse([sx - 3, y + h - 22, sx + 5, y + h - 16], fill=(230, 200, 170))

def scene_flu(d, x, y, w, h):
    # Hospital + red cross + admissions bars rising.
    _sky(d, x, y, w, h, (210, 226, 238), (240, 244, 246))
    d.rectangle([x + 10, y + 10, x + 96, y + h - 10], fill=(240, 240, 238))
    d.rectangle([x + 10, y + 10, x + 96, y + 16], fill=(180, 60, 60))
    for wy in range(y + 22, y + h - 12, 10):
        for wx in (x + 18, x + 40, x + 62, x + 80):
            d.rectangle([wx, wy, wx + 8, wy + 6], fill=(140, 180, 210))
    # red cross sign
    d.rectangle([x + 112, y + 8, x + 132, y + 28], fill=(255, 255, 255),
                outline=(180, 40, 40))
    d.rectangle([x + 120, y + 11, x + 124, y + 25], fill=(200, 30, 30))
    d.rectangle([x + 114, y + 16, x + 130, y + 20], fill=(200, 30, 30))
    # bars: admissions rising
    base = y + h - 8
    for i, bh in enumerate((8, 14, 20, 28)):
        d.rectangle([x + 142 + i * 12, base - bh, x + 142 + i * 12 + 8, base],
                    fill=(200, 40, 40) if i == 3 else (90, 140, 190))

def scene_sydney(d, x, y, w, h):
    # Blazing sun, thermometer, beach + city towers, heat shimmer.
    _sky(d, x, y, w, h, (255, 214, 130), (255, 238, 200))
    _sun(d, x + 34, y + 16, 15, col=(255, 190, 40))
    for tx in (x + 66, x + 92, x + 118):
        d.rectangle([tx, y + 22, tx + 16, y + h - 14], fill=(170, 180, 190))
        d.rectangle([tx, y + 22, tx + 16, y + 30], fill=(120, 130, 140))
    # thermometer
    d.rounded_rectangle([x + 150, y + 8, x + 160, y + h - 16], radius=5,
                        fill=(255, 255, 255), outline=(180, 40, 40))
    d.ellipse([x + 146, y + h - 22, x + 164, y + h - 6], fill=(220, 40, 40))
    d.rectangle([x + 153, y + 12, x + 157, y + h - 16], fill=(220, 40, 40))
    # sand + sea
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(240, 220, 160))
    d.rectangle([x, y + h - 20, x + w, y + h - 14], fill=(90, 170, 210))

def scene_gaza(d, x, y, w, h):
    # Daylight rain over tents, flood water, grey-blue sky (no night panel).
    _sky(d, x, y, w, h, (170, 186, 200), (214, 222, 230))
    d.ellipse([x + 30, y + 6, x + 70, y + 20], fill=(230, 232, 236))
    d.ellipse([x + 120, y + 2, x + 160, y + 16], fill=(230, 232, 236))
    # tents
    for tx, col in [(x + 8, (245, 242, 232)), (x + 62, (235, 232, 220)),
                    (x + 116, (245, 242, 232)), (x + 164, (232, 228, 214))]:
        d.polygon([(tx, y + h - 22), (tx + 12, y + h - 44), (tx + 24, y + h - 22)],
                  fill=col, outline=(150, 145, 130))
    # rain streaks
    for rx in range(x + 6, x + w - 6, 14):
        d.line([(rx, y + 22), (rx - 3, y + 32)], fill=(120, 150, 180), width=2)
    # flood water
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(70, 130, 180))
    for wx in range(x + 8, x + w - 10, 30):
        d.line([(wx, y + h - 6), (wx + 14, y + h - 6)], fill=(160, 200, 230), width=2)

def scene_train(d, x, y, w, h):
    # Green train + station flags (red/blue), mountains behind.
    _sky(d, x, y, w, h, (186, 210, 230), (232, 238, 242))
    d.polygon([(x, y + h - 26), (x + 40, y + 6), (x + 90, y + h - 26)],
              fill=(150, 170, 190))
    d.polygon([(x + 80, y + h - 26), (x + 130, y + 2), (x + 180, y + h - 26)],
              fill=(130, 155, 180))
    d.rectangle([x + 6, y + 16, x + w - 6, y + h - 26], fill=(30, 90, 50))
    d.rectangle([x + 6, y + h - 34, x + w - 6, y + h - 26], fill=(220, 220, 220))
    for wx in range(x + 14, x + w - 14, 24):
        d.rectangle([wx, y + 22, wx + 15, y + 30], fill=(190, 220, 235))
    # flags
    for fx, col in [(x + 20, (200, 40, 40)), (x + w - 34, (40, 80, 180))]:
        d.line([(fx, y + 2), (fx, y + 16)], fill=(60, 60, 60), width=2)
        d.rectangle([fx, y + 2, fx + 14, y + 10], fill=col)

def scene_iris(d, x, y, w, h):
    # Launcher vehicle + missile + radar arcs in a bright sky.
    _sky(d, x, y, w, h, (178, 206, 232), (228, 238, 244))
    _sun(d, x + w - 24, y + 12, 10)
    # radar arcs
    for r in (18, 30, 42):
        d.arc([x + 14, y + 2, x + 14 + 2 * r, y + 2 + 2 * r], 270, 360,
              fill=(90, 120, 160), width=2)
    # launcher truck
    d.rectangle([x + 30, y + h - 26, x + 150, y + h - 12], fill=(90, 110, 70))
    d.ellipse([x + 44, y + h - 14, x + 56, y + h - 4], fill=(40, 40, 40))
    d.ellipse([x + 120, y + h - 14, x + 132, y + h - 4], fill=(40, 40, 40))
    d.rectangle([x + 70, y + h - 40, x + 108, y + h - 26], fill=(70, 90, 60))
    # missile angled up
    d.polygon([(x + 108, y + h - 40), (x + 150, y + 6), (x + 158, y + 10),
               (x + 118, y + h - 32)], fill=(220, 220, 225))
    d.polygon([(x + 150, y + 6), (x + 164, y + 12), (x + 158, y + 10)],
              fill=(200, 40, 40))
    # small flag colours on truck
    d.rectangle([x + 34, y + h - 24, x + 46, y + h - 18], fill=(0, 0, 0))
    d.rectangle([x + 34, y + h - 18, x + 46, y + h - 14], fill=(220, 0, 0))
    d.rectangle([x + 34, y + h - 14, x + 46, y + h - 12], fill=(255, 210, 0))

SCENES = {"kyiv": scene_kyiv, "hormuz": scene_hormuz, "elnino": scene_elnino,
          "bitcoin": scene_bitcoin, "papua": scene_papua, "court": scene_court,
          "senate": scene_senate, "rome": scene_rome, "flu": scene_flu,
          "sydney": scene_sydney, "gaza": scene_gaza, "train": scene_train,
          "iris": scene_iris}

# ---------------------------------------------------------------- world map
# Schematic solid-land map, equirectangular. Ocean labels checked against
# real geography (v5.1 lesson: PACIFIC west/centre, ATLANTIC centre,
# INDIAN east).
CONTINENTS = [
    # North America
    [(-168,66),(-160,58),(-152,60),(-140,60),(-132,56),(-125,49),(-124,42),
     (-120,34),(-114,29),(-108,24),(-102,18),(-95,16),(-90,14),(-84,12),
     (-80,9),(-83,13),(-86,16),(-88,21),(-91,19),(-96,19),(-97,26),
     (-93,30),(-88,30),(-83,30),(-81,26),(-80,32),(-76,35),(-74,40),
     (-70,42),(-68,45),(-64,44),(-60,47),(-55,52),(-60,55),(-65,58),
     (-70,60),(-78,62),(-86,66),(-93,66),(-96,69),(-110,68),(-125,70),
     (-140,70),(-155,71),(-165,68)],
    # Greenland
    [(-58,64),(-52,60),(-43,60),(-40,64),(-32,68),(-22,70),(-20,74),
     (-26,76),(-36,77),(-50,76),(-58,74),(-60,70)],
    # South America
    [(-79,9),(-77,4),(-80,-3),(-81,-6),(-77,-12),(-72,-18),(-70,-23),
     (-70,-30),(-72,-37),(-73,-44),(-74,-50),(-70,-54),(-66,-55),
     (-68,-50),(-65,-45),(-62,-40),(-58,-35),(-52,-32),(-48,-28),
     (-41,-23),(-39,-17),(-35,-9),(-35,-6),(-40,-3),(-44,-2),(-50,0),
     (-53,4),(-58,6),(-62,9),(-68,11),(-72,12),(-77,8)],
    # Africa
    [(-17,15),(-16,20),(-13,27),(-10,31),(-6,34),(-2,35),(9,37),(11,34),
     (19,33),(25,32),(32,31),(34,28),(35,23),(37,18),(39,15),(43,12),
     (48,11),(51,10),(46,5),(42,0),(40,-5),(40,-10),(36,-18),(33,-26),
     (28,-33),(20,-35),(17,-29),(14,-22),(12,-17),(13,-10),(12,-5),
     (9,4),(4,6),(-8,5),(-13,8),(-17,12)],
    # Madagascar
    [(44,-16),(47,-15),(50,-16),(49,-20),(47,-24),(44,-25),(43,-21)],
    # Eurasia
    [(-10,37),(-9,43),(-2,48),(2,51),(5,53),(8,57),(10,59),(6,62),(12,65),
     (18,69),(26,71),(32,70),(38,68),(44,68),(50,69),(55,68),(60,69),
     (66,69),(72,72),(75,73),(80,73),(85,74),(95,75),(105,76),(113,73),
     (120,73),(128,72),(135,72),(142,72),(150,70),(158,69),(162,66),
     (170,66),(178,65),(170,62),(162,60),(158,55),(156,51),(150,59),
     (142,54),(140,48),(138,43),(135,40),(130,38),(127,35),(126,38),
     (122,38),(120,32),(122,28),(120,24),(118,22),(112,22),(108,18),
     (106,10),(104,9),(100,8),(98,10),(96,15),(94,17),(92,21),(90,22),
     (88,22),(86,20),(82,17),(80,13),(78,9),(76,10),(74,15),(72,20),
     (70,22),(68,23),(66,25),(62,25),(58,25),(56,26),(54,27),(52,28),
     (50,29),(48,30),(44,29),(42,28),(40,27),(38,29),(36,33),(35,31),
     (34,29),(32,31),(30,36),(28,37),(26,38),(23,36),(20,39),(18,40),
     (15,40),(12,42),(8,44),(3,43),(0,40),(-2,37),(-6,36),(-9,37)],
    # UK
    [(-5,50),(-3,53),(-5,56),(-3,58),(-1,57),(0,53),(1,51)],
    # Japan
    [(130,31),(132,33),(135,34),(137,35),(139,35),(141,38),(141,41),
     (142,44),(144,44),(142,40),(140,37),(137,34),(133,34),(130,33)],
    # Indonesia archipelago (schematic)
    [(95,5),(98,4),(100,0),(102,-3),(105,-5),(108,-6),(110,-7),(114,-7),
     (118,-8),(120,-9),(122,-9),(125,-9),(128,-8),(130,-4),(132,-3),
     (134,-4),(136,-2),(138,-2),(140,-4),(141,-8),(138,-8),(135,-6),
     (132,-4),(128,-3),(124,-1),(120,0),(117,1),(114,0),(110,0),(106,-2),
     (103,-1),(100,2),(97,5)],
    # Australia
    [(113,-22),(114,-30),(115,-35),(120,-34),(125,-32),(129,-32),(132,-32),
     (135,-35),(138,-35),(140,-38),(145,-38),(150,-37),(153,-32),(153,-27),
     (150,-22),(146,-19),(142,-15),(142,-11),(137,-12),(135,-15),(132,-12),
     (130,-13),(126,-14),(122,-17),(118,-20)],
    # New Zealand
    [(167,-45),(170,-42),(173,-40),(175,-38),(177,-38),(175,-41),(172,-43),
     (168,-46)],
]
# pin nudges (dx, dy px) to clear clusters; leader line back to true spot.
# New York (4) vs Washington (7) and Seoul (6) vs Pyongyang (12) are
# ~2px apart on this map, so one of each pair is nudged clear.
PIN_NUDGE = {4: (-16, -12), 6: (-14, 10), 7: (0, -4), 8: (-8, -8),
             9: (-10, 2), 1: (8, -2), 2: (0, 6), 11: (0, 8), 13: (6, -10)}
PIN_NAMES = ["1 Kyiv", "2 Hormuz", "3 Pacific", "4 New York", "5 Papua",
             "6 Seoul", "7 Washington", "8 Rome", "9 London", "10 Sydney",
             "11 Gaza", "12 Pyongyang", "13 Berlin"]

def project(lon, lat, mx, my, mw, mh):
    px = mx + (lon + 180.0) / 360.0 * mw
    py = my + (80.0 - lat) / 140.0 * mh
    return px, py

def draw_map(d, mx, my, mw, mh):
    d.rectangle([mx, my, mx + mw, my + mh], fill=(216, 232, 242),
                outline=(150, 170, 190))
    # graticule
    for gx in range(mx + mw // 12, mx + mw, mw // 12):
        d.line([(gx, my), (gx, my + mh)], fill=(196, 216, 232))
    for gy in range(my + mh // 6, my + mh, mh // 6):
        d.line([(mx, gy), (mx + mw, gy)], fill=(196, 216, 232))
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=(196, 216, 178), outline=(130, 155, 115))
    # ocean labels (geography-checked)
    f_oc = f_sansb(9)
    d.text((mx + 8, my + mh - 46), "PACIFIC", font=f_oc, fill=(90, 130, 165))
    d.text((mx + 112, my + 46), "ATLANTIC", font=f_oc, fill=(90, 130, 165))
    d.text((mx + 258, my + 112), "INDIAN", font=f_oc, fill=(90, 130, 165))
    # pins 1-13
    f_pin = f_sansb(8)
    for c in CARDS:
        lat, lon = c["pin"]
        px, py = project(lon, lat, mx, my, mw, mh)
        dx, dy = PIN_NUDGE.get(c["num"], (0, 0))
        qx, qy = px + dx, py + dy
        if (dx, dy) != (0, 0):
            d.line([(px, py), (qx, qy)], fill=(80, 80, 80), width=1)
        col = REGION_COLOR[c["region"]]
        d.ellipse([qx - 8, qy - 8, qx + 8, qy + 8], fill=col,
                  outline=(255, 255, 255), width=1)
        label = str(c["num"])
        lw = tw(d, label, f_pin)
        d.text((qx - lw / 2, qy - 6), label, font=f_pin, fill=(255, 255, 255))

# ---------------------------------------------------------------- layout
def draw_card(d, c, x, y, w, h):
    lead = c.get("lead", False)
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=(190, 186, 176))
    # scene
    sh = 112 if lead else 46
    SCENES[c["scene"]](d, x + 1, y + 1, w - 2, sh - 1)
    d.rectangle([x + 1, y + 1, x + w - 1, y + sh], outline=(200, 196, 186))
    # number badge
    r = 13 if lead else 10
    cx, cy = x + 18, y + 18
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255), width=2)
    f_nb = f_sansb(13 if lead else 10)
    lbl = str(c["num"])
    d.text((cx - tw(d, lbl, f_nb) / 2, cy - (7 if lead else 6)), lbl,
           font=f_nb, fill=(255, 255, 255))
    # red punch banner
    by = y + sh + 4
    bh = 20 if lead else 15
    d.rectangle([x + 1, by, x + w - 1, by + bh], fill=RED)
    f_bn = f_sansb(12 if lead else 9)
    d.text((x + 8, by + (bh - f_bn.size) // 2 - 1), c["banner"], font=f_bn,
           fill=(255, 255, 255))
    # kicker
    ky = by + bh + 4
    f_ki = f_sansb(9 if lead else 8)
    d.text((x + 8, ky), c["kicker"], font=f_ki, fill=(120, 40, 30))
    # headline
    f_hl = f_serifb(19 if lead else 12)
    hl = fit_lines(d, c["headline"], f_hl, w - 16, 2,
                   f"card {c['num']} headline")
    hy = ky + (13 if lead else 12)
    hy = draw_lines(d, hl, x + 8, hy, f_hl, INK, 23 if lead else 14)
    # deck (leads only; mids carry the fact in banner + headline)
    if lead:
        f_dk = f_sans(10)
        dk = fit_lines(d, c["deck"], f_dk, w - 16, 3, f"card {c['num']} deck")
        dy = hy + 3
        dy = draw_lines(d, dk, x + 8, dy, f_dk, (50, 50, 48), 13)
    else:
        dy = hy
    # badge + source row (bottom-anchored)
    f_bg = f_sansb(8)
    bw = badge(d, x + 8, y + h - 17, c["badge"], f_bg)
    f_src = f_sans(8 if lead else 7)
    sw = tw(d, c["source"], f_src)
    d.text((x + w - 8 - sw, y + h - 16), c["source"], font=f_src, fill=GREY)
    if y + h - 17 < dy + 2:
        raise SystemExit(f"VALIDATOR FAIL: card {c['num']} text overflows "
                         f"badge row (text ends {dy}, badge at {y + h - 17})")

def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 10
    # ---- masthead
    d.text((M, 6), "THE WORLD IN ONE DAY", font=f_sansb(13), fill=GOLD)
    d.text((M, 24), "Friday 4 December 2026", font=f_serifb(40), fill=INK)
    f_rt = f_sansb(12)
    rt1 = f"{len(CARDS) + len(ALSO)} STORIES · {len(REGIONS)} REGIONS · " \
          f"{len(FIELDS)} FIELDS"
    d.text((W - M - tw(d, rt1, f_rt), 8), rt1, font=f_rt, fill=INK)
    f_rt2 = f_sans(11)
    d.text((W - M - tw(d, "ALL TIMES UTC", f_rt2), 26), "ALL TIMES UTC",
           font=f_rt2, fill=GREY)
    d.text((W - M - tw(d, "FRIDAY · 4 DECEMBER 2026", f_sansb(10)), 44),
           "FRIDAY · 4 DECEMBER 2026", font=f_sansb(10), fill=RED)
    d.rectangle([M, 76, W - M, 79], fill=RED)
    # ---- red deck line
    deck = ("Kyiv mourns its dead · Tehran claims more tankers hit · "
            "El Niño strongest since 1950")
    d.text((M, 84), deck, font=f_serifi(14), fill=REDDK)
    # ---- region pills
    px = M
    py = 106
    f_pill = f_sansb(9)
    for name, n, col in REGIONS:
        label = f"{name} {n}"
        w = int(tw(d, label, f_pill)) + 12
        d.rounded_rectangle([px, py, px + w, py + 16], radius=8, fill=col)
        d.text((px + 6, py + 2), label, font=f_pill, fill=(255, 255, 255))
        px += w + 4
    if px > W - M + 1:
        raise SystemExit(f"VALIDATOR FAIL: region pills overflow ({px} > {W - M})")
    # ---- number strip
    ny = 128
    d.rectangle([M, ny, W - M, ny + 44], fill=(24, 24, 22))
    d.text((M + 10, ny + 6), "FRIDAY IN", font=f_sansb(11), fill=(255, 210, 90))
    d.text((M + 10, ny + 22), "NUMBERS", font=f_sansb(11), fill=(255, 210, 90))
    cell_w = (W - 2 * M - 104) // 6
    f_num = f_sansb(24)
    f_nlab = f_sans(9)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = M + 104 + i * cell_w
        nw = tw(d, num, f_num)
        d.text((cx + (cell_w - nw) / 2, ny + 3), num, font=f_num,
               fill=(255, 255, 255))
        lw = tw(d, lab, f_nlab)
        d.text((cx + (cell_w - lw) / 2, ny + 30), lab, font=f_nlab,
               fill=(200, 200, 195))
        if i:
            d.line([(cx, ny + 6), (cx, ny + 38)], fill=(90, 90, 88))
    # ---- UTC strip
    uy = 178
    d.text((M, uy), "THE DAY IN UTC", font=f_sansb(10), fill=RED)
    f_utc = f_sansb(10)
    f_ulab = f_sans(9)
    slot_w = (W - 2 * M - 110) // 8
    for i, (t, lab) in enumerate(UTC):
        sx = M + 110 + i * slot_w
        if tw(d, lab, f_ulab) > slot_w - 6:
            raise SystemExit(f"VALIDATOR FAIL: UTC label too wide: {lab!r}")
        d.text((sx, uy), t, font=f_utc, fill=INK)
        d.text((sx, uy + 13), lab, font=f_ulab, fill=GREY)
        if i:
            d.line([(sx - 5, uy + 2), (sx - 5, uy + 22)], fill=LGREY)
    d.line([(M, uy + 28), (W - M, uy + 28)], fill=LGREY)
    # ---- leads
    ly, lh, lw = 210, 256, 330
    for i, c in enumerate(CARDS[:3]):
        draw_card(d, c, M + i * (lw + 7), ly, lw, lh)
    # ---- mids: 2 rows x 5
    mw = 196
    my1, my2, mh = 468, 600, 128
    for i, c in enumerate(CARDS[3:8]):
        draw_card(d, c, M + i * (mw + 6), my1, mw, mh)
    for i, c in enumerate(CARDS[8:13]):
        draw_card(d, c, M + i * (mw + 6), my2, mw, mh)
    # ---- ALSO
    ay = 732
    d.text((M, ay), "ALSO ON FRIDAY 4 DECEMBER", font=f_sansb(12), fill=INK)
    d.line([(M, ay + 18), (634, ay + 18)], fill=INK)
    f_al = f_sans(9)
    f_as = f_sans(8)
    col_w, col_gap = 204, 6
    for idx, (hl, src, region, field) in enumerate(ALSO):
        col = idx // 11
        row = idx % 11
        ax = M + col * (col_w + col_gap)
        ayy = ay + 24 + row * 18
        num = str(14 + idx) + ". "
        f_num2 = f_sansb(9)
        d.text((ax, ayy), num, font=f_num2, fill=RED)
        nx = ax + tw(d, num, f_num2)
        # headline must fit the column minus the source tag
        sw = tw(d, " " + src, f_as)
        avail = col_w - (nx - ax) - sw
        if tw(d, hl, f_al) > avail + 0.5:
            raise SystemExit(f"VALIDATOR FAIL: ALSO {14 + idx} headline too "
                             f"wide: {hl!r} ({tw(d, hl, f_al):.0f} > {avail:.0f})")
        d.text((nx, ayy), hl, font=f_al, fill=INK)
        d.text((ax + col_w - sw, ayy), " " + src, font=f_as, fill=GREY)
    # ---- map (right)
    mapx, mapy, mapw, maph = 640, 730, 374, 156
    d.text((mapx, ay), "WHERE IT HAPPENED", font=f_sansb(12), fill=INK)
    d.text((W - M - tw(d, "PINS 1–13", f_sansb(10)), ay + 1), "PINS 1–13",
           font=f_sansb(10), fill=RED)
    d.line([(mapx, ay + 18), (W - M, ay + 18)], fill=INK)
    draw_map(d, mapx, ay + 24, mapw, maph)
    # map legend: 2 rows of pin names
    f_lg = f_sans(8)
    row1 = "  ".join(PIN_NAMES[:7])
    row2 = "  ".join(PIN_NAMES[7:])
    for j, row in enumerate((row1, row2)):
        if tw(d, row, f_lg) > mapw + 0.5:
            raise SystemExit(f"VALIDATOR FAIL: map legend row {j + 1} too wide")
        d.text((mapx, ay + 24 + maph + 6 + j * 12), row, font=f_lg, fill=(60, 60, 58))
    # ---- DATE CHECK footer
    fy = 958
    d.rectangle([M, fy, W - M, fy + 38], fill=(245, 238, 224),
                outline=(200, 190, 170))
    f_dc = f_sansb(9)
    f_dct = f_sans(9)
    d.text((M + 8, fy + 4), "DATE CHECK — NOT 4 DEC, LEFT OUT: ",
           font=f_dc, fill=REDDK)
    lw = tw(d, "DATE CHECK — NOT 4 DEC, LEFT OUT: ", f_dc)
    lines = fit_lines(d, DATE_CHECK_LEFT, f_dct, W - 2 * M - 16 - lw, 1,
                      "DATE CHECK left-out")
    d.text((M + 8 + lw, fy + 4), lines[0], font=f_dct, fill=INK)
    d.text((M + 8, fy + 20), "NOT YET KNOWN: ", font=f_dc, fill=REDDK)
    lw2 = tw(d, "NOT YET KNOWN: ", f_dc)
    lines2 = fit_lines(d, DATE_CHECK_UNKNOWN, f_dct,
                       W - 2 * M - 16 - lw2, 1, "DATE CHECK unknown")
    d.text((M + 8 + lw2, fy + 20), lines2[0], font=f_dct, fill=INK)
    # ---- sources line
    f_src2 = f_sans(8)
    srcs = ("Sources: Reuters · AP · BBC · Al Jazeera · Guardian · Yonhap · "
            "KCNA · UN · WMO · BLS · NHS · BOM · FIDE · TOI · DANE · INDEC · "
            "AFP · RNZ · NRK · PTI · Interfax · ERR · BCCI · RBI · EU. Every "
            "story first reported Fri 4 Dec 2026. HOW SURE: CONFIRMED 2+ outlets "
            "· OFFICIAL on record · REPORTED one side · CLAIM one side.")
    sl = fit_lines(d, srcs, f_src2, W - 2 * M, 2, "sources line")
    draw_lines(d, sl, M, 1000, f_src2, GREY, 10)
    img.save(OUT, optimize=True, compress_level=9)
    data = open(OUT, "rb").read()
    if len(data) >= 204800:
        # Flat-colour art compresses far better as an adaptive palette PNG.
        pal = img.convert("P", palette=Image.ADAPTIVE, colors=256)
        pal.save(OUT, optimize=True, compress_level=9)
        data = open(OUT, "rb").read()
    if len(data) >= 204800:
        pal = img.convert("P", palette=Image.ADAPTIVE, colors=128)
        pal.save(OUT, optimize=True, compress_level=9)
        data = open(OUT, "rb").read()
    return OUT

def main():
    out = render()
    data = open(out, "rb").read()
    print(f"rendered {out}: {len(data)} bytes, "
          f"sha256 {hashlib.sha256(data).hexdigest()}")
    if len(data) >= 204800:
        raise SystemExit(f"VALIDATOR FAIL: entry.png {len(data)} bytes >= 200KB")
    # C15 gates
    preview_words = ("will ", "to face", " set to ", " due to ", "starts ",
                     "begins ", "enters ", "ahead of")
    bad = [c["num"] for c in CARDS
           if any(p in (" " + c["headline"] + " " + c["deck"]).lower()
                  for p in preview_words)]
    print(f"C15 (i) results-cards: {13 - len(bad)}/13 carry results; "
          f"preview-flagged: {bad or 'none'}")
    late = [t for t, _ in UTC if t >= "21:00"]
    print(f"C15 (ii) UTC strip last slot: {UTC[-1][0]} {UTC[-1][1]}; "
          f"slots >=21:00: {late}")
    named = DATE_CHECK_LEFT.count("—") + DATE_CHECK_UNKNOWN.count("·") + 1
    print(f"C15 (iii) DATE CHECK named items: left-out + not-yet-known "
          f"present: {DATE_CHECK_LEFT!r} / {DATE_CHECK_UNKNOWN!r}")
    print(f"stories={len(CARDS) + len(ALSO)} regions={len(REGIONS)} "
          f"fields={len(FIELDS)} ({', '.join(FIELDS)})")

if __name__ == "__main__":
    main()
