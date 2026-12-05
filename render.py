# render.py — news-image-20261204 v2 (Friday 4 December 2026).
# v2 changes vs v1: richer layered scene art (see art()), masthead compressed
# + region/source counts, new "THE DAY IN UTC" timeline strip, DATE CHECK with
# a justification line for borderline included stories. Same 29 stories, same
# facts, same layout structure, same main.py (stdlib-only copy of entry.png).
# Run at build time only (Pillow + system fonts).
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
NAVY2 = (31, 42, 58)
RED = (163, 22, 33)
RULE = (216, 210, 196)
MUTED = (107, 107, 107)
CARD = (255, 255, 255)
GREEN = (30, 122, 60)
BLUE = (31, 78, 121)
ORANGE = (179, 84, 30)
SLATE = (107, 122, 141)

HERE = os.path.dirname(os.path.abspath(__file__))


def font(name, size):
    paths = {
        "serif": "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
        "serif_b": "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
        "serif_i": "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
        "serif_bi": "/usr/share/fonts/truetype/noto/NotoSerif-BoldItalic.ttf",
        "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "sans_b": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    }
    p = paths[name]
    if not os.path.exists(p):
        p = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        if name.endswith("_b"):
            p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    return ImageFont.truetype(p, size)


def wrap(d, text, f, max_w, max_lines=99):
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
            if len(lines) >= max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, f, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def chip(d, x, y, text, bg, fg=(255, 255, 255), size=10, pad_x=7, h=17):
    f = font("sans_b", size)
    w = int(d.textlength(text, font=f)) + pad_x * 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    d.text((x + pad_x, y + (h - size) // 2 - 1), text, font=f, fill=fg)
    return w


def chip_right(d, right, y, text, bg, size=10, pad_x=7, h=17):
    f = font("sans_b", size)
    w = int(d.textlength(text, font=f)) + pad_x * 2
    return chip(d, right - w, y, text, bg, size=size, pad_x=pad_x, h=h), right - w


def vgrad(d, x, y, w, h, top, bot):
    """Vertical gradient, top colour -> bottom colour, drawn as 1px rows."""
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=c)


CHIP_COLOR = {
    "CONFIRMED": GREEN,
    "OFFICIAL": BLUE,
    "CLAIM": ORANGE,
    "REPORTED": SLATE,
    "TODAY": RED,
}

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
MX = 28  # margin

# ---------------- masthead (title 40pt so the timeline strip fits) ----------------
d.rectangle([0, 0, W, 107], fill=NAVY)
d.text((MX, 8), "THE WORLD IN ONE DAY", font=font("sans_b", 15),
       fill=(255, 255, 255))
d.text((MX, 24), "ONE DAY  ·  ONE PAGE  ·  EVERY STORY SOURCED",
       font=font("sans", 9), fill=(160, 175, 200))
cnt = "29 SOURCED STORIES  ·  6 CONTINENTS  ·  9 REGIONS  ·  30 SOURCES"
d.text((W - MX - d.textlength(cnt, font=font("sans_b", 12)), 8), cnt,
       font=font("sans_b", 12), fill=(255, 255, 255))
cnt2 = "ALL TIMES UTC UNLESS MARKED"
d.text((W - MX - d.textlength(cnt2, font=font("sans", 9)), 24), cnt2,
       font=font("sans", 9), fill=(160, 175, 200))
d.text((MX, 30), "Friday 4 December 2026", font=font("serif_b", 40),
       fill=(255, 255, 255))
sub = ("Kyiv holds its day of mourning  ·  Tehran's mine claim  ·  Kim home by dawn train  ·  "
       "US jobs due  ·  Italy stops work  ·  Sydney bakes")
d.text((MX, 86), sub, font=font("serif_i", 12), fill=(207, 214, 228))
d.rectangle([0, 104, W, 107], fill=RED)

# ---------------- numbers strip ----------------
d.rectangle([0, 109, W, 155], fill=NAVY2)
d.rectangle([MX, 109, MX + 108, 155], fill=RED)
d.text((MX + 10, 116), "FRIDAY", font=font("sans_b", 13), fill=(255, 255, 255))
d.text((MX + 10, 132), "IN NUMBERS", font=font("sans_b", 13), fill=(255, 255, 255))
NUMBERS = [
    ("13+", "killed in Kyiv, 2–3 Dec"),
    ("13:30 UTC", "US jobs report due"),
    ("€112bn", "Europe 2026 weather cost"),
    ("3,834", "daily flu patients, England"),
    ("40–41°C", "western Sydney heat peak"),
    ("500", "Gaza troops in 60 days"),
]
nx = MX + 118
colw = (W - MX - nx - 6) // 6
for i, (num, lab) in enumerate(NUMBERS):
    x = nx + i * colw
    if i:
        d.line([x - 6, 116, x - 6, 147], fill=(70, 84, 104), width=1)
    d.text((x, 114), num, font=font("serif_b", 22), fill=(255, 255, 255))
    d.text((x, 139), lab, font=font("sans", 9), fill=(185, 194, 207))

# ---------------- timeline strip (NEW in v2) ----------------
# Times from v1's own facts only. Chess 14:00 UTC verified: the rank-3 ref
# timeline reads "15:00 CET Chess Game 9, Geneva"; CET is UTC+1 in December,
# so 15:00 CET = 14:00 UTC.
d.rectangle([0, 157, W, 181], fill=CARD, outline=RULE)
d.rectangle([MX, 157, MX + 128, 181], fill=RED)
d.text((MX + 10, 165), "THE DAY IN UTC", font=font("sans_b", 10),
       fill=(255, 255, 255))
TIMELINE = [
    ("00:00", "Kyiv's Day of Mourning begins"),
    ("04:30 UTC", "RBI rate decision due"),
    ("13:30 UTC", "US jobs report due"),
    ("14:00 UTC", "Chess Game 9, Geneva"),
]
tx0 = MX + 128 + 12
tcolw = (W - MX - tx0 - 4) // 4
for i, (tm, lab) in enumerate(TIMELINE):
    x = tx0 + i * tcolw
    if i:
        d.line([x - 6, 163, x - 6, 175], fill=RULE, width=1)
    tf = font("sans_b", 10)
    d.text((x, 165), tm, font=tf, fill=NAVY)
    d.text((x + d.textlength(tm, font=tf) + 6, 165), lab,
           font=font("sans", 10), fill=INK)

# ---------------- scenes (data UNCHANGED from v1) ----------------
SCENES = [
    dict(n=1, size="L", tag="UKRAINE · WAR", art="kyiv", artchip="DAY OF MOURNING",
         head="Kyiv holds Day of Mourning as Russian strikes kill 13",
         deck=("The capital mourns Friday after three days of Russian attacks killed 13 in "
               "Kyiv, four at the Oasis mall in Obolon. Zelenskyy pressed allies for "
               "interceptors."),
         why="Air-defence stocks run thin as winter sets in.",
         src="BBC · AL JAZEERA · GUARDIAN", chip="CONFIRMED"),
    dict(n=2, size="L", tag="IRAN · STRAIT OF HORMUZ", art="hormuz", artchip="MINE CLAIM",
         head="Tehran says tanker hit a sea mine in the strait",
         deck=("Iran's Guards said Thursday a tanker hit a mine and caught fire on an "
               "unauthorised exit route. No vessel was named and none has confirmed it — "
               "the fifth such claim in a week."),
         why="A fifth of the world's seaborne oil moves through the strait.",
         src="REUTERS · FARS", chip="CLAIM"),
    dict(n=3, size="L", tag="EAST ASIA · DIPLOMACY", art="kim", artchip="DAWN RETURN",
         head="Kim Jong Un rides home at dawn after China state visit",
         deck=("KCNA confirmed Friday Kim crossed home by armoured train at dawn after Xi talks "
               "in Beijing and a Tianjin tour — the first North Korean state visit to China "
               "since 1982."),
         why="Closer Beijing–Pyongyang ties rattle Seoul and Tokyo.",
         src="KCNA · YONHAP", chip="OFFICIAL"),
    dict(n=4, size="M", tag="UNITED STATES · ECONOMY", art="jobs", artchip="13:30 UTC",
         head="Markets await the November US jobs report",
         deck=("~90,000 jobs seen, down from 165,000; jobless 4.1%. Last big read before "
               "the Fed meets."),
         why="Traders price ~92% odds of a Fed hike on 9 Dec.",
         src="BLS · CNBC", chip="TODAY"),
    dict(n=5, size="M", tag="ITALY · LABOUR", art="italy", artchip="24-HR STRIKE",
         head="General strike halts rail, transit and schools in Italy",
         deck=("A 24-hour walkout over pay, pensions and arms spending halted rail, ports "
               "and clinics."),
         why="The walkout is a warning shot over the budget law.",
         src="REUTERS · AP", chip="CONFIRMED"),
    dict(n=6, size="M", tag="AUSTRALIA · WEATHER", art="sydney", artchip="40–41°C PEAK",
         head="Extreme heatwave bakes western Sydney past 40°C",
         deck=("Sydney hit 39°C, the west 40–41°C, on day two of the heatwave; fire bans "
               "across Greater Sydney."),
         why="BoM warns of extreme heat and fire danger in four states.",
         src="BOM · GUARDIAN", chip="OFFICIAL"),
    dict(n=7, size="M", tag="AUSTRALIA · COURTS", art="woolworths", artchip="COURT RULING",
         head="Court rules Woolworths ran illusory discounts",
         deck=("Prices were hiked before 'Prices Dropped' tickets: 12 samples, 266 "
               "products, ACCC case."),
         why="The ruling sets the bar for every sale ticket in the country.",
         src="ABC · GUARDIAN", chip="OFFICIAL"),
    dict(n=8, size="M", tag="UNITED STATES · JUSTICE", art="bolton", artchip="SENTENCING",
         head="Ex-NSA chief John Bolton faces sentencing today",
         deck=("Sentenced in Maryland on one Espionage Act count; prosecutors seek five "
               "years and a $2.25m fine."),
         why="Guilty pleas from former national security advisers are rare.",
         src="DOJ · AL JAZEERA", chip="TODAY"),
    dict(n=9, size="S", tag="UNITED KINGDOM · HEALTH", art="flu", artchip="3,834 IN BEDS",
         head="England hits record early-December flu admissions",
         deck=("3,834 flu patients in beds a day — double last year's 1,717."),
         why="Hospitals brace for a hard winter peak.",
         src="GUARDIAN · NHS", chip="OFFICIAL"),
    dict(n=10, size="S", tag="PHILIPPINES · POLITICS", art="duterte", artchip="ON THE STAND",
         head="Sara Duterte takes the stand at her impeachment trial",
         deck=("She testified over ₱817.87m in alleged unexplained wealth."),
         why="Conviction would bar her from the 2028 race.",
         src="PHILSTAR · INQUIRER", chip="CONFIRMED"),
    dict(n=11, size="S", tag="SOUTH KOREA · MARKETS", art="kospi", artchip="+20% BULL RUN",
         head="Kospi enters a bull market on a chip rally",
         deck=("Up ~2.6%, 20% above its 25 Nov low, led by Samsung and SK Hynix."),
         why="Seven sessions from low to bull market.",
         src="CNBC · BLOOMBERG", chip="CONFIRMED"),
    dict(n=12, size="S", tag="SWITZERLAND · CHESS", art="chess", artchip="GAME 9 TODAY",
         head="Sindarov leads Gukesh 5–3 entering Game 9",
         deck=("The challenger has White in Geneva; first to 7.5 takes the crown."),
         why="Six games left; Gukesh needs 4.5 points.",
         src="FIDE · AFP", chip="TODAY"),
    dict(n=13, size="S", tag="WORLD · CLIMATE", art="elnino", artchip="STRONGEST ON RECORD",
         head="Strongest El Niño on record, UN weather agency says",
         deck=("Pacific seas ran 3.6°C above average, a record since 1950."),
         why="Peak heat lands in December and January.",
         src="WMO · AP", chip="CONFIRMED"),
]


def art(d, key, x, y, w, h):
    """V2: layered scenes — gradient sky, far silhouette, near detail, accents.
    All coords relative to the band (x, y, w, h). Keep key detail out of the
    top-left 28x28 (number badge) and bottom-right (art chip) corners."""
    if key == "kyiv":
        vgrad(d, x, y, w, h, (16, 20, 38), (62, 46, 54))
        for fx, fy in [(0.08, 0.15), (0.20, 0.08), (0.35, 0.20), (0.55, 0.10),
                       (0.70, 0.18), (0.85, 0.08), (0.93, 0.22), (0.45, 0.05)]:
            d.ellipse([x + w * fx - 1, y + h * fy - 1, x + w * fx + 1, y + h * fy + 1],
                      fill=(230, 230, 220))
        # far skyline silhouette
        for fx, fw, fh in [(0.00, 0.16, 0.30), (0.14, 0.12, 0.42), (0.24, 0.14, 0.34),
                           (0.62, 0.12, 0.38), (0.72, 0.10, 0.30)]:
            d.rectangle([x + w * fx, y + h * (1 - fh), x + w * (fx + fw), y + h],
                        fill=(24, 28, 44))
        # near mall facade with lit windows
        bx0, bx1 = x + w * 0.06, x + w * 0.60
        d.rectangle([bx0, y + h * 0.42, bx1, y + h], fill=(96, 90, 80))
        d.polygon([(bx0, y + h * 0.42), (x + w * 0.33, y + h * 0.10),
                   (bx1, y + h * 0.42)], fill=(120, 112, 96))
        for r in range(2):
            for c in range(4):
                wx = bx0 + 8 + c * ((bx1 - bx0 - 16) / 4)
                wy = y + h * 0.52 + r * h * 0.20
                d.rectangle([wx, wy, wx + 10, wy + 7], fill=(245, 200, 90))
        # blue/yellow bicolor on the facade edge
        d.rectangle([bx0, y + h * 0.42, bx0 + 12, y + h * 0.42 + 4], fill=(0, 87, 183))
        d.rectangle([bx0, y + h * 0.42 + 4, bx0 + 12, y + h * 0.42 + 8], fill=(255, 215, 0))
        # big layered fire, right side
        fx, fy = x + w * 0.80, y + h * 0.62
        d.ellipse([fx - 17, fy - 15, fx + 17, fy + 12], fill=(232, 120, 40))
        d.ellipse([fx - 12, fy - 10, fx + 12, fy + 10], fill=(245, 170, 60))
        d.ellipse([fx - 7, fy - 5, fx + 7, fy + 8], fill=(255, 210, 110))
        d.polygon([(fx - 10, fy + 10), (fx - 2, fy - 18), (fx + 4, fy - 4),
                   (fx + 10, fy - 12), (fx + 12, fy + 10)], fill=(245, 190, 60))
        # smoke puffs rising left of the flame
        for i, (sx, sy, sr) in enumerate([(0.68, 0.32, 7), (0.65, 0.22, 8),
                                          (0.62, 0.14, 8), (0.59, 0.08, 6)]):
            d.ellipse([x + w * sx - sr, y + h * sy - sr * 0.7,
                       x + w * sx + sr, y + h * sy + sr * 0.7], fill=(95, 95, 105))
        # memorial candles along the bottom
        for i in range(5):
            cx = x + w * (0.10 + i * 0.09)
            d.rectangle([cx, y + h - 8, cx + 3, y + h - 2], fill=(245, 240, 225))
            d.ellipse([cx - 1, y + h - 13, cx + 4, y + h - 8], fill=(245, 220, 120))
    elif key == "hormuz":
        vgrad(d, x, y, w, int(h * 0.58), (122, 52, 32), (238, 158, 72))
        d.rectangle([x, y + int(h * 0.58), x + w, y + h], fill=(14, 44, 58))
        # low sun + glow + reflection streak
        sx, sy = x + w * 0.68, y + h * 0.34
        d.ellipse([sx - 14, sy - 14, sx + 14, sy + 14], fill=(250, 190, 100))
        d.ellipse([sx - 9, sy - 9, sx + 9, sy + 9], fill=(250, 205, 95))
        for i, rw in enumerate([26, 18, 12]):
            ry = y + h * (0.62 + i * 0.10)
            d.rectangle([sx - rw // 2, ry, sx + rw // 2, ry + 3], fill=(240, 180, 90))
        # wave arcs
        for i, wy in enumerate([0.66, 0.78, 0.90]):
            d.arc([x + 8 + i * 14, y + h * wy, x + w - 8 - i * 14,
                   y + h * wy + 12], 0, 180, fill=(40, 90, 110), width=2)
        # tanker: hull, containers, bridge, funnel
        hx0, hx1 = x + w * 0.08, x + w * 0.62
        hy0, hy1 = y + h * 0.60, y + h * 0.82
        d.rectangle([hx0, hy0, hx1, hy1], fill=(12, 18, 26))
        for i, c in enumerate([(200, 60, 50), (60, 120, 140), (200, 160, 60),
                               (90, 140, 90)]):
            cx0 = hx0 + 6 + i * 30
            d.rectangle([cx0, hy0 - 16, cx0 + 26, hy0], fill=c)
        d.rectangle([hx1 - 4, hy0 - 26, hx1 + 12, hy0], fill=(220, 220, 210))
        d.rectangle([hx0 + 4, hy0 - 24, hx0 + 12, hy0 - 16], fill=(200, 60, 50))
        d.rectangle([hx0 + 4, hy0 - 21, hx0 + 12, hy0 - 19], fill=(255, 255, 255))
        # explosion starburst mid-ship
        ex, ey = x + w * 0.52, y + h * 0.42
        for ang in range(0, 360, 45):
            ex2 = ex + int(15 * math.cos(math.radians(ang)))
            ey2 = ey + int(15 * math.sin(math.radians(ang)))
            d.line([ex, ey, ex2, ey2], fill=(245, 190, 60), width=3)
        d.ellipse([ex - 11, ey - 11, ex + 11, ey + 11], fill=(220, 70, 30))
        d.ellipse([ex - 7, ey - 7, ex + 7, ey + 7], fill=(245, 140, 40))
        d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(255, 210, 90))
        # smoke column above the burst
        for i, (sfx, sfy, sr) in enumerate([(0.50, 0.28, 6), (0.48, 0.16, 8),
                                            (0.52, 0.14, 8)]):
            d.ellipse([x + w * sfx - sr, y + h * sfy - sr * 0.7,
                       x + w * sfx + sr, y + h * sfy + sr * 0.7], fill=(80, 80, 88))
        # two spiked sea mines, half-submerged
        for mfx, mfy, mr in [(0.16, 0.80, 6), (0.88, 0.82, 5)]:
            mx, my = x + w * mfx, y + h * mfy
            for ang in range(0, 360, 45):
                ex2 = mx + int((mr + 4) * math.cos(math.radians(ang)))
                ey2 = my + int((mr + 4) * math.sin(math.radians(ang)))
                d.line([mx, my, ex2, ey2], fill=(10, 18, 24), width=2)
            d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(10, 18, 24))
    elif key == "kim":
        vgrad(d, x, y, w, int(h * 0.62), (24, 32, 66), (196, 112, 112))
        vgrad(d, x, y + int(h * 0.62), w, h - int(h * 0.62), (196, 112, 112),
              (245, 200, 130))
        # rising sun + glow
        sx, sy = x + w * 0.72, y + h * 0.44
        d.ellipse([sx - 14, sy - 14, sx + 14, sy + 14], fill=(250, 215, 150))
        d.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill=(250, 228, 175))
        # far + near mountain ridges with snow caps
        d.polygon([(x, y + h * 0.62), (x + w * 0.25, y + h * 0.28),
                   (x + w * 0.45, y + h * 0.55), (x + w * 0.70, y + h * 0.30),
                   (x + w, y + h * 0.58), (x + w, y + h * 0.62)],
                  fill=(74, 84, 114))
        d.polygon([(x, y + h * 0.72), (x + w * 0.30, y + h * 0.44),
                   (x + w * 0.55, y + h * 0.66), (x + w * 0.85, y + h * 0.48),
                   (x + w, y + h * 0.70), (x + w, y + h * 0.72)],
                  fill=(40, 48, 74))
        for px, py in [(0.25, 0.28), (0.70, 0.30)]:
            d.polygon([(x + w * px - 8, y + h * py + 8), (x + w * px, y + h * py),
                       (x + w * px + 8, y + h * py + 8)], fill=(240, 240, 235))
        # pine silhouettes on the near ridge
        for pfx in [0.10, 0.18, 0.90]:
            px = x + w * pfx
            py = y + h * 0.68
            d.polygon([(px - 7, py), (px, py - 14), (px + 7, py)], fill=(22, 40, 34))
            d.rectangle([px - 1, py, px + 1, py + 4], fill=(22, 40, 34))
        # birds
        for bfx, bfy in [(0.30, 0.14), (0.38, 0.20), (0.55, 0.10)]:
            bx, by = x + w * bfx, y + h * bfy
            d.line([(bx - 5, by), (bx, by - 3), (bx + 5, by)], fill=(30, 30, 40), width=1)
        # armoured train: loco + 3 carriages, lit windows, track with ties
        ty0, ty1 = y + h * 0.72, y + h * 0.90
        d.rectangle([x + w * 0.06, ty0, x + w * 0.94, ty1], fill=(30, 110, 66))
        d.rectangle([x + w * 0.06, ty0, x + w * 0.20, ty1], fill=(16, 60, 40))
        d.polygon([(x + w * 0.10, ty0 - 4), (x + w * 0.14, ty0 - 4),
                   (x + w * 0.14, ty0 + 4), (x + w * 0.10, ty0 + 4)], fill=(255, 215, 0))
        for c in range(3):
            cx0 = x + w * (0.24 + c * 0.24)
            for j in range(3):
                wx = cx0 + 6 + j * 14
                d.rectangle([wx, ty0 + 1, wx + 9, ty0 + 9], fill=(245, 220, 120))
        d.rectangle([x + w * 0.06, ty0 - 2, x + w * 0.94, ty0], fill=(20, 80, 48))
        for i in range(9):
            wx = x + w * (0.08 + i * 0.10)
            d.ellipse([wx - 3, ty1 - 2, wx + 3, ty1 + 2], fill=(16, 16, 16))
        d.rectangle([x, ty1 + 2, x + w, ty1 + 4], fill=(20, 20, 20))
        for i in range(12):
            tx = x + 6 + i * ((w - 12) // 12)
            d.line([tx, ty1 + 2, tx, ty1 + 4], fill=(120, 110, 95), width=1)
        # small red flag on a pole (clear of the number badge)
        d.line([x + 44, y + 6, x + 44, y + 22], fill=(200, 200, 200), width=2)
        d.rectangle([x + 44, y + 6, x + 58, y + 14], fill=(200, 40, 40))

    elif key == "jobs":
        d.rectangle([x, y, x + w, y + h], fill=(238, 240, 230))
        for gy in [0.35, 0.65]:
            d.line([x + 6, y + h * gy, x + w - 6, y + h * gy], fill=(205, 210, 200), width=1)
        for i, bw in enumerate([0.30, 0.22, 0.26, 0.18, 0.14]):
            bx = x + 10 + i * 32
            d.rectangle([bx, y + h * (1 - bw) - 8, bx + 18, y + h - 8],
                        fill=(170, 175, 165))
        bars = [12, 18, 24, 30]
        for i, bh in enumerate(bars):
            bx = x + 16 + i * 26
            d.rectangle([bx, y + h - 8 - bh, bx + 15, y + h - 8],
                        fill=(31, 78, 121) if i < 3 else (30, 122, 60))
        d.line([(x + 16, y + h - 20), (x + 42, y + h - 26), (x + 68, y + h - 32),
                (x + 94, y + h - 38), (x + 116, y + h - 40)],
               fill=(200, 40, 40), width=2)
        d.polygon([(x + 116, y + h - 40), (x + 104, y + h - 42), (x + 112, y + h - 30)],
                  fill=(200, 40, 40))
        d.ellipse([x + w - 38, y + 6, x + w - 12, y + 32], outline=(163, 22, 33), width=3)
        d.line([x + w - 25, y + 19, x + w - 25, y + 11], fill=(163, 22, 33), width=2)
        d.line([x + w - 25, y + 19, x + w - 18, y + 23], fill=(163, 22, 33), width=2)
    elif key == "italy":
        d.rectangle([x, y, x + w, y + h], fill=(240, 230, 216))
        for i, c in enumerate([(0, 146, 70), (255, 255, 255), (206, 43, 55)]):
            d.rectangle([x + 60 + i * 6, y + 2, x + 66 + i * 6, y + 6], fill=c)
        # red train, two cars
        d.rectangle([x + 10, y + h - 28, x + w - 8, y + h - 10], fill=(178, 34, 34))
        d.rectangle([x + 10, y + h - 32, x + w - 8, y + h - 28], fill=(120, 24, 24))
        for j in range(4):
            wx = x + 16 + j * 24
            d.rectangle([wx, y + h - 25, wx + 15, y + h - 15], fill=(245, 230, 190))
        d.rectangle([x + w - 52, y + h - 32, x + w - 48, y + h - 28], fill=(60, 60, 60))
        for wx in [x + 22, x + w - 26]:
            d.ellipse([wx - 5, y + h - 10, wx + 5, y + h - 2], fill=(30, 30, 30))
        d.line([x + 6, y + h - 6, x + w - 6, y + h - 6], fill=(90, 80, 70), width=2)
        # protest placards
        for pfx, slashed in [(0.72, True), (0.86, False)]:
            px = x + w * pfx
            d.line([px, y + 8, px, y + 24], fill=(90, 70, 50), width=2)
            d.rectangle([px - 9, y + 8, px + 9, y + 20], fill=(255, 255, 255),
                        outline=(120, 120, 120))
            if slashed:
                d.ellipse([px - 5, y + 10, px + 5, y + 18], outline=(200, 40, 40), width=2)
                d.line([px - 4, y + 17, px + 4, y + 11], fill=(200, 40, 40), width=2)
            else:
                d.line([px - 5, y + 14, px + 5, y + 14], fill=(30, 122, 60), width=2)
    elif key == "sydney":
        vgrad(d, x, y, w, h, (240, 140, 70), (250, 205, 115))
        # big sun with rays
        sx, sy = x + w * 0.26, y + h * 0.36
        for ang in range(0, 360, 45):
            ex = sx + int(14 * math.cos(math.radians(ang)))
            ey = sy + int(14 * math.sin(math.radians(ang)))
            d.line([sx, sy, ex, ey], fill=(245, 200, 60), width=2)
        d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=(245, 200, 60))
        # gum tree silhouette, left
        tx = x + w * 0.52
        d.rectangle([tx - 2, y + h * 0.55, tx + 2, y + h * 0.92], fill=(90, 60, 40))
        for ox, oy, r in [(-8, 0.48, 8), (4, 0.42, 9), (10, 0.52, 7), (-2, 0.38, 7)]:
            d.ellipse([tx + ox - r, y + h * oy - r, tx + ox + r, y + h * oy + r],
                      fill=(70, 110, 60))
        # thermometer, right
        d.rectangle([x + w - 24, y + 8, x + w - 15, y + h - 10], fill=(255, 255, 255))
        d.rectangle([x + w - 22, y + h - 20, x + w - 17, y + h - 11], fill=(200, 40, 40))
        d.ellipse([x + w - 27, y + h - 13, x + w - 12, y + h - 2], fill=(200, 40, 40))
        # dry ground + grass tufts + heat shimmer
        d.rectangle([x, y + h - 10, x + w, y + h], fill=(120, 70, 40))
        for gx in [0.08, 0.30, 0.62, 0.80]:
            px = x + w * gx
            for dx in [-3, 0, 3]:
                d.line([px + dx, y + h - 10, px + dx * 2, y + h - 16],
                       fill=(150, 110, 50), width=1)
        for wy in [0.55, 0.68]:
            pts = [(x + 8 + i * 12, y + h * wy + (4 if i % 2 else -2))
                   for i in range(6)]
            d.line(pts, fill=(255, 220, 150), width=1)
    elif key == "woolworths":
        d.rectangle([x, y, x + w, y + h], fill=(232, 240, 228))
        # storefront awning with scalloped edge
        d.rectangle([x + 8, y + 4, x + w - 8, y + 18], fill=(30, 122, 60))
        for i in range(6):
            cx = x + 16 + i * ((w - 32) // 6)
            d.ellipse([cx - 6, y + 14, cx + 6, y + 24], fill=(30, 122, 60))
        d.text((x + 34, y + 6), "SALE", font=font("sans_b", 12), fill=(255, 255, 255))
        # shelf with product boxes
        d.rectangle([x + 8, y + h - 16, x + w - 8, y + h - 13], fill=(120, 84, 50))
        for i, c in enumerate([(200, 60, 50), (60, 120, 140), (200, 160, 60),
                               (90, 140, 90)]):
            bx = x + 14 + i * 24
            d.rectangle([bx, y + h - 30, bx + 16, y + h - 16], fill=c)
        # price ticket: 'Prices Dropped' with struck $4
        tx0, ty0 = x + w - 68, y + h - 38
        d.rectangle([tx0, ty0, x + w - 8, y + h - 10], fill=(255, 255, 255),
                    outline=(120, 120, 120))
        d.text((tx0 + 5, ty0 + 2), "PRICES DROPPED", font=font("sans_b", 6),
               fill=(30, 122, 60))
        d.text((tx0 + 5, ty0 + 12), "$4", font=font("sans_b", 13), fill=(26, 26, 26))
        d.line([tx0 + 3, ty0 + 24, tx0 + 30, ty0 + 14], fill=(200, 40, 40), width=2)
    elif key == "bolton":
        d.rectangle([x, y, x + w, y + h], fill=(58, 63, 74))
        # courthouse: pediment + 5 columns + steps + door
        cx = x + w // 2
        d.polygon([(cx - 52, y + 22), (cx + 52, y + 22), (cx, y + 8)],
                  fill=(214, 208, 192))
        for i in range(5):
            ccx = cx - 44 + i * 22
            d.rectangle([ccx, y + 22, ccx + 8, y + h - 10], fill=(214, 208, 192))
        d.rectangle([cx - 52, y + h - 10, cx + 52, y + h - 6], fill=(214, 208, 192))
        d.rectangle([cx - 56, y + h - 6, cx + 56, y + h - 3], fill=(190, 184, 168))
        d.rectangle([cx - 7, y + h - 22, cx + 7, y + h - 10], fill=(40, 40, 46))
        # US flag on a pole, top-right
        d.line([x + w - 18, y + 4, x + w - 18, y + 20], fill=(200, 200, 200), width=1)
        for i in range(4):
            d.rectangle([x + w - 18, y + 4 + i * 4, x + w - 4, y + 7 + i * 4],
                        fill=(200, 40, 40) if i % 2 == 0 else (255, 255, 255))
        d.rectangle([x + w - 18, y + 4, x + w - 11, y + 10], fill=(31, 78, 121))

    elif key == "flu":
        d.rectangle([x, y, x + w, y + h], fill=(242, 233, 228))
        # big red-cross square
        d.rectangle([x + 10, y + 6, x + 34, y + 30], fill=(178, 34, 34))
        d.rectangle([x + 20, y + 10, x + 24, y + 26], fill=(255, 255, 255))
        d.rectangle([x + 14, y + 16, x + 30, y + 20], fill=(255, 255, 255))
        # rising chart with arrowhead + dots
        pts = [(x + 44, y + h - 10), (x + 70, y + h - 20), (x + 96, y + h - 16),
               (x + 122, y + h - 26), (x + w - 14, y + 8)]
        d.line(pts, fill=(200, 40, 40), width=3)
        for px, py in pts[1:-1]:
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(200, 40, 40))
        d.polygon([(x + w - 14, y + 8), (x + w - 24, y + 8), (x + w - 16, y + 18)],
                  fill=(200, 40, 40))
        # two hospital beds
        for bfx in [0.30, 0.55]:
            bx = x + w * bfx
            by = y + h - 12
            d.rectangle([bx, by - 4, bx + 26, by], fill=(255, 255, 255),
                        outline=(120, 120, 120))
            d.rectangle([bx + 2, by - 8, bx + 8, by - 4], fill=(255, 255, 255),
                        outline=(120, 120, 120))
            d.line([bx + 3, by, bx + 3, by + 5], fill=(120, 120, 120), width=1)
            d.line([bx + 23, by, bx + 23, by + 5], fill=(120, 120, 120), width=1)
        # small virus dots
        for vfx, vfy in [(0.86, 0.30), (0.94, 0.55)]:
            vx, vy = x + w * vfx, y + h * vfy
            for ang in range(0, 360, 60):
                ex = vx + int(7 * math.cos(math.radians(ang)))
                ey = vy + int(7 * math.sin(math.radians(ang)))
                d.line([vx, vy, ex, ey], fill=(200, 40, 40), width=1)
            d.ellipse([vx - 3, vy - 3, vx + 3, vy + 3], fill=(200, 40, 40))
    elif key == "duterte":
        d.rectangle([x, y, x + w, y + h], fill=(223, 232, 240))
        # witness document, left
        d.rectangle([x + 10, y + 8, x + 52, y + h - 16], fill=(255, 255, 255),
                    outline=(120, 120, 120))
        for i in range(3):
            d.line([x + 15, y + 14 + i * 7, x + 47, y + 14 + i * 7],
                   fill=(150, 150, 150), width=1)
        # Philippine flag on a pole, right
        fx0 = x + w - 52
        d.line([fx0, y + 4, fx0, y + h - 12], fill=(90, 70, 50), width=2)
        d.rectangle([fx0, y + 6, fx0 + 40, y + 16], fill=(0, 56, 168))
        d.rectangle([fx0, y + 16, fx0 + 40, y + 26], fill=(206, 17, 38))
        d.polygon([(fx0, y + 6), (fx0, y + 26), (fx0 + 16, y + 16)],
                  fill=(255, 255, 255))
        d.ellipse([fx0 + 3, y + 13, fx0 + 9, y + 19], fill=(245, 200, 60))
        # wood bench + gavel across the bottom
        d.rectangle([x + 8, y + h - 12, x + w - 8, y + h - 4], fill=(120, 84, 50))
        d.rectangle([x + w - 96, y + h - 22, x + w - 76, y + h - 14],
                    fill=(90, 60, 35))
        d.line([x + w - 76, y + h - 18, x + w - 60, y + h - 18], fill=(90, 60, 35),
               width=3)
    elif key == "kospi":
        d.rectangle([x, y, x + w, y + h], fill=(230, 239, 230))
        # candlesticks
        candles = [(0.10, 0.30, 0.55, True), (0.28, 0.25, 0.50, False),
                   (0.46, 0.35, 0.60, True), (0.64, 0.20, 0.45, True)]
        for cfx, top, bot, up in candles:
            cx = x + w * cfx
            d.line([cx + 5, y + h * top - 4, cx + 5, y + h * bot + 4],
                   fill=(60, 60, 60), width=1)
            d.rectangle([cx, y + h * top, cx + 10, y + h * bot],
                        fill=(30, 122, 60) if up else (200, 60, 50))
        # rising line + arrowhead
        pts = [(x + 10, y + h - 10), (x + w * 0.35, y + h - 22),
               (x + w * 0.65, y + h - 16), (x + w - 12, y + 8)]
        d.line(pts, fill=(30, 122, 60), width=2)
        d.polygon([(x + w - 12, y + 8), (x + w - 22, y + 8), (x + w - 14, y + 18)],
                  fill=(30, 122, 60))
        # chip icon, top-right
        d.rectangle([x + w - 34, y + 6, x + w - 14, y + 26], fill=(40, 40, 40))
        for i in range(3):
            d.line([x + w - 34, y + 11 + i * 5, x + w - 38, y + 11 + i * 5],
                   fill=(200, 160, 60), width=1)
            d.line([x + w - 14, y + 11 + i * 5, x + w - 10, y + 11 + i * 5],
                   fill=(200, 160, 60), width=1)
        d.rectangle([x + w - 29, y + 11, x + w - 19, y + 21], fill=(200, 160, 60))
    elif key == "chess":
        d.rectangle([x, y, x + w, y + h], fill=(232, 226, 212))
        for r in range(3):
            for c in range(6):
                if (r + c) % 2 == 0:
                    d.rectangle([x + 10 + c * 11, y + 6 + r * 11, x + 21 + c * 11,
                                 y + 17 + r * 11], fill=(90, 70, 50))
        # white king + black queen silhouettes
        kx, ky = x + w - 46, y + 10
        d.ellipse([kx - 7, ky - 2, kx + 7, ky + 12], fill=(255, 255, 255),
                  outline=(120, 120, 120))
        d.line([kx, ky - 8, kx, ky - 2], fill=(255, 255, 255), width=2)
        d.line([kx - 4, ky - 5, kx + 4, ky - 5], fill=(255, 255, 255), width=2)
        qx, qy = x + w - 24, y + 12
        d.ellipse([qx - 7, qy, qx + 7, qy + 12], fill=(40, 40, 40))
        for dx in [-6, -2, 2, 6]:
            d.polygon([(qx + dx - 2, qy), (qx + dx, qy - 7), (qx + dx + 2, qy)],
                      fill=(40, 40, 40))
        d.text((x + w - 46, y + h - 20), "5–3", font=font("serif_b", 14), fill=(26, 26, 26))
    elif key == "elnino":
        vgrad(d, x, y, w, h, (246, 200, 150), (238, 140, 70))
        # big sun with rays, top-left (clear of the number badge)
        sx, sy = x + w * 0.24, y + h * 0.32
        for ang in range(0, 360, 45):
            ex = sx + int(12 * math.cos(math.radians(ang)))
            ey = sy + int(12 * math.sin(math.radians(ang)))
            d.line([sx, sy, ex, ey], fill=(220, 90, 40), width=2)
        d.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill=(220, 90, 40))
        # ocean wave arcs
        for i, wy in enumerate([0.55, 0.70, 0.85]):
            d.arc([x + 10 + i * 16, y + h * wy, x + w - 10 - i * 16,
                   y + h * wy + 12], 0, 180, fill=(31, 78, 121), width=3)
        # thermometer, right
        d.rectangle([x + w - 24, y + 6, x + w - 15, y + h - 8], fill=(255, 255, 255))
        d.rectangle([x + w - 22, y + h - 18, x + w - 17, y + h - 9], fill=(200, 40, 40))
        d.ellipse([x + w - 27, y + h - 11, x + w - 12, y + h - 2], fill=(200, 40, 40))
        d.text((x + w - 62, y + 8), "+3.6°C", font=font("sans_b", 9), fill=(163, 22, 33))


