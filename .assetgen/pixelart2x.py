"""2x-resolution prototypes: more detail, drawn at 1:1 screen pixels in game."""
import os
import numpy as np
from PIL import Image
from pixelart_proto2 import Canvas, MASTER, checker, preview, OUT

S = 2


def eye(c, cx, cy, rx=4.2, ry=4.2, look=1, ring="o"):
    # dark ring, white sclera, pupil, highlight
    c.ellipse(cx, cy, rx, ry, ring)
    c.ellipse(cx, cy, rx - 0.9, ry - 0.9, "E")
    c.ellipse(cx + look, cy, 1.8, 1.9, "P")
    c.px(cx - 1, cy - 2, "E")


def clownfish2(frame=0):
    w, h = 92, 46
    pal = {"o": MASTER["outline"], "O": MASTER["orange"], "L": MASTER["orange_lt"],
           "D": MASTER["orange_dk"], "W": MASTER["white"], "w": MASTER["white_sh"],
           "K": MASTER["black"], "E": MASTER["eye"], "P": MASTER["pupil"]}
    c = Canvas(w, h, pal)
    ty = 0 if frame == 0 else -2
    # tail fan
    c.ellipse(13, 24 + ty, 10, 12, "O")
    c.ellipse(15, 25 + ty, 6, 8, "D")
    for i in range(-2, 3):
        c.line(22, 24 + ty, 7, 24 + i * 4.5 + ty, "L" if i % 2 == 0 else "D")
    # dorsal ridge
    c.poly([(24, 14), (31, 4), (46, 2), (61, 5), (69, 13)], "O")
    c.poly([(32, 6), (46, 3), (60, 6), (65, 12)], "L")
    # anal ridge
    c.poly([(24, 34), (31, 42), (46, 44), (61, 41), (69, 35)], "O")
    c.poly([(32, 40), (46, 43), (60, 40), (65, 36)], "D")
    # body
    body = c.mask_ellipse(46, 24, 29, 14.5)
    c.idx[body] = c.char_to_idx["O"]
    snout = c.mask_ellipse(73, 25, 6, 6)
    c.idx[snout] = c.char_to_idx["O"]
    # shading
    c.idx[(body | snout) & (c.ys >= 29)] = c.char_to_idx["D"]
    c.idx[body & (c.ys <= 14) & (c.xs >= 28) & (c.xs <= 62)] = c.char_to_idx["L"]
    c.idx[snout & (c.ys >= 28)] = c.char_to_idx["D"]
    # white bands with black edging
    for bx, bw in ((23, 4), (43, 6), (63, 4)):
        for y in range(h):
            shift = int(round(2.2 * np.sin((y - 24) * 0.23)))
            for xx in range(bx + shift - 2, bx + shift + bw + 2):
                if (body | snout)[y, xx]:
                    if xx < bx + shift or xx >= bx + shift + bw:
                        ch = "K"
                    else:
                        ch = "W"
                    c.px(xx, y, ch)
    # pectoral fin
    fy = 0 if frame == 0 else 2
    c.poly([(62, 27 + fy), (51, 33 + fy), (55, 40 + fy), (64, 35 + fy)], "O")
    c.line(62, 28 + fy, 55, 38 + fy, "D")
    c.px(56, 34 + fy, "L")
    c.px(57, 35 + fy, "L")
    # eye
    eye(c, 72, 18, 4.4, 4.4, 1, "K")
    # mouth + gill
    c.rect(80, 26, 82, 27, "K")
    c.line(67, 15, 67, 29, "D")
    c.apply_outline()
    return c.image()


def bluetang2(frame=0):
    w, h = 96, 46
    pal = {"o": MASTER["outline"], "B": MASTER["blue"], "L": MASTER["blue_lt"],
           "D": MASTER["blue_dk"], "N": MASTER["blue_deep"], "Y": MASTER["yellow"],
           "y": MASTER["yellow_dk"], "K": MASTER["black"], "E": MASTER["eye"], "P": MASTER["pupil"]}
    c = Canvas(w, h, pal)
    ty = 0 if frame == 0 else -2
    # yellow tail
    c.poly([(24, 24 + ty), (4, 9 + ty), (9, 24 + ty), (4, 39 + ty), (24, 24 + ty)], "Y")
    c.poly([(23, 24 + ty), (10, 14 + ty), (14, 24 + ty), (10, 34 + ty), (23, 24 + ty)], "y")
    c.line(25, 11 + ty, 25, 37 + ty, "y")
    # dorsal / anal fins
    c.poly([(32, 14), (44, 5), (64, 5), (78, 14)], "D")
    c.poly([(32, 32), (44, 41), (64, 41), (78, 32)], "D")
    c.poly([(36, 14), (46, 7), (62, 7), (74, 14)], "B")
    # body disc
    body = c.mask_ellipse(56, 24, 31, 16.5)
    c.idx[body] = c.char_to_idx["B"]
    c.idx[body & (c.ys >= 32)] = c.char_to_idx["N"]
    c.idx[body & (c.ys <= 14) & (c.xs <= 74)] = c.char_to_idx["L"]
    # black palette marking with blue inner stripe
    c.poly([(38, 12), (66, 14), (80, 20), (78, 26), (62, 22), (40, 20)], "K")
    c.poly([(46, 16), (66, 18), (76, 21), (72, 23), (56, 20)], "B")
    c.px(60, 16, "L")
    c.px(61, 16, "L")
    # eye
    eye(c, 76, 19, 4.4, 4.4, 1, "N")
    # pectoral
    fy = 0 if frame == 0 else 2
    c.poly([(72, 27 + fy), (63, 33 + fy), (72, 37 + fy)], "Y")
    c.line(72, 28 + fy, 66, 35 + fy, "y")
    # mouth
    c.rect(84, 26, 86, 27, "N")
    c.px(83, 26, "K")
    c.line(70, 15, 68, 29, "D")
    c.apply_outline()
    return c.image()


if __name__ == "__main__":
    preview([clownfish2(0), clownfish2(1)], "clownfish_2x", scale=4)
    preview([bluetang2(0), bluetang2(1)], "bluetang_2x", scale=4)
    clownfish2(0).save(os.path.join(OUT, "clownfish_2x_0.png"))
    bluetang2(0).save(os.path.join(OUT, "bluetang_2x_0.png"))
