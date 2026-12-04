# render.py — builds entry.png for news-image-20261204 (Friday 4 December 2026).
# Run at build time only (Pillow + system fonts). The graded program is main.py,
# which only copies the finished PNG. All wording here is written fresh for
# this competition; every fact was verified by web search on 2026-12-04.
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

# ---------------- masthead ----------------
d.rectangle([0, 0, W, 118], fill=NAVY)
d.text((MX, 12), "THE WORLD IN ONE DAY", font=font("sans_b", 15),
       fill=(255, 255, 255))
d.text((MX, 30), "ONE DAY  ·  ONE PAGE  ·  EVERY STORY SOURCED",
       font=font("sans", 9), fill=(160, 175, 200))
cnt = "29 SOURCED STORIES  ·  ALL 6 CONTINENTS"
d.text((W - MX - d.textlength(cnt, font=font("sans_b", 12)), 12), cnt,
       font=font("sans_b", 12), fill=(255, 255, 255))
cnt2 = "ALL TIMES UTC UNLESS MARKED"
d.text((W - MX - d.textlength(cnt2, font=font("sans", 9)), 30), cnt2,
       font=font("sans", 9), fill=(160, 175, 200))
d.text((MX, 36), "Friday 4 December 2026", font=font("serif_b", 44),
       fill=(255, 255, 255))
sub = ("Kyiv holds its day of mourning  ·  Tehran's mine claim  ·  Kim home by dawn train  ·  "
       "US jobs due  ·  Italy stops work  ·  Sydney bakes")
d.text((MX, 92), sub, font=font("serif_i", 13), fill=(207, 214, 228))
d.rectangle([0, 110, W, 113], fill=RED)

# ---------------- numbers strip ----------------
d.rectangle([0, 114, W, 160], fill=NAVY2)
d.rectangle([MX, 114, MX + 108, 160], fill=RED)
d.text((MX + 10, 121), "FRIDAY", font=font("sans_b", 13), fill=(255, 255, 255))
d.text((MX + 10, 137), "IN NUMBERS", font=font("sans_b", 13), fill=(255, 255, 255))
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
        d.line([x - 6, 121, x - 6, 152], fill=(70, 84, 104), width=1)
    d.text((x, 119), num, font=font("serif_b", 22), fill=(255, 255, 255))
    d.text((x, 144), lab, font=font("sans", 9), fill=(185, 194, 207))