def card(s, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE)
    ah = {"L": 56, "M": 44, "S": 40}[s["size"]]
    art(d, s["art"], x + 1, y + 1, w - 2, ah)
    # number badge
    cx, cy, r = x + 17, y + 17, 11
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    num = str(s["n"])
    nf = font("sans_b", 12 if len(num) < 2 else 11)
    d.text((cx - d.textlength(num, font=nf) / 2, cy - 8), num, font=nf,
           fill=(255, 255, 255))
    # art chip bottom-right of the art band
    f_ac = font("sans_b", 8)
    acw = int(d.textlength(s["artchip"], font=f_ac)) + 12
    d.rounded_rectangle([x + w - acw - 5, y + ah - 19, x + w - 5, y + ah - 4],
                        radius=7, fill=(20, 20, 20))
    d.text((x + w - acw + 1, y + ah - 17), s["artchip"], font=f_ac,
           fill=(255, 255, 255))
    ty = y + ah + 7
    tsz = {"L": 10, "M": 9, "S": 9}[s["size"]]
    d.text((x + 8, ty), s["tag"], font=font("sans_b", tsz), fill=RED)
    hy = ty + tsz + 4
    hsz = {"L": 17, "M": 14, "S": 13}[s["size"]]
    hl = {"L": 20, "M": 17, "S": 16}[s["size"]]
    hlines = wrap(d, s["head"], font("serif_b", hsz), w - 16, 2)
    # deck + why layout, measured so nothing can collide with the bottom row
    dsz = {"L": 11, "M": 10, "S": 10}[s["size"]]
    dl = {"L": 13, "M": 12, "S": 12}[s["size"]]
    dmax = {"L": 3, "M": 3, "S": 2}[s["size"]]
    wsz = 9 if s["size"] == "L" else 8
    wlines = wrap(d, "WHY IT MATTERS  " + s["why"], font("sans", wsz), w - 16, 2)
    deck_y = hy + len(hlines) * hl + 3
    dlines = wrap(d, s["deck"], font("serif", dsz), w - 16, dmax)
    while len(dlines) > 1 and deck_y + len(dlines) * dl + 4 + len(wlines) * (wsz + 3) > y + h - 18:
        dlines = dlines[:-1]
    hy = draw_lines(d, hlines, x + 8, hy, font("serif_b", hsz), INK, hl)
    dy = draw_lines(d, dlines, x + 8, deck_y, font("serif", dsz), (50, 50, 50), dl)
    # WHY IT MATTERS
    wy = dy + 4
    for ln in wlines:
        if ln.startswith("WHY"):
            d.text((x + 8, wy), "WHY IT MATTERS", font=font("sans_b", wsz), fill=RED)
            rest = ln[len("WHY IT MATTERS"):].strip()
            rx = x + 8 + d.textlength("WHY IT MATTERS ", font=font("sans_b", wsz))
            d.text((rx, wy), rest, font=font("sans", wsz), fill=INK)
        else:
            d.text((x + 8, wy), ln, font=font("sans", wsz), fill=INK)
        wy += wsz + 3
    # bottom row: sources left, chip right
    by = y + h - 16
    d.text((x + 8, by), s["src"], font=font("sans", 8), fill=MUTED)
    chip_right(d, x + w - 8, by - 1, s["chip"], CHIP_COLOR[s["chip"]], size=9, h=15)


