#!/usr/bin/env python3
"""NI1204 v3 render: Friday 4 December 2026 front page, revised on the current top 10.

Content refresh (not polish): Friday's ACTUALS replace Friday-morning expectations
(US jobs -6,000 not ~90k awaited; RBI 6.00% not 'due'; KOSPI -5.01% crash, not a
+2.6% bull run; Yoon 30->23; Bolton 6 months), plus the missing lead stories
(F-16 downed over Hormuz, Papua toll 62, Tunisia boat 23, Sarov blast 5).
Two v2 falsehoods removed: El Nino (WMO warned Thu 3 Dec, not Friday) and the
England flu figures (3 Dec). Kim kept with the honest timestamp
(dawn Fri local time, ~21:00 UTC Thu).
Drawn with Pillow + real system fonts (Noto Serif / DejaVu Sans) at build time.
main.py (stdlib only) copies the PNG to the output dir.
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
NAVY = (14, 42, 71)
NAVY2 = (20, 58, 96)
INK = (22, 22, 22)
GREY = (92, 92, 92)
LGREY = (140, 140, 135)
RED = (178, 34, 34)
DARKRED = (139, 22, 22)
GOLD = (201, 162, 39)
TEAL = (10, 62, 66)
CREAM = (250, 246, 236)
GREEN = (27, 120, 60)
BLUE = (30, 80, 160)
AMBER = (176, 96, 0)
PURPLE = (110, 60, 160)
DARKTEAL = (16, 90, 90)

SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SERIF_BI = "/usr/share/fonts/truetype/noto/NotoSerif-BoldItalic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def text_w(f, s):
    return f.getlength(s)


def wrap(f, s, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = s.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(f, trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def vgrad(img, box, top, bottom):
    """Vertical gradient fill inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    d = ImageDraw.Draw(img)
    for y in range(y0, y1):
        t = (y - y0) / h
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(x0, y), (x1, y)], fill=c)


def poly(d, pts, fill):
    d.polygon(pts, fill=fill)


def rrect(d, box, rad, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=width)


def chip(d, x, y, label, color):
    """Status chip; returns width used."""
    f = font(SANS_B, 9)
    tw = text_w(f, label)
    w = int(tw) + 12
    h = 15
    rrect(d, [x, y, x + w, y + h], 3, fill=color)
    d.text((x + 6, y + 3), label, font=f, fill=(255, 255, 255))
    return w


def stars(d, w, h, n, seed=7):
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.randint(2, w - 3)
        y = rnd.randint(2, int(h * 0.7))
        r = rnd.choice([1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 220))

# ---------------------------------------------------------------- scenes
# Each scene draws on its own image of size (w, h) and returns it.

def scene_kyiv(w, h):
    img = Image.new("RGB", (w, h), (16, 28, 52))
    d = ImageDraw.Draw(img)
    vgrad(img, (0, 0, w, h), (14, 24, 48), (38, 52, 84))
    stars(d, w, h, 26, seed=11)
    # distant skyline silhouettes
    for bx, bw, bh in [(0, 52, 34), (48, 40, 48), (86, 60, 30), (142, 46, 56),
                       (186, 58, 38), (240, 44, 50), (282, 38, 30)]:
        d.rectangle([bx, h - bh - 26, bx + bw, h - 26], fill=(24, 36, 62))
        for wx in range(bx + 6, bx + bw - 6, 12):
            d.rectangle([wx, h - bh - 18, wx + 4, h - bh - 12], fill=(232, 190, 90))
    # Ukrainian flag on a pole, left
    d.rectangle([18, 18, 20, h - 26], fill=(210, 210, 210))
    d.rectangle([20, 20, 62, 32], fill=(0, 91, 187))
    d.rectangle([20, 32, 62, 44], fill=(255, 213, 0))
    # missile streaks top right
    for sx, sy, ln in [(w - 120, 16, 46), (w - 88, 30, 38), (w - 150, 34, 30)]:
        d.line([(sx, sy), (sx + ln, sy + 12)], fill=(255, 150, 60), width=3)
        d.ellipse([sx + ln - 3, sy + 9, sx + ln + 4, sy + 16], fill=(255, 200, 90))
    # row of candles along the bottom
    cy = h - 24
    d.rectangle([0, cy + 12, w, h], fill=(10, 16, 30))
    n = 13
    gap = (w - 16) / n
    for i in range(n):
        cx = int(10 + i * gap)
        d.rectangle([cx, cy - 8, cx + 5, cy + 12], fill=(240, 236, 220))
        d.ellipse([cx - 1, cy - 16, cx + 6, cy - 7], fill=(255, 190, 60))
        d.ellipse([cx + 1, cy - 13, cx + 4, cy - 9], fill=(255, 230, 140))
    tag(d, w, "DAY OF MOURNING")
    return img


def tag(d, w, label):
    f = font(SANS_B, 9)
    tw = text_w(f, label)
    x = w - int(tw) - 14
    y = 6
    rrect(d, [x, y, x + int(tw) + 10, y + 15], 2, fill=(20, 20, 20))
    d.text((x + 5, y + 3), label, font=f, fill=(255, 255, 255))


