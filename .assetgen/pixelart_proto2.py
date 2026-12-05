"""Prototype 2: refined fish silhouettes + props."""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), "preview")
os.makedirs(OUT, exist_ok=True)

MASTER = {
    "outline": "#10141c", "black": "#241a1a", "white": "#fff8ee", "white_sh": "#d8d0c0",
    "cream": "#ffe8c9", "orange": "#ff7a2f", "orange_lt": "#ffb066", "orange_dk": "#c94a1a",
    "yellow": "#ffd23f", "yellow_lt": "#ffeb8a", "yellow_dk": "#d99a1e",
    "blue": "#3aa7f0", "blue_lt": "#8fd4ff", "blue_dk": "#1668b3", "blue_deep": "#0b3f73",
    "cyan": "#5fe0d0", "cyan_dk": "#26a79c",
    "green": "#4fc457", "green_lt": "#9be38a", "green_dk": "#2b7d38", "green_deep": "#174d26",
    "pink": "#ff89b0", "pink_lt": "#ffc2d4", "pink_dk": "#c94a78",
    "purple": "#a06be0", "purple_lt": "#d3b0ff", "purple_dk": "#663aa0",
    "red": "#e8483f", "red_lt": "#ff8a78", "red_dk": "#a32422",
    "brown": "#b9783c", "brown_lt": "#e0a867", "brown_dk": "#7a4a20",
    "sand": "#e8c37a", "sand_lt": "#fff0b8",
    "gray": "#8a9bb0", "gray_lt": "#c3d0de", "gray_dk": "#55677e", "gray_deep": "#334154",
    "eye": "#ffffff", "pupil": "#101018",
}