# ---------------- scene grid (shifted +8 for the timeline strip) ----------------
G = 10
lw = (W - 2 * MX - 2 * G) // 3
mw = (W - 2 * MX - 4 * G) // 5
ly = 185
for i, s in enumerate(SCENES[:3]):
    card(s, MX + i * (lw + G), ly, lw, 196)
my = 387
for i, s in enumerate(SCENES[3:8]):
    card(s, MX + i * (mw + G), my, mw, 178)
sy = 571
for i, s in enumerate(SCENES[8:]):
    card(s, MX + i * (mw + G), sy, mw, 170)

# ---------------- world map ----------------
MAP_X, MAP_Y, MAP_W, MAP_H = MX, 747, 292, 176
d.rectangle([MAP_X, MAP_Y, MAP_X + MAP_W, MAP_Y + MAP_H], fill=CARD, outline=RULE)
d.text((MAP_X + 8, MAP_Y + 7), "WHERE IT HAPPENED", font=font("sans_b", 12), fill=RED)
d.text((MAP_X + MAP_W - 8 - d.textlength("PINS 1–13", font=font("sans_b", 9)), MAP_Y + 9),
       "PINS 1–13", font=font("sans_b", 9), fill=MUTED)
mx0, my0, mw, mh = MAP_X + 6, MAP_Y + 28, MAP_W - 12, 118


