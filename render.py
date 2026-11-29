#!/usr/bin/env python3
"""Render the news-image entry for 28 November 2026 (r0 draft).

Draws a 1024x1024 information-design broadsheet with PIL and real OFL
fonts (Playfair Display for display type, EB Garamond for body; see
fonts/OFL.txt). Every scene is flat vector art drawn by this program; no
photographs, no bitmap fonts, no heavy strokes on text. Deterministic:
same inputs always produce the same bytes.

Run:  python3 render.py            (writes entry.png beside this file)
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

# --- palette -------------------------------------------------------------
PAPER = (247, 243, 232)      # warm cream
INK = (26, 26, 26)           # near-black text
NAVY = (20, 38, 74)          # dark navy bands
NAVY2 = (28, 52, 96)         # lighter navy
RED = (164, 31, 36)          # accent red
GOLD = (212, 175, 90)        # stat numbers
TEAL = (15, 107, 92)
OCHRE = (183, 121, 31)
SLATE = (90, 104, 122)
CREAM2 = (238, 231, 214)     # panel cream
GREY = (110, 110, 105)       # secondary text
LINE = (200, 192, 172)       # hairlines

# --- fonts ---------------------------------------------------------------
FD = os.path.join(HERE, "fonts")


def playfair(size):
    return ImageFont.truetype(os.path.join(FD, "PlayfairDisplay.ttf"), size)


def garamond(size):
    return ImageFont.truetype(os.path.join(FD, "EBGaramond.ttf"), size)


def garamond_it(size):
    return ImageFont.truetype(os.path.join(FD, "EBGaramond-Italic.ttf"), size)


# --- text helpers --------------------------------------------------------
def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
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
    """Draw lines at xy; returns the y below the last line."""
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
    """Small filled trust tag; returns width used."""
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
# Coarse continent outlines (lon, lat). A dotted map is sampled from these.
CONTINENTS = [
    # North America
    [(-168, 66), (-150, 70), (-140, 70), (-128, 71), (-115, 73), (-100, 73),
     (-95, 80), (-88, 73), (-85, 69), (-78, 62), (-68, 58), (-60, 55),
     (-55, 47), (-60, 44), (-66, 44), (-70, 42), (-74, 39), (-76, 35),
     (-80, 32), (-81, 26), (-84, 30), (-89, 29), (-90, 21), (-94, 17),
     (-97, 16), (-101, 18), (-105, 20), (-110, 23), (-114, 28), (-120, 34),
     (-124, 40), (-124, 48), (-130, 55), (-140, 60), (-152, 58), (-158, 58),
     (-162, 60), (-166, 60)],
    # Greenland
    [(-55, 60), (-45, 60), (-32, 68), (-22, 70), (-20, 76), (-30, 80),
     (-45, 80), (-58, 76), (-60, 70)],
    # South America
    [(-79, 9), (-77, 7), (-72, 3), (-64, 1), (-52, 4), (-50, 0), (-44, -3),
     (-35, -8), (-38, -15), (-40, -22), (-48, -27), (-52, -33), (-58, -35),
     (-62, -41), (-65, -45), (-68, -50), (-70, -54), (-73, -50), (-73, -40),
     (-72, -30), (-72, -20), (-75, -15), (-79, -8), (-81, -3), (-80, 2)],
    # Africa
    [(-17, 15), (-16, 20), (-10, 30), (-6, 34), (0, 36), (10, 37), (12, 33),
     (20, 32), (30, 31), (33, 27), (37, 22), (43, 12), (48, 11), (51, 11),
     (46, 5), (41, -2), (40, -10), (36, -18), (33, -26), (28, -33),
     (20, -35), (16, -30), (13, -22), (12, -17), (13, -10), (9, -1),
     (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 11)],
    # Eurasia
    [(-9, 37), (-9, 43), (-2, 44), (-1, 46), (3, 43), (7, 44), (10, 44),
     (12, 42), (16, 40), (19, 42), (23, 37), (26, 38), (23, 40), (19, 45),
     (14, 45), (8, 48), (5, 53), (8, 57), (10, 59), (18, 56), (21, 58),
     (24, 60), (28, 62), (30, 65), (32, 70), (40, 68), (48, 68), (55, 69),
     (62, 70), (70, 72), (80, 73), (90, 75), (100, 77), (110, 74), (120, 73),
     (130, 72), (140, 72), (150, 70), (160, 70), (170, 67), (178, 65),
     (178, 64), (170, 60), (162, 60), (160, 55), (156, 51), (150, 59),
     (142, 50), (140, 45), (138, 38), (132, 34), (128, 33), (122, 31),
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
    """Equirectangular projection into the map box."""
    return x0 + (lon + 180.0) / 360.0 * w, y0 + (90.0 - lat) / 180.0 * h


def draw_dotted_map(draw, x0, y0, w, h, dot=(90, 107, 82), step=5):
    for gy in range(int(y0) + 2, int(y0 + h) - 1, step):
        for gx in range(int(x0) + 2, int(x0 + w) - 1, step):
            lon = (gx - x0) / w * 360.0 - 180.0
            lat = 90.0 - (gy - y0) / h * 180.0
            if on_land(lon, lat):
                draw.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=dot)


# --- flat vector illustrations (one distinct backdrop per panel) ---------
def hero_riyadh(d, x, y, w, h):
    """Night sky over Riyadh: skyline, intercept burst, missile streak."""
    d.rectangle([x, y, x + w, y + h], fill=(14, 30, 58))
    for sx, sy in [(18, 14), (60, 26), (120, 10), (200, 22), (260, 12),
                   (300, 30), (40, 44), (150, 38), (230, 46), (90, 20)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(220, 220, 200))
    # skyline
    base = y + h - 26
    for bx, bw, bh in [(0, 34, 52), (36, 26, 70), (64, 40, 44), (106, 24, 62),
                       (132, 36, 50), (170, 28, 74), (200, 30, 56),
                       (232, 34, 66), (268, 28, 48), (298, 30, 58)]:
        d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(22, 41, 77))
        for wy in range(base - bh + 8, base - 6, 12):
            for wx in range(bx + 5, bx + bw - 4, 10):
                d.rectangle([x + wx, wy, x + wx + 3, wy + 4], fill=(212, 175, 90))
    # missile streak + intercept burst
    d.line([x + 60, y + 118, x + 205, y + 34], fill=(255, 220, 120), width=3)
    d.line([x + 205, y + 34, x + 240, y + 18], fill=(255, 240, 180), width=2)
    cx, cy = x + 238, y + 22
    for r, col in [(16, (255, 120, 40)), (10, (255, 170, 60)), (5, (255, 235, 160))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    for ang in range(0, 360, 45):
        import math
        dx = math.cos(math.radians(ang)) * 22
        dy = math.sin(math.radians(ang)) * 22
        d.line([cx, cy, cx + dx, cy + dy], fill=(255, 170, 60), width=2)
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(10, 20, 40))


def hero_macys(d, x, y, w, h):
    """Pale morning sky, parade street, giant balloon, crowd."""
    d.rectangle([x, y, x + w, y + h], fill=(207, 227, 238))
    for sx in (14, 90, 170, 250, 300):
        d.ellipse([x + sx, y + 12, x + sx + 26, y + 24], fill=(235, 242, 246))
    # buildings
    for bx, bw, bh, col in [(0, 44, 66, (120, 140, 160)),
                            (46, 36, 84, (96, 118, 142)),
                            (252, 38, 78, (96, 118, 142)),
                            (292, 36, 60, (120, 140, 160))]:
        d.rectangle([x + bx, y + h - 30 - bh, x + bx + bw, y + h - 30], fill=col)
    # balloon: big red oval with white band
    d.ellipse([x + 118, y + 8, x + 212, y + 78], fill=(164, 31, 36))
    d.ellipse([x + 138, y + 8, x + 192, y + 78], fill=(240, 240, 235))
    d.line([x + 140, y + 78, x + 132, y + 104], fill=(90, 90, 90), width=2)
    d.line([x + 190, y + 78, x + 198, y + 104], fill=(90, 90, 90), width=2)
    # street + crowd
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(70, 74, 82))
    d.rectangle([x, y + h - 30, x + w, y + h - 26], fill=(240, 210, 90))
    for i, cx in enumerate(range(12, w - 8, 16)):
        col = [(164, 31, 36), (20, 38, 74), (15, 107, 92), (183, 121, 31)][i % 4]
        d.ellipse([x + cx, y + h - 18, x + cx + 7, y + h - 11], fill=col)
    # confetti
    for cx, cy, col in [(30, 60, RED), (90, 40, GOLD), (250, 55, TEAL),
                        (300, 90, RED), (60, 96, GOLD), (270, 100, (20, 38, 74))]:
        d.rectangle([x + cx, y + cy, x + cx + 4, y + cy + 3], fill=col)


def hero_ukraine(d, x, y, w, h):
    """Dusk sky, drone swarm with trails, city skyline, orange horizon."""
    for i in range(h):
        t = i / max(1, h - 1)
        r = int(43 + (122 - 43) * t)
        g = int(43 + (74 - 43) * t)
        b = int(61 + (43 - 61) * t)
        d.line([x, y + i, x + w, y + i], fill=(r, g, b))
    # drones with trails
    for dx, dy, ln in [(30, 30, 26), (90, 18, 34), (150, 40, 22), (210, 24, 30),
                       (260, 44, 24), (60, 60, 20), (180, 58, 26), (300, 30, 22)]:
        d.line([x + dx - ln, y + dy, x + dx, y + dy], fill=(255, 220, 130), width=2)
        d.ellipse([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2], fill=(255, 240, 200))
    # skyline
    base = y + h - 22
    for bx, bw, bh in [(0, 40, 46), (42, 30, 62), (74, 44, 40), (120, 26, 56),
                       (148, 38, 48), (188, 30, 64), (220, 36, 44),
                       (258, 32, 58), (292, 36, 42)]:
        d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(18, 18, 26))
        for wy in range(base - bh + 8, base - 6, 12):
            d.rectangle([x + bx + 6, wy, x + bx + 9, wy + 4], fill=(255, 190, 90))
    # burst over the city
    cx, cy = x + 240, y + 84
    for r, col in [(14, (255, 110, 30)), (8, (255, 170, 60)), (4, (255, 235, 160))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(14, 14, 20))


def _mini_sky(d, x, y, w, h, bg, sun=(240, 200, 90)):
    d.rectangle([x, y, x + w, y + h], fill=bg)
    d.ellipse([x + w - 22, y + 6, x + w - 8, y + 20], fill=sun)


def mini_school(d, x, y, w, h):
    _mini_sky(d, x, y, w, h, (232, 220, 195))
    d.rectangle([x + 16, y + 52, x + w - 16, y + h - 12], fill=(164, 120, 70))
    d.polygon([(x + 10, y + 54), (x + w // 2, y + 30), (x + w - 10, y + 54)],
              fill=(164, 31, 36))
    d.rectangle([x + w // 2 - 7, y + h - 32, x + w // 2 + 7, y + h - 12],
                fill=(60, 48, 36))
    d.rectangle([x + 22, y + 58, x + 34, y + 70], fill=(207, 227, 238))
    d.rectangle([x + w - 34, y + 58, x + w - 22, y + 70], fill=(207, 227, 238))


def mini_protest(d, x, y, w, h):
    _mini_sky(d, x, y, w, h, (232, 160, 76), sun=(250, 230, 200))
    for i, cx in enumerate(range(8, w - 6, 12)):
        col = [(164, 31, 36), (20, 38, 74), (240, 240, 235)][i % 3]
        d.ellipse([x + cx, y + h - 26, x + cx + 7, y + h - 19], fill=col)
        d.rectangle([x + cx + 2, y + h - 38, x + cx + 4, y + h - 26], fill=col)
    d.rectangle([x + w // 2 - 16, y + 22, x + w // 2 + 16, y + 42], fill=(240, 240, 235))
    d.rectangle([x + w // 2 - 16, y + 22, x + w // 2 + 16, y + 28], fill=(164, 31, 36))
    d.line([x + w // 2 + 16, y + 26, x + w // 2 + 16, y + 52], fill=(90, 90, 90), width=2)


def mini_ballot(d, x, y, w, h):
    _mini_sky(d, x, y, w, h, (207, 232, 226))
    d.rectangle([x + 18, y + 48, x + w - 18, y + h - 12], fill=(20, 38, 74))
    d.rectangle([x + 14, y + 42, x + w - 14, y + 50], fill=(15, 107, 92))
    d.rectangle([x + w // 2 - 12, y + 44, x + w // 2 + 12, y + 48], fill=(20, 38, 74))
    d.line([x + 26, y + 66, x + 34, y + 76], fill=(255, 255, 255), width=3)
    d.line([x + 34, y + 76, x + 52, y + 54], fill=(255, 255, 255), width=3)
    d.rectangle([x + 10, y + 26, x + 30, y + 36], fill=(164, 31, 36))
    d.rectangle([x + 34, y + 26, x + 54, y + 36], fill=(240, 240, 235))


def mini_bank(d, x, y, w, h):
    _mini_sky(d, x, y, w, h, (215, 222, 232))
    d.rectangle([x + 14, y + 40, x + w - 14, y + h - 12], fill=(120, 130, 145))
    d.polygon([(x + 8, y + 42), (x + w // 2, y + 22), (x + w - 8, y + 42)],
              fill=(90, 100, 115))
    for cx in (22, 38, 54, 70):
        d.rectangle([x + cx, y + 48, x + cx + 6, y + h - 12], fill=(240, 240, 235))
    d.rectangle([x + w // 2 - 20, y + h - 34, x + w // 2 + 20, y + h - 22],
                fill=(164, 31, 36))
    d.rectangle([x + w // 2 - 20, y + h - 34, x + w // 2 + 20, y + h - 30],
                fill=(120, 20, 24))


def mini_aid(d, x, y, w, h):
    _mini_sky(d, x, y, w, h, (240, 230, 218))
    d.rectangle([x + 16, y + 56, x + w - 16, y + h - 12], fill=(255, 255, 255))
    d.rectangle([x + 26, y + 44, x + w - 26, y + 58], fill=(255, 255, 255))
    d.rectangle([x + w // 2 - 4, y + 34, x + w // 2 + 4, y + 54], fill=(164, 31, 36))
    d.rectangle([x + w // 2 - 10, y + 40, x + w // 2 + 10, y + 48], fill=(164, 31, 36))
    d.line([x + 8, y + h - 12, x + w - 8, y + h - 12], fill=(120, 120, 110), width=2)


def mini_cloud(d, x, y, w, h):
    _mini_sky(d, x, y, w, h, (219, 233, 245))
    d.ellipse([x + 16, y + 30, x + 44, y + 54], fill=(255, 255, 255))
    d.ellipse([x + 34, y + 22, x + 62, y + 54], fill=(255, 255, 255))
    d.ellipse([x + 54, y + 32, x + 78, y + 54], fill=(255, 255, 255))
    d.rectangle([x + 16, y + 44, x + 78, y + 56], fill=(255, 255, 255))
    for cx in (20, 40, 60):
        d.rectangle([x + cx, y + 66, x + cx + 14, y + h - 12], fill=(90, 104, 122))
        d.rectangle([x + cx + 3, y + 70, x + cx + 11, y + 74], fill=(212, 175, 90))
    d.polygon([(x + w - 16, y + 62), (x + w - 4, y + 62), (x + w - 10, y + 76)],
              fill=(164, 31, 36))


def mini_volcano(d, x, y, w, h):
    _mini_sky(d, x, y, w, h, (221, 214, 232))
    d.polygon([(x + 8, y + h - 12), (x + w // 2, y + 24), (x + w - 8, y + h - 12)],
              fill=(110, 100, 110))
    d.polygon([(x + w // 2 - 10, y + 24), (x + w // 2 + 10, y + 24),
               (x + w // 2 + 4, y + 38), (x + w // 2 - 4, y + 38)],
              fill=(255, 120, 40))
    for i, (sx, sy) in enumerate([(30, 30), (44, 22), (58, 28), (70, 20)]):
        d.ellipse([x + sx, y + sy, x + sx + 10, y + sy + 7], fill=(235, 235, 230))
    d.rectangle([x + 6, y + h - 22, x + w - 6, y + h - 18], fill=(90, 90, 90))
    for i in range(4):
        d.line([x + 8 + i * 18, y + h - 30, x + 16 + i * 18, y + h - 24],
               fill=(164, 31, 36), width=2)


def mini_quake(d, x, y, w, h):
    _mini_sky(d, x, y, w, h, (242, 232, 201))
    d.rectangle([x + 14, y + 34, x + w - 34, y + h - 12], fill=(150, 140, 120))
    d.rectangle([x + 20, y + 40, x + 30, y + 50], fill=(207, 227, 238))
    d.rectangle([x + w - 52, y + 40, x + w - 42, y + 50], fill=(207, 227, 238))
    d.line([x + w - 34, y + 34, x + w - 26, y + 52, x + w - 30, y + 70,
            x + w - 20, y + h - 12], fill=(60, 50, 40), width=3)
    d.line([x + 10, y + h - 26, x + 26, y + h - 18, x + 40, y + h - 30,
            x + 56, y + h - 20, x + 72, y + h - 28], fill=(164, 31, 36), width=2)


# --- story data (from work/research.md) -----------------------------------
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
]

STATS = [
    ("162", "drones fired at Ukraine overnight"),
    ("10", "killed in Kunar school blast"),
    ("$1.83bn", "FDIC cost of bank failure"),
    ("6.7", "Kamchatka quake magnitude"),
    ("100th", "Macy's parade marches"),
    ("600K+", "still without power Friday"),
]

REGIONS = [
    ("N. AMERICA", 6, NAVY2), ("LATIN AMERICA", 5, (122, 62, 32)),
    ("EUROPE", 8, (20, 60, 110)), ("MIDDLE EAST", 5, (140, 60, 30)),
    ("AFRICA", 2, (90, 90, 30)), ("S. & SE ASIA", 4, (15, 107, 92)),
    ("E. ASIA", 3, (40, 90, 130)), ("OCEANIA", 1, (100, 70, 120)),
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
    d.rectangle([0, 0, W, 26], fill=NAVY)
    d.text((10, 5), "THE WORLD IN ONE DAY", font=garamond(14), fill=(255, 255, 255))
    right = "36 STORIES · 9 REGIONS · ALL FROM SATURDAY 28 NOVEMBER 2026"
    d.text((W - 10 - d.textlength(right, font=garamond(14)), 5), right,
           font=garamond(14), fill=GOLD)

    # masthead
    centered(d, 32, "Saturday 28 November 2026", playfair(58), INK)
    centered(d, 100, "Missile aimed at Riyadh shot down · Macy's 100th parade "
                     "marches at last · Record drone night over Ukraine",
             garamond_it(19), RED)
    d.line([10, 128, W - 10, 128], fill=LINE, width=1)

    # stat band
    d.rectangle([10, 134, W - 10, 188], fill=NAVY)
    col_w = (W - 20) // 6
    for i, (num, label) in enumerate(STATS):
        cx = 10 + i * col_w
        centered(d, 140, num, playfair(28), GOLD, cx=cx + col_w // 2)
        lines = wrap(d, label, garamond(12), col_w - 16)
        y = 170
        for line in lines[:2]:
            centered(d, y, line, garamond(12), (235, 235, 225),
                     cx=cx + col_w // 2)
            y += 13
        if i < 5:
            d.line([cx + col_w - 1, 142, cx + col_w - 1, 180],
                   fill=(70, 90, 130), width=1)

    # region chips
    chip_font = garamond(12)
    widths = [int(d.textlength(f"{n} {c}", font=chip_font)) + 16
              for n, c, _ in REGIONS]
    total = sum(widths) + 8 * (len(REGIONS) - 1)
    x = (W - total) // 2
    for (name, count, col), wdt in zip(REGIONS, widths):
        d.rounded_rectangle([x, 194, x + wdt, 214], radius=10, fill=col)
        d.text((x + 8, 197), f"{name} {count}", font=chip_font,
               fill=(255, 255, 255))
        x += wdt + 8

    # UTC timeline
    d.text((10, 214), "THE DAY IN UTC", font=garamond(11), fill=GREY)
    d.line([120, 232, W - 10, 232], fill=SLATE, width=1)
    seg = (W - 10 - 130) // 5
    for i, (t, ev) in enumerate(TIMELINE):
        ex = 130 + i * seg + seg // 2
        d.ellipse([ex - 4, 228, ex + 4, 236], fill=RED)
        centered(d, 214, t, playfair(13), RED, cx=ex)
        lines = wrap(d, ev, garamond(11), seg - 14)
        y = 238
        for line in lines[:2]:
            centered(d, y, line, garamond(11), INK, cx=ex)
            y += 12

    # hero row
    hero_y, hero_h = 264, 240
    col_w = (W - 20 - 2 * 10) // 3
    for i, s in enumerate(HEROES):
        hx = 10 + i * (col_w + 10)
        s["art"](d, hx, hero_y, col_w, 118)
        d.rectangle([hx, hero_y + 118 - 20, hx + col_w, hero_y + 118],
                    fill=(20, 20, 20))
        centered(d, hero_y + 118 - 17, s["ribbon"], garamond(12),
                 (255, 255, 255), cx=hx + col_w // 2)
        num = str(i + 1)
        d.ellipse([hx + 4, hero_y + 4, hx + 26, hero_y + 26], fill=RED)
        d.text((hx + 11, hero_y + 6), num, font=playfair(15),
               fill=(255, 255, 255))
        y = hero_y + 124
        d.text((hx, y), s["dateline"], font=garamond(11), fill=GREY)
        tag_font = garamond(11)
        tag_w = int(d.textlength(s["tag"], font=tag_font)) + 10
        tag(d, hx + col_w - tag_w, y - 1, s["tag"], TAG_COLORS[s["tag"]],
            font=tag_font)
        y += 16
        lines = wrap(d, s["headline"], playfair(23), col_w)
        y = text_block(d, (hx, y), lines[:2], playfair(23), INK, leading=23)
        y += 2
        lines = wrap(d, s["body"], garamond(13), col_w)
        y = text_block(d, (hx, y), lines[:3], garamond(13), INK, leading=14)
        d.text((hx, y + 1), "WHY IT MATTERS  ", font=garamond(11), fill=RED)
        ww = d.textlength("WHY IT MATTERS  ", font=garamond(11))
        d.text((hx + ww, y + 1), s["why"], font=garamond_it(11), fill=INK)

    # medium grid (2 rows x 4)
    grid_y, cell_w, cell_h = 510, 245, 104
    for idx, (art, dateline, tag_label, headline, body) in enumerate(MEDIUM):
        r, c = divmod(idx, 4)
        cx = 10 + c * (cell_w + 4)
        cy = grid_y + r * (cell_h + 6)
        d.rectangle([cx, cy, cx + cell_w, cy + cell_h], fill=CREAM2)
        art(d, cx, cy, 76, cell_h)
        tx = cx + 82
        d.text((tx, cy + 4), dateline, font=garamond(9), fill=GREY)
        tag_font = garamond(9)
        tag_w = int(d.textlength(tag_label, font=tag_font)) + 10
        tag(d, tx + 163 - tag_w, cy + 3, tag_label, TAG_COLORS[tag_label],
            font=tag_font)
        lines = wrap(d, headline, playfair(15), 163)
        y = text_block(d, (tx, cy + 20), lines[:2], playfair(15), INK,
                       leading=17)
        lines = wrap(d, body, garamond(11), 163)
        text_block(d, (tx, y + 2), lines[:3], garamond(11), INK, leading=13)
        d.ellipse([cx + 3, cy + 3, cx + 21, cy + 21], fill=RED)
        num = str(idx + 4)
        nw = d.textlength(num, font=playfair(12))
        d.text((cx + 12 - nw / 2, cy + 5), num, font=playfair(12),
               fill=(255, 255, 255))

    # map + also list
    map_x, map_y = 10, 730
    d.text((map_x, map_y), "WHERE IT HAPPENED", font=garamond(12), fill=INK)
    d.text((map_x, map_y + 15), "pins 1–11 match the stories above",
           font=garamond_it(11), fill=GREY)
    draw_dotted_map(d, map_x, map_y + 32, 326, 158)
    for i, (lon, lat) in enumerate(PINS):
        px, py = lonlat_to_xy(lon, lat, map_x, map_y + 32, 326, 158)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        num = str(i + 1)
        nw = d.textlength(num, font=garamond(10))
        d.text((px - nw / 2, py - 6), num, font=garamond(10),
               fill=(255, 255, 255))

    ax = 350
    d.text((ax, map_y), "ALSO ON SATURDAY — 25 MORE DATED STORIES",
           font=garamond(13), fill=INK)
    also_font = garamond(11)
    col2_x = ax + 336
    for j, (n, text, tag_label) in enumerate(ALSO):
        col = 0 if j < 13 else 1
        row = j if j < 13 else j - 13
        x = ax if col == 0 else col2_x
        y = map_y + 22 + row * 13
        num = f"{n}"
        d.text((x, y), num, font=playfair(11), fill=RED)
        d.text((x + 20, y), text, font=also_font, fill=INK)

    # how sure legend
    d.line([10, 928, W - 10, 928], fill=LINE, width=1)
    d.text((10, 932),
           "HOW SURE:  OFFICIAL = authority record  ·  CONFIRMED = 2+ wires  ·  "
           "REPORTED = 1 outlet  ·  CLAIM = unverified side  ·  SCHEDULED = set for today",
           font=garamond(11), fill=GREY)

    # date check box
    d.rounded_rectangle([10, 950, W - 10, 996], radius=4,
                        outline=RED, width=2)
    d.text((18, 954), "DATE CHECK — big stories NOT from 28 November, left out "
                      "on purpose", font=garamond(12), fill=RED)
    lines = wrap(d, DATE_CHECK, garamond(11), W - 36)
    text_block(d, (18, 970), lines[:2], garamond(11), INK, leading=13)

    # footer
    centered(d, 1002, "Every story happened or was first reported on Saturday "
                      "28 November 2026. No speculation shown as fact.",
             garamond(11), GREY)
    centered(d, 1014, "Original vector art & map · Sources: Reuters, AP, AFP, "
                      "BBC, CNN, WSJ, Xinhua, Fox Business, Al Jazeera, SCMP",
             garamond(10), GREY)
    return img


def main():
    img = render()
    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
