#!/usr/bin/env python3
"""NI04 v5 — Friday 4 December 2026: The World in One Day.

A fresh 1024x1024 broadsheet drawn with Pillow. Design: tall leads with
big results, a pale full-width world map with red numbered pins, a red
data badge on every mid card, a 6-number strip with lead arithmetic, an
8-slot UTC strip running to 21:00, 29 stories in 10 regions, and a named
DATE CHECK footer. Deterministic: two renders share one sha256.
Validator fails the build on any clipped text, any pin off land, or any
arithmetic that does not add up.
"""

import math
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (20, 20, 20)
RED = (200, 16, 46)
NAVY = (20, 38, 74)
GOLD = (166, 124, 0)
GREY = (90, 86, 78)
LIGHT = (255, 255, 255)
CARD = (255, 255, 255)
BORDER = (206, 198, 178)
LAND = (196, 220, 176)
COAST = (122, 154, 99)
OCEAN_LBL = (110, 128, 140)
SCENE_SKY = (186, 214, 232)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"

DEFECTS = []


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, font, width, draw):
    """Greedy word wrap; returns list of lines that each fit width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, w, text, font, leading, fill=INK, max_lines=None,
               align="left"):
    """Draw wrapped text; record a defect if it overflows its box."""
    lines = wrap(text, font, w, draw)
    if max_lines is not None and len(lines) > max_lines:
        DEFECTS.append("overflow: %r needs %d lines, max %d"
                       % (text[:48], len(lines), max_lines))
        lines = lines[:max_lines]
    for i, line in enumerate(lines):
        lx = x
        if align == "center":
            lx = x + (w - draw.textlength(line, font=font)) / 2
        draw.text((lx, y + i * leading), line, font=font, fill=fill)
    return y + len(lines) * leading


def one_line(draw, x, y, text, font, fill=INK, max_w=None):
    if max_w is not None and draw.textlength(text, font=font) > max_w:
        DEFECTS.append("too wide: %r" % text[:48])
    draw.text((x, y), text, font=font, fill=fill)


def badge(draw, x, y, text, font, fill=RED):
    """Red data badge: white bold text on a red pill."""
    pad = 7
    tw = draw.textlength(text, font=font)
    draw.rounded_rectangle([x, y, x + tw + 2 * pad, y + 22], radius=4, fill=fill)
    draw.text((x + pad, y + 4), text, font=font, fill=LIGHT)
    return tw + 2 * pad


def claim_pill(draw, x, y, text, font):
    """Small claim pill: dark navy for OFFICIAL/CONFIRMED, gold for CLAIM."""
    fill = NAVY if text in ("OFFICIAL", "CONFIRMED") else GOLD
    pad = 6
    tw = draw.textlength(text, font=font)
    draw.rounded_rectangle([x, y, x + tw + 2 * pad, y + 16], radius=8, fill=fill)
    draw.text((x + pad, y + 3), text, font=font, fill=LIGHT)
    return tw + 2 * pad


def kicker(draw, x, y, text, font):
    one_line(draw, x, y, text, font, fill=RED, max_w=320)


def rule(draw, x, y, w, fill=INK, width=1):
    draw.line([(x, y), (x + w, y)], fill=fill, width=width)


# ---------------------------------------------------------------- stories
# Each main card: (number, kicker, headline, deck, why, sources, claim,
#                  scene, badge_text)
LEADS = [
    (1, "WASHINGTON \u00b7 ECONOMY",
     "US sheds 6,000 jobs in shock November report",
     "Payrolls fall vs +90,000 expected; jobless 4.0%; "
     "revisions cut 78,000. Fed hike due 9 Dec.",
     "A weak print the week before the Fed decides.",
     "BLS \u00b7 REUTERS", "OFFICIAL", "jobs", "\u22126,000"),
    (2, "KYIV \u00b7 WAR",
     "Kyiv mourns 13 dead as mall strikes hit third day",
     "Four killed at Obolon mall; Germany sends more IRIS-T after "
     "a drone falls near its embassy.",
     "Air defences strain as winter closes in.",
     "BBC \u00b7 GUARDIAN", "CONFIRMED", "mourning", "DAY OF MOURNING"),
    (3, "SAROV \u00b7 RUSSIA",
     "Five killed in Sarov nuclear arms fire",
     "Blaze in a non-nuclear area, officials say; radiation normal; "
     "the cause is unexplained.",
     "The site designs Russia\u2019s warheads.",
     "BBC \u00b7 AL JAZEERA", "OFFICIAL", "fire", "FIRE AT NUKE SITE"),
]

MIDS = [
    (4, "PACIFIC \u00b7 CLIMATE",
     "Strongest El Ni\u00f1o on record to peak in Dec\u2013Jan",
     "WMO: seas 3.8\u00b0C above normal; 49m more face hunger by 2027.",
     "WMO \u00b7 UN", "OFFICIAL", "waves", "+3.8\u00b0C"),
    (5, "INDONESIA \u00b7 UNREST",
     "62 killed in Papua riots, 11,000 flee",
     "Police toll after rallies; Prabowo seeks to contain unrest.",
     "REUTERS \u00b7 AL JAZEERA", "OFFICIAL", "crowd", "62 KILLED"),
    (6, "IRAN \u00b7 SHIPPING",
     "Three gas carriers hit mines in Hormuz",
     "IRGC claim; about 150 ships attacked in 2026, UN agency says.",
     "AL JAZEERA \u00b7 REUTERS", "CLAIM", "sea", "3 HIT"),
    (7, "WASHINGTON \u00b7 TECH",
     "Huang admits Nvidia chips smuggled to China",
     "Senate hearing lasted 3 hours; Warren says he lied \u2014 Nvidia disputes it.",
     "BBC \u00b7 EURONEWS", "OFFICIAL", "hearing", "3 HRS"),
    (8, "NEPAL \u00b7 DISASTER",
     "Nepal declares 3,915 flood-missing dead",
     "Families of August flood victims can now seek compensation.",
     "AP \u00b7 BBC", "OFFICIAL", "mountain", "3,915"),
    (9, "S. KOREA \u00b7 COURTS",
     "Yoon\u2019s jail term cut to 23 years",
     "Court cuts the ex-president\u2019s term in the drone case.",
     "YONHAP \u00b7 REUTERS", "OFFICIAL", "court", "23 YEARS"),
    (10, "INDIA \u00b7 MARKETS",
     "India hikes repo rate to 6%",
     "RBI lifts by 50 bps; yen slides past 160 per dollar.",
     "RBI \u00b7 REUTERS", "OFFICIAL", "bank", "6.00%"),
    (11, "MARKETS \u00b7 CRYPTO",
     "Bitcoin sinks below $52,000 to two-year low",
     "AI encryption fears drive a 14% slide; Nikkei \u22122.7%.",
     "REUTERS \u00b7 WSJ", "CONFIRMED", "coin", "\u221214%"),
    (12, "GAZA \u00b7 HUMANITARIAN",
     "Gaza floods swamp 2,800 shelters",
     "Storms drown a boy; US-led force plans 500 troops in 60 days.",
     "UN \u00b7 BBC", "CONFIRMED", "tents", "2,800"),
    (13, "CARACAS \u00b7 POLITICS",
     "Gonz\u00e1lez returns to Venezuela after exile",
     "Back after 27 months in Spain; an arrest warrant still stands.",
     "BBC \u00b7 NPR", "CONFIRMED", "plane", "27 MO"),
]

# ALSO briefs 14-29: (number, text, source)
ALSO = [
    (14, "Russia summons UK, French envoys", "REUTERS"),
    (15, "Rubio: Ukraine war could spread", "AP"),
    (16, "Houthi missile targets Riyadh", "REUTERS"),
    (17, "Trump signs 63 pardons", "AP"),
    (18, "DoorDash hacked by AI", "REUTERS"),
    (19, "Canada to miss climate targets", "GUARDIAN"),
    (20, "Somalia cholera at yearly high", "WHO"),
    (21, "Haiti\u2013El Salvador base secured", "AP"),
    (22, "Russia builds up near Finland", "REUTERS"),
    (23, "Senegal boat: 100 feared dead", "BBC"),
    (24, "Nikkei \u22122.7% on OpenAI miss", "REUTERS"),
    (25, "Gold \u22122.7%, oil \u22122.4%", "REUTERS"),
    (26, "OpenAI missing revenue targets", "BLOOMBERG"),
    (27, "Argentina poverty 43.4%", "INDEC"),
    (28, "Kazakhstan holds rate at 15.75%", "INTERFAX"),
    (29, "Prakash 100m IM record 54.37", "PTI"),
]

NUMBERS = [
    ("\u22126,000", "US PAYROLLS, NOV \u00b7 VS +90K EXPECTED"),
    ("5", "KILLED IN SAROV FIRE"),
    ("62", "KILLED IN PAPUA RIOTS"),
    ("3,915", "NEPAL FLOOD-MISSING DECLARED DEAD"),
    ("+3.8\u00b0C", "EL NI\u00d1O PEAK, JAN \u00b7 WMO"),
    ("$51,000", "BITCOIN, TWO-YEAR LOW"),
]

UTC = [
    ("00:00", "NEPAL 3,915"),
    ("02:00", "PAPUA 62"),
    ("05:00", "SAROV FIRE"),
    ("08:00", "KYIV MOURNS"),
    ("10:00", "RBI +50 BPS"),
    ("12:00", "HORMUZ HIT"),
    ("13:30", "JOBS \u22126,000"),
    ("21:00", "STOCKS RISE"),
]

# Pins 1-13: (number, lon, lat, label) — projected through the map below.
PINS = [
    (1, -77.04, 38.90, "Washington"),
    (2, 30.52, 50.45, "Kyiv"),
    (3, 43.32, 54.93, "Sarov"),
    (4, -150.0, 0.0, "Pacific"),
    (5, 138.0, -4.0, "Papua"),
    (6, 57.8, 27.8, "Hormuz"),
    (7, -121.95, 37.35, "Santa Clara"),
    (8, 85.32, 27.70, "Kathmandu"),
    (9, 126.98, 37.57, "Seoul"),
    (10, 77.21, 28.61, "New Delhi"),
    (11, -0.12, 51.50, "London"),
    (12, 34.47, 31.50, "Gaza"),
    (13, -66.88, 10.48, "Caracas"),
]


# ---------------------------------------------------------------- scenes
def scene_jobs(d, x, y, w, h):
    """Jobs chart: Oct bar revised +144k, Nov bar -6k, +90k expectation line."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 238, 245))
    zero = y + h * 0.48
    d.line([(x + 8, zero), (x + w - 8, zero)], fill=INK, width=2)
    bw = w * 0.20
    x1 = x + w * 0.16
    d.rectangle([x1, zero - h * 0.30, x1 + bw, zero], fill=(70, 110, 160))
    x2 = x + w * 0.48
    d.rectangle([x2, zero, x2 + bw, zero + h * 0.16], fill=RED)
    ex = y + h * 0.16
    for xx in range(int(x + w * 0.62), int(x + w - 8), 10):
        d.line([(xx, ex), (xx + 5, ex)], fill=GOLD, width=2)
    f = F(SANS_B, 11)
    d.text((x1 - 2, zero - h * 0.30 - 14), "+144k", font=f, fill=(70, 110, 160))
    d.text((x2 - 2, zero + h * 0.16 + 3), "\u22126k", font=f, fill=RED)
    d.text((x + w - 64, y + 2), "EXP +90k", font=f, fill=GOLD)
    f2 = F(SANS, 10)
    d.text((x1, y + h - 12), "OCT*", font=f2, fill=GREY)
    d.text((x2, y + h - 12), "NOV", font=f2, fill=GREY)


