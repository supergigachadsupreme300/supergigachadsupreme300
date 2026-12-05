"""Props v2: matching pixel-art style, bold readable silhouettes."""
import os
import math
import numpy as np
from PIL import Image
from pixelart_proto2 import Canvas
from gen_final2 import pal, shade, ray

OUT = os.path.join(os.path.dirname(__file__), "final2")
os.makedirs(OUT, exist_ok=True)


def stamp(c, x, y, r, color):
    c.ellipse(x, y, r, r, color)


# --------------------------------------------------------------- branching coral
def coral_branching():
    w, h = 112, 112
    c = Canvas(w, h, pal())

    def branch(x, y, ang, length, width, depth):
        x1 = x + math.cos(ang) * length
        y1 = y + math.sin(ang) * length
        steps = max(1, int(max(abs(x1 - x), abs(y1 - y)) * 1.5))
        for i in range(steps + 1):
            t = i / steps
            xx = x + (x1 - x) * t
            yy = y + (y1 - y) * t
            ww = max(0.6, width * (1 - 0.5 * t))
            c.ellipse(xx, yy, ww, ww, "p")
            c.ellipse(xx - ww * 0.4, yy - ww * 0.4, ww * 0.55, ww * 0.55, "q")
            c.ellipse(xx + ww * 0.5, yy + ww * 0.4, ww * 0.45, ww * 0.45, "Q")
        if depth <= 0:
            stamp(c, x1, y1, 2.6, "q")
            c.px(x1, y1 - 1, "l")
            c.px(x1 + 1, y1 - 2, "l")
            return
        branch(x1, y1, ang - 0.5, length * 0.7, width * 0.72, depth - 1)
        branch(x1, y1, ang + 0.45, length * 0.66, width * 0.72, depth - 1)
        if depth >= 2:
            branch(x1, y1, ang + 0.05, length * 0.78, width * 0.68, depth - 1)

    # base rock
    base = c.mask_ellipse(56, 105, 25, 8)
    shade(c, base, "V", "U", "V", 0.3, 0.7)
    c.ellipse(56, 103, 18, 5, "p")
    c.ellipse(56, 102, 13, 3, "q")
    # trunk
    c.rect(51, 82, 61, 104, "p")
    c.rect(51, 82, 55, 104, "q")
    c.rect(58, 86, 61, 104, "Q")
    branch(56, 86, -1.5, 27, 5, 2)
    branch(61, 94, -1.95, 20, 4, 2)
    branch(49, 95, -1.0, 20, 4, 1)
    branch(41, 100, -0.8, 15, 3, 1)
    branch(68, 99, -1.25, 15, 3, 1)
    # a few polyps
    for (px, py) in ((55, 58), (70, 78), (44, 82), (36, 92), (76, 88), (62, 68)):
        c.px(px, py, "l")
        c.px(px + 1, py, "q")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- brain coral
def coral_brain():
    w, h = 96, 64
    c = Canvas(w, h, pal())
    dome = c.mask_ellipse(48, 45, 39, 21)
    shade(c, dome, "O", "L", "D", 0.30, 0.70)
    c.fill(dome & (c.ys >= 56), "Q")
    # nested wavy rings, clipped to dome
    for r in range(9, 36, 7):
        prev = None
        for i in range(0, 361, 10):
            a = math.radians(i)
            rr = r + 1.8 * math.sin(a * 4 + r * 0.7)
            pt = (48 + math.cos(a) * rr, 45 + math.sin(a) * rr * 0.50)
            if prev:
                ray(c, dome, prev[0], prev[1], pt[0], pt[1], "D")
                ray(c, dome, prev[0], prev[1] + 1, pt[0], pt[1] + 1, "D")
            prev = pt
    # radial grooves between rings
    for k in range(10):
        a = math.radians(k * 36 + 8)
        ray(c, dome, 48 + math.cos(a) * 5, 45 + math.sin(a) * 2.6,
            48 + math.cos(a) * 36, 45 + math.sin(a) * 18, "D")
    c.fill(dome & c.mask_ellipse(34, 34, 11, 5), "L")
    c.fill(dome & c.mask_ellipse(62, 37, 8, 4), "L")
    # base shadow in the coral's own palette, clipped to the dome
    c.fill(dome & (c.ys >= 60), "D")
    c.fill(dome & (c.ys >= 64), "n")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- sea fan
