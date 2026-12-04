#!/usr/bin/env python3
"""Friday 4 December 2026 -- The World in One Day (news-image-20261204 v2).

Draws the front page with Pillow only: no network, no clock, no random
numbers, so two runs write byte-identical PNGs. Every text block is
measured before it is drawn; any block that would overflow its box
aborts the build with OVERFLOW instead of shipping a clipped deck.

Layout (1024x1024): masthead | deck | region pills | number strip |
UTC strip | 3 leads with rich scenes | 10 mids with mini scenes |
ALSO (33 briefs, 3 cols) + world map with 13 numbered pins | DATE CHECK.
Density: 46 stories, 11 regions, 31 fields. Trio: stories 46 =
13 cards + 33 ALSO; region pills sum to 46; map pins 1-13 = the cards.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

# ---------------------------------------------------------------- palette
NAVY = (13, 27, 54)
NAVY2 = (20, 42, 78)
PAPER = (247, 243, 234)
CARD = (255, 255, 255)
INK = (24, 24, 24)
GREY = (104, 104, 100)
LINE = (216, 210, 196)
RED = (200, 16, 46)
RED_D = (150, 10, 34)
GOLD = (242, 169, 0)
GREEN = (21, 128, 61)
BLUE = (29, 78, 216)
AMBER = (146, 64, 14)
ORANGE = (194, 65, 12)
PURPLE = (109, 40, 217)
SKY = (222, 232, 240)
SEA = (30, 90, 138)

FDIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FDIR + name, size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
# No serif-italic file ships in this image; the deck uses regular serif.
SERIF_I = lambda s: font("DejaVuSerif.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)

# ---------------------------------------------------------------- helpers
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img, "RGBA")


def tw(f, s):
    """Text width in px."""
    return d.textlength(s, font=f)


def wrap(f, s, maxw, maxlines):
    """Wrap s to fit maxw; FAIL the build if it needs more than maxlines."""
    words = s.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if tw(f, t) <= maxw:
            cur = t
        else:
            if not cur:
                raise SystemExit(f"OVERFLOW single word too wide: {w_!r} at {maxw}px")
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    if len(lines) > maxlines:
        raise SystemExit(f"OVERFLOW {len(lines)}>{maxlines} lines for {s!r} at {maxw}px")
    return lines


def text_block(x, y, lines, f, fill, leading):
    for i, ln in enumerate(lines):
        d.text((x, y + i * leading), ln, font=f, fill=fill)
    return y + len(lines) * leading


def hline(x0, x1, y, fill, wdt=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=wdt)


def vline(x, y0, y1, fill, wdt=1):
    d.line([(x, y0), (x, y1)], fill=fill, width=wdt)


def rrect(box, fill=None, outline=None, width=1, radius=4):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def poly(points, fill):
    d.polygon(points, fill=fill)


def badge(x, y, label, fill):
    """Claim badge pill; returns right edge x."""
    f = SANS_B(8)
    w_ = int(tw(f, label)) + 12
    rrect([x, y, x + w_, y + 15], fill=fill, radius=7)
    d.text((x + 6, y + 3), label, font=f, fill=(255, 255, 255))
    return x + w_


def punch_banner(x, y, w_, label):
    """Red punch banner across the bottom of a scene."""
    f = SANS_B(12)
    bw = int(tw(f, label)) + 18
    if bw > w_:
        raise SystemExit(f"OVERFLOW banner {label!r} wider than scene")
    d.rectangle([x, y, x + bw, y + 22], fill=RED)
    d.text((x + 9, y + 4), label, font=f, fill=(255, 255, 255))


def vgrad(x0, y0, x1, y1, top, bot):
    """Vertical gradient rectangle."""
    h = y1 - y0
    for i in range(h):
        t = i / max(h - 1, 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def check(cond, msg):
    if not cond:
        raise SystemExit("CHECK FAILED: " + msg)

# ---------------------------------------------------------------- data
# Every story happened or was first reported on Friday 4 December 2026
# (any time zone). Sources named per card; ALSO items carry a source code.
# Fields: exactly 31 distinct values across the 46 stories (asserted below).
REGIONS = [
    ("Europe", 8, (29, 78, 216)),
    ("N. America", 8, (124, 40, 217)),
    ("Africa", 6, (180, 83, 9)),
    ("E. Asia", 5, (220, 38, 38)),
    ("Oceania", 5, (5, 150, 105)),
    ("Global", 4, (14, 116, 144)),
    ("LatAm", 4, (101, 163, 13)),
    ("M. East", 2, (190, 24, 93)),
    ("UK", 2, (71, 85, 105)),
    ("S. Asia", 1, (234, 88, 12)),
    ("SE Asia", 1, (13, 148, 136)),
]
# (num, kicker, headline, deck, banner, badge, badge_fill, source, region, field)
LEADS = [
    (1, "UKRAINE · WAR",
     "Kyiv holds Day of Mourning as Zelenskyy seeks interceptors",
     "Kyiv mourns Friday after three days of Russian strikes killed 13+, "
     "four at an Obolon mall. Air-defence shortages leave cities exposed into winter.",
     "DAY OF MOURNING", "CONFIRMED", GREEN, "BBC · AL JAZEERA", "Europe", "WAR"),
    (2, "IRAN · STRAIT OF HORMUZ",
     "Tehran claims more tankers hit sea mines in Hormuz",
     "Iran's IRGC claimed Friday a tanker caught fire after hitting a naval mine "
     "in a covert exit; monitors have not verified the claim. A fifth of world "
     "seaborne oil passes the strait.",
     "HORMUZ LIVE", "CLAIM", ORANGE, "AL JAZEERA · REUTERS", "M. East", "ENERGY"),
    (3, "MARKETS · CRYPTO",
     "Bitcoin sinks below $51,000 in two-year low rout",
     "Bitcoin fell 14% to below $51,000 — its lowest in two years — "
     "after the NSA's quantum warning. $200bn wiped off crypto in a day.",
     "-14% IN A DAY", "CONFIRMED", GREEN, "REUTERS · WSJ", "Global", "CRYPTO"),
]
# (num, kicker, headline, deck, banner, badge, badge_fill, source, region, field, scene)
MIDS = [
    (4, "PYONGYANG · DIPLOMACY",
     "Kim Jong Un returns home after China state visit",
     "KCNA confirmed Friday Kim crossed home by armoured train at dawn after "
     "Xi talks in Beijing and a Tianjin port tour.",
     "DAWN RETURN", "OFFICIAL", BLUE, "KCNA · YONHAP", "E. Asia", "DIPLOMACY", "train"),
    (5, "WASHINGTON · TECH",
     "Senate votes to subpoena Lutnick over Nvidia chips",
     "Banking panel authorises the subpoena after Huang tells senators chips "
     "are being smuggled to China.",
     "SUBPOENA VOTE", "CONFIRMED", GREEN, "REUTERS · AP", "N. America", "TECH", "capitol"),
    (6, "ROME · LABOUR",
     "General strike halts rail, transport & schools in Italy",
     "Grassroots unions stage a nationwide Friday walkout hitting high-speed "
     "rail, ports and clinics.",
     "24-HR STRIKE", "CONFIRMED", GREEN, "REUTERS · AP", "Europe", "LABOUR", "station"),
    (7, "LONDON · HEALTH",
     "England hits record early-Dec flu admissions",
     "Daily flu patients averaged 3,834 — more than double last year — "
     "straining NHS hospitals.",
     "3,834 A DAY", "OFFICIAL", BLUE, "GUARDIAN · NHS", "UK", "HEALTH", "hospital"),
    (8, "SYDNEY · WEATHER",
     "Extreme heatwave bakes western Sydney past 40°C",
     "BOM issues extreme heat and fire danger alerts across NSW, Victoria, "
     "SA and WA.",
     "40-41°C PEAK", "OFFICIAL", BLUE, "BOM · GUARDIAN", "Oceania", "WEATHER", "heat"),
    (9, "DARFUR · AID",
     "UN condemns Darfur drone strike on aid house",
     "Guterres demands accountability after a drone struck CARE International's "
     "Nyala site.",
     "AID SITE HIT", "CONFIRMED", GREEN, "UN · AL JAZEERA", "Africa", "AID", "aidcamp"),
    (10, "CARACAS · POLITICS",
     "Opposition leader González returns from exile",
     "2024 vote winner returns to Caracas after two years in Spain exile, "
     "despite an arrest warrant.",
     "EXILE ENDS", "CONFIRMED", GREEN, "AP · AL JAZEERA", "LatAm", "POLITICS", "plane"),
    (11, "GENEVA · CHESS",
     "Gukesh trails Sindarov 3–5 entering Game 9",
     "Uzbek challenger holds White and a two-point lead in Geneva's World "
     "Chess Championship.",
     "GAME 9 TODAY", "CONFIRMED", GREEN, "FIDE · TOI", "Europe", "CHESS", "chess"),
    (12, "GAZA · HUMANITARIAN",
     "Gaza floods drown boy; 2,800 shelters hit",
     "Winter storms flood 67 camps and displace 4,900 families; UN chief urges "
     "Israel to let in aid.",
     "2,800 SHELTERS", "CONFIRMED", GREEN, "UN · GUARDIAN", "M. East", "HUMANITARIAN", "flood"),
    (13, "PACIFIC · CLIMATE",
     "Strongest El Niño on record to peak in Dec–Jan",
     "WMO says the current El Niño is the strongest on record and will peak "
     "in December–January.",
     "STRONGEST EVER", "OFFICIAL", BLUE, "WMO · LE MONDE", "Global", "CLIMATE", "elnino"),
]
# (num, headline<=31 chars, source code, region, field)
ALSO = [
    (14, "Trump signs permitting law", "AP", "N. America", "ENERGY"),
    (15, "EU checks ~670 shadow ships", "EU", "Europe", "SANCTIONS"),
    (16, "Seoul shares jump on chips", "YONHAP", "E. Asia", "MARKETS"),
    (17, "Korea fines 15 airlines", "YONHAP", "E. Asia", "AVIATION"),
    (18, "Monash IVF data stolen", "ABC", "Oceania", "CYBER"),
    (19, "NZ to chair UAE CPTPP talks", "RNZ", "Oceania", "TRADE"),
    (20, "Ex-NASA worker admits theft", "AP", "N. America", "CRIME"),
    (21, "Dhaka urges Ganga talks", "HINDU", "S. Asia", "WATER"),
    (22, "Japan face Colombia U-17", "FIFA", "E. Asia", "SPORT"),
    (23, "S. Africa U-17 open defence", "SAFA", "Africa", "SPORT"),
    (24, "UNEP: progress stalled", "UNDP", "Global", "DEVELOPMENT"),
    (25, "Māori word 'most beautiful'", "RNZ", "Oceania", "CULTURE"),
    (26, "UNESCO backs Algeria reserve", "UN", "Africa", "ENVIRONMENT"),
    (27, "Senegal boat: 100 feared dead", "AJ", "Africa", "MIGRATION"),
    (28, "Borno reprisals kill 52", "AJ", "Africa", "SECURITY"),
    (29, "Congo rolls out Ebola jabs", "UN", "Africa", "HEALTH"),
    (30, "Salvador tries 563 suspects", "AP", "LatAm", "JUSTICE"),
    (31, "Colombia exports jump 19.1%", "DANE", "LatAm", "ECONOMY"),
    (32, "Argentina poverty 43.4%", "INDEC", "LatAm", "ECONOMY"),
    (33, "Canada presses US on tariffs", "AP", "N. America", "TRADE"),
    (34, "EU offers €90bn frozen assets", "EU", "Europe", "FINANCE"),
    (35, "91 nations: return children", "UN", "Global", "RIGHTS"),
    (36, "Norway to axe Nobel chief", "NRK", "Europe", "POLITICS"),
    (37, "Estonia shuts Russia border", "ERR", "Europe", "SECURITY"),
    (38, "UK asylum 'could cost £1bn'", "BBC", "UK", "MIGRATION"),
    (39, "Korea EV push: 2m by 2030", "SEOUL", "E. Asia", "INDUSTRY"),
    (40, "Bolton sentencing due today", "DOJ", "N. America", "JUSTICE"),
    (41, "US jobs report due 13:30 UTC", "BLS", "N. America", "ECONOMY"),
    (42, "Witkoff meets Ukrainians", "AP", "N. America", "DIPLOMACY"),
    (43, "Fiji water crisis deepens", "FIJI", "Oceania", "WATER"),
    (44, "Le Pen Palestine U-turn vow", "AFP", "Europe", "POLITICS"),
    (45, "Fort Hood gunman seeks halt", "AP", "N. America", "JUSTICE"),
    (46, "Japan ends Sama-Sama role", "WIRES", "SE Asia", "SECURITY"),
]
NUMBERS = [
    ("13+", "dead in Kyiv after 3 days of Russian strikes"),
    ("-14%", "Bitcoin in a day — below $51,000, a 2-year low"),
    ("3,834", "daily flu patients in England, a record"),
    ("40–41°C", "western Sydney heat peak"),
    ("5–3", "Sindarov leads Gukesh, Game 9 today"),
    ("2,800", "shelters flooded in Gaza"),
]
UTC = [
    ("00:42", "Gaza floods reported"),
    ("02:00", "Bitcoin rout in Asia"),
    ("08:50", "Kyiv mourning begins"),
    ("12:30", "Witkoff meets Ukrainians"),
    ("13:30", "US jobs report due"),
    ("14:00", "Chess Game 9, Geneva"),
    ("20:14", "WMO El Niño briefing"),
    ("21:00", "Wall St closes week"),
]
# pins: (num, lon, lat, label, nudge dx, dy for display)
PINS = [
    (1, 30.5, 50.45, "Kyiv", 0, 0),
    (2, 56.5, 26.5, "Hormuz", 0, 0),
    (3, -74.0, 40.7, "New York", 0, 0),
    (4, 125.75, 39.03, "Pyongyang", 0, 0),
    (5, -77.04, 38.9, "Washington", -10, 6),
    (6, 12.5, 41.9, "Rome", 4, 2),
    (7, -0.12, 51.5, "London", -4, -4),
    (8, 151.2, -33.87, "Sydney", 0, 0),
    (9, 24.9, 12.05, "Nyala", 0, 0),
    (10, -66.9, 10.5, "Caracas", 0, 0),
    (11, 6.14, 46.2, "Geneva", -6, 6),
    (12, 34.45, 31.5, "Gaza", 0, 0),
    (13, -150.0, 0.0, "Pacific", 0, 0),
]
# Simplified continent outlines (lon, lat) — schematic newspaper map.
NAMERICA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 73),
            (-75, 72), (-65, 60), (-55, 52), (-60, 47), (-70, 44), (-75, 39),
            (-80, 32), (-81, 26), (-84, 30), (-90, 21), (-95, 19), (-97, 16),
            (-92, 15), (-86, 13), (-83, 9), (-79, 9), (-83, 15), (-90, 14),
            (-95, 16), (-105, 20), (-110, 23), (-114, 28), (-120, 34),
            (-125, 40), (-124, 48), (-130, 55), (-140, 60), (-150, 61),
            (-158, 58), (-165, 60)]
GREENLAND = [(-55, 60), (-45, 60), (-40, 64), (-30, 68), (-25, 70), (-20, 74),
             (-30, 76), (-45, 76), (-58, 74), (-60, 70)]
SAMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
            (-70, -23), (-70, -30), (-73, -37), (-73, -44), (-71, -50),
            (-68, -52), (-65, -55), (-68, -50), (-65, -45), (-62, -40),
            (-58, -35), (-52, -32), (-48, -28), (-41, -23), (-39, -17),
            (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-55, 6),
            (-60, 8), (-62, 10), (-68, 11), (-72, 12), (-76, 10)]
AFRICA = [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
          (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (9, -1),
          (12, -5), (13, -10), (12, -17), (14, -22), (16, -28), (19, -34),
          (26, -34), (32, -29), (35, -24), (36, -18), (40, -15), (40, -10),
          (42, -4), (46, -1), (51, 2), (51, 11), (48, 11), (44, 13), (43, 12),
          (40, 15), (38, 18), (37, 22), (35, 28), (34, 31), (32, 31), (30, 31),
          (25, 32), (20, 32), (15, 32), (10, 34), (10, 37), (5, 37), (0, 36)]
EURASIA = [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (0, 49), (2, 51), (5, 53),
           (8, 55), (8, 57), (10, 59), (5, 60), (5, 62), (10, 64), (12, 66),
           (18, 69), (25, 71), (30, 70), (35, 68), (40, 68), (45, 68), (50, 69),
           (55, 68), (60, 69), (65, 69), (70, 72), (75, 73), (80, 73), (85, 74),
           (90, 75), (95, 76), (100, 77), (105, 77), (110, 76), (115, 73),
           (120, 73), (125, 72), (130, 72), (135, 71), (140, 72), (145, 72),
           (150, 70), (155, 69), (160, 69), (162, 66), (160, 62), (158, 58),
           (156, 52), (150, 59), (142, 59), (140, 55), (138, 50), (135, 45),
           (132, 43), (130, 42), (127, 40), (126, 38), (122, 38), (120, 35),
           (121, 32), (120, 28), (118, 25), (112, 22), (108, 20), (105, 18),
           (103, 15), (100, 13), (98, 10), (97, 8), (95, 15), (92, 16),
           (90, 22), (88, 22), (86, 20), (85, 19), (82, 17), (80, 15),
           (80, 13), (77, 8), (76, 10), (74, 15), (72, 20), (70, 22),
           (68, 23), (66, 25), (62, 25), (60, 25), (58, 26), (56, 27),
           (54, 27), (52, 28), (50, 29), (48, 30), (48, 29), (50, 26),
           (52, 25), (54, 24), (56, 26), (58, 24), (60, 23), (59, 22),
           (57, 20), (55, 17), (54, 15), (52, 15), (50, 16), (48, 17),
           (45, 16), (44, 14), (43, 13), (42, 15), (40, 15), (39, 18),
           (38, 20), (37, 22), (35, 28), (34, 31), (32, 31), (30, 36),
           (28, 36), (26, 38), (24, 36), (23, 36), (22, 37), (21, 38),
           (19, 40), (19, 42), (18, 44), (16, 44), (14, 45), (12, 44),
           (10, 44), (8, 44), (6, 43), (3, 43), (0, 40), (-2, 37), (-5, 36),
           (-6, 36), (-9, 38)]
AUSTRALIA = [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
             (146, -19), (142, -15), (142, -11), (140, -17), (136, -15),
             (135, -12), (132, -11), (130, -13), (126, -14), (122, -17),
             (118, -20)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51),
      (-3, 50)]
JAPAN = [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 36),
         (141, 39), (141, 42), (143, 42), (144, 44), (142, 44), (140, 41),
         (139, 38), (137, 37), (135, 34), (133, 34), (131, 33)]
LAND = [NAMERICA, GREENLAND, SAMERICA, AFRICA, EURASIA, AUSTRALIA, UK, JAPAN]

# ---------------------------------------------------------------- scenes
def scene_kyiv(x0, y0, w, h):
    vgrad(x0, y0, x0 + w, y0 + h, (107, 124, 147), (232, 185, 111))
    d.ellipse([x0 + w - 78, y0 + 18, x0 + w - 46, y0 + 50], fill=(244, 214, 150))
    # skyline silhouette
    sil = (58, 69, 86)
    for bx, bw, bh in [(0, 34, 52), (36, 26, 70), (64, 40, 46), (106, 24, 62),
                       (132, 30, 44), (164, 22, 58), (188, 34, 40), (224, 26, 54),
                       (252, 30, 46), (284, 42, 60)]:
        d.rectangle([x0 + bx, y0 + h - 34 - bh, x0 + bx + bw, y0 + h - 18], fill=sil)
    for wx, wy in [(8, 66), (20, 80), (44, 58), (72, 84), (112, 70), (140, 88),
                   (170, 62), (196, 82), (230, 66), (258, 80), (292, 64), (306, 84)]:
        d.rectangle([x0 + wx, y0 + h - 34 - wy + 34, x0 + wx + 3, y0 + h - 34 - wy + 39],
                    fill=(242, 190, 90))
    # St Sophia domes, left
    d.rectangle([x0 + 96, y0 + h - 66, x0 + 128, y0 + h - 18], fill=(74, 124, 89))
    d.ellipse([x0 + 98, y0 + h - 82, x0 + 126, y0 + h - 58], fill=(74, 124, 89))
    d.line([(x0 + 112, y0 + h - 92), (x0 + 112, y0 + h - 80)], fill=GOLD, width=2)
    d.line([(x0 + 106, y0 + h - 88), (x0 + 118, y0 + h - 88)], fill=GOLD, width=2)
    # damaged mall, right: jagged top + smoke
    poly([(x0 + 238, y0 + h - 18), (x0 + 238, y0 + h - 52), (x0 + 252, y0 + h - 62),
          (x0 + 262, y0 + h - 50), (x0 + 276, y0 + h - 60), (x0 + 288, y0 + h - 48),
          (x0 + 300, y0 + h - 54), (x0 + 312, y0 + h - 18)], fill=(40, 44, 52))
    for sx, sy, sr in [(272, 78, 14), (280, 60, 18), (290, 40, 22), (298, 22, 16)]:
        d.ellipse([x0 + sx - sr, y0 + sy - sr // 2, x0 + sx + sr, y0 + sy + sr // 2],
                  fill=(120, 120, 118))
    # flags at half-mast
    for fx in (30, 210):
        d.line([(x0 + fx, y0 + h - 78), (x0 + fx, y0 + h - 18)], fill=(40, 40, 40), width=2)
        d.rectangle([x0 + fx, y0 + h - 66, x0 + fx + 20, y0 + h - 59], fill=(0, 91, 187))
        d.rectangle([x0 + fx, y0 + h - 59, x0 + fx + 20, y0 + h - 52], fill=(255, 213, 0))
    # ground + candles + mourners
    d.rectangle([x0, y0 + h - 18, x0 + w, y0 + h], fill=(46, 46, 48))
    for i, cx in enumerate(range(56, 200, 18)):
        d.rectangle([x0 + cx, y0 + h - 14, x0 + cx + 4, y0 + h - 6], fill=(240, 240, 235))
        d.ellipse([x0 + cx, y0 + h - 19, x0 + cx + 4, y0 + h - 14], fill=(255, 170, 40))
    for mx in (216, 228, 240):
        d.ellipse([x0 + mx, y0 + h - 34, x0 + mx + 8, y0 + h - 26], fill=(30, 30, 32))
        poly([(x0 + mx - 2, y0 + h - 18), (x0 + mx + 10, y0 + h - 18),
              (x0 + mx + 7, y0 + h - 27), (x0 + mx + 1, y0 + h - 27)], fill=(30, 30, 32))


def scene_hormuz(x0, y0, w, h):
    vgrad(x0, y0, x0 + w, y0 + h - 52, (214, 227, 236), (240, 238, 230))
    d.ellipse([x0 + 24, y0 + 14, x0 + 52, y0 + 42], fill=(245, 220, 160))
    # distant coast
    poly([(x0, y0 + h - 52), (x0 + 60, y0 + h - 78), (x0 + 120, y0 + h - 58),
          (x0 + 190, y0 + h - 74), (x0 + 250, y0 + h - 56), (x0 + w, y0 + h - 66),
          (x0 + w, y0 + h - 52)], fill=(196, 178, 148))
    # sea
    d.rectangle([x0, y0 + h - 52, x0 + w, y0 + h], fill=SEA)
    for wy in (y0 + h - 40, y0 + h - 26, y0 + h - 12):
        for wx in range(0, w, 34):
            d.arc([x0 + wx, wy - 5, x0 + wx + 22, wy + 5], 180, 360,
                  fill=(180, 210, 230), width=2)
    # tanker
    hx, hy = x0 + 48, y0 + h - 88
    poly([(hx, hy + 26), (hx + 210, hy + 26), (hx + 222, hy + 40), (hx + 6, hy + 40)],
         fill=(43, 43, 43))
    d.rectangle([hx + 8, hy + 22, hx + 214, hy + 27], fill=(150, 40, 30))
    d.rectangle([hx + 150, hy - 6, hx + 186, hy + 22], fill=(235, 235, 230))
    for wx in range(hx + 154, hx + 184, 10):
        d.rectangle([wx, hy, wx + 6, hy + 8], fill=(30, 60, 90))
    for cx, cc in [(hx + 30, (200, 60, 40)), (hx + 62, (40, 120, 80)),
                   (hx + 94, (200, 160, 40)), (hx + 120, (60, 90, 160))]:
        d.rectangle([cx, hy + 4, cx + 24, hy + 22], fill=cc)
    # fire + smoke at midship
    poly([(hx + 96, hy + 6), (hx + 106, hy - 18), (hx + 112, hy + 2),
          (hx + 120, hy - 14), (hx + 128, hy + 6)], fill=(255, 140, 20))
    poly([(hx + 102, hy + 6), (hx + 110, hy - 8), (hx + 118, hy + 6)], fill=(255, 220, 80))
    for sx, sy, sr in [(hx + 112, hy - 26, 12), (hx + 118, hy - 44, 16), (hx + 126, hy - 62, 13)]:
        d.ellipse([sx - sr, sy - sr // 2, sx + sr, sy + sr // 2], fill=(90, 90, 88))
    # sea mine, foreground right
    mx, my = x0 + w - 52, y0 + h - 22
    d.ellipse([mx - 11, my - 11, mx + 11, my + 11], fill=(20, 20, 20))
    for ang in range(0, 360, 45):
        import math as _m
        dx, dy = _m.cos(_m.radians(ang)) * 14, _m.sin(_m.radians(ang)) * 14
        d.line([(mx + dx * 0.7, my + dy * 0.7), (mx + dx, my + dy)], fill=(20, 20, 20), width=2)
    d.arc([mx - 22, my - 6, mx + 22, my + 8], 0, 180, fill=(220, 235, 245), width=2)
    # gulls
    for gx, gy in [(40, 24), (70, 34), (300, 20)]:
        d.arc([x0 + gx, y0 + gy, x0 + gx + 10, y0 + gy + 6], 200, 340, fill=(60, 60, 60), width=2)
        d.arc([x0 + gx + 10, y0 + gy, x0 + gx + 20, y0 + gy + 6], 200, 340, fill=(60, 60, 60), width=2)


def scene_bitcoin(x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(11, 27, 51))
    # faint quantum circuit
    import math as _m
    for cx, cy in [(260, 26), (286, 52), (240, 88), (292, 108), (262, 128)]:
        d.ellipse([x0 + cx - 3, y0 + cy - 3, x0 + cx + 3, y0 + cy + 3],
                  outline=(56, 189, 248), width=1)
    d.line([(x0 + 260, y0 + 26), (x0 + 286, y0 + 52), (x0 + 262, y0 + 128)],
           fill=(56, 189, 248), width=1)
    # gold coin
    cx, cy, r = x0 + 82, y0 + 74, 46
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(176, 120, 0))
    d.ellipse([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4], fill=GOLD)
    d.ellipse([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10], outline=(176, 120, 0), width=2)
    bf = SANS_B(52)
    d.text((cx - 15, cy - 30), "B", font=bf, fill=(120, 80, 0))
    d.line([(cx - 8, cy - 34), (cx - 8, cy + 34)], fill=(120, 80, 0), width=3)
    d.line([(cx + 8, cy - 34), (cx + 8, cy + 34)], fill=(120, 80, 0), width=3)
    # crashing chart
    pts = [(x0 + 150, y0 + 26), (x0 + 182, y0 + 34), (x0 + 206, y0 + 30),
           (x0 + 232, y0 + 52), (x0 + 258, y0 + 74), (x0 + 282, y0 + 104),
           (x0 + 296, y0 + 122)]
    d.line(pts[:3], fill=(74, 222, 128), width=3)
    d.line(pts[2:], fill=(239, 68, 68), width=4)
    ax, ay = pts[-1]
    d.polygon([(ax, ay), (ax - 12, ay - 2), (ax - 4, ay - 12)], fill=(239, 68, 68))
    d.text((x0 + 168, y0 + 8), "$59,000 →", font=SANS(10), fill=(148, 163, 184))
    d.text((x0 + 150, y0 + 112), "BELOW $51,000", font=SANS_B(11), fill=(255, 255, 255))
    # padlock
    lx, ly = x0 + 300, y0 + 18
    d.arc([lx - 7, ly - 12, lx + 7, ly + 2], 180, 360, fill=(226, 232, 240), width=3)
    rrect([lx - 10, ly, lx + 10, ly + 16], fill=(226, 232, 240), radius=3)
    d.ellipse([lx - 2, ly + 5, lx + 2, ly + 9], fill=(11, 27, 51))


LEAD_SCENES = {1: scene_kyiv, 2: scene_hormuz, 3: scene_bitcoin}


def mini(x0, y0, w, h, kind):
    """Mini scene strip for a mid card (194x46)."""
    if kind == "train":
        vgrad(x0, y0, x0 + w, y0 + h, (250, 200, 140), (240, 230, 210))
        poly([(x0, y0 + h), (x0 + 40, y0 + 6), (x0 + 80, y0 + h)], fill=(120, 140, 160))
        poly([(x0 + 110, y0 + h), (x0 + 150, y0 + 2), (x0 + 190, y0 + h)], fill=(140, 155, 170))
        d.rectangle([x0 + 18, y0 + 18, x0 + 176, y0 + 36], fill=(26, 90, 50))
        d.rectangle([x0 + 18, y0 + 18, x0 + 176, y0 + 24], fill=(30, 110, 62))
        for wx in range(x0 + 26, x0 + 172, 16):
            d.rectangle([wx, y0 + 26, wx + 10, y0 + 33], fill=(255, 230, 140))
        d.rectangle([x0, y0 + 38, x0 + w, y0 + 41], fill=(60, 60, 60))
        d.rectangle([x0 + 160, y0 + 4, x0 + 166, y0 + 18], fill=(200, 30, 30))
        d.rectangle([x0 + 160, y0 + 4, x0 + 180, y0 + 9], fill=(200, 30, 30))
    elif kind == "capitol":
        vgrad(x0, y0, x0 + w, y0 + h, (200, 218, 235), (240, 238, 235))
        d.rectangle([x0 + 20, y0 + 26, x0 + 120, y0 + 40], fill=(245, 245, 240))
        for cx in range(x0 + 28, x0 + 116, 14):
            d.rectangle([cx, y0 + 28, cx + 5, y0 + 38], fill=(200, 200, 195))
        d.ellipse([x0 + 58, y0 + 6, x0 + 84, y0 + 28], fill=(250, 250, 245))
        d.rectangle([x0 + 68, y0 + 2, x0 + 74, y0 + 8], fill=(250, 250, 245))
        d.line([(x0 + 71, y0 + 2), (x0 + 71, y0 - 6 + 6)], fill=(90, 90, 90), width=1)
        d.rectangle([x0 + 138, y0 + 14, x0 + 168, y0 + 38], fill=(30, 60, 90))
        for px in range(x0 + 142, x0 + 166, 6):
            d.line([(px, y0 + 14), (px, y0 + 12)], fill=GOLD, width=2)
        d.rectangle([x0 + 138, y0 + 38, x0 + 168, y0 + 42], fill=(120, 120, 120))
        d.text((x0 + 142, y0 + 20), "AI", font=SANS_B(11), fill=(255, 255, 255))
    elif kind == "station":
        vgrad(x0, y0, x0 + w, y0 + h, (235, 225, 210), (250, 244, 230))
        d.rectangle([x0, y0 + 30, x0 + w, y0 + h], fill=(120, 118, 112))
        d.rectangle([x0 + 14, y0 + 10, x0 + 84, y0 + 34], fill=(200, 40, 40))
        d.rectangle([x0 + 14, y0 + 10, x0 + 84, y0 + 16], fill=(240, 240, 240))
        d.rectangle([x0 + 20, y0 + 20, x0 + 40, y0 + 28], fill=(180, 220, 240))
        d.ellipse([x0 + 52, y0 + 20, x0 + 62, y0 + 28], fill=(255, 220, 100))
        d.rectangle([x0 + 96, y0 + 6, x0 + 118, y0 + 30], fill=(240, 240, 235))
        d.ellipse([x0 + 100, y0 + 10, x0 + 114, y0 + 24], outline=(30, 30, 30), width=2)
        d.line([(x0 + 107, y0 + 17), (x0 + 107, y0 + 12)], fill=(30, 30, 30), width=2)
        d.line([(x0 + 107, y0 + 17), (x0 + 111, y0 + 17)], fill=(30, 30, 30), width=2)
        for sx in (132, 156, 178):
            d.line([(x0 + sx, y0 + 8), (x0 + sx, y0 + 30)], fill=(90, 70, 50), width=2)
            d.rectangle([x0 + sx - 8, y0 + 4, x0 + sx + 8, y0 + 12], fill=(255, 255, 255),
                        outline=(150, 30, 30), width=1)
    elif kind == "hospital":
        vgrad(x0, y0, x0 + w, y0 + h, (215, 230, 240), (245, 245, 240))
        d.rectangle([x0 + 12, y0 + 12, x0 + 88, y0 + 40], fill=(250, 250, 248))
        d.rectangle([x0 + 12, y0 + 12, x0 + 88, y0 + 17], fill=(200, 60, 60))
        for wx in range(x0 + 20, x0 + 84, 12):
            d.rectangle([wx, y0 + 22, wx + 6, y0 + 30], fill=(140, 180, 200))
        d.rectangle([x0 + 96, y0 + 6, x0 + 118, y0 + 28], fill=(255, 255, 255),
                    outline=(200, 40, 40), width=2)
        d.rectangle([x0 + 105, y0 + 10, x0 + 109, y0 + 24], fill=(200, 40, 40))
        d.rectangle([x0 + 100, y0 + 15, x0 + 114, y0 + 19], fill=(200, 40, 40))
        for i, bh in enumerate((10, 16, 24, 32)):
            d.rectangle([x0 + 132 + i * 14, y0 + 40 - bh, x0 + 142 + i * 14, y0 + 40],
                        fill=(200, 40, 40))
    elif kind == "heat":
        vgrad(x0, y0, x0 + w, y0 + h, (255, 190, 110), (255, 230, 170))
        d.ellipse([x0 + 12, y0 + 4, x0 + 52, y0 + 44], fill=(255, 120, 20))
        d.ellipse([x0 + 20, y0 + 12, x0 + 44, y0 + 36], fill=(255, 190, 60))
        for bx, bw, bh in [(70, 22, 26), (94, 16, 34), (112, 26, 22), (140, 18, 30)]:
            d.rectangle([x0 + bx, y0 + h - 8 - bh, x0 + bx + bw, y0 + h - 8], fill=(90, 80, 70))
        d.rectangle([x0 + 164, y0 + 6, x0 + 172, y0 + 40], outline=(180, 40, 40), width=2)
        d.ellipse([x0 + 160, y0 + 34, x0 + 176, y0 + 44], fill=(200, 40, 40))
        d.rectangle([x0 + 166, y0 + 14, x0 + 170, y0 + 38], fill=(200, 40, 40))
    elif kind == "aidcamp":
        vgrad(x0, y0, x0 + w, y0 + h, (240, 220, 190), (250, 240, 220))
        for tx in (16, 52, 88):
            poly([(x0 + tx, y0 + 38), (x0 + tx + 14, y0 + 16), (x0 + tx + 28, y0 + 38)],
                 fill=(250, 250, 245))
            d.line([(x0 + tx + 14, y0 + 16), (x0 + tx + 14, y0 + 10)], fill=(60, 60, 60), width=1)
        d.line([(x0 + 130, y0 + 8), (x0 + 130, y0 + 38)], fill=(60, 60, 60), width=2)
        d.rectangle([x0 + 130, y0 + 8, x0 + 152, y0 + 18], fill=(0, 90, 160))
        d.text((x0 + 133, y0 + 10), "UN", font=SANS_B(8), fill=(255, 255, 255))
        # drone
        dx, dy = x0 + 172, y0 + 12
        d.ellipse([dx - 8, dy - 4, dx + 8, dy + 4], fill=(40, 40, 40))
        for ox, oy in [(-12, -6), (12, -6), (-12, 6), (12, 6)]:
            d.line([(dx, dy), (dx + ox, dy + oy)], fill=(40, 40, 40), width=1)
            d.ellipse([dx + ox - 5, dy + oy - 2, dx + ox + 5, dy + oy + 2], fill=(90, 90, 90))
    elif kind == "plane":
        vgrad(x0, y0, x0 + w, y0 + h, (190, 215, 235), (245, 240, 225))
        poly([(x0, y0 + h), (x0 + 60, y0 + 8), (x0 + 120, y0 + h)], fill=(110, 130, 120))
        d.rectangle([x0 + 8, y0 + 18, x0 + 130, y0 + 30], fill=(250, 250, 248))
        poly([(x0 + 130, y0 + 18), (x0 + 158, y0 + 24), (x0 + 130, y0 + 30)], fill=(250, 250, 248))
        d.rectangle([x0 + 8, y0 + 18, x0 + 130, y0 + 22], fill=(200, 40, 40))
        d.rectangle([x0 + 8, y0 + 26, x0 + 130, y0 + 30], fill=(0, 60, 140))
        for wx in range(x0 + 16, x0 + 126, 12):
            d.rectangle([wx, y0 + 23, wx + 6, y0 + 25], fill=(30, 60, 90))
        d.rectangle([x0 + 166, y0 + 32, x0 + 186, y0 + 40], fill=(200, 40, 40))
        d.rectangle([x0 + 166, y0 + 36, x0 + 186, y0 + 40], fill=(0, 60, 140))
    elif kind == "chess":
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=(238, 228, 205))
        sq = 11
        for r in range(4):
            for c in range(8):
                if (r + c) % 2 == 0:
                    d.rectangle([x0 + 8 + c * sq, y0 + 2 + r * sq,
                                 x0 + 8 + (c + 1) * sq, y0 + 2 + (r + 1) * sq],
                                fill=(120, 90, 60))
        # king + queen pieces
        d.ellipse([x0 + 108, y0 + 6, x0 + 126, y0 + 24], fill=(250, 250, 245),
                  outline=(60, 60, 60), width=1)
        d.line([(x0 + 117, y0 + 2), (x0 + 117, y0 + 8)], fill=(60, 60, 60), width=2)
        d.line([(x0 + 113, y0 + 5), (x0 + 121, y0 + 5)], fill=(60, 60, 60), width=2)
        d.ellipse([x0 + 132, y0 + 14, x0 + 150, y0 + 32], fill=(40, 40, 40))
        d.ellipse([x0 + 140, y0 + 8, x0 + 142, y0 + 14], fill=(40, 40, 40))
        d.rectangle([x0 + 158, y0 + 8, x0 + 186, y0 + 38], fill=(255, 255, 255),
                    outline=(60, 60, 60), width=1)
        d.text((x0 + 164, y0 + 12), "5–3", font=SANS_B(11), fill=(200, 16, 46))
        d.text((x0 + 162, y0 + 26), "G9", font=SANS_B(9), fill=(60, 60, 60))
    elif kind == "flood":
        vgrad(x0, y0, x0 + w, y0 + h, (120, 140, 160), (90, 120, 150))
        for rx in range(0, w, 26):
            d.line([(x0 + rx, y0 + 2), (x0 + rx - 6, y0 + 14)], fill=(200, 215, 230), width=1)
        d.rectangle([x0, y0 + 24, x0 + w, y0 + h], fill=(70, 110, 150))
        for tx in (14, 62, 110):
            poly([(x0 + tx, y0 + 40), (x0 + tx + 16, y0 + 18), (x0 + tx + 32, y0 + 40)],
                 fill=(210, 200, 170))
            d.rectangle([x0 + tx + 4, y0 + 34, x0 + tx + 28, y0 + 40], fill=(160, 140, 110))
        for wx in range(0, w, 30):
            d.arc([x0 + wx, y0 + 40, x0 + wx + 20, y0 + 46], 0, 180, fill=(200, 225, 240), width=1)
        d.ellipse([x0 + 168, y0 + 22, x0 + 174, y0 + 28], fill=(60, 50, 40))
        poly([(x0 + 166, y0 + 40), (x0 + 176, y0 + 40), (x0 + 174, y0 + 29),
              (x0 + 168, y0 + 29)], fill=(60, 50, 40))
    elif kind == "elnino":
        vgrad(x0, y0, x0 + w, y0 + h, (255, 200, 120), (240, 170, 90))
        d.ellipse([x0 + 14, y0 + 4, x0 + 50, y0 + 40], fill=(255, 140, 30))
        d.rectangle([x0, y0 + 30, x0 + w, y0 + h], fill=(30, 90, 138))
        for wy in (y0 + 34, y0 + 40):
            for wx in range(0, w, 30):
                d.arc([x0 + wx, wy - 4, x0 + wx + 20, wy + 4], 180, 360,
                      fill=(180, 210, 230), width=2)
        for ax in (120, 150, 180):
            d.line([(x0 + ax, y0 + 40), (x0 + ax, y0 + 14)], fill=(220, 40, 40), width=3)
            poly([(x0 + ax - 5, y0 + 20), (x0 + ax + 5, y0 + 20), (x0 + ax, y0 + 10)],
                 fill=(220, 40, 40))

# ---------------------------------------------------------------- layout
# --- masthead
d.rectangle([0, 0, W, 104], fill=NAVY)
d.text((12, 10), "THE WORLD IN ONE DAY", font=SANS_B(13), fill=(242, 169, 0))
d.text((12, 30), "Friday 4 December 2026", font=SERIF_B(44), fill=(255, 255, 255))
rh = SANS_B(12)
d.text((W - 12 - tw(rh, "46 STORIES · 11 REGIONS · 31 FIELDS"), 14),
       "46 STORIES · 11 REGIONS · 31 FIELDS", font=rh, fill=(255, 255, 255))
d.text((W - 12 - tw(rh, "ALL TIMES UTC"), 36), "ALL TIMES UTC", font=rh,
       fill=(180, 195, 215))
d.text((W - 12 - tw(SANS(11), "FRIDAY · 4 DECEMBER 2026"), 62),
       "FRIDAY · 4 DECEMBER 2026", font=SANS(11), fill=(242, 169, 0))
d.rectangle([0, 104, W, 108], fill=RED)

# --- deck
deck = ("Kyiv mourns its dead · Tehran claims more tankers hit mines · "
        "Bitcoin sinks below $51,000")
df = SERIF_I(15)
check(tw(df, deck) <= 1000, f"deck too wide: {tw(df, deck)}")
d.text((12, 112), deck, font=df, fill=RED_D)

# --- region pills
px, py = 12, 130
for name, n, col in REGIONS:
    label = f"{name} {n}"
    f = SANS_B(10)
    w_ = int(tw(f, label)) + 16
    rrect([px, py, px + w_, py + 20], fill=col, radius=10)
    d.text((px + 8, py + 4), label, font=f, fill=(255, 255, 255))
    px += w_ + 6
check(px <= 1012, f"region pills overflow: {px}")

# --- number strip
ny0, ny1 = 156, 214
d.rectangle([12, ny0, 1012, ny1], fill=(255, 255, 255), outline=LINE, width=1)
d.rectangle([12, ny0, 112, ny1], fill=NAVY)
lab = wrap(SANS_B(11), "FRIDAY IN NUMBERS", 88, 2)
text_block(20, ny0 + 14, lab, SANS_B(11), (242, 169, 0), 14)
cell_w = (1012 - 112) / 6
for i, (num, cap) in enumerate(NUMBERS):
    cx0 = 112 + i * cell_w
    nf = SANS_B(26)
    check(tw(nf, num) <= cell_w - 12, f"number {num!r} too wide for strip cell")
    d.text((cx0 + (cell_w - tw(nf, num)) / 2, ny0 + 6), num, font=nf, fill=NAVY)
    cap_lines = wrap(SANS(9), cap, cell_w - 14, 2)
    text_block(cx0 + 7, ny0 + 36, cap_lines, SANS(9), GREY, 11)
    if i:
        vline(int(cx0), ny0 + 8, ny1 - 8, LINE)

# --- UTC strip
uy0, uy1 = 218, 246
d.text((12, uy0 + 2), "THE DAY IN UTC", font=SANS_B(10), fill=RED)
slot_w = (1012 - 110) / 8
for i, (t, ev) in enumerate(UTC):
    sx = 110 + i * slot_w
    tf = SANS_B(11)
    d.text((sx, uy0), t, font=tf, fill=NAVY)
    ev_lines = wrap(SANS(8), ev, slot_w - 8, 2)
    text_block(sx, uy0 + 14, ev_lines, SANS(8), GREY, 10)

# --- leads
LX = [12, 349, 686]
LW, LY0, LY1 = 326, 250, 542
SCENE_H = 150
for (num, kicker, head, deck_, banner, badge_lab, badge_fill, src, _r, _f), x0 in zip(LEADS, LX):
    d.rectangle([x0, LY0, x0 + LW, LY1], fill=CARD, outline=LINE, width=1)
    LEAD_SCENES[num](x0 + 1, LY0 + 1, LW - 2, SCENE_H)
    # number disc
    d.ellipse([x0 + 8, LY0 + 8, x0 + 30, LY0 + 30], fill=RED)
    nf = SANS_B(13)
    d.text((x0 + 8 + (22 - tw(nf, str(num))) / 2, LY0 + 11), str(num), font=nf,
           fill=(255, 255, 255))
    punch_banner(x0 + 1, LY0 + 1 + SCENE_H - 22, LW - 2, banner)
    ty = LY0 + SCENE_H + 8
    d.text((x0 + 10, ty), kicker, font=SANS_B(10), fill=RED)
    ty += 16
    hl = wrap(SERIF_B(17), head, LW - 20, 3)
    ty = text_block(x0 + 10, ty, hl, SERIF_B(17), INK, 20)
    ty += 3
    dl = wrap(SANS(10), deck_, LW - 20, 3)
    ty = text_block(x0 + 10, ty, dl, SANS(10), (60, 60, 60), 13)
    by = LY1 - 22
    br = badge(x0 + 10, by, badge_lab, badge_fill)
    sf = SANS(8)
    d.text((x0 + LW - 10 - tw(sf, src), by + 3), src, font=sf, fill=GREY)
    check(ty <= by - 2, f"lead {num} text collides with badge row (ty={ty}, by={by})")

# --- mids
MX = [12, 213, 414, 615, 816]
MW, MH = 194, 112
for row in range(2):
    for col in range(5):
        idx = row * 5 + col
        (num, kicker, head, deck_, banner, badge_lab, badge_fill, src,
         _r, _f, kind) = MIDS[idx]
        x0 = MX[col]
        y0 = 550 + row * 118
        d.rectangle([x0, y0, x0 + MW, y0 + MH], fill=CARD, outline=LINE, width=1)
        mini(x0 + 1, y0 + 1, MW - 2, 46, kind)
        d.ellipse([x0 + 5, y0 + 5, x0 + 23, y0 + 23], fill=RED)
        nf = SANS_B(11)
        d.text((x0 + 5 + (18 - tw(nf, str(num))) / 2, y0 + 7), str(num), font=nf,
               fill=(255, 255, 255))
        punch_banner(x0 + 1, y0 + 47 - 16, MW - 2, banner)
        ty = y0 + 52
        d.text((x0 + 6, ty), kicker, font=SANS_B(8), fill=RED)
        ty += 12
        hl = wrap(SERIF_B(11), head, MW - 12, 2)
        ty = text_block(x0 + 6, ty, hl, SERIF_B(11), INK, 13)
        by = y0 + MH - 15
        br = badge(x0 + 6, by, badge_lab, badge_fill)
        sf = SANS(7)
        check(br + 4 + tw(sf, src) <= x0 + MW - 5,
              f"mid {num} source {src!r} overflows badge row")
        d.text((x0 + MW - 5 - tw(sf, src), by + 2), src, font=sf, fill=GREY)
        check(ty <= by - 1, f"mid {num} text collides with badge row")

# --- ALSO + map
AY0 = 776
d.text((12, AY0), "ALSO ON FRIDAY 4 DECEMBER", font=SANS_B(12), fill=NAVY)
rt = SANS_B(10)
d.text((600 - tw(rt, "33 MORE SOURCED BRIEFS"), AY0 + 2), "33 MORE SOURCED BRIEFS",
       font=rt, fill=RED)
hline(12, 600, AY0 + 20, RED, 2)
COLX = [12, 210, 408]
ROW_H = 16
for i, (num, head, src, _r, _f) in enumerate(ALSO):
    col, row = divmod(i, 11)
    x0 = COLX[col]
    y0 = AY0 + 24 + row * ROW_H
    nf = SANS_B(9)
    d.text((x0, y0), f"{num}.", font=nf, fill=RED)
    hf = SANS(9)
    sf = SANS(8)
    check(tw(hf, head) + 4 + tw(sf, src) <= 192 - 24,
          f"ALSO {num} headline+source too wide: {head!r} {src!r}")
    d.text((x0 + 24, y0), head, font=hf, fill=INK)
    d.text((x0 + 192 - tw(sf, src), y0), src, font=sf, fill=GREY)

# --- world map
MAPX, MAPY, MAPW, MAPH = 612, 776, 400, 124
d.text((MAPX, AY0), "WHERE IT HAPPENED", font=SANS_B(12), fill=NAVY)
d.text((MAPX + MAPW - tw(rt, "PINS 1–13"), AY0 + 2), "PINS 1–13", font=rt, fill=RED)
mx0, my0 = MAPX, AY0 + 20
d.rectangle([mx0, my0, mx0 + MAPW, my0 + MAPH], fill=(214, 230, 238),
            outline=LINE, width=1)


def proj(lon, lat):
    # equirectangular, lon -170..190, lat 75..-55
    return (mx0 + (lon + 170) / 360 * MAPW, my0 + (75 - lat) / 130 * MAPH)


for lon in range(-150, 181, 30):
    x_ = mx0 + (lon + 170) / 360 * MAPW
    d.line([(x_, my0), (x_, my0 + MAPH)], fill=(190, 208, 220), width=1)
for lat in (60, 30, 0, -30):
    y_ = my0 + (75 - lat) / 130 * MAPH
    d.line([(mx0, y_), (mx0 + MAPW, y_)], fill=(190, 208, 220), width=1)
LANDC = (186, 206, 172)
LANDO = (150, 175, 140)
for poly_ll in LAND:
    pts = [proj(lon, lat) for lon, lat in poly_ll]
    d.polygon(pts, fill=LANDC, outline=LANDO)
# ocean labels (checked against real geography)
of = SANS_B(9)
d.text(proj(-155, 18), "PACIFIC", font=of, fill=(120, 150, 170))
d.text(proj(-38, 18), "ATLANTIC", font=of, fill=(120, 150, 170))
d.text(proj(82, -28), "INDIAN", font=of, fill=(120, 150, 170))
PIN_FILL = {1: (29, 78, 216), 2: (190, 24, 93), 3: (14, 116, 144),
            4: (220, 38, 38), 5: (124, 40, 217), 6: (29, 78, 216),
            7: (71, 85, 105), 8: (5, 150, 105), 9: (180, 83, 9),
            10: (101, 163, 13), 11: (29, 78, 216), 12: (190, 24, 93),
            13: (14, 116, 144)}
for num, lon, lat, _lab, ndx, ndy in PINS:
    tx, ty = proj(lon, lat)
    px_, py_ = tx + ndx, ty + ndy
    if ndx or ndy:
        d.line([(tx, ty), (px_, py_)], fill=(60, 60, 60), width=1)
    d.ellipse([px_ - 7, py_ - 7, px_ + 7, py_ + 7], fill=RED,
              outline=(255, 255, 255), width=1)
    pf = SANS_B(8)
    s = str(num)
    d.text((px_ - tw(pf, s) / 2, py_ - 5), s, font=pf, fill=(255, 255, 255))
# legend: 13 names, 4 columns x 4 rows
leg_y = my0 + MAPH + 6
LEG_COLS = [[(1, "Kyiv"), (5, "Washington"), (9, "Nyala"), (13, "Pacific")],
            [(2, "Hormuz"), (6, "Rome"), (10, "Caracas")],
            [(3, "New York"), (7, "London"), (11, "Geneva")],
            [(4, "Pyongyang"), (8, "Sydney"), (12, "Gaza")]]
for ci, col_items in enumerate(LEG_COLS):
    lx = MAPX + ci * 100
    for ri, (n, name) in enumerate(col_items):
        y_ = leg_y + ri * 11
        lf = SANS(8)
        d.text((lx, y_), f"{n} {name}", font=lf, fill=INK)
check(leg_y + 4 * 11 <= 972, "map legend overflows footer")

# --- footer
FY = 972
d.rectangle([12, FY, 1012, FY + 36], fill=(255, 255, 255), outline=RED, width=1)
dc = ("DATE CHECK — NOT 4 DECEMBER, LEFT OUT: India women's quota & delimitation bills (3 Dec) · "
      "Huang's Senate hearing (3 Dec) — the Lutnick subpoena vote that followed IS 4 Dec and is on "
      "this page · Çorum 5.5 quake (3 Dec) · Nepal declares 3,915 missing dead (3 Dec) · Warren "
      "Buffett dies at 96 (3 Dec) · LNG tanker Glasgow struck off Hormuz (3 Dec) — today's Hormuz "
      "lead is Friday's NEW IRGC mine claim · UAE quits Sudan Quad (2 Dec) · Japan scrambles jets "
      "(2 Dec) · DOJ subpoenas Nvidia (3 Dec) · Spain PP–Vox talks began (2 Dec). "
      "NOT YET KNOWN: exact Bitcoin intraday low · Bolton sentence · US jobs number (due 13:30 UTC) · Game 9 result.")
dc_lines = wrap(SANS(8), dc, 988, 3)
text_block(18, FY + 3, dc_lines, SANS(8), INK, 10)
check(len(dc_lines) == 3, "DATE CHECK must be exactly 3 lines")
sf = SANS(8)
src_line = ("Sources: Reuters · AP · BBC · Al Jazeera · Guardian · Yonhap · KCNA · UN · WMO · BLS · NHS · "
            "BOM · FIDE — every story first reported Fri 4 Dec 2026. HOW SURE: CONFIRMED 2+ outlets · "
            "OFFICIAL on record · CLAIM one side · TODAY scheduled.")
sl = wrap(sf, src_line, 1000, 1)
d.text((12, 1012), sl[0], font=sf, fill=GREY)

# ---------------------------------------------------------------- trio gates
all_stories = LEADS + MIDS + ALSO
n_stories = len(all_stories)
n_regions = len(REGIONS)
fields = {s[9] for s in LEADS} | {s[9] for s in MIDS} | {s[4] for s in ALSO}
check(n_stories == 46, f"stories {n_stories} != 46")
check(sum(n for _n, n, _c in REGIONS) == n_stories,
      "region pills do not sum to story total")
check(len(fields) == 31, f"fields {len(fields)} != 31: {sorted(fields)}")
check(len(PINS) == 13, "pins != 13")
check(max(t for t, _ in UTC) >= "21:00", "UTC strip lacks a >=21:00 slot")
results = sum(1 for s in LEADS + MIDS if s[5] in ("CONFIRMED", "OFFICIAL", "CLAIM"))
check(results >= 12, f"result cards {results} < 12")
check(len(dc_lines) == 3, "DATE CHECK must be exactly 3 lines")

img.save(OUT, optimize=True)
print(f"saved {OUT}: {n_stories} stories, {n_regions} regions, "
      f"{len(fields)} fields, {len(PINS)} pins, result cards {results}/13")
