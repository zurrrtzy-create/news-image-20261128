#!/usr/bin/env python3
"""Render the news-image entry for 28 November 2026 (r1 draft).

48 dated stories, 9 regions. Same winners-style broadsheet skeleton as r0
(top strip, giant serif masthead, stat band, region chips, UTC timeline,
3 hero stories, 8 medium stories, dotted world map, numbered "also" list,
HOW SURE legend, DATE CHECK box, sources footer) with the story count raised
from 36 to 48.

Drawn with PIL and real OFL fonts only (Playfair Display for display type,
EB Garamond for body; see fonts/OFL.txt). Every scene is flat vector art
drawn by this program; no photographs, no bitmap fonts, and no stroke or
outline on any text. Deterministic: same inputs, same bytes.

Run:  python3 render_r1.py     (writes ../work/draft-r1.png)
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "work")
W, H = 1024, 1024

# --- palette -------------------------------------------------------------
PAPER = (247, 243, 232)
INK = (26, 26, 26)
NAVY = (20, 38, 74)
NAVY2 = (28, 52, 96)
RED = (164, 31, 36)
GOLD = (212, 175, 90)
TEAL = (15, 107, 92)
OCHRE = (183, 121, 31)
SLATE = (90, 104, 122)
CREAM2 = (238, 231, 214)
GREY = (110, 110, 105)
LINE = (200, 192, 172)

FD = os.path.join(HERE, "fonts")


def playfair(size):
    return ImageFont.truetype(os.path.join(FD, "PlayfairDisplay.ttf"), size)


def garamond(size):
    return ImageFont.truetype(os.path.join(FD, "EBGaramond.ttf"), size)


def garamond_it(size):
    return ImageFont.truetype(os.path.join(FD, "EBGaramond-Italic.ttf"), size)


# --- text helpers --------------------------------------------------------
def wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, lines, font, fill, leading=None):
    x, y = xy
    lh = leading or int(font.size * 1.22)
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += lh
    return y


def centered(draw, y, text, font, fill, cx=W // 2):
    w = draw.textlength(text, font=font)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return w


def tag(draw, x, y, label, bg, fg=(255, 255, 255), font=None):
    font = font or garamond(11)
    w = int(draw.textlength(label, font=font)) + 10
    h = 15
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + 5, y + 1), label, font=font, fill=fg)
    return w


TAG_COLORS = {
    "CONFIRMED": (15, 107, 92),
    "OFFICIAL": (20, 38, 74),
    "REPORTED": (183, 121, 31),
    "CLAIM": (164, 31, 36),
    "SCHEDULED": (90, 104, 122),
}


# --- world map -----------------------------------------------------------
# Simplified continent outlines (lon, lat); the dotted map samples these.
CONTINENTS = [
    # North America
    [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-110, 72), (-95, 72),
     (-85, 70), (-80, 66), (-70, 60), (-60, 55), (-55, 47), (-60, 43),
     (-68, 44), (-74, 39), (-76, 34), (-80, 30), (-84, 30), (-88, 29),
     (-90, 21), (-95, 17), (-100, 17), (-105, 20), (-110, 23), (-114, 29),
     (-120, 34), (-124, 42), (-126, 50), (-132, 56), (-140, 60),
     (-152, 58), (-160, 57), (-165, 60)],
    # Greenland
    [(-55, 60), (-42, 61), (-30, 66), (-22, 70), (-20, 76), (-30, 81),
     (-45, 80), (-58, 76), (-60, 70)],
    # South America
    [(-79, 9), (-76, 5), (-68, 2), (-55, 5), (-50, 0), (-44, -3), (-35, -8),
     (-38, -15), (-40, -22), (-48, -27), (-54, -34), (-60, -39), (-65, -45),
     (-68, -51), (-71, -54), (-73, -48), (-73, -38), (-72, -28), (-73, -18),
     (-76, -13), (-80, -6), (-81, 0)],
    # Africa
    [(-17, 15), (-15, 21), (-9, 30), (-5, 35), (0, 36), (10, 37), (13, 33),
     (21, 32), (30, 31), (34, 28), (37, 22), (43, 12), (48, 11), (51, 11),
     (46, 5), (41, -2), (40, -9), (36, -18), (33, -26), (28, -33),
     (20, -35), (16, -30), (13, -22), (12, -16), (13, -9), (9, -1),
     (8, 4), (4, 6), (-8, 5), (-13, 8), (-17, 12)],
    # Eurasia
    [(-9, 37), (-9, 43), (-2, 44), (-1, 46), (3, 43), (7, 44), (10, 44),
     (13, 42), (16, 40), (19, 42), (23, 37), (26, 38), (23, 40), (19, 45),
     (14, 45), (8, 48), (5, 53), (8, 57), (11, 59), (18, 56), (21, 58),
     (24, 60), (28, 62), (30, 65), (33, 70), (42, 68), (50, 68), (58, 69),
     (66, 70), (74, 72), (84, 73), (94, 75), (104, 77), (114, 74),
     (124, 73), (134, 72), (144, 71), (154, 70), (164, 69), (173, 66),
     (178, 65), (170, 60), (162, 60), (160, 55), (156, 51), (150, 59),
     (142, 50), (140, 44), (138, 38), (132, 34), (128, 33), (122, 31),
     (120, 25), (116, 23), (110, 20), (108, 12), (105, 9), (103, 7),
     (100, 8), (98, 10), (95, 16), (92, 21), (89, 22), (86, 20), (83, 18),
     (80, 15), (77, 8), (75, 12), (73, 19), (70, 21), (67, 25), (62, 25),
     (58, 25), (54, 27), (51, 29), (49, 30), (47, 30), (44, 29), (42, 33),
     (39, 36), (36, 36), (33, 36), (30, 36), (27, 37), (24, 38), (22, 37),
     (20, 40), (16, 41), (12, 42), (8, 44), (4, 43), (0, 40), (-2, 37),
     (-6, 36), (-8, 37)],
    # Australia
    [(114, -22), (118, -20), (122, -14), (126, -14), (132, -12), (136, -12),
     (142, -11), (142, -15), (146, -19), (150, -23), (153, -27), (153, -32),
     (150, -37), (146, -39), (140, -38), (135, -35), (130, -32), (125, -33),
     (120, -34), (115, -32), (113, -26)],
    # Sumatra
    [(95, 5), (98, 3), (100, 0), (103, -3), (105, -5), (104, -6), (101, -4),
     (99, 0), (96, 3)],
    # Borneo
    [(109, 1), (111, 3), (114, 4), (117, 6), (119, 3), (118, 0), (117, -3),
     (114, -4), (111, -3), (109, -1)],
    # Japan
    [(130, 31), (132, 33), (134, 34), (136, 35), (139, 35), (140, 38),
     (141, 40), (141, 43), (143, 44), (145, 44), (143, 42), (141, 39),
     (139, 37), (137, 36), (135, 34), (132, 33)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-4, 58), (-2, 57), (0, 53), (1, 51),
     (-1, 50), (-4, 50)],
    # New Guinea
    [(131, -1), (135, -3), (138, -5), (141, -8), (145, -8), (147, -7),
     (146, -6), (142, -4), (138, -2), (134, -1)],
]


def _in_polygon(lon, lat, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat):
            xinters = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < xinters:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(_in_polygon(lon, lat, poly) for poly in CONTINENTS)


def lonlat_to_xy(lon, lat, x0, y0, w, h):
    return x0 + (lon + 180.0) / 360.0 * w, y0 + (90.0 - lat) / 180.0 * h


def draw_dotted_map(draw, x0, y0, w, h, dot=(90, 107, 82), step=5):
    for gy in range(int(y0) + 2, int(y0 + h) - 1, step):
        for gx in range(int(x0) + 2, int(x0 + w) - 1, step):
            lon = (gx - x0) / w * 360.0 - 180.0
            lat = 90.0 - (gy - y0) / h * 180.0
            if on_land(lon, lat):
                draw.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=dot)


# --- hero illustrations (flat vector; each panel its own backdrop) --------
def hero_riyadh(d, x, y, w, h):
    """Night sky over Riyadh: skyline, intercept burst, missile streak."""
    d.rectangle([x, y, x + w, y + h], fill=(14, 30, 58))
    for sx, sy in [(18, 12), (60, 22), (120, 9), (200, 18), (260, 10),
                   (300, 24), (40, 36), (150, 30), (230, 38), (90, 16)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(220, 220, 200))
    base = y + h - 18
    bw = w // 10
    for i in range(10):
        bh = [44, 58, 36, 52, 40, 62, 46, 54, 38, 48][i]
        bx = x + i * bw + 2
        d.rectangle([bx, base - bh, bx + bw - 4, base], fill=(22, 41, 77))
        for wy in range(base - bh + 7, base - 5, 11):
            for wx in range(bx + 4, bx + bw - 6, 9):
                d.rectangle([x + wx, wy, x + wx + 3, wy + 4], fill=GOLD)
    # missile streak rising to the burst
    d.line([x + 52, y + h - 20, x + int(w * 0.66), y + 22],
           fill=(255, 220, 120), width=3)
    cx, cy = x + int(w * 0.72), y + 18
    for r, col in [(14, (255, 120, 40)), (9, (255, 170, 60)),
                   (4, (255, 235, 160))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    for ang in range(0, 360, 45):
        dx = math.cos(math.radians(ang)) * 19
        dy = math.sin(math.radians(ang)) * 19
        d.line([cx, cy, cx + dx, cy + dy], fill=(255, 170, 60), width=2)
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(10, 20, 40))


def hero_macys(d, x, y, w, h):
    """Pale morning sky, parade street, giant balloon, crowd."""
    d.rectangle([x, y, x + w, y + h], fill=(207, 227, 238))
    for sx in (12, 80, 150, 220, 280):
        d.ellipse([x + sx, y + 10, x + sx + 24, y + 20], fill=(235, 242, 246))
    for bx, bw, bh, col in [(0, 40, 52, (120, 140, 160)),
                            (42, 32, 66, (96, 118, 142)),
                            (252, 34, 60, (96, 118, 142)),
                            (288, 32, 46, (120, 140, 160))]:
        d.rectangle([x + bx, y + h - 22 - bh, x + bx + bw, y + h - 22], fill=col)
    # balloon: big red oval with a white band
    d.ellipse([x + 118, y + 6, x + 206, y + 62], fill=RED)
    d.ellipse([x + 136, y + 6, x + 188, y + 62], fill=(240, 240, 235))
    d.line([x + 138, y + 62, x + 130, y + 80], fill=(90, 90, 90), width=2)
    d.line([x + 186, y + 62, x + 194, y + 80], fill=(90, 90, 90), width=2)
    # street + crowd
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(70, 74, 82))
    d.rectangle([x, y + h - 22, x + w, y + h - 18], fill=(240, 210, 90))
    for i, cx in enumerate(range(10, w - 8, 15)):
        col = [RED, NAVY, TEAL, OCHRE][i % 4]
        d.ellipse([x + cx, y + h - 13, x + cx + 7, y + h - 6], fill=col)
    # confetti
    for cx, cy, col in [(28, 48, RED), (84, 32, GOLD), (248, 44, TEAL),
                        (296, 70, RED), (56, 76, GOLD), (268, 78, NAVY)]:
        d.rectangle([x + cx, y + cy, x + cx + 4, y + cy + 3], fill=col)


def hero_ukraine(d, x, y, w, h):
    """Dusk sky, drone swarm with trails, city skyline, orange horizon."""
    for i in range(h):
        t = i / max(1, h - 1)
        r = int(43 + (122 - 43) * t)
        g = int(43 + (74 - 43) * t)
        b = int(61 + (43 - 61) * t)
        d.line([x, y + i, x + w, y + i], fill=(r, g, b))
    for dx, dy, ln in [(28, 24, 24), (84, 14, 30), (140, 32, 20), (196, 18, 26),
                       (244, 34, 22), (56, 46, 18), (168, 44, 22), (284, 24, 20)]:
        d.line([x + dx - ln, y + dy, x + dx, y + dy],
               fill=(255, 220, 130), width=2)
        d.ellipse([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2],
                  fill=(255, 240, 200))
    base = y + h - 16
    bw = w // 9
    for i in range(9):
        bh = [38, 52, 32, 46, 40, 54, 36, 48, 34][i]
        bx = x + i * bw + 2
        d.rectangle([bx, base - bh, bx + bw - 4, base], fill=(18, 18, 26))
        for wy in range(base - bh + 7, base - 5, 11):
            d.rectangle([bx + 5, wy, bx + 8, wy + 4], fill=(255, 190, 90))
    cx, cy = x + int(w * 0.74), y + int(h * 0.72)
    for r, col in [(12, (255, 110, 30)), (7, (255, 170, 60)),
                   (3, (255, 235, 160))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(14, 14, 20))


# --- medium illustrations (each panel its own scene backdrop) -------------
def _sky(d, x, y, w, h, bg, sun=(240, 200, 90)):
    d.rectangle([x, y, x + w, y + h], fill=bg)
    d.ellipse([x + w - 22, y + 6, x + w - 8, y + 20], fill=sun)


def mini_school(d, x, y, w, h):
    _sky(d, x, y, w, h, (232, 220, 195))
    d.rectangle([x + 14, y + 46, x + w - 14, y + h - 10], fill=(164, 120, 70))
    d.polygon([(x + 8, y + 48), (x + w // 2, y + 26), (x + w - 8, y + 48)],
              fill=RED)
    d.rectangle([x + w // 2 - 6, y + h - 28, x + w // 2 + 6, y + h - 10],
                fill=(60, 48, 36))
    d.rectangle([x + 20, y + 52, x + 30, y + 62], fill=(207, 227, 238))
    d.rectangle([x + w - 30, y + 52, x + w - 20, y + 62], fill=(207, 227, 238))


def mini_protest(d, x, y, w, h):
    _sky(d, x, y, w, h, (232, 160, 76), sun=(250, 230, 200))
    for i, cx in enumerate(range(8, w - 6, 12)):
        col = [RED, NAVY, (240, 240, 235)][i % 3]
        d.ellipse([x + cx, y + h - 22, x + cx + 7, y + h - 15], fill=col)
        d.rectangle([x + cx + 2, y + h - 32, x + cx + 4, y + h - 22], fill=col)
    d.rectangle([x + w // 2 - 15, y + 20, x + w // 2 + 15, y + 38],
                fill=(240, 240, 235))
    d.rectangle([x + w // 2 - 15, y + 20, x + w // 2 + 15, y + 26], fill=RED)
    d.line([x + w // 2 + 15, y + 24, x + w // 2 + 15, y + 46],
           fill=(90, 90, 90), width=2)


def mini_ballot(d, x, y, w, h):
    _sky(d, x, y, w, h, (207, 232, 226))
    d.rectangle([x + 16, y + 42, x + w - 16, y + h - 10], fill=NAVY)
    d.rectangle([x + 12, y + 36, x + w - 12, y + 44], fill=TEAL)
    d.rectangle([x + w // 2 - 11, y + 38, x + w // 2 + 11, y + 42], fill=NAVY)
    d.line([x + 24, y + 58, x + 31, y + 67], fill=(255, 255, 255), width=3)
    d.line([x + 31, y + 67, x + 48, y + 48], fill=(255, 255, 255), width=3)
    d.rectangle([x + 9, y + 24, x + 27, y + 33], fill=RED)
    d.rectangle([x + 31, y + 24, x + 49, y + 33], fill=(240, 240, 235))


def mini_bank(d, x, y, w, h):
    _sky(d, x, y, w, h, (215, 222, 232))
    d.rectangle([x + 12, y + 36, x + w - 12, y + h - 10], fill=(120, 130, 145))
    d.polygon([(x + 7, y + 38), (x + w // 2, y + 20), (x + w - 7, y + 38)],
              fill=(90, 100, 115))
    for cx in (20, 34, 48, 62):
        d.rectangle([x + cx, y + 42, x + cx + 5, y + h - 10],
                    fill=(240, 240, 235))
    d.rectangle([x + w // 2 - 18, y + h - 30, x + w // 2 + 18, y + h - 20],
                fill=RED)


def mini_aid(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 230, 218))
    d.rectangle([x + 14, y + 50, x + w - 14, y + h - 10], fill=(255, 255, 255))
    d.rectangle([x + 24, y + 40, x + w - 24, y + 52], fill=(255, 255, 255))
    d.rectangle([x + w // 2 - 4, y + 30, x + w // 2 + 4, y + 48], fill=RED)
    d.rectangle([x + w // 2 - 9, y + 35, x + w // 2 + 9, y + 43], fill=RED)
    d.line([x + 7, y + h - 10, x + w - 7, y + h - 10],
           fill=(120, 120, 110), width=2)


def mini_cloud(d, x, y, w, h):
    _sky(d, x, y, w, h, (219, 233, 245))
    d.ellipse([x + 14, y + 26, x + 40, y + 48], fill=(255, 255, 255))
    d.ellipse([x + 30, y + 18, x + 56, y + 48], fill=(255, 255, 255))
    d.ellipse([x + 48, y + 28, x + 70, y + 48], fill=(255, 255, 255))
    d.rectangle([x + 14, y + 40, x + 70, y + 50], fill=(255, 255, 255))
    for cx in (18, 36, 54):
        d.rectangle([x + cx, y + 58, x + cx + 12, y + h - 10],
                    fill=(90, 104, 122))
        d.rectangle([x + cx + 3, y + 62, x + cx + 9, y + 66], fill=GOLD)
    d.polygon([(x + w - 14, y + 56), (x + w - 4, y + 56), (x + w - 9, y + 68)],
              fill=RED)


def mini_volcano(d, x, y, w, h):
    _sky(d, x, y, w, h, (221, 214, 232))
    d.polygon([(x + 7, y + h - 10), (x + w // 2, y + 22),
               (x + w - 7, y + h - 10)], fill=(110, 100, 110))
    d.polygon([(x + w // 2 - 9, y + 22), (x + w // 2 + 9, y + 22),
               (x + w // 2 + 3, y + 34), (x + w // 2 - 3, y + 34)],
              fill=(255, 120, 40))
    for sx, sy in [(26, 26), (40, 18), (52, 24), (64, 16)]:
        d.ellipse([x + sx, y + sy, x + sx + 9, y + sy + 6],
                  fill=(235, 235, 230))
    d.rectangle([x + 5, y + h - 18, x + w - 5, y + h - 14], fill=(90, 90, 90))
    for i in range(4):
        d.line([x + 7 + i * 16, y + h - 26, x + 14 + i * 16, y + h - 20],
               fill=RED, width=2)


def mini_quake(d, x, y, w, h):
    _sky(d, x, y, w, h, (242, 232, 201))
    d.rectangle([x + 12, y + 30, x + w - 30, y + h - 10], fill=(150, 140, 120))
    d.rectangle([x + 18, y + 36, x + 27, y + 45], fill=(207, 227, 238))
    d.rectangle([x + w - 46, y + 36, x + w - 37, y + 45], fill=(207, 227, 238))
    d.line([x + w - 30, y + 30, x + w - 23, y + 46, x + w - 27, y + 62,
            x + w - 18, y + h - 10], fill=(60, 50, 40), width=3)
    d.line([x + 9, y + h - 22, x + 23, y + h - 15, x + 36, y + h - 25,
            x + 50, y + h - 17, x + 64, y + h - 24], fill=RED, width=2)


# --- story data (research.md + research-additions.md) -----------------------
HEROES = [
    {
        "art": hero_riyadh, "ribbon": "MISSILE AT RIYADH",
        "dateline": "RIYADH · MIDDLE EAST · WAR", "tag": "CONFIRMED",
        "headline": "Houthi missile aimed at Riyadh shot down",
        "body": ("Saudi defences intercept a cruise missile aimed at the "
                 "capital; the Houthis claim airport and energy strikes. "
                 "(Reuters)"),
        "why": "Third weapon fired at the kingdom in 72 hours.",
    },
    {
        "art": hero_macys, "ribbon": "100TH PARADE MARCHES",
        "dateline": "NEW YORK · N. AMERICA · WEATHER", "tag": "CONFIRMED",
        "headline": "Macy's 100th parade marches at last",
        "body": ("The centenary parade steps out on Saturday after its "
                 "first weather postponement in 100 years. "
                 "(weather.com)"),
        "why": "First postponement in the parade's 100 years.",
    },
    {
        "art": hero_ukraine, "ribbon": "162 DRONES",
        "dateline": "KYIV · EUROPE · WAR", "tag": "CONFIRMED",
        "headline": "Record drone night over Ukraine",
        "body": ("Russia fires 162 drones overnight — 74 jet-powered — "
                 "and Ukraine says it downed 141. Kyiv offers a Black "
                 "Sea ceasefire. (Reuters)"),
        "why": "The heaviest drone night of the war so far.",
    },
]

MEDIUM = [
    (mini_school, "ASADABAD · S. ASIA", "CONFIRMED",
     "School blast kills 10 in Kunar",
     "Blast beside a school kills 10, mostly children; 110 wounded. (AP)"),
    (mini_protest, "TIRANA · EUROPE", "CONFIRMED",
     "Albania protests turn violent",
     "Thousands demand PM Rama resign; police fire tear gas. (Reuters)"),
    (mini_ballot, "TAIPEI · E. ASIA", "CONFIRMED",
     "Taiwan's ruling party gains",
     "Wins 10 of 22 races, takes Taichung; voters back nuclear. (Reuters)"),
    (mini_bank, "INDIANA · USA", "CONFIRMED",
     "Biggest US bank failure in two years",
     "United Fidelity shut; First Citizens takes over. FDIC: $1.83bn. (Reuters)"),
    (mini_aid, "GAZA CITY · MID. EAST", "REPORTED",
     "Strike kills two MSF staff",
     "Two aid workers die in Gaza City; charity toll hits 17. (Reuters)"),
    (mini_cloud, "WASHINGTON · USA", "CONFIRMED",
     "Hackers breach Air Force cloud",
     "Cloud One breached; sensitive data at risk. Cyber Command in. (Reuters)"),
    (mini_volcano, "KAMCHATKA · E. ASIA", "CONFIRMED",
     "Magnitude 6.7 quake hits Kamchatka",
     "Strong quake near Yelizovo; no immediate damage. (Reuters)"),
    (mini_quake, "LOS ANGELES · USA", "CONFIRMED",
     "Magnitude 5 quake rattles LA",
     "Chimney falls in Manhattan Beach; 3 aftershocks. (NBC)"),
]

# stories 12-48, one line each (12-36 from r0, 37-48 new in r1)
ALSO = [
    (12, "Netanyahu offers Eisenkot first turn as PM. (Reuters)", "CONFIRMED"),
    (13, "Spain votes tomorrow; PP leads. (Reuters · SCHEDULED)", "SCHEDULED"),
    (14, "France slips into a technical recession. (Reuters)", "CONFIRMED"),
    (15, "Norse Atlantic bankrupt; flights halted. (Reuters)", "CONFIRMED"),
    (16, "Conservatives win Victoria, end Labor rule. (Reuters)", "CONFIRMED"),
    (17, "Wedding airstrike in Myanmar kills ~20. (AP · REPORTED)", "REPORTED"),
    (18, "Peru rescue helicopter crash kills 8. (AP)", "CONFIRMED"),
    (19, "Kenya cult leader guilty over 123 deaths. (Al Jazeera)", "CONFIRMED"),
    (20, "14 migrants die off the Canary Islands. (Reuters)", "CONFIRMED"),
    (21, "Pakistan, Turkey vow to defend Saudi Arabia. (AP)", "CONFIRMED"),
    (22, "Putin unveils nuclear-powered sub. (Al Jazeera · REPORTED)", "REPORTED"),
    (23, "J-35A stealth jet stars at Zhuhai show. (SCMP)", "CONFIRMED"),
    (24, "Argentina loses Falklands drilling bid. (AP)", "CONFIRMED"),
    (25, "Mexico slams US cartel-reporting hotline. (Euro News)", "CONFIRMED"),
    (26, "Honduras bus crash kills 9, injures 28. (Reuters)", "CONFIRMED"),
    (27, "Karachi collapse toll rises to 8. (AP)", "CONFIRMED"),
    (28, "Utah finishes a perfect 12-0 season. (AP)", "CONFIRMED"),
    (29, "UK benefits services offline after hack. (Reuters)", "CONFIRMED"),
    (30, "WWE star Bronson Reed dies at 38. (AP)", "CONFIRMED"),
    (31, "Belgium halts Google data centre build. (Reuters)", "CONFIRMED"),
    (32, "Canada upholds Quebec symbols ban. (AP)", "CONFIRMED"),
    (33, "Myanmar rejects parts of ICJ ruling. (AP)", "CONFIRMED"),
    (34, "Lebanon seeks to keep UN troops past Dec. (AP)", "CONFIRMED"),
    (35, "Argentina bans central bank money printing. (AP)", "CONFIRMED"),
    (36, "Wall St rallies: S&P +1.6% in short session. (Reuters)", "CONFIRMED"),
    (37, "Greece rescues 41 migrants off Crete; 2 dead. (Reuters)", "CONFIRMED"),
    (38, "Albanese reaches Mexico after Costa Rica bar. (Reuters)", "CONFIRMED"),
    (39, "Eight nations urge PA elections by early 2027. (Reuters)", "CONFIRMED"),
    (40, "Iran rial nears 3 million per dollar. (Reuters)", "CONFIRMED"),
    (41, "France marches draw 44,500, down sharply. (Reuters)", "CONFIRMED"),
    (42, "Australia drops Lyon for NZ Test series. (AP)", "CONFIRMED"),
    (43, "NZ recalls O'Rourke for Australia Tests. (AP)", "CONFIRMED"),
    (44, "Guinea sets up Simandou wealth fund. (Kilambi · REPORTED)", "REPORTED"),
    (45, "Uganda to quit Lubero in DR Congo. (Kilambi · REPORTED)", "REPORTED"),
    (46, "India beats China 3-1 for hockey title. (Hockey India)", "CONFIRMED"),
    (47, "Black Friday online sales hit $13.1bn. (Adobe)", "CONFIRMED"),
    (48, "Korea Post hack exposes 113,855 customers. (Korea JoongAng)", "CONFIRMED"),
]

STATS = [
    ("162", "drones fired at Ukraine overnight"),
    ("10", "killed in Kunar school blast"),
    ("$1.83bn", "FDIC cost of bank failure"),
    ("6.7", "Kamchatka quake magnitude"),
    ("100th", "Macy's parade marches"),
    ("$13.1bn", "Black Friday online sales"),
]

REGIONS = [
    ("N. AMERICA", 7, NAVY2), ("LATIN AMERICA", 6, (122, 62, 32)),
    ("EUROPE", 10, (20, 60, 110)), ("MIDDLE EAST", 7, (140, 60, 30)),
    ("AFRICA", 4, (90, 90, 30)), ("S. & SE ASIA", 5, (15, 107, 92)),
    ("E. ASIA", 4, (40, 90, 130)), ("OCEANIA", 3, (100, 70, 120)),
    ("GLOBAL", 2, (90, 104, 122)),
]

TIMELINE = [
    ("02:00", "Saudi intercepts missile aimed at Riyadh"),
    ("12:00", "KMT holds Taipei as Taiwan votes"),
    ("13:30", "Macy's 100th parade marches"),
    ("17:00", "Protests erupt in Tirana"),
    ("21:43", "Petrol bomb sets officer ablaze"),
]

PINS = [
    (46.7, 24.7), (-74.0, 40.7), (30.5, 50.45), (71.15, 34.87),
    (19.82, 41.33), (121.56, 25.03), (-86.1, 39.8), (34.47, 31.5),
    (-77.0, 38.9), (158.65, 53.0), (-118.25, 34.05),
]

DATE_CHECK = ("Kuwait drone kills 2 Italians (Thu 26) · Houthi hit on Aramco "
              "Jazan refinery (Thu 26) · Storm peaks, 961,000 out (Thu 26) · "
              "Korea rate 3.25% (Thu 26) · EU summit: no deal (Thu 26) · "
              "Putin invited to Florida G20 (Thu 26) · US disables Pacific "
              "Archer (Thu 26) · OPEC+ meets Sunday (Sun 29)")


# --- layout ----------------------------------------------------------------
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # top strip
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((10, 4), "THE WORLD IN ONE DAY", font=garamond(14),
           fill=(255, 255, 255))
    right = "48 STORIES · 9 REGIONS · ALL FROM SATURDAY 28 NOVEMBER 2026"
    d.text((W - 10 - d.textlength(right, font=garamond(14)), 4), right,
           font=garamond(14), fill=GOLD)

    # masthead
    centered(d, 28, "Saturday 28 November 2026", playfair(54), INK)
    centered(d, 88, "Missile aimed at Riyadh shot down · Macy's 100th parade "
                    "marches at last · Record drone night over Ukraine",
             garamond_it(19), RED)
    d.line([10, 112, W - 10, 112], fill=LINE, width=1)

    # stat band
    d.rectangle([10, 118, W - 10, 164], fill=NAVY)
    col_w = (W - 20) // 6
    for i, (num, label) in enumerate(STATS):
        cx = 10 + i * col_w
        centered(d, 122, num, playfair(26), GOLD, cx=cx + col_w // 2)
        lines = wrap(d, label, garamond(11), col_w - 16)
        y = 148
        for line in lines[:2]:
            centered(d, y, line, garamond(11), (235, 235, 225),
                     cx=cx + col_w // 2)
            y += 12
        if i < 5:
            d.line([cx + col_w - 1, 124, cx + col_w - 1, 158],
                   fill=(70, 90, 130), width=1)

    # region chips
    chip_font = garamond(12)
    widths = [int(d.textlength(f"{n} {c}", font=chip_font)) + 16
              for n, c, _ in REGIONS]
    total = sum(widths) + 8 * (len(REGIONS) - 1)
    x = (W - total) // 2
    for (name, count, col), wdt in zip(REGIONS, widths):
        d.rounded_rectangle([x, 170, x + wdt, 188], radius=9, fill=col)
        d.text((x + 8, 173), f"{name} {count}", font=chip_font,
               fill=(255, 255, 255))
        x += wdt + 8

    # UTC timeline
    d.text((10, 192), "THE DAY IN UTC", font=garamond(11), fill=GREY)
    d.line([120, 214, W - 10, 214], fill=SLATE, width=1)
    seg = (W - 10 - 130) // 5
    for i, (t, ev) in enumerate(TIMELINE):
        ex = 130 + i * seg + seg // 2
        d.ellipse([ex - 4, 210, ex + 4, 218], fill=RED)
        centered(d, 196, t, playfair(13), RED, cx=ex)
        lines = wrap(d, ev, garamond(11), seg - 14)
        y = 220
        for line in lines[:2]:
            centered(d, y, line, garamond(11), INK, cx=ex)
            y += 12

    # hero row
    hero_y, art_h = 246, 96
    col_w = (W - 20 - 2 * 10) // 3
    for i, s in enumerate(HEROES):
        hx = 10 + i * (col_w + 10)
        s["art"](d, hx, hero_y, col_w, art_h)
        d.rectangle([hx, hero_y + art_h - 18, hx + col_w, hero_y + art_h],
                    fill=(20, 20, 20))
        centered(d, hero_y + art_h - 15, s["ribbon"], garamond(12),
                 (255, 255, 255), cx=hx + col_w // 2)
        d.ellipse([hx + 4, hero_y + 4, hx + 26, hero_y + 26], fill=RED)
        d.text((hx + 11, hero_y + 6), str(i + 1), font=playfair(15),
               fill=(255, 255, 255))
        y = hero_y + 102
        d.text((hx, y), s["dateline"], font=garamond(11), fill=GREY)
        tag_font = garamond(11)
        tag_w = int(d.textlength(s["tag"], font=tag_font)) + 10
        tag(d, hx + col_w - tag_w, y - 1, s["tag"], TAG_COLORS[s["tag"]],
            font=tag_font)
        y += 16
        lines = wrap(d, s["headline"], playfair(22), col_w)
        y = text_block(d, (hx, y), lines[:2], playfair(22), INK, leading=22)
        y += 2
        lines = wrap(d, s["body"], garamond(13), col_w)
        y = text_block(d, (hx, y), lines[:3], garamond(13), INK, leading=13)
        d.text((hx, y + 1), "WHY IT MATTERS  ", font=garamond(11), fill=RED)
        ww = d.textlength("WHY IT MATTERS  ", font=garamond(11))
        d.text((hx + ww, y + 1), s["why"], font=garamond_it(11), fill=INK)

    # medium grid (2 rows x 4)
    grid_y, cell_w, cell_h = 468, 245, 94
    for idx, (art, dateline, tag_label, headline, body) in enumerate(MEDIUM):
        r, c = divmod(idx, 4)
        cx = 10 + c * (cell_w + 4)
        cy = grid_y + r * (cell_h + 4)
        d.rectangle([cx, cy, cx + cell_w, cy + cell_h], fill=CREAM2)
        art(d, cx, cy, 76, cell_h)
        tx = cx + 82
        d.text((tx, cy + 3), dateline, font=garamond(9), fill=GREY)
        tag_font = garamond(9)
        tag_w = int(d.textlength(tag_label, font=tag_font)) + 10
        tag(d, tx + 163 - tag_w, cy + 2, tag_label, TAG_COLORS[tag_label],
            font=tag_font)
        lines = wrap(d, headline, playfair(15), 163)
        y = text_block(d, (tx, cy + 18), lines[:2], playfair(15), INK,
                       leading=17)
        lines = wrap(d, body, garamond(11), 163)
        text_block(d, (tx, cy + 54), lines[:3], garamond(11), INK,
                   leading=12)
        d.ellipse([cx + 3, cy + 3, cx + 21, cy + 21], fill=RED)
        num = str(idx + 4)
        nw = d.textlength(num, font=playfair(12))
        d.text((cx + 12 - nw / 2, cy + 5), num, font=playfair(12),
               fill=(255, 255, 255))

    # map + also list
    map_x, map_y = 10, 666
    d.text((map_x, map_y), "WHERE IT HAPPENED", font=garamond(12), fill=INK)
    d.text((map_x, map_y + 14), "pins 1–11 match the stories above",
           font=garamond_it(11), fill=GREY)
    draw_dotted_map(d, map_x, map_y + 30, 326, 158)
    for i, (lon, lat) in enumerate(PINS):
        px, py = lonlat_to_xy(lon, lat, map_x, map_y + 30, 326, 158)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        num = str(i + 1)
        nw = d.textlength(num, font=garamond(10))
        d.text((px - nw / 2, py - 6), num, font=garamond(10),
               fill=(255, 255, 255))

    ax = 350
    d.text((ax, map_y), "ALSO ON SATURDAY — 37 MORE DATED STORIES",
           font=garamond(13), fill=INK)
    also_font = garamond(11)
    col2_x = ax + 336
    for j, (n, text, tag_label) in enumerate(ALSO):
        col = 0 if j < 19 else 1
        row = j if j < 19 else j - 19
        x = ax if col == 0 else col2_x
        y = map_y + 18 + row * 12
        d.text((x, y), str(n), font=playfair(11), fill=RED)
        d.text((x + 20, y), text, font=also_font, fill=INK)

    # how sure legend
    d.line([10, 922, W - 10, 922], fill=LINE, width=1)
    d.text((10, 926),
           "HOW SURE:  OFFICIAL = authority record  ·  CONFIRMED = 2+ wires  ·  "
           "REPORTED = 1 outlet  ·  CLAIM = unverified side  ·  SCHEDULED = set for today",
           font=garamond(11), fill=GREY)

    # date check box
    d.rounded_rectangle([10, 942, W - 10, 986], radius=4,
                        outline=RED, width=2)
    d.text((18, 946), "DATE CHECK — big stories NOT from 28 November, left out "
                      "on purpose", font=garamond(12), fill=RED)
    lines = wrap(d, DATE_CHECK, garamond(11), W - 36)
    text_block(d, (18, 960), lines[:2], garamond(11), INK, leading=13)

    # footer
    centered(d, 992, "Every story happened or was first reported on Saturday "
                     "28 November 2026. No speculation shown as fact.",
             garamond(11), GREY)
    centered(d, 1006, "Original vector art & map · Sources: Reuters, AP, AFP, "
                      "BBC, CNN, WSJ, Xinhua, Fox Business, Al Jazeera, SCMP, "
                      "Korea JoongAng Daily, Hockey India, Adobe, Kilambi",
             garamond(10), GREY)
    return img


def main():
    img = render()
    out = os.path.join(WORK, "draft-r1.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