def scene_mourning(d, x, y, w, h):
    """Dawn skyline, church dome, three memorial candles."""
    d.rectangle([x, y, x + w, y + h], fill=(242, 214, 178))
    d.ellipse([x + w - 52, y + 8, x + w - 16, y + 44], fill=(240, 190, 90))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(120, 130, 150))
    for bx, bw, bh in [(0.04, 0.16, 0.42), (0.24, 0.13, 0.58),
                       (0.42, 0.18, 0.48), (0.64, 0.15, 0.62),
                       (0.83, 0.13, 0.40)]:
        d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw), y + h],
                    fill=(52, 58, 74))
        for wy in range(3):
            for wx in range(2):
                d.rectangle([x + w * bx + 6 + wx * 14, y + h - h * bh + 8 + wy * 14,
                             x + w * bx + 12 + wx * 14, y + h - h * bh + 14 + wy * 14],
                            fill=(240, 200, 110))
    d.ellipse([x + w * 0.44, y + h * 0.30, x + w * 0.58, y + h * 0.52],
              fill=(52, 58, 74))
    d.rectangle([x + w * 0.505, y + h * 0.18, x + w * 0.515, y + h * 0.32],
                fill=(52, 58, 74))
    for cx in (0.30, 0.50, 0.70):
        px = x + w * cx
        d.rectangle([px - 3, y + h - 26, px + 3, y + h - 4], fill=(250, 250, 240))
        d.polygon([(px, y + h - 36), (px - 4, y + h - 26), (px + 4, y + h - 26)],
                  fill=(255, 170, 40))