def scene_f16(w, h):
    img = Image.new("RGB", (w, h), (40, 30, 60))
    d = ImageDraw.Draw(img)
    vgrad(img, (0, 0, w, int(h * 0.62)), (232, 120, 50), (120, 60, 110))
    # sun low on the horizon
    d.ellipse([w - 78, int(h * 0.30), w - 38, int(h * 0.30) + 40], fill=(255, 214, 120))
    # sea
    d.rectangle([0, int(h * 0.62), w, h], fill=(18, 48, 78))
    for wy in range(int(h * 0.66), h - 4, 9):
        d.line([(8, wy), (w - 8, wy)], fill=(60, 110, 150), width=1)
    # jet silhouette diving
    jx, jy = int(w * 0.42), int(h * 0.30)
    poly(d, [(jx - 34, jy + 4), (jx + 30, jy - 6), (jx + 44, jy), (jx + 30, jy + 6),
             (jx - 10, jy + 10), (jx - 16, jy + 18), (jx - 24, jy + 8)], fill=(24, 22, 28))
    # parachute with pilot
    px, py = int(w * 0.72), int(h * 0.20)
    d.pieslice([px - 26, py - 8, px + 26, py + 26], 180, 360, fill=(235, 120, 40))
    d.pieslice([px - 26, py - 8, px + 26, py + 26], 180, 360, outline=(255, 255, 255), width=1)
    d.line([(px - 24, py + 22), (px - 2, py + 40)], fill=(240, 240, 240), width=1)
    d.line([(px + 24, py + 22), (px + 2, py + 40)], fill=(240, 240, 240), width=1)
    d.ellipse([px - 3, py + 38, px + 3, py + 44], fill=(30, 30, 30))
    # drone boat on the sea with wake
    bx, by = int(w * 0.24), int(h * 0.78)
    d.line([(bx - 34, by + 8), (bx + 44, by + 8)], fill=(200, 220, 230), width=2)
    poly(d, [(bx - 26, by), (bx + 30, by), (bx + 22, by + 10), (bx - 20, by + 10)],
         fill=(30, 34, 40))
    d.rectangle([bx - 8, by - 10, bx + 8, by], fill=(60, 64, 70))
    tag(d, w, "PILOT RESCUED")
    return img


