#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Procedural Pillow illustration, drawn at 3x and downsampled to
1024x1024, written to /output/entry.png. No text of any kind.
"""
import math
import os
from PIL import Image, ImageDraw

S = 3
W = H = 1024
img = Image.new("RGB", (W * S, H * S), (255, 226, 178))
d = ImageDraw.Draw(img, "RGBA")


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def ell(x0, y0, x1, y1, fill, outline=None, width=1):
    d.ellipse(box(x0, y0, x1, y1), fill=fill,
              outline=outline, width=int(sc(width)) if outline else 1)


def circ(cx, cy, r, fill, outline=None, width=1):
    ell(cx - r, cy - r, cx + r, cy + r, fill, outline, width)


def poly(pts, fill, outline=None, width=1):
    p = [(sc(x), sc(y)) for x, y in pts]
    d.polygon(p, fill=fill)
    if outline:
        d.line(p + [p[0]], fill=outline, width=int(sc(width)), joint="curve")


def line(pts, fill, width=4):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill,
           width=int(sc(width)), joint="curve")
    for x, y in (pts[0], pts[-1]):
        circ(x, y, width / 2, fill)


def arc(x0, y0, x1, y1, a0, a1, fill, width=4):
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=int(sc(width)))


def rrect(x0, y0, x1, y1, r, fill, outline=None, width=1):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                        outline=outline, width=int(sc(width)) if outline else 1)


INK = (74, 42, 38)
# ---------- room: warm morning wall, sun window, floor ----------
for i in range(H):
    t = i / H
    c = (int(255 - 18 * t), int(231 - 42 * t), int(188 - 55 * t))
    d.line([(0, sc(i)), (sc(W), sc(i))], fill=c)
# sun rays from top-left window
for pts in [[(70, 90), (560, 430), (700, 330), (250, 60)],
            [(60, 300), (620, 620), (760, 520), (240, 210)]]:
    poly(pts, (255, 244, 190, 70))
# window
rrect(58, 58, 300, 330, 90, (255, 248, 205), INK, 7)
ell(78, 78, 280, 310, (170, 215, 240))
circ(150, 150, 40, (255, 190, 70))
line([(179, 66), (179, 322)], INK, 6)
line([(66, 194), (292, 194)], INK, 6)
# floor
poly([(0, 760), (1024, 760), (1024, 1024), (0, 1024)], (176, 112, 72))
for y in (812, 872, 938):
    line([(0, y), (1024, y - 14)], (146, 86, 54), 5)
for x in (140, 420, 700, 920):
    line([(x, 762), (x - 60, 1024)], (156, 94, 58), 4)
# rug
ell(96, 742, 960, 978, (86, 140, 150), INK, 6)
ell(150, 772, 906, 950, (110, 168, 172))
ell(210, 800, 846, 924, (240, 205, 150))

# ---------- failed tools on the floor (drawn first, behind heroes) ----
# tipped bucket + puddle (bottom left)
ell(96, 900, 360, 962, (120, 195, 230, 200))
ell(140, 918, 300, 950, (165, 220, 245, 220))
poly([(110, 838), (226, 862), (214, 934), (104, 912)], (90, 150, 190), INK, 6)
ell(196, 846, 262, 946, (60, 110, 155), INK, 6)
ell(210, 862, 248, 930, (150, 205, 240))
arc(96, 820, 220, 900, 180, 320, INK, 5)
for x, y in [(292, 884), (330, 908), (268, 926)]:
    circ(x, y, 9, (120, 195, 230))
# spilled coffee mug (bottom centre)
ell(430, 922, 640, 970, (112, 66, 40, 220))
rrect(492, 884, 570, 936, 12, (220, 70, 70), INK, 6)
arc(560, 892, 606, 930, 270, 90, INK, 7)
# broken drum (bottom right)
ell(742, 884, 918, 946, (245, 235, 210), INK, 6)
poly([(742, 915), (918, 915), (918, 952), (742, 952)], (70, 110, 170))
line([(742, 952), (918, 952)], INK, 6)
line([(770, 892), (850, 930)], (120, 80, 50), 7)          # cracked skin
line([(850, 930), (890, 900)], (120, 80, 50), 5)
line([(700, 962), (812, 922)], (190, 140, 85), 9)         # snapped stick 1
circ(694, 964, 13, (220, 175, 110), INK, 4)
line([(858, 968), (946, 936)], (190, 140, 85), 9)         # snapped stick 2
circ(952, 934, 13, (220, 175, 110), INK, 4)
# deflated air horn (right, wilted)
poly([(872, 796), (978, 758), (986, 812), (886, 836)], (240, 180, 60), INK, 6)
ell(958, 748, 1000, 822, (200, 90, 60), INK, 6)
rrect(828, 812, 884, 884, 16, (170, 60, 60), INK, 6)      # crumpled can
line([(842, 830), (872, 862)], INK, 4)
line([(872, 826), (846, 866)], INK, 4)

# ---------- the exhausted alarm clock (left, huge, leaning) ----------
CX, CY, R = 330, 470, 218
# legs, splayed and tired
line([(252, 650), (196, 760)], INK, 20)
line([(420, 652), (486, 752)], INK, 20)
ell(150, 742, 246, 782, (60, 60, 80), INK, 5)
ell(448, 734, 544, 774, (60, 60, 80), INK, 5)
# droopy bells: sagging down either side, one cracked
line([(238, 300), (168, 262)], INK, 14)
line([(428, 296), (502, 268)], INK, 14)
poly([(92, 330), (150, 232), (246, 262), (210, 356)], (245, 190, 70), INK, 7)
ell(84, 322, 216, 372, (220, 155, 45), INK, 7)
line([(150, 262), (176, 330)], INK, 5)                     # crack
line([(176, 330), (150, 352)], INK, 4)
poly([(452, 356), (430, 252), (532, 228), (578, 330)], (245, 190, 70), INK, 7)
ell(446, 322, 584, 372, (220, 155, 45), INK, 7)
circ(334, 238, 26, (220, 70, 70), INK, 6)                  # top button, slumped
line([(334, 252), (334, 282)], INK, 10)
# weak, broken sound arcs off the bells
arc(38, 210, 150, 330, 110, 250, (120, 90, 90, 160), 6)
arc(540, 200, 660, 330, 290, 70, (120, 90, 90, 160), 6)
# body
circ(CX, CY, R + 16, (205, 55, 60), INK, 8)
circ(CX, CY, R - 14, (255, 246, 224), INK, 5)
# tick marks only, no numerals
for k in range(12):
    a = math.radians(k * 30)
    r1 = R - 52 if k % 3 == 0 else R - 40
    line([(CX + r1 * math.sin(a), CY - r1 * math.cos(a)),
          (CX + (R - 26) * math.sin(a), CY - (R - 26) * math.cos(a))],
         INK, 9 if k % 3 == 0 else 5)
# crack across the face glass
line([(452, 330), (420, 392), (448, 440)], (150, 160, 170), 4)
line([(420, 392), (384, 410)], (150, 160, 170), 3)
# droopy eyelids + half-closed eyes (upper face)
for ex in (CX - 78, CX + 78):
    ell(ex - 42, CY - 118, ex + 42, CY - 52, (255, 255, 255), INK, 5)
    circ(ex, CY - 78, 15, INK)
    poly([(ex - 46, CY - 122), (ex + 46, CY - 122),
          (ex + 40, CY - 84), (ex - 40, CY - 92)], (255, 205, 160), INK, 5)
    line([(ex - 34, CY - 66), (ex + 34, CY - 74)], INK, 5)  # lash line
# yawning mouth
ell(CX - 34, CY + 62, CX + 34, CY + 142, (120, 45, 50), INK, 6)
ell(CX - 20, CY + 104, CX + 20, CY + 138, (235, 120, 130))
# clock hands, drooping like tired arms of the dial
line([(CX, CY), (CX - 96, CY + 58)], INK, 14)
line([(CX, CY), (CX + 58, CY + 118)], (205, 55, 60), 10)
circ(CX, CY, 17, INK)
# sweat drops of effort
for x, y, s in [(128, 430, 20), (548, 452, 17), (150, 520, 14)]:
    poly([(x, y - s), (x - s * 0.62, y + s * 0.5), (x + s * 0.62, y + s * 0.5)],
         (120, 195, 230), INK, 4)
    circ(x, y + s * 0.42, s * 0.6, (120, 195, 230))
# tiny arms: left hangs limp, right holds a feather toward the cat
line([(142, 520), (88, 622)], INK, 17)
circ(84, 636, 24, (255, 246, 224), INK, 6)
line([(520, 540), (612, 596)], INK, 17)
circ(622, 602, 24, (255, 246, 224), INK, 6)
# ---------- the impossibly sleepy orange cat (right, serene) ----------
# pillow
rrect(548, 668, 972, 812, 64, (150, 120, 200), INK, 7)
rrect(578, 692, 942, 790, 48, (178, 152, 224))
for x, y in [(620, 724), (700, 756), (880, 720), (820, 762)]:
    circ(x, y, 10, (255, 230, 160))
# tail curled around the front
arc(560, 640, 900, 860, 20, 165, (238, 140, 55), 44)
arc(560, 640, 900, 860, 20, 165, INK, 3)
for a in (45, 75, 105, 135):
    x = 730 + 168 * math.cos(math.radians(a))
    y = 750 + 108 * math.sin(math.radians(a))
    line([(x - 12, y - 16), (x + 10, y + 14)], (198, 96, 34), 9)
# fat body sprawled on its side
ell(540, 540, 940, 776, (247, 152, 62), INK, 7)
ell(620, 596, 862, 752, (255, 224, 178))                    # cream belly
for x in (618, 676, 736):                                   # back stripes
    arc(x, 500, x + 64, 640, 300, 60, (198, 96, 34), 11)
# hind paw with toe beans, sticking out
ell(806, 700, 922, 778, (247, 152, 62), INK, 6)
for x, y in [(848, 730), (878, 724), (902, 738)]:
    circ(x, y, 11, (245, 150, 160))
circ(876, 754, 15, (245, 150, 160))
# head, big and blissful
HX, HY = 842, 552
poly([(HX - 108, HY - 74), (HX - 96, HY - 168), (HX - 18, HY - 104)],
     (247, 152, 62), INK, 7)
poly([(HX - 92, HY - 92), (HX - 86, HY - 140), (HX - 42, HY - 102)],
     (245, 170, 175))
poly([(HX + 26, HY - 108), (HX + 104, HY - 164), (HX + 112, HY - 66)],
     (247, 152, 62), INK, 7)
poly([(HX + 52, HY - 104), (HX + 92, HY - 136), (HX + 94, HY - 88)],
     (245, 170, 175))
circ(HX, HY, 128, (247, 152, 62), INK, 7)
ell(HX - 78, HY + 26, HX + 78, HY + 122, (255, 224, 178))   # muzzle
for dx in (-44, 0, 44):                                     # forehead stripes
    line([(HX + dx, HY - 124), (HX + dx, HY - 88)], (198, 96, 34), 10)
# closed serene eyes (happy downward curves)
arc(HX - 92, HY - 44, HX - 28, HY + 8, 15, 165, INK, 9)
arc(HX + 28, HY - 44, HX + 92, HY + 8, 15, 165, INK, 9)
# nose + contented smile
poly([(HX - 16, HY + 34), (HX + 16, HY + 34), (HX, HY + 54)],
     (235, 110, 130), INK, 4)
arc(HX - 44, HY + 38, HX, HY + 82, 10, 130, INK, 6)
arc(HX, HY + 38, HX + 44, HY + 82, 50, 170, INK, 6)
# whiskers, relaxed and drooping
for sgn in (-1, 1):
    for dy, droop in ((-6, 6), (16, 22), (38, 40)):
        line([(HX + sgn * 62, HY + 44 + dy),
              (HX + sgn * 152, HY + 40 + dy + droop)], (255, 250, 240), 5)
# one paw draped over the near ear: not listening
line([(676, 660), (724, 520)], (247, 152, 62), 46)
ell(684, 442, 772, 516, (247, 152, 62), INK, 6)
for x in (706, 728, 748):
    line([(x, 464), (x, 490)], (198, 96, 34), 6)
# sleep bubbles from the nose (no letters, just bubbles)
for x, y, r in [(962, 470, 14), (986, 420, 20), (1002, 356, 27)]:
    circ(x, y, r, (200, 230, 250, 150), (140, 190, 225), 4)
    circ(x - r * 0.35, y - r * 0.35, r * 0.28, (255, 255, 255, 200))

# ---------- foreground: feather in front of cat + dropped megaphone ----
line([(612, 596), (700, 620)], INK, 17)
circ(706, 622, 23, (255, 246, 224), INK, 6)
poly([(706, 622), (742, 556), (800, 540), (828, 566), (792, 612), (736, 630)], (255, 255, 255), INK, 4)
line([(706, 622), (820, 562)], (170, 180, 200), 5)
for bx, by in [(748, 600), (772, 586), (796, 574)]:
    line([(bx, by), (bx + 4, by - 34)], (200, 212, 232), 5)
    line([(bx, by), (bx + 22, by + 18)], (200, 212, 232), 5)
# megaphone dropped in the foreground, pointing at the cat
poly([(356, 884), (486, 836), (486, 936), (356, 922)], (245, 240, 230), INK, 6)
ell(462, 828, 516, 944, (220, 70, 70), INK, 6)
rrect(322, 878, 362, 924, 8, (90, 90, 110), INK, 5)

out = img.resize((W, H), Image.LANCZOS)
os.makedirs("/output", exist_ok=True)
out.save("/output/entry.png", optimize=True)
print("wrote /output/entry.png", out.size)
