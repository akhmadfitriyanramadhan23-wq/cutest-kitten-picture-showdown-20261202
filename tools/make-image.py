#!/usr/bin/env python3
"""Sleepy Teacup Kitten — procedural 1024x1024 picture, PIL only, deterministic.

A tiny ginger kitten fast asleep, curled inside a warm ceramic teacup.
No external assets, no text, no network. Fixed seed -> byte-identical output.

Layer order (front to back matters): background -> table -> saucer ->
cup back wall -> tea surface -> kitten body -> ears -> head/face ->
cup FRONT wall (covers the body's lower half) -> paw over the rim -> steam.
"""
import math
import random
from PIL import Image, ImageDraw, ImageFilter

SEED = 20261202
W = H = 1024
OUT = "entry.png"

random.seed(SEED)

# ---- palette ---------------------------------------------------------------
BG_TOP = (74, 46, 28)
BG_BOT = (30, 18, 10)
TABLE = (96, 58, 32)
TABLE_DARK = (70, 42, 22)
CUP = (250, 238, 214)
CUP_SHADE = (222, 198, 162)
CUP_DARK = (186, 152, 108)
SAUCER = (238, 222, 192)
GINGER = (232, 148, 72)
GINGER_LIGHT = (246, 184, 110)
GINGER_DARK = (196, 108, 42)
GINGER_DEEP = (168, 88, 32)
CREAM = (252, 232, 200)
PINK = (244, 150, 160)
PINK_DARK = (214, 110, 122)
NOSE = (232, 112, 124)
DARK_LINE = (94, 52, 26)


def vgrad(size, top, bottom):
    w, h = size
    base = Image.new("RGB", (1, h))
    px = base.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    return base.resize((w, h))


def soft_layer(size):
    return Image.new("RGBA", size, (0, 0, 0, 0))


def paste_soft(base, layer, blur=0):
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(layer)