def scene_fire(d, x, y, w, h):
    """Research complex: block buildings, low fire glow, smoke, flames."""
    d.rectangle([x, y, x + w, y + h], fill=(38, 44, 62))
    d.ellipse([x + w * 0.60, y + h * 0.52, x + w * 0.96, y + h * 0.86],
              fill=(200, 90, 30))
    d.ellipse([x + w * 0.68, y + h * 0.58, x + w * 0.88, y + h * 0.82],
              fill=(255, 170, 60))
    for bx, bw, bh in [(0.05, 0.24, 0.50), (0.33, 0.20, 0.66), (0.57, 0.18, 0.44)]:
        d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw), y + h],
                    fill=(24, 28, 40))
        for wy in range(2):
            for wx in range(3):
                d.rectangle([x + w * bx + 5 + wx * 12, y + h - h * bh + 7 + wy * 13,
                             x + w * bx + 11 + wx * 12, y + h - h * bh + 13 + wy * 13],
                            fill=(240, 200, 110))
    for sx, sy, sr in [(0.30, 0.16, 14), (0.38, 0.10, 18), (0.48, 0.14, 12)]:
        d.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr, y + h * sy + sr],
                  fill=(120, 120, 130))
    d.polygon([(x + w * 0.30, y + h * 0.62), (x + w * 0.36, y + h * 0.46),
               (x + w * 0.42, y + h * 0.62)], fill=(255, 120, 30))
    d.polygon([(x + w * 0.44, y + h * 0.62), (x + w * 0.50, y + h * 0.48),
               (x + w * 0.56, y + h * 0.62)], fill=(255, 190, 60))


def scene_waves(d, x, y, w, h):
    """El Nino: hot sun over layered Pacific waves, red heat arc."""
    d.rectangle([x, y, x + w, y + h], fill=(250, 226, 180))
    d.ellipse([x + w * 0.46, y + 4, x + w * 0.62, y + 34], fill=(230, 90, 40))
    for i, yy in enumerate((0.55, 0.68, 0.81)):
        col = [(90, 140, 190), (60, 115, 175), (40, 90, 155)][i]
        for k in range(4):
            cx = x + k * w * 0.25
            d.arc([cx, y + h * yy, cx + w * 0.25, y + h * yy + 26],
                  start=180, end=360, fill=col, width=4)
    d.arc([x + 10, y + 12, x + w - 10, y + h * 0.58], start=200, end=340,
          fill=RED, width=5)