def scene_papua(w, h):
    img = Image.new("RGB", (w, h), (150, 190, 140))
    d = ImageDraw.Draw(img)
    vgrad(img, (0, 0, w, h), (168, 200, 222), (120, 170, 120))
    d.ellipse([w - 60, 12, w - 22, 50], fill=(255, 220, 130))
    # far hills
    poly(d, [(0, int(h * 0.55)), (70, int(h * 0.28)), (150, int(h * 0.52)),
             (230, int(h * 0.30)), (w, int(h * 0.55)), (w, h), (0, h)], fill=(74, 122, 74))
    # near hills
    poly(d, [(0, int(h * 0.72)), (90, int(h * 0.48)), (190, int(h * 0.70)),
             (270, int(h * 0.52)), (w, int(h * 0.72)), (w, h), (0, h)], fill=(46, 96, 52))
    # houses with smoke
    for hx, hy, s in [(36, int(h * 0.66), 1.0), (140, int(h * 0.72), 0.85), (236, int(h * 0.68), 0.95)]:
        bw, bh = int(44 * s), int(26 * s)
        d.rectangle([hx, hy, hx + bw, hy + bh], fill=(150, 110, 70))
        poly(d, [(hx - 4, hy), (hx + bw // 2, hy - 14), (hx + bw + 4, hy)], fill=(150, 50, 40))
        d.rectangle([hx + bw // 2 - 4, hy + bh - 14, hx + bw // 2 + 4, hy + bh], fill=(60, 40, 24))
        for k in range(3):
            d.ellipse([hx + bw - 8 + k * 3, hy - 22 - k * 9, hx + bw + 2 + k * 3, hy - 12 - k * 9],
                      fill=(120, 120, 120))
    d.rectangle([0, h - 12, w, h], fill=(30, 70, 36))
    tag(d, w, "62 DEAD")
    return img


def scene_kospi(w, h):
    img = Image.new("RGB", (w, h), (12, 24, 44))
    d = ImageDraw.Draw(img)
    vgrad(img, (0, 0, w, h), (14, 30, 54), (10, 20, 38))
    # three rows: name left, one declining line each, value right
    rows = [("KOSPI", "-5.01%", (255, 90, 80), [0.42, 0.38, 0.44, 0.56, 0.72]),
            ("NASDAQ", "-2.37%", (255, 160, 90), [0.30, 0.34, 0.36, 0.42, 0.50]),
            ("NVIDIA", "-7.81%", (255, 220, 90), [0.55, 0.50, 0.58, 0.66, 0.78])]
    f_lab = font(SANS_B, 8)
    f_val = font(SANS_B, 9)
    for i, (name, val, col, pts) in enumerate(rows):
        ry = 6 + i * 18
        lx = 24 if i == 0 else 6  # row 0 label clears the number badge
        d.text((lx, ry + 2), name, font=f_lab, fill=(220, 220, 220))
        x0, x1 = 58, w - 52
        xs = [x0 + j * ((x1 - x0) / 4) for j in range(5)]
        ys = [ry + 2 + int(p * 10) for p in pts]
        for j in range(4):
            d.line([(xs[j], ys[j]), (xs[j + 1], ys[j + 1])], fill=col, width=2)
        for x, y in zip(xs, ys):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=col)
        d.text((w - 48, ry + 2), val, font=f_val, fill=col)
    return img


def scene_payrolls(w, h):
    img = Image.new("RGB", (w, h), CREAM)
    d = ImageDraw.Draw(img)
    # dashed forecast line at +86k
    fy = int(h * 0.42)
    for x in range(10, w - 10, 10):
        d.line([(x, fy), (x + 5, fy)], fill=(170, 170, 170), width=1)
    # zero axis
    zy = int(h * 0.64)
    d.line([(10, zy), (w - 10, zy)], fill=(60, 60, 60), width=2)
    bars = [("SEP", 60, GREEN), ("OCT", 144, GREEN), ("NOV", -6, RED)]
    bw = 46
    gap = (w - 20 - 3 * bw) / 4
    f_v = font(SANS_B, 9)
    for i, (lab, val, col) in enumerate(bars):
        x0 = int(10 + gap + i * (bw + gap))
        bh = abs(val) / 165.0 * int(h * 0.30)
        if val >= 0:
            d.rectangle([x0, zy - bh, x0 + bw, zy], fill=col)
            d.text((x0 + 6, zy - bh - 12), "+%d" % val, font=f_v, fill=col)
        else:
            d.rectangle([x0, zy, x0 + bw, zy + 3], fill=col)
            d.text((x0 + 10, zy + 6), "%d" % val, font=f_v, fill=col)
        d.text((x0 + 12, h - 14), lab, font=font(SANS_B, 9), fill=INK)
    return img

def scene_rbi(w, h):
    img = Image.new("RGB", (w, h), (238, 232, 214))
    d = ImageDraw.Draw(img)
    # bank building: pediment + columns, left half
    bx0, bx1 = 8, 100
    by = int(h * 0.86)
    poly(d, [(bx0 - 4, int(h * 0.34)), ((bx0 + bx1) // 2, int(h * 0.16)), (bx1 + 4, int(h * 0.34))],
         fill=(30, 60, 100))
    d.rectangle([bx0, int(h * 0.34), bx1, int(h * 0.38)], fill=(30, 60, 100))
    for cx in range(bx0 + 8, bx1 - 8, 22):
        d.rectangle([cx, int(h * 0.38), cx + 9, by], fill=(60, 90, 130))
    d.rectangle([bx0 - 4, by, bx1 + 4, by + 6], fill=(30, 60, 100))
    # big rate + rising arrow, right half
    d.text((112, 4), "6.00%", font=font(SERIF_B, 20), fill=RED)
    d.text((112, 26), "repo rate", font=font(SANS, 8), fill=GREY)
    ax, ay = 118, 54
    d.line([(ax, ay), (ax + 26, ay - 18)], fill=GREEN, width=3)
    poly(d, [(ax + 26, ay - 18), (ax + 16, ay - 18), (ax + 26, ay - 8)], fill=GREEN)
    d.text((150, 40), "+0.50", font=font(SANS_B, 9), fill=GREEN)
    return img


def scene_hormuz(w, h):
    img = Image.new("RGB", (w, h), (60, 40, 50))
    d = ImageDraw.Draw(img)
    vgrad(img, (0, 0, w, int(h * 0.55)), (240, 150, 70), (140, 60, 80))
    d.ellipse([int(w * 0.14), int(h * 0.16), int(w * 0.14) + 36, int(h * 0.16) + 36],
              fill=(255, 214, 120))
    d.rectangle([0, int(h * 0.55), w, h], fill=(24, 54, 86))
    for wy in range(int(h * 0.60), h - 4, 9):
        d.line([(8, wy), (w - 8, wy)], fill=(70, 120, 160), width=1)
    # tanker silhouette
    tx, ty = int(w * 0.10), int(h * 0.62)
    d.rectangle([tx, ty, tx + int(w * 0.52), ty + 16], fill=(26, 26, 30))
    d.rectangle([tx + int(w * 0.36), ty - 18, tx + int(w * 0.48), ty], fill=(120, 40, 30))
    d.rectangle([tx + int(w * 0.40), ty - 28, tx + int(w * 0.44), ty - 18], fill=(60, 60, 60))
    # explosion above the tanker
    ex, ey = tx + int(w * 0.26), ty - 26
    for ang in range(0, 360, 30):
        r1 = 10 + (ang % 3) * 4
        x2 = ex + int(r1 * math.cos(math.radians(ang)))
        y2 = ey + int(r1 * math.sin(math.radians(ang)))
        d.line([(ex, ey), (x2, y2)], fill=(255, 170, 50), width=3)
    d.ellipse([ex - 8, ey - 8, ex + 8, ey + 8], fill=(255, 220, 100))
    # spiked mines floating right
    for mx, my in [(int(w * 0.76), int(h * 0.72)), (int(w * 0.88), int(h * 0.64))]:
        d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(20, 20, 22))
        for ang in range(0, 360, 45):
            x2 = mx + int(11 * math.cos(math.radians(ang)))
            y2 = my + int(11 * math.sin(math.radians(ang)))
            d.line([(mx, my), (x2, y2)], fill=(20, 20, 22), width=2)
    tag(d, w, "3 TANKERS HIT")
    return img


def scene_tunisia(w, h):
    img = Image.new("RGB", (w, h), (12, 22, 44))
    d = ImageDraw.Draw(img)
    vgrad(img, (0, 0, w, h), (16, 30, 58), (10, 20, 40))
    stars(d, w, h, 30, seed=23)
    d.ellipse([w - 66, 10, w - 34, 42], fill=(235, 232, 210))
    # sea
    d.rectangle([0, int(h * 0.58), w, h], fill=(16, 44, 76))
    for wy in range(int(h * 0.62), h - 4, 8):
        d.line([(6, wy), (w - 6, wy)], fill=(50, 100, 140), width=1)
    # small boat, tilted, mid-sea
    bx, by = int(w * 0.30), int(h * 0.66)
    poly(d, [(bx - 34, by), (bx + 40, by - 6), (bx + 30, by + 10), (bx - 26, by + 10)],
         fill=(30, 26, 24))
    d.ellipse([bx - 4, by - 16, bx + 4, by - 8], fill=(210, 180, 140))
    # lifebuoy floating right
    lx, ly = int(w * 0.72), int(h * 0.76)
    d.ellipse([lx - 14, ly - 14, lx + 14, ly + 14], outline=(235, 120, 40), width=6)
    d.ellipse([lx - 6, ly - 6, lx + 6, ly + 6], outline=(235, 120, 40), width=2)
    tag(d, w, "23 DEAD")
    return img


def scene_bolton(w, h):
    img = Image.new("RGB", (w, h), (210, 205, 190))
    d = ImageDraw.Draw(img)
    # courthouse facade
    d.rectangle([0, int(h * 0.30), w, h], fill=(190, 184, 168))
    poly(d, [(int(w * 0.14), int(h * 0.30)), (int(w * 0.5), int(h * 0.12)),
             (int(w * 0.86), int(h * 0.30))], fill=(150, 142, 124))
    for cx in range(int(w * 0.16), int(w * 0.84), 34):
        d.rectangle([cx, int(h * 0.32), cx + 12, int(h * 0.82)], fill=(225, 220, 204))
    d.rectangle([int(w * 0.42), int(h * 0.60), int(w * 0.58), int(h * 0.82)], fill=(90, 80, 66))
    d.rectangle([0, int(h * 0.82), w, h], fill=(140, 132, 114))
    # prison bars across the right third
    for bx in range(int(w * 0.68), w, 18):
        d.rectangle([bx, 0, bx + 5, h], fill=(30, 30, 34))
    d.rectangle([int(w * 0.68), int(h * 0.44), w, int(h * 0.44) + 4], fill=(30, 30, 34))
    tag(d, w, "6 MONTHS")
    return img


def scene_yoon(w, h):
    img = Image.new("RGB", (w, h), (228, 226, 214))
    d = ImageDraw.Draw(img)
    d.rectangle([0, int(h * 0.55), w, h], fill=(190, 186, 170))
    # court building, simple
    d.rectangle([int(w * 0.08), int(h * 0.30), int(w * 0.60), int(h * 0.55)], fill=(160, 154, 136))
    poly(d, [(int(w * 0.06), int(h * 0.30)), (int(w * 0.34), int(h * 0.16)),
             (int(w * 0.62), int(h * 0.30))], fill=(130, 122, 104))
    for cx in range(int(w * 0.12), int(w * 0.58), 30):
        d.rectangle([cx, int(h * 0.32), cx + 10, int(h * 0.55)], fill=(210, 206, 190))
    # gavel on the right
    gx, gy = int(w * 0.74), int(h * 0.40)
    d.line([(gx - 10, gy + 34), (gx + 26, gy - 6)], fill=(120, 80, 40), width=5)
    d.rectangle([gx - 16, gy - 14, gx + 16, gy + 2], fill=(90, 58, 28))
    d.rectangle([gx - 22, gy + 8, gx + 22, gy + 16], fill=(140, 110, 70))
    # 30 -> 23 plate, bottom right inside the scene
    d.rectangle([int(w * 0.56), h - 24, w - 6, h - 4], fill=(20, 20, 20))
    d.text((int(w * 0.56) + 7, h - 20), "30 -> 23 YRS", font=font(SANS_B, 10),
           fill=(255, 255, 255))
    tag(d, w, "APPEAL")
    return img

def scene_sarov(w, h):
    img = Image.new("RGB", (w, h), (120, 110, 100))
    d = ImageDraw.Draw(img)
    vgrad(img, (0, 0, w, int(h * 0.55)), (90, 88, 100), (150, 140, 128))
    # industrial plant: blocks + chimney
    d.rectangle([0, int(h * 0.58), int(w * 0.30), int(h * 0.86)], fill=(90, 86, 80))
    d.rectangle([int(w * 0.32), int(h * 0.48), int(w * 0.62), int(h * 0.86)], fill=(74, 70, 66))
    d.rectangle([int(w * 0.64), int(h * 0.62), w, int(h * 0.86)], fill=(96, 92, 86))
    d.rectangle([int(w * 0.20), int(h * 0.22), int(w * 0.20) + 12, int(h * 0.58)], fill=(60, 56, 52))
    d.rectangle([int(w * 0.46), int(h * 0.30), int(w * 0.46) + 10, int(h * 0.48)], fill=(60, 56, 52))
    for wy in range(int(h * 0.62), int(h * 0.84), 14):
        for wx in range(8, int(w * 0.60), 22):
            d.rectangle([wx, wy, wx + 6, wy + 5], fill=(220, 200, 120))
    # blast + smoke above the plant, left of the tag
    bx, by = int(w * 0.40), int(h * 0.40)
    for ang in range(0, 360, 25):
        r1 = 9 + (ang % 3) * 4
        x2 = bx + int(r1 * math.cos(math.radians(ang)))
        y2 = by + int(r1 * math.sin(math.radians(ang)))
        d.line([(bx, by), (x2, y2)], fill=(255, 160, 40), width=3)
    d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=(255, 210, 90))
    for k in range(3):
        d.ellipse([bx - 14 + k * 10, by - 26 - k * 5, bx + 4 + k * 10, by - 10 - k * 5],
                  fill=(70, 66, 62))
    d.rectangle([0, int(h * 0.86), w, h], fill=(60, 56, 50))
    tag(d, w, "5 KILLED")
    return img


def scene_kim(w, h):
    img = Image.new("RGB", (w, h), (50, 50, 70))
    d = ImageDraw.Draw(img)
    vgrad(img, (0, 0, w, h), (250, 190, 120), (150, 90, 110))
    d.ellipse([int(w * 0.72), int(h * 0.10), int(w * 0.72) + 34, int(h * 0.10) + 34],
              fill=(255, 220, 140))
    # mountains
    poly(d, [(0, int(h * 0.62)), (60, int(h * 0.30)), (130, int(h * 0.58)),
             (200, int(h * 0.26)), (260, int(h * 0.55)), (w, int(h * 0.34)), (w, h), (0, h)],
         fill=(70, 60, 80))
    poly(d, [(0, int(h * 0.78)), (80, int(h * 0.55)), (170, int(h * 0.76)),
             (250, int(h * 0.58)), (w, int(h * 0.76)), (w, h), (0, h)], fill=(46, 56, 60))
    # green armoured train on a viaduct
    ty = int(h * 0.72)
    d.rectangle([0, ty + 12, w, ty + 18], fill=(40, 40, 44))
    for vx in range(20, w, 40):
        d.rectangle([vx, ty + 18, vx + 5, ty + 30], fill=(40, 40, 44))
    for i in range(4):
        x0 = 14 + i * 74
        d.rectangle([x0, ty - 14, x0 + 66, ty + 12], fill=(36, 96, 52))
        for wx in range(x0 + 8, x0 + 62, 14):
            d.rectangle([wx, ty - 8, wx + 8, ty + 2], fill=(255, 220, 130))
    # pine trees foreground
    for px, ps in [(18, 1.0), (w - 30, 0.85)]:
        poly(d, [(px, h - 40), (px + 9 * ps, h - 66), (px + 18 * ps, h - 40)], fill=(24, 60, 32))
        d.rectangle([px + 7 * ps, h - 40, px + 11 * ps, h - 26], fill=(70, 50, 30))
    tag(d, w, "BACK IN PYONGYANG")
    return img


def scene_sydney(w, h):
    img = Image.new("RGB", (w, h), (240, 160, 60))
    d = ImageDraw.Draw(img)
    vgrad(img, (0, 0, w, h), (255, 170, 70), (220, 110, 50))
    # big sun with rays
    sx, sy = int(w * 0.30), int(h * 0.38)
    for ang in range(0, 360, 20):
        x2 = sx + int(52 * math.cos(math.radians(ang)))
        y2 = sy + int(52 * math.sin(math.radians(ang)))
        d.line([(sx, sy), (x2, y2)], fill=(255, 230, 120), width=3)
    d.ellipse([sx - 30, sy - 30, sx + 30, sy + 30], fill=(255, 240, 160))
    # city silhouette
    d.rectangle([0, int(h * 0.72), w, h], fill=(90, 50, 40))
    for bx, bw, bh in [(8, 26, 34), (40, 20, 50), (66, 30, 28), (102, 22, 44), (130, 34, 36),
                       (170, 24, 52), (200, 28, 30), (234, 26, 46), (266, 30, 34)]:
        d.rectangle([bx, int(h * 0.72) - bh, bx + bw, int(h * 0.72)], fill=(60, 30, 26))
    # thermometer, left of the tag zone
    tx, ty = int(w * 0.68), int(h * 0.22)
    d.rectangle([tx, ty, tx + 12, ty + 44], fill=(255, 255, 255))
    d.rectangle([tx + 3, ty + 16, tx + 9, ty + 40], fill=(200, 30, 30))
    d.ellipse([tx - 4, ty + 38, tx + 16, ty + 58], fill=(200, 30, 30))
    d.text((tx - 2, h - 12), "41.7 C", font=font(SANS_B, 10), fill=(255, 255, 255))
    tag(d, w, "HEATWAVE")
    return img


SCENES = {
    "kyiv": scene_kyiv, "f16": scene_f16, "papua": scene_papua,
    "kospi": scene_kospi, "payrolls": scene_payrolls, "rbi": scene_rbi,
    "hormuz": scene_hormuz, "tunisia": scene_tunisia, "bolton": scene_bolton,
    "yoon": scene_yoon, "sarov": scene_sarov, "kim": scene_kim,
    "sydney": scene_sydney,
}


def draw_map(d, x, y, w, h, pins):
    """Stylised world map: ocean, rough continent blobs, numbered pins."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 214, 228))
    d.rectangle([x, y, x + w, y + h], outline=LGREY, width=1)
    # rough continent blobs (equirectangular-ish positions)
    blobs = [
        # North America
        [(x + 8, y + 22), (x + 52, y + 6), (x + 96, y + 14), (x + 108, y + 34),
         (x + 82, y + 52), (x + 52, y + 58), (x + 20, y + 48)],
        # South America
        [(x + 88, y + 78), (x + 112, y + 74), (x + 124, y + 92), (x + 108, y + 128),
         (x + 92, y + 112)],
        # Europe
        [(x + 148, y + 22), (x + 172, y + 12), (x + 190, y + 24), (x + 180, y + 42),
         (x + 152, y + 40)],
        # Africa
        [(x + 150, y + 58), (x + 182, y + 52), (x + 196, y + 74), (x + 178, y + 106),
         (x + 158, y + 96)],
        # Asia (big)
        [(x + 196, y + 8), (x + 260, y + 4), (x + 292, y + 22), (x + 276, y + 48),
         (x + 232, y + 58), (x + 206, y + 40)],
        # SE Asia / Indonesia
        [(x + 246, y + 62), (x + 268, y + 60), (x + 276, y + 70), (x + 252, y + 74)],
        # Australia
        [(x + 252, y + 96), (x + 282, y + 92), (x + 290, y + 108), (x + 262, y + 112)],
    ]
    for b in blobs:
        poly(d, b, fill=(232, 226, 200))
    # equator + tropics faint lines
    d.line([(x, y + int(h * 0.52)), (x + w, y + int(h * 0.52))], fill=(170, 190, 205), width=1)
    f = font(SANS_B, 9)
    for px, py, num in pins:
        cx, cy = x + px, y + py
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=(255, 255, 255), width=1)
        tw = text_w(f, str(num))
        d.text((cx - tw / 2, cy - 6), str(num), font=f, fill=(255, 255, 255))
    d.text((x + 4, y + h - 14), "1 KYIV  2 HORMUZ  3 PAPUA  4 SEOUL  5 WASHINGTON",
           font=font(SANS, 8), fill=GREY)

# ---------------------------------------------------------------- content
# All facts verified against the live top 10 (2026-12-05 evening) and web sources.
# Chip legend: CONFIRMED = 2+ outlets; OFFICIAL = court/agency; REPORTED =
# single-outlet, corroborated by context; CLAIM = unverified party claim.

STORIES = [
    dict(num=1, size="L", scene="kyiv", kicker="UKRAINE \u00b7 WAR",
         head="Kyiv mourns 13, then missiles return",
         body="Flags at half-mast Friday for 13 killed in the 2-3 Dec strikes. "
              "Ballistic missiles hit the capital again Friday evening, "
              "killing 2 more and injuring at least 11.",
         why="Deadliest week for the capital in months.",
         src="Kyiv city admin \u00b7 Reuters", chip="CONFIRMED", color=GREEN),
    dict(num=2, size="L", scene="f16", kicker="MIDDLE EAST \u00b7 US-IRAN",
         head="US F-16 downed over the Strait of Hormuz",
         body="The jet went down Friday near the strait. The pilot ejected and "
              "was rescued by a Saronic drone boat. Trump said he was "
              "\u2018in great shape\u2019; cause under investigation.",
         why="Most-covered story of the day.",
         src="WSJ \u00b7 Reuters \u00b7 CENTCOM", chip="REPORTED", color=DARKTEAL),
    dict(num=3, size="L", scene="papua", kicker="INDONESIA \u00b7 UNREST",
         head="Papua riot toll rises to 62 dead, 69 hurt",
         body="Police raised the toll Friday from the unrest in Jayapura and "
              "Paniai after days of violence. 39 of the dead were in Wamena; "
              "11,111 people displaced.",
         why="Indonesia's deadliest unrest in years.",
         src="Indonesian police \u00b7 AP", chip="OFFICIAL", color=BLUE),
    dict(num=4, size="M", scene="kospi", kicker="MARKETS \u00b7 AI STOCKS",
         head="Chip stocks crash: KOSPI -5.01%",
         body="WSJ: OpenAI's sales trail its target. KOSPI swung from +3% to "
              "-5.01% in a day; Nvidia -7.81%.",
         src="Korea Exchange \u00b7 WSJ", chip="CONFIRMED", color=GREEN),
    dict(num=5, size="M", scene="payrolls", kicker="US ECONOMY \u00b7 JOBS",
         head="US payrolls shrink by 6,000",
         body="Employers cut jobs in November vs +86,000 expected. Jobless "
              "rate 4.0%; revisions cut 78,000.",
         src="BLS \u00b7 Reuters", chip="OFFICIAL", color=BLUE),
    dict(num=6, size="M", scene="rbi", kicker="INDIA \u00b7 RATES",
         head="India hikes key rate to 6.00%",
         body="Surprise half-point hike from 5.50% as inflation runs above 6%. "
              "Second hike in a row; rupee strengthened.",
         src="RBI \u00b7 Reuters", chip="OFFICIAL", color=BLUE),
    dict(num=7, size="M", scene="hormuz", kicker="MIDDLE EAST \u00b7 SHIPPING",
         head="Iran: 3 tankers hit sea mines",
         body="Iran's Guards say three tankers were hit by sea mines in the "
              "Gulf. Ships not named or verified.",
         src="IRGC via Reuters", chip="CLAIM", color=AMBER),
    dict(num=8, size="M", scene="tunisia", kicker="MEDITERRANEAN \u00b7 MIGRATION",
         head="Boat sinks off Tunisia: 23 dead",
         body="At least 23 migrants died, four of them children, when a boat "
              "sank off Mahdia. At least 14 were rescued.",
         src="Reuters \u00b7 AFP", chip="CONFIRMED", color=GREEN),
    dict(num=9, size="S", scene="bolton", kicker="US \u00b7 JUSTICE",
         head="Bolton gets 6 months in prison",
         body="Trump's ex-security adviser was sentenced in Maryland over "
              "classified notes and fined $2.25m.",
         src="DOJ \u00b7 AP", chip="CONFIRMED", color=GREEN),
    dict(num=10, size="S", scene="yoon", kicker="SOUTH KOREA \u00b7 JUSTICE",
         head="Appeal cuts Yoon term to 23 years",
         body="Seoul High Court cut the ex-president's 30-year drone-case "
              "sentence to 23 years.",
         src="Yonhap \u00b7 Reuters", chip="OFFICIAL", color=BLUE),
    dict(num=11, size="S", scene="sarov", kicker="RUSSIA \u00b7 BLAST",
         head="Sarov plant blast kills 5",
         body="Thursday-night blast at Russia's nuclear-arms centre, reported "
              "Friday. No radiation leak, officials say.",
         src="AP \u00b7 Reuters", chip="REPORTED", color=DARKTEAL),
    dict(num=12, size="S", scene="kim", kicker="NORTH KOREA \u00b7 CHINA",
         head="Kim back in Pyongyang from China",
         body="Arrived at dawn Fri local time by armoured train after Xi talks "
              "in Beijing.",
         src="KCNA \u00b7 Reuters", chip="OFFICIAL", color=BLUE),
    dict(num=13, size="S", scene="sydney", kicker="AUSTRALIA \u00b7 HEAT",
         head="Sydney bakes at 41.7\u00b0C",
         body="First big heatwave of summer; total fire bans declared across "
              "New South Wales.",
         src="BoM \u00b7 Reuters", chip="OFFICIAL", color=BLUE),
]

BRIEFS = [
    ("ITALY", "24-hour general strike halts trains and flights; rail stops 06:00 Sat", "Reuters"),
    ("DUTERTE", "VP testifies at impeachment trial; Senate vote set for 17 Dec", "Reuters"),
    ("WOOLWORTHS", "Strike cuts Aussie shelves; union vows to hit Christmas week", "ABC"),
    ("CHESS", "Game 9 drawn; Sindarov leads 5\u00bd-3\u00bd in world title", "FIDE"),
    ("GAZA", "First 500 troops of the post-war force deployed", "Reuters"),
    ("GAZA", "Heavy rain floods camps; aid groups warn of disease", "AP"),
    ("INDIA", "Quota for top government posts rises to 30%", "Reuters"),
    ("UK", "Asylum cases hit 1,000 in a day as small-boat arrivals rise", "Home Office"),
    ("NOBEL", "Peace prize goes to a Venezuelan activist; ceremony in Oslo", "Reuters"),
    ("MERCOSUR", "EU signs trade deal with Mercosur after 25 years", "Reuters"),
    ("RIYADH", "Saudi-led coalition intercepts Houthi missile, second night", "Reuters"),
    ("SHIVELUCH", "Kamchatka volcano erupts; ash column 10 km high", "KVERT"),
    ("CUBA", "US drops leaflets over Havana urging defection", "Reuters"),
    ("BEIRUT", "Hezbollah arrests 12 in crackdown on arms smuggling", "Reuters"),
    ("CANADA", "Jobs rise 23,900 in November; jobless rate 6.9%", "Statistics Canada"),
    ("TSMC", "TSMC to invest $100bn more in US chip plants", "Reuters"),
    ("SPACE", "Falcon 9 lifts CHORUS radar satellites", "SpaceX"),
    ("PARIS", "France seizes shadow-fleet tanker in the Channel", "Reuters"),
    ("TEMRYUK", "Ukraine strikes Russian oil terminal at Temryuk", "Reuters"),
    ("EUROPE", "France and Germany back joint shadow-fleet sanctions", "Reuters"),
    ("HANUKKAH", "First candle lit as Hanukkah begins at sundown", "AP"),
]

NUMBERS = [
    ("-5.01%", "KOSPI close, Seoul"),
    ("62", "dead in Papua unrest"),
    ("23", "dead off Tunisia"),
    ("-6,000", "US jobs in November"),
    ("6.00%", "India repo rate"),
    ("41.7\u00b0C", "Sydney heat peak"),
]

TIMELINE = [
    ("01:04", "Saudi intercept"),
    ("04:44", "RBI 6.00%"),
    ("06:30", "KOSPI -5.01%"),
    ("13:30", "Payrolls -6,000"),
    ("14:00", "Game 9 drawn"),
    ("16:30", "Bolton 6 mos"),
    ("21:00", "Kyiv missiles"),
]

DATECHECK_LEFT_OUT = (
    "Kyiv Oasis mall strike (3 Dec) \u00b7 Gonz\u00e1lez lands in Caracas (3 Dec) \u00b7 "
    "Huang's Senate hearing (3 Dec) \u00b7 England flu figures (3 Dec) \u00b7 "
    "El Ni\u00f1o record (3 Dec, WMO) \u00b7 Europa Clipper flyby (3 Dec) \u00b7 "
    "Nepal 3,915 flood dead (3 Dec) \u00b7 EU Meta scam-ads finding (3 Dec)")
DATECHECK_DATED = (
    "Dated by first report: Kim reached Pyongyang at dawn Fri local time "
    "(\u224821:00 UTC Thu) \u00b7 Sarov blast Thu night, reported Fri \u00b7 "
    "Papua toll since 1 Dec, given Fri")

# ---------------------------------------------------------------- layout

def source_count():
    srcs = set()
    for s in STORIES:
        for part in s["src"].replace(" via ", " \u00b7 ").split(" \u00b7 "):
            srcs.add(part.strip())
    for _l, _t, src in BRIEFS:
        srcs.add(src)
    return len(srcs)


def draw_masthead(d):
    d.rectangle([0, 0, W, 116], fill=NAVY)
    counts = ("%d STORIES \u00b7 6 CONTINENTS \u00b7 9 REGIONS \u00b7 %d SOURCES \u00b7 "
              "13 PICTURED \u00b7 ALL DATED 4 DEC \u00b7 TIMES UTC"
              % (len(STORIES) + len(BRIEFS), source_count()))
    d.text((14, 10), "THE WORLD IN ONE DAY", font=font(SANS_B, 13), fill=GOLD)
    f_cnt = font(SANS_B, 10)
    d.text((W - 14 - text_w(f_cnt, counts), 11), counts, font=f_cnt, fill=(220, 228, 238))
    d.text((14, 30), "Friday 4 December 2026", font=font(SERIF_B, 50), fill=(255, 255, 255))
    d.text((14, 90),
           "F-16 down over Hormuz \u00b7 Kyiv mourns 13, then missiles return \u00b7 "
           "Papua toll hits 62 \u00b7 AI-stock rout \u00b7 US jobs -6,000",
           font=font(SERIF_I, 15), fill=(216, 226, 236))
    d.rectangle([0, 112, W, 116], fill=RED)


def draw_numbers(d):
    y0, y1 = 120, 164
    d.rectangle([14, y0, 106, y1], fill=RED)
    f_lab = font(SANS_B, 10)
    for i, ln in enumerate(["FRIDAY IN", "NUMBERS"]):
        d.text((22, y0 + 10 + i * 13), ln, font=f_lab, fill=(255, 255, 255))
    x = 114
    for val, lab in NUMBERS:
        col = RED if val.startswith("-") else NAVY
        d.text((x, y0 + 2), val, font=font(SERIF_B, 20), fill=col)
        f2 = font(SANS, 8)
        for j, ln in enumerate(wrap(f2, lab, 142)):
            d.text((x, y0 + 26 + j * 11), ln, font=f2, fill=GREY)
        x += 150


def draw_timeline(d):
    y0, y1 = 168, 190
    d.rectangle([14, y0, 1010, y1], fill=TEAL)
    d.rectangle([14, y0, 122, y1], fill=(6, 40, 44))
    d.text((22, y0 + 4), "THE DAY IN UTC", font=font(SANS_B, 9), fill=(255, 255, 255))
    items = []
    for tm, lab in TIMELINE:
        items.append((tm, lab))
    f_t = font(SANS_B, 8)
    f_l = font(SANS, 8)
    total = sum(text_w(f_t, tm) + 4 + text_w(f_l, lab) for tm, lab in items)
    total += 6 * 14  # separators
    x = 130 + max(0, (1010 - 130 - total) // 2)
    for i, (tm, lab) in enumerate(items):
        d.text((x, y0 + 4), tm, font=f_t, fill=(255, 220, 120))
        x += text_w(f_t, tm) + 4
        d.text((x, y0 + 4), lab, font=f_l, fill=(255, 255, 255))
        x += text_w(f_l, lab)
        if i < len(items) - 1:
            d.text((x + 4, y0 + 4), "\u00b7", font=f_l, fill=(180, 210, 210))
            x += 14


def draw_card(d, img, x, y, w, h, st):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255))
    d.rectangle([x, y, x + w, y + h], outline=(200, 196, 186), width=1)
    scene_h = {"L": 84, "M": 60, "S": 52}[st["size"]]
    sc = SCENES[st["scene"]](w, scene_h)
    img.paste(sc, (x, y))
    # number badge on the scene
    f_nb = font(SANS_B, 10)
    num = str(st["num"])
    d.rectangle([x + 5, y + 5, x + 21, y + 21], fill=RED)
    d.text((x + 13 - text_w(f_nb, num) / 2, y + 7), num, font=f_nb, fill=(255, 255, 255))
    cx = x + 8
    cw = w - 16
    cy = y + scene_h + 6
    bottom = y + h - 6
    # kicker
    f_k = font(SANS_B, 9 if st["size"] == "L" else 8)
    d.text((cx, cy), st["kicker"], font=f_k, fill=RED)
    cy += 13 if st["size"] == "L" else 12
    # headline
    f_h = font(SERIF_B, 17 if st["size"] == "L" else (13 if st["size"] == "M" else 12))
    hl = 21 if st["size"] == "L" else (16 if st["size"] == "M" else 15)
    max_hl = 2 if st["size"] == "L" else 3
    hlines = wrap(f_h, st["head"], cw)[:max_hl]
    for ln in hlines:
        d.text((cx, cy), ln, font=f_h, fill=INK)
        cy += hl
    # body fills the space above the footer
    f_b = font(SANS, 10 if st["size"] == "L" else (9 if st["size"] == "M" else 8))
    bl = 13 if st["size"] == "L" else (12 if st["size"] == "M" else 11)
    footer_y = bottom - 15
    why_h = 0
    if st["size"] == "L":
        why_h = 14
    avail = footer_y - why_h - cy
    max_body = max(1, avail // bl)
    blines = wrap(f_b, st["body"], cw)[:max_body]
    if len(wrap(f_b, st["body"], cw)) > max_body and blines:
        last = blines[-1]
        while last and text_w(f_b, last + " \u2026") > cw:
            last = last.rsplit(" ", 1)[0]
        blines[-1] = last + " \u2026"
    for ln in blines:
        d.text((cx, cy), ln, font=f_b, fill=(50, 50, 50))
        cy += bl
    # why-it-matters (large cards only)
    if st["size"] == "L":
        f_w = font(SANS_B, 9)
        f_w2 = font(SANS, 9)
        why = "WHY IT MATTERS: " + st["why"]
        if text_w(f_w, "WHY IT MATTERS: ") + text_w(f_w2, st["why"]) > cw:
            why_txt = st["why"]
            while text_w(f_w, "WHY IT MATTERS: ") + text_w(f_w2, why_txt + " \u2026") > cw:
                why_txt = why_txt.rsplit(" ", 1)[0]
            why_txt += " \u2026"
        else:
            why_txt = st["why"]
        d.text((cx, footer_y - 14), "WHY IT MATTERS: ", font=f_w, fill=NAVY)
        d.text((cx + text_w(f_w, "WHY IT MATTERS: "), footer_y - 14), why_txt,
               font=f_w2, fill=(50, 50, 50))
    # footer: sources left, chip right
    f_s = font(SANS, 8)
    d.text((cx, footer_y), st["src"], font=f_s, fill=GREY)
    cw_chip = int(text_w(font(SANS_B, 9), st["chip"])) + 12
    chip(d, x + w - 8 - cw_chip, footer_y - 1, st["chip"], st["color"])


def draw_bottom(d):
    y0 = 760
    # map
    d.text((14, y0), "WHERE IT HAPPENED", font=font(SANS_B, 11), fill=RED)
    draw_map(d, 14, y0 + 18, 296, 164,
             [(165, 30, 1), (215, 75, 2), (262, 72, 3), (272, 38, 4), (52, 42, 5)])
    # briefs
    bx = 322
    d.text((bx, y0), "ALSO ON FRIDAY 4 DECEMBER",
           font=font(SANS_B, 11), fill=RED)
    d.text((bx + 688 - text_w(font(SANS, 9), "21 MORE SOURCED BRIEFS"), y0 + 1),
           "21 MORE SOURCED BRIEFS", font=font(SANS, 9), fill=GREY)
    col_w = 221
    f_lead = font(SANS_B, 8)
    f_txt = font(SANS, 8)
    for i, (lead, text, src) in enumerate(BRIEFS):
        col = i // 7
        row = i % 7
        x = bx + col * (col_w + 12)
        yy = y0 + 22 + row * 23
        d.rectangle([x, yy + 3, x + 5, yy + 8], fill=RED)
        full = "%s \u2014 %s (%s)" % (lead, text, src)
        lines = wrap(f_txt, full, col_w - 24)
        # first line: bold lead + regular rest (wrap width leaves slack for bold)
        d.text((x + 9, yy), lead, font=f_lead, fill=INK)
        d.text((x + 9 + text_w(f_lead, lead), yy), lines[0][len(lead):],
               font=f_txt, fill=(50, 50, 50))
        if len(lines) > 1:
            d.text((x + 9, yy + 10), lines[1], font=f_txt, fill=(50, 50, 50))


def draw_datecheck(d):
    y0, y1 = 954, 1012
    d.rectangle([14, y0, 1010, y1], fill=(255, 248, 246))
    d.rectangle([14, y0, 1010, y1], outline=RED, width=2)
    d.text((24, y0 + 5), "DATE CHECK \u2014 NOT 4 DECEMBER, SO LEFT OUT:",
           font=font(SANS_B, 10), fill=RED)
    f = font(SANS, 9)
    cy = y0 + 20
    for ln in wrap(f, DATECHECK_LEFT_OUT, 960):
        d.text((24, cy), ln, font=f, fill=(60, 60, 60))
        cy += 12
    f_b = font(SANS_B, 9)
    d.text((24, cy), "Dated by first report: ", font=f_b, fill=NAVY)
    d.text((24 + text_w(f_b, "Dated by first report: "), cy),
           DATECHECK_DATED[len("Dated by first report: "):], font=f, fill=(60, 60, 60))
    # footer line
    d.text((14, 1016),
           "All stories happened or were first reported Fri 4 Dec 2026. "
           "Scenes are illustrations, not photos.",
           font=font(SANS, 8), fill=GREY)
    leg = "CONFIRMED 2+ outlets \u00b7 OFFICIAL agency \u00b7 CLAIM unverified \u00b7 REPORTED single-outlet"
    d.text((1010 - text_w(font(SANS, 8), leg), 1016), leg, font=font(SANS, 8), fill=GREY)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_numbers(d)
    draw_timeline(d)
    rows = [(196, 220, STORIES[0:3]), (422, 170, STORIES[3:8]), (598, 156, STORIES[8:13])]
    for ry, rh, cards in rows:
        n = len(cards)
        w = (996 - (n - 1) * 9) // n
        x = 14
        for st in cards:
            draw_card(d, img, x, ry, w, rh, st)
            x += w + 9
    draw_bottom(d)
    draw_datecheck(d)
    return img


def main():
    img = build()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
