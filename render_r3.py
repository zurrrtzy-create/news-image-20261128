#!/usr/bin/env python3
"""Render the news-image entry for 28 November 2026 (r3 polish pass).

48 dated stories, 9 regions. Identical layout and identical text to r2
(same masthead, stat band, chips, timeline, heroes, medium grid, dotted
map, "also" list, HOW SURE legend, DATE CHECK box, sources footer) — only
the finish changes: dithered gradients with no banding, softer multi-stop
glows, soft drop shadows under panels, anti-aliased round shapes, balanced
grain, a gentle vignette and a consistent top light. A final print pass.

Drawn with PIL and real OFL fonts only (Playfair Display for display type,
EB Garamond for body; see fonts/OFL.txt). No photographs, no bitmap fonts,
and no stroke or outline on any text. Deterministic: same inputs, same
bytes (fixed random seeds, no timestamps).

Run:  python3 render_r3.py     (writes ../work/draft-r3.png)
"""

import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageFilter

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


# --- text helpers (identical behaviour to r2) ----------------------------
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


# --- polished art helpers ------------------------------------------------
def _noise_tile():
    """256x256 tile of near-neutral grey (127..129) for +-1 dither."""
    rnd = random.Random(7)
    tile = Image.new("RGB", (256, 256))
    px = tile.load()
    for yy in range(256):
        for xx in range(256):
            v = 127 + rnd.randrange(3)
            px[xx, yy] = (v, v, v)
    return tile


_NOISE = None


def dither_region(img, x, y, w, h):
    """Break gradient banding with a +-1 deterministic dither."""
    global _NOISE
    if _NOISE is None:
        _NOISE = _noise_tile()
    region = img.crop((x, y, x + w, y + h)).convert("RGB")
    tile = Image.new("RGB", (w, h))
    for ty in range(0, h, 256):
        for tx in range(0, w, 256):
            tile.paste(_NOISE, (tx, ty))
    img.paste(ImageChops.add(region, tile, 1.0, -128), (x, y))


def vgrad(img, x, y, w, h, top, bottom):
    """Vertical gradient, top colour to bottom colour, smoothed with a
    bicubic strip resize and a +-1 dither so shallow skies never band."""
    strip = Image.new("RGB", (1, h))
    px = strip.load()
    for i in range(h):
        t = i / max(1, h - 1)
        px[0, i] = tuple(int(round(top[c] + (bottom[c] - top[c]) * t))
                         for c in range(3))
    strip = strip.resize((w, h), Image.BICUBIC)
    img.paste(strip, (x, y))
    dither_region(img, x, y, w, h)


def vgrad3(img, x, y, w, h, top, mid, bottom):
    """Three-stop vertical gradient (mid colour at 55% height)."""
    hm = int(h * 0.55)
    vgrad(img, x, y, w, hm, top, mid)
    vgrad(img, x, y + hm, w, h - hm, mid, bottom)


def soft(img, fn, blur):
    """Draw fn on a transparent overlay, blur it, composite it in."""
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    fn(od)
    ov = ov.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(ov)