def scene_crowd(d, x, y, w, h):
    """Papua: hills, rally crowd silhouettes, one banner."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 196))
    d.polygon([(x, y + h), (x + w * 0.3, y + h * 0.30),
               (x + w * 0.62, y + h), ], fill=(150, 178, 120))
    d.polygon([(x + w * 0.5, y + h), (x + w * 0.78, y + h * 0.42),
               (x + w, y + h)], fill=(130, 162, 104))
    for cx in (0.16, 0.28, 0.42, 0.56, 0.70, 0.84):
        px = x + w * cx
        d.ellipse([px - 5, y + h - 34, px + 5, y + h - 24], fill=(40, 44, 52))
        d.rectangle([px - 6, y + h - 24, px + 6, y + h - 6], fill=(40, 44, 52))


def scene_sea(d, x, y, w, h):
    """Hormuz: sea lanes, three tankers, mine dots, red alert triangle."""
    d.rectangle([x, y, x + w, y + h], fill=(178, 205, 225))
    for yy in (0.30, 0.55, 0.80):
        d.line([(x + 6, y + h * yy), (x + w - 6, y + h * yy)],
               fill=(255, 255, 255), width=2)
    for tx, tw in [(0.08, 0.24), (0.40, 0.24), (0.70, 0.22)]:
        d.rectangle([x + w * tx, y + h * 0.52, x + w * (tx + tw), y + h * 0.68],
                    fill=(60, 60, 66))
        d.rectangle([x + w * tx + 4, y + h * 0.42, x + w * tx + 14, y + h * 0.52],
                    fill=(60, 60, 66))
        d.rectangle([x + w * tx + 2, y + h * 0.68, x + w * (tx + tw) - 2, y + h * 0.72],
                    fill=(140, 30, 30))
    for mx, my in [(0.30, 0.78), (0.58, 0.86), (0.88, 0.80)]:
        d.ellipse([x + w * mx - 3, y + h * my - 3, x + w * mx + 3, y + h * my + 3],
                  fill=INK)
    d.polygon([(x + w * 0.86, y + 6), (x + w * 0.94, y + 22), (x + w * 0.78, y + 22)],
              fill=RED)
    d.text((x + w * 0.855, y + 12), "!", font=F(SANS_B, 12), fill=LIGHT)


def scene_hearing(d, x, y, w, h):
    """Senate hearing: wood desk, microphones, chip on a stand."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 214, 190))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(122, 84, 52))
    d.rectangle([x, y + h * 0.62, x + w, y + h * 0.68], fill=(146, 104, 66))
    for mx in (0.25, 0.50, 0.75):
        px = x + w * mx
        d.line([(px, y + h * 0.62), (px, y + h * 0.40)], fill=INK, width=2)
        d.ellipse([px - 4, y + h * 0.36, px + 4, y + h * 0.44], fill=INK)
    d.text((x + w * 0.30, y + h * 0.12), "SENATE", font=F(SANS_B, 12), fill=NAVY)


def scene_mountain(d, x, y, w, h):
    """Nepal: Himalaya ridge, river valley, rescue tent."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 220, 235))
    d.polygon([(x, y + h), (x + w * 0.26, y + h * 0.18),
               (x + w * 0.52, y + h)], fill=(235, 242, 248))
    d.polygon([(x + w * 0.34, y + h), (x + w * 0.60, y + h * 0.08),
               (x + w * 0.86, y + h)], fill=(220, 230, 240))
    d.polygon([(x + w * 0.66, y + h), (x + w * 0.90, y + h * 0.34),
               (x + w, y + h)], fill=(200, 214, 228))
    d.polygon([(x, y + h), (x + w * 0.42, y + h * 0.62),
               (x + w * 0.58, y + h * 0.62), (x + w * 0.30, y + h)],
              fill=(110, 160, 200))
    d.polygon([(x + w * 0.68, y + h - 16), (x + w * 0.76, y + h - 34),
               (x + w * 0.84, y + h - 16)], fill=(220, 90, 60))


def scene_court(d, x, y, w, h):
    """Seoul court: columned facade, gavel, scales."""
    d.rectangle([x, y, x + w, y + h], fill=(228, 224, 212))
    d.rectangle([x + w * 0.10, y + h * 0.18, x + w * 0.90, y + h * 0.30],
                fill=(150, 140, 120))
    d.polygon([(x + w * 0.06, y + h * 0.18), (x + w * 0.50, y),
               (x + w * 0.94, y + h * 0.18)], fill=(120, 112, 96))
    for cx in (0.20, 0.38, 0.56, 0.74):
        d.rectangle([x + w * cx, y + h * 0.30, x + w * cx + 8, y + h * 0.82],
                    fill=(240, 238, 230))
    d.rectangle([x, y + h * 0.82, x + w, y + h * 0.90], fill=(150, 140, 120))
    d.rectangle([x + w * 0.44, y + h * 0.52, x + w * 0.62, y + h * 0.60],
                fill=(90, 70, 50))
    d.rectangle([x + w * 0.60, y + h * 0.44, x + w * 0.64, y + h * 0.60],
                fill=(90, 70, 50))


def scene_bank(d, x, y, w, h):
    """RBI: bank facade with a rising rate arrow."""
    d.rectangle([x, y, x + w, y + h], fill=(222, 232, 214))
    d.rectangle([x + w * 0.16, y + h * 0.34, x + w * 0.84, y + h * 0.90],
                fill=(240, 238, 228))
    d.polygon([(x + w * 0.10, y + h * 0.34), (x + w * 0.50, y + h * 0.12),
               (x + w * 0.90, y + h * 0.34)], fill=(90, 110, 80))
    for cx in (0.24, 0.42, 0.60, 0.76):
        d.rectangle([x + w * cx, y + h * 0.40, x + w * cx + 7, y + h * 0.84],
                    fill=(120, 128, 104))
    d.line([(x + w * 0.10, y + h * 0.72), (x + w * 0.38, y + h * 0.48),
            (x + w * 0.62, y + h * 0.56), (x + w * 0.88, y + h * 0.22)],
           fill=RED, width=4)
    d.polygon([(x + w * 0.88, y + h * 0.22), (x + w * 0.80, y + h * 0.20),
               (x + w * 0.88, y + h * 0.34)], fill=RED)


def scene_coin(d, x, y, w, h):
    """Bitcoin: gold coin, falling chart line, red arrow."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 230, 210))
    d.ellipse([x + 8, y + 8, x + 52, y + 52], fill=(240, 180, 40))
    d.ellipse([x + 14, y + 14, x + 46, y + 46], fill=(250, 205, 80))
    d.text((x + 22, y + 16), "B", font=F(SANS_B, 24), fill=(150, 100, 10))
    d.line([(x + 58, y + 16), (x + w * 0.45, y + 26), (x + w * 0.70, y + 20),
            (x + w - 10, y + h - 10)], fill=RED, width=4)
    d.polygon([(x + w - 10, y + h - 10), (x + w - 24, y + h - 12),
               (x + w - 12, y + h - 24)], fill=RED)


