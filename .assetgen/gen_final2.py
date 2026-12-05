"""Final aquarium art set, v2. Hand-shaped pixel fish, clean clipped shading."""
import os
import math
import numpy as np
from PIL import Image
from pixelart_proto2 import Canvas, MASTER

OUT = os.path.join(os.path.dirname(__file__), "final2")
os.makedirs(OUT, exist_ok=True)
P = MASTER


def pal():
    return {"o": P["outline"], "K": P["black"], "E": P["eye"], "P": P["pupil"],
            "W": P["white"], "w": P["white_sh"], "C": P["cream"],
            "O": P["orange"], "L": P["orange_lt"], "D": P["orange_dk"],
            "Y": P["yellow"], "y": P["yellow_dk"], "l": P["yellow_lt"],
            "B": P["blue"], "b": P["blue_lt"], "e": P["blue_dk"], "N": P["blue_deep"],
            "G": P["green"], "g": P["green_lt"], "h": P["green_dk"], "H": P["green_deep"],
            "R": P["red"], "r": P["red_lt"], "d": P["red_dk"],
            "p": P["pink"], "q": P["pink_lt"], "Q": P["pink_dk"],
            "U": P["purple"], "u": P["purple_lt"], "V": P["purple_dk"],
            "T": P["cyan"], "t": P["cyan_dk"],
            "M": P["brown"], "m": P["brown_lt"], "n": P["brown_dk"],
            "S": P["sand"], "s": P["sand_lt"],
            "X": P["gray"], "x": P["gray_lt"], "z": P["gray_dk"], "Z": P["gray_deep"]}


def eye(c, cx, cy, r=3.6, look=1, ring="o"):
    c.ellipse(cx, cy, r, r, ring)
    c.ellipse(cx, cy, r - 0.9, r - 0.9, "E")
    c.ellipse(cx + look, cy, max(1.1, r * 0.4), max(1.2, r * 0.44), "P")
    c.px(cx - r * 0.35, cy - r * 0.45, "E")


def shade(c, mask, base, light=None, dark=None, lf=0.30, df=0.68):
    c.fill(mask, base)
    ys = c.ys
    y0, y1 = ys[mask].min(), ys[mask].max()
    if light:
        c.fill(mask & (ys <= y0 + (y1 - y0) * lf), light)
    if dark:
        c.fill(mask & (ys >= y0 + (y1 - y0) * df), dark)