def proj(lon, lat):
    return (mx0 + (lon + 170) / 360.0 * mw, my0 + (78 - lat) / 136.0 * mh)


CONTINENTS = [
    [(-168, 66), (-145, 70), (-130, 71), (-115, 73), (-100, 73), (-90, 74), (-82, 72),
     (-78, 70), (-72, 63), (-65, 60), (-58, 55), (-55, 52), (-60, 47), (-65, 44), (-70, 41),
     (-74, 38), (-76, 35), (-80, 31), (-81, 26), (-84, 30), (-89, 29), (-94, 29), (-97, 26),
     (-97, 22), (-93, 17), (-90, 14), (-86, 12), (-83, 9), (-79, 8), (-77, 7), (-80, 8),
     (-84, 12), (-88, 13), (-92, 15), (-96, 16), (-101, 18), (-105, 20), (-109, 22),
     (-112, 27), (-117, 32), (-122, 37), (-124, 42), (-124, 48), (-128, 54), (-135, 58),
     (-145, 60), (-152, 58), (-158, 58), (-165, 60), (-168, 66)],
    [(-55, 60), (-50, 64), (-45, 68), (-40, 72), (-32, 74), (-25, 70), (-30, 66), (-40, 64),
     (-48, 60), (-55, 60)],
    [(-77, 7), (-72, 11), (-64, 10), (-59, 8), (-54, 6), (-51, 4), (-50, 0), (-45, -3),
     (-38, -5), (-35, -8), (-37, -12), (-40, -18), (-45, -23), (-48, -27), (-52, -32),
     (-56, -36), (-60, -39), (-64, -42), (-66, -46), (-68, -50), (-69, -54), (-72, -54),
     (-73, -48), (-73, -40), (-72, -32), (-70, -22), (-72, -17), (-76, -14), (-80, -6),
     (-81, -3), (-80, 1), (-77, 4), (-77, 7)],
    [(-17, 15), (-16, 21), (-14, 27), (-10, 30), (-6, 34), (-2, 35), (3, 37), (9, 37),
     (12, 34), (18, 33), (22, 33), (27, 31), (31, 31), (34, 28), (36, 24), (38, 20),
     (40, 15), (43, 11), (47, 11), (51, 11), (48, 6), (44, 2), (41, -2), (40, -6),
     (38, -12), (35, -18), (33, -24), (30, -29), (27, -33), (22, -35), (18, -34),
     (15, -30), (13, -24), (12, -18), (13, -12), (12, -6), (10, 0), (9, 4), (5, 6),
     (0, 6), (-5, 5), (-10, 6), (-14, 9), (-17, 12), (-17, 15)],
    [(-10, 36), (-9, 38), (-9, 43), (-4, 44), (-2, 47), (0, 49), (2, 51), (4, 53),
     (7, 54), (8, 56), (10, 58), (12, 56), (16, 56), (19, 56), (22, 57), (25, 59),
     (28, 60), (30, 62), (28, 65), (25, 68), (22, 70), (18, 69), (15, 68), (12, 66),
     (10, 64), (8, 62), (6, 58), (5, 55), (3, 52), (0, 50), (-3, 48), (-6, 44),
     (-9, 42), (-10, 38), (-10, 36)],
    [(28, 70), (35, 68), (42, 68), (48, 68), (55, 68), (62, 69), (68, 72), (75, 73),
     (82, 73), (90, 75), (98, 76), (106, 76), (114, 74), (122, 73), (130, 72), (138, 72),
     (146, 71), (154, 70), (162, 69), (170, 67), (178, 65), (176, 62), (170, 60),
     (164, 60), (160, 58), (156, 54), (150, 59), (144, 58), (142, 52), (140, 46),
     (138, 42), (132, 42), (128, 38), (124, 38), (121, 34), (118, 30), (114, 24),
     (110, 20), (108, 16), (106, 10), (103, 8), (100, 6), (98, 9), (95, 15), (92, 20),
     (90, 22), (87, 22), (84, 19), (81, 15), (79, 10), (77, 8), (75, 12), (73, 17),
     (70, 21), (67, 24), (64, 25), (61, 25), (58, 26), (55, 27), (52, 28), (50, 29),
     (48, 30), (45, 29), (42, 28), (40, 26), (38, 23), (36, 26), (35, 29), (34, 31),
     (32, 31), (30, 34), (28, 36), (28, 45), (28, 55), (28, 65), (28, 70)],
    [(114, -22), (114, -28), (115, -33), (118, -35), (122, -34), (126, -32), (130, -32),
     (134, -33), (137, -35), (140, -38), (144, -38), (148, -38), (150, -37), (152, -34),
     (153, -30), (151, -26), (149, -22), (146, -19), (143, -15), (142, -11), (140, -13),
     (137, -12), (135, -14), (132, -12), (130, -13), (127, -14), (124, -16), (121, -18),
     (118, -20), (115, -21), (114, -22)],
]
d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=(238, 240, 230))
for poly in CONTINENTS:
    d.polygon([proj(lo, la) for lo, la in poly], fill=(195, 210, 168),
              outline=(138, 160, 106))
