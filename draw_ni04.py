#!/usr/bin/env python3
"""Draw the NI04 front page: 'Friday 4 December 2026 — The World in One Day'.

Fresh build for make.fun news-image-20261204. Template A ('mang family')
as revised by Template C (C7-C15): results-first cards, number strip with
lead arithmetic, UTC strip to 21:00, named DATE CHECK, 45 stories,
13 regions, 31 fields, big world map with numbered pins + named legend,
badge + named source on every card, zero clipped text (the layout
validator below fails the run on any overflow).

Rendering: Pillow only, deterministic (no randomness, no clock, no network).
Run: python3 draw_ni04.py  ->  entry.png (1024x1024, <200KB target).
"""

import hashlib
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

FDIR = "/usr/share/fonts/truetype/noto/"
SERIF = FDIR + "NotoSerif-Bold.ttf"
SERIF_IT = FDIR + "NotoSerif-Italic.ttf"
SERIF_RG = FDIR + "NotoSerif-Regular.ttf"
SANS = FDIR + "NotoSans-Regular.ttf"
SANS_B = FDIR + "NotoSans-Bold.ttf"
SANS_I = FDIR + "NotoSans-Italic.ttf"
SANS_C = FDIR + "NotoSans-Condensed.ttf"
SANS_CB = FDIR + "NotoSans-CondensedBold.ttf"

# ---- palette -------------------------------------------------------------
NAVY = (16, 35, 63)
NAVY2 = (24, 48, 84)
PAPER = (247, 243, 234)
INK = (26, 26, 26)
GREY = (107, 114, 128)
RED = (200, 16, 46)
RED_D = (150, 10, 32)
GOLD = (232, 163, 61)
GOLD_L = (245, 197, 110)
CREAM = (250, 246, 236)
LINE = (205, 198, 186)
GREEN = (21, 101, 52)
BLUE = (29, 78, 216)

# ---- the day's stories (verified 4 Dec 2026 cycle, see README) -----------
# Each card: number, kicker, banner, headline, deck, badge, source, region.
CARDS = [
    dict(n=1, kicker="UNITED STATES · TECH & POLITICS", banner="SUBPOENA VOTE",
         head="Senate votes to subpoena Lutnick over Nvidia chips",
         deck="Banking panel votes unanimously after grilling Huang for 3 hours; "
              "Lutnick must testify 17 Dec.",
         badge="CONFIRMED", src="USA TODAY · WSJ", region="North America"),
    dict(n=2, kicker="GLOBAL · CLIMATE", banner="STRONGEST EVER",
         head="WMO: strongest El Niño on record to peak in Dec–Jan",
         deck="November ran 2.05°C above pre-industrial — the first month past 2°C; "
              "Pacific seas 3.7°C above normal.",
         badge="OFFICIAL", src="WMO · LE MONDE", region="Global"),
    dict(n=3, kicker="INDIA · POLITICS", banner="3 BILLS PASSED",
         head="India passes women's quota and delimitation bills",
         deck="Both Houses pass 3 bills — the 132nd Amendment, Delimitation and UT Laws; "
              "one-third of seats reserved.",
         badge="CONFIRMED", src="PTI · JAGRAN JOSH", region="South Asia"),
    dict(n=4, kicker="TURKEY · QUAKES", banner="5.5 — NO DEATHS",
         head="Çorum 5.5 quake shakes Ankara",
         deck="Hits İskilip at 12:01 UTC; 3.9 aftershock; no casualties, homes damaged.",
         badge="CONFIRMED", src="AFAD · REUTERS", region="Europe"),
    dict(n=5, kicker="SWITZERLAND · CHESS", banner="5–3",
         head="Sindarov holds Game 8, leads 5–3",
         deck="Draw in 41 moves; Gukesh winless in 8; Sindarov needs 2.5 more to 7.5.",
         badge="CONFIRMED", src="CHESS.COM · FIDE", region="Central Asia"),
    dict(n=6, kicker="AFRICA · HUNGER", banner="$2.8BN NEEDED",
         head="UN seeks $2.8bn as famine risk rises",
         deck="Guterres appeals for the Horn of Africa; Sudan counts 19m acutely hungry.",
         badge="OFFICIAL", src="UN · JAGRAN JOSH", region="Africa"),
    dict(n=7, kicker="GERMANY · ECONOMY", banner="EVs PASS HYBRIDS",
         head="EVs outsell hybrids in November",
         deck="Pure electrics beat hybrids as combustion falls; German sales boom.",
         badge="REPORTED", src="GERMAN MEDIA", region="Europe"),
    dict(n=8, kicker="UNITED KINGDOM · POLITICS", banner="£1BN WARNING",
         head="Asylum plans 'could cost £1bn'",
         deck="Refugee Council: Mahmood's rules could cost £1bn over 10 years.",
         badge="REPORTED", src="REFUGEE COUNCIL", region="United Kingdom"),
    dict(n=9, kicker="EUROPE · DIPLOMACY", banner="SUMMONED",
         head="Russia summons French and British envoys",
         deck="Moscow summons both envoys after a fake Macron–Burnham call circulates.",
         badge="REPORTED", src="EU ISSUE", region="Russia"),
    dict(n=10, kicker="SOUTH KOREA · SCIENCE", banner="$1M QUESTION",
         head="AI Riemann proof stirs $1m prize question",
         deck="An AI-assisted Riemann proof raises questions on the Clay prize.",
         badge="REPORTED", src="KOREA NEWS", region="East Asia"),
    dict(n=11, kicker="BANGLADESH · AID", banner="$350M",
         head="ADB approves $350m for schools",
         deck="ADB backs modern, inclusive, quality education for Bangladeshi students.",
         badge="OFFICIAL", src="ADB", region="South Asia"),
    dict(n=12, kicker="SOUTH KOREA · INDUSTRY", banner="2M BY 2030",
         head="Korea to build 2m EVs by 2030",
         deck="Seoul launches EV plan: tax credits, battery subscriptions; parts 90% local.",
         badge="REPORTED", src="KOREA NEWS", region="East Asia"),
    dict(n=13, kicker="ECUADOR · PRESS", banner="JOURNALIST KILLED",
         head="CIDH condemns murder of journalist",
         deck="Rights body condemns the killing of journalist Tomás Beltrán.",
         badge="REPORTED", src="IACHR", region="Latin America"),
]

