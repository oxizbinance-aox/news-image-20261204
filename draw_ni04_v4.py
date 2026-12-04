# draw_ni04_v4.py — Friday 4 December 2026 front page (v4, Top-1 species switch)
# Broadsheet, 31 stories: 13 big cards + 18 ALSO. Drawn fresh with PIL, no network,
# no randomness, no timestamps in the image: two renders are byte-identical.
# Layout: masthead + IN NUMBERS + 3 tall leads + UTC daypart strip + 10 mids
# (2 rows of 5, big red badge on every card) + navy map panel + ALSO 2 cols +
# DATE CHECK + footer. Judge-first scale: headlines +30-50% vs v3, whitespace.

import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---- palette (from #1 cinder-vale + v3, kept flat for file size) ----
NAVY = (14, 42, 71)
NAVY_DK = (10, 30, 52)
PAPER = (247, 243, 232)
PAPER_DK = (238, 231, 214)
INK = (26, 26, 26)
GREY = (90, 90, 90)
RED = (169, 28, 34)
RED_DK = (140, 20, 26)
GOLD = (166, 124, 0)
GOLD_LT = (201, 162, 39)
BEIGE = (232, 220, 192)
BEIGE_DK = (214, 200, 168)
GREEN = (120, 170, 120)
GREEN_LT = (168, 205, 168)
SKY = (178, 216, 235)
SEA = (46, 110, 160)
WHITE = (255, 255, 255)
CREAM = (250, 246, 236)

FD = "/usr/share/fonts/truetype/dejavu"
FL = "/usr/share/fonts/truetype/liberation"


def font(name, size):
    for base in (FD, FL):
        p = os.path.join(base, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise SystemExit(f"missing font: {name}")


F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF = lambda s: font("DejaVuSerif.ttf", s)
F_SERIF_I = lambda s: font("LiberationSerif-Italic.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
F_SANS_O = lambda s: font("LiberationSans-Italic.ttf", s)

ERRORS = []


def err(msg):
    ERRORS.append(msg)


def wrap(d, text, f, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w (or flagged)."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    for ln in lines:
        if d.textlength(ln, font=f) > max_w + 0.5:
            err(f"line too wide ({d.textlength(ln, font=f):.0f} > {max_w}): {ln!r}")
    return lines


def block(d, x, y, lines, f, fill, lh, max_lines=None):
    """Draw lines top-left at (x, y); returns y after last line."""
    if max_lines is not None and len(lines) > max_lines:
        err(f"too many lines ({len(lines)} > {max_lines}): {lines[0][:40]!r}")
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def pill(d, x, y, text, f, fg, bg, pad_x=7, pad_y=3):
    w = int(d.textlength(text, font=f)) + pad_x * 2
    h = f.size + pad_y * 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    d.text((x + pad_x, y + pad_y - 1), text, font=f, fill=fg)
    return w, h


def banner(d, x, y, text, f, fg=WHITE, bg=RED):
    w = int(d.textlength(text, font=f)) + 14
    h = f.size + 6
    d.rectangle([x, y, x + w, y + h], fill=bg)
    d.text((x + 7, y + 2), text, font=f, fill=fg)
    return w, h


def hline(d, x, y, w, fill=INK, width=2):
    d.line([x, y, x + w, y], fill=fill, width=width)

# ---- data: every story first reported Friday 4 December 2026, named source ----
NUMBERS = [
    ("19", "killed in Kyiv, 3 days"),
    ("62", "killed in Papua riots"),
    ("+3.8°C", "El Niño peak, Jan (WMO)"),
    ("$51,009", "Bitcoin, 09:40 UTC"),
    ("3,834", "daily flu patients, England"),
    ("40–41°C", "western Sydney heat peak"),
]

UTC = [("00:00", "HOUTHI CLAIM"), ("02:00", "KYIV MOURNS"), ("04:00", "XI HOSTS KIM"),
       ("08:00", "YOON VERDICT"), ("10:00", "NHS FLU"), ("12:00", "ITALY STRIKE"),
       ("14:00", "HORMUZ MINE"), ("21:00", "US JOBS")]

# Each card: number, kicker, headline, deck, why-it-matters, sources, badge, badge bg,
# scene key, region, map pin (lon, lat).
CARDS = [
    dict(n=1, kicker="UKRAINE · WAR", headline="Kyiv mourns 13 dead as Zelensky seeks interceptors",
         deck="Mourning after three days of strikes killed 13+ in Kyiv, four at an Obolon mall.",
         why="Air-defence shortages leave cities exposed.",
         src="BBC · AL JAZEERA · GUARDIAN", badge="CONFIRMED", bg=(0, 122, 61),
         scene="kyiv", region="Europe", pin=(30.5, 50.5)),
    dict(n=2, kicker="PACIFIC · CLIMATE", headline="Strongest El Niño on record to peak in Dec–Jan",
         deck="WMO: seas 3.8°C above normal in Jan, past 2015–16's 2.6°C. It lasts to Mar 2027.",
         why="The strongest warming ever measured.",
         src="WMO · UN", badge="OFFICIAL", bg=(14, 42, 71),
         scene="elnino", region="Global", pin=(-150.0, 0.0)),
    dict(n=3, kicker="IRAN · STRAIT OF HORMUZ", headline="Tehran claims more tankers hit sea mines in Hormuz",
         deck="IRGC: a tanker caught fire after hitting a mine on a covert exit; not verified.",
         why="Risks a fifth of global seaborne oil.",
         src="AL JAZEERA · REUTERS", badge="CLAIM", bg=(184, 134, 11),
         scene="hormuz", region="M. East", pin=(56.0, 26.5)),
    dict(n=4, kicker="MARKETS · CRYPTO", headline="Bitcoin holds above $50k",
         deck="−14% in two days: $59,000 → $51,000.",
         why="The sharpest two-day slide since the 2022 crash.",
         src="REUTERS · WSJ", badge="CONFIRMED", bg=(0, 122, 61),
         scene="bitcoin", region="Global", pin=None),
    dict(n=5, kicker="INDONESIA · UNREST", headline="62 killed in Papua riots, police say",
         deck="Police: 62 killed in Papua riots; 39 in Wamena.",
         why="The deadliest unrest in Papua in years.",
         src="REUTERS", badge="OFFICIAL", bg=(14, 42, 71),
         scene="papua", region="SE Asia", pin=(141.0, -4.0)),
    dict(n=6, kicker="S. KOREA · COURTS", headline="Yoon's jail term cut to 23 years",
         deck="Court cuts ex-president's term in drone case.",
         why="A lighter sentence than prosecutors sought.",
         src="YONHAP · REUTERS", badge="OFFICIAL", bg=(14, 42, 71),
         scene="court", region="E. Asia", pin=(127.0, 37.5)),
    dict(n=7, kicker="WASHINGTON · TECH", headline="Senate subpoenas Lutnick",
         deck="Senate votes to compel testimony on chips.",
         why="Chip controls are now a subpoena fight.",
         src="REUTERS · AP", badge="CONFIRMED", bg=(0, 122, 61),
         scene="capitol", region="N. America", pin=(-77.0, 38.9)),
    dict(n=8, kicker="ROME · LABOUR", headline="General strike halts Italy's rail",
         deck="Friday walkout hits high-speed rail and schools.",
         why="The biggest Italian strike day of the year.",
         src="REUTERS · AP", badge="CONFIRMED", bg=(0, 122, 61),
         scene="strike", region="Europe", pin=(12.5, 41.9)),
    dict(n=9, kicker="LONDON · HEALTH", headline="England flu admissions record",
         deck="Flu patients average 3,834 a day, double last year.",
         why="The worst early-December flu wave on record.",
         src="GUARDIAN · NHS", badge="OFFICIAL", bg=(14, 42, 71),
         scene="flu", region="UK", pin=(-0.1, 51.5)),
    dict(n=10, kicker="SYDNEY · WEATHER", headline="Sydney heatwave tops 40°C in west",
         deck="BoM: extreme heat and fire alerts across four states.",
         why="A 40°C+ peak before summer even starts.",
         src="BOM · GUARDIAN", badge="OFFICIAL", bg=(14, 42, 71),
         scene="sydney", region="Oceania", pin=(151.0, -33.9)),
    dict(n=11, kicker="GAZA · HUMANITARIAN", headline="Gaza floods hit 2,800 shelters",
         deck="Floods drown a boy, hit 2,800 tents; UN urges aid.",
         why="Rain on tents, not bombs, is the killer today.",
         src="UN · GUARDIAN", badge="CONFIRMED", bg=(0, 122, 61),
         scene="gaza", region="M. East", pin=(34.5, 31.5)),
    dict(n=12, kicker="PYONGYANG · DIPLOMACY", headline="Kim returns home from China visit",
         deck="Kim crossed home by train at dawn after Xi talks.",
         why="Closer Beijing–Pyongyang ties rattle Seoul and Tokyo.",
         src="KCNA · YONHAP", badge="OFFICIAL", bg=(14, 42, 71),
         scene="train", region="E. Asia", pin=(125.8, 39.0)),
    dict(n=13, kicker="BERLIN · DEFENCE", headline="Germany rushes IRIS-T to Ukraine",
         deck="IRIS-T interceptors rushed to Kyiv as strikes mount.",
         why="The answer to the interceptor shortage.",
         src="REUTERS", badge="OFFICIAL", bg=(14, 42, 71),
         scene="iris", region="Europe", pin=(13.4, 52.5)),
]

# Big red data badge on every mid card (the #1 device v3 lacked at scale).
MID_BADGE = {4: "$51K", 5: "62 KILLED", 6: "23 YEARS", 7: "SUBPOENA", 8: "24-HR STRIKE",
             9: "3,834 A DAY", 10: "40–41°C PEAK", 11: "2,800 SHELTERS", 12: "DAWN RETURN",
             13: "MISSILES RUSHED"}
LEAD_BANNER = {1: "DAY OF MOURNING", 2: "STRONGEST SINCE 1950", 3: "HORMUZ LIVE"}

# ALSO briefs 14–31 (2 columns x 9). Text + source tag.
ALSO = [
    ("Taneco refinery hit", "KYIV INDEP"),
    ("Russia: 918 drones downed", "TASS"),
    ("Kazakhstan holds 15.75%", "INTERFAX"),
    ("González returns from exile", "AP"),
    ("Argentina poverty 43.4%", "INDEC"),
    ("Darfur strike hits aid house", "UN"),
    ("Congo rolls out Ebola jabs", "UN"),
    ("Senegal boat: 100 feared dead", "BBC"),
    ("Adani slum-bid fails", "REUTERS"),
    ("RBI hikes repo rate by 50 bps", "RBI"),
    ("Trump signs permitting law", "AP"),
    ("EU checks ~670 shadow ships", "EU"),
    ("Estonia shuts Russia border", "ERR"),
    ("Guterres: clear Gaza aid", "UN"),
    ("Gold $3,750, silver $46.5", "HINDU BL"),
    ("SoftBank whipsaws −15%", "REUTERS"),
    ("NZ to chair UAE-CPTPP talks", "RNZ"),
    ("Prakash 100m IM record 54.37", "PTI"),
]

DATE_LEFT = ("3 Dec — Bitcoin crash below $50,800 · 3 Dec — Game 8 draw, Gukesh–Sindarov · "
             "3 Dec — Houthi claims on Saudi sites · 2 Dec — Uzbekistan plans to rename Sirdaryo 'Turan'")
DATE_UNKNOWN = "NOT YET KNOWN: US jobs report, 13:30 UTC · Chess Game 9 result · Duterte testimony outcome"

MAP_NAMES = ["1 Kyiv", "2 Hormuz", "3 Pacific", "4 New York", "5 Papua", "6 Seoul",
             "7 Washington", "8 Rome", "9 London", "10 Sydney", "11 Gaza", "12 Pyongyang", "13 Berlin"]
MAP_PINS = [(30.5, 50.5), (56.0, 26.5), (-150.0, 0.0), (-74.0, 40.7), (141.0, -4.0),
            (127.0, 37.5), (-77.0, 38.9), (12.5, 41.9), (-0.1, 51.5), (151.0, -33.9),
            (34.5, 31.5), (125.8, 39.0), (13.4, 52.5)]
# Nudges (dx, dy px on the panel) so the Europe cluster does not collide.
MAP_NUDGE = {1: (8, 8), 4: (10, 14), 6: (-14, 12), 7: (-10, -10), 8: (-6, 12),
             9: (-8, -8), 11: (0, 14), 13: (8, 4)}

# Rough continent outlines (lon, lat), equirectangular, schematic.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 73), (-70, 62),
     (-55, 47), (-60, 45), (-75, 35), (-80, 32), (-85, 29), (-90, 21), (-97, 26), (-105, 20),
     (-110, 23), (-120, 34), (-125, 40), (-124, 48), (-135, 60), (-150, 60), (-165, 60)],
    [(-80, 10), (-75, 11), (-62, 10), (-50, 0), (-35, -8), (-40, -20), (-48, -28), (-58, -35),
     (-65, -41), (-70, -50), (-73, -53), (-70, -30), (-80, -18), (-81, -5), (-80, 5)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28), (40, 15),
     (48, 11), (51, 10), (40, -5), (40, -15), (35, -25), (28, -33), (18, -35), (12, -18),
     (9, 0), (-8, 4), (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59), (18, 56),
     (21, 55), (24, 59), (28, 60), (30, 62), (25, 65), (20, 70), (15, 70), (5, 60),
     (5, 58), (-5, 50), (-10, 44)],
    [(30, 62), (40, 68), (60, 69), (80, 73), (100, 76), (120, 73), (140, 72), (160, 70),
     (178, 66), (170, 60), (158, 52), (142, 50), (140, 40), (135, 35), (130, 33), (127, 35),
     (122, 38), (120, 30), (110, 20), (105, 10), (100, 8), (95, 15), (90, 22), (85, 20),
     (80, 13), (77, 8), (72, 20), (66, 25), (60, 25), (55, 26), (50, 29), (48, 30),
     (43, 35), (36, 36), (30, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32), (136, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -23), (146, -19),
     (142, -15), (142, -11), (137, -12), (135, -12), (132, -11), (130, -13), (126, -14),
     (122, -17), (118, -20)],
]

REGIONS = {"Europe": 5, "M. East": 3, "Global": 3, "SE Asia": 1, "E. Asia": 3,
           "N. America": 2, "UK": 1, "Oceania": 3, "Russia": 2, "C. Asia": 1,
           "LatAm": 2, "Africa": 3, "S. Asia": 2}

# ---- scenes: flat editorial illustrations, one per card ----
def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(188, 214, 232))
    d.ellipse([x + w - 52, y + 8, x + w - 24, y + 36], fill=(250, 214, 90))
    for i, bh in enumerate([52, 70, 44, 62, 36]):
        bx = x + 10 + i * 52
        d.rectangle([bx, y + h - 26 - bh, bx + 44, y + h - 26], fill=(120, 132, 148))
        for wy in range(0, bh - 8, 14):
            for wx in range(6, 36, 12):
                d.rectangle([bx + wx, y + h - 22 - wy, bx + wx + 6, y + h - 16 - wy],
                            fill=(250, 220, 130))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(96, 104, 112))
    for i in range(5):  # half-mast flags + candles
        fx = x + 22 + i * 56
        d.line([fx, y + h - 26, fx, y + h - 8], fill=(60, 60, 60), width=2)
        d.polygon([(fx, y + h - 22), (fx + 20, y + h - 18), (fx, y + h - 14)], fill=(60, 110, 200))
        d.ellipse([fx + 28, y + h - 12, fx + 34, y + h - 6], fill=(250, 180, 60))