def ray(c, mask, x0, y0, x1, y1, color):
    x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        if 0 <= x0 < c.w and 0 <= y0 < c.h and mask[y0, x0]:
            c.px(x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def band(c, mask, x0, width, color, slope=0.0, cy=None):
    if cy is None:
        cy = c.h // 2
    for y in range(c.h):
        xx = int(round(x0 + slope * (y - cy)))
        for x in range(xx, xx + width):
            if 0 <= x < c.w and mask[y, x]:
                c.px(x, y, color)


def tail_fan(c, bx, by, tip, half, fill, dark, light, rays=3, notch=3):
    pts = [(bx, by - 3), (tip, by - half), (tip + notch, by), (tip, by + half), (bx, by + 3)]
    m = c.poly_mask(pts)
    c.fill(m, fill)
    # darker base wedge and lower half
    c.fill(m & (c.xs <= tip + (bx - tip) * 0.34), dark)
    c.fill(m & (c.ys >= by + half * 0.55), dark)
    # only three structural rays so the fan doesn't read as straw
    for i in (-1, 0, 1):
        ray(c, m, bx, by, tip + 1, by + i * (half * 0.55), light if i == 0 else dark)
    ray(c, m, tip, by - half + 1, tip + notch, by, light)
    ray(c, m, tip, by + half - 1, tip + notch, by, dark)
    return m


def mouth(c, mask, x, y, color="K", rx=2.4, ry=1.4):
    c.fill(mask & c.mask_ellipse(x, y, rx, ry), color)


def pectoral(c, x, y, size, fill, dark, up=True):
    s = size
    pts = [(x, y), (x - s, y + (s * 0.55 if up else -s * 0.55)),
           (x - s * 0.6, y + s), (x + s * 0.15, y + s * 0.55)]
    m = c.poly_mask(pts)
    c.fill(m, fill)
    ray(c, m, x, y, x - s, y + (s * 0.5 if up else -s * 0.5), dark)
    return m


# --------------------------------------------------------------- small reef
def smallreef(frame=0):
    w, h = 58, 30
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -1
    tail_fan(c, 20, 15 + ty, 9, 6, "Y", "y", "l", 2)
    c.poly([(21, 11), (28, 7), (39, 7), (45, 10)], "e")
    c.poly([(21, 19), (28, 23), (39, 23), (45, 20)], "e")
    body = c.mask_ellipse(34, 15, 15, 8.5)
    shade(c, body, "T", "b", "t", 0.30, 0.68)
    # silver belly
    c.fill(body & (c.ys >= 20), "w")
    # lateral yellow stripe
    for x in range(16, 50):
        for y in (16, 17):
            if body[y, x]:
                c.px(x, y, "Y" if y == 16 else "y")
    # dorsal blue cap
    c.fill(body & (c.ys <= 9), "b")
    ray(c, body, 43, 10, 43, 21, "b")
    eye(c, 45, 12, 2.9, 1, "o")
    mouth(c, body, 49, 16, "e", 2.0, 1.2)
    c.px(47, 14, "e")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- clownfish
def clownfish(frame=0):
    w, h = 92, 46
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    fy = 0 if frame == 0 else 2
    tail_fan(c, 25, 24 + ty, 6, 11, "O", "D", "L", 3)
    # dorsal and anal ridges
    c.poly([(27, 15), (35, 5), (53, 3), (67, 11), (61, 17)], "O")
    c.poly([(31, 8), (53, 4), (64, 11), (58, 15)], "L")
    c.poly([(27, 33), (35, 43), (53, 44), (66, 36), (60, 30)], "O")
    c.poly([(31, 40), (53, 43), (63, 36), (57, 32)], "D")
    body = c.mask_ellipse(48, 24, 28, 14)
    snout = c.mask_ellipse(74, 26, 5.5, 5)
    body = body | snout
    shade(c, body, "O", "L", "D", 0.30, 0.66)
    c.fill(snout & (c.ys >= 28), "D")
    # three white bands with black borders
    for bx, bw, sl in ((22, 4, 0.30), (43, 5, 0.16), (63, 4, 0.10)):
        band(c, body, bx - 1, bw + 2, "K", sl, 24)
        band(c, body, bx, bw, "W", sl, 24)
        band(c, body, bx, 1, "w", sl, 24)
    # pectoral
    m = pectoral(c, 60, 28 + fy, 9, "L", "D", True)
    # eye + mouth + gill
    eye(c, 70, 18, 3.5, 1, "K")
    mouth(c, body, 79, 26, "K", 2.6, 1.5)
    c.px(77, 24, "K")
    ray(c, body, 65, 15, 65, 30, "D")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- blue tang
def bluetang(frame=0):
    w, h = 92, 46
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    fy = 0 if frame == 0 else 2
    tail_fan(c, 25, 23 + ty, 6, 12, "Y", "y", "l", 3)
    c.poly([(28, 14), (40, 4), (64, 4), (79, 14)], "e")
    c.poly([(28, 32), (40, 42), (64, 42), (79, 32)], "e")
    c.poly([(33, 14), (43, 7), (62, 7), (74, 14)], "B")
    body = c.mask_ellipse(56, 23, 29, 16)
    shade(c, body, "B", "b", "N", 0.28, 0.68)
    # clean blue body with a yellow belly accent
    c.fill(body & (c.ys >= 34) & (c.xs >= 44), "Y")
    c.fill(body & (c.ys >= 37) & (c.xs >= 50), "y")
    # dark dorsal edge and fin rays
    c.poly([(36, 12), (46, 7), (62, 7), (73, 12), (66, 14), (46, 11)], "N")
    m = pectoral(c, 73, 27 + fy, 7, "Y", "y", True)
    eye(c, 76, 18, 3.2, 1, "N")
    mouth(c, body, 83, 25, "N", 2.4, 1.4)
    c.px(81, 23, "K")
    ray(c, body, 70, 14, 68, 29, "e")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- goldfish
def goldfish(frame=0):
    w, h = 84, 46
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    # twin flowing tail lobes
    up = [(25, 20), (16, 9), (9, 10), (7, 14), (14, 23), (24, 24)]
    dn = [(25, 26), (16, 37), (9, 36), (7, 32), (14, 24), (24, 22)]
    mu = c.poly_mask(up); md = c.poly_mask(dn)
    mt = mu | md
    c.fill(mt, "O")
    c.fill(mu & (c.ys <= 12), "L")
    c.fill(md & (c.ys >= 34), "D")
    for (x1, y1) in ((16, 9), (10, 11), (8, 14), (16, 37), (10, 35), (8, 32)):
        ray(c, mt, 24, 23, x1, y1, "L" if y1 < 23 else "D")
    c.poly([(27, 13), (34, 4), (49, 5), (57, 13)], "O")
    c.poly([(31, 10), (40, 7), (52, 10)], "L")
    body = c.mask_ellipse(44, 23, 22, 14)
    shade(c, body, "O", "L", "D", 0.28, 0.66)
    c.fill(body & (c.ys >= 27) & (c.xs >= 38), "y")
    # scale glints
    for y in range(16, 32, 4):
        for x in range(28, 60, 5):
            if body[y, x] and (x + y) % 3 == 0:
                c.px(x, y, "y")
    m = pectoral(c, 54, 27, 8, "L", "D", True)
    eye(c, 58, 18, 3.3, 1, "K")
    mouth(c, body, 65, 25, "D", 2.4, 1.4)
    c.px(63, 23, "K")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- koi
def koi(frame=0):
    w, h = 100, 46
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -3
    tm = tail_fan(c, 30, 23 + ty, 8, 12, "W", "w", "W", 4)
    c.fill(tm & (c.xs <= 11), "L")
    c.fill(tm & (c.xs <= 9), "O")
    c.poly([(34, 13), (43, 6), (59, 6), (67, 13)], "W")
    c.poly([(38, 11), (46, 8), (58, 8), (62, 12)], "w")
    body = c.mask_ellipse(58, 23, 29, 12)
    shade(c, body, "W", "W", "w", 0.20, 0.62)
    # red-orange patches
    for (cx, cy, rx, ry) in ((44, 19, 8, 6), (60, 28, 7, 4), (70, 18, 6, 5)):
        c.fill(body & c.mask_ellipse(cx, cy, rx, ry), "O")
    c.fill(body & c.mask_ellipse(50, 27, 6, 4), "R")
    # gill curve
    ray(c, body, 68, 13, 67, 33, "w")
    # scale hint
    for y in range(16, 32, 3):
        for x in range(36, 84, 5):
            if body[y, x] and c.get(x, y) in ("W", "w"):
                c.px(x, y, "w")
    m = pectoral(c, 67, 28, 7, "W", "w", True)
    eye(c, 77, 18, 3.1, 1, "K")
    mouth(c, body, 84, 24, "D", 2.2, 1.2)
    c.px(82, 22, "K")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- tropical
def tropical(frame=0):
    w, h = 84, 44
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    tail_fan(c, 24, 22 + ty, 7, 10, "Y", "y", "l", 3)
    c.poly([(30, 12), (38, 6), (54, 7), (62, 13)], "Y")
    c.poly([(32, 12), (40, 8), (52, 9), (58, 13)], "l")
    c.poly([(30, 32), (38, 38), (54, 37), (62, 31)], "h")
    body = c.mask_ellipse(44, 22, 25, 13)
    shade(c, body, "G", "g", "h", 0.28, 0.68)
    # three horizontal magenta stripes
    for yy, col in ((15, "U"), (16, "V"), (21, "U"), (22, "V"), (28, "U"), (29, "V")):
        for x in range(18, 70):
            if body[yy, x]:
                c.px(x, yy, col)
    # yellow lateral streak under the top stripe
    for x in range(24, 64):
        if body[13, x]:
            c.px(x, 13, "Y")
    m = pectoral(c, 56, 26, 7, "Y", "y", True)
    eye(c, 62, 18, 3.0, 1, "K")
    mouth(c, body, 68, 24, "h", 2.3, 1.3)
    c.px(66, 22, "K")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- exotic
def exotic(frame=0):
    w, h = 88, 46
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    tail_fan(c, 25, 23 + ty, 4, 14, "u", "V", "u", 4)
    # tall flowing dorsal sail
    dors = c.poly_mask([(33, 14), (38, 3), (50, 1), (63, 6), (67, 15)])
    c.fill(dors, "u")
    c.fill(dors & (c.ys <= 9), "T")
    c.fill(dors & (c.ys >= 11), "V")
    # anal veil
    anal = c.poly_mask([(33, 32), (38, 43), (50, 45), (63, 40), (67, 31)])
    c.fill(anal, "u")
    c.fill(anal & (c.ys >= 39), "T")
    c.fill(anal & (c.ys <= 35), "V")
    # body
    body = c.mask_ellipse(47, 23, 25, 12.5)
    shade(c, body, "U", "u", "V", 0.30, 0.66)
    c.fill(body & (c.ys >= 30), "V")
    # cyan markings, clipped to the body
    for (sx, sy) in ((32, 19), (38, 27), (46, 17), (53, 28), (59, 20), (42, 23), (49, 24), (56, 24)):
        if body[int(sy), int(sx)]:
            c.ellipse(sx, sy, 1.4, 1.4, "T")
    for x in range(30, 63):
        if body[23, x]:
            c.px(x, 23, "t")
    # trailing fin filaments, clipped to the anal fin
    for i in range(5):
        yy = 39 + i
        if 0 <= yy < h and anal[yy, 60]:
            c.px(60 + i // 2, yy, "u")
    m = pectoral(c, 61, 27, 8, "u", "V", True)
    eye(c, 63, 19, 3.2, 1, "V")
    mouth(c, body, 70, 24, "V", 2.2, 1.2)
    c.px(68, 22, "K")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- angelfish
def angelfish(frame=0):
    w, h = 82, 86
    c = Canvas(w, h, pal())
    sway = 0 if frame == 0 else 2
    # tail and peduncle
    c.poly([(24, 43), (6, 33), (10, 43), (6, 53), (24, 43)], "Q")
    c.poly([(23, 43), (10, 37), (13, 43), (10, 49), (23, 43)], "p")
    c.poly([(22, 38), (30, 35), (30, 51), (22, 48)], "p")
    # tall dorsal sail, one continuous shape
    dors = c.poly_mask([(27, 36), (30, 18), (35, 6 + sway), (42, 2 + sway),
                        (50, 8 + sway), (54, 20), (51, 36)])
    c.fill(dors, "p")
    c.fill(dors & (c.ys <= 9 + sway), "q")
    c.fill(dors & (c.ys >= 26), "Q")
    # tall anal sail
    anal = c.poly_mask([(27, 50), (30, 68), (35, 80 - sway), (42, 84 - sway),
                        (50, 78 - sway), (54, 66), (51, 50)])
    c.fill(anal, "p")
    c.fill(anal & (c.ys >= 78 - sway), "q")
    c.fill(anal & (c.ys <= 60), "Q")
    # fin ribs, subtle
    for i in range(3):
        ray(c, dors, 34 + i * 5, 33, 39 + i * 4, 10 + sway, "Q")
        ray(c, anal, 34 + i * 5, 53, 39 + i * 4, 76 - sway, "Q")
    # wide diamond body
    body = c.mask_ellipse(43, 43, 19, 27, p=1.7) | c.poly_mask([(22, 38), (31, 35), (31, 51), (22, 48)])
    shade(c, body, "W", "W", "w", 0.22, 0.68)
    # pink face
    c.fill(body & (c.xs >= 50) & (c.ys >= 30), "q")
    c.fill(body & (c.xs >= 55) & (c.ys >= 40), "p")
    # narrow black bars on the body only
    for bx, bw, sl in ((31, 2, 0.08), (42, 2, 0.04), (52, 2, 0.0)):
        band(c, body, bx, bw, "K", sl, 43)
    eye(c, 55, 35, 3.1, 1, "Q")
    mouth(c, body, 58, 45, "Q", 2.2, 1.2)
    c.px(55, 43, "K")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- butterflyfish
def butterflyfish(frame=0):
    w, h = 80, 48
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    tail_fan(c, 25, 24 + ty, 8, 9, "Y", "y", "l", 3)
    c.poly([(28, 13), (38, 5), (54, 5), (64, 12)], "Y")
    c.poly([(28, 35), (38, 43), (54, 43), (64, 36)], "y")
    body = c.mask_ellipse(44, 24, 24, 15)
    shade(c, body, "Y", "l", "y", 0.28, 0.66)
    # black eye band
    band(c, body, 53, 4, "K", 0.16, 24)
    # eyespot near tail
    c.fill(body & c.mask_ellipse(29, 23, 3.2, 3.2), "K")
    c.fill(body & c.mask_ellipse(29, 23, 1.2, 1.2), "Y")
    # snout
    snout = c.poly_mask([(62, 20), (75, 24), (62, 28)])
    c.fill(snout, "Y")
    c.fill(snout & (c.ys >= 25), "y")
    # fine scale dots
    for y in range(14, 36, 3):
        for x in range(32, 58, 4):
            if body[y, x] and c.get(x, y) == "Y":
                c.px(x, y, "l")
    m = pectoral(c, 53, 28, 7, "l", "y", True)
    eye(c, 56, 19, 3.2, 1, "K")
    mouth(c, snout, 73, 25, "K", 2.2, 1.2)
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- pufferfish
def pufferfish(frame=0):
    w, h = 72, 60
    c = Canvas(w, h, pal())
    fy = 0 if frame == 0 else 2
    r = 21
    body = c.mask_ellipse(34, 31, r, r)
    shade(c, body, "l", "W", "y", 0.30, 0.68)
    # spots
    for (sx, sy) in ((20, 32), (26, 43), (40, 42), (47, 32), (32, 48), (16, 24), (50, 41), (28, 21)):
        c.fill(body & c.mask_ellipse(sx, sy, 1.6, 1.6), "Q")
    # spikes (back and bottom)
    for a in range(0, 360, 24):
        if 20 < a < 160:
            continue
        rad = math.radians(a)
        x0 = 34 + math.cos(rad) * (r - 1)
        y0 = 31 + math.sin(rad) * (r - 1)
        x1 = 34 + math.cos(rad) * (r + 4)
        y1 = 31 + math.sin(rad) * (r + 4)
        c.line(x0, y0, x1, y1, "M")
        c.px(x1, y1, "m")
    # tail
    c.poly([(13, 31), (2, 23 + fy), (6, 31), (2, 39 - fy), (13, 31)], "Y")
    c.poly([(12, 31), (5, 27 + fy), (7, 31), (5, 35 - fy), (12, 31)], "y")
    # side fins, small and fan-like
    lf = c.poly_mask([(15, 33), (7, 29 + fy), (10, 36 + fy), (16, 37)])
    c.fill(lf, "l")
    c.fill(lf & (c.ys >= 35), "y")
    ray(c, lf, 15, 34, 8, 30 + fy, "y")
    rf = c.poly_mask([(53, 36), (62, 32 - fy), (59, 40 - fy), (52, 39)])
    c.fill(rf, "l")
    c.fill(rf & (c.ys >= 38), "y")
    ray(c, rf, 53, 37, 60, 33 - fy, "y")
    # eyes
    eye(c, 24, 23, 4.2, 1, "o")
    eye(c, 43, 23, 4.2, 1, "o")
    # mouth / beak
    c.poly([(29, 36), (35, 39), (29, 42)], "M")
    c.px(34, 39, "n")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- lionfish
def lionfish(frame=0):
    w, h = 100, 60
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    tail_fan(c, 28, 30 + ty, 5, 15, "d", "d", "R", 3)
    # dorsal spines with membranes
    for i, x in enumerate((35, 44, 53, 62, 70)):
        topx = x - 5 + i
        c.line(x, 18, topx, 3 + (i % 2) * 2, "R")
        c.line(x + 1, 18, topx + 1, 4 + (i % 2) * 2, "r")
        c.poly([(x, 18), (topx, 3 + (i % 2) * 2), (x + 8, 15)], "d")
    # anal spines
    for i, x in enumerate((40, 49, 58)):
        c.line(x, 43, x - 3 + i, 56, "d")
    body = c.mask_ellipse(56, 30, 27, 13.5)
    shade(c, body, "R", "r", "d", 0.28, 0.68)
    # white bands
    for bx in (38, 51, 64):
        band(c, body, bx, 3, "W", 0.18, 30)
        band(c, body, bx + 3, 1, "w", 0.18, 30)
    # big fan pectoral fin
    pec = c.poly_mask([(58, 31), (41, 45), (51, 55), (67, 49), (72, 35)])
    c.fill(pec, "r")
    c.fill(pec & (c.ys >= 46), "d")
    for i in range(5):
        ray(c, pec, 58, 32, 43 + i * 6, 51 - abs(i - 2) * 4, "R")
    eye(c, 73, 26, 3.4, 1, "d")
    c.rect(81, 32, 83, 33, "d")
    c.px(80, 31, "K")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- turtle
def turtle(frame=0):
    w, h = 124, 76
    c = Canvas(w, h, pal())
    lift = 0 if frame == 0 else 3
    # rear flippers
    c.poly([(28, 46), (13, 56 - lift), (23, 56), (37, 50)], "G")
    c.poly([(28, 30), (13, 20 + lift), (23, 20), (37, 26)], "G")
    c.px(15, 54 - lift, "g")
    c.px(16, 21 + lift, "g")
    # tail
    c.poly([(23, 39), (13, 41), (23, 44)], "h")
    # front flippers, rounded
    front_b = c.poly_mask([(64, 51), (72, 60), (82, 64), (90, 61), (81, 54), (71, 50)])
    c.fill(front_b, "G")
    c.fill(front_b & (c.ys >= 58), "h")
    c.px(86, 61, "g")
    front_t = c.poly_mask([(64, 25), (72, 16), (82, 12), (90, 15), (81, 22), (71, 26)])
    c.fill(front_t, "G")
    c.fill(front_t & (c.ys <= 17), "g")
    c.px(86, 15, "g")
    # shell rim
    shell = c.mask_ellipse(54, 38, 31, 19)
    c.fill(shell, "h")
    ring = c.mask_ellipse(54, 38, 27.5, 16.5) & ~c.mask_ellipse(54, 38, 25.5, 14.5)
    c.fill(ring, "H")
    inner = c.mask_ellipse(54, 38, 26.5, 15.5)
    shade(c, inner, "G", "g", "h", 0.26, 0.68)
    # central scute
    c.ellipse(54, 38, 12.5, 8.5, "h")
    c.ellipse(54, 38, 11.5, 7.5, "g")
    c.ellipse(54, 38, 8, 4.5, "G")
    # radial scute lines
    for k in range(6):
        a = math.radians(30 + k * 60)
        ray(c, inner, 54 + math.cos(a) * 12, 38 + math.sin(a) * 8,
            54 + math.cos(a) * 25, 38 + math.sin(a) * 15, "h")
    # scute highlight dots
    for k in range(6):
        a = math.radians(30 + k * 60)
        c.px(54 + math.cos(a) * 19, 38 + math.sin(a) * 11, "g")
    # neck and head
    neck = c.poly_mask([(80, 34), (94, 33), (94, 45), (80, 44)])
    c.fill(neck, "G")
    c.fill(neck & (c.ys <= 35), "g")
    head = c.mask_ellipse(100, 39, 11, 8.5)
    c.fill(head, "G")
    c.fill(head & (c.ys <= 35), "g")
    c.fill(head & (c.ys >= 44), "h")
    # beak
    c.poly([(106, 40), (111, 43), (106, 46)], "h")
    eye(c, 103, 36, 3.0, 1, "o")
    c.px(107, 41, "o")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- crab
def crab(frame=0):
    w, h = 72, 50
    c = Canvas(w, h, pal())
    up = 0 if frame == 0 else 2
    # legs, three per side, bent
    for side in (-1, 1):
        for i in range(3):
            base_x = 34 + side * 15
            base_y = 30 + i * 3
            knee_x = base_x + side * 6
            knee_y = base_y + 4
            foot_x = base_x + side * 12
            foot_y = base_y + 10 - i
            c.line(base_x, base_y, knee_x, knee_y, "d")
            c.line(knee_x, knee_y, foot_x, foot_y, "d")
            c.line(base_x, base_y - 1, knee_x, knee_y - 1, "R")
            c.line(knee_x, knee_y - 1, foot_x, foot_y - 1, "R")
            c.px(foot_x, foot_y, "r")
    # claws
    for side in (-1, 1):
        bx = 34 + side * 22
        by = 16 - up
        c.line(34 + side * 13, 27, bx - side * 4, by + 4, "d")
        c.line(34 + side * 13, 26, bx - side * 4, by + 3, "R")
        c.ellipse(bx, by, 6.5, 5.5, "R")
        c.ellipse(bx - side * 1, by - 1, 4.5, 3.2, "r")
        # open pincer fingers
        c.poly([(bx + side * 2, by - 4), (bx + side * 8, by - 8),
                (bx + side * 10, by - 5), (bx + side * 5, by - 1)], "R")
        c.poly([(bx + side * 1, by + 2), (bx + side * 8, by + 1),
                (bx + side * 9, by + 4), (bx + side * 3, by + 5)], "R")
        c.line(bx + side * 4, by - 2, bx + side * 8, by - 4, "d")
        c.line(bx + side * 3, by + 3, bx + side * 7, by + 3, "d")
        c.px(bx - side * 2, by - 2, "r")
    # shell
    shell = c.mask_ellipse(34, 32, 19, 11)
    shade(c, shell, "R", "r", "d", 0.30, 0.66)
    for (sx, sy) in ((26, 27), (34, 25), (42, 27), (29, 35), (39, 35)):
        c.px(sx, sy, "r")
    # eye stalks
    c.line(30, 23, 28, 13 - up // 2, "R")
    c.line(38, 23, 40, 13 - up // 2, "R")
    eye(c, 28, 12 - up // 2, 2.5, 0, "o")
    eye(c, 40, 12 - up // 2, 2.5, 0, "o")
    # mouth
    c.line(31, 36, 34, 38, "d")
    c.line(37, 36, 34, 38, "d")
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- royal gramma
def royalgramma(frame=0):
    w, h = 76, 38
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    tail_fan(c, 22, 19 + ty, 4, 11, "Y", "y", "l", 3)
    c.poly([(26, 10), (36, 5), (52, 6), (59, 11)], "V")
    body = c.mask_ellipse(42, 19, 23, 10)
    shade(c, body, "U", "u", "V", 0.26, 0.66)
    # yellow rear half with soft diagonal
    for y in range(h):
        edge = 38 + int((y - 19) * 0.35)
        for x in range(edge, w):
            if body[y, x]:
                c.px(x, y, "Y" if y < 24 else "y")
    for y in range(h):
        if body[y, 38]:
            c.px(38 + int((y - 19) * 0.35), y, "u")
    # black eye stripe
    band(c, body, 46, 3, "K", -0.05, 19)
    for x in range(52, 64):
        for y in (16, 17):
            if body[y, x]:
                c.px(x, y, "K")
    m = pectoral(c, 48, 24, 6, "u", "V", True)
    eye(c, 54, 15, 2.9, 1, "K")
    mouth(c, body, 61, 20, "K", 2.2, 1.2)
    c.apply_outline()
    return c.image()


# --------------------------------------------------------------- moorish idol
def moorishidol(frame=0):
    w, h = 96, 46
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    tail_fan(c, 26, 24 + ty, 8, 10, "Y", "y", "l", 3)
    # long sickle dorsal
    dors = c.poly_mask([(34, 16), (32, 2 + ty), (38, 0 + ty), (47, 8), (52, 16)])
    c.fill(dors, "W")
    c.fill(dors & (c.ys <= 8 + ty), "Y")
    c.fill(dors & (c.xs <= 39), "y")
    # trailing filament
    for i in range(8):
        c.px(36 + i // 3, 3 + ty + i, "Y")
    body = c.mask_ellipse(49, 24, 23, 14)
    shade(c, body, "W", "W", "w", 0.20, 0.62)
    # black bands
    for bx, bw, sl in ((34, 5, 0.12), (54, 5, 0.06)):
        band(c, body, bx, bw, "K", sl, 24)
        band(c, body, bx + bw, 1, "Q", sl, 24)
    # yellow snout
    snout = c.poly_mask([(66, 20), (82, 24), (66, 28)])
    c.fill(snout, "Y")
    c.fill(snout & (c.ys >= 25), "y")
    # pectoral
    m = pectoral(c, 56, 28, 7, "Y", "y", True)
    eye(c, 60, 20, 3.2, 1, "K")
    mouth(c, snout, 77, 24, "K", 2.0, 1.1)
    c.px(75, 26, "y")
    c.apply_outline()
    return c.image()


FISH = {
    "smallreef": smallreef, "clownfish": clownfish, "bluetang": bluetang,
    "goldfish": goldfish, "koi": koi, "tropical": tropical, "exotic": exotic,
    "angelfish": angelfish, "butterflyfish": butterflyfish, "pufferfish": pufferfish,
    "lionfish": lionfish, "turtle": turtle, "crab": crab,
    "royalgramma": royalgramma, "moorishidol": moorishidol,
}


def save_all():
    for name, fn in FISH.items():
        for i in range(2):
            fn(i).save(os.path.join(OUT, f"{name}_{i}.png"))
    print("fish written to", OUT)


if __name__ == "__main__":
    save_all()