def catmull(points, n=24):
    """Smooth curve through points (Catmull-Rom)."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(len(pts) - 3):
        p0, p1, p2, p3 = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(points[-1])
    return out


def main():
    img = vgrad((W, H), BG_TOP, BG_BOT).convert("RGBA")

    # ---- warm bokeh glow behind the cup ------------------------------------
    glow = soft_layer((W, H))
    gd = ImageDraw.Draw(glow)
    for (cx, cy, r, a) in [(512, 480, 400, 62), (210, 300, 110, 32),
                           (830, 260, 95, 28), (880, 620, 85, 24),
                           (150, 700, 75, 22)]:
        gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 190, 110, a))
    paste_soft(img, glow, blur=60)

    # ---- table --------------------------------------------------------------
    table = soft_layer((W, H))
    td = ImageDraw.Draw(table)
    td.rectangle([0, 780, W, H], fill=TABLE + (255,))
    td.rectangle([0, 780, W, 790], fill=(150, 100, 58, 255))
    for _ in range(10):  # faint wood grain
        y = 810 + random.randint(0, 190)
        td.line([(0, y), (W, y + random.randint(-6, 6))],
                fill=TABLE_DARK + (36,), width=3)
    paste_soft(img, table, blur=1)

    # ---- saucer -------------------------------------------------------------
    saucer = soft_layer((W, H))
    sd = ImageDraw.Draw(saucer)
    sd.ellipse([196, 812, 828, 948], fill=SAUCER + (255,))
    sd.ellipse([196, 812, 828, 948], outline=CUP_DARK + (255,), width=4)
    sd.ellipse([238, 824, 786, 924], outline=(200, 170, 128, 255), width=3)
    paste_soft(img, saucer, blur=2)

    # ---- teacup back wall + handle ------------------------------------------
    cup = soft_layer((W, H))
    cd = ImageDraw.Draw(cup)
    cd.polygon([(292, 580), (732, 580), (676, 852), (348, 852)],
               fill=CUP + (255,))
    cd.polygon([(292, 580), (352, 580), (392, 852), (348, 852)],
               fill=CUP_SHADE + (255,))
    cd.polygon([(676, 580), (732, 580), (676, 852), (636, 852)],
               fill=(232, 208, 172, 255))
    cd.ellipse([700, 620, 838, 782], outline=CUP + (255,), width=32)
    cd.ellipse([700, 620, 838, 782], outline=CUP_DARK + (140,), width=4)
    cd.ellipse([404, 832, 620, 878], fill=CUP_SHADE + (255,))
    paste_soft(img, cup, blur=1)

    # ---- tea surface (back rim) ----------------------------------------------
    tea = soft_layer((W, H))
    td2 = ImageDraw.Draw(tea)
    td2.ellipse([292, 556, 732, 632], fill=CUP + (255,))
    td2.ellipse([316, 566, 708, 622], fill=(122, 74, 40, 255))
    td2.ellipse([316, 566, 708, 622], outline=CUP_DARK + (255,), width=3)
    td2.ellipse([360, 572, 510, 606], fill=(196, 128, 66, 255))
    paste_soft(img, tea, blur=1)

    # ---- kitten body curled inside the cup ----------------------------------
    body = soft_layer((W, H))
    bd = ImageDraw.Draw(body)
    bd.ellipse([356, 500, 668, 760], fill=GINGER + (255,))
    bd.ellipse([380, 510, 640, 640], fill=GINGER_LIGHT + (255,))
    for i, x in enumerate(range(380, 660, 56)):
        bd.arc([x - 24, 500 + (i % 2) * 24, x + 56, 700],
               200, 340, fill=GINGER_DARK + (150,), width=12)
    paste_soft(img, body, blur=2)

    # ---- ears: smaller, rounder (curved outer edge) ---------------------------
    ears = soft_layer((W, H))
    ed = ImageDraw.Draw(ears)
    # left ear: curved triangle
    left_outer = catmull([(372, 330), (348, 238), (372, 196), (420, 214),
                          (478, 268)], n=10)
    ed.polygon(left_outer, fill=GINGER + (255,))
    left_inner = catmull([(384, 306), (372, 242), (388, 226), (416, 240),
                          (446, 272)], n=10)
    ed.polygon(left_inner, fill=PINK + (255,))
    # right ear
    right_outer = catmull([(652, 330), (676, 238), (652, 196), (604, 214),
                           (546, 268)], n=10)
    ed.polygon(right_outer, fill=GINGER + (255,))
    right_inner = catmull([(640, 306), (652, 242), (636, 226), (608, 240),
                           (578, 272)], n=10)
    ed.polygon(right_inner, fill=PINK + (255,))
    paste_soft(img, ears, blur=2)

    # ---- head ----------------------------------------------------------------
    head = soft_layer((W, H))
    hd = ImageDraw.Draw(head)
    hd.ellipse([322, 268, 702, 648], fill=GINGER + (255,))
    hd.ellipse([372, 300, 652, 540], fill=GINGER_LIGHT + (255,))
    # forehead stripes: three short soft strokes
    for (x, y0, y1) in [(452, 322, 372), (512, 314, 366), (572, 322, 372)]:
        hd.line([(x - 4, y0), (x, y1)], fill=GINGER_DARK + (200,), width=12)
        hd.line([(x + 4, y0), (x + 2, y1)], fill=GINGER_DARK + (120,), width=6)
    # cheek fluff tufts (small, soft)
    for (cx, cy) in [(338, 522), (686, 522)]:
        hd.polygon([(cx - 18, cy), (cx + 18, cy), (cx, cy + 26)],
                   fill=GINGER + (255,))
    # muzzle / chin cream patch
    hd.ellipse([424, 500, 600, 640], fill=CREAM + (255,))
    paste_soft(img, head, blur=1)

    # ---- face: closed happy eyes, nose, mouth, whiskers ----------------------
    face = soft_layer((W, H))
    fd = ImageDraw.Draw(face)
    fd.arc([396, 408, 488, 486], 20, 160, fill=DARK_LINE + (255,), width=11)
    fd.arc([536, 408, 628, 486], 20, 160, fill=DARK_LINE + (255,), width=11)
    # tiny lashes at the outer ends
    fd.line([(400, 470), (388, 486)], fill=DARK_LINE + (255,), width=5)
    fd.line([(420, 480), (412, 496)], fill=DARK_LINE + (255,), width=5)
    fd.line([(624, 470), (636, 486)], fill=DARK_LINE + (255,), width=5)
    fd.line([(604, 480), (612, 496)], fill=DARK_LINE + (255,), width=5)
    # nose
    fd.polygon([(496, 512), (528, 512), (512, 540)], fill=NOSE + (255,))
    fd.ellipse([496, 508, 528, 526], fill=(244, 150, 158, 255))
    # mouth: small sleepy "w"
    fd.arc([472, 532, 512, 578], 10, 170, fill=DARK_LINE + (220,), width=7)
    fd.arc([512, 532, 552, 578], 10, 170, fill=DARK_LINE + (220,), width=7)
    # whiskers (short, staying on the face)
    for (x0, y0, x1, y1) in [(420, 548, 330, 528), (422, 566, 336, 566),
                             (424, 584, 340, 606), (604, 548, 694, 528),
                             (602, 566, 688, 566), (600, 584, 684, 606)]:
        fd.line([(x0, y0), (x1, y1)], fill=(255, 244, 224, 200), width=4)
    paste_soft(img, face, blur=0)

    # ---- cup FRONT wall (covers body's lower half, head rests above it) ------
    # top edge follows the rim's front curve: low in the middle, up at sides
    front = soft_layer((W, H))
    fd2 = ImageDraw.Draw(front)
    top_edge = catmull([(292, 594), (400, 624), (512, 634), (624, 624),
                        (732, 594)], n=16)
    wall = top_edge + [(676, 852), (348, 852)]
    fd2.polygon(wall, fill=CUP + (255,))
    left_top = catmull([(292, 594), (340, 612), (404, 626)], n=10)
    fd2.polygon(left_top + [(404, 852), (348, 852)],
                fill=CUP_SHADE + (255,))
    right_top = catmull([(732, 594), (684, 612), (620, 626)], n=10)
    fd2.polygon(right_top + [(636, 852), (676, 852)],
                fill=(232, 208, 172, 255))
    # thin rim highlight along the curved top edge
    fd2.line(top_edge, fill=(255, 250, 238, 255), width=5, joint="curve")
    fd2.line(top_edge, fill=CUP_DARK + (160,), width=2, joint="curve")
    paste_soft(img, front, blur=2)

    # ---- paw hooked over the front rim, left side -----------------------------
    paw = soft_layer((W, H))
    pd = ImageDraw.Draw(paw)
    pd.ellipse([340, 576, 478, 682], fill=GINGER + (255,))      # paw body
    pd.ellipse([352, 600, 466, 668], fill=GINGER_LIGHT + (255,))
    pd.ellipse([386, 632, 432, 664], fill=PINK_DARK + (255,))   # main bean
    for (cx, cy, r) in [(392, 612, 8), (420, 610, 8)]:
        pd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PINK + (255,))
    pd.arc([352, 586, 400, 626], 300, 30, fill=GINGER_DARK + (170,), width=7)
    paste_soft(img, paw, blur=1)

    # ---- steam curls: rising from behind the head, at the sides ---------------
    steam = soft_layer((W, H))
    sd3 = ImageDraw.Draw(steam)
    for (x0, amp, phase, ytop) in [(368, 22, 0.0, 120), (656, 22, 1.9, 120),
                                   (512, 26, 3.4, 60)]:
        pts = []
        for i in range(41):
            t = i / 40
            y = 262 - t * (262 - ytop)
            x = x0 + math.sin(t * 5.2 + phase) * amp * (0.4 + t)
            pts.append((x, y))
        sd3.line(pts, fill=(255, 244, 228, 140), width=14, joint="curve")
    paste_soft(img, steam, blur=7)

    # ---- soft vignette + warm light -------------------------------------------
    vig = soft_layer((W, H))
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-220, -220, W + 220, H + 220], outline=(20, 10, 4, 130), width=260)
    paste_soft(img, vig, blur=40)

    img.convert("RGB").save(OUT, "PNG", optimize=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