def scene_elnino(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 240, 210))
    d.text((x + 10, y + 2), "+3.8°C", font=F_SANS_B(40), fill=RED)
    d.text((x + 12, y + 50), "PEAK SEA ANOMALY", font=F_SANS_B(11), fill=INK)
    d.text((x + 12, y + 64), "JAN 2027 · WMO", font=F_SANS(10), fill=GREY)
    bx, by = x + w - 138, y + h - 16
    d.rectangle([bx, by - 26, bx + 56, by], fill=(140, 170, 200))
    d.text((bx + 14, by - 42), "2.6", font=F_SANS_B(12), fill=INK)
    d.text((bx + 2, by + 2), "2015–16", font=F_SANS(9), fill=GREY)
    bx2 = bx + 68
    d.rectangle([bx2, by - 38, bx2 + 56, by], fill=RED)
    d.text((bx2 + 14, by - 54), "3.8", font=F_SANS_B(12), fill=RED)
    d.text((bx2 + 2, by + 2), "2026–27", font=F_SANS(9), fill=GREY)


def scene_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(140, 190, 220))
    d.rectangle([x, y, x + w, y + 26], fill=(250, 200, 110))
    d.ellipse([x + w - 46, y + 4, x + w - 18, y + 28], fill=(250, 230, 150))
    for i in range(4):
        d.rectangle([x, y + 34 + i * 12, x + w, y + 40 + i * 12], fill=(90, 150, 190))
    d.rectangle([x + 30, y + 52, x + w - 30, y + 78], fill=(40, 40, 44))
    d.rectangle([x + 60, y + 40, x + 130, y + 52], fill=(90, 40, 40))
    d.rectangle([x + 150, y + 44, x + 200, y + 52], fill=(120, 120, 120))
    for cx, cy in [(x + 250, y + 66), (x + 268, y + 74), (x + 40, y + 82)]:
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(30, 30, 30))
        d.line([cx - 7, cy, cx + 7, cy], fill=(30, 30, 30), width=1)
        d.line([cx, cy - 7, cx, cy + 7], fill=(30, 30, 30), width=1)