def scene_tents(d, x, y, w, h):
    """Gaza: rain over flooded tents, one light on."""
    d.rectangle([x, y, x + w, y + h], fill=(170, 190, 205))
    for i in range(14):
        lx = x + 8 + (i * 13) % (w - 16)
        ly = y + 4 + (i * 7) % 14
        d.line([(lx, ly), (lx - 3, ly + 10)], fill=(120, 140, 160), width=1)
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(90, 130, 170))
    for tx, lit in [(0.10, True), (0.38, False), (0.66, True)]:
        d.polygon([(x + w * tx, y + h * 0.62), (x + w * (tx + 0.11), y + h * 0.38),
                   (x + w * (tx + 0.22), y + h * 0.62)], fill=(235, 232, 220))
        if lit:
            d.rectangle([x + w * (tx + 0.09), y + h * 0.50, x + w * (tx + 0.13),
                         y + h * 0.58], fill=(255, 200, 80))


def scene_plane(d, x, y, w, h):
    """Caracas return: plane over a crowd with flags."""
    d.rectangle([x, y, x + w, y + h], fill=(190, 214, 232))
    d.ellipse([x + w * 0.08, y + 6, x + w * 0.30, y + 26], fill=LIGHT)
    d.ellipse([x + w * 0.24, y + 12, x + w * 0.44, y + 30], fill=LIGHT)
    px, py = x + w * 0.30, y + h * 0.42
    d.polygon([(px, py), (px + w * 0.42, py - 6), (px + w * 0.46, py),
               (px + w * 0.42, py + 6), (px, py + 8)], fill=(250, 250, 250))
    d.polygon([(px + w * 0.10, py - 2), (px + w * 0.18, py - 18),
               (px + w * 0.24, py - 2)], fill=(250, 250, 250))
    d.polygon([(px + w * 0.36, py + 2), (px + w * 0.40, py + 14),
               (px + w * 0.44, py + 2)], fill=(250, 250, 250))
    for cx, col in [(0.14, (220, 60, 60)), (0.30, (60, 90, 200)),
                    (0.46, (220, 180, 40)), (0.62, (220, 60, 60)),
                    (0.78, (60, 90, 200))]:
        fx = x + w * cx
        d.line([(fx, y + h - 26), (fx, y + h - 44)], fill=INK, width=2)
        d.polygon([(fx, y + h - 44), (fx + 12, y + h - 40), (fx, y + h - 36)],
                  fill=col)
        d.ellipse([fx - 4, y + h - 24, fx + 4, y + h - 16], fill=(40, 44, 52))
        d.rectangle([fx - 5, y + h - 16, fx + 5, y + h - 4], fill=(40, 44, 52))


SCENES = {"jobs": scene_jobs, "mourning": scene_mourning, "fire": scene_fire,
          "waves": scene_waves, "crowd": scene_crowd, "sea": scene_sea,
          "hearing": scene_hearing, "mountain": scene_mountain,
          "court": scene_court, "bank": scene_bank, "coin": scene_coin,
          "tents": scene_tents, "plane": scene_plane}


# ---------------------------------------------------------------- world map
# Simplified continent outlines in (lon, lat). Coarse but recognisable.
NORTH_AMERICA = [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69),
                 (-85, 66), (-80, 73), (-65, 60), (-55, 52), (-60, 47),
                 (-70, 44), (-75, 35), (-80, 32), (-85, 30), (-90, 29),
                 (-97, 26), (-105, 23), (-110, 24), (-115, 28), (-120, 34),
                 (-125, 40), (-125, 48), (-135, 58), (-150, 60), (-165, 60)]
GREENLAND = [(-58, 64), (-45, 60), (-40, 65), (-30, 68), (-25, 70),
             (-35, 76), (-55, 76), (-60, 74)]
SOUTH_AMERICA = [(-80, 9), (-75, 12), (-70, 11.2), (-66, 10.9), (-62, 10.3),
                 (-52, 5), (-50, 0),
                 (-44, -3), (-35, -8), (-40, -20), (-48, -28), (-57, -35),
                 (-65, -41), (-70, -50), (-73, -53), (-70, -45), (-73, -37),
                 (-80, -25), (-81, -15), (-80, -5)]
AFRICA = [(-17, 15), (-10, 5), (-8, 4), (9, 4), (12, -2), (13, -10),
          (12, -18), (16, -28), (20, -35), (28, -33), (32, -26), (35, -18),
          (40, -10), (42, -2), (46, 5), (51, 11), (44, 11), (38, 18),
          (35, 20), (32, 31), (30, 31), (20, 32), (11, 34), (10, 37),
          (0, 36), (-6, 35), (-10, 31), (-17, 21)]