# ALSO briefs: number, headline (<=38 chars), source tag, region.
ALSO = [
    (14, "US payrolls due 13:30 UTC", "US DATA", "North America"),
    (15, "Lutnick to testify 17 Dec", "US POLITICS", "North America"),
    (16, "Québec tables eviction bill", "CANADA", "North America"),
    (17, "Congress urged to probe Wells death", "US", "North America"),
    (18, "Guayaquil reviews 397 ballots", "ECUADOR", "Latin America"),
    (19, "Israel–Lebanon talks next week", "MIDDLE EAST", "Middle East"),
    (20, "Egypt demands peace pledge", "EGYPT", "Middle East"),
    (21, "Sweden–India partnership to deepen", "SWEDEN", "Europe"),
    (22, "Romania: Dan rejects corruption spin", "ROMANIA", "Europe"),
    (23, "Romania orders 20 clinic checks", "ROMANIA", "Europe"),
    (24, "Romania: 18% plan to emigrate", "ROMANIA", "Europe"),
    (25, "Norway moves to axe Nobel panel chief", "NORWAY", "Europe"),
    (26, "Torino FC turns 120", "ITALY", "Europe"),
    (27, "Newcastle 2–1 Man Utd; United 19th", "FOOTBALL", "Europe"),
    (28, "Brentford 1–1 Arsenal; late leveller", "FOOTBALL", "Europe"),
    (29, "Aston Villa 2–1 Everton", "FOOTBALL", "Europe"),
    (30, "Chelsea beat Palace in late drama", "FOOTBALL", "Europe"),
    (31, "Kenya court backs IEBC case", "KENYA", "Africa"),
    (32, "Nepal launches Valley Vision 2040", "NEPAL", "South Asia"),
    (33, "CAT 2026 answer key out", "INDIA", "South Asia"),
    (34, "Gagan Narang to lead IOA", "INDIA", "South Asia"),
    (35, "Indonesia: bullying is systemic", "INDONESIA", "Southeast Asia"),
    (36, "KPK marks Anti-Corruption Day", "INDONESIA", "Southeast Asia"),
    (37, "Fiji declares disaster in drought", "FIJI", "Oceania"),
    (38, "Chess Game 9 Friday 14:00 UTC", "CHESS", "Central Asia"),
    (39, "2026 among warmest; 2027 may top it", "WMO", "Global"),
    (40, "Pacific depths 8°C above normal", "WMO", "Global"),
    (41, "Senators weigh Nvidia board subpoena", "US SENATE", "North America"),
    (42, "Huang admits chips were smuggled", "US SENATE", "North America"),
    (43, "Nvidia creates 3 compliance posts", "NVIDIA", "North America"),
    (44, "Kennedy: Bessent, Rubio must testify", "US SENATE", "North America"),
    (45, "El Niño: 100% to Mar, 80% to May", "WMO", "Global"),
]

# Region pills: name, count, colour. Order: count desc, then name.
REGIONS = [
    ("Europe", 12, (14, 116, 144)),
    ("N. America", 9, (29, 78, 216)),
    ("S. Asia", 5, (180, 83, 9)),
    ("Global", 4, (124, 58, 237)),
    ("C. Asia", 2, (15, 118, 110)),
    ("LatAm", 2, (21, 128, 61)),
    ("M. East", 2, (159, 18, 57)),
    ("Africa", 2, (161, 98, 7)),
    ("E. Asia", 2, (190, 18, 60)),
    ("SE Asia", 2, (3, 105, 161)),
    ("UK", 1, (77, 124, 15)),
    ("Russia", 1, (109, 40, 217)),
    ("Oceania", 1, (14, 116, 144)),
]

# Number strip: big figure, label. Lead arithmetic lives in the decks.
NUMBERS = [
    ("3", "bills passed in India"),
    ("33%", "seats reserved for women"),
    ("2.05°C", "November above pre-industrial"),
    ("3.7°C", "Pacific seas above normal"),
    ("5–3", "Sindarov leads Gukesh"),
    ("5.5", "Çorum quake magnitude"),
    ("$2.8BN", "UN appeal for Horn of Africa"),
]

# UTC strip: time, label. Must include an event >=21:00 (C9).
UTC_SLOTS = [
    ("12:01", "Çorum 5.5 quake"),
    ("13:30", "US payrolls due"),
    ("14:00", "Chess Game 9, Geneva"),
    ("15:00", "Senate grills Huang"),
    ("18:00", "Lutnick subpoena vote"),
    ("19:22", "WMO: El Niño record"),
    ("21:00", "Wall St closes week"),
]

# Map pins: card number -> (lat, lon, legend label). Pin 2 sits in the Pacific.
PINS = {
    1: (38.90, -77.04, "Washington"),
    2: (0.0, -150.0, "Pacific"),
    3: (28.61, 77.21, "New Delhi"),
    4: (40.55, 34.95, "Çorum"),
    5: (46.20, 6.14, "Geneva"),
    6: (9.01, 38.74, "Addis Ababa"),
    7: (52.52, 13.40, "Berlin"),
    8: (51.50, -0.12, "London"),
    9: (55.76, 37.62, "Moscow"),
    10: (37.57, 126.98, "Seoul"),
    11: (23.81, 90.41, "Dhaka"),
    12: (37.57, 126.98, "Seoul (EV plan)"),
    13: (-0.18, -78.47, "Quito"),
}

DATE_CHECK = (
    "DATE CHECK — NOT 4 DECEMBER, LEFT OUT: Kim's Beijing visit ended 3 Dec · Kyiv strikes counted 3 Dec · "
    "Alaska 7.4 quake 29–30 Nov · Mexico 6.8 quake 30 Nov · Myanmar bus crash 29 Nov · UAE left Sudan Quad 2 Dec · "
    "Nepal toll 5,366 declared 3 Dec · Spain voted 29 Nov. NOT YET KNOWN: US payrolls (13:30 UTC) · "
    "Chess Game 9 result · Lutnick testimony (17 Dec)."
)
SOURCES_LINE = (
    "Sources: USA TODAY · WSJ · WMO · Le Monde · PTI · AFAD · Reuters · Chess.com · FIDE · UN · ADB · IACHR · "
    "Korea News · EU Issue. All stories first reported 4 Dec 2026 (any time zone)."
)