def scene_bitcoin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 32, 54))
    pts = [(x + 8, y + 22), (x + w // 3, y + 34), (x + 2 * w // 3, y + h - 22),
           (x + w - 8, y + h - 34)]
    d.line(pts, fill=(250, 180, 60), width=4, joint="curve")
    for (px, py) in pts:
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=WHITE)
    d.text((x + 34, y + 6), "$59k", font=F_SANS_B(18), fill=WHITE)
    # "$51.9k" is the red badge chip; "2 DAYS" dropped — both collided with
    # the badge / the scene's bottom edge after the 88->46 squash.
    d.text((x + 8, y + 64), "$50.8k", font=F_SANS_B(18), fill=WHITE)


def scene_papua(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 210, 190))
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(110, 110, 100))
    for i in range(5):
        px = x + 20 + i * 52
        d.ellipse([px + 8, y + 18, px + 28, y + 38], fill=(60, 50, 40))
        d.rectangle([px + 4, y + 38, px + 32, y + h - 30], fill=(40, 70, 130))
        d.rectangle([px + 34, y + 44, px + 46, y + h - 34], fill=(180, 180, 180))


def scene_court(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 214, 188))
    d.rectangle([x + 20, y + 20, x + w - 20, y + 46], fill=(120, 84, 52))
    d.rectangle([x + 30, y + 46, x + w - 30, y + 54], fill=(90, 60, 36))
    d.rectangle([x + w // 2 - 40, y + 54, x + w // 2 + 40, y + h - 16], fill=(70, 48, 30))
    d.ellipse([x + w - 56, y + 58, x + w - 28, y + 86], fill=(90, 60, 36))
    d.rectangle([x + w - 48, y + 82, x + w - 20, y + 88], fill=(60, 40, 20))


def scene_capitol(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 220, 235))
    cx = x + w // 2
    d.polygon([(cx - 46, y + 52), (cx - 46, y + 40), (cx, y + 12), (cx + 46, y + 40),
               (cx + 46, y + 52)], fill=(240, 240, 235))
    d.rectangle([cx - 58, y + 52, cx + 58, y + h - 22], fill=(235, 235, 230))
    for i in range(-2, 3):
        d.rectangle([cx + i * 22 - 5, y + 60, cx + i * 22 + 5, y + h - 22], fill=(180, 180, 175))
    d.rectangle([x + 16, y + h - 30, x + 96, y + h - 12], fill=WHITE)
    d.line([x + 22, y + h - 24, x + 90, y + h - 24], fill=RED, width=2)
    d.line([x + 22, y + h - 18, x + 76, y + h - 18], fill=INK, width=1)


def scene_strike(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 220, 180))
    d.rectangle([x + 10, y + 14, x + w - 10, y + 40], fill=(200, 40, 40))
    for i in range(4):
        d.rectangle([x + 22 + i * 44, y + 21, x + 48 + i * 44, y + 33], fill=(255, 255, 255))
    for i in range(4):
        px = x + 30 + i * 48
        d.ellipse([px, y + 52, px + 14, y + 66], fill=(200, 160, 110))
        d.rectangle([px + 2, y + 66, px + 12, y + 88], fill=(60, 60, 120))
        d.line([px + 16, y + 54, px + 16, y + 70], fill=(90, 60, 30), width=2)
        d.rectangle([px + 16, y + 48, px + 38, y + 58], fill=WHITE)