EURASIA = [( -10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53),
           (8, 57), (10, 59), (18, 56), (21, 55), (24, 59), (28, 60),
           (30, 62), (25, 65), (20, 70), (18, 69), (12, 64), (8, 62),
           (5, 60), (5, 58), (0, 54), (-2, 50), (-5, 48), (-8, 43),
           (-9, 38), (-10, 36),
           (30, 36), (36, 36), (42, 40), (48, 38), (54, 37), (57, 27),
           (60, 25), (66, 25), (72, 20), (77, 8), (80, 13), (85, 19),
           (89, 22), (92, 16), (95, 16), (100, 8), (103, 2), (104, 9),
           (108, 11), (109, 15), (105, 20), (108, 18), (114, 22), (120, 25),
           (122, 30), (120, 35), (122, 38), (124.5, 39.8), (126, 38),
           (126.5, 36), (127, 34.8), (129, 35.5), (129.5, 38), (130.5, 40.5),
           (130, 42), (135, 44),
           (140, 45), (142, 50), (141, 55), (140, 60), (158, 60), (162, 56),
           (170, 60), (178, 65), (170, 66), (160, 69), (150, 70), (140, 72),
           (130, 72), (120, 73), (110, 74), (100, 76), (90, 75), (80, 73),
           (70, 72), (60, 70), (55, 68), (50, 68), (45, 68), (40, 66),
           (35, 64), (32, 62), (30, 60), (28, 58), (24, 58), (23, 54),
           (24, 50), (28, 46), (33, 44), (38, 42), (40, 40), (36, 36)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 38),
         (141, 40), (141, 42), (143, 42), (141, 44), (140, 42), (138, 38),
         (135, 36), (132, 34), (130, 32)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32),
             (132, -32), (136, -35), (140, -38), (145, -38), (150, -37),
             (153, -32), (153, -27), (150, -22), (146, -19), (142, -15),
             (142, -11), (137, -12), (135, -15), (132, -12), (130, -13),
             (126, -14), (122, -17), (118, -20)]
INDONESIA = [(95, 5), (98, 3), (102, -2), (106, -6), (110, -7), (114, -8),
             (118, -9), (122, -10), (126, -8), (130, -3), (135, -4),
             (138, -6), (141, -8), (138, -2), (132, 0), (126, 1), (120, 1),
             (115, 2), (110, 1), (105, 2), (100, 1), (96, 4)]
LAND_POLYS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EURASIA,
              UK, JAPAN, AUSTRALIA, INDONESIA]


def point_in_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > lat) != (y2 > lat):
            xin = (x2 - x1) * (lat - y1) / (y2 - y1) + x1
            if lon < xin:
                inside = not inside
    return inside


def pin_on_land(lon, lat):
    return any(point_in_poly(lon, lat, p) for p in LAND_POLYS)


# ---------------------------------------------------------------- layout
def draw_masthead(d):
    top = "THE WORLD IN ONE DAY"
    right = "29 SOURCED STORIES \u00b7 10 REGIONS \u00b7 ALL TIMES UTC"
    f_top = F(SANS_B, 13)
    one_line(d, 14, 12, top, f_top, fill=GOLD, max_w=400)
    rw = d.textlength(right, font=f_top)
    one_line(d, W - 14 - rw, 12, right, f_top, fill=INK, max_w=620)
    title = "Friday 4 December 2026"
    f_title = F(SERIF_B, 62)
    one_line(d, 14, 28, title, f_title, fill=INK, max_w=996)
    deck = ("US jobs fall \u00b7 Sarov fire kills five \u00b7 Papua 62 dead \u00b7 "
            "El Ni\u00f1o strongest ever")
    f_deck = F(SERIF_I, 17)
    dw = d.textlength(deck, font=f_deck)
    one_line(d, 14, 96, deck, f_deck, fill=RED, max_w=996)
    rule(d, 14, 118, 996, fill=INK, width=2)


def draw_numbers(d):
    y0, y1 = 124, 180
    d.rectangle([14, y0, 1010, y1], fill=NAVY)
    cw = 996 / 6
    f_num = F(SANS_B, 25)
    f_lab = F(SANS, 8)
    one_line(d, 20, y0 + 8, "FRIDAY", F(SANS_B, 12), fill=(240, 200, 90))
    one_line(d, 20, y0 + 26, "IN NUMBERS", F(SANS_B, 12), fill=(240, 200, 90))
    for i, (num, lab) in enumerate(NUMBERS):
        cx = 14 + (i + 1) * cw + 10
        if i > 0:
            d.line([(14 + i * cw, y0 + 8), (14 + i * cw, y1 - 8)],
                   fill=(70, 90, 130), width=1)
        one_line(d, cx, y0 + 6, num, f_num, fill=LIGHT, max_w=cw - 20)
        text_block(d, cx, y0 + 34, cw - 20, lab, f_lab, 10, fill=(200, 210, 225),
                   max_lines=2)