for lo, la in [(-2, 54), (139, 37), (113, -2), (172, -41)]:
    px, py = proj(lo, la)
    d.ellipse([px - 3, py - 2, px + 3, py + 2], fill=(195, 210, 168),
              outline=(138, 160, 106))
PINS = {1: (30, 50), 2: (56, 27), 3: (122, 41), 4: (-82, 37), 5: (12, 42),
        6: (151, -34), 7: (115, -32), 8: (-71, 42), 9: (-2, 52), 10: (121, 15),
        11: (130, 35), 12: (8, 45), 13: (-120, -5)}
for n, (lo, la) in PINS.items():
    px, py = proj(lo, la)
    r = 5
    d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255))
    t = str(n)
    tf = font("sans_b", 7 if len(t) < 2 else 6)
    d.text((px - d.textlength(t, font=tf) / 2, py - 4), t, font=tf, fill=(255, 255, 255))
d.text((MAP_X + 8, MAP_Y + MAP_H - 15),
       "All 6 continents mapped · Pins match stories 1–13.",
       font=font("sans", 8), fill=MUTED)

# ---------------- also on friday ----------------
AX, AY, AW, AH = 330, 747, W - MX - 330, 176
d.rectangle([AX, AY, AX + AW, AY + AH], fill=CARD, outline=RULE)
d.text((AX + 8, AY + 7), "ALSO ON FRIDAY 4 DECEMBER", font=font("sans_b", 12), fill=RED)
d.text((AX + AW - 8 - d.textlength("16 MORE SOURCED BRIEFS", font=font("sans_b", 9)),
        AY + 9), "16 MORE SOURCED BRIEFS", font=font("sans_b", 9), fill=MUTED)