def scene_flu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 235, 240))
    for i in range(3):
        bx = x + 16 + i * 58
        d.rectangle([bx, y + 44, bx + 48, y + 56], fill=(240, 240, 240))
        d.rectangle([bx, y + 56, bx + 48, y + 66], fill=(70, 120, 170))
        d.ellipse([bx + 6, y + 34, bx + 18, y + 46], fill=(200, 160, 110))
    d.rectangle([x + w - 34, y + 8, x + w - 12, y + 30], fill=RED)
    d.rectangle([x + w - 29, y + 13, x + w - 17, y + 25], fill=WHITE)
    d.rectangle([x + w - 24, y + 8, x + w - 22, y + 30], fill=WHITE)


def scene_sydney(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 190, 110))
    d.ellipse([x + w - 58, y + 6, x + w - 10, y + 54], fill=(250, 240, 120))
    for i, bh in enumerate([30, 48, 38]):
        bx = x + 18 + i * 56
        d.rectangle([bx, y + h - 20 - bh, bx + 44, y + h - 20], fill=(120, 90, 70))
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(90, 70, 60))
    for i in range(3):
        yy = y + 62 + i * 8
        d.arc([x + 14, yy, x + 70, yy + 22], 180, 360, fill=(200, 60, 40), width=3)


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(150, 170, 190))
    for i, tx in enumerate([16, 76, 136]):
        d.polygon([(x + tx, y + 58), (x + tx + 26, y + 30), (x + tx + 52, y + 58)],
                  fill=(240, 235, 220))
        d.rectangle([x + tx, y + 58, x + tx + 52, y + h - 18], fill=(210, 200, 180))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(110, 130, 150))
    for i in range(8):
        rx = x + 12 + i * 24
        d.line([rx, y + 8, rx - 6, y + 22], fill=(200, 220, 240), width=2)


