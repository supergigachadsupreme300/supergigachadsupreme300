"""True pixel-art canvas + first prototypes for the aquarium refresh."""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), "preview")
os.makedirs(OUT, exist_ok=True)

# Shared master palette (hex). Every sprite uses a subset of these.
MASTER = {
    "outline": "#10141c",
    "black": "#241a1a",
    "white": "#fff8ee",
    "white_sh": "#d8d0c0",
    "cream": "#ffe8c9",
    "orange": "#ff7a2f",
    "orange_lt": "#ffb066",
    "orange_dk": "#c94a1a",
    "yellow": "#ffd23f",
    "yellow_lt": "#ffeb8a",
    "yellow_dk": "#d99a1e",
    "blue": "#3aa7f0",
    "blue_lt": "#8fd4ff",
    "blue_dk": "#1668b3",
    "blue_deep": "#0b3f73",
    "cyan": "#5fe0d0",
    "cyan_dk": "#26a79c",
    "green": "#4fc457",
    "green_lt": "#9be38a",
    "green_dk": "#2b7d38",
    "green_deep": "#174d26",
    "pink": "#ff89b0",
    "pink_lt": "#ffc2d4",
    "pink_dk": "#c94a78",
    "purple": "#a06be0",
    "purple_lt": "#d3b0ff",
    "purple_dk": "#663aa0",
    "red": "#e8483f",
    "red_lt": "#ff8a78",
    "red_dk": "#a32422",
    "brown": "#b9783c",
    "brown_lt": "#e0a867",
    "brown_dk": "#7a4a20",
    "sand": "#e8c37a",
    "sand_lt": "#fff0b8",
    "gray": "#8a9bb0",
    "gray_lt": "#c3d0de",
    "gray_dk": "#55677e",
    "gray_deep": "#334154",
    "eye": "#ffffff",
    "pupil": "#101018",
}


class Canvas:
    def __init__(self, w, h, palette):
        self.w, self.h = w, h
        self.palette = palette
        self.chars = list(palette.keys())
        self.char_to_idx = {c: i for i, c in enumerate(self.chars)}
        self.idx_to_char = {i: c for i, c in enumerate(self.chars)}
        self.idx = np.full((h, w), -1, dtype=np.int16)

    def px(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h and c in self.char_to_idx:
            self.idx[y, x] = self.char_to_idx[c]

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self.idx[y, x]
            return self.idx_to_char.get(int(i)) if i >= 0 else None
        return None

    def rect(self, x0, y0, x1, y1, c):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.px(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c, only=None, p=2.0):
        ys, xs = np.mgrid[0:self.h, 0:self.w]
        mask = (np.abs((xs - cx) / max(rx, 0.01)) ** p + np.abs((ys - cy) / max(ry, 0.01)) ** p) <= 1.0
        if only is not None:
            mask &= only
        self.idx[mask] = self.char_to_idx[c]

    def poly(self, pts, c):
        ys, xs = np.mgrid[0:self.h, 0:self.w]
        inside = np.zeros((self.h, self.w), dtype=bool)
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            # even-odd rule, horizontal ray
            cond = ((y0 > ys) != (y1 > ys))
            xint = (x1 - x0) * (ys - y0) / (y1 - y0 + 1e-12) + x0
            inside ^= cond & (xs < xint)
        self.idx[inside] = self.char_to_idx[c]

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

    def mask_visible(self):
        return self.idx >= 0

    def apply_outline(self, c="o"):
        vis = self.idx >= 0
        pad = np.pad(vis, 1, constant_values=False)
        ring = (~vis) & (pad[0:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, 0:-2] | pad[1:-1, 2:])
        self.idx[ring] = self.char_to_idx[c]

    def image(self):
        rgba = np.zeros((self.h, self.w, 4), dtype=np.uint8)
        for i, ch in enumerate(self.chars):
            hexc = self.palette[ch]
            r = int(hexc[1:3], 16)
            g = int(hexc[3:5], 16)
            b = int(hexc[5:7], 16)
            rgba[self.idx == i] = (r, g, b, 255)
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
    w, h = 44, 22
    pal = {
        "o": MASTER["outline"], "O": MASTER["orange"], "L": MASTER["orange_lt"],
        "D": MASTER["orange_dk"], "W": MASTER["white"], "w": MASTER["white_sh"],
        "K": MASTER["black"], "Y": MASTER["yellow"], "y": MASTER["yellow_dk"],
        "E": MASTER["eye"], "P": MASTER["pupil"],
    }
    c = Canvas(w, h, pal)
    # tail (fan) ------------------------------------------------------------
    ty = 0 if frame == 0 else -1
    c.poly([(13, 10 + ty), (3, 3 + ty), (6, 11 + ty), (3, 19 + ty), (13, 12 + ty)], "O")
    c.poly([(12, 10 + ty), (7, 6 + ty), (8, 11 + ty), (7, 16 + ty), (12, 12 + ty)], "D")
    # dorsal + anal fins
    c.poly([(14, 6), (20, 0), (28, 1), (32, 6)], "O")
    c.poly([(16, 5), (21, 2), (27, 3), (30, 6)], "L")
    c.poly([(14, 16), (19, 21), (28, 20), (32, 16)], "O")
    c.poly([(16, 17), (20, 20), (27, 19), (30, 16)], "D")
    # body
    c.ellipse(22, 11, 14.5, 8.6, "O")
    # top highlight / bottom shade
    ys, xs = np.mgrid[0:h, 0:w]
    body = (np.abs((xs - 22) / 14.5) ** 2 + np.abs((ys - 11) / 8.6) ** 2) <= 1.0
    c.idx[body & (ys >= 14)] = c.char_to_idx["D"]
    c.idx[body & (ys <= 6) & (xs <= 30)] = c.char_to_idx["L"]
    # white bands with black edging (follow body mask)
    for bx in (13, 22, 31):
        for y in range(h):
            shift = int(round(1.5 * np.sin((y - 11) * 0.22)))
            for xx, ch in ((bx - 2 + shift, "K"), (bx - 1 + shift, "K"),
                           (bx + shift, "W"), (bx + 1 + shift, "W"),
                           (bx + 2 + shift, "K")):
                if body[y, xx]:
                    c.px(xx, y, ch)
    # pectoral fin
    fy = 0 if frame == 0 else 1
    c.poly([(29, 13 + fy), (24, 17 + fy), (31, 18 + fy)], "Y")
    c.line(29, 13 + fy, 25, 17 + fy, "y")
    # eye
    c.rect(33, 7, 35, 9, "E")
    c.rect(34, 8, 35, 9, "P")
    c.px(33, 7, "E")
    # mouth
    c.px(38, 12, "D")
    c.px(37, 12, "K")
    # outline
    c.apply_outline()
    return c.image()


if __name__ == "__main__":
    f0 = clownfish(0)
    f1 = clownfish(1)
    preview([f0, f1], "clownfish_preview", scale=8)
    f0.save(os.path.join(OUT, "clownfish_0.png"))
    f1.save(os.path.join(OUT, "clownfish_1.png"))