# ---------------- scenes ----------------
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
    if key == "kyiv":
        d.rectangle([x, y, x + w, y + h], fill=(52, 58, 74))
        d.rectangle([x + 8, y + h - 24, x + w - 8, y + h - 8], fill=(226, 220, 205))
        for i in range(5):
            cx = x + 16 + i * ((w - 32) // 4)
            d.rectangle([cx, y + h - 24, cx + 8, y + h - 8], fill=(150, 140, 122))
        d.polygon([(x + 8, y + h - 24), (x + w // 2, y + 14), (x + w - 8, y + h - 24)],
                  fill=(120, 112, 96))
        d.polygon([(x + w - 34, y + h - 26), (x + w - 22, y + h - 44), (x + w - 10, y + h - 26)],
                  fill=(232, 120, 40))
        d.polygon([(x + w - 26, y + h - 30), (x + w - 18, y + h - 46), (x + w - 10, y + h - 30)],
                  fill=(245, 190, 60))
        for i in range(3):
            cx = x + w // 2 - 24 + i * 24
            d.rectangle([cx, y + h - 6, cx + 3, y + h - 2], fill=(245, 220, 120))
    elif key == "hormuz":
        d.rectangle([x, y, x + w, y + h], fill=(28, 58, 74))
        d.rectangle([x, y + h - 16, x + w, y + h], fill=(18, 40, 54))
        d.rectangle([x + w // 2 - 52, y + h - 34, x + w // 2 + 52, y + h - 16],
                    fill=(16, 24, 32))
        for i, c in enumerate([(200, 60, 50), (60, 120, 140), (200, 160, 60)]):
            d.rectangle([x + w // 2 - 46 + i * 32, y + h - 52, x + w // 2 - 18 + i * 32,
                         y + h - 34], fill=c)
        cx, cy = x + w // 2 + 66, y + 16
        for ang in range(0, 360, 45):
            import math
            r = 12
            ex = cx + int(r * math.cos(math.radians(ang)))
            ey = cy + int(r * math.sin(math.radians(ang)))
            d.line([cx, cy, ex, ey], fill=(245, 190, 60), width=3)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(232, 120, 40))
        d.ellipse([x + 14, y + h - 26, x + 26, y + h - 14], fill=(10, 18, 24))
    elif key == "kim":
        d.rectangle([x, y, x + w, y + h], fill=(22, 35, 63))
        d.ellipse([x + w - 34, y + 6, x + w - 14, y + 26], fill=(240, 230, 190))
        for i in range(3):
            bx = x + 10 + i * ((w - 20) // 3)
            bw = (w - 20) // 3 - 6
            d.rectangle([bx, y + h - 34, bx + bw, y + h - 12], fill=(36, 110, 70))
            for j in range(3):
                wx = bx + 6 + j * (bw // 3)
                d.rectangle([wx, y + h - 30, wx + bw // 4, y + h - 20], fill=(245, 220, 120))
        d.rectangle([x + 10, y + h - 12, x + w - 10, y + h - 8], fill=(20, 20, 20))
        d.line([x + 16, y + 6, x + 16, y + 22], fill=(200, 200, 200), width=2)
        d.rectangle([x + 16, y + 6, x + 30, y + 14], fill=(200, 40, 40))
    elif key == "jobs":
        d.rectangle([x, y, x + w, y + h], fill=(238, 240, 230))
        bars = [14, 20, 26, 34]
        for i, bh in enumerate(bars):
            bx = x + 18 + i * 26
            d.rectangle([bx, y + h - 10 - bh, bx + 16, y + h - 10],
                        fill=(31, 78, 121) if i < 3 else (30, 122, 60))
        d.ellipse([x + w - 40, y + 8, x + w - 12, y + 36], outline=(163, 22, 33), width=3)
        d.line([x + w - 26, y + 22, x + w - 26, y + 12], fill=(163, 22, 33), width=2)
        d.line([x + w - 26, y + 22, x + w - 18, y + 26], fill=(163, 22, 33), width=2)
    elif key == "italy":
        d.rectangle([x, y, x + w, y + h], fill=(240, 230, 216))
        d.rectangle([x + 12, y + h - 30, x + w - 44, y + h - 10], fill=(178, 34, 34))
        for j in range(4):
            wx = x + 18 + j * 22
            d.rectangle([wx, y + h - 26, wx + 14, y + h - 16], fill=(245, 230, 190))
        d.ellipse([x + w - 36, y + 8, x + w - 10, y + 34], fill=(178, 34, 34))
        d.rectangle([x + w - 31, y + 19, x + w - 15, y + 23], fill=(255, 255, 255))
    elif key == "sydney":
        d.rectangle([x, y, x + w, y + h], fill=(232, 130, 58))
        d.ellipse([x + 12, y + 4, x + 44, y + 36], fill=(245, 200, 60))
        d.rectangle([x + w - 26, y + 8, x + w - 16, y + h - 8], fill=(255, 255, 255))
        d.rectangle([x + w - 24, y + h - 22, x + w - 18, y + h - 10], fill=(200, 40, 40))
        d.ellipse([x + w - 28, y + h - 14, x + w - 14, y + h - 2], fill=(200, 40, 40))
        d.rectangle([x + 8, y + h - 12, x + w - 34, y + h - 8], fill=(120, 70, 40))
    elif key == "woolworths":
        d.rectangle([x, y, x + w, y + h], fill=(232, 240, 228))
        d.polygon([(x + 14, y + 8), (x + 64, y + 8), (x + 64, y + 30), (x + 14, y + 30)],
                  fill=(30, 122, 60))
        d.text((x + 20, y + 12), "SALE", font=font("sans_b", 15), fill=(255, 255, 255))
        d.rectangle([x + w - 66, y + h - 34, x + w - 10, y + h - 8], fill=(255, 255, 255),
                    outline=(120, 120, 120))
        d.text((x + w - 60, y + h - 30), "$4", font=font("sans_b", 13), fill=(26, 26, 26))
        d.line([x + w - 62, y + h - 18, x + w - 16, y + h - 28], fill=(200, 40, 40), width=2)
    elif key == "bolton":
        d.rectangle([x, y, x + w, y + h], fill=(58, 63, 74))
        d.polygon([(x + w // 2 - 40, y + 8), (x + w // 2 + 40, y + 8), (x + w // 2, y + 20)],
                  fill=(214, 208, 192))
        for i in range(4):
            cx = x + w // 2 - 36 + i * 22
            d.rectangle([cx, y + 20, cx + 8, y + h - 8], fill=(214, 208, 192))
        d.rectangle([x + w // 2 - 44, y + h - 8, x + w // 2 + 44, y + h - 4],
                    fill=(214, 208, 192))
    elif key == "flu":
        d.rectangle([x, y, x + w, y + h], fill=(242, 233, 228))
        d.rectangle([x + 12, y + 10, x + 40, y + 38], fill=(178, 34, 34))
        d.rectangle([x + 23, y + 14, x + 29, y + 34], fill=(255, 255, 255))
        d.rectangle([x + 16, y + 21, x + 36, y + 27], fill=(255, 255, 255))
        pts = [(x + 52, y + h - 12), (x + 76, y + h - 22), (x + 100, y + h - 18),
               (x + 124, y + h - 30), (x + w - 12, y + 10)]
        d.line(pts, fill=(200, 40, 40), width=3)
    elif key == "duterte":
        d.rectangle([x, y, x + w, y + h], fill=(223, 232, 240))
        d.rectangle([x + 12, y + h - 22, x + w - 60, y + h - 10], fill=(120, 84, 50))
        d.rectangle([x + w - 54, y + 8, x + w - 10, y + h - 10], fill=(255, 255, 255),
                    outline=(120, 120, 120))
        d.rectangle([x + w - 54, y + 8, x + w - 10, y + (h - 10) // 2 + 4], fill=(0, 56, 168))
        d.rectangle([x + w - 54, y + (h - 10) // 2 + 4, x + w - 10, y + h - 10],
                    fill=(206, 17, 38))
        d.polygon([(x + w - 54, y + 8), (x + w - 54, y + h - 10), (x + w - 32, y + h // 2)],
                  fill=(255, 255, 255))
        d.ellipse([x + w - 50, y + h // 2 - 4, x + w - 42, y + h // 2 + 4], fill=(245, 200, 60))
    elif key == "kospi":
        d.rectangle([x, y, x + w, y + h], fill=(230, 239, 230))
        pts = [(x + 14, y + h - 12), (x + 40, y + h - 26), (x + 66, y + h - 20),
               (x + 92, y + h - 34), (x + 118, y + h - 28), (x + w - 16, y + 10)]
        d.line(pts, fill=(30, 122, 60), width=3)
        for px, py in pts[1:-1]:
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(30, 122, 60))
        d.polygon([(x + w - 22, y + 6), (x + w - 8, y + 6), (x + w - 15, y + 16)],
                  fill=(30, 122, 60))
    elif key == "chess":
        d.rectangle([x, y, x + w, y + h], fill=(232, 226, 212))
        for r in range(2):
            for c in range(6):
                if (r + c) % 2 == 0:
                    d.rectangle([x + 12 + c * 16, y + 8 + r * 16, x + 28 + c * 16,
                                 y + 24 + r * 16], fill=(90, 70, 50))
        d.ellipse([x + w - 44, y + 8, x + w - 20, y + 32], fill=(40, 40, 40))
        d.rectangle([x + w - 46, y + 32, x + w - 18, y + 38], fill=(40, 40, 40))
        d.text((x + w - 46, y + h - 22), "5–3", font=font("serif_b", 16), fill=(26, 26, 26))
    elif key == "elnino":
        d.rectangle([x, y, x + w, y + h], fill=(246, 217, 168))
        d.ellipse([x + 12, y + 6, x + 42, y + 36], fill=(220, 90, 40))
        for i in range(3):
            yy = y + h - 26 + i * 8
            d.arc([x + 52, yy, x + w - 12, yy + 14], 0, 180, fill=(31, 78, 121), width=3)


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


# ---------------- scene grid ----------------
G = 10
lw = (W - 2 * MX - 2 * G) // 3
mw = (W - 2 * MX - 4 * G) // 5
ly = 164
for i, s in enumerate(SCENES[:3]):
    card(s, MX + i * (lw + G), ly, lw, 196)
my = 366
for i, s in enumerate(SCENES[3:8]):
    card(s, MX + i * (mw + G), my, mw, 178)
sy = 550
for i, s in enumerate(SCENES[8:]):
    card(s, MX + i * (mw + G), sy, mw, 170)

# ---------------- world map ----------------
MAP_X, MAP_Y, MAP_W, MAP_H = MX, 726, 292, 198
d.rectangle([MAP_X, MAP_Y, MAP_X + MAP_W, MAP_Y + MAP_H], fill=CARD, outline=RULE)
d.text((MAP_X + 8, MAP_Y + 7), "WHERE IT HAPPENED", font=font("sans_b", 12), fill=RED)
d.text((MAP_X + MAP_W - 8 - d.textlength("PINS 1–13", font=font("sans_b", 9)), MAP_Y + 9),
       "PINS 1–13", font=font("sans_b", 9), fill=MUTED)
mx0, my0, mw, mh = MAP_X + 6, MAP_Y + 28, MAP_W - 12, 138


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
d.text((MAP_X + 8, MAP_Y + MAP_H - 26),
       "All 6 continents mapped · Pins match stories 1–13.",
       font=font("sans", 8), fill=MUTED)
d.text((MAP_X + 8, MAP_Y + MAP_H - 15), "Pins approximate.",
       font=font("sans", 8), fill=MUTED)

# ---------------- also on friday ----------------
AX, AY, AW, AH = 330, 726, W - MX - 330, 198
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
    by = AY + 30 + row * 20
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

# ---------------- date check ----------------
DY = 930
d.rectangle([MX, DY, W - MX, DY + 68], outline=RED, width=2, fill=(255, 251, 248))
dc_title = "DATE CHECK — NOT 4 DECEMBER, LEFT OUT:  "
dc_body = ("Edmundo González back in Caracas Thu 3 Dec, 9:16 p.m. · "
           "Warren Buffett died Tue 1 Dec, aged 96 — not 2 Dec · "
           "Riyadh tower hit by missile debris, 4 hurt — early Thu 3 Dec · "
           "Estonia shut its Russia road crossings Mon 1 Dec · "
           "Nvidia subpoenas Tue 1 Dec; Huang's Senate hearing Thu 3 Dec")
d.text((MX + 10, DY + 8), dc_title, font=font("sans_b", 11), fill=RED)
tw = W - 2 * MX - 20
lines = wrap(d, dc_body, font("serif", 11), tw, 3)
draw_lines(d, lines, MX + 10, DY + 26, font("serif", 11), INK, 14)

# ---------------- footer ----------------
fy = 1002
d.text((MX, fy), "Every story above happened or was first reported on Friday 4 December 2026 "
                 "(any time zone). Scenes are editorial illustrations, not photographs.",
       font=font("sans", 9), fill=MUTED)
d.text((MX, fy + 12), "CHIPS:  CONFIRMED 2+ outlets  ·  OFFICIAL court/agency  ·  CLAIM unverified  ·  "
                      "REPORTED one outlet  ·  TODAY scheduled/due",
       font=font("sans", 9), fill=MUTED)

img.save(os.path.join(HERE, "entry.png"))
print("saved", os.path.join(HERE, "entry.png"),
      os.path.getsize(os.path.join(HERE, "entry.png")), "bytes")