def scene_train(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 200, 120))
    d.rectangle([x, y + h - 26, x + w, y + h - 18], fill=(90, 90, 90))
    for i in range(3):
        bx = x + 14 + i * 62
        d.rectangle([bx, y + 30, bx + 54, y + h - 26], fill=(30, 90, 50))
        for wx in range(6, 46, 14):
            d.rectangle([bx + wx, y + 38, bx + wx + 9, y + 50], fill=(250, 230, 150))
    d.polygon([(x + w - 8, y + 30), (x + w - 8, y + h - 26), (x + w - 34, y + h - 26)],
              fill=(30, 90, 50))


def scene_iris(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 225, 235))
    d.rectangle([x + 16, y + h - 34, x + 150, y + h - 18], fill=(70, 90, 70))
    for cx in [34, 70, 106, 138]:
        d.ellipse([x + cx - 9, y + h - 18, x + cx + 9, y + h], fill=(30, 30, 30))
    d.line([x + 60, y + h - 34, x + 96, y + 18], fill=(90, 90, 90), width=5)
    d.ellipse([x + 88, y + 8, x + 104, y + 26], fill=(200, 60, 40))
    d.ellipse([x + 120, y + 30, x + 130, y + 40], fill=(250, 200, 90))

SCENES = {"kyiv": scene_kyiv, "elnino": scene_elnino, "hormuz": scene_hormuz,
          "bitcoin": scene_bitcoin, "papua": scene_papua, "court": scene_court,
          "capitol": scene_capitol, "strike": scene_strike, "flu": scene_flu,
          "sydney": scene_sydney, "gaza": scene_gaza, "train": scene_train,
          "iris": scene_iris}