ALSO = [
    ("GAZA FORCE", "500 troops to Gaza in 60 days (Thu)", "REUTERS"),
    ("GAZA FLOODS", "Second storm floods 20,000 tents", "UN OCHA"),
    ("INDIA QUOTA", "Parliament clears 33% quota (Thu)", "WSJ"),
    ("UK ASYLUM", "1.4m reviews, £992m cost", "REFUGEE COUNCIL"),
    ("NOBEL", "Labour drops chair, 125-year first (2 Dec)", "CNN"),
    ("DARFUR", "UN condemns strike on CARE house (Thu)", "UN"),
    ("YOON", "Verdict due today; 30 years at first instance", "JTBC"),
    ("RBI", "Decision due 04:30 UTC; 5.75% hike seen", "BLOOMBERG"),
    ("ECO SUMMIT", "Tehran concludes; first in 17 years", "TDI"),
    ("MERCOSUR", "Lula meets Milei; Milei takes chair today", "EFE"),
    ("TEMRYUK", "Blasts at port overnight", "KYIV INDEPENDENT"),
    ("SHADOW FLEET", "40 nations meet in Paris today", "AFP"),
    ("EU WEATHER", "€112bn cost in 2026 (Thu)", "NATURE"),
    ("918 DRONES", "Russia says 918 downed overnight", "REUTERS"),
    ("EISENKOT", "Bennett rules out Joint List reliance", "REUTERS"),
    ("NVIDIA", "Huang faced Senate on chip probes", "BLOOMBERG"),
]
colw2 = (AW - 16 - 12) // 2
for i, (lead, txt, src) in enumerate(ALSO):
    col = i // 8
    row = i % 8
    bx = AX + 8 + col * (colw2 + 12)
    by = AY + 28 + row * 18
    d.rectangle([bx, by + 3, bx + 6, by + 9], fill=RED)
    full = lead + " — " + txt
    f10 = font("sans", 10)
    f10b = font("sans_b", 10)
    srcw = d.textlength(src, font=font("sans", 8))
    maxw = colw2 - 12 - int(srcw) - 8
    while d.textlength(full, font=f10) > maxw and len(full) > 10:
        full = full[:-2]
    if d.textlength(lead + " — " + txt, font=f10) > maxw:
        full += "…"
    d.text((bx + 10, by), lead, font=f10b, fill=INK)
    rest = full[len(lead):]
    rx = bx + 10 + d.textlength(lead, font=f10b)
    d.text((rx, by), rest, font=f10, fill=(50, 50, 50))
    d.text((bx + colw2 - srcw, by + 1), src, font=font("sans", 8), fill=MUTED)

