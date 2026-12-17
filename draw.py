#!/usr/bin/env python3
"""Render: tiny earnest kitchen robot proudly holding a lopsided sourdough."""
import math, random
from PIL import Image, ImageDraw, ImageFilter

random.seed(42)
K = 2                      # supersample factor
W = 1024 * K
img = Image.new("RGB", (W, W), (250, 226, 190))
d = ImageDraw.Draw(img, "RGBA")

def s(v): return v * K
def box(b): return [s(x) for x in b]
def E(b, **kw): d.ellipse(box(b), **kw)
def RR(b, r, **kw): d.rounded_rectangle(box(b), radius=s(r), **kw)
def L(pts, **kw):
    if "width" in kw: kw["width"] = int(s(kw["width"]))
    d.line([(s(x), s(y)) for x, y in pts], **kw)
def P(pts, **kw): d.polygon([(s(x), s(y)) for x, y in pts], **kw)
def ARC(b, a0, a1, **kw):
    if "width" in kw: kw["width"] = int(s(kw["width"]))
    d.arc(box(b), a0, a1, **kw)

def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def smooth(pts, closed=True, n=14):
    """Catmull-Rom through pts."""
    out = []
    m = len(pts)
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = pts[(i - 1) % m] if closed else pts[max(i - 1, 0)]
        p1, p2 = pts[i], pts[(i + 1) % m] if closed else pts[i + 1]
        p3 = pts[(i + 2) % m] if closed else pts[min(i + 2, m - 1)]
        for j in range(n):
            t = j / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t +
                (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 +
                (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    return out

def blob(pts, fill, outline=None, width=1):
    sp = smooth(pts)
    P(sp, fill=fill)
    if outline:
        L(sp + [sp[0]], fill=outline, width=width, joint="curve")

def blur_layer(draw_fn, radius):
    lay = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    draw_fn(dd)
    return lay.filter(ImageFilter.GaussianBlur(s(radius)))

# ---------- background: warm kitchen wall ----------
for y in range(0, 1024, 2):
    t = y / 1024
    col = lerp((253, 236, 205), (246, 199, 155), t)
    d.rectangle([0, s(y), W, s(y + 2)], fill=col)
# faint wall tiles
for x in range(0, 1025, 128):
    L([(x, 0), (x, 800)], fill=(255, 255, 255, 55), width=3)
for y in range(64, 801, 128):
    L([(0, y), (1024, y)], fill=(255, 255, 255, 55), width=3)
# warm window glow, upper left
glow = blur_layer(lambda dd: dd.ellipse(box((-260, -300, 560, 520)), fill=(255, 244, 200, 150)), 90)
img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# shelf (right background, muted)
RR((742, 196, 1006, 218), 8, fill=(176, 118, 78, 255))
RR((742, 196, 1006, 206), 6, fill=(205, 150, 102, 255))
for cx, wdt, hgt, col in [(792, 62, 92, (214, 164, 110)), (878, 52, 70, (188, 132, 96)), (950, 58, 104, (222, 178, 122))]:
    RR((cx - wdt/2, 196 - hgt, cx + wdt/2, 198), 12, fill=col + (235,))
    RR((cx - wdt/2 - 4, 196 - hgt - 14, cx + wdt/2 + 4, 196 - hgt + 4), 7, fill=(150, 96, 62, 235))
    E((cx - 16, 196 - hgt + 26, cx + 16, 196 - hgt + 58), fill=(255, 240, 214, 200))
# hanging utensils (left background, muted)
L([(40, 150), (240, 150)], fill=(170, 116, 76, 160), width=5)
for cx, kind in [(96, "ladle"), (168, "whisk")]:
    L([(cx, 150), (cx, 196)], fill=(150, 104, 70, 200), width=6)
    if kind == "ladle":
        E((cx - 30, 196, cx + 30, 256), fill=(196, 140, 96, 220))
        E((cx - 19, 206, cx + 19, 244), fill=(222, 170, 122, 220))
    else:
        for dx in (-22, -11, 0, 11, 22):
            ARC((cx + dx - 16, 196, cx + dx + 16, 272), 300, 240, fill=(180, 128, 88, 210), width=5)
# oven (left background)
RR((36, 520, 252, 806), 26, fill=(196, 128, 92, 255))
RR((36, 520, 252, 560), 20, fill=(214, 148, 104, 255))
for cx in (84, 144, 204):
    E((cx - 15, 528, cx + 15, 558), fill=(120, 74, 50, 255))
    E((cx - 6, 534, cx + 6, 546), fill=(240, 200, 150, 255))
RR((62, 586, 226, 742), 20, fill=(96, 58, 44, 255))
RR((76, 600, 212, 728), 14, fill=(255, 166, 84, 255))
RR((76, 600, 212, 664), 14, fill=(255, 196, 110, 255))
E((96, 676, 192, 724), fill=(232, 128, 58, 200))     # glow of something baking
L([(62, 572), (226, 572)], fill=(150, 96, 62, 255), width=9)

# ---------- counter ----------
for y in range(800, 1024, 2):
    t = (y - 800) / 224
    d.rectangle([0, s(y), W, s(y + 2)], fill=lerp((206, 142, 92), (158, 100, 62), t))
L([(0, 800), (1024, 800)], fill=(232, 176, 120), width=7)
for x in range(-200, 1200, 190):                     # plank seams
    L([(x, 806), (x - 90, 1024)], fill=(140, 88, 54, 120), width=4)
# soft shadow pool under robot
sh = blur_layer(lambda dd: dd.ellipse(box((252, 856, 782, 946)), fill=(90, 46, 26, 120)), 26)
img.paste(Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# ---------- THE LOPSIDED LOAF (hero, held high) ----------
# huge bulbous left side, sad drooping right side
loaf_pts = [(310, 330), (252, 252), (292, 158), (400, 92), (526, 84),
            (616, 128), (676, 196), (756, 244), (812, 330), (792, 448),
            (724, 452), (686, 382), (664, 340), (556, 366), (442, 380), (358, 368)]
# crust gradient via clipped horizontal bands
mask = Image.new("L", (W, W), 0)
ImageDraw.Draw(mask).polygon([(s(x), s(y)) for x, y in smooth(loaf_pts)], fill=255)
crust = Image.new("RGB", (W, W))
cd = ImageDraw.Draw(crust)
for y in range(0, 1024, 2):
    t = max(0.0, min(1.0, (y - 90) / 330))
    col = lerp((246, 190, 104), (196, 118, 52), t)
    cd.rectangle([0, s(y), W, s(y + 2)], fill=col)
# toasty blotches on crust
for _ in range(30):
    cx, cy = random.uniform(280, 780), random.uniform(110, 390)
    r = random.uniform(10, 34)
    cd.ellipse(box((cx - r, cy - r * .6, cx + r, cy + r * .6)),
               fill=random.choice([(234, 166, 88), (224, 144, 70), (250, 202, 126)]))
crust = crust.filter(ImageFilter.GaussianBlur(s(9)))
img.paste(crust, (0, 0), mask)
d = ImageDraw.Draw(img, "RGBA")
L(smooth(loaf_pts) + [smooth(loaf_pts)[0]], fill=(168, 94, 42), width=7, joint="curve")
# pale flour dusting on top of the loaf
dust = Image.new("RGBA", (W, W), (0, 0, 0, 0))
dd = ImageDraw.Draw(dust)
for _ in range(90):
    cx = random.gauss(470, 150); cy = random.gauss(150, 42)
    r = random.uniform(8, 34)
    dd.ellipse(box((cx - r, cy - r * .45, cx + r, cy + r * .45)), fill=(255, 248, 232, 120))
dust.putalpha(Image.composite(dust.getchannel("A"), Image.new("L", (W, W), 0), mask))
img.paste(Image.alpha_composite(img.convert("RGBA"), dust.filter(ImageFilter.GaussianBlur(s(6)))).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")
# scoring slashes: plump leaf-shaped cuts that have opened in the oven
def slash(cx, cy, ln, wd, ang):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
    pts = []
    for i in range(25):
        t = i / 24; off = math.sin(t * math.pi) * wd
        pts.append((cx + ux * (t - .5) * ln + vx * off, cy + uy * (t - .5) * ln + vy * off))
    for i in range(24, -1, -1):
        t = i / 24; off = math.sin(t * math.pi) * wd * 0.55
        pts.append((cx + ux * (t - .5) * ln - vx * off, cy + uy * (t - .5) * ln - vy * off))
    P(pts, fill=(255, 238, 200))
    L([(cx - ux * ln * .38, cy - uy * ln * .38), (cx + ux * ln * .38, cy + uy * ln * .38)],
      fill=(222, 162, 92), width=4)
for cx, cy, ln, wd, ang in [(386, 210, 104, 17, -26), (486, 168, 96, 16, -20), (560, 226, 74, 13, -12)]:
    slash(cx, cy, ln, wd, ang)
slash(722, 330, 58, 10, 48)          # one sad little slash on the droopy side
# soft shadow band along the loaf's underside
under = blur_layer(lambda dd: dd.line([(s(x), s(y)) for x, y in
    [(330, 352), (450, 376), (560, 362), (668, 340), (700, 420), (770, 438)]],
    fill=(150, 82, 36, 110), width=int(s(26)), joint="curve"), 12)
under.putalpha(Image.composite(under.getchannel("A"), Image.new("L", (W, W), 0), mask))
img.paste(Image.alpha_composite(img.convert("RGBA"), under).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")
# steam curls rising off the loaf (soft, blurred)
steam = Image.new("RGBA", (W, W), (0, 0, 0, 0))
sd = ImageDraw.Draw(steam)
for cx, ph in [(420, 0), (540, 2.1), (650, 4.0)]:
    pts = [(s(cx + 15 * math.sin(ph + t * 3.4)), s(84 - t * 58)) for t in [i / 24 for i in range(25)]]
    sd.line(pts, fill=(255, 252, 244, 130), width=int(s(8)), joint="curve")
img.paste(Image.alpha_composite(img.convert("RGBA"),
          steam.filter(ImageFilter.GaussianBlur(s(7)))).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# ---------- ROBOT ----------
# legs + feet
for cx in (462, 566):
    RR((cx - 26, 792, cx + 26, 856), 20, fill=(120, 168, 164))
    E((cx - 52, 842, cx + 52, 884), fill=(88, 138, 136))
    E((cx - 52, 842, cx + 52, 868), fill=(110, 164, 160))
# arms raised, segmented, hands under the loaf
for side, hx, hy in [(-1, 352, 378), (1, 722, 462)]:   # right hand props up the droopy tip
    sx, sy = 512 + side * 128, 622
    ex, ey = 512 + side * 196, 512          # elbow out
    L([(sx, sy), (ex, ey), (hx, hy + 26)], fill=(110, 164, 160), width=46, joint="curve")
    L([(sx, sy), (ex, ey), (hx, hy + 26)], fill=(146, 198, 192), width=30, joint="curve")
    E((ex - 27, ey - 27, ex + 27, ey + 27), fill=(88, 138, 136))       # elbow joint
    E((ex - 12, ey - 12, ex + 12, ey + 12), fill=(196, 228, 222))
    E((hx - 34, hy - 20, hx + 34, hy + 38), fill=(250, 240, 222))      # mitten hand
    for fx in (-20, 0, 20):                                            # fingers gripping
        E((hx + fx - 13, hy - 34, hx + fx + 13, hy + 2), fill=(250, 240, 222))
    E((hx - 34, hy - 20, hx + 34, hy + 38), outline=(196, 168, 132), width=4)
# body: round enamel capsule
blob([(512, 548), (618, 580), (646, 690), (600, 800), (512, 826),
      (424, 800), (378, 690), (406, 580)], fill=(168, 214, 206), outline=(96, 150, 146), width=6)
E((428, 576, 560, 760), fill=(196, 232, 224, 130))                     # sheen
# apron
blob([(512, 624), (596, 646), (606, 742), (556, 812), (512, 822),
      (468, 812), (418, 742), (428, 646)], fill=(255, 248, 234), outline=(214, 192, 160), width=5)
L([(452, 640), (512, 606), (572, 640)], fill=(244, 170, 150), width=12, joint="curve")  # apron strap
RR((472, 738, 552, 796), 14, fill=(252, 240, 218), outline=(214, 192, 160), width=4)    # pocket
# glowing heart light on chest (above apron)
heart = [(512, 640)]
for t in [i / 40 * 2 * math.pi for i in range(41)]:
    hx = 16 * math.sin(t) ** 3
    hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
    heart.append((512 + hx * 1.55, 612 - hy * 1.55))
glowh = blur_layer(lambda dd: dd.polygon([(s(x), s(y)) for x, y in heart], fill=(255, 150, 130, 170)), 14)
img.paste(Image.alpha_composite(img.convert("RGBA"), glowh).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")
P(heart, fill=(244, 110, 104))
E((494, 590, 510, 606), fill=(255, 210, 200))
# neck + head: big round dome
RR((482, 532, 542, 574), 14, fill=(110, 164, 160))
E((366, 372, 658, 600), fill=(250, 242, 226), outline=(196, 168, 132), width=6)
E((396, 396, 520, 500), fill=(255, 252, 244, 150))                     # head sheen
# ear caps / antenna with a tiny wheat sprig
for cx in (366, 658):
    E((cx - 24, 462, cx + 24, 526), fill=(244, 170, 150), outline=(204, 128, 108), width=5)
    E((cx - 10, 480, cx + 10, 508), fill=(255, 214, 196))
# face screen (soft) then features
E((404, 410, 620, 578), fill=(255, 250, 240))
# big earnest eyes looking UP at the loaf
for cx in (462, 562):
    E((cx - 34, 446, cx + 34, 530), fill=(58, 44, 48))
    E((cx - 34, 446, cx + 34, 500), fill=(84, 62, 66))
    E((cx - 14, 452, cx + 12, 480), fill=(255, 255, 255))               # main sparkle (up)
    E((cx + 8, 492, cx + 22, 506), fill=(255, 255, 255, 220))
    ARC((cx - 40, 420, cx + 40, 472), 205, 335, fill=(120, 88, 72), width=9)  # raised brow
# rosy cheeks, one with a flour smear
E((408, 508, 466, 546), fill=(250, 176, 164, 210))
E((558, 508, 616, 546), fill=(250, 176, 164, 210))
# tiny proud open smile
blob([(488, 524), (512, 518), (536, 524), (528, 552), (512, 560), (496, 552)],
     fill=(150, 74, 70))
E((498, 540, 526, 556), fill=(244, 140, 136))
# chef hat, tilted with effort, dusted in flour
hat = Image.new("RGBA", (W, W), (0, 0, 0, 0))
hd = ImageDraw.Draw(hat)
for cx, cy, r in [(466, 386, 46), (512, 360, 56), (558, 386, 46), (512, 396, 50)]:
    hd.ellipse(box((cx - r, cy - r, cx + r, cy + r)), fill=(255, 253, 248, 255))
    hd.ellipse(box((cx - r, cy - r, cx + r, cy + r)), outline=(222, 204, 178, 160), width=int(s(3)))
for px in (478, 512, 546):                                             # hat pleats
    hd.arc(box((px - 26, 330, px + 26, 428)), 300, 60, fill=(224, 206, 182, 200), width=int(s(4)))
hd.rounded_rectangle(box((440, 398, 584, 444)), radius=s(18), fill=(255, 250, 240, 255))
hd.rounded_rectangle(box((440, 398, 584, 444)), radius=s(18), outline=(216, 196, 168, 255), width=int(s(5)))
for _ in range(26):                                                    # flour on hat
    cx, cy, r = random.gauss(512, 52), random.gauss(374, 26), random.uniform(5, 15)
    hd.ellipse(box((cx - r, cy - r * .6, cx + r, cy + r * .6)), fill=(255, 255, 255, 200))
hat = hat.rotate(7, resample=Image.BICUBIC, center=(s(512), s(430)))
img.paste(Image.alpha_composite(img.convert("RGBA"), hat).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# ---------- flour everywhere (the comedy) ----------
def flour_cloud(cx, cy, scale, alpha=200):
    lay = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    for _ in range(16):
        ox, oy = random.gauss(0, 34 * scale), random.gauss(0, 18 * scale)
        r = random.uniform(14, 40) * scale
        ld.ellipse(box((cx + ox - r, cy + oy - r * .7, cx + ox + r, cy + oy + r * .7)),
                   fill=(255, 252, 246, alpha))
    return lay.filter(ImageFilter.GaussianBlur(s(7)))

for cx, cy, sc, al in [(306, 442, 0.55, 235), (760, 500, 0.5, 225)]:
    img.paste(Image.alpha_composite(img.convert("RGBA"), flour_cloud(cx, cy, sc, al)).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")
# flour handprint on apron + smears on body/head
for cx, cy, sc in [(512, 706, 1.0), (448, 470, 0.55)]:
    E((cx - 19 * sc, cy - 4 * sc, cx + 19 * sc, cy + 32 * sc), fill=(255, 255, 255, 215))
    for fx, ln in [(-27, 30), (-10, 40), (8, 38), (25, 28)]:          # long fingers, not a paw
        L([(cx + fx * sc, cy + 2 * sc), (cx + fx * 1.18 * sc, cy - ln * sc)],
          fill=(255, 255, 255, 215), width=max(3, int(13 * sc)))
    L([(cx - 16 * sc, cy + 14 * sc), (cx - 36 * sc, cy - 2 * sc)],
      fill=(255, 255, 255, 215), width=max(3, int(12 * sc)))          # thumb
# flour dusting speckles on robot + loaf + air
for _ in range(260):
    cx, cy = random.gauss(512, 215), random.gauss(520, 235)
    r = random.uniform(1.6, 5.2)
    E((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, random.randint(90, 220)))
# flour piles + scatter on the counter
for cx, wdt in [(300, 150), (716, 170), (512, 230)]:
    blob([(cx - wdt/2, 884), (cx - wdt/4, 852), (cx, 846), (cx + wdt/4, 852), (cx + wdt/2, 884)],
         fill=(255, 250, 240))
for _ in range(200):
    cx, cy = random.uniform(40, 984), random.uniform(812, 990)
    r = random.uniform(1.6, 4.6)
    E((cx - r, cy - r * .6, cx + r, cy + r * .6), fill=(255, 252, 244, random.randint(90, 210)))
# rolling pin (left foreground) + mixing bowl with dough (right)
L([(70, 908), (104, 898)], fill=(176, 122, 78), width=16)
L([(262, 864), (298, 854)], fill=(176, 122, 78), width=16)
L([(104, 898), (262, 864)], fill=(222, 176, 124), width=42)
L([(104, 892), (262, 858)], fill=(242, 204, 158), width=26)
for cx, cy in [(104, 898), (262, 864)]:
    E((cx - 13, cy - 21, cx + 13, cy + 21), fill=(232, 188, 136))
blob([(782, 836), (958, 836), (928, 916), (812, 916)], fill=(140, 190, 196), outline=(96, 150, 156), width=5)
E((782, 812, 958, 856), fill=(250, 228, 188))
E((822, 800, 918, 848), fill=(252, 236, 202))                          # leftover dough blob
ARC((800, 848, 940, 918), 15, 165, fill=(110, 168, 174), width=7)
# a few sparkles of pride
for cx, cy, r in [(238, 300, 17), (820, 300, 14), (866, 470, 12), (176, 470, 12), (512, 56, 13)]:
    P([(cx, cy - r), (cx + r * .28, cy - r * .28), (cx + r, cy), (cx + r * .28, cy + r * .28),
       (cx, cy + r), (cx - r * .28, cy + r * .28), (cx - r, cy), (cx - r * .28, cy - r * .28)],
      fill=(255, 214, 110, 235))

# warm vignette
vig = Image.new("L", (W, W), 0)
vd = ImageDraw.Draw(vig)
vd.ellipse(box((-180, -180, 1204, 1204)), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(s(150)))
dark = Image.new("RGB", (W, W), (146, 84, 48))
img = Image.composite(img, Image.blend(img, dark, 0.38), vig)

img = img.resize((1024, 1024), Image.LANCZOS)
img.save("entry.png", optimize=True)
print("entry.png written")