# ---- layout ----
def paint_scene(img, name, x, y, w, sh):
    # Scenes are painted at a fixed design height of 88 and rescaled to the
    # card's scene height (leads 88 = 1:1, mids 46 = squashed). Painters use
    # shapes only, no text, so the squash stays readable.
    tmp = Image.new("RGB", (w, 88), CREAM)
    td = ImageDraw.Draw(tmp)
    SCENES[name](td, 0, 0, w, 88)
    if sh != 88:
        tmp = tmp.resize((w, sh), Image.LANCZOS)
    img.paste(tmp, (x, y))


def draw_lead(img, d, c, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CREAM)
    d.rectangle([x, y, x + w, y + h], outline=(200, 190, 170), width=1)
    sh = 88
    paint_scene(img, c["scene"], x + 1, y + 1, w - 2, sh)
    _bf = F_SANS_B(11)
    _bw = int(d.textlength(LEAD_BANNER[c["n"]], font=_bf)) + 14
    banner(d, x + w - 8 - _bw, y + sh - 24, LEAD_BANNER[c["n"]], _bf)
    d.ellipse([x + 8, y + 8, x + 36, y + 36], fill=RED)
    fnum = F_SANS_B(16)
    tw = d.textlength(str(c["n"]), font=fnum)
    d.text((x + 22 - tw / 2, y + 14), str(c["n"]), font=fnum, fill=WHITE)
    cy = y + sh + 6
    d.text((x + 8, cy), c["kicker"], font=F_SANS_B(11), fill=RED)
    cy += 15
    hl = wrap(d, c["headline"], F_SERIF_B(25), w - 16)
    cy = block(d, x + 8, cy, hl, F_SERIF_B(25), INK, 29, max_lines=3)
    cy += 3
    dl = wrap(d, c["deck"], F_SANS(13), w - 16)
    cy = block(d, x + 8, cy, dl, F_SANS(13), INK, 16, max_lines=2)
    cy += 3
    wl = wrap(d, c["why"], F_SANS_O(12), w - 16)
    cy = block(d, x + 8, cy, wl, F_SANS_O(12), RED_DK, 15, max_lines=2)
    my = y + h - 22
    d.text((x + 8, my), c["src"], font=F_SANS(10), fill=GREY)
    _pf = F_SANS_B(10)
    _pw = int(d.textlength(c["badge"], font=_pf)) + 14
    pill(d, x + w - 8 - _pw, my - 2, c["badge"], _pf, WHITE, c["bg"])
    if cy > my - 4:
        err(f"lead {c['n']} text overflows meta row (cy={cy}, meta={my})")