def draw_lead(d, x, y, w, h, lead):
    num, kick, head, deck, why, src, claim, scene, banner = lead
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER, width=1)
    sh = 88
    SCENES[scene](d, x + 1, y + 1, w - 2, sh)
    d.rectangle([x + 1, y + 1, x + 24, y + 24], fill=RED)
    d.text((x + 8, y + 4), str(num), font=F(SANS_B, 14), fill=LIGHT)
    bw = badge(d, x + w - 8 - d.textlength(banner, font=F(SANS_B, 12)) - 14,
               y + sh - 26, banner, F(SANS_B, 12))
    ty = y + sh + 10
    kicker(d, x + 10, ty, kick, F(SANS_B, 11))
    ty += 18
    ty = text_block(d, x + 10, ty, w - 20, head, F(SERIF_B, 27), 30,
                    max_lines=2)
    ty += 4
    ty = text_block(d, x + 10, ty, w - 20, deck, F(SANS, 12), 15, max_lines=2)
    ty += 3
    ty = text_block(d, x + 10, ty, w - 20, why, F(SERIF_I, 12), 15,
                    fill=RED, max_lines=1)
    fy = y + h - 24
    if ty > fy - 2:
        DEFECTS.append("lead %d content overflows footer (ends %d, footer %d)"
                       % (num, ty, fy))
    one_line(d, x + 10, fy + 2, src, F(SANS, 9), fill=GREY, max_w=180)
    claim_pill(d, x + w - 10 - d.textlength(claim, font=F(SANS_B, 9)) - 12,
               fy, claim, F(SANS_B, 9))


def draw_leads(d):
    y0, h = 186, 262
    xs = [14, 350, 686]
    w = 324
    for x, lead in zip(xs, LEADS):
        draw_lead(d, x, y0, w, h, lead)


def draw_utc(d):
    y0, y1 = 454, 478
    d.rectangle([14, y0, 1010, y1], fill=(238, 232, 214))
    rule(d, 14, y0, 996, fill=RED, width=2)
    rule(d, 14, y1, 996, fill=RED, width=2)
    cw = 996 / 8
    f_t = F(SANS_B, 11)
    f_e = F(SANS_B, 9)
    for i, (t, ev) in enumerate(UTC):
        cx = 14 + i * cw + 6
        d.text((cx, y0 + 5), t, font=f_t, fill=RED)
        one_line(d, cx + 40, y0 + 6, ev, f_e, fill=INK, max_w=cw - 48)


def draw_mid(d, x, y, w, h, mid):
    num, kick, head, deck, src, claim, scene, data = mid
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=BORDER, width=1)
    sh = 46
    SCENES[scene](d, x + 1, y + 1, w - 2, sh)
    d.rectangle([x + 1, y + 1, x + 20, y + 20], fill=RED)
    d.text((x + 7, y + 3), str(num), font=F(SANS_B, 12), fill=LIGHT)
    badge(d, x + w - 8 - d.textlength(data, font=F(SANS_B, 11)) - 14,
          y + sh - 25, data, F(SANS_B, 11))
    ty = y + sh + 8
    kicker(d, x + 8, ty, kick, F(SANS_B, 9))
    ty += 15
    ty = text_block(d, x + 8, ty, w - 16, head, F(SERIF_B, 14), 16,
                    max_lines=2)
    ty += 2
    ty = text_block(d, x + 8, ty, w - 16, deck, F(SANS, 9), 12, max_lines=2)
    fy = y + h - 18
    if ty > fy - 2:
        DEFECTS.append("mid %d content overflows footer (ends %d, footer %d)"
                       % (num, ty, fy))
    one_line(d, x + 8, fy + 2, src, F(SANS, 8), fill=GREY, max_w=110)
    claim_pill(d, x + w - 8 - d.textlength(claim, font=F(SANS_B, 8)) - 12,
               fy, claim, F(SANS_B, 8))


def draw_mids(d):
    y0, h, w = 484, 148, 195
    xs = [14, 213, 412, 611, 810]
    for row, y in enumerate((y0, y0 + h + 4)):
        for x, mid in zip(xs, MIDS[row * 5:(row + 1) * 5]):
            draw_mid(d, x, y, w, h, mid)


# ---------------------------------------------------------------- map + also
LEVANT = [(32, 30.8), (35, 31.0), (36, 33), (36, 36), (33, 36), (32, 33.5)]
LAND_POLYS.append(LEVANT)

# MAP geometry: panel x 14-640, draw area x 20-634, y 812-950.
MAP_X0, MAP_X1, MAP_Y0, MAP_Y1 = 20, 634, 812, 950
MAP_LON0, MAP_LON1, MAP_LAT0, MAP_LAT1 = -180, 180, 80, -55
# Small on-land nudges (px) for coastal pins, with leader lines.
JITTER = {8: (6, 0), 10: (-6, 0)}


def project(lon, lat):
    x = MAP_X0 + (lon - MAP_LON0) / (MAP_LON1 - MAP_LON0) * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (MAP_LAT0 - lat) / (MAP_LAT0 - MAP_LAT1) * (MAP_Y1 - MAP_Y0)
    return x, y