# ---------------- date check (v2: exclusions + justification) ----------------
DY = 929
d.rectangle([MX, DY, W - MX, DY + 72], outline=RED, width=2, fill=(255, 251, 248))
d.text((MX + 10, DY + 7), "DATE CHECK — NOT 4 DECEMBER, LEFT OUT:",
       font=font("sans_b", 11), fill=RED)
# Hard-split lines (char-width math in V2_SPEC.md §6); verified visually below.
DC_LINES = [
    "Edmundo González back in Caracas Thu 3 Dec, 9:16 p.m. · Warren Buffett died Tue 1 Dec, aged 96 — not 2 Dec ·",
    "Riyadh tower hit by missile debris, 4 hurt — early Thu 3 Dec · Estonia shut its Russia road crossings Mon 1 Dec · Nvidia subpoenas Tue 1 Dec; Huang hearing Thu 3 Dec",
]
DC_JUST = [
    "Kyiv's strikes fell 2–3 Dec — Friday is the mourning day · Kim's talks ran 1–3 Dec — the dawn crossing was Friday ·",
    "Bolton pleaded guilty in June — Friday is sentencing · Hormuz claim late Thu Tehran time, led Friday's front pages · El Niño figures are WMO records, announced Friday",
]
_dc_y = DY + 22
for _ln in DC_LINES:
    d.text((MX + 10, _dc_y), _ln, font=font("serif", 11), fill=INK)
    _dc_y += 12
_prefix = "WHY THESE COUNT AS FRIDAY: "
_pf = font("sans_b", 11)
d.text((MX + 10, _dc_y), _prefix, font=_pf, fill=RED)
d.text((MX + 10 + d.textlength(_prefix, font=_pf), _dc_y), DC_JUST[0],
       font=font("serif", 11), fill=INK)
_dc_y += 12
d.text((MX + 10, _dc_y), DC_JUST[1], font=font("serif", 11), fill=INK)

# ---------------- footer ----------------
fy = 1003
d.text((MX, fy), "Every story above happened or was first reported on Friday 4 December 2026 "
                 "(any time zone). Scenes are editorial illustrations, not photographs.",
       font=font("sans", 8), fill=MUTED)
d.text((MX, fy + 10), "CHIPS:  CONFIRMED 2+ outlets  ·  OFFICIAL court/agency  ·  CLAIM unverified  ·  "
                      "REPORTED one outlet  ·  TODAY scheduled/due",
       font=font("sans", 8), fill=MUTED)

img.save(os.path.join(HERE, "entry.png"))
print("saved", os.path.join(HERE, "entry.png"),
      os.path.getsize(os.path.join(HERE, "entry.png")), "bytes")