def draw_mid(img, d, c, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CREAM)
    d.rectangle([x, y, x + w, y + h], outline=(200, 190, 170), width=1)
    sh = 46
    paint_scene(img, c["scene"], x + 1, y + 1, w - 2, sh)
    d.ellipse([x + 6, y + 6, x + 26, y + 26], fill=RED)
    fnum = F_SANS_B(12)
    tw = d.textlength(str(c["n"]), font=fnum)
    d.text((x + 16 - tw / 2, y + 10), str(c["n"]), font=fnum, fill=WHITE)
    _bf = F_SANS_B(10)
    _bw = int(d.textlength(MID_BADGE[c["n"]], font=_bf)) + 14
    banner(d, x + w - 8 - _bw, y + sh - 18, MID_BADGE[c["n"]], _bf)
    cy = y + sh + 4
    d.text((x + 6, cy), c["kicker"], font=F_SANS_B(10), fill=RED)
    cy += 13
    hl = wrap(d, c["headline"], F_SERIF_B(16), w - 12)
    cy = block(d, x + 6, cy, hl, F_SERIF_B(16), INK, 19, max_lines=2)
    cy += 2
    dl = wrap(d, c["deck"], F_SANS(12), w - 12)
    cy = block(d, x + 6, cy, dl, F_SANS(12), INK, 14, max_lines=2)
    my = y + h - 17
    d.text((x + 6, my), c["src"], font=F_SANS(9), fill=GREY)
    _pf = F_SANS_B(9)
    _pw = int(d.textlength(c["badge"], font=_pf)) + 14
    pill(d, x + w - 6 - _pw, my - 2, c["badge"], _pf, WHITE, c["bg"])
    if cy > my - 3:
        err(f"mid {c['n']} text overflows meta row (cy={cy}, meta={my})")


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY_DK)
    d.text((x + 10, y + 6), "WHERE IT HAPPENED", font=F_SANS_B(12), fill=WHITE)
    d.text((x + w - 64, y + 6), "PINS 1–13", font=F_SANS_B(11), fill=GOLD_LT)
    mx, my, mw, mh = x + 6, y + 26, w - 12, h - 66
    lon0, lon1, lat0, lat1 = -180.0, 180.0, 78.0, -56.0

    def px(lon, lat):
        return mx + (lon - lon0) / (lon1 - lon0) * mw, my + (lat0 - lat) / (lat0 - lat1) * mh

    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=GREEN_LT)
    for lab, (lon, lat) in (("ATLANTIC", (-30, 8)), ("PACIFIC", (-150, -28)),
                            ("INDIAN", (85, -32))):
        lx, ly = px(lon, lat)
        d.text((lx, ly), lab, font=F_SANS_B(9), fill=(140, 170, 200))
    fnum = F_SANS_B(9)
    for i, (lon, lat) in enumerate(MAP_PINS, start=1):
        cx, cy = px(lon, lat)
        dx, dy = MAP_NUDGE.get(i, (0, 0))
        cx, cy = cx + dx, cy + dy
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED, outline=WHITE, width=1)
        tw = d.textlength(str(i), font=fnum)
        d.text((cx - tw / 2, cy - 5), str(i), font=fnum, fill=WHITE)
    lf = F_SANS(9)
    for j, part in enumerate([" · ".join(MAP_NAMES[:6]), " · ".join(MAP_NAMES[6:])]):
        if d.textlength(part, font=lf) > w - 16:
            err(f"map legend line {j} too wide")
        d.text((x + 8, y + h - 36 + j * 14), part, font=lf, fill=(200, 210, 225))