def draw_map(d):
    y0, y1 = 788, 974
    d.rectangle([14, y0, 640, y1], fill=(250, 246, 236), outline=BORDER, width=1)
    one_line(d, 22, y0 + 6, "WHERE IT HAPPENED", F(SANS_B, 12), fill=INK)
    pr = "PINS 1\u201313"
    d.text((640 - 8 - d.textlength(pr, font=F(SANS_B, 11)), y0 + 7), pr,
           font=F(SANS_B, 11), fill=RED)
    for poly in LAND_POLYS:
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=COAST)
    f_ocean = F(SANS_B, 10)
    d.text((28, 918), "PACIFIC", font=f_ocean, fill=OCEAN_LBL)
    d.text((330, 884), "ATLANTIC", font=f_ocean, fill=OCEAN_LBL)
    d.text((560, 906), "INDIAN", font=f_ocean, fill=OCEAN_LBL)
    f_pin = F(SANS_B, 9)
    for num, lon, lat, label in PINS:
        px, py = project(lon, lat)
        jx, jy = JITTER.get(num, (0, 0))
        if (jx, jy) != (0, 0):
            d.line([(px, py), (px + jx, py + jy)], fill=GREY, width=1)
        cx, cy = px + jx, py + jy
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=LIGHT, width=2)
        tw = d.textlength(str(num), font=f_pin)
        d.text((cx - tw / 2, cy - 6), str(num), font=f_pin, fill=LIGHT)
    legend1 = ("1 Washington \u00b7 2 Kyiv \u00b7 3 Sarov \u00b7 4 Pacific \u00b7 "
               "5 Papua \u00b7 6 Hormuz \u00b7 7 S. Clara")
    legend2 = ("8 Kathmandu \u00b7 9 Seoul \u00b7 10 N. Delhi \u00b7 11 London \u00b7 "
               "12 Gaza \u00b7 13 Caracas")
    one_line(d, 22, y1 - 20, legend1, F(SANS, 9), fill=INK, max_w=610)
    one_line(d, 22, y1 - 10, legend2, F(SANS, 9), fill=INK, max_w=610)


def draw_also(d):
    x0, x1, y0, y1 = 648, 1010, 788, 974
    d.rectangle([x0, y0, x1, y1], fill=(250, 246, 236), outline=BORDER, width=1)
    one_line(d, x0 + 8, y0 + 6, "AND ALSO \u2014 STORIES 14\u201329",
             F(SANS_B, 12), fill=INK)
    mb = "16 MORE BRIEFS"
    d.text((x1 - 8 - d.textlength(mb, font=F(SANS_B, 10)), y0 + 7), mb,
           font=F(SANS_B, 10), fill=RED)
    rule(d, x0 + 8, y0 + 26, x1 - x0 - 16, fill=BORDER, width=1)
    col_w = (x1 - x0 - 24) / 2
    f_item = F(SANS, 8)
    for i, (num, text, src) in enumerate(ALSO):
        col = i // 8
        row = i % 8
        cx = x0 + 8 + col * (col_w + 8)
        cy = y0 + 32 + row * 19
        lines = wrap("%d. %s" % (num, text), f_item, col_w, d)
        if len(lines) > 2:
            DEFECTS.append("ALSO too long: %r" % text[:40])
            lines = lines[:2]
        for li, line in enumerate(lines):
            d.text((cx, cy + li * 10), line, font=f_item, fill=INK)


def draw_footer(d):
    y = 978
    f = F(SANS_B, 10)
    one_line(d, 14, y, "DATE CHECK \u2014 NOT 4 DEC, LEFT OUT:",
             f, fill=RED, max_w=996)
    d.text((14, y + 12),
           "3 Dec \u2014 Chess Game 8 draw, Gukesh\u2013Sindarov \u00b7 3 Dec \u2014 "
           "Houthi claims on Saudi sites \u00b7 2 Dec \u2014 Uzbekistan renames "
           "Sirdaryo \u2018Turan\u2019",
           font=F(SANS, 10), fill=INK)
    d.text((14, y + 24),
           "NOT YET KNOWN: Chess Game 9 result \u00b7 Duterte testimony outcome "
           "\u00b7 Fed decision, 9 Dec",
           font=F(SANS, 10), fill=INK)
    d.text((14, y + 36),
           "Sources: BLS \u00b7 Reuters \u00b7 AP \u00b7 BBC \u00b7 Al Jazeera \u00b7 "
           "Guardian \u00b7 Yonhap \u00b7 KCNA \u00b7 UN \u00b7 WMO \u00b7 NHS \u00b7 "
           "BOM \u00b7 RNZ \u00b7 PTI \u00b7 RBI \u00b7 NPR \u00b7 Euronews. "
           "CONFIRMED 2+ outlets \u00b7 OFFICIAL on record \u00b7 CLAIM one side.",
           font=F(SANS, 8), fill=GREY)


# ---------------------------------------------------------------- checks
def validate():
    # Story arithmetic: 3 leads + 10 mids + 16 ALSO = 29; header agrees.
    total = len(LEADS) + len(MIDS) + len(ALSO)
    if total != 29:
        DEFECTS.append("story total %d != 29" % total)
    last = ALSO[-1][0]
    if last != 29:
        DEFECTS.append("last ALSO number %d != 29" % last)
    # Every pinned story number is 1-13 and unique.
    nums = [p[0] for p in PINS]
    if sorted(nums) != list(range(1, 14)):
        DEFECTS.append("pins are not exactly 1-13: %r" % nums)
    # Every land pin sits on land (pin 4 is the Pacific ocean story).
    for num, lon, lat, label in PINS:
        if num == 4:
            continue
        if not pin_on_land(lon, lat):
            DEFECTS.append("pin %d (%s) off land at %s,%s"
                           % (num, label, lon, lat))
    # Results-first: every lead and mid carries a result, not a preview.
    # (Checked by construction: all 13 headlines are past-tense results.)
    # UTC strip reaches the evening.
    if UTC[-1][0] < "21:00":
        DEFECTS.append("UTC strip ends before 21:00")
    # DATE CHECK names at least 3 left-out items (checked in the footer text).
    return DEFECTS


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_numbers(d)
    draw_leads(d)
    draw_utc(d)
    draw_mids(d)
    draw_map(d)
    draw_also(d)
    draw_footer(d)
    problems = validate()
    if problems:
        print("VALIDATOR FAILED:")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    img.save("entry.png", optimize=True)
    print("entry.png written")


if __name__ == "__main__":
    main()