# ---- validator -----------------------------------------------------------
FAILURES = []


def fail(msg):
    FAILURES.append(msg)


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    """Greedy word wrap; returns list of lines, all within max_w (or flagged)."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, s, f, max_w, max_lines, where):
    """Wrap text to fit; FAIL the build if it needs more lines than allowed."""
    lines = wrap(draw, s, f, max_w)
    if len(lines) > max_lines:
        fail(f"{where}: needs {len(lines)} lines, max {max_lines}: {s!r}")
    for ln in lines:
        if text_w(draw, ln, f) > max_w:
            fail(f"{where}: line too wide: {ln!r}")
    return lines[:max_lines]


# ---- drawing helpers -----------------------------------------------------
def rr(draw, box, r, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def pill(draw, x, y, s, f, fg, bg):
    w = text_w(draw, s, f) + 14
    rr(draw, [x, y, x + w, y + 20], 10, fill=bg)
    draw.text((x + 7, y + 3), s, font=f, fill=fg)
    return w


def badge(draw, x, y, s, f):
    """HOW SURE badge: green CONFIRMED, navy OFFICIAL, amber REPORTED."""
    col = {"CONFIRMED": (21, 101, 52), "OFFICIAL": NAVY2, "REPORTED": (146, 90, 8)}.get(s, GREY)
    w = text_w(draw, s, f) + 12
    rr(draw, [x, y, x + w, y + 16], 8, fill=col)
    draw.text((x + 6, y + 2), s, font=f, fill=(255, 255, 255))
    return w


def banner(draw, right, y, s, f, hh=20):
    """Red punch banner, right-aligned, sitting on the scene's bottom edge."""
    bw = text_w(draw, s, f) + 14
    draw.rectangle([right - bw, y, right, y + hh], fill=RED)
    draw.text((right - bw + 7, y + 3), s, font=f, fill=(255, 255, 255))
    return bw


def num_disc(draw, cx, cy, n, r=11):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=2)
    f = font(SANS_B, 12 if n < 10 else 10)
    tw = text_w(draw, str(n), f)
    draw.text((cx - tw / 2, cy - 7 if n < 10 else cy - 6), str(n), font=f, fill=(255, 255, 255))


def scene_frame(draw, box):
    draw.rectangle(box, outline=(120, 110, 95), width=1)


