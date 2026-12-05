"""Full aquarium art set. Code-drawn pixel art, 1:1 screen pixels at draw scale .25."""
import os
import math
import numpy as np
from PIL import Image
from pixelart2x import eye
from pixelart_proto2 import Canvas, MASTER, checker

OUT = os.path.join(os.path.dirname(__file__), "final")
os.makedirs(OUT, exist_ok=True)

P = MASTER


def pal(**overrides):
    base = {"o": P["outline"], "K": P["black"], "E": P["eye"], "P": P["pupil"],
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
    base.update(overrides)
    return base


def fin(c, pts, fill, light=None, dark=None, ray=None):
    c.poly(pts, fill)
    if light:
        # highlight along the upper edge
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            if y1 <= y0:
                c.line(x0, y0, x1, y1, light)
    if dark:
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if y1 >= y0 and abs(x1 - x0) + abs(y1 - y0) > 6:
                c.line(x0, y0, x1, y1, dark)
    if ray:
        x0, y0 = pts[0]
        for x1, y1 in pts[1:-1]:
            c.line(x0, y0, (x0 + x1) // 2, (y0 + y1) // 2, ray)


def tail_fan(c, cx, cy, rx, ry, fill, dark, light, rays=3):
    c.ellipse(cx, cy, rx, ry, fill)
    c.ellipse(cx + rx * 0.25, cy, rx * 0.55, ry * 0.7, dark)
    for i in range(-rays, rays + 1):
        c.line(cx + rx * 0.8, cy, cx - rx * 0.55, cy + i * (ry / (rays + 1)), light if i % 2 == 0 else dark)


# ================================================================= fish
def smallreef(frame=0):
    w, h = 60, 32
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -1
    c.poly([(18, 16 + ty), (4, 8 + ty), (8, 16 + ty), (4, 24 + ty), (18, 16 + ty)], "Y")
    c.line(18, 10 + ty, 18, 22 + ty, "y")
    c.poly([(20, 10), (30, 5), (42, 7), (48, 11)], "T")
    c.poly([(20, 22), (30, 27), (42, 25), (48, 21)], "t")
    body = c.mask_ellipse(32, 16, 19, 9)
    c.idx[body] = c.char_to_idx["T"]
    c.idx[body & (c.ys >= 21)] = c.char_to_idx["t"]
    c.idx[body & (c.ys <= 12) & (c.xs <= 44)] = c.char_to_idx["E"]  # placeholder
    c.idx[body & (c.ys <= 12) & (c.xs <= 44)] = 0  # index of 'o'? fix below
    # proper light blue: use b
    c.idx[body & (c.ys <= 12) & (c.xs <= 44)] = c.char_to_idx["b"]
    # yellow lateral stripe + belly
    for x in range(14, 50):
        c.px(x, 20, "Y")
        c.px(x, 21, "y")
    # eye
    eye(c, 44, 13, 3.6, 3.6, 1, "o")
    c.rect(51, 17, 53, 18, "e")
    c.apply_outline()
    return c.image()


def clownfish(frame=0):
    w, h = 92, 46
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    c.ellipse(13, 24 + ty, 10, 12, "O")
    c.ellipse(15, 25 + ty, 6, 8, "D")
    for i in range(-2, 3):
        c.line(22, 24 + ty, 7, 24 + i * 4.5 + ty, "L" if i % 2 == 0 else "D")
    c.poly([(24, 14), (31, 4), (46, 2), (61, 5), (69, 13)], "O")
    c.poly([(32, 6), (46, 3), (60, 6), (65, 12)], "L")
    c.poly([(24, 34), (31, 42), (46, 44), (61, 41), (69, 35)], "O")
    c.poly([(32, 40), (46, 43), (60, 40), (65, 36)], "D")
    body = c.mask_ellipse(46, 24, 29, 14.5)
    c.idx[body] = c.char_to_idx["O"]
    snout = c.mask_ellipse(73, 25, 6, 6)
    c.idx[snout] = c.char_to_idx["O"]
    c.idx[(body | snout) & (c.ys >= 29)] = c.char_to_idx["D"]
    c.idx[body & (c.ys <= 14) & (c.xs >= 28) & (c.xs <= 62)] = c.char_to_idx["L"]
    c.idx[snout & (c.ys >= 28)] = c.char_to_idx["D"]
    for bx, bw in ((23, 4), (43, 6), (63, 4)):
        for y in range(h):
            shift = int(round(2.2 * math.sin((y - 24) * 0.23)))
            for xx in range(bx + shift - 2, bx + shift + bw + 2):
                if (body | snout)[y, xx]:
                    c.px(xx, y, "K" if (xx < bx + shift or xx >= bx + shift + bw) else "W")
    fy = 0 if frame == 0 else 2
    c.poly([(62, 27 + fy), (51, 33 + fy), (55, 40 + fy), (64, 35 + fy)], "L")
    c.line(62, 28 + fy, 55, 38 + fy, "D")
    eye(c, 72, 18, 3.6, 3.6, 1, "K")
    c.rect(80, 26, 82, 27, "K")
    c.line(67, 15, 67, 29, "D")
    c.apply_outline()
    return c.image()


def bluetang(frame=0):
    w, h = 96, 46
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    c.poly([(24, 24 + ty), (4, 9 + ty), (9, 24 + ty), (4, 39 + ty), (24, 24 + ty)], "Y")
    c.poly([(23, 24 + ty), (10, 14 + ty), (14, 24 + ty), (10, 34 + ty), (23, 24 + ty)], "y")
    c.line(25, 11 + ty, 25, 37 + ty, "y")
    c.poly([(32, 14), (44, 5), (64, 5), (78, 14)], "e")
    c.poly([(32, 32), (44, 41), (64, 41), (78, 32)], "e")
    c.poly([(36, 14), (46, 7), (62, 7), (74, 14)], "B")
    body = c.mask_ellipse(56, 24, 31, 16.5)
    c.idx[body] = c.char_to_idx["B"]
    c.idx[body & (c.ys >= 32)] = c.char_to_idx["N"]
    c.idx[body & (c.ys <= 14) & (c.xs <= 74)] = c.char_to_idx["b"]
    c.poly([(38, 12), (66, 14), (80, 20), (78, 26), (62, 22), (40, 20)], "K")
    c.poly([(46, 16), (66, 18), (76, 21), (72, 23), (56, 20)], "B")
    c.px(60, 16, "b"); c.px(61, 16, "b")
    eye(c, 76, 19, 3.6, 3.6, 1, "N")
    fy = 0 if frame == 0 else 2
    c.poly([(72, 27 + fy), (63, 33 + fy), (72, 37 + fy)], "Y")
    c.line(72, 28 + fy, 66, 35 + fy, "y")
    c.rect(84, 26, 86, 27, "N")
    c.px(83, 26, "K")
    c.line(70, 15, 68, 29, "e")
    c.apply_outline()
    return c.image()


def goldfish(frame=0):
    w, h = 84, 46
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    # double flowing tail
    c.ellipse(12, 22 + ty, 10, 12, "L")
    c.ellipse(10, 17 + ty, 7, 8, "O")
    c.ellipse(10, 29 + ty, 6, 7, "O")
    c.ellipse(13, 22 + ty, 5, 9, "D")
    c.line(18, 14 + ty, 4, 18 + ty, "l")
    c.line(18, 30 + ty, 4, 28 + ty, "D")
    # dorsal
    c.poly([(28, 12), (36, 5), (48, 6), (56, 13)], "O")
    c.poly([(32, 9), (42, 7), (52, 11)], "L")
    # body (egg)
    body = c.mask_ellipse(42, 24, 23, 15)
    c.idx[body] = c.char_to_idx["O"]
    c.idx[body & (c.ys >= 29)] = c.char_to_idx["D"]
    c.idx[body & (c.ys <= 15) & (c.xs <= 58)] = c.char_to_idx["L"]
    c.idx[body & (c.ys >= 26) & (c.xs >= 34)] = c.char_to_idx["y"]  # belly
    # scales
    for y in range(14, 34, 4):
        for x in range(24, 60, 5):
            if body[y, x] and (x + y) % 3 == 0:
                c.px(x, y, "y")
    # eye
    eye(c, 56, 18, 4.0, 4.0, 1, "o")
    c.rect(64, 25, 66, 26, "D")
    c.apply_outline()
    return c.image()


def koi(frame=0):
    w, h = 100, 46
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -3
    # flowing tail
    c.ellipse(12, 23 + ty, 11, 14, "W")
    c.ellipse(12, 18 + ty, 7, 8, "O")
    c.ellipse(12, 28 + ty, 7, 8, "R")
    c.ellipse(14, 23 + ty, 5, 8, "w")
    c.poly([(30, 12), (40, 6), (56, 7), (64, 13)], "W")
    c.poly([(34, 10), (44, 8), (54, 10)], "O")
    # body
    body = c.mask_ellipse(52, 23, 30, 12)
    c.idx[body] = c.char_to_idx["W"]
    c.idx[body & (c.ys >= 27)] = c.char_to_idx["w"]
    # patches
    c.idx[body & c.mask_ellipse(38, 19, 8, 6)] = c.char_to_idx["O"]
    c.idx[body & c.mask_ellipse(50, 27, 7, 5)] = c.char_to_idx["R"]
    c.idx[body & c.mask_ellipse(62, 18, 6, 5)] = c.char_to_idx["O"]
    c.idx[body & c.mask_ellipse(68, 27, 4, 3)] = c.char_to_idx["K"]
    # scales
    for y in range(15, 33, 3):
        for x in range(30, 76, 5):
            if body[y, x] and c.get(x, y) == "W":
                c.px(x, y, "w")
    eye(c, 70, 19, 3.4, 3.4, 1, "o")
    # barbels + mouth
    c.line(82, 25, 86, 29, "o")
    c.line(82, 22, 86, 20, "o")
    c.rect(80, 24, 82, 25, "D")
    c.apply_outline()
    return c.image()


def tropical(frame=0):
    w, h = 84, 44
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    c.poly([(22, 22 + ty), (5, 10 + ty), (9, 22 + ty), (5, 34 + ty), (22, 22 + ty)], "Y")
    c.poly([(22, 22 + ty), (9, 15 + ty), (12, 22 + ty), (9, 29 + ty), (22, 22 + ty)], "y")
    c.poly([(26, 12), (36, 6), (52, 7), (60, 13)], "U")
    c.poly([(26, 32), (36, 38), (52, 37), (60, 31)], "V")
    body = c.mask_ellipse(42, 22, 26, 13)
    c.idx[body] = c.char_to_idx["G"]
    c.idx[body & (c.ys >= 28)] = c.char_to_idx["h"]
    c.idx[body & (c.ys <= 13) & (c.xs <= 60)] = c.char_to_idx["g"]
    # magenta stripes
    for bx in (28, 42, 56):
        for y in range(h):
            sh = int(round(2.0 * math.sin((y - 22) * 0.3)))
            for xx in range(bx + sh - 2, bx + sh + 3):
                if body[y, xx]:
                    c.px(xx, y, "U" if xx == bx + sh else "V")
    # yellow dorsal streak
    for x in range(30, 58):
        c.px(x, 10, "Y")
    eye(c, 62, 18, 3.4, 3.4, 1, "o")
    c.rect(70, 24, 72, 25, "h")
    c.apply_outline()
    return c.image()


def exotic(frame=0):
    w, h = 88, 46
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    # large flowing fins
    c.poly([(22, 23 + ty), (2, 8 + ty), (8, 23 + ty), (2, 38 + ty), (22, 23 + ty)], "u")
    c.poly([(22, 23 + ty), (8, 14 + ty), (12, 23 + ty), (8, 32 + ty), (22, 23 + ty)], "V")
    c.poly([(30, 10), (42, 2), (58, 3), (66, 10)], "u")
    c.poly([(30, 36), (42, 44), (58, 43), (66, 36)], "V")
    c.poly([(36, 10), (46, 5), (56, 6), (62, 10)], "U")
    body = c.mask_ellipse(44, 23, 26, 13)
    c.idx[body] = c.char_to_idx["U"]
    c.idx[body & (c.ys >= 29)] = c.char_to_idx["V"]
    c.idx[body & (c.ys <= 13) & (c.xs <= 60)] = c.char_to_idx["u"]
    # cyan spots and stripe
    for (sx, sy) in ((30, 18), (38, 27), (48, 17), (54, 28), (60, 20), (34, 24), (44, 21), (52, 24)):
        c.ellipse(sx, sy, 1.5, 1.5, "T")
    for x in range(28, 62):
        c.px(x, 23, "t")
    # sparkles
    for (sx, sy) in ((36, 12), (58, 34), (66, 22)):
        c.px(sx, sy, "T")
        c.px(sx + 1, sy, "E")
    eye(c, 64, 19, 3.6, 3.6, 1, "V")
    c.rect(72, 25, 74, 26, "V")
    c.apply_outline()
    return c.image()


def angelfish(frame=0):
    w, h = 76, 82
    c = Canvas(w, h, pal())
    sway = 0 if frame == 0 else 3
    # tail
    c.poly([(24, 41), (10, 33), (14, 41), (10, 49), (24, 41)], "Q")
    c.poly([(24, 41), (14, 36), (17, 41), (14, 46), (24, 41)], "p")
    # long dorsal
    c.poly([(26, 24), (35, 3 + sway), (44, 1 + sway), (50, 14), (40, 24)], "p")
    c.poly([(29, 22), (37, 5 + sway), (43, 3 + sway), (47, 14)], "q")
    # long anal
    c.poly([(26, 58), (35, 79 - sway), (44, 81 - sway), (50, 68), (40, 58)], "p")
    c.poly([(29, 60), (37, 77 - sway), (43, 79 - sway), (47, 68)], "q")
    # tall body
    body = c.mask_ellipse(40, 41, 18, 27)
    c.idx[body] = c.char_to_idx["q"]
    c.idx[body & (c.ys >= 48)] = c.char_to_idx["p"]
    c.idx[body & (c.ys <= 30) & (c.xs <= 52)] = c.char_to_idx["E"]
    c.idx[body & (c.ys <= 30) & (c.xs <= 52)] = c.char_to_idx["W"]
    # dark vertical stripes
    for bx in (26, 38, 50):
        for y in range(h):
            sh = int(round(2.5 * math.sin((y - 41) * 0.12)))
            for xx in range(bx + sh, bx + sh + 3):
                if body[y, xx]:
                    c.px(xx, y, "Q")
    # long fin streamers
    for i in range(8):
        c.px(43 + i // 3, 1 + sway + i, "Q")
    eye(c, 49, 30, 3.4, 3.4, 1, "Q")
    c.rect(56, 38, 58, 39, "Q")
    c.apply_outline()
    return c.image()


def butterflyfish(frame=0):
    w, h = 80, 48
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    c.poly([(24, 24 + ty), (6, 12 + ty), (10, 24 + ty), (6, 36 + ty), (24, 24 + ty)], "Y")
    c.poly([(24, 24 + ty), (10, 16 + ty), (13, 24 + ty), (10, 32 + ty), (24, 24 + ty)], "y")
    c.poly([(30, 12), (40, 5), (54, 6), (62, 13)], "Y")
    c.poly([(30, 36), (40, 43), (54, 42), (62, 35)], "Y")
    body = c.mask_ellipse(44, 24, 24, 15)
    c.idx[body] = c.char_to_idx["Y"]
    c.idx[body & (c.ys >= 30)] = c.char_to_idx["y"]
    c.idx[body & (c.ys <= 14) & (c.xs <= 60)] = c.char_to_idx["l"]
    # black eye band
    for y in range(12, 38):
        c.px(56, y, "K")
        c.px(57, y, "K")
        c.px(58, y, "K")
    # eye spot near tail
    c.ellipse(30, 22, 3, 3, "K")
    c.ellipse(30, 22, 1.2, 1.2, "Y")
    # snout
    c.poly([(64, 20), (74, 24), (64, 28)], "Y")
    c.line(64, 20, 74, 24, "y")
    eye(c, 58, 19, 3.6, 3.6, 1, "K")
    c.px(75, 25, "K")
    c.apply_outline()
    return c.image()


def pufferfish(frame=0):
    w, h = 64, 58
    c = Canvas(w, h, pal())
    fy = 0 if frame == 0 else 1
    r = 22
    c.ellipse(32, 30, r, r, "l")
    c.idx[c.ys >= 36] = c.char_to_idx["y"]
    c.idx[(c.ys <= 19) & c.mask_ellipse(28, 26, 17, 15)] = c.char_to_idx["E"]
    c.idx[(c.ys <= 19) & c.mask_ellipse(28, 26, 17, 15)] = c.char_to_idx["W"]
    # spots
    for (sx, sy) in ((18, 30), (24, 40), (38, 38), (44, 29), (30, 45), (14, 24), (48, 40), (26, 22)):
        c.ellipse(sx, sy, 1.5, 1.5, "Q")
    # spikes
    for a in range(0, 360, 30):
        rad = math.radians(a)
        if 15 < a < 165:
            continue
        x0 = 32 + math.cos(rad) * r
        y0 = 30 + math.sin(rad) * r
        x1 = 32 + math.cos(rad) * (r + 3)
        y1 = 30 + math.sin(rad) * (r + 3)
        c.line(x0, y0, x1, y1, "M")
    # tail
    c.poly([(10, 30), (2, 23 + fy), (5, 30), (2, 37 - fy), (10, 30)], "Y")
    # side fins
    c.ellipse(46, 34 + fy, 7, 4, "Y")
    c.ellipse(20, 34 - fy, 6, 4, "y")
    # eyes
    eye(c, 22, 22, 4.0, 4.0, 1, "M")
    eye(c, 40, 22, 4.0, 4.0, 1, "M")
    # beak
    c.poly([(28, 34), (35, 37), (28, 40)], "M")
    c.line(28, 35, 33, 37, "n")
    c.apply_outline()
    return c.image()


def lionfish(frame=0):
    w, h = 100, 60
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    # fan tail
    c.poly([(24, 30 + ty), (4, 16 + ty), (9, 30 + ty), (4, 44 + ty), (24, 30 + ty)], "d")
    for i in range(4):
        c.line(24, 30 + ty, 6, 20 + i * 7 + ty, "R")
    # dorsal spines
    for i, x in enumerate((34, 42, 50, 58, 66)):
        c.line(x, 16, x - 4 + i * 2, 3 + (i % 2) * 2, "R")
        c.line(x, 16, x - 3 + i * 2, 4 + (i % 2) * 2, "r")
    # anal spines
    for i, x in enumerate((38, 46, 54, 62)):
        c.line(x, 44, x - 3 + i * 2, 56 - (i % 2) * 2, "d")
    # body
    body = c.mask_ellipse(48, 30, 28, 14)
    c.idx[body] = c.char_to_idx["R"]
    c.idx[body & (c.ys >= 35)] = c.char_to_idx["d"]
    c.idx[body & (c.ys <= 22) & (c.xs <= 70)] = c.char_to_idx["r"]
    # white stripes
    for bx in (32, 46, 60):
        for y in range(h):
            sh = int(round(2.0 * math.sin((y - 30) * 0.2)))
            for xx in range(bx + sh, bx + sh + 3):
                if body[y, xx]:
                    c.px(xx, y, "W")
    # big fan pectoral fin
    c.poly([(52, 30), (38, 44), (50, 52), (64, 46), (68, 34)], "r")
    for i in range(5):
        c.line(52, 32, 42 + i * 5, 48 - abs(i - 2) * 3, "R")
        c.line(52, 32, 44 + i * 5, 45 - abs(i - 2) * 2, "d")
    eye(c, 68, 26, 3.6, 3.6, 1, "d")
    c.rect(76, 32, 78, 33, "d")
    c.apply_outline()
    return c.image()


def turtle(frame=0):
    w, h = 132, 80
    c = Canvas(w, h, pal())
    lift = 0 if frame == 0 else 3
    # rear flippers
    c.poly([(28, 52), (12, 64 - lift), (28, 62), (38, 55)], "G")
    c.poly([(28, 30), (12, 18 + lift), (28, 20), (38, 27)], "G")
    # shell
    c.ellipse(58, 42, 34, 23, "h")
    c.ellipse(58, 42, 30, 20, "G")
    c.idx[c.mask_ellipse(52, 36, 24, 14)] = c.char_to_idx["g"]
    # scutes
    c.ellipse(58, 42, 12, 8, "h")
    for a in range(0, 360, 60):
        rad = math.radians(a)
        c.line(58, 42, 58 + math.cos(rad) * 29, 42 + math.sin(rad) * 19, "h")
    # head and neck
    c.poly([(86, 36), (104, 32), (112, 42), (104, 52), (86, 50)], "G")
    c.idx[c.mask_ellipse(106, 42, 7, 7)] = c.char_to_idx["g"]
    # eye
    eye(c, 109, 39, 3.0, 3.0, 1, "o")
    # mouth
    c.line(113, 45, 113, 47, "h")
    # front flippers
    c.poly([(78, 56), (92, 70 + lift), (80, 66), (70, 58)], "G")
    c.poly([(78, 28), (94, 12 - lift), (82, 16), (70, 24)], "G")
    c.idx[c.mask_ellipse(58, 44, 16, 9)] = c.char_to_idx["G"]
    c.idx[c.mask_ellipse(58, 44, 10, 5)] = c.char_to_idx["h"]
    c.apply_outline()
    return c.image()


def crab(frame=0):
    w, h = 72, 46
    c = Canvas(w, h, pal())
    up = 0 if frame == 0 else 2
    # legs
    for side in (-1, 1):
        for i in range(3):
            x0 = 36 + side * 14
            y0 = 30 + i * 4
            c.line(x0, y0, x0 + side * 12, y0 + 8 - i * 2, "d")
            c.line(x0, y0 + 1, x0 + side * 11, y0 + 9 - i * 2, "R")
    # claws
    for side in (-1, 1):
        bx = 36 + side * 22
        c.ellipse(bx, 18 - up, 7, 5, "R")
        c.poly([(bx - side * 6, 14 - up), (bx + side * 4, 10 - up), (bx + side * 5, 18 - up), (bx - side * 3, 20 - up)], "R")
        c.line(bx, 18 - up, bx + side * 2, 14 - up, "d")
    # shell
    c.ellipse(36, 28, 20, 12, "R")
    c.idx[c.ys <= 22] = c.char_to_idx["r"]
    c.idx[c.ys >= 33] = c.char_to_idx["d"]
    # eyes on stalks
    c.line(28, 22, 27, 12, "R")
    c.line(44, 22, 45, 12, "R")
    eye(c, 27, 10, 2.6, 2.6, 0, "o")
    eye(c, 45, 10, 2.6, 2.6, 0, "o")
    # mouth
    c.line(33, 33, 36, 35, "d")
    c.line(39, 33, 36, 35, "d")
    c.apply_outline()
    return c.image()


def royalgramma(frame=0):
    w, h = 76, 38
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    c.poly([(20, 19 + ty), (4, 9 + ty), (8, 19 + ty), (4, 29 + ty), (20, 19 + ty)], "Y")
    c.poly([(20, 19 + ty), (8, 13 + ty), (11, 19 + ty), (8, 25 + ty), (20, 19 + ty)], "y")
    c.poly([(24, 10), (34, 5), (46, 6), (54, 11)], "U")
    body = c.mask_ellipse(40, 19, 24, 10)
    c.idx[body] = c.char_to_idx["U"]
    c.idx[body & (c.xs >= 40)] = c.char_to_idx["Y"]
    c.idx[body & (c.xs >= 46) & (c.ys >= 22)] = c.char_to_idx["y"]
    c.idx[body & (c.ys >= 25) & (c.xs < 40)] = c.char_to_idx["V"]
    c.idx[body & (c.ys <= 12) & (c.xs < 42)] = c.char_to_idx["u"]
    # black eye stripe
    for x in range(48, 62):
        c.px(x, 16, "K"); c.px(x, 17, "K"); c.px(x, 18, "K")
    eye(c, 54, 15, 3.2, 3.2, 1, "K")
    c.px(62, 21, "K")
    c.apply_outline()
    return c.image()


def moorishidol(frame=0):
    w, h = 84, 46
    c = Canvas(w, h, pal())
    ty = 0 if frame == 0 else -2
    # tall yellow dorsal streamer
    c.poly([(36, 14), (30, 2 + ty), (34, 1 + ty), (44, 12)], "Y")
    c.poly([(38, 14), (34, 4 + ty), (36, 4 + ty), (42, 12)], "y")
    # tail
    c.poly([(24, 23 + ty), (4, 11 + ty), (9, 23 + ty), (4, 35 + ty), (24, 23 + ty)], "Y")
    c.poly([(24, 23 + ty), (10, 15 + ty), (13, 23 + ty), (10, 31 + ty), (24, 23 + ty)], "y")
    # body disc
    body = c.mask_ellipse(44, 23, 24, 14)
    c.idx[body] = c.char_to_idx["W"]
    c.idx[body & (c.ys >= 29)] = c.char_to_idx["w"]
    c.idx[body & (c.ys <= 14) & (c.xs <= 60)] = c.char_to_idx["E"]
    c.idx[body & (c.ys <= 14) & (c.xs <= 60)] = c.char_to_idx["W"]
    # two black bands
    for bx in (34, 50):
        for y in range(h):
            sh = int(round(2.0 * math.sin((y - 23) * 0.25)))
            for xx in range(bx + sh, bx + sh + 4):
                if body[y, xx]:
                    c.px(xx, y, "K")
    # yellow snout
    c.poly([(64, 18), (76, 23), (64, 28)], "Y")
    c.line(64, 18, 76, 23, "y")
    eye(c, 58, 20, 3.4, 3.4, 1, "K")
    c.px(77, 24, "K")
    c.apply_outline()
    return c.image()


FISH = {
    "smallreef": smallreef, "clownfish": clownfish, "bluetang": bluetang,
    "goldfish": goldfish, "koi": koi, "tropical": tropical, "exotic": exotic,
    "angelfish": angelfish, "butterflyfish": butterflyfish, "pufferfish": pufferfish,
    "lionfish": lionfish, "turtle": turtle, "crab": crab,
    "royalgramma": royalgramma, "moorishidol": moorishidol,
}

# ================================================================= props
def coral_branching():
    w, h = 112, 112
    c = Canvas(w, h, pal())
    def branch(x, y, ang, length, width, depth):
        x0, y0 = x, y
        x1 = x + int(round(math.cos(ang) * length))
        y1 = y + int(round(math.sin(ang) * length))
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            xx = int(round(x0 + (x1 - x0) * t))
            yy = int(round(y0 + (y1 - y0) * t))
            ww = max(1, int(round(width * (1 - 0.55 * t))))
            for ox in range(-ww, ww + 1):
                c.px(xx + ox, yy, "p" if t < 0.7 else "q")
            for ox in range(-ww, 1):
                c.px(xx + ox, yy + 1, "Q")
            if depth > 0 and (xx * 7 + yy * 13) % 19 == 0:
                c.px(xx + ww + 2, yy, "q")
        if depth <= 0:
            c.ellipse(x1, y1, 4, 4, "q")
            c.px(x1, y1, "l")
            return
        branch(x1, y1, ang - 0.55, length * 0.7, max(2, width - 1), depth - 1)
        branch(x1, y1, ang + 0.5, length * 0.66, max(2, width - 1), depth - 1)
        if depth >= 2:
            branch(x1, y1, ang + 0.05, length * 0.8, max(2, width - 1), depth - 1)
    c.ellipse(56, 106, 22, 7, "Q")
    c.ellipse(56, 104, 18, 5, "p")
    c.rect(53, 88, 59, 103, "p")
    c.rect(53, 88, 55, 103, "q")
    branch(56, 90, -1.45, 26, 5, 2)
    branch(60, 96, -1.95, 20, 4, 2)
    branch(48, 98, -1.05, 20, 4, 1)
    branch(40, 102, -0.85, 16, 3, 1)
    branch(68, 101, -1.25, 16, 3, 1)
    c.apply_outline()
    return c.image()


def coral_brain():
    w, h = 96, 64
    c = Canvas(w, h, pal())
    c.ellipse(48, 44, 40, 20, "D")
    c.ellipse(48, 40, 38, 20, "O")
    c.idx[c.mask_ellipse(42, 32, 28, 12)] = c.char_to_idx["L"]
    c.idx[c.ys >= 50] = c.char_to_idx["Q"]
    # maze grooves
    for r in range(6, 32, 5):
        pts = []
        for i in range(0, 360, 15):
            a = math.radians(i)
            rr = r + 2 * math.sin(a * 3)
            pts.append((48 + math.cos(a) * rr, 42 + math.sin(a) * rr * 0.55))
        for i in range(len(pts)):
            c.line(pts[i][0], pts[i][1], pts[(i + 1) % len(pts)][0], pts[(i + 1) % len(pts)][1], "Q")
    c.ellipse(48, 42, 24, 12, None) if False else None
    c.apply_outline()
    return c.image()


def coral_seafan():
    w, h = 112, 112
    c = Canvas(w, h, pal())
    c.ellipse(56, 106, 20, 6, "V")
    c.ellipse(56, 104, 15, 4, "U")
    # fan skeleton
    def fan(x0, y0, ang, length, depth):
        x1 = x0 + int(round(math.cos(ang) * length))
        y1 = y0 + int(round(math.sin(ang) * length))
        c.line(x0, y0, x1, y1, "U" if depth % 2 == 0 else "V")
        c.line(x0, y0 + 1, x1, y1 + 1, "u")
        if depth > 0:
            fan(x1, y1, ang - 0.32, length * 0.66, depth - 1)
            fan(x1, y1, ang + 0.32, length * 0.66, depth - 1)
        else:
            c.ellipse(x1, y1, 2, 2, "u")
    fan(56, 98, -math.pi / 2, 30, 3)
    fan(44, 101, -math.pi / 2 - 0.45, 25, 2)
    fan(68, 101, -math.pi / 2 + 0.45, 25, 2)
    # cross veins
    for yy in (78, 62, 48, 36):
        span = int(38 * (1 - (yy - 30) / 80))
        for xx in range(56 - span, 56 + span, 3):
            if c.get(xx, yy) is not None:
                c.px(xx, yy, "u")
    c.apply_outline()
    return c.image()


def anemone():
    w, h = 96, 80
    c = Canvas(w, h, pal())
    c.ellipse(48, 68, 30, 9, "Q")
    c.idx[c.ys >= 72] = c.char_to_idx["p"]
    for i in range(12):
        a = math.radians(-90 + (i - 5.5) * 13)
        x0 = 48 + math.cos(a) * 8
        y0 = 66
        segs = 8
        cx, cy = x0, y0
        for s in range(segs):
            nx = x0 + math.cos(a) * s * 6 + math.sin(s * 1.2 + i) * 4
            ny = y0 + math.sin(a) * s * 5.5
            c.line(cx, cy, nx, ny, "Q" if s < 4 else "p")
            c.line(cx, cy + 1, nx, ny + 2, "q")
            cx, cy = nx, ny
        c.ellipse(cx, cy, 2.5, 2.5, "q")
        c.px(cx, cy, "W")
    c.apply_outline()
    return c.image()


def rock():
    w, h = 96, 60
    c = Canvas(w, h, pal())
    c.poly([(8, 50), (4, 34), (14, 22), (32, 14), (56, 12), (76, 18), (90, 30), (92, 46), (80, 56), (20, 56)], "X")
    c.poly([(10, 32), (16, 22), (34, 15), (56, 13), (74, 19), (84, 28), (72, 24), (56, 22), (32, 24)], "x")
    c.poly([(14, 50), (20, 56), (80, 56), (90, 46), (78, 50), (58, 54), (36, 52)], "z")
    c.idx[c.ys >= 55] = c.char_to_idx["Z"]
    c.line(36, 24, 42, 34, "z"); c.line(42, 34, 38, 44, "z")
    c.line(60, 20, 56, 30, "z"); c.line(56, 30, 62, 38, "z"); c.line(62, 38, 58, 48, "z")
    c.px(44, 32, "Z")
    c.ellipse(24, 22, 8, 4, "H")
    c.ellipse(22, 20, 5, 2.5, "G")
    c.ellipse(72, 44, 7, 3, "H")
    c.ellipse(71, 42, 4, 2, "G")
    c.apply_outline()
    return c.image()


def seaweed():
    w, h = 48, 112
    c = Canvas(w, h, pal())
    for bx, amp, ph, col in ((12, 5, 0.0, "G"), (24, 7, 1.7, "g"), (36, 4, 3.1, "G")):
        x = bx
        for y in range(106, 16, -3):
            t = (106 - y) / 90
            x = bx + math.sin(t * 6 + ph) * amp
            c.px(x, y, col)
            c.px(x - 1, y, "h")
            c.px(x + 1, y, "g")
            if (y // 3) % 4 == 0:
                c.ellipse(x + 4, y, 3, 1.5, col)
                c.px(x + 4, y, "g")
    c.ellipse(24, 107, 18, 4, "h")
    c.apply_outline()
    return c.image()


def kelp():
    w, h = 56, 144
    c = Canvas(w, h, pal())
    x = 28
    for y in range(136, 10, -2):
        t = (136 - y) / 126
        x = 28 + math.sin(t * 7) * 8
        c.px(x, y, "G")
        c.px(x - 1, y, "h")
        c.px(x + 1, y, "g")
        c.px(x, y + 1, "G")
        if y % 12 == 0:
            side = 1 if (y // 12) % 2 == 0 else -1
            for i in range(8):
                c.px(x + side * i, y - i // 2, "G" if i < 6 else "g")
                c.px(x + side * i, y - i // 2 + 1, "h")
    c.ellipse(28, 138, 16, 4, "h")
    c.apply_outline()
    return c.image()


def shell():
    w, h = 48, 36
    c = Canvas(w, h, pal())
    c.ellipse(24, 32, 18, 5, "Q")
    c.poly([(6, 32), (24, 4), (42, 32)], "q")
    c.poly([(10, 31), (24, 8), (38, 31)], "p")
    for i in range(-3, 4):
        c.line(24, 8, 24 + i * 5, 31, "Q")
    c.line(24, 8, 24, 31, "W")
    c.ellipse(24, 32, 16, 3, "Q")
    c.apply_outline()
    return c.image()


def shipwreck():
    w, h = 192, 112
    c = Canvas(w, h, pal())
    # hull
    c.poly([(20, 72), (34, 96), (150, 98), (174, 74), (150, 84), (50, 82)], "M")
    c.idx[c.mask_ellipse(96, 84, 60, 16)] = c.char_to_idx["M"]
    c.poly([(34, 96), (150, 98), (146, 104), (44, 102)], "n")
    # planks
    for y in (78, 85, 92):
        c.line(36, y, 154, y, "n")
    # deck / cabin
    c.poly([(54, 72), (68, 44), (130, 44), (144, 72)], "M")
    c.rect(62, 50, 136, 70, "M")
    c.rect(62, 50, 136, 54, "m")
    c.idx[c.mask_ellipse(96, 60, 30, 9)] = c.char_to_idx["n"]
    # windows
    for x in (74, 96, 118):
        c.rect(x, 58, x + 6, 64, "S")
        c.rect(x + 1, 59, x + 5, 63, "N")
    # broken mast
    c.line(110, 44, 118, 2, "M")
    c.line(111, 44, 119, 2, "m")
    c.line(118, 2, 142, 20, "M")
    c.poly([(120, 22), (142, 26), (136, 48), (116, 44)], "w")
    # holes
    c.ellipse(54, 86, 7, 5, "n")
    c.ellipse(54, 86, 3, 2, "N")
    c.ellipse(140, 88, 5, 4, "n")
    # seaweed on wreck
    c.line(30, 96, 26, 108, "H")
    c.line(32, 96, 34, 110, "G")
    c.line(160, 94, 166, 108, "H")
    c.apply_outline()
    return c.image()


def treasure():
    w, h = 80, 64
    c = Canvas(w, h, pal())
    # coins
    for (x, y) in ((18, 30), (26, 26), (36, 24), (46, 26), (56, 30), (32, 32), (48, 33)):
        c.ellipse(x, y, 5, 3, "y")
        c.ellipse(x, y - 1, 4, 2, "Y")
        c.px(x - 1, y - 2, "l")
    # chest body
    c.rect(10, 36, 70, 58, "M")
    c.rect(10, 36, 70, 40, "m")
    c.rect(10, 54, 70, 58, "n")
    for x in (14, 32, 50, 66):
        c.line(x, 40, x, 58, "n")
        c.line(x + 1, 40, x + 1, 58, "m")
    # metal bands
    c.rect(10, 44, 70, 48, "y")
    c.rect(10, 45, 70, 47, "Y")
    for x in (14, 66):
        c.rect(x, 36, x + 5, 58, "y")
        c.rect(x + 1, 37, x + 4, 57, "Y")
    # lid
    c.rect(8, 22, 72, 36, "M")
    c.rect(8, 22, 72, 26, "m")
    c.rect(8, 34, 72, 36, "n")
    c.rect(8, 27, 72, 30, "y")
    # lock
    c.rect(36, 38, 44, 50, "y")
    c.rect(38, 40, 42, 48, "Y")
    c.rect(39, 43, 41, 46, "n")
    # highlights
    c.px(12, 23, "x")
    c.line(12, 24, 30, 24, "m")
    c.apply_outline()
    return c.image()


PROPS = {
    "coral_branching": coral_branching, "coral_brain": coral_brain,
    "coral_seafan": coral_seafan, "anemone": anemone, "rock": rock,
    "seaweed": seaweed, "kelp": kelp, "shell": shell,
    "shipwreck": shipwreck, "treasure": treasure,
}


def save_all():
    for name, fn in FISH.items():
        for i in range(2):
            img = fn(i)
            img.save(os.path.join(OUT, f"{name}_{i}.png"))
    for name, fn in PROPS.items():
        fn().save(os.path.join(OUT, f"{name}.png"))
    print("written to", OUT)


if __name__ == "__main__":
    save_all()
    # contact sheet, 4x nearest on checker, grouped
    from PIL import ImageDraw, ImageFont
    names = list(FISH)
    cell_w, cell_h = 4 * 140, 4 * 96
    cols = 4
    rows = math.ceil(len(names) / cols)
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (16, 18, 26, 255))
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 14)
    except Exception:
        font = ImageFont.load_default()
    for idx, name in enumerate(names):
        r, col = divmod(idx, cols)
        f0 = Image.open(os.path.join(OUT, f"{name}_0.png"))
        f1 = Image.open(os.path.join(OUT, f"{name}_1.png"))
        pair = Image.new("RGBA", (f0.width + f1.width + 6, max(f0.height, f1.height)), (0, 0, 0, 0))
        pair.alpha_composite(f0, (0, 0)); pair.alpha_composite(f1, (f0.width + 6, 0))
        bg = checker(pair, 3)
        x = col * cell_w + (cell_w - bg.width) // 2
        y = r * cell_h + (cell_h - bg.height) // 2 + 6
        sheet.alpha_composite(bg, (max(0, x), max(0, y)))
        d = ImageDraw.Draw(sheet)
        d.text((col * cell_w + 8, r * cell_h + 6), name, font=font, fill=(255, 255, 255, 220))
    sheet.save(os.path.join(OUT, "fish_contact.png"))
    print("saved fish_contact", sheet.size)