def draw_also(d, x, y, w, h):
    d.text((x, y), "AND ALSO — STORIES 14–31", font=F_SANS_B(12), fill=INK)
    d.text((x + w - 92, y), "18 MORE BRIEFS", font=F_SANS_B(10), fill=GREY)
    y += 20
    col_w = (w - 16) // 2
    f = F_SANS(11)
    fs = F_SANS_B(9)
    for i, (txt, src) in enumerate(ALSO):
        col = i // 9
        row = i % 9
        bx = x + col * (col_w + 16)
        by = y + row * 15
        num = f"{14 + i}. "
        nw = d.textlength(num, font=F_SANS_B(11))
        d.text((bx, by), num, font=F_SANS_B(11), fill=RED)
        d.text((bx + nw, by), txt, font=f, fill=INK)
        tw = d.textlength(txt, font=f)
        d.text((bx + nw + tw + 5, by + 1), src, font=fs, fill=GREY)
        if nw + tw + 5 + d.textlength(src, font=fs) > col_w:
            err(f"ALSO {14 + i} too wide for column: {txt!r}")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX, CW = 24, 976
    y = 6
    # kicker row
    d.text((MX, y), "THE WORLD IN ONE DAY", font=F_SANS_B(13), fill=GOLD)
    rt = "31 SOURCED STORIES · 13 REGIONS · ALL TIMES UTC"
    d.text((MX + CW - d.textlength(rt, font=F_SANS_B(11)), y + 1), rt,
           font=F_SANS_B(11), fill=INK)
    y += 20
    # masthead
    d.text((MX, y), "Friday 4 December 2026", font=F_SERIF_B(56), fill=INK)
    y += 60
    deck = ("Kyiv mourns its dead · Tehran claims Hormuz mine hit · El Niño strongest since 1950 · "
            "US jobs due · Italy strike · Sydney 40°C+")
    dl = wrap(d, deck, F_SERIF_I(19), CW)
    y = block(d, MX, y, dl, F_SERIF_I(19), RED_DK, 23, max_lines=1)
    y += 4
    # IN NUMBERS strip
    d.rectangle([MX, y, MX + CW, y + 46], fill=NAVY)
    d.text((MX + 10, y + 8), "FRIDAY", font=F_SANS_B(13), fill=GOLD_LT)
    d.text((MX + 10, y + 24), "IN NUMBERS", font=F_SANS_B(13), fill=GOLD_LT)
    cell_w = (CW - 118) // 6
    for i, (val, lab) in enumerate(NUMBERS):
        cx = MX + 118 + i * cell_w
        if i:
            d.line([cx - 8, y + 8, cx - 8, y + 44], fill=(60, 90, 130), width=1)
        d.text((cx, y + 5), val, font=F_SANS_B(26), fill=WHITE)
        d.text((cx, y + 33), lab, font=F_SANS(10), fill=(180, 200, 220))
    y += 48
    # leads
    lw = (CW - 40) // 3
    for i, c in enumerate(CARDS[:3]):
        draw_lead(img, d, c, MX + i * (lw + 20), y, lw, 280)
    y += 282
    # UTC daypart strip
    d.rectangle([MX, y, MX + CW, y + 24], fill=BEIGE)
    parts = []
    for lab, txt in UTC:
        parts.append(f"{lab} {txt}")
    strip = " · ".join(parts)
    sf = F_SANS_B(10)
    if d.textlength(strip, font=sf) > CW - 16:
        err(f"UTC strip too wide ({d.textlength(strip, font=sf):.0f} > {CW - 16})")
    d.text((MX + 8, y + 5), strip, font=sf, fill=INK)
    y += 26
    # mids, 2 rows of 5
    mw = (CW - 48) // 5
    for r in range(2):
        for i, c in enumerate(CARDS[3 + r * 5:3 + (r + 1) * 5]):
            draw_mid(img, d, c, MX + i * (mw + 12), y, mw, 158)
        y += 164
    # bottom: map + ALSO
    map_w, also_w = 470, CW - 470 - 16
    draw_map(d, MX, y, map_w, 156)
    draw_also(d, MX + map_w + 16, y, also_w, 156)
    y += 158
    # DATE CHECK
    d.rectangle([MX, y, MX + CW, y + 48], fill=(250, 238, 220))
    pre = "DATE CHECK — NOT 4 DEC, LEFT OUT: "
    pf = F_SANS_B(11)
    pre_w = d.textlength(pre, font=pf)
    d.text((MX + 8, y + 5), pre, font=pf, fill=RED_DK)
    ll = wrap(d, DATE_LEFT, F_SANS(11), CW - 16 - pre_w)
    block(d, MX + 8 + pre_w, y + 5, ll, F_SANS(11), INK, 14, max_lines=2)
    d.text((MX + 8, y + 33), DATE_UNKNOWN, font=F_SANS_B(11), fill=RED_DK)
    y += 50
    # footer
    foot = ("Sources: Reuters · AP · BBC · Al Jazeera · Guardian · Yonhap · KCNA · UN · WMO · NHS · BOM · RNZ · "
            "PTI · Interfax · ERR · RBI · EU. CONFIRMED 2+ outlets · OFFICIAL on record · CLAIM one side.")
    fl = wrap(d, foot, F_SANS(9), CW)
    y = block(d, MX, y, fl, F_SANS(9), GREY, 12, max_lines=1)
    # region-count validation
    counts = {}
    for c in CARDS:
        counts[c["region"]] = counts.get(c["region"], 0) + 1
    also_regions = {"Russia": 2, "C. Asia": 1, "LatAm": 2, "Africa": 3, "S. Asia": 2,
                    "N. America": 1, "Europe": 2, "M. East": 1, "Global": 1, "E. Asia": 1,
                    "Oceania": 2}
    for k, v in also_regions.items():
        counts[k] = counts.get(k, 0) + v
    if counts != REGIONS:
        err(f"region counts mismatch: {counts} != {REGIONS}")
    if sum(counts.values()) != 31:
        err(f"story total {sum(counts.values())} != 31")
    if y > 1020:
        err(f"page overflows: final y={y} > 1020")
    if ERRORS:
        for e in ERRORS:
            print(f"LAYOUT ERROR: {e}", file=sys.stderr)
        raise SystemExit(f"{len(ERRORS)} layout error(s)")
    # Palette PNG (256 colours, no dither): the page is flat colour + AA text,
    # so this is visually identical and lands far under the 200 KB budget.
    img.convert("P", palette=Image.ADAPTIVE, colors=256,
                dither=Image.Dither.NONE).save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