def coral_seafan():
    w, h = 112, 112
    c = Canvas(w, h, pal())
    base = c.mask_ellipse(56, 106, 22, 7)
    shade(c, base, "V", "U", "V", 0.3, 0.7)
    c.ellipse(56, 104, 16, 4, "U")
    # trunk
    c.rect(54, 92, 58, 104, "V")
    c.rect(54, 92, 55, 104, "U")

    def limb(x, y, ang, length, depth, bend=0.0):
        steps = max(3, int(length))
        px, py = x, y
        for s in range(1, steps + 1):
            t = s / steps
            a = ang + bend * t
            nx = x + math.cos(a) * length * t
            ny = y + math.sin(a) * length * t
            c.ellipse(nx, ny, 1.4, 1.4, "V")
            c.px(nx - 1, ny, "U")
            c.px(nx, ny - 1, "p")
            px, py = nx, ny
        if depth <= 0:
            c.ellipse(px, py, 2.2, 2.2, "p")
            c.px(px, py - 1, "q")
            return
        limb(px, py, a - 0.34, length * 0.64, depth - 1, -0.05)
        limb(px, py, a + 0.30, length * 0.61, depth - 1, 0.05)
        if depth >= 3:
            limb(px, py, a + 0.02, length * 0.7, depth - 1, 0.02)

    limb(56, 94, -math.pi / 2, 26, 4)
    limb(54, 98, -math.pi / 2 - 0.40, 23, 3, -0.10)
    limb(58, 98, -math.pi / 2 + 0.40, 23, 3, 0.10)
    limb(52, 100, -math.pi / 2 - 0.75, 18, 2, -0.15)
    limb(60, 100, -math.pi / 2 + 0.75, 18, 2, 0.15)
    # a few cross links
    for (x0, y0, x1, y1) in ((34, 48, 46, 40), (66, 44, 78, 52), (42, 68, 54, 60), (62, 62, 72, 70)):
        c.line(x0, y0, x1, y1, "U")
        c.px(x0, y0 + 1, "V")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- anemone
def anemone():
    w, h = 96, 82
    c = Canvas(w, h, pal())
    # base and column
    base = c.mask_ellipse(48, 71, 27, 8)
    shade(c, base, "Q", "p", "Q", 0.30, 0.70)
    c.ellipse(48, 68, 19, 6, "p")
    c.ellipse(48, 67, 14, 4, "q")
    col = c.mask_ellipse(48, 63, 15, 7)
    c.fill(col, "Q")
    c.fill(col & (c.ys <= 59), "p")
    c.fill(col & (c.ys <= 56), "q")

    # back tentacles, darker for depth
    n = 5
    for i in range(n):
        u = (i / (n - 1)) * 2 - 1
        x0 = 48 + u * 13
        length = 24 - 6 * abs(u) + math.sin(i * 2.3) * 2
        for s in range(7):
            t = s / 6
            ax = x0 + u * 12 * t + math.sin(t * 3.4 + i) * 1.0
            ay = 61 - length * t
            r = 2.4 * (1 - 0.7 * t)
            c.ellipse(ax, ay, r + 0.6, r + 0.6, "V")
        c.ellipse(ax, ay - 1, 1.7, 1.7, "Q")

    # front tentacles, tapered with bulb tips
    n = 11
    for i in range(n):
        u = (i / (n - 1)) * 2 - 1
        x0 = 48 + u * 13
        length = 26 - 7 * abs(u) + math.sin(i * 2.1) * 2
        for s in range(8):
            t = s / 7
            ax = x0 + u * 17 * t + math.sin(t * 3.2 + i * 0.7) * 1.1
            ay = 61 - length * t - 1.5 * t * t
            r = 2.5 * (1 - 0.7 * t)
            c.ellipse(ax, ay, r + 0.6, r + 0.6, "Q")
            c.ellipse(ax, ay - 1, r, r, "p")
        c.ellipse(ax, ay - 1, 2.2, 2.2, "q")
        c.px(ax - 1, ay - 2, "W")

    # short inner ring to fill the crown
    for i in range(5):
        u = (i / 4) * 2 - 1
        x0 = 48 + u * 6
        c.line(x0, 61, x0 + u * 4, 50 - 2 * abs(u), "Q")
        c.line(x0, 60, x0 + u * 4, 49 - 2 * abs(u), "p")
        c.ellipse(x0 + u * 4, 48 - 2 * abs(u), 2.0, 2.0, "q")
        c.px(x0 + u * 4, 47 - 2 * abs(u), "W")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- seaweed