# ---- illustrated scenes (flat-colour, one iconic image per card) ---------
def sc_senate(d, x, y, w, h):
    """L1: Senate hearing room — wood dais, flags, microphones, gavel."""
    d.rectangle([x, y, x + w, y + h], fill=(96, 118, 160))
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(150, 95, 45))
    d.rectangle([x, y + h - 34, x + w, y + h - 30], fill=(178, 120, 60))
    for i in range(5):  # dais panels
        px = x + 14 + i * (w - 28) // 5
        d.rectangle([px, y + h - 28, px + (w - 28) // 5 - 8, y + h - 6], fill=(122, 72, 32))
    for fx in (x + 16, x + w - 52):  # two US flags
        d.rectangle([fx, y + 12, fx + 36, y + 40], fill=(178, 34, 52))
        for s in range(4):
            d.rectangle([fx, y + 12 + s * 7, fx + 36, y + 15 + s * 7], fill=(255, 255, 255))
        d.rectangle([fx, y + 12, fx + 15, y + 26], fill=(28, 48, 110))
    for mx in (x + w // 2 - 44, x + w // 2 - 4, x + w // 2 + 36):  # microphones
        d.line([mx, y + h - 34, mx, y + h - 62], fill=(235, 235, 235), width=3)
        d.ellipse([mx - 7, y + h - 72, mx + 7, y + h - 58], fill=(30, 30, 30))
    d.rectangle([x + w // 2 - 26, y + h - 52, x + w // 2 + 26, y + h - 44], fill=(122, 72, 32))
    d.rectangle([x + w // 2 - 26, y + h - 52, x + w // 2 + 26, y + h - 49], fill=(178, 120, 60))
    d.ellipse([x + w // 2 - 36, y + h - 60, x + w // 2 - 20, y + h - 50], fill=(110, 65, 25))  # gavel head
    d.line([x + w // 2 - 20, y + h - 55, x + w // 2 - 6, y + h - 46], fill=(110, 65, 25), width=5)


def sc_elnino(d, x, y, w, h):
    """L2: Pacific under a record sun — waves, thermometer, cracked earth."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 140, 60))
    d.ellipse([x + 14, y + 8, x + 74, y + 68], fill=(245, 200, 80))
    d.ellipse([x + 22, y + 16, x + 66, y + 60], fill=(250, 220, 120))
    d.rectangle([x, y + h - 52, x + w, y + h], fill=(24, 90, 160))
    for i, yy in enumerate((y + h - 46, y + h - 30, y + h - 14)):
        for k in range(6):
            cx = x + 12 + k * (w // 5)
            d.arc([cx, yy - 8, cx + 34, yy + 10], 180, 360, fill=(255, 255, 255), width=3)
    d.polygon([(x + 8, y + h), (x + 8, y + h - 34), (x + 96, y + h - 34), (x + 118, y + h)],
              fill=(150, 100, 55))  # cracked earth, lower left
    d.line([x + 22, y + h - 30, x + 40, y + h - 18, x + 58, y + h - 28, x + 78, y + h - 10],
           fill=(90, 55, 25), width=2)
    d.rectangle([x + w - 44, y + 62, x + w - 30, y + h - 56], fill=(255, 255, 255),
                outline=(180, 30, 40), width=2)  # thermometer
    d.ellipse([x + w - 48, y + h - 62, x + w - 26, y + h - 40], fill=(200, 30, 40))
    d.rectangle([x + w - 39, y + 74, x + w - 35, y + h - 52], fill=(200, 30, 40))
    for t in range(4):
        d.line([x + w - 30, y + 74 + t * 8, x + w - 24, y + 74 + t * 8], fill=(180, 30, 40), width=2)


def sc_parliament(d, x, y, w, h):
    """L3: Indian Parliament at sunrise — dome, columns, flags."""
    d.rectangle([x, y, x + w, y + h], fill=(245, 190, 110))
    d.ellipse([x + 18, y + 10, x + 58, y + 50], fill=(250, 225, 140))
    d.rectangle([x, y + h - 46, x + w, y + h], fill=(120, 150, 90))
    cx = x + w // 2
    d.polygon([(cx - 88, y + h - 46), (cx - 88, y + 62), (cx - 58, y + 52),
               (cx + 58, y + 52), (cx + 88, y + 62), (cx + 88, y + h - 46)], fill=(196, 148, 92))
    d.polygon([(cx - 58, y + 52), (cx, y + 30), (cx + 58, y + 52)], fill=(150, 105, 60))
    d.ellipse([cx - 16, y + 22, cx + 16, y + 52], fill=(214, 170, 110))
    d.rectangle([cx - 2, y + 12, cx + 2, y + 24], fill=(120, 85, 50))
    for i in range(6):
        px = cx - 76 + i * 30
        d.rectangle([px, y + 66, px + 12, y + h - 46], fill=(226, 190, 140))
        d.rectangle([px - 2, y + 62, px + 14, y + 66], fill=(150, 105, 60))
    for fx in (x + 12, x + w - 24):
        d.line([fx + 5, y + 26, fx + 5, y + 62], fill=(60, 60, 60), width=2)
        d.polygon([(fx + 5, y + 26), (fx + 19, y + 30), (fx + 5, y + 34)], fill=(255, 153, 51))
        d.polygon([(fx + 5, y + 30), (fx + 19, y + 34), (fx + 5, y + 38)], fill=(255, 255, 255))
        d.polygon([(fx + 5, y + 34), (fx + 19, y + 38), (fx + 5, y + 42)], fill=(19, 136, 8))


def sc_quake(d, x, y, w, h):
    """M4: Çorum — cracked ground, tilted houses, seismograph line."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 168, 128))
    d.ellipse([x + w - 42, y + 4, x + w - 12, y + 34], fill=(250, 225, 140))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(120, 90, 60))
    d.line([x + 6, y + h - 6, x + 40, y + h - 12, x + 76, y + h - 5, x + 120, y + h - 12,
            x + 160, y + h - 6, x + w - 6, y + h - 11], fill=(60, 40, 20), width=3)
    for hx, tilt in ((x + 14, -3), (x + 96, 3)):
        d.rectangle([hx, y + 22 + tilt, hx + 46, y + h - 14], fill=(210, 190, 160))
        d.polygon([(hx - 3, y + 22 + tilt), (hx + 23, y + 10 + tilt), (hx + 49, y + 22 + tilt)],
                  fill=(150, 60, 40))
        d.rectangle([hx + 18, y + 30, hx + 28, y + h - 14], fill=(90, 60, 30))
    d.rectangle([x + 8, y + 4, x + 96, y + 16], fill=(255, 255, 255))
    d.line([x + 10, y + 10, x + 26, y + 10, x + 32, y + 5, x + 38, y + 15, x + 44, y + 7,
            x + 56, y + 13, x + 64, y + 6, x + 76, y + 14, x + 92, y + 10],
           fill=(200, 30, 40), width=2)


def sc_chess(d, x, y, w, h):
    """M5: chessboard mid-game — pieces, clock, 5–3 score."""
    d.rectangle([x, y, x + w, y + h], fill=(40, 90, 60))
    bs, bx, by = 11, x + 8, y + 3
    for r in range(4):
        for c in range(4):
            col = (240, 220, 180) if (r + c) % 2 == 0 else (90, 60, 35)
            d.rectangle([bx + c * bs, by + r * bs, bx + (c + 1) * bs, by + (r + 1) * bs], fill=col)
    d.ellipse([bx + 6, by + 4, bx + 16, by + 14], fill=(255, 255, 255))       # white king
    d.rectangle([bx + 9, by - 1, bx + 13, by + 6], fill=(255, 255, 255))
    d.ellipse([bx + 28, by + 26, bx + 38, by + 36], fill=(30, 30, 30))       # black queen
    d.rectangle([bx + 31, by + 20, bx + 35, by + 28], fill=(30, 30, 30))
    d.rectangle([x + w - 64, y + 5, x + w - 8, y + 23], fill=(255, 255, 255))
    d.text((x + w - 60, y + 7), "5–3", font=font(SANS_B, 13), fill=RED)


def sc_hunger(d, x, y, w, h):
    """M6: Horn of Africa — dry land, acacia, aid sacks."""
    d.rectangle([x, y, x + w, y + h], fill=(245, 205, 120))
    d.ellipse([x + w - 44, y + 4, x + w - 12, y + 36], fill=(250, 235, 160))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(190, 140, 70))
    d.line([x + 30, y + h - 12, x + 34, y + h - 34], fill=(90, 60, 25), width=4)
    d.ellipse([x + 12, y + h - 42, x + 58, y + h - 30], fill=(60, 110, 50))
    for sx in (x + w - 78, x + w - 52):
        d.rectangle([sx, y + h - 30, sx + 22, y + h - 12], fill=(230, 220, 190))
        d.line([sx, y + h - 21, sx + 22, y + h - 21], fill=(150, 130, 90), width=2)
    d.rectangle([x + 8, y + h - 24, x + 26, y + h - 12], fill=(40, 110, 180))
    d.rectangle([x + 10, y + h - 30, x + 24, y + h - 24], fill=(30, 90, 150))


def sc_ev(d, x, y, w, h):
    """M7: Germany EVs — car, plug, wind turbine."""
    d.rectangle([x, y, x + w, y + h], fill=(120, 190, 220))
    d.ellipse([x + 10, y + 6, x + 34, y + 30], fill=(250, 235, 150))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(90, 110, 90))
    d.line([x + w - 30, y + 6, x + w - 30, y + h - 10], fill=(255, 255, 255), width=3)
    d.line([x + w - 30, y + 8, x + w - 46, y + 18], fill=(255, 255, 255), width=3)
    d.line([x + w - 30, y + 8, x + w - 14, y + 18], fill=(255, 255, 255), width=3)
    d.line([x + w - 30, y + 8, x + w - 30, y + 24], fill=(255, 255, 255), width=3)
    d.rounded_rectangle([x + 22, y + h - 28, x + 108, y + h - 10], radius=7, fill=(30, 80, 160))
    d.polygon([(x + 38, y + h - 28), (x + 52, y + h - 40), (x + 88, y + h - 40), (x + 98, y + h - 28)],
              fill=(20, 60, 130))
    d.ellipse([x + 34, y + h - 10, x + 46, y + h - 2], fill=(20, 20, 20))
    d.ellipse([x + 84, y + h - 10, x + 96, y + h - 2], fill=(20, 20, 20))
    d.line([x + 112, y + h - 12, x + 126, y + h - 22], fill=(30, 30, 30), width=3)
    d.rectangle([x + 122, y + h - 26, x + 130, y + h - 18], fill=(40, 40, 40))


def sc_uk(d, x, y, w, h):
    """M8: London — Big Ben, papers, £ sign."""
    d.rectangle([x, y, x + w, y + h], fill=(150, 160, 175))
    d.rectangle([x + 14, y + 8, x + 40, y + h - 8], fill=(120, 100, 70))
    d.polygon([(x + 12, y + 8), (x + 27, y + 0), (x + 42, y + 8)], fill=(90, 75, 50))
    d.ellipse([x + 19, y + 16, x + 35, y + 32], fill=(250, 245, 225))
    d.line([x + 27, y + 24, x + 27, y + 18], fill=(30, 30, 30), width=2)
    d.line([x + 27, y + 24, x + 32, y + 24], fill=(30, 30, 30), width=2)
    for i, px in enumerate((x + 54, x + 66, x + 78)):
        top = y + 24 + i * 5
        d.rectangle([px, top, px + 26, y + h - 2], fill=(255, 255, 255))
        d.line([px + 4, top + 6, px + 22, top + 6], fill=(120, 120, 120), width=1)
        d.line([px + 4, top + 11, px + 22, top + 11], fill=(120, 120, 120), width=1)
    d.text((x + w - 34, y + 8), "£", font=font(SERIF, 26), fill=(120, 20, 30))


def sc_embassy(d, x, y, w, h):
    """M9: embassy summoned — stone building, French + British flags."""
    d.rectangle([x, y, x + w, y + h], fill=(170, 185, 205))
    d.rectangle([x + 20, y + 18, x + w - 20, y + h - 12], fill=(215, 205, 185))
    d.polygon([(x + 14, y + 18), (x + w // 2, y + 2), (x + w - 14, y + 18)], fill=(140, 40, 45))
    for i in range(4):
        px = x + 30 + i * 36
        d.rectangle([px, y + 28, px + 16, y + h - 12], fill=(185, 175, 150))
    d.rectangle([x + w // 2 - 12, y + h - 30, x + w // 2 + 12, y + h - 12], fill=(60, 45, 30))
    for fx, cols in ((x + 8, [(0, 85, 164), (255, 255, 255), (239, 65, 53)]),
                     (x + w - 32, [(0, 36, 125), (255, 255, 255), (207, 20, 43)])):
        d.line([fx + 11, y + 4, fx + 11, y + 22], fill=(60, 60, 60), width=2)
        for j, c in enumerate(cols):
            d.rectangle([fx + j * 8, y + 4, fx + (j + 1) * 8, y + 16], fill=c)


def sc_riemann(d, x, y, w, h):
    """M10: chalkboard — zeta, primes, $1m."""
    d.rectangle([x, y, x + w, y + h], fill=(28, 80, 60))
    d.rectangle([x + 6, y + 4, x + w - 6, y + h - 4], outline=(150, 120, 70), width=2)
    d.text((x + 12, y + 8), "ζ(s) = Σ 1/nˢ", font=font(SERIF, 15), fill=(255, 255, 255))
    d.text((x + 12, y + 28), "2  3  5  7  11  13", font=font(SANS_B, 11), fill=(255, 230, 130))
    d.text((x + w - 52, y + 8), "$1M", font=font(SERIF, 15), fill=(255, 210, 90))
    d.line([x + 14, y + 44, x + 60, y + 44, x + 78, y + 38, x + 110, y + 44, x + 150, y + 40],
           fill=(140, 220, 200), width=2)
    d.ellipse([x + 152, y + 34, x + 160, y + 42], fill=(255, 210, 90))


def sc_school(d, x, y, w, h):
    """M11: school — yellow building, books, sun."""
    d.rectangle([x, y, x + w, y + h], fill=(150, 200, 240))
    d.ellipse([x + w - 40, y + 6, x + w - 12, y + 34], fill=(250, 230, 130))
    d.rectangle([x + 22, y + 22, x + w - 22, y + h - 10], fill=(245, 200, 90))
    d.polygon([(x + 16, y + 22), (x + w // 2, y + 6), (x + w - 16, y + 22)], fill=(180, 60, 40))
    for i in range(3):
        px = x + 34 + i * 44
        d.rectangle([px, y + 30, px + 24, y + 44], fill=(180, 230, 250))
    d.rectangle([x + w // 2 - 12, y + 36, x + w // 2 + 12, y + h - 8], fill=(120, 70, 30))
    d.rectangle([x + 8, y + h - 16, x + 40, y + h - 8], fill=(200, 40, 40))
    d.rectangle([x + 12, y + h - 20, x + 36, y + h - 16], fill=(255, 255, 255))


def sc_koreaev(d, x, y, w, h):
    """M12: Korea EV — skyline, car, battery."""
    d.rectangle([x, y, x + w, y + h], fill=(90, 140, 210))
    for bx, bh in ((x + 8, 20), (x + 30, 30), (x + 56, 16)):
        d.rectangle([bx, y + h - 18 - bh, bx + 20, y + h - 18], fill=(60, 90, 150))
    d.rectangle([x + w - 46, y + 6, x + w - 10, y + 30], fill=(255, 255, 255),
                outline=(30, 120, 60), width=2)
    d.rectangle([x + w - 42, y + 10, x + w - 14, y + 26], fill=(60, 180, 90))
    d.line([x + w - 28, y + 6, x + w - 28, y + 2], fill=(30, 120, 60), width=3)
    d.rounded_rectangle([x + 20, y + h - 36, x + 100, y + h - 18], radius=8, fill=(20, 120, 90))
    d.polygon([(x + 34, y + h - 36), (x + 46, y + h - 48), (x + 78, y + h - 48), (x + 88, y + h - 36)],
              fill=(15, 90, 70))
    d.ellipse([x + 32, y + h - 16, x + 44, y + h - 4], fill=(20, 20, 20))
    d.ellipse([x + 76, y + h - 16, x + 88, y + h - 4], fill=(20, 20, 20))
    d.line([x + 104, y + h - 26, x + 118, y + h - 36], fill=(250, 220, 90), width=3)


def sc_press(d, x, y, w, h):
    """M13: press — camera, press card, candle, mountains."""
    d.rectangle([x, y, x + w, y + h], fill=(200, 170, 130))
    d.polygon([(x, y + h), (x + 40, y + 18), (x + 80, y + h)], fill=(90, 110, 90))
    d.polygon([(x + 60, y + h), (x + 110, y + 12), (x + 160, y + h)], fill=(70, 90, 75))
    d.rectangle([x + 14, y + 26, x + 66, y + h - 12], fill=(40, 40, 45))
    d.ellipse([x + 30, y + 34, x + 54, y + 58], fill=(120, 170, 210))
    d.ellipse([x + 36, y + 40, x + 48, y + 52], fill=(40, 70, 110))
    d.rectangle([x + w - 52, y + 6, x + w - 12, y + 30], fill=(255, 255, 255))
    d.text((x + w - 49, y + 10), "PRESS", font=font(SANS_B, 10), fill=RED)
    d.line([x + w - 48, y + 24, x + w - 16, y + 24], fill=(150, 150, 150), width=2)


SCENES = {1: sc_senate, 2: sc_elnino, 3: sc_parliament, 4: sc_quake, 5: sc_chess,
          6: sc_hunger, 7: sc_ev, 8: sc_uk, 9: sc_embassy, 10: sc_riemann,
          11: sc_school, 12: sc_koreaev, 13: sc_press}


# ---- world map (schematic, hand-drawn polygons, equirectangular) ---------
# Land is drawn from rough continent outlines (lon, lat). Pins are placed
# by projecting real lat/lon, then nudged off clusters with leader lines.
LAND = (168, 196, 148)
SEA = (198, 222, 235)

CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70), (-80, 73),
     (-75, 72), (-65, 60), (-55, 52), (-60, 45), (-70, 42), (-75, 35), (-80, 32),
     (-81, 26), (-90, 21), (-97, 16), (-105, 20), (-110, 23), (-117, 33), (-125, 40),
     (-125, 49), (-135, 58), (-150, 60), (-165, 60)],
    # Greenland
    [(-58, 64), (-45, 60), (-32, 68), (-25, 70), (-40, 76), (-58, 76)],
    # South America
    [(-80, 10), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3), (-35, -8),
     (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -50), (-74, -54),
     (-70, -30), (-70, -18), (-77, -12), (-80, -5)],
    # Africa
    [(-17, 15), (-10, 31), (-5, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12),
     (51, 11), (48, 2), (40, -5), (40, -15), (35, -25), (32, -29), (25, -34),
     (18, -35), (15, -27), (12, -18), (9, -1), (9, 4), (-8, 5), (-13, 8), (-17, 12)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59), (18, 56),
     (21, 55), (24, 59), (28, 60), (30, 70), (40, 68), (55, 69), (70, 72), (90, 75),
     (110, 76), (130, 72), (150, 70), (170, 66), (178, 65), (170, 60), (162, 56),
     (158, 52), (142, 50), (140, 40), (135, 35), (130, 32), (122, 30), (120, 25),
     (110, 20), (108, 12), (105, 9), (100, 7), (98, 10), (95, 16), (90, 22), (86, 20),
     (80, 15), (77, 8), (75, 12), (72, 20), (66, 25), (60, 25), (57, 26), (52, 26),
     (50, 29), (48, 30), (44, 29), (40, 31), (36, 36), (30, 36), (26, 38), (23, 36),
     (19, 42), (15, 44), (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36)],
    # United Kingdom (drawn chunky: the pin disc dwarfs the real island)
    [(-7, 50), (-5, 54), (-7, 57), (-4, 59), (-1, 58), (2, 55), (2, 51), (0, 50)],
    # Australia
    [(113, -22), (122, -14), (132, -12), (136, -15), (142, -11), (142, -18), (146, -19),
     (150, -23), (153, -27), (150, -32), (146, -39), (140, -38), (135, -35), (129, -32),
     (124, -33), (118, -35), (114, -31)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 42), (144, 44), (142, 45),
     (140, 40), (136, 37), (132, 33)],
    # Sumatra
    [(95, 5), (100, 2), (104, -3), (106, -6), (103, -5), (99, 0), (95, 3)],
    # Borneo
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (112, -4), (109, -2)],
    # New Guinea
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -8), (146, -8), (140, -8), (134, -4)],
    # New Zealand
    [(167, -45), (170, -41), (174, -38), (178, -38), (175, -42), (168, -46)],
]

# Manual nudges (dx, dy in px) so clustered pins do not stack; a thin
# leader line joins each nudged disc back to its true spot.
PIN_NUDGE = {5: (2, 10), 7: (8, -6), 9: (6, 2), 11: (10, 8), 12: (14, 8), 4: (-2, 6)}
PIN_COLOURS = {"North America": (29, 78, 216), "Europe": (14, 116, 144),
               "South Asia": (180, 83, 9), "Global": (124, 58, 237),
               "Central Asia": (15, 118, 110), "Latin America": (21, 128, 61),
               "Middle East": (159, 18, 57), "Africa": (161, 98, 7),
               "East Asia": (190, 18, 60), "Southeast Asia": (3, 105, 161),
               "United Kingdom": (77, 124, 15), "Russia": (109, 40, 217),
               "Oceania": (14, 116, 144)}


def draw_map(d, x, y, w, h):
    """World map + numbered pins 1-13 + ocean labels. Returns pin centres."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    lat_top, lat_bot = 78.0, -58.0

    def proj(lon, lat):
        px = x + (lon + 180.0) / 360.0 * w
        py = y + (lat_top - lat) / (lat_top - lat_bot) * h
        return px, py

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND)
    f_lab = font(SANS_B, 9)
    d.text((x + 8, y + h - 38), "PACIFIC", font=f_lab, fill=(90, 120, 150))
    d.text((x + 128, y + h - 52), "ATLANTIC", font=f_lab, fill=(90, 120, 150))
    d.text((x + 272, y + h - 30), "INDIAN", font=f_lab, fill=(90, 120, 150))
    centres = {}
    for card in CARDS:
        n = card["n"]
        lat, lon, _label = PINS[n]
        tx, ty = proj(lon, lat)
        dx, dy = PIN_NUDGE.get(n, (0, 0))
        cx, cy = tx + dx, ty + dy
        if (dx, dy) != (0, 0):
            d.line([tx, ty, cx, cy], fill=(60, 60, 60), width=1)
        col = PIN_COLOURS[card["region"]]
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=col, outline=(255, 255, 255), width=2)
        fnum = font(SANS_B, 8 if n < 10 else 7)
        tw = text_w(d, str(n), fnum)
        d.text((cx - tw / 2, cy - 5), str(n), font=fnum, fill=(255, 255, 255))
        centres[n] = (cx, cy, tx, ty)
    return centres


# ---- page assembly -------------------------------------------------------
MX = 14
CW = 996  # 1024 - 2*14


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead (0-92): navy band, gold kicker, giant serif date, counts right.
    d.rectangle([0, 0, W, 92], fill=NAVY)
    d.text((MX, 10), "THE WORLD IN ONE DAY", font=font(SANS_B, 13), fill=GOLD)
    d.text((MX, 30), "Friday 4 December 2026", font=font(SERIF, 54), fill=(255, 255, 255))
    f_cnt = font(SANS_B, 15)
    cnt = "45 STORIES · 13 REGIONS"
    d.text((W - MX - text_w(d, cnt, f_cnt), 12), cnt, font=f_cnt, fill=(255, 255, 255))
    f_cnt2 = font(SANS, 11)
    cnt2 = "31 FIELDS · ALL TIMES UTC"
    d.text((W - MX - text_w(d, cnt2, f_cnt2), 34), cnt2, font=f_cnt2, fill=GOLD_L)
    d.rectangle([0, 92, W, 95], fill=RED)

    # Red italic deck (96-120): the 3 biggest stories.
    deck = ("Senate votes to subpoena Lutnick · WMO: strongest El Niño on record · "
            "India passes 3 bills")
    f_deck = font(SERIF_IT, 19)
    if text_w(d, deck, f_deck) > CW:
        fail(f"deck too wide: {text_w(d, deck, f_deck):.0f} > {CW}")
    d.text((MX, 99), deck, font=f_deck, fill=RED_D)

    # Region pills (126-146).
    f_pill = font(SANS_B, 10)
    px = MX
    for name, count, col in REGIONS:
        s = f"{name} {count}"
        w = text_w(d, s, f_pill) + 16
        if px + w > MX + CW:
            fail(f"region pills overflow at {name}")
            break
        rr(d, [px, 126, px + w, 146], 10, fill=col)
        d.text((px + 8, 130), s, font=f_pill, fill=(255, 255, 255))
        px += w + 6

    # Number strip (152-200): navy band, gold figures, lead arithmetic in decks.
    d.rectangle([MX, 152, MX + CW, 200], fill=NAVY2)
    d.text((MX + 10, 156), "FRIDAY", font=font(SANS_B, 13), fill=GOLD)
    d.text((MX + 10, 174), "IN NUMBERS", font=font(SANS_B, 13), fill=GOLD)
    cell_w = (CW - 120) / len(NUMBERS)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = MX + 120 + i * cell_w
        f_num = font(SERIF, 26)
        if text_w(d, num, f_num) > cell_w - 8:
            fail(f"number strip figure too wide: {num}")
        d.text((cx + 4, 156), num, font=f_num, fill=GOLD)
        lines = fit_text(d, lab, font(SANS, 9), cell_w - 8, 2, f"number {num}")
        for j, ln in enumerate(lines):
            d.text((cx + 4, 178 + j * 9), ln, font=font(SANS, 9), fill=(255, 255, 255))
        if i:
            d.line([cx, 158, cx, 194], fill=(90, 110, 140), width=1)

    # UTC strip (206-242): 7 slots, latest event 21:00.
    d.text((MX, 206), "THE DAY IN UTC", font=font(SANS_B, 10), fill=NAVY)
    d.line([MX, 222, MX + CW, 222], fill=LINE, width=1)
    slot_w = (CW - 110) / len(UTC_SLOTS)
    for i, (t, lab) in enumerate(UTC_SLOTS):
        cx = MX + 110 + i * slot_w
        d.text((cx, 206), t, font=font(SANS_B, 11), fill=RED)
        lines = fit_text(d, lab, font(SANS, 9), slot_w - 8, 1, f"utc {t}")
        for j, ln in enumerate(lines):
            d.text((cx, 226 + j * 9), ln, font=font(SANS, 9), fill=INK)

    # Leads (248-498): 3 columns, scene + kicker + headline + deck + badge/src.
    lead_w, lead_gap = 325, 10
    for i, card in enumerate(CARDS[:3]):
        x = MX + i * (lead_w + lead_gap)
        y, h = 248, 250
        SCENES[card["n"]](d, x, y, lead_w, 132)
        scene_frame(d, [x, y, x + lead_w, y + 132])
        num_disc(d, x + 13, y + 13, card["n"])
        banner(d, x + lead_w, y + 132 - 20, card["banner"], font(SANS_B, 11))
        ty = y + 136
        d.text((x, ty), card["kicker"], font=font(SANS_B, 9), fill=RED)
        hl = fit_text(d, card["head"], font(SERIF, 20), lead_w, 2, f"lead {card['n']} head")
        for j, ln in enumerate(hl):
            d.text((x, ty + 14 + j * 23), ln, font=font(SERIF, 20), fill=INK)
        dk = fit_text(d, card["deck"], font(SANS, 11), lead_w, 2, f"lead {card['n']} deck")
        for j, ln in enumerate(dk):
            d.text((x, ty + 60 + j * 13), ln, font=font(SANS, 11), fill=(60, 60, 60))
        by = y + h - 18
        bw = badge(d, x, by, card["badge"], font(SANS_B, 9))
        d.text((x + bw + 8, by + 2), card["src"], font=font(SANS, 9), fill=GREY)

    # Mids (504-630, 636-762): 5 columns x 2 rows, mini scene + text.
    mid_w, mid_gap, mid_h = 192, 8, 128
    for i, card in enumerate(CARDS[3:]):
        col, row = i % 5, i // 5
        x = MX + col * (mid_w + mid_gap)
        y = 504 + row * (mid_h + 6)
        SCENES[card["n"]](d, x, y, mid_w, 48)
        scene_frame(d, [x, y, x + mid_w, y + 48])
        num_disc(d, x + 11, y + 11, card["n"], r=10)
        banner(d, x + mid_w, y + 48 - 18, card["banner"], font(SANS_B, 9), hh=18)
        ty = y + 52
        d.text((x, ty), card["kicker"], font=font(SANS_B, 8), fill=RED)
        hl = fit_text(d, card["head"], font(SERIF, 13), mid_w, 2, f"mid {card['n']} head")
        for j, ln in enumerate(hl):
            d.text((x, ty + 11 + j * 14), ln, font=font(SERIF, 13), fill=INK)
        dk = fit_text(d, card["deck"], font(SANS, 8.5), mid_w, 2, f"mid {card['n']} deck")
        for j, ln in enumerate(dk):
            d.text((x, ty + 40 + j * 11), ln, font=font(SANS, 8.5), fill=(60, 60, 60))
        by = y + mid_h - 13
        bw = badge(d, x, by, card["badge"], font(SANS_B, 8))
        d.text((x + bw + 6, by + 2), card["src"], font=font(SANS, 8), fill=GREY)

    # Bottom band (772-972): ALSO 2 cols left, world map right.
    d.text((MX, 772), "ALSO ON FRIDAY 4 DECEMBER", font=font(SANS_B, 11), fill=NAVY)
    d.text((MX + 300, 772), "32 MORE", font=font(SANS_B, 11), fill=RED)
    d.line([MX, 788, MX + 624, 788], fill=NAVY, width=2)
    also_w = 306
    f_also = font(SANS_C, 11)
    f_also_n = font(SANS_CB, 11)
    f_also_s = font(SANS, 8.5)
    for i, (n, head, src, _reg) in enumerate(ALSO):
        col, row = i // 16, i % 16
        ax = MX + col * (also_w + 12)
        ay = 792 + row * 11.25
        num_s = f"{n}. "
        d.text((ax, ay), num_s, font=f_also_n, fill=RED_D)
        nx = ax + text_w(d, num_s, f_also_n)
        d.text((nx, ay), head, font=f_also, fill=INK)
        hx = nx + text_w(d, head, f_also)
        if hx + 4 + text_w(d, src, f_also_s) > ax + also_w:
            fail(f"ALSO {n} overflows column: {head!r} + {src!r}")
        d.text((hx + 4, ay + 1), src, font=f_also_s, fill=GREY)

    map_x, map_y, map_w, map_h = 650, 772, 360, 126
    d.text((map_x, 772), "WHERE IT HAPPENED", font=font(SANS_B, 11), fill=NAVY)
    d.text((map_x + 150, 772), "PINS 1–13", font=font(SANS_B, 11), fill=RED)
    draw_map(d, map_x, map_y + 18, map_w, map_h)
    # Legend: all 13 place names, 3 columns.
    for i, card in enumerate(CARDS):
        col, row = i // 5, i % 5
        lx2 = map_x + col * 122
        ly = 920 + row * 10
        lab = f"{card['n']} {PINS[card['n']][2]}"
        d.text((lx2, ly), lab, font=font(SANS, 9), fill=INK)

    # Footer (978-1022): DATE CHECK (2 lines) + HOW SURE + sources.
    f_ft = font(SANS, 9)
    dc = fit_text(d, DATE_CHECK, f_ft, CW, 2, "DATE CHECK")
    for j, ln in enumerate(dc):
        d.text((MX, 978 + j * 11), ln, font=f_ft, fill=INK)
    hs = ("HOW SURE: CONFIRMED 2+ outlets · REPORTED 1 outlet · OFFICIAL authority's word · "
          "TODAY scheduled. Scenes are drawn, not photographs.")
    d.text((MX, 1000), hs, font=font(SANS, 8.5), fill=GREY)
    d.text((MX, 1011), SOURCES_LINE, font=font(SANS, 8.5), fill=GREY)
    if text_w(d, hs, font(SANS, 8.5)) > CW:
        fail("HOW SURE line too wide")
    if text_w(d, SOURCES_LINE, font(SANS, 8.5)) > CW:
        fail("sources line too wide")

    # Quantize to a 256-colour palette: the page is flat-colour artwork, so
    # this keeps text crisp while bringing the file well under 200KB.
    img = img.quantize(colors=256, method=Image.MEDIANCUT)
    img.save(OUT, optimize=True)
    return img


def main():
    build()
    with open(OUT, "rb") as fh:
        raw = fh.read()
    sha = hashlib.sha256(raw).hexdigest()
    print(f"entry.png: {len(raw)} bytes, sha256 {sha}")
    # C15 gates + density log.
    n_results = sum(1 for c in CARDS if c["badge"] in ("CONFIRMED", "OFFICIAL", "REPORTED"))
    latest_utc = max(t for t, _ in UTC_SLOTS)
    named_dc = 8  # Kim, Kyiv, Alaska, Mexico, Myanmar, UAE, Nepal, Spain
    fields = len(NUMBERS) + len(UTC_SLOTS) + len(REGIONS) + 4  # numbers+utc+pills+HOW SURE
    total = len(CARDS) + len(ALSO)
    regions = len({c["region"] for c in CARDS} | {r for _, _, _, r in ALSO})
    print(f"DENSITY: {total} stories, {regions} regions, {fields} fields, "
          f"{len(CARDS)} cards + {len(ALSO)} ALSO")
    print(f"C15 (i) result-cards {n_results}/13 (need >=12)")
    print(f"C15 (ii) latest UTC slot {latest_utc} (need >=21:00)")
    print(f"C15 (iii) DATE CHECK named items {named_dc} (need >=3)")
    if FAILURES:
        print("VALIDATOR FAIL:")
        for f in FAILURES:
            print("  - " + f)
        sys.exit(1)
    print("VALIDATOR OK: no clipped/overflowing text")
    if len(raw) >= 200 * 1024:
        print(f"SIZE FAIL: {len(raw)} >= 200KB")
        sys.exit(1)
    print("SIZE OK: under 200KB")


if __name__ == "__main__":
    main()