def glow(img, cx, cy, r, colour, alpha=170, blur=None):
    """Soft radial glow in three concentric stops: a wide faint halo, a
    mid ring, and a bright core — a smooth falloff, never a hard disc."""
    stops = [(1.0, 0.35), (0.62, 0.65), (0.34, 1.0)]
    for frac, a_frac in stops:
        rr = max(2, int(r * frac))

        def _draw(od, rr=rr, a=int(alpha * a_frac)):
            od.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                       fill=colour + (a,))
        soft(img, _draw, blur if blur is not None else max(2, rr // 2))


def drop_shadow(img, x, y, w, h, radius=4, alpha=64, dy=3):
    """Soft shadow cast under a panel: blurred dark shape, offset down."""
    def _draw(od):
        od.rounded_rectangle([x, y + dy, x + w, y + h + dy], radius=radius,
                             fill=(18, 18, 24, alpha))
    soft(img, _draw, 4)


def aa_ellipse(img, box, fill):
    """Anti-aliased ellipse: drawn at 3x on a tile, downscaled with
    LANCZOS, then pasted — smooth edges on moons, balloons, suns."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    tile = Image.new("RGBA", (w * 3, h * 3), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.ellipse([0, 0, w * 3 - 1, h * 3 - 1], fill=fill)
    tile = tile.resize((w, h), Image.LANCZOS)
    img.alpha_composite(tile, (x0, y0))


def soften_region(img, x, y, w, h, radius=0.6, blend=0.45):
    """Gently soften one art region (kills leftover jaggies) by blending
    it with a lightly blurred copy of itself. Art only — never text."""
    region = img.crop((x, y, x + w, y + h))
    blurred = region.filter(ImageFilter.GaussianBlur(radius))
    img.paste(Image.blend(region, blurred, blend), (x, y))


def speckle(img, x, y, w, h, seed, n, colours, size=1):
    """Deterministic grain / texture speckle inside a box."""
    rnd = random.Random(seed)
    d = ImageDraw.Draw(img)
    for _ in range(n):
        px = x + rnd.randrange(w)
        py = y + rnd.randrange(h)
        d.ellipse([px, py, px + size, py + size], fill=rnd.choice(colours))


def lit_windows(d, x, y, w, h, cols, rows, lit, seed, lit_cols=None):
    """Window grid for a facade; `lit` is the fraction of windows lit."""
    rnd = random.Random(seed)
    lit_cols = lit_cols or [(255, 196, 110), (255, 220, 150), (255, 176, 80)]
    cw, ch = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            wx = x + c * cw + cw * 0.22
            wy = y + r * ch + ch * 0.22
            ww, wh = cw * 0.56, ch * 0.56
            if rnd.random() < lit:
                d.rectangle([wx, wy, wx + ww, wy + wh],
                            fill=rnd.choice(lit_cols))
            else:
                d.rectangle([wx, wy, wx + ww, wy + wh],
                            fill=(38, 48, 66))

# --- world map -----------------------------------------------------------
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


def draw_dotted_map(img, x0, y0, w, h, step=5):
    """Ocean gradient with faint graticule, land as sand-coloured dots.
    The ocean gradient is dithered so the deep teal never bands."""
    d = ImageDraw.Draw(img)
    vgrad(img, x0, y0, w, h, (26, 74, 92), (64, 118, 132))
    def _grat(od):
        for k in range(1, 12):
            gx = x0 + k * w / 12
            od.line([gx, y0, gx, y0 + h], fill=(255, 255, 255, 14), width=1)
        for k in range(1, 6):
            gy = y0 + k * h / 6
            od.line([x0, gy, x0 + w, gy], fill=(255, 255, 255, 14), width=1)
    soft(img, _grat, 1)
    rnd = random.Random(77)
    d = ImageDraw.Draw(img)
    for gy in range(int(y0) + 2, int(y0 + h) - 1, step):
        for gx in range(int(x0) + 2, int(x0 + w) - 1, step):
            lon = (gx - x0) / w * 360.0 - 180.0
            lat = 90.0 - (gy - y0) / h * 180.0
            if on_land(lon, lat):
                shade = rnd.choice([(226, 214, 186), (214, 200, 168),
                                    (236, 226, 200)])
                d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=shade)

# --- hero illustrations (same scenes as r2, polished finish) ------------
def hero_riyadh(img, x, y, w, h):
    """Night over Riyadh: dithered gradient sky, stars, layered skyline
    with lit windows, a Kingdom-Centre-style tower, missile streak and
    intercept burst with smoke and haze. The moon is anti-aliased and the
    burst glow falls off in three soft stops."""
    d = ImageDraw.Draw(img)
    vgrad(img, x, y, w, h, (7, 16, 40), (34, 56, 96))
    # stars, varying brightness
    rnd = random.Random(11)
    for _ in range(46):
        sx = x + rnd.randrange(w)
        sy = y + rnd.randrange(52)
        b = rnd.choice([(200, 205, 220), (235, 235, 220), (170, 180, 205)])
        r = 1 if rnd.random() < 0.8 else 2
        d.ellipse([sx, sy, sx + r, sy + r], fill=b)
    # pale moon with halo, upper left — anti-aliased disc
    glow(img, x + 34, y + 16, 12, (220, 228, 240), alpha=90, blur=6)
    aa_ellipse(img, [x + 28, y + 10, x + 40, y + 22], (232, 236, 242))
    d.ellipse([x + 32, y + 12, x + 40, y + 22], fill=(20, 34, 66))
    # far skyline, hazier and lighter
    base = y + h - 18
    far = [(0, 30), (34, 44), (66, 26), (98, 38), (128, 30), (158, 42),
           (190, 28), (220, 36), (252, 26), (284, 40), (310, 30)]
    for bx, bh in far:
        d.rectangle([x + bx, base - bh, x + bx + 30, base],
                    fill=(24, 42, 78))
    lit_windows(d, x, base - 44, w, 44, 22, 4, 0.35, seed=21)
    # haze band above the far skyline, softened in two steps
    def _haze(od):
        od.rectangle([x, base - 50, x + w, base - 40],
                     fill=(140, 160, 200, 26))
    soft(img, _haze, 3)
    def _haze2(od):
        od.rectangle([x, base - 44, x + w, base - 38],
                     fill=(150, 168, 205, 18))
    soft(img, _haze2, 2)
    # near skyline, darker, with a tall tower and an arched opening
    near = [(8, 46), (44, 58), (82, 40), (120, 54), (158, 44), (196, 60),
            (232, 46), (268, 52), (300, 42)]
    for bx, bh in near:
        d.rectangle([x + bx, base - bh, x + bx + 30, base],
                    fill=(11, 20, 40))
    lit_windows(d, x, base - 60, w, 60, 24, 5, 0.45, seed=31)
    # tower with parabolic arch (Kingdom Centre style) at right
    tx = x + 236
    d.rectangle([tx, base - 74, tx + 26, base], fill=(11, 20, 40))
    d.polygon([(tx + 4, base - 74), (tx + 13, base - 52), (tx + 22, base - 74)],
              fill=(34, 56, 96))
    d.rectangle([tx + 2, base - 78, tx + 24, base - 74], fill=(11, 20, 40))
    # missile streak rising to the burst, with glow
    def _streak(od):
        od.line([x + 46, y + h - 22, x + int(w * 0.70), y + 20],
                fill=(255, 214, 110, 220), width=5)
    soft(img, _streak, 2)
    d.line([x + 46, y + h - 22, x + int(w * 0.70), y + 20],
           fill=(255, 236, 170), width=2)
    # intercept burst: layered multi-stop glow, core, sparks, smoke
    cx, cy = x + int(w * 0.72), y + 18
    glow(img, cx, cy, 22, (255, 140, 50), alpha=150, blur=8)
    glow(img, cx, cy, 10, (255, 200, 90), alpha=200, blur=4)
    aa_ellipse(img, [cx - 5, cy - 5, cx + 5, cy + 5], (255, 244, 200))
    rnd = random.Random(41)
    for _ in range(10):
        ang = rnd.uniform(0, 360)
        ln = rnd.uniform(10, 24)
        dx = math.cos(math.radians(ang)) * ln
        dy = math.sin(math.radians(ang)) * ln
        d.line([cx, cy, cx + dx, cy + dy], fill=(255, 180, 70), width=1)
    def _smoke(od):
        od.ellipse([cx - 26, cy + 2, cx - 6, cy + 14],
                   fill=(120, 120, 130, 110))
        od.ellipse([cx + 4, cy + 8, cx + 26, cy + 20],
                   fill=(100, 100, 112, 90))
    soft(img, _smoke, 3)
    # foreground rooftops, antennas, water tanks
    d.rectangle([x, base, x + w, y + h], fill=(8, 14, 30))
    for bx in (20, 120, 210, 290):
        d.rectangle([x + bx, base - 6, x + bx + 14, base], fill=(14, 22, 42))
        d.line([x + bx + 7, base - 14, x + bx + 7, base - 6],
               fill=(60, 70, 90), width=1)
    speckle(img, x, y, w, h, 51, 60, [(90, 100, 130), (60, 70, 100)], 1)


def hero_macys(img, x, y, w, h):
    """Cold bright morning on the parade route: dithered gradient sky,
    soft clouds, detailed facades, a shaded balloon with ropes and
    handlers, crowd and confetti on the street. The balloon is drawn
    anti-aliased and its shading falls off softly."""
    d = ImageDraw.Draw(img)
    vgrad(img, x, y, w, h, (186, 216, 236), (238, 244, 246))
    # soft morning clouds
    def _clouds(od):
        for cx, cy, rw, rh in [(40, 14, 34, 8), (150, 10, 44, 9),
                               (250, 18, 38, 8), (300, 8, 26, 6),
                               (95, 24, 30, 7)]:
            od.ellipse([x + cx, y + cy, x + cx + rw, y + cy + rh],
                       fill=(255, 255, 255, 200))
    soft(img, _clouds, 3)
    # facades left and right, with window grids, cornices, awnings
    facades = [(0, 40, 52, (148, 128, 104)), (44, 32, 68, (122, 108, 128)),
               (252, 34, 62, (126, 112, 130)), (288, 32, 48, (150, 130, 106))]
    for bx, bw, bh, col in facades:
        by = y + h - 22 - bh
        d.rectangle([x + bx, by, x + bx + bw, y + h - 22], fill=col)
        d.rectangle([x + bx, by, x + bx + bw, by + 4], fill=(90, 84, 76))
        lit_windows(d, x + bx + 3, by + 8, bw - 6, bh - 12, 3,
                    max(2, bh // 14), 0.30, seed=61 + bx,
                    lit_cols=[(255, 214, 140), (210, 225, 240)])
        if bx < 100:
            d.rectangle([x + bx + 4, y + h - 34, x + bx + bw - 4, y + h - 28],
                        fill=(164, 31, 36))
    # bare winter trees between the buildings
    for tx in (86, 232):
        d.line([x + tx, y + h - 44, x + tx, y + h - 22], fill=(70, 58, 46),
               width=2)
        for dx, dy in [(-8, -8), (0, -12), (8, -8), (-5, -16), (5, -14)]:
            d.line([x + tx, y + h - 44, x + tx + dx, y + h - 44 + dy],
                   fill=(70, 58, 46), width=1)
    # street with perspective, crosswalk, centre line
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(64, 68, 78))
    d.rectangle([x, y + h - 22, x + w, y + h - 19], fill=(96, 100, 110))
    for i in range(6):
        sx = x + 8 + i * 54
        d.rectangle([sx, y + h - 12, sx + 26, y + h - 8],
                    fill=(235, 235, 228))
    # balloon: anti-aliased red sphere with white band, soft shading
    bx0, by0, bx1, by1 = x + 118, y + 4, x + 206, y + 60
    aa_ellipse(img, [bx0, by0, bx1, by1], (178, 38, 42))
    def _shade(od):
        od.ellipse([bx0 + 34, by0 + 22, bx1 + 6, by1 + 8],
                   fill=(110, 18, 24, 160))
        od.ellipse([bx0 + 8, by0 + 2, bx0 + 40, by0 + 26],
                   fill=(255, 255, 255, 120))
    soft(img, _shade, 4)
    aa_ellipse(img, [bx0 + 18, by0, bx1 - 18, by1], (240, 240, 235))
    aa_ellipse(img, [bx0 + 30, by0 + 4, bx1 - 30, by1 - 4], (178, 38, 42))
    for rx in (138, 186):
        d.line([x + rx, y + 60, x + rx - 6, y + 78], fill=(80, 80, 80),
               width=2)
    # handlers: small dark figures holding the ropes
    for hx in (128, 136, 178, 186):
        d.ellipse([x + hx, y + 76, x + hx + 6, y + 82], fill=(30, 30, 34))
        d.rectangle([x + hx + 1, y + 82, x + hx + 5, y + h],
                    fill=(30, 30, 34))
    # crowd along the kerbs, varied coats, a few phones up
    rnd = random.Random(71)
    for i, cx in enumerate(range(6, w - 8, 12)):
        col = rnd.choice([RED, NAVY, TEAL, OCHRE, (60, 60, 70),
                          (120, 40, 60)])
        d.ellipse([x + cx, y + h - 14, x + cx + 7, y + h - 7], fill=col)
        if i % 5 == 0:
            d.rectangle([x + cx + 2, y + h - 20, x + cx + 5, y + h - 17],
                        fill=(220, 225, 235))
    # confetti drifting
    for cx, cy, col in [(28, 44, RED), (84, 30, GOLD), (248, 42, TEAL),
                        (296, 66, RED), (56, 72, GOLD), (268, 74, NAVY),
                        (120, 84, (220, 120, 60)), (210, 88, TEAL)]:
        d.rectangle([x + cx, y + cy, x + cx + 4, y + cy + 3], fill=col)


def hero_ukraine(img, x, y, w, h):
    """Dusk over Kyiv: dithered three-stop sky, low sun glow, layered
    skyline with lit windows, drone swarm with trails and lights, horizon
    explosions with smoke, searchlight beams. The sun disc and explosion
    cores are anti-aliased; the glows fall off in soft stops."""
    d = ImageDraw.Draw(img)
    vgrad3(img, x, y, w, h, (36, 36, 68), (108, 66, 84), (224, 122, 58))
    # low sun glow on the horizon, left of centre
    glow(img, x + 90, y + h - 20, 26, (255, 170, 80), alpha=140, blur=10)
    aa_ellipse(img, [x + 82, y + h - 30, x + 98, y + h - 14],
               (255, 214, 140))
    # dark cloud streaks
    def _clouds(od):
        for cx, cy, rw in [(20, 12, 70), (150, 8, 90), (260, 20, 60),
                           (90, 26, 80)]:
            od.ellipse([x + cx, y + cy, x + cx + rw, y + cy + 6],
                       fill=(52, 44, 70, 150))
    soft(img, _clouds, 3)
    # far skyline, hazy purple
    base = y + h - 16
    far = [(0, 26), (36, 36), (72, 24), (108, 32), (144, 26), (180, 38),
           (216, 28), (252, 34), (288, 26)]
    for bx, bh in far:
        d.rectangle([x + bx, base - bh, x + bx + 34, base],
                    fill=(74, 56, 74))
    lit_windows(d, x, base - 38, w, 38, 22, 3, 0.30, seed=81,
                lit_cols=[(255, 190, 100), (255, 220, 150)])
    # near skyline, near-black, one jagged damaged top
    near = [(10, 40), (48, 54), (86, 34), (124, 48), (162, 42), (200, 56),
            (238, 38), (276, 50), (308, 36)]
    for bx, bh in near:
        d.rectangle([x + bx, base - bh, x + bx + 32, base],
                    fill=(16, 16, 24))
    d.polygon([(x + 200, base - 56), (x + 208, base - 64), (x + 214, base - 56),
               (x + 222, base - 62), (x + 232, base - 56)],
              fill=(16, 16, 24))
    lit_windows(d, x, base - 56, w, 56, 24, 4, 0.40, seed=91,
                lit_cols=[(255, 190, 90), (255, 210, 130)])
    # searchlight beams fanning up from the rooftops
    def _beams(od):
        od.polygon([(x + 60, base), (x + 30, y + 6), (x + 44, y + 6)],
                   fill=(255, 244, 200, 36))
        od.polygon([(x + 280, base), (x + 300, y + 10), (x + 312, y + 10)],
                   fill=(255, 244, 200, 30))
    soft(img, _beams, 2)
    # drone swarm: small dark crosses with lights and faint trails
    drones = [(28, 22, 22), (84, 12, 28), (140, 30, 18), (196, 16, 24),
              (244, 32, 20), (56, 44, 16), (168, 42, 20), (284, 22, 18),
              (120, 8, 14), (230, 48, 14)]
    for dx, dy, ln in drones:
        def _trail(od, dx=dx, dy=dy, ln=ln):
            od.line([x + dx - ln, y + dy, x + dx, y + dy],
                    fill=(255, 220, 130, 170), width=2)
        soft(img, _trail, 1)
        d.line([x + dx - 3, y + dy, x + dx + 3, y + dy], fill=(20, 20, 26),
               width=2)
        d.line([x + dx, y + dy - 3, x + dx, y + dy + 3], fill=(20, 20, 26),
               width=2)
        d.ellipse([x + dx - 1, y + dy - 1, x + dx + 1, y + dy + 1],
                  fill=(255, 80, 60))
    # horizon explosion, right side, with smoke column
    cx, cy = x + int(w * 0.74), y + int(h * 0.74)
    glow(img, cx, cy, 18, (255, 120, 40), alpha=170, blur=7)
    glow(img, cx, cy, 8, (255, 200, 100), alpha=200, blur=3)
    aa_ellipse(img, [cx - 4, cy - 4, cx + 4, cy + 4], (255, 240, 200))
    def _smoke(od):
        od.ellipse([cx - 8, cy - 22, cx + 10, cy - 2],
                   fill=(60, 50, 56, 150))
        od.ellipse([cx - 4, cy - 34, cx + 12, cy - 16],
                   fill=(70, 58, 64, 120))
    soft(img, _smoke, 3)
    # small secondary flash, left horizon
    glow(img, x + 40, base - 4, 8, (255, 150, 60), alpha=150, blur=4)
    # foreground ground, scattered embers
    d.rectangle([x, base, x + w, y + h], fill=(12, 12, 18))
    for ex in (70, 150, 260, 310):
        d.ellipse([x + ex, y + h - 6, x + ex + 3, y + h - 3],
                  fill=(255, 150, 60))

# --- medium illustrations (same scenes as r2, polished finish) -----------
def _mini_sky(img, x, y, w, h, top, bottom):
    vgrad(img, x, y, w, h, top, bottom)


def mini_school(img, x, y, w, h):
    """Warm afternoon at a village school: hazy sky, brick building with
    tiled roof, framed windows, flag, trees and a dirt path."""
    d = ImageDraw.Draw(img)
    _mini_sky(img, x, y, w, h, (238, 226, 196), (244, 214, 170))
    glow(img, x + w - 14, y + 10, 10, (255, 220, 140), alpha=120, blur=4)
    # trees flanking the building
    for tx, th in [(6, 26), (w - 12, 22)]:
        d.line([x + tx + 3, y + h - 34, x + tx + 3, y + h - 12],
               fill=(90, 70, 50), width=2)
        d.ellipse([x + tx - 3, y + h - 52, x + tx + 9, y + h - 34],
                  fill=(96, 128, 74))
        d.ellipse([x + tx - 1, y + h - 48, x + tx + 7, y + h - 36],
                  fill=(118, 150, 88))
    # brick building with tile lines and grain
    d.rectangle([x + 14, y + 48, x + w - 14, y + h - 10], fill=(168, 122, 74))
    speckle(img, x + 14, y + 48, w - 28, h - 58, 101, 90,
            [(150, 108, 62), (186, 140, 90)], 1)
    d.polygon([(x + 8, y + 50), (x + w // 2, y + 26), (x + w - 8, y + 50)],
              fill=(146, 44, 38))
    for i in range(5):
        d.line([x + 12 + i * 12, y + 46 - i, x + 12 + i * 12, y + 50],
               fill=(120, 34, 30), width=1)
    # windows with white frames, warm interiors, one with curtain
    for wx in (20, w - 30):
        d.rectangle([x + wx, y + 54, x + wx + 10, y + 64],
                    fill=(240, 240, 232))
        d.rectangle([x + wx + 1, y + 55, x + wx + 9, y + 63],
                    fill=(255, 214, 140))
        d.line([x + wx + 5, y + 55, x + wx + 5, y + 63],
               fill=(240, 240, 232), width=1)
    # door with step and a small flag on the roof
    d.rectangle([x + w // 2 - 6, y + h - 28, x + w // 2 + 6, y + h - 10],
                fill=(58, 46, 34))
    d.line([x + w // 2 + 12, y + 26, x + w // 2 + 12, y + 48],
           fill=(80, 80, 80), width=1)
    d.polygon([(x + w // 2 + 12, y + 26), (x + w // 2 + 22, y + 30),
               (x + w // 2 + 12, y + 34)], fill=RED)
    # dirt path with stones
    d.polygon([(x + w // 2 - 8, y + h - 10), (x + w // 2 + 8, y + h - 10),
               (x + w // 2 + 12, y + h), (x + w // 2 - 12, y + h)],
              fill=(206, 184, 148))
    speckle(img, x, y + h - 12, w, 12, 111, 24, [(180, 158, 122)], 1)


def mini_protest(img, x, y, w, h):
    """Dusk protest: orange haze, distant blocks, dense crowd with raised
    arms and placards, drifting smoke."""
    d = ImageDraw.Draw(img)
    _mini_sky(img, x, y, w, h, (232, 158, 74), (244, 196, 120))
    glow(img, x + w // 2, y + 12, 14, (255, 220, 160), alpha=110, blur=6)
    # distant city blocks
    for bx, bw, bh in [(0, 18, 26), (20, 16, 34), (40, 20, 24),
                       (58, 18, 30)]:
        d.rectangle([x + bx, y + h - 30 - bh, x + bx + bw, y + h - 30],
                    fill=(150, 96, 66))
        for wy in range(y + h - 30 - bh + 5, y + h - 34, 9):
            d.rectangle([x + bx + 4, wy, x + bx + 7, wy + 4],
                        fill=(255, 210, 130))
    # smoke drifting across the crowd
    def _smoke(od):
        od.ellipse([x + 8, y + 34, x + 34, y + 48], fill=(200, 190, 180, 90))
        od.ellipse([x + 44, y + 28, x + 68, y + 42], fill=(200, 190, 180, 80))
    soft(img, _smoke, 4)
    # crowd: layered heads and shoulders, raised arms, placards
    rnd = random.Random(121)
    for i, cx in enumerate(range(4, w - 4, 9)):
        col = rnd.choice([(30, 30, 36), (60, 40, 44), (24, 48, 74),
                          (120, 40, 40), (70, 70, 78)])
        d.ellipse([x + cx, y + h - 34, x + cx + 8, y + h - 26], fill=col)
        d.rectangle([x + cx - 1, y + h - 26, x + cx + 9, y + h - 12],
                    fill=(52, 44, 48))
        if i % 3 == 0:
            d.line([x + cx + 7, y + h - 28, x + cx + 12, y + h - 40],
                   fill=(52, 44, 48), width=2)
    # two placards on sticks
    d.rectangle([x + 12, y + 18, x + 34, y + 34], fill=(240, 240, 235))
    d.rectangle([x + 12, y + 18, x + 34, y + 24], fill=RED)
    d.line([x + 34, y + 22, x + 34, y + 46], fill=(90, 90, 90), width=2)
    d.rectangle([x + 46, y + 24, x + 64, y + 38], fill=(240, 240, 235))
    d.line([x + 46, y + 28, x + 46, y + 50], fill=(90, 90, 90), width=2)
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(90, 72, 58))


def mini_ballot(img, x, y, w, h):
    """Polling station interior: warm wall, curtained booth, ballot box
    with a slot and a big check, small flag on the wall."""
    d = ImageDraw.Draw(img)
    _mini_sky(img, x, y, w, h, (216, 232, 226), (238, 238, 230))
    # wall shadow and floor
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(196, 188, 172))
    d.rectangle([x, y + h - 18, x + w, y + h - 16], fill=(150, 144, 128))
    # small flag on the wall
    d.rectangle([x + 8, y + 22, x + 26, y + 31], fill=RED)
    d.rectangle([x + 30, y + 22, x + 48, y + 31], fill=(240, 240, 235))
    d.line([x + 48, y + 24, x + 48, y + 40], fill=(90, 90, 90), width=1)
    # voting booth with curtain folds
    d.rectangle([x + 50, y + 26, x + w - 8, y + h - 16], fill=(30, 52, 96))
    for i in range(4):
        cx = x + 54 + i * 5
        d.line([cx, y + 28, cx, y + h - 18], fill=(22, 40, 76), width=2)
    d.rectangle([x + 50, y + 26, x + w - 8, y + 32], fill=TEAL)
    # ballot box on a table, with slot and check mark
    d.rectangle([x + 12, y + 52, x + w - 18, y + h - 16], fill=(104, 88, 70))
    d.rectangle([x + 16, y + 40, x + w - 22, y + 54], fill=NAVY)
    d.rectangle([x + 14, y + 34, x + w - 20, y + 42], fill=TEAL)
    d.rectangle([x + w // 2 - 10, y + 36, x + w // 2 + 10, y + 40],
                fill=(20, 26, 40))
    d.line([x + 24, y + 62, x + 31, y + 71], fill=(255, 255, 255), width=3)
    d.line([x + 31, y + 71, x + 50, y + 50], fill=(255, 255, 255), width=3)
    # a ballot paper half out of the slot
    d.polygon([(x + w // 2 - 4, y + 30), (x + w // 2 + 6, y + 28),
               (x + w // 2 + 4, y + 38), (x + w // 2 - 6, y + 38)],
              fill=(250, 250, 244))


def mini_bank(img, x, y, w, h):
    """Overcast day at a bank: grey-blue sky, classical facade with
    pediment, fluted columns, steps, dark doorway, bare branch."""
    d = ImageDraw.Draw(img)
    _mini_sky(img, x, y, w, h, (196, 206, 220), (222, 226, 232))
    def _clouds(od):
        for cx, cy, rw in [(4, 8, 34), (36, 4, 30), (52, 14, 24)]:
            od.ellipse([x + cx, y + cy, x + cx + rw, y + cy + 7],
                       fill=(255, 255, 255, 170))
    soft(img, _clouds, 2)
    # pediment with dentil line
    d.polygon([(x + 6, y + 40), (x + w // 2, y + 20), (x + w - 6, y + 40)],
              fill=(88, 98, 114))
    d.polygon([(x + 14, y + 38), (x + w // 2, y + 26), (x + w - 14, y + 38)],
              fill=(104, 114, 130))
    aa_ellipse(img, [x + w // 2 - 5, y + 28, x + w // 2 + 5, y + 38],
               (212, 175, 90))
    # columns with capitals and fluting
    d.rectangle([x + 10, y + 40, x + w - 10, y + h - 12],
                fill=(122, 132, 148))
    for cx in (16, 30, 44, 58):
        d.rectangle([x + cx, y + 42, x + cx + 6, y + h - 12],
                    fill=(238, 238, 232))
        d.rectangle([x + cx - 1, y + 42, x + cx + 7, y + 46],
                    fill=(220, 220, 212))
        d.line([x + cx + 3, y + 48, x + cx + 3, y + h - 14],
               fill=(200, 200, 192), width=1)
    # dark doorway between the middle columns
    d.rectangle([x + 34, y + 58, x + 44, y + h - 12], fill=(28, 32, 40))
    # steps
    for i in range(3):
        d.rectangle([x + 8 + i * 3, y + h - 12 + i * 3, x + w - 8 - i * 3,
                     y + h - 9 + i * 3], fill=(150, 156, 166))
    # bare branch, top right
    d.line([x + w - 4, y + 12, x + w - 16, y + 24], fill=(70, 60, 52),
           width=2)
    d.line([x + w - 12, y + 18, x + w - 22, y + 20], fill=(70, 60, 52),
           width=1)


def mini_aid(img, x, y, w, h):
    """Field clinic at dusk: dusty sky, white medical tent with a shaded
    red cross, supply crates, olive tree, ruined wall in the distance."""
    d = ImageDraw.Draw(img)
    _mini_sky(img, x, y, w, h, (240, 226, 206), (246, 236, 220))
    glow(img, x + 12, y + 12, 10, (255, 220, 150), alpha=110, blur=4)
    # ruined wall silhouette, far side
    d.rectangle([x + w - 22, y + 44, x + w - 6, y + h - 14],
                fill=(178, 160, 138))
    d.rectangle([x + w - 22, y + 44, x + w - 16, y + 52],
                fill=(160, 142, 120))
    # olive tree, left
    d.line([x + 10, y + 52, x + 10, y + h - 14], fill=(96, 80, 60), width=2)
    d.ellipse([x + 2, y + 38, x + 20, y + 54], fill=(110, 128, 88))
    d.ellipse([x + 6, y + 42, x + 18, y + 54], fill=(128, 146, 100))
    # tent with shaded canvas folds and a red cross
    d.polygon([(x + 18, y + 56), (x + 30, y + 40), (x + w - 24, y + 40),
               (x + w - 12, y + 56)], fill=(248, 246, 240))
    d.rectangle([x + 18, y + 56, x + w - 12, y + h - 14],
                fill=(240, 238, 230))
    for fx in (30, 42, 54):
        d.line([x + fx, y + 56, x + fx, y + h - 16], fill=(214, 210, 200),
               width=1)
    d.rectangle([x + w // 2 - 4, y + 44, x + w // 2 + 4, y + 62], fill=RED)
    d.rectangle([x + w // 2 - 9, y + 49, x + w // 2 + 9, y + 57], fill=RED)
    # supply crates with cross marks
    for bx in (w - 34, w - 22):
        d.rectangle([x + bx, y + h - 26, x + bx + 10, y + h - 14],
                    fill=(168, 132, 84))
        d.line([x + bx + 5, y + h - 24, x + bx + 5, y + h - 16],
               fill=(120, 92, 56), width=1)
    # dirt ground with stones and a stretcher rail
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(206, 186, 152))
    speckle(img, x, y + h - 14, w, 14, 131, 30, [(180, 160, 126)], 1)
    d.line([x + 6, y + h - 10, x + w - 6, y + h - 10],
           fill=(120, 110, 96), width=1)


def mini_cloud(img, x, y, w, h):
    """Data-centre breach: blue sky, server racks with blinking lights,
    cable runs, a big soft cloud and rising data dots."""
    d = ImageDraw.Draw(img)
    _mini_sky(img, x, y, w, h, (206, 226, 242), (234, 240, 246))
    # big soft cloud, upper half
    def _cloud(od):
        od.ellipse([x + 10, y + 22, x + 36, y + 44],
                   fill=(255, 255, 255, 230))
        od.ellipse([x + 26, y + 14, x + 54, y + 44],
                   fill=(255, 255, 255, 230))
        od.ellipse([x + 46, y + 24, x + 68, y + 44],
                   fill=(255, 255, 255, 230))
        od.rectangle([x + 10, y + 36, x + 68, y + 46],
                     fill=(255, 255, 255, 230))
    soft(img, _cloud, 3)
    # rising data dots between cloud and racks
    rnd = random.Random(141)
    for _ in range(10):
        px = x + rnd.randrange(10, w - 10)
        py = y + rnd.randrange(46, 62)
        d.ellipse([px, py, px + 2, py + 2],
                  fill=rnd.choice([(15, 107, 92), (212, 175, 90),
                                   (40, 90, 130)]))
    # server racks with rows of status lights
    for rx in (8, 30, 52):
        d.rectangle([x + rx, y + 62, x + rx + 16, y + h - 8],
                    fill=(44, 52, 66))
        for ry in range(y + 66, y + h - 12, 6):
            col = rnd.choice([(90, 220, 120), (255, 190, 80),
                              (255, 90, 70), (120, 200, 240)])
            d.rectangle([x + rx + 3, ry, x + rx + 6, ry + 3], fill=col)
            d.rectangle([x + rx + 9, ry, x + rx + 13, ry + 3],
                        fill=(70, 80, 96))
    # cable run along the floor and a red alert marker
    d.line([x + 6, y + h - 8, x + w - 6, y + h - 8], fill=(90, 104, 122),
           width=2)
    d.polygon([(x + w - 12, y + 52), (x + w - 4, y + 52), (x + w - 8, y + 62)],
              fill=RED)
    d.text((x + w - 9, y + 54), "!", font=garamond(8), fill=(255, 255, 255))


def mini_volcano(img, x, y, w, h):
    """Kamchatka volcano: lavender sky, shaded cone with snow cap, glowing
    lava flow, ash plume, pine forest in the foreground."""
    d = ImageDraw.Draw(img)
    _mini_sky(img, x, y, w, h, (216, 210, 230), (238, 228, 220))
    # ash plume above the crater, soft and grey
    def _ash(od):
        od.ellipse([x + 26, y + 10, x + 44, y + 22], fill=(120, 116, 126, 140))
        od.ellipse([x + 36, y + 4, x + 56, y + 18], fill=(140, 136, 146, 130))
        od.ellipse([x + 48, y + 12, x + 64, y + 24], fill=(120, 116, 126, 120))
    soft(img, _ash, 3)
    # cone: lit left slope, shadowed right slope
    d.polygon([(x + 6, y + h - 10), (x + w // 2, y + 22),
               (x + w - 6, y + h - 10)], fill=(128, 116, 128))
    d.polygon([(x + w // 2, y + 22), (x + w - 6, y + h - 10),
               (x + w // 2 + 6, y + h - 10)], fill=(96, 86, 100))
    # snow cap with a ragged edge
    d.polygon([(x + w // 2 - 12, y + 30), (x + w // 2, y + 22),
               (x + w // 2 + 12, y + 30), (x + w // 2 + 6, y + 34),
               (x + w // 2 - 2, y + 32), (x + w // 2 - 7, y + 35)],
              fill=(248, 248, 244))
    # glowing lava: crater pool, flow down the lit slope, embers
    glow(img, x + w // 2, y + 26, 9, (255, 120, 40), alpha=170, blur=4)
    d.polygon([(x + w // 2 - 7, y + 24), (x + w // 2 + 7, y + 24),
               (x + w // 2 + 3, y + 36), (x + w // 2 - 3, y + 36)],
              fill=(255, 130, 40))
    d.polygon([(x + w // 2 - 3, y + 36), (x + w // 2 + 1, y + 36),
               (x + w // 2 - 4, y + 58), (x + w // 2 - 8, y + 58)],
              fill=(230, 90, 30))
    glow(img, x + w // 2 - 5, y + 58, 5, (255, 110, 40), alpha=140, blur=3)
    # pine forest at the foot
    for px, ph in [(8, 14), (18, 18), (58, 16), (66, 12)]:
        d.polygon([(x + px, y + h - 10), (x + px + 4, y + h - 10 - ph),
                   (x + px + 8, y + h - 10)], fill=(44, 74, 52))
    # birds
    for bx, by in [(14, 18), (60, 12)]:
        d.line([x + bx, y + by, x + bx + 3, y + by - 2], fill=(60, 60, 70),
               width=1)
        d.line([x + bx + 3, y + by - 2, x + bx + 6, y + by], fill=(60, 60, 70),
               width=1)


def mini_quake(img, x, y, w, h):
    """Los Angeles quake: dusty sky, tilted apartment block with a jagged
    crack, dust at the base, fallen chimney bricks, cracked street."""
    d = ImageDraw.Draw(img)
    _mini_sky(img, x, y, w, h, (242, 230, 198), (246, 238, 214))
    glow(img, x + w - 12, y + 10, 10, (255, 220, 140), alpha=110, blur=4)
    # tilted apartment block (slightly skewed polygon)
    d.polygon([(x + 12, y + 30), (x + w - 26, y + 34), (x + w - 22, y + h - 12),
               (x + 8, y + h - 12)], fill=(152, 140, 120))
    # roofline and windows, following the tilt
    d.polygon([(x + 10, y + 30), (x + w - 24, y + 34), (x + w - 24, y + 38),
               (x + 10, y + 34)], fill=(120, 110, 92))
    for wx, wy in [(18, 42), (34, 44), (50, 46)]:
        d.rectangle([x + wx, y + wy, x + wx + 8, y + wy + 9],
                    fill=(207, 227, 238))
        d.line([x + wx + 4, y + wy, x + wx + 4, y + wy + 9],
               fill=(120, 120, 110), width=1)
    # jagged crack running down the facade
    d.line([x + w - 28, y + 34, x + w - 22, y + 50, x + w - 26, y + 64,
            x + w - 18, y + h - 12], fill=(58, 48, 38), width=2)
    # dust cloud at the base
    def _dust(od):
        od.ellipse([x + 6, y + h - 26, x + 34, y + h - 12],
                   fill=(214, 200, 170, 150))
        od.ellipse([x + 30, y + h - 30, x + 58, y + h - 14],
                   fill=(224, 210, 180, 130))
    soft(img, _dust, 3)
    # fallen chimney bricks and a cracked street
    for bx, by in [(14, h - 10), (22, h - 8), (30, h - 11)]:
        d.rectangle([x + bx, y + by, x + bx + 6, y + by + 4],
                    fill=(146, 60, 44))
    d.line([x + 8, y + h - 4, x + 24, y + h - 7, x + 40, y + h - 4,
            x + 56, y + h - 8, x + w - 4, y + h - 5], fill=(120, 110, 96),
           width=1)
    # small emergency light glow
    glow(img, x + 12, y + h - 16, 5, (255, 90, 60), alpha=130, blur=3)

# --- story data (identical text to r2: research.md + research-additions.md)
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

# --- final print finish ----------------------------------------------------
def _vignette_mask():
    """L mask: 0 at centre, rising to 18 at the corners."""
    small = Image.new("L", (96, 96), 0)
    px = small.load()
    for yy in range(96):
        for xx in range(96):
            dx = (xx - 47.5) / 47.5
            dy = (yy - 47.5) / 47.5
            dist = math.sqrt(dx * dx + dy * dy)
            t = max(0.0, (dist - 0.75) / (1.414 - 0.75))
            px[xx, yy] = int(round(18 * t * t))
    return small.resize((W, H), Image.BICUBIC)


def _top_wash_mask():
    """L mask: warm light, 10 at the top fading to 0 by y=420."""
    strip = Image.new("L", (1, 420))
    px = strip.load()
    for i in range(420):
        t = i / 419
        px[0, i] = int(round(10 * (1 - t) * (1 - t)))
    m = Image.new("L", (W, H), 0)
    m.paste(strip.resize((W, 420), Image.BICUBIC), (0, 0))
    return m


def finish(img):
    """Balanced grain (+-1 over the whole page), a gentle vignette
    (corners darken by at most ~7%), and a consistent warm top light."""
    global _NOISE
    if _NOISE is None:
        _NOISE = _noise_tile()
    tile = Image.new("RGB", (W, H))
    for ty in range(0, H, 256):
        for tx in range(0, W, 256):
            tile.paste(_NOISE, (tx, ty))
    img = ImageChops.add(img, tile, 1.0, -128)
    black = Image.new("RGB", (W, H), (12, 12, 16))
    img = Image.composite(black, img, _vignette_mask())
    wash = Image.new("RGB", (W, H), (255, 244, 224))
    img = Image.composite(wash, img, _top_wash_mask())
    return img


# --- layout (identical coordinates to r2; shadows/softening added) --------
def render():
    img = Image.new("RGBA", (W, H), PAPER)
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
    drop_shadow(img, 10, 118, W - 20, 46, radius=4, alpha=56, dy=3)
    d = ImageDraw.Draw(img)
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
        drop_shadow(img, hx, hero_y, col_w, art_h, radius=4, alpha=64, dy=3)
        s["art"](img, hx, hero_y, col_w, art_h)
        soften_region(img, hx, hero_y, col_w, art_h, radius=0.6, blend=0.45)
        d = ImageDraw.Draw(img)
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
        drop_shadow(img, cx, cy, cell_w, cell_h, radius=3, alpha=48, dy=2)
        d = ImageDraw.Draw(img)
        d.rectangle([cx, cy, cx + cell_w, cy + cell_h], fill=CREAM2)
        art(img, cx, cy, 76, cell_h)
        soften_region(img, cx, cy, 76, cell_h, radius=0.5, blend=0.4)
        d = ImageDraw.Draw(img)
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
    draw_dotted_map(img, map_x, map_y + 30, 326, 158)
    soften_region(img, map_x, map_y + 30, 326, 158, radius=0.5, blend=0.35)
    d = ImageDraw.Draw(img)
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
    drop_shadow(img, 10, 942, W - 20, 44, radius=4, alpha=48, dy=2)
    d = ImageDraw.Draw(img)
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
    return finish(img.convert("RGB"))


def main():
    img = render()
    out = os.path.join(WORK, "draft-r3.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
