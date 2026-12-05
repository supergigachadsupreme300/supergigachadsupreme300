"""Actual-size comparison for the 2x-resolution set."""
import os
from PIL import Image, ImageDraw, ImageFont
import pixelart2x as art2

OUT = os.path.join(os.path.dirname(__file__), "preview")
OLD = os.path.join(os.path.dirname(__file__), "..", "aquarium", "assets", "sprites")

W, H = 1280, 720
img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
d = ImageDraw.Draw(img)
for y in range(H):
    t = y / H
    stops = [(0.0, (79, 211, 255)), (0.25, (41, 182, 246)), (0.5, (2, 136, 209)),
             (0.75, (1, 87, 155)), (1.0, (0, 63, 107))]
    for i in range(len(stops) - 1):
        if stops[i][0] <= t <= stops[i + 1][0]:
            a, b = stops[i][1], stops[i + 1][1]
            f = (t - stops[i][0]) / (stops[i + 1][0] - stops[i][0])
            col = tuple(int(a[k] + (b[k] - a[k]) * f) for k in range(3))
            break
    d.line([(0, y), (W, y)], fill=col)
seabed = int(H * 0.84)
d.rectangle([0, seabed, W, H], fill=(232, 195, 122))
d.rectangle([0, seabed, W, seabed + 8], fill=(242, 214, 138))

def load_old(name):
    return Image.open(os.path.join(OLD, name)).convert("RGBA")

def old_scaled(name):
    im = load_old(name)
    return im.resize((int(im.width * 0.28 * 4), int(im.height * 0.28 * 4)), Image.NEAREST)

def put(im, cx, cy, flip=False, scale=1):
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    img.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

try:
    font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 22)
    small = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 15)
except Exception:
    font = ImageFont.load_default()
    small = font

d.text((30, 24), "OLD", font=font, fill=(255, 255, 255, 230))
d.text((660, 24), "NEW (actual size)", font=font, fill=(255, 255, 255, 230))
d.line([(640, 10), (640, 700)], fill=(255, 255, 255, 60), width=2)

put(old_scaled("clownfish_0.png"), 230, 150)
put(old_scaled("bluetang_0.png"), 450, 250, True)
put(old_scaled("angelfish_0.png"), 250, 380)
put(old_scaled("smallreef_0.png"), 470, 430, True)
put(old_scaled("pufferfish_0.png"), 130, 510)
put(old_scaled("coral_branching.png"), 360, 590)
put(old_scaled("rock.png"), 180, 650)
put(old_scaled("kelp.png"), 540, 620)

put(art2.clownfish2(0), 820, 130)
put(art2.bluetang2(0), 1120, 240, True)
put(art2.clownfish2(1), 800, 360)
put(art2.bluetang2(1), 1120, 470)
put(art2.clownfish2(0), 700, 540)

d.text((660, 610), "new art is 1:1 screen pixels", font=small, fill=(255, 255, 255, 170))
img.save(os.path.join(OUT, "comparison2.png"))
print("saved", img.size)