class Canvas:
    def __init__(self, w, h, palette):
        self.w, self.h = w, h
        self.palette = palette
        self.chars = list(palette.keys())
        self.char_to_idx = {c: i for i, c in enumerate(self.chars)}
        self.idx_to_char = {i: c for i, c in enumerate(self.chars)}
        self.idx = np.full((h, w), -1, dtype=np.int16)
        self.ys, self.xs = np.mgrid[0:h, 0:w]

    def px(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h and c in self.char_to_idx:
            self.idx[y, x] = self.char_to_idx[c]

    def get(self, x, y):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            i = int(self.idx[y, x])
            return self.idx_to_char.get(i)
        return None

    def rect(self, x0, y0, x1, y1, c):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.px(x, y, c)

    def mask_ellipse(self, cx, cy, rx, ry, p=2.0):
        return (np.abs((self.xs - cx) / max(rx, .01)) ** p + np.abs((self.ys - cy) / max(ry, .01)) ** p) <= 1.0

    def ellipse(self, cx, cy, rx, ry, c, p=2.0):
        self.idx[self.mask_ellipse(cx, cy, rx, ry, p)] = self.char_to_idx[c]

    def poly_mask(self, pts):
        inside = np.zeros((self.h, self.w), dtype=bool)
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            cond = ((y0 > self.ys) != (y1 > self.ys))
            xint = (x1 - x0) * (self.ys - y0) / (y1 - y0 + 1e-12) + x0
            inside ^= cond & (self.xs < xint)
        return inside

    def poly(self, pts, c):
        self.idx[self.poly_mask(pts)] = self.char_to_idx[c]

    def fill(self, mask, c):
        self.idx[mask] = self.char_to_idx[c]

    def line(self, x0, y0, x1, y1, c):
        x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def apply_outline(self, c="o"):
        vis = self.idx >= 0
        pad = np.pad(vis, 1, constant_values=False)
        ring = (~vis) & (pad[0:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, 0:-2] | pad[1:-1, 2:])
        self.idx[ring] = self.char_to_idx[c]

    def image(self):
        rgba = np.zeros((self.h, self.w, 4), dtype=np.uint8)
        for i, ch in enumerate(self.chars):
            h = self.palette[ch]
            rgba[self.idx == i] = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
        return Image.fromarray(rgba, "RGBA")


def checker(img, scale=6):
    w, h = img.size
    bg = Image.new("RGBA", (w * scale, h * scale), (24, 28, 38, 255))
    px = bg.load()
    for y in range(bg.height):
        for x in range(bg.width):
            if (x // 8 + y // 8) % 2 == 0:
                px[x, y] = (34, 40, 54, 255)
    big = img.resize((w * scale, h * scale), Image.NEAREST)
    bg.alpha_composite(big)
    return bg


def preview(images, name, scale=6, gap=8):
    imgs = [checker(i, scale) for i in images]
    W = sum(i.width for i in imgs) + gap * (len(imgs) - 1)
    H = max(i.height for i in imgs)
    sheet = Image.new("RGBA", (W, H), (16, 18, 26, 255))
    x = 0
    for im in imgs:
        sheet.alpha_composite(im, (x, 0))
        x += im.width + gap
    sheet.save(os.path.join(OUT, name + ".png"))
    print("saved", name, sheet.size)


# ---------------------------------------------------------------- clownfish
def clownfish(frame=0):
    w, h = 46, 22
    pal = {"o": MASTER["outline"], "O": MASTER["orange"], "L": MASTER["orange_lt"],
           "D": MASTER["orange_dk"], "W": MASTER["white"], "w": MASTER["white_sh"],
           "K": MASTER["black"], "Y": MASTER["yellow"], "E": MASTER["eye"], "P": MASTER["pupil"]}
    c = Canvas(w, h, pal)
    ty = 0 if frame == 0 else -1
    # rounded tail fan
    c.ellipse(7 + (1 if frame else 0), 11 + ty, 5.5, 7.0, "O")
    c.ellipse(8, 11 + ty, 3.0, 5.0, "D")
    c.ellipse(9, 11 + ty, 1.5, 2.8, "O")
    # dorsal ridge
    c.poly([(14, 8), (17, 4), (23, 2), (30, 3), (34, 7)], "O")
    c.poly([(17, 5), (23, 3), (30, 4), (33, 7)], "L")
    # anal ridge
    c.poly([(14, 14), (17, 18), (23, 20), (30, 19), (34, 15)], "O")
    c.poly([(18, 17), (23, 19), (29, 18), (32, 16)], "D")
    # body
    body = c.mask_ellipse(23, 11, 14.5, 8.3)
    c.idx[body] = c.char_to_idx["O"]
    # snout bump
    c.idx[c.mask_ellipse(36.5, 11.5, 3.0, 3.2)] = c.char_to_idx["O"]
    # shading
    c.idx[body & (c.ys >= 14) & (c.xs <= 34)] = c.char_to_idx["D"]
    c.idx[body & (c.ys <= 7) & (c.xs >= 15) & (c.xs <= 32)] = c.char_to_idx["L"]
    c.idx[c.mask_ellipse(36.5, 13, 2.2, 1.6)] = c.char_to_idx["D"]
    # three white bands, 1 px black edging
    for bx, bw in ((12, 2), (22, 3), (32, 2)):
        for y in range(h):
            shift = int(round(1.2 * np.sin((y - 11) * 0.25)))
            for xx in range(bx + shift - 1, bx + shift + bw + 1):
                if body[y, xx] or c.mask_ellipse(36.5, 11.5, 3.0, 3.2)[y, xx]:
                    if xx == bx + shift - 1 or xx == bx + shift + bw:
                        ch = "K"
                    else:
                        ch = "W"
                    c.px(xx, y, ch)
    # pectoral fin
    fy = 0 if frame == 0 else 1
    c.poly([(31, 12 + fy), (26, 15 + fy), (28, 18 + fy), (32, 16 + fy)], "O")
    c.line(31, 13 + fy, 28, 17 + fy, "D")
    c.px(27, 16 + fy, "L")
    # eye
    c.rect(35, 7, 37, 9, "E")
    c.rect(36, 8, 37, 9, "P")
    c.px(35, 7, "E")
    # mouth
    c.px(40, 12, "K")
    c.px(38, 12, "K")
    # gill hint
    c.line(33, 6, 33, 12, "D")
    c.apply_outline()
    return c.image()


# ---------------------------------------------------------------- blue tang
def bluetang(frame=0):
    w, h = 48, 22
    pal = {"o": MASTER["outline"], "B": MASTER["blue"], "L": MASTER["blue_lt"],
           "D": MASTER["blue_dk"], "N": MASTER["blue_deep"], "Y": MASTER["yellow"],
           "y": MASTER["yellow_dk"], "K": MASTER["black"], "E": MASTER["eye"], "P": MASTER["pupil"]}
    c = Canvas(w, h, pal)
    ty = 0 if frame == 0 else -1
    # yellow tail
    c.poly([(12, 11 + ty), (2, 4 + ty), (5, 11 + ty), (2, 18 + ty), (12, 11 + ty)], "Y")
    c.poly([(11, 11 + ty), (5, 7 + ty), (7, 11 + ty), (5, 15 + ty), (11, 11 + ty)], "y")
    # dorsal / anal
    c.poly([(16, 6), (22, 2), (32, 2), (39, 6)], "D")
    c.poly([(17, 15), (22, 19), (32, 19), (39, 15)], "D")
    # body disc
    body = c.mask_ellipse(28, 11, 15.5, 9.2)
    c.idx[body] = c.char_to_idx["B"]
    c.idx[body & (c.ys >= 15)] = c.char_to_idx["N"]
    c.idx[body & (c.ys <= 6) & (c.xs <= 37)] = c.char_to_idx["L"]
    # black palette marking
    c.poly([(19, 5), (33, 6), (40, 9), (39, 12), (31, 10), (20, 9)], "K")
    c.poly([(23, 7), (33, 8), (38, 9), (36, 10), (28, 9)], "B")
    c.px(30, 7, "L")
    # eye
    c.rect(37, 8, 39, 10, "E")
    c.rect(38, 9, 39, 10, "P")
    c.px(37, 8, "E")
    # pectoral
    fy = 0 if frame == 0 else 1
    c.poly([(36, 12 + fy), (32, 15 + fy), (36, 17 + fy)], "Y")
    c.line(36, 13 + fy, 34, 16 + fy, "y")
    # mouth
    c.px(43, 12, "N")
    c.px(42, 12, "K")
    # gill
    c.line(36, 7, 36, 13, "D")
    c.apply_outline()
    return c.image()


# ---------------------------------------------------------------- branching coral
def coral_branching():
    w, h = 56, 56
    pal = {"o": MASTER["outline"], "P": MASTER["pink"], "L": MASTER["pink_lt"],
           "D": MASTER["pink_dk"], "O": MASTER["orange"], "Y": MASTER["yellow_lt"]}
    c = Canvas(w, h, pal)

    def branch(x, y, ang, length, width, depth):
        x0, y0 = x, y
        x1 = x + int(round(np.cos(ang) * length))
        y1 = y + int(round(np.sin(ang) * length))
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            xx = int(round(x0 + (x1 - x0) * t))
            yy = int(round(y0 + (y1 - y0) * t))
            ww = max(1, int(round(width * (1 - 0.55 * t))))
            for ox in range(-ww, ww + 1):
                c.px(xx + ox, yy, "P" if t < 0.75 else "L")
            for ox in range(-ww, 0):
                c.px(xx + ox, yy + 1, "D")
            if depth > 0 and (xx * 7 + yy * 13) % 17 == 0:
                c.px(xx + ww + 1, yy, "L")
        if depth <= 0:
            c.ellipse(x1, y1, 2.2, 2.2, "L")
            c.px(x1, y1, "Y")
            return
        branch(x1, y1, ang - 0.55, length * 0.72, max(1, width - 1), depth - 1)
        branch(x1, y1, ang + 0.5, length * 0.68, max(1, width - 1), depth - 1)
        if depth >= 2:
            branch(x1, y1, ang + 0.05, length * 0.8, max(1, width - 1), depth - 1)

    # base rock mound
    c.ellipse(28, 53, 11, 3.5, "D")
    c.ellipse(28, 52, 9, 2.5, "P")
    c.ellipse(28, 51, 6, 2, "L")
    # asymmetric branching fan
    c.rect(27, 44, 29, 51, "P")
    c.rect(27, 44, 27, 51, "L")
    branch(27, 45, -1.45, 13, 2, 2)
    branch(29, 48, -1.95, 10, 2, 2)
    branch(24, 49, -1.05, 10, 2, 1)
    branch(20, 51, -0.85, 8, 1, 1)
    branch(33, 50, -1.25, 8, 1, 1)
    c.apply_outline()
    return c.image()


# ---------------------------------------------------------------- rock
def rock():
    w, h = 48, 30
    pal = {"o": MASTER["outline"], "G": MASTER["gray"], "L": MASTER["gray_lt"],
           "D": MASTER["gray_dk"], "N": MASTER["gray_deep"], "M": MASTER["green_dk"],
           "m": MASTER["green"]}
    c = Canvas(w, h, pal)
    c.poly([(4, 25), (2, 17), (7, 11), (16, 7), (28, 6), (38, 9), (45, 15), (46, 23), (40, 28), (10, 28)], "G")
    # top light
    c.poly([(5, 16), (8, 11), (17, 7), (28, 6), (37, 9), (42, 14), (36, 12), (28, 11), (16, 12)], "L")
    # bottom shade
    c.poly([(7, 25), (10, 28), (40, 28), (45, 23), (39, 25), (29, 27), (18, 26)], "D")
    c.idx[(c.ys >= 27)] = c.char_to_idx["N"]
    # cracks
    c.line(18, 12, 21, 17, "D")
    c.line(21, 17, 19, 22, "D")
    c.line(30, 10, 28, 15, "D")
    c.line(28, 15, 31, 19, "D")
    c.line(31, 19, 29, 24, "D")
    c.px(22, 16, "N")
    # moss
    c.ellipse(12, 11, 4, 2, "M")
    c.ellipse(11, 10, 2.5, 1.2, "m")
    c.ellipse(36, 22, 3.5, 1.5, "M")
    c.ellipse(35, 21, 2, 1, "m")
    c.apply_outline()
    return c.image()


if __name__ == "__main__":
    preview([clownfish(0), clownfish(1)], "clownfish_v2", scale=8)
    preview([bluetang(0), bluetang(1)], "bluetang_v2", scale=8)
    preview([coral_branching()], "coral_v2", scale=8)
    preview([rock()], "rock_v2", scale=8)
    clownfish(0).save(os.path.join(OUT, "clownfish_v2_0.png"))
    bluetang(0).save(os.path.join(OUT, "bluetang_v2_0.png"))
    coral_branching().save(os.path.join(OUT, "coral_v2.png"))
    rock().save(os.path.join(OUT, "rock_v2.png"))