def seaweed():
    w, h = 56, 116
    c = Canvas(w, h, pal())
    base = c.mask_ellipse(28, 110, 18, 5)
    shade(c, base, "H", "G", "H", 0.3, 0.7)
    c.ellipse(28, 108, 13, 3, "G")

    def ribbon(bx, phase, top, lean, width):
        steps = 108 - top
        left, right, centers = [], [], []
        for i in range(steps + 1):
            t = i / steps
            y = 108 - i
            x = bx + math.sin(t * 3.2 + phase) * 3.2 + lean * t * t
            half = width * (1 - 0.78 * t) + 0.6
            wob = 0.8 * math.sin(t * 16 + phase)
            left.append((x - half + wob, y))
            right.append((x + half + wob, y))
            centers.append((x, y))
        m = c.poly_mask(left + right[::-1])
        c.fill(m, "G")
        for (x, y) in left:
            c.px(x, y, "g")
        for (x, y) in right:
            c.px(x, y, "h")
        tx, ty = centers[-1]
        c.ellipse(tx, ty - 1, 1.8, 2.2, "G")
        c.px(tx - 1, ty - 2, "g")

    ribbon(12, 0.4, 30, -3.5, 4.6)
    ribbon(25, 2.1, 10, 0.5, 4.2)
    ribbon(39, 4.0, 22, 3.0, 4.4)
    # small side leaves near the base
    for (sx, sy, dx) in ((7, 88, -1), (46, 94, 1), (16, 102, 1)):
        for k in range(4):
            c.px(sx + dx * k, sy - k // 2, "G")
            c.px(sx + dx * k, sy - k // 2 + 1, "h")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- kelp
def kelp():
    w, h = 56, 144
    c = Canvas(w, h, pal())
    base = c.mask_ellipse(28, 138, 18, 5)
    shade(c, base, "H", "G", "H", 0.3, 0.7)
    # central stalk
    pts = []
    for y in range(136, 8, -1):
        t = (136 - y) / 128
        x = 28 + math.sin(t * 5.2) * 5
        pts.append((x, y))
        c.px(x - 1, y, "h")
        c.px(x, y, "G")
        c.px(x + 1, y, "G")
    # broad alternating blades
    for i in range(6, len(pts) - 6, 12):
        x, y = pts[i]
        side = 1 if (i // 12) % 2 == 0 else -1
        length = 12 + (i // 12) % 3 * 2
        blade = [(x, y + 2), (x + side * 4, y - 3), (x + side * (length - 2), y - 5),
                 (x + side * length, y - 2), (x + side * (length - 3), y + 2),
                 (x + side * 4, y + 4)]
        m = c.poly_mask(blade)
        c.fill(m, "G")
        c.fill(m & (c.ys >= y), "h")
        c.fill(m & (c.ys <= y - 4), "g")
        ray(c, m, x, y + 1, x + side * (length - 2), y - 2, "h")
    # top bulb
    x, y = pts[-1]
    c.ellipse(x, y - 2, 4, 5, "G")
    c.ellipse(x - 1, y - 3, 2, 2, "g")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- rock
def rock():
    w, h = 96, 58
    c = Canvas(w, h, pal())
    outer = [(6, 48), (3, 33), (12, 20), (28, 12), (48, 9), (68, 12), (84, 20), (92, 32), (91, 45), (82, 53), (18, 53)]
    m = c.poly_mask(outer)
    shade(c, m, "X", "x", "z", 0.28, 0.68)
    c.fill(m & (c.ys >= 50), "Z")
    # facets
    c.poly([(8, 33), (16, 21), (34, 14), (52, 12), (54, 22), (34, 24), (16, 29)], "x")
    c.poly([(60, 13), (78, 18), (88, 30), (86, 40), (70, 34), (62, 24)], "z")
    # cracks
    c.line(36, 22, 41, 32, "z"); c.line(41, 32, 37, 42, "z"); c.line(37, 42, 42, 48, "z")
    c.line(62, 18, 58, 28, "z"); c.line(58, 28, 63, 37, "z"); c.line(63, 37, 60, 46, "z")
    # moss
    moss = c.mask_ellipse(22, 19, 9, 4) & m
    c.fill(moss, "H")
    c.fill(c.mask_ellipse(20, 17, 6, 2.5) & m, "G")
    c.fill(c.mask_ellipse(79, 46, 8, 3) & m, "H")
    c.fill(c.mask_ellipse(78, 44, 5, 2) & m, "G")
    # pebbles at base
    c.ellipse(10, 54, 5, 2.5, "z")
    c.ellipse(86, 54, 4, 2, "z")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- seaweed
# --------------------------------------------------------------- shell
def shell():
    w, h = 48, 38
    c = Canvas(w, h, pal())
    # fan
    m = c.poly_mask([(4, 30), (10, 14), (18, 5), (30, 5), (38, 14), (44, 30), (24, 34)])
    c.fill(m, "q")
    c.fill(m & (c.ys >= 25), "p")
    # hinge
    c.ellipse(24, 31, 7, 3, "Q")
    # ridges
    for i in range(-4, 5):
        ray(c, m, 24, 33, 24 + i * 5.5, 6 + abs(i) * 1.6, "Q")
        ray(c, m, 24, 33, 24 + i * 5.5 - 1, 7 + abs(i) * 1.6, "W")
    # base shadow
    c.ellipse(24, 36, 19, 3, "Q")
    c.px(18, 12, "W"); c.px(19, 12, "W")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- shipwreck
def shipwreck():
    w, h = 192, 112
    c = Canvas(w, h, pal())
    hull = c.poly_mask([(16, 62), (30, 84), (56, 96), (140, 96), (168, 82), (180, 64),
                        (158, 70), (132, 76), (56, 76), (34, 70)])
    shade(c, hull, "M", "m", "n", 0.24, 0.70)
    # deck plank
    c.poly([(30, 70), (56, 76), (134, 76), (158, 70), (150, 62), (44, 62)], "n")
    c.poly([(34, 62), (46, 56), (144, 56), (150, 62), (44, 62)], "m")
    for y in (66, 70, 74):
        c.line(38, y, 152, y, "n")
    # cabin
    cab = c.poly_mask([(62, 56), (70, 34), (130, 34), (138, 56)])
    c.fill(cab, "M")
    c.fill(cab & (c.ys <= 40), "m")
    c.rect(62, 50, 138, 58, "M")
    c.rect(62, 50, 138, 53, "m")
    # windows
    for x in (76, 96, 116):
        c.rect(x, 42, x + 8, 49, "S")
        c.rect(x + 1, 43, x + 7, 48, "N")
        c.px(x + 2, 44, "b")
    # broken mast
    c.line(108, 34, 116, 4, "M")
    c.line(109, 34, 117, 4, "m")
    c.line(116, 4, 146, 18, "M")
    c.poly([(117, 18), (143, 24), (137, 46), (113, 40)], "w")
    c.fill(c.poly_mask([(117, 18), (143, 24), (137, 46), (113, 40)]) & (c.ys >= 36), "C")
    # gaps / holes
    c.ellipse(50, 84, 8, 5, "n")
    c.ellipse(50, 84, 4, 2.5, "N")
    c.ellipse(146, 84, 6, 4, "n")
    # hull ribs
    for x in (64, 84, 104, 124, 142):
        c.line(x, 77, x - 3, 94, "n")
    # seaweed
    c.line(24, 86, 20, 104, "H")
    c.line(26, 86, 30, 106, "G")
    c.line(166, 84, 172, 104, "H")
    c.line(168, 84, 162, 100, "G")
    # starfish on hull
    c.ellipse(68, 87, 4, 3, "R")
    for a in range(5):
        rad = math.radians(a * 72 - 90)
        c.line(68, 87, 68 + math.cos(rad) * 6, 87 + math.sin(rad) * 5, "R")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- treasure
def treasure():
    w, h = 80, 64
    c = Canvas(w, h, pal())
    # spilled coins
    for (x, y) in ((16, 30), (24, 25), (34, 23), (44, 24), (54, 27), (62, 31), (30, 31), (46, 31)):
        c.ellipse(x, y, 5, 3, "y")
        c.ellipse(x, y - 1, 4, 2, "Y")
        c.px(x - 1, y - 2, "l")
    # chest body
    body = c.mask_ellipse(40, 48, 30, 14)
    c.poly([(12, 38), (68, 38), (70, 58), (10, 58)], "M")
    c.rect(12, 40, 68, 58, "M")
    c.fill(body & (c.ys >= 52), "n")
    c.rect(12, 42, 68, 45, "m")
    for x in (18, 34, 50, 64):
        c.line(x, 46, x, 58, "n")
    # gold bands
    c.rect(12, 52, 68, 56, "y")
    c.rect(12, 53, 68, 55, "Y")
    for x in (16, 62):
        c.rect(x, 40, x + 4, 56, "y")
        c.rect(x + 1, 41, x + 3, 55, "Y")
    # lid
    lid = c.poly_mask([(8, 30), (12, 20), (24, 14), (56, 14), (68, 20), (72, 30), (72, 38), (8, 38)])
    shade(c, lid, "M", "m", "n", 0.28, 0.7)
    c.rect(8, 28, 72, 32, "y")
    c.rect(8, 29, 72, 31, "Y")
    # lock
    c.rect(36, 38, 44, 50, "y")
    c.rect(38, 40, 42, 48, "Y")
    c.rect(39, 43, 41, 46, "n")
    c.px(39, 44, "s")
    # highlights
    c.px(10, 22, "x")
    c.line(14, 22, 26, 18, "m")
    c.apply_outline()
    return c.image()


PROPS = {
    "coral_branching": coral_branching, "coral_brain": coral_brain,
    "coral_seafan": coral_seafan, "anemone": anemone, "rock": rock,
    "seaweed": seaweed, "kelp": kelp, "shell": shell,
    "shipwreck": shipwreck, "treasure": treasure,
}


def save_all():
    for name, fn in PROPS.items():
        fn().save(os.path.join(OUT, name + ".png"))
    print("props written to", OUT)


if __name__ == "__main__":
    save_all()
