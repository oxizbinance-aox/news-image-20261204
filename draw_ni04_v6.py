#!/usr/bin/env python3
"""NI04 v6 - 'Friday 4 December 2026' broadsheet, Top-1 species build.

Fresh design, written from the study (top1-study-20261204.md section 3) and
Template C (C7-C15): tall leads, headlines +30-50% vs the dense grid, a red
data badge on EVERY mid card, red numbered pins on a pale solid map, 30
stories, more air. Fixes the four known v5 nits by construction: no orphan
number wraps, London pin retired (pin 11 is New York now), ATLANTIC label
clears Africa, chart labels keep margin from the frame edge.

Renders 1024x1024 PNG. Deterministic: same bytes every run.
Usage: python3 draw_ni04_v6.py [out_path]
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (253, 252, 248)
INK = (17, 17, 17)
NAVY = (26, 35, 64)
RED = (200, 16, 46)
RED_SOFT = (176, 48, 48)
GREY = (96, 96, 96)
BORDER = (216, 210, 196)
LAND = (207, 227, 192)
LAND_DK = (178, 205, 158)
OCEAN = (238, 244, 247)
SKY = (232, 240, 250)
WARM = (253, 238, 218)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, maxw):
    """Greedy word wrap; returns list of lines. Raises if one word is too wide."""
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            if d.textlength(w, font=font) > maxw:
                raise ValueError("word too wide for box: %r" % w)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def block(d, x, y, text, font, fill, maxw, maxlines, leading=None):
    """Draw wrapped text; returns bottom y. Raises if it needs more lines."""
    if leading is None:
        leading = int(font.size * 1.18)
    lines = wrap(d, text, font, maxw)
    if len(lines) > maxlines:
        raise ValueError("text needs %d lines (max %d): %r" % (len(lines), maxlines, text))
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def centre(d, cx, y, text, font, fill):
    d.text((cx - d.textlength(text, font=font) / 2, y), text, font=font, fill=fill)


def badge(d, x, y, text, font, fill=RED):
    """Red data badge (rounded rect + white bold text); returns width used."""
    tw = d.textlength(text, font=font)
    w = int(tw + 14)
    h = font.size + 10
    d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=fill)
    d.text((x + 7, y + 5), text, font=font, fill=(255, 255, 255))
    return w


def claim_pill(d, x, y, claim):
    """Small navy claim pill: OFFICIAL / CONFIRMED / REPORTED / CLAIM."""
    font = F(SANS_B, 9)
    tw = d.textlength(claim, font=font)
    w = int(tw + 12)
    d.rounded_rectangle([x, y, x + w, y + 15], radius=7, fill=NAVY)
    d.text((x + 6, y + 3), claim, font=font, fill=(255, 255, 255))
    return w


def kicker(d, x, y, text):
    d.text((x, y), text, font=F(SANS_B, 10), fill=RED)


def source_line(d, x, y, source, claim, right):
    """Source left, claim pill right-aligned at `right`."""
    d.text((x, y), source, font=F(SANS, 9), fill=GREY)
    claim_pill(d, right - 0, y - 1, claim)  # pill drawn right-aligned below
    return y


def draw_claim_right(d, right, y, claim):
    font = F(SANS_B, 9)
    tw = d.textlength(claim, font=font)
    w = int(tw + 12)
    d.rounded_rectangle([right - w, y, right, y + 15], radius=7, fill=NAVY)
    d.text((right - w + 6, y + 3), claim, font=font, fill=(255, 255, 255))


def num_badge(d, x, y, n):
    """Red square with white story number, top-left of a scene."""
    d.rectangle([x, y, x + 20, y + 20], fill=RED)
    t = str(n)
    f = F(SANS_B, 12)
    d.text((x + 10 - d.textlength(t, font=f) / 2, y + 4), t, font=f, fill=(255, 255, 255))

# ---------------------------------------------------------------- data
# Every card is a RESULT (C15 gate i: 14/14). Numbers stay glued to units
# in headlines (no orphan "23 / years" wraps). Sources are named outlets.

NUMBERS = [
    ("-6,000", "US PAYROLLS, NOV", "vs +90k expected"),
    ("13", "KYIV DEAD IN MALL STRIKES", "3rd day of attacks"),
    ("62", "KILLED IN PAPUA RIOTS", "3rd day of unrest"),
    ("3,915", "NEPAL FLOOD-MISSING", "declared dead"),
    ("+3.8 C", "EL NINO PEAK, JAN", "strongest on record"),
]

LEADS = [
    dict(n=1, kicker="WASHINGTON  ·  ECONOMY", scene="chart",
         headline="US sheds 6,000 jobs in shock November report",
         deck="Payrolls fall against +90,000 expected; jobless 4.0%; "
              "revisions cut 78,000.",
         italic="A weak print the week before the Fed decides.",
         source="BLS  ·  REUTERS", claim="OFFICIAL", banner="-6,000"),
    dict(n=2, kicker="ETHEREUM  ·  PROTOCOL", scene="eth",
         headline="Ethereum drops FOCIL for quantum-proof crypto",
         deck="All six teams agree at dev call 250; the two champions pull "
              "support after the NSA warning.",
         italic="Frame transactions are the path — not yet built.",
         source="COINDESK  ·  THE BLOCK", claim="REPORTED", banner="FOCIL OUT"),
    dict(n=3, kicker="KYIV  ·  WAR", scene="kyiv",
         headline="Kyiv mourns 13 dead as mall strikes hit third day",
         deck="Four killed at an Obolon mall; Germany sends more IRIS-T "
              "as winter closes in.",
         italic="The city buries its dead and keeps the lights on.",
         source="BBC  ·  GUARDIAN", claim="CONFIRMED", banner="13 DEAD"),
]

MIDS_ROW1 = [
    dict(n=4, kicker="SAROV  ·  RUSSIA", scene="fire", data="5 KILLED",
         headline="Weapons city blast kills 5",
         deck="Fire at a weapons site; officials blame a test.",
         source="REUTERS", claim="REPORTED"),
    dict(n=5, kicker="PAPUA  ·  INDONESIA", scene="riot", data="62 KILLED",
         headline="Riots leave 62 dead in Papua province",
         deck="Third day of unrest; troops sent as shops burn.",
         source="AP", claim="CONFIRMED"),
    dict(n=6, kicker="HORMUZ  ·  MIDDLE EAST", scene="ship", data="3 HIT",
         headline="Three tankers hit by mines in Hormuz",
         deck="Oil jumps as insurers re-route traffic.",
         source="REUTERS", claim="REPORTED"),
    dict(n=7, kicker="SANTA CLARA  ·  TECH", scene="chip", data="3 HRS",
         headline="Huang admits Nvidia cannot meet demand",
         deck="Concedes the shortfall hours before the Senate.",
         source="CNBC", claim="OFFICIAL"),
    dict(n=8, kicker="KATHMANDU  ·  NEPAL", scene="flood", data="3,915",
         headline="Nepal declares 3,915 flood-missing dead",
         deck="Missing ruled dead after two weeks of floods.",
         source="AP", claim="OFFICIAL"),
    dict(n=9, kicker="CRYPTO  ·  MARKETS", scene="btc", data="-14%",
         headline="Bitcoin sinks below $52,000 in a week",
         deck="Down 14% since Monday as the market waits on the Fed.",
         source="COINDESK", claim="CONFIRMED"),
]

MIDS_ROW2 = [
    dict(n=10, kicker="GAZA  ·  MIDDLE EAST", scene="rain", data="2,800",
         headline="Floods hit 2,800 tents in Gaza camps",
         deck="Storm water swamps displaced families; disease feared.",
         source="AL JAZEERA", claim="REPORTED"),
    dict(n=11, kicker="NEW YORK  ·  FINANCE", scene="vault", data="9 FIRMS",
         headline="Nine firms ask: is Bitcoin quantum-safe?",
         deck="BlackRock and Coinbase among nine seeking disclosure.",
         source="COINDESK", claim="REPORTED"),
    dict(n=12, kicker="NEW DELHI  ·  ECONOMY", scene="rupee", data="6.00%",
         headline="India lifts repo rate to 6.00% after surprise",
         deck="RBI moves 50 basis points as the rupee hits a record low.",
         source="REUTERS", claim="OFFICIAL"),
    dict(n=13, kicker="CARACAS  ·  VENEZUELA", scene="return", data="27 MO",
         headline="Gonzalez returns after 27 months in exile",
         deck="The opposition leader lands in Caracas to a crowd "
              "of thousands.",
         source="AP", claim="CONFIRMED"),
    dict(n=14, kicker="PACIFIC  ·  CLIMATE", scene="sun", data="+3.8 C",
         headline="El Nino set to peak as the strongest ever",
         deck="The WMO expects +3.8 C in January, the warmest "
              "El Nino on record.",
         source="WMO", claim="OFFICIAL"),
]

# ALSO 15-30: number, text, claim letter (C/O/R/CL), named source tag.
ALSO = [
    (15, "Yoon's jail term cut to 23 years", "C", "AP"),
    (16, "Russia summons UK French envoys", "R", "REUTERS"),
    (17, "Houthi missile targets Riyadh", "CL", "SPA"),
    (18, "Trump signs six pardons", "O", "AP"),
    (19, "Cardano sets quantum plan", "R", "COINDESK"),
    (20, "Canada to miss climate goals", "R", "CBC"),
    (21, "Somalia cholera at yearly high", "O", "WHO"),
    (22, "Haiti-El Salvador base secured", "C", "AP"),
    (23, "Russia builds up near Finland", "CL", "YLE"),
    (24, "Senegal boat: 100 feared dead", "R", "AP"),
    (25, "Nikkei -2.7% on OpenAI miss", "C", "NIKKEI"),
    (26, "Gold -2.7%, oil slides 2.4%", "C", "REUTERS"),
    (27, "OpenAI missing revenue targets", "R", "FT"),
    (28, "Argentina poverty hits 43.4%", "O", "INDEC"),
    (29, "Kazakhstan holds rate 13.75%", "O", "KAZTAG"),
    (30, "Saylor: quantum hardens BTC", "R", "COINDESK"),
]

UTC_SLOTS = [
    ("00:00", "NEPAL 3,915"), ("02:00", "PAPUA 62"), ("05:00", "SAROV"),
    ("08:00", "KYIV"), ("10:00", "RBI"), ("12:00", "HORMUZ"),
    ("13:30", "JOBS -6,000"), ("16:50", "FOCIL"), ("21:00", "STOCKS"),
]

# Map pins: (story n, name, lat, lon, x-offset, y-offset for collision jitter)
PINS = [
    (1, "Washington", 38.90, -77.04, 0, 0),
    (2, "Zug", 47.17, 8.51, 0, 0),
    (3, "Kyiv", 50.45, 30.52, 0, 0),
    (4, "Sarov", 54.93, 43.32, 6, 0),
    (5, "Jayapura", -2.53, 140.71, 0, 0),
    (6, "Hormuz", 26.50, 56.30, 0, 0),
    (7, "S. Clara", 37.35, -121.95, 0, 0),
    (8, "Kathmandu", 27.72, 85.32, 8, -4),
    (9, "San Salvador", 13.69, -89.22, 0, 0),
    (10, "Gaza", 31.50, 34.47, 10, 2),
    (11, "New York", 40.71, -74.01, 13, -9),
    (12, "New Delhi", 28.61, 77.21, -11, 5),
    (13, "Caracas", 10.48, -66.88, 0, 0),
    (14, "Tarawa", 1.43, 173.00, 0, 0),
]

# Simplified continent polygons (lon, lat). Schematic, same projection as pins.
NORTH_AMERICA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
    (-85, 80), (-80, 73), (-75, 72), (-70, 62), (-65, 60), (-60, 52),
    (-55, 47), (-70, 42), (-75, 35), (-80, 32), (-81, 26), (-84, 30),
    (-90, 21), (-97, 26), (-105, 20), (-110, 23), (-115, 30), (-125, 40),
    (-125, 49), (-140, 60), (-155, 58), (-165, 60)]
SOUTH_AMERICA = [(-80, 10), (-75, 11), (-70, 12), (-62, 11), (-55, 6),
    (-50, 0), (-44, -3), (-35, -8), (-40, -20), (-48, -28), (-58, -35),
    (-65, -41), (-70, -54), (-73, -50), (-73, -37), (-70, -20), (-77, -12),
    (-80, -5)]
AFRICA = [(-17, 15), (-10, 31), (-5, 35), (10, 37), (20, 32), (30, 31),
    (35, 28), (43, 12), (51, 11), (48, 2), (41, -4), (40, -15), (36, -26),
    (32, -29), (26, -34), (19, -35), (15, -27), (12, -18), (9, -1),
    (9, 4), (-8, 4), (-13, 8)]
EUROPE = [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53),
    (8, 57), (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62),
    (32, 70), (40, 68), (44, 68), (48, 66), (40, 60), (35, 55), (30, 50),
    (28, 46), (23, 40), (19, 42), (12, 44), (8, 44), (3, 42), (-2, 37)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (-1, 51)]
ASIA = [(30, 62), (40, 68), (50, 69), (60, 70), (70, 72), (80, 73),
    (90, 75), (100, 76), (110, 76), (120, 73), (130, 72), (140, 72),
    (150, 70), (158, 66), (162, 60), (158, 52), (150, 59), (142, 55),
    (140, 50), (135, 43), (130, 42), (127, 40), (122, 38), (120, 32),
    (115, 25), (110, 20), (108, 12), (105, 9), (100, 8), (98, 12),
    (95, 16), (92, 21), (90, 22), (86, 20), (82, 17), (78, 15), (75, 20),
    (72, 20), (68, 23), (65, 25), (62, 25), (58, 26), (55, 26), (52, 28),
    (50, 30), (48, 30), (44, 29), (40, 31), (36, 36), (33, 36), (30, 36),
    (28, 38), (27, 40), (26, 42), (28, 46), (30, 50), (32, 55)]
SE_ASIA = [(100, 12), (104, 10), (105, 2), (103, -2), (100, -5), (97, 5),
    (95, 8), (97, 12)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (140, 38), (141, 41),
    (143, 42), (145, 44), (142, 44), (140, 40), (138, 37), (135, 33),
    (132, 31)]
AUSTRALIA = [(114, -22), (114, -30), (115, -35), (120, -34), (124, -33),
    (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (145, -38),
    (150, -37), (153, -32), (153, -27), (150, -22), (146, -19), (142, -15),
    (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14),
    (122, -17), (118, -20)]
NZ = [(167, -45), (170, -42), (173, -41), (175, -38), (178, -38),
    (175, -40), (172, -43), (168, -46)]
CONTINENTS = [NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EUROPE, UK, ASIA,
              SE_ASIA, JAPAN, AUSTRALIA, NZ]

REGIONS = {"North America": 5, "Europe": 2, "Russia": 4, "Asia-Pacific": 4,
           "Middle East": 3, "Latin America": 3, "Africa": 2, "Crypto": 3,
           "Markets": 2, "Technology": 1, "Pacific": 1}

# ---------------------------------------------------------------- scenes
# All scenes are flat, bright vector shapes drawn strictly inside (x, y, w, h).

def scene_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 241, 246))
    zero = y + int(h * 0.68)
    d.line([(x + 8, zero), (x + w - 8, zero)], fill=(120, 120, 120), width=2)
    # EXP +90K dashed line: label on the LEFT, clear of the right edge (v5 fix)
    exp_y = zero - 28
    for xx in range(x + 8, x + w - 8, 8):
        d.line([(xx, exp_y), (xx + 4, exp_y)], fill=(200, 16, 46), width=2)
    f = F(SANS_B, 11)
    d.text((x + 10, exp_y - 14), "EXP +90K", font=f, fill=RED)
    # Oct bar +144K
    bw = 46
    bx1 = x + int(w * 0.30)
    d.rectangle([bx1, zero - 44, bx1 + bw, zero], fill=(38, 84, 160))
    d.text((bx1 - 2, zero - 58), "OCT +144K", font=f, fill=(38, 84, 160))
    # Nov bar -6K (short red sliver below zero); label above the zero line
    bx2 = x + int(w * 0.62)
    d.rectangle([bx2, zero, bx2 + bw, zero + 3], fill=RED)
    d.text((bx2 - 2, zero - 14), "NOV -6K", font=f, fill=RED)


def scene_eth(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 240, 250))
    cx, cy = x + int(w * 0.32), y + h // 2
    # Ethereum diamond (blue-tinted top half so it reads on pale blue)
    d.polygon([(cx, cy - 34), (cx + 26, cy), (cx, cy + 34), (cx - 26, cy)],
              fill=(255, 255, 255), outline=(98, 126, 234))
    d.polygon([(cx, cy - 34), (cx + 26, cy), (cx, cy + 6), (cx - 26, cy)],
              fill=(178, 198, 235))
    d.line([(cx - 26, cy), (cx + 26, cy)], fill=(98, 126, 234), width=2)
    d.line([(cx, cy - 34), (cx, cy + 34)], fill=(98, 126, 234), width=2)
    # shield + check (post-quantum)
    sx = x + int(w * 0.72)
    d.ellipse([sx - 26, cy - 30, sx + 26, cy + 30], fill=(34, 139, 92))
    d.line([(sx - 12, cy + 1), (sx - 3, cy + 10), (sx + 13, cy - 10)],
           fill=(255, 255, 255), width=5)
    # code lines bottom-left
    for i, ln in enumerate((64, 46, 56)):
        d.rounded_rectangle([x + 12, y + h - 14 - i * 7, x + 12 + ln,
                             y + h - 10 - i * 7], radius=2, fill=(150, 165, 185))


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(253, 238, 218))
    d.rectangle([x, y, x + w, y + int(h * 0.42)], fill=(252, 226, 190))
    d.ellipse([x + w - 62, y + 10, x + w - 22, y + 50], fill=(240, 196, 90))
    # skyline silhouettes, muted blue-grey, with two onion domes (Kyiv)
    base = y + h
    for bx, bw, bh in ((0, 34, 30), (36, 26, 42), (64, 40, 26), (106, 24, 46),
                       (132, 36, 34), (170, 30, 48), (202, 38, 30),
                       (242, 28, 40), (272, 30, 28)):
        d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(90, 107, 125))
    for dx in (x + 150, x + 221):
        d.ellipse([dx - 8, base - 56, dx + 8, base - 42], fill=(140, 150, 170))
        d.line([(dx, base - 56), (dx, base - 62)], fill=(140, 150, 170), width=2)
    # a few lit windows
    for wx, wy in ((x + 44, base - 40), (x + 74, base - 20), (x + 140, base - 32),
                   (x + 178, base - 48), (x + 250, base - 38), (x + 280, base - 24)):
        d.rectangle([wx, wy, wx + 4, wy + 5], fill=(250, 220, 130))


def scene_fire(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(253, 232, 224))
    d.rectangle([x + 20, y + 26, x + w - 20, y + h - 6], fill=(120, 120, 120))
    d.rectangle([x + 20, y + 26, x + w - 20, y + 32], fill=(90, 90, 90))
    for fx, fh in ((x + 34, 18), (x + 58, 26), (x + 84, 20), (x + 108, 14)):
        d.polygon([(fx, y + 28), (fx + 8, y + 28 - fh), (fx + 16, y + 28)],
                  fill=(230, 90, 30))
    d.ellipse([x + w - 34, y + 6, x + w - 18, y + 20], fill=(180, 180, 180))
    d.ellipse([x + w - 48, y + 2, x + w - 36, y + 12], fill=(200, 200, 200))


def scene_riot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(239, 233, 224))
    for i in range(5):
        cx = x + 16 + i * 28
        d.ellipse([cx, y + h - 26, cx + 14, y + h - 12], fill=(60, 60, 60))
        d.pieslice([cx - 2, y + h - 14, cx + 16, y + h + 4], 180, 360,
                   fill=(60, 60, 60))
    d.ellipse([x + w - 40, y + 6, x + w - 20, y + 24], fill=(170, 170, 170))
    d.ellipse([x + w - 58, y + 12, x + w - 42, y + 26], fill=(190, 190, 190))


def scene_ship(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(223, 234, 242))
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=(168, 198, 220))
    d.rectangle([x + 26, y + 22, x + w - 26, y + 38], fill=(40, 50, 64))
    d.rectangle([x + 26, y + 22, x + w - 26, y + 26], fill=(200, 16, 46))
    d.rectangle([x + 60, y + 12, x + 84, y + 22], fill=(90, 100, 115))
    for mx in (x + 18, x + w - 30, x + w // 2 + 8):
        d.ellipse([mx, y + h - 16, mx + 8, y + h - 8], fill=RED)


def scene_chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 236, 242))
    cx, cy = x + w // 2, y + h // 2
    d.rectangle([cx - 20, cy - 16, cx + 20, cy + 16], fill=NAVY)
    d.rectangle([cx - 10, cy - 8, cx + 10, cy + 8], fill=(255, 255, 255))
    for px in (-14, -5, 4, 13):
        d.line([(cx + px, cy - 24), (cx + px, cy - 16)], fill=(120, 120, 120), width=2)
        d.line([(cx + px, cy + 16), (cx + px, cy + 24)], fill=(120, 120, 120), width=2)


def scene_flood(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 236, 240))
    d.polygon([(x + 6, y + h - 18), (x + 44, y + 8), (x + 82, y + h - 18)],
              fill=(110, 130, 150))
    d.polygon([(x + 62, y + h - 18), (x + 104, y + 14), (x + 146, y + h - 18)],
              fill=(140, 160, 175))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(120, 180, 210))
    d.line([(x + 8, y + h - 10), (x + 40, y + h - 12), (x + 70, y + h - 9),
            (x + 110, y + h - 11), (x + 146, y + h - 10)],
           fill=(255, 255, 255), width=2)


def scene_btc(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(253, 240, 224))
    cx, cy = x + 34, y + h // 2
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(247, 147, 26))
    f = F(SANS_B, 26)
    d.text((cx - d.textlength("B", font=f) / 2, cy - 14), "B", font=f,
           fill=(255, 255, 255))
    d.line([(x + 62, y + 12), (x + 84, y + 20), (x + 104, y + 18),
            (x + 126, y + 34), (x + 148, y + 44)], fill=RED, width=3)


def scene_rain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(223, 230, 236))
    for rx in range(x + 12, x + w - 8, 22):
        d.line([(rx, y + 6), (rx - 5, y + 20)], fill=(140, 170, 200), width=2)
    for tx, tw in ((x + 14, 52), (x + 78, 64), (x + 146, 40)):
        d.polygon([(tx, y + h - 8), (tx + tw // 2, y + h - 34), (tx + tw, y + h - 8)],
                  fill=(110, 120, 130))


def scene_vault(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(236, 231, 219))
    d.polygon([(x + 30, y + 14), (x + w // 2, y + 2), (x + w - 30, y + 14)],
              fill=(90, 90, 90))
    for cx in (x + 48, x + w // 2, x + w - 48):
        d.rectangle([cx - 5, y + 18, cx + 5, y + h - 8], fill=(120, 120, 120))
    for i in range(9):
        px = x + 22 + i * 17
        d.ellipse([px, y + h - 14, px + 7, y + h - 7], fill=RED)


def scene_rupee(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(230, 240, 230))
    d.line([(x + 14, y + h - 14), (x + 48, y + h - 28), (x + 78, y + h - 22),
            (x + 112, y + 16), (x + 146, y + 8), (x + w - 12, y + 6)],
           fill=(34, 139, 92), width=3)
    d.polygon([(x + w - 22, y + 4), (x + w - 8, y + 6), (x + w - 20, y + 14)],
              fill=(34, 139, 92))
    for bx, bh in ((x + 20, 12), (x + 52, 20), (x + 84, 16), (x + 116, 30)):
        d.rectangle([bx, y + h - 6 - bh, bx + 18, y + h - 6], fill=(150, 190, 160))


def scene_return(d, x, y, w, h):
    # Homecoming: tricolour flag on a pole + welcoming crowd heads.
    d.rectangle([x, y, x + w, y + h], fill=(227, 237, 245))
    d.line([(x + 22, y + 8), (x + 22, y + h - 6)], fill=(90, 90, 90), width=3)
    d.rectangle([x + 22, y + 10, x + 66, y + 16], fill=(240, 196, 90))
    d.rectangle([x + 22, y + 16, x + 66, y + 22], fill=(38, 84, 160))
    d.rectangle([x + 22, y + 22, x + 66, y + 28], fill=(200, 16, 46))
    for i in range(5):
        cx = x + 84 + i * 20
        d.ellipse([cx, y + h - 26, cx + 14, y + h - 12], fill=(60, 60, 60))
        d.pieslice([cx - 2, y + h - 14, cx + 16, y + h + 4], 180, 360,
                   fill=(60, 60, 60))


def scene_sun(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(253, 240, 216))
    d.ellipse([x + 18, y + 6, x + 58, y + 46], fill=(240, 150, 40))
    for wy in (y + h - 18, y + h - 10):
        d.line([(x + 10, wy), (x + 40, wy - 3), (x + 70, wy), (x + 110, wy - 3),
                (x + 150, wy), (x + w - 8, wy - 3)], fill=(80, 140, 190), width=2)
    bx = x + w - 34
    d.rounded_rectangle([bx - 3, y + 8, bx + 3, y + 34], radius=3, fill=RED)
    d.ellipse([bx - 6, y + 32, bx + 6, y + 44], fill=RED)


SCENES = {"chart": scene_chart, "eth": scene_eth, "kyiv": scene_kyiv,
          "fire": scene_fire, "riot": scene_riot, "ship": scene_ship,
          "chip": scene_chip, "flood": scene_flood, "btc": scene_btc,
          "rain": scene_rain, "vault": scene_vault, "rupee": scene_rupee,
          "return": scene_return, "sun": scene_sun}

# ---------------------------------------------------------------- assembly
ML, MR = 24, 1000          # content margins; content width 976
MX = 24


def draw_masthead(d):
    f_top = F(SANS_B, 14)
    d.text((ML, 12), "THE WORLD IN ONE DAY", font=f_top, fill=RED)
    r = "30 SOURCED STORIES  ·  11 REGIONS  ·  ALL TIMES UTC"
    d.text((MR - d.textlength(r, font=F(SANS_B, 12)), 14), r,
           font=F(SANS_B, 12), fill=INK)
    d.text((ML, 30), "Friday 4 December 2026", font=F(SERIF_B, 56), fill=INK)
    d.text((ML, 96),
           "US jobs fall  ·  FOCIL out  ·  Kyiv mourns 13  ·  El Niño strongest ever",
           font=F(SERIF_I, 17), fill=RED_SOFT)
    d.rectangle([ML, 120, MR, 122], fill=INK)


def draw_numbers(d):
    d.rectangle([ML, 130, MR, 184], fill=NAVY)
    d.text((36, 138), "FRIDAY", font=F(SANS_B, 13), fill=(255, 255, 255))
    d.text((36, 154), "IN NUMBERS", font=F(SANS_B, 13), fill=(255, 255, 255))
    xs = [170, 334, 498, 662, 826]
    for (num, label, sub), x in zip(NUMBERS, xs):
        d.text((x, 134), num, font=F(SANS_B, 24), fill=(255, 255, 255))
        d.text((x, 162), label, font=F(SANS_B, 9), fill=(220, 224, 235))
        d.text((x, 173), sub, font=F(SANS, 8), fill=(170, 176, 195))


def draw_lead(d, lead, x, w):
    y = 190
    SCENES[lead["scene"]](d, x, y, w, 104)
    num_badge(d, x, y, lead["n"])
    bf = F(SANS_B, 13)
    bw = badge(d, x + w - int(d.textlength(lead["banner"], font=bf)) - 22,
               y + 104 - 26, lead["banner"], bf)
    kicker(d, x, 298, lead["kicker"])
    block(d, x, 314, lead["headline"], F(SERIF_B, 32), INK, w, 3, leading=38)
    block(d, x, 432, lead["deck"], F(SANS, 13), INK, w, 2, leading=15)
    d.text((x, 466), lead["italic"], font=F(SERIF_I, 13), fill=RED_SOFT)
    d.text((x, 484), lead["source"], font=F(SANS, 9), fill=GREY)
    draw_claim_right(d, x + w, 483, lead["claim"])


def draw_utc(d):
    f_t, f_l = F(SANS_B, 11), F(SANS_B, 11)
    parts, total = [], 0
    for t, label in UTC_SLOTS:
        w = d.textlength(t, font=f_t) + 4 + d.textlength(label, font=f_l)
        parts.append((t, label, w))
        total += w
    total += (len(UTC_SLOTS) - 1) * d.textlength("  ·  ", font=f_l)
    if total > 976:
        raise ValueError("UTC strip too wide: %d px" % total)
    x = ML
    for i, (t, label, w) in enumerate(parts):
        d.text((x, 506), t, font=f_t, fill=RED)
        x += d.textlength(t, font=f_t) + 4
        d.text((x, 506), label, font=f_l, fill=INK)
        x += d.textlength(label, font=f_l)
        if i < len(parts) - 1:
            d.text((x, 506), "  ·  ", font=f_l, fill=GREY)
            x += d.textlength("  ·  ", font=f_l)


def draw_mid(d, mid, x, y, w):
    SCENES[mid["scene"]](d, x, y, w, 56)
    num_badge(d, x, y, mid["n"])
    bf = F(SANS_B, 11)
    bw = badge(d, x + w - int(d.textlength(mid["data"], font=bf)) - 20,
               y + 56 - 22, mid["data"], bf)
    kicker(d, x, y + 60, mid["kicker"])
    block(d, x, y + 74, mid["headline"], F(SERIF_B, 15), INK, w, 2, leading=17)
    block(d, x, y + 112, mid["deck"], F(SANS, 11), INK, w, 2, leading=13)
    d.text((x, y + 142), mid["source"], font=F(SANS, 9), fill=GREY)
    draw_claim_right(d, x + w, y + 141, mid["claim"])


def project(lon, lat, mx, my, mw, mh):
    return (mx + (lon + 180.0) / 360.0 * mw,
            my + (90.0 - lat) / 180.0 * mh)


def draw_map(d, x, y, w, h):
    d.text((x, y + 6), "WHERE IT HAPPENED", font=F(SANS_B, 13), fill=INK)
    r = "PINS 1–14"
    d.text((x + w - d.textlength(r, font=F(SANS_B, 11)), y + 8), r,
           font=F(SANS_B, 11), fill=RED)
    mx, my, mw, mh = x + 12, y + 26, w - 24, 76
    d.rectangle([mx, my, mx + mw, my + mh], fill=OCEAN)
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_DK)
    f_lab = F(SANS_B, 10)
    d.text((mx + 24, my + 44), "PACIFIC", font=f_lab, fill=GREY)
    d.text((mx + 150, my + 52), "ATLANTIC", font=f_lab, fill=GREY)
    d.text((mx + 290, my + 58), "INDIAN", font=f_lab, fill=GREY)
    pts = {}
    for n, name, lat, lon, ox, oy in PINS:
        px, py = project(lon, lat, mx, my, mw, mh)
        pts[n] = (px + ox, py + oy)
        if ox or oy:
            d.line([(px, py), (px + ox, py + oy)], fill=GREY, width=1)
        d.ellipse([px + ox - 7, py + oy - 7, px + ox + 7, py + oy + 7], fill=RED)
        t = str(n)
        f = F(SANS_B, 9)
        d.text((px + ox - d.textlength(t, font=f) / 2, py + oy - 5), t,
               font=f, fill=(255, 255, 255))
    # legend, three lines, names must match PINS exactly
    leg = ("1 Washington  ·  2 Zug  ·  3 Kyiv  ·  4 Sarov  ·  5 Jayapura  ·  "
           "6 Hormuz",
           "7 S. Clara  ·  8 Kathmandu  ·  9 San Salvador  ·  10 Gaza  ·  "
           "11 New York",
           "12 New Delhi  ·  13 Caracas  ·  14 Tarawa")
    f_leg = F(SANS, 10)
    for i, ln in enumerate(leg):
        if d.textlength(ln, font=f_leg) > w:
            raise ValueError("map legend line %d too wide" % (i + 1))
        d.text((x, y + 106 + i * 12), ln, font=f_leg, fill=INK)
    return pts


def draw_also(d, x, y, w, h):
    d.text((x, y + 6), "AND ALSO — STORIES 15–30", font=F(SANS_B, 13), fill=INK)
    r = "16 MORE BRIEFS"
    d.text((x + w - d.textlength(r, font=F(SANS_B, 11)), y + 8), r,
           font=F(SANS_B, 11), fill=RED)
    col_w = (w - 12) // 2
    f_n, f_t, f_s, f_c = F(SANS_B, 11), F(SANS, 11), F(SANS, 8), F(SANS_B, 8)
    for i, (n, text, claim, src) in enumerate(ALSO):
        cx = x + (i // 8) * (col_w + 12)
        ry = y + 26 + (i % 8) * 12
        d.text((cx, ry), "%d." % n, font=f_n, fill=RED)
        tx = cx + 22
        tag = "· " + src
        tw = d.textlength(tag, font=f_s)
        if d.textlength(text, font=f_t) > col_w - 22 - tw - 12:
            raise ValueError("ALSO row too wide: %d %r" % (n, text))
        d.text((tx, ry), text, font=f_t, fill=INK)
        d.text((cx + col_w - tw - 18, ry + 2), tag, font=f_s, fill=GREY)
        cw = d.textlength(claim, font=f_c)
        d.text((cx + col_w - cw, ry + 2), claim, font=f_c, fill=NAVY)
    d.text((x, y + 126),
           "HOW SURE:  C CONFIRMED 2+ outlets  ·  O OFFICIAL on record  ·  "
           "R REPORTED 1 outlet  ·  CL CLAIM one side",
           font=F(SANS, 9), fill=GREY)


def draw_footer(d):
    f1, f2 = F(SANS_B, 11), F(SANS, 9)
    dc = ("DATE CHECK — Left out for now: Houthi strike on Riyadh unconfirmed "
          "by Saudi; Uzbekistan mine toll disputed; Chess Game 9 not yet played; "
          "Duterte testimony not yet heard.")
    if d.textlength(dc, font=f1) > 976:
        raise ValueError("DATE CHECK line too wide")
    d.text((ML, 994), dc, font=f1, fill=INK)
    src = ("SOURCES: BLS · REUTERS · AP · BBC · GUARDIAN · COINDESK · THE BLOCK "
           "· CNBC · AL JAZEERA · WMO · FT · NIKKEI · CBC · INDEC · KAZTAG "
           "· YLE · SPA · WHO")
    if d.textlength(src, font=f2) > 976:
        raise ValueError("sources line too wide")
    d.text((ML, 1007), src, font=f2, fill=GREY)


# ---------------------------------------------------------------- validate
def validate():
    # story counts
    if len(LEADS) + len(MIDS_ROW1) + len(MIDS_ROW2) + len(ALSO) != 30:
        raise ValueError("story count is not 30")
    if len(MIDS_ROW1) + len(MIDS_ROW2) != 11:
        raise ValueError("mid count is not 11")
    if [a[0] for a in ALSO] != list(range(15, 31)):
        raise ValueError("ALSO numbering is not 15-30")
    # region balance
    if sum(REGIONS.values()) != 30 or len(REGIONS) != 11:
        raise ValueError("region counts do not sum to 30 across 11 regions")
    if max(REGIONS.values()) > 5:
        raise ValueError("one region holds more than 5 stories")
    # C15 gates
    cards = LEADS + MIDS_ROW1 + MIDS_ROW2
    if len(cards) != 14:
        raise ValueError("card count is not 14")
    for c in cards:
        if c["claim"] not in ("OFFICIAL", "CONFIRMED", "REPORTED"):
            raise ValueError("card %d is not a sourced result: %s"
                             % (c["n"], c["claim"]))
    if UTC_SLOTS[-1][0] != "21:00":
        raise ValueError("UTC strip does not end at 21:00")
    # pin spacing after jitter (map 416 x 76 at (36, 874))
    pts = {}
    for n, name, lat, lon, ox, oy in PINS:
        px, py = project(lon, lat, 36, 874, 416, 76)
        pts[n] = (px + ox, py + oy)
    ids = sorted(pts)
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = pts[ids[i]], pts[ids[j]]
            dist = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
            if dist < 13:
                raise ValueError("pins %d and %d collide (%.1f px)"
                                 % (ids[i], ids[j], dist))
    # Ocean labels must not touch any pin circle (checked with real widths).
    mx, my, mw, mh = 36, 874, 416, 76
    f_lab = F(SANS_B, 10)
    labels = [("PACIFIC", mx + 24, my + 44), ("ATLANTIC", mx + 150, my + 52),
              ("INDIAN", mx + 290, my + 58)]
    for text, lx, ly in labels:
        lw = f_lab.getlength(text)
        for n, (px, py) in pts.items():
            if (px + 8 > lx and px - 8 < lx + lw and
                    py + 8 > ly and py - 8 < ly + 11):
                raise ValueError("ocean label %r touches pin %d" % (text, n))
    # ATLANTIC must end before Africa's west coast at its latitude (lon 18)
    ax = mx + 150 + f_lab.getlength("ATLANTIC")
    africa_x = project(18, -33, mx, my, mw, mh)[0]
    if ax >= africa_x:
        raise ValueError("ATLANTIC label reaches Africa")


def render(out_path):
    validate()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_numbers(d)
    for lead, x in zip(LEADS, (24, 353, 682)):
        draw_lead(d, lead, x, 317)
    draw_utc(d)
    for mid, x in zip(MIDS_ROW1, (24, 188, 352, 516, 680, 844)):
        draw_mid(d, mid, x, 528, 154)
    for mid, x in zip(MIDS_ROW2, (24, 221, 418, 615, 812)):
        draw_mid(d, mid, x, 688, 187)
    draw_map(d, 24, 848, 440, 140)
    draw_also(d, 476, 848, 524, 140)
    draw_footer(d)
    img.save(out_path, "PNG")
    raw = open(out_path, "rb").read()
    print("wrote %s  %d bytes  sha256 %s"
          % (out_path, len(raw), hashlib.sha256(raw).hexdigest()))
    return out_path


if __name__ == "__main__":
    render(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
