"""All fish at exact in-game size (92 px wide clownfish on a 1280 screen)."""
import os
from PIL import Image, ImageDraw, ImageFont
import gen_final2 as g

HERE = os.path.dirname(__file__)
OUT = os.path.join(HERE, "preview")

W, H = 1280, 720
img = Image.new("RGBA", (W, H))
d = ImageDraw.Draw(img)
stops = [(0.0, (79, 211, 255)), (0.25, (41, 182, 246)), (0.5, (2, 136, 209)),
         (0.75, (1, 87, 155)), (1.0, (0, 63, 107))]
for y in range(H):
    t = y / H
    for i in range(len(stops) - 1):
        if stops[i][0] <= t <= stops[i + 1][0]:
            a, b = stops[i][1], stops[i + 1][1]
            f = (t - stops[i][0]) / (stops[i + 1][0] - stops[i][0])
            col = tuple(int(a[k] + (b[k] - a[k]) * f) for k in range(3))
            break
    d.line([(0, y), (W, y)], fill=col)
seabed = int(H * 0.84)
d.rectangle([0, seabed, W, H], fill=(232, 195, 122))
d.rectangle([0, seabed, W, seabed + 6], fill=(242, 214, 138))

names = list(g.FISH)
cols, rows = 5, 3
cw, ch = W // cols, 210
for i, name in enumerate(names):
    r, col = divmod(i, cols)
    cx = col * cw + cw // 2
    cy = 40 + r * ch + ch // 2
    im = g.FISH[name](0)
    img.alpha_composite(im, (cx - im.width // 2, cy - im.height // 2))
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 13)
    except Exception:
        font = ImageFont.load_default()
    d.text((col * cw + 8, 14 + r * ch), name, font=font, fill=(255, 255, 255, 200))

img.save(os.path.join(OUT, "actual_size_all.png"))
print("saved", img.size)
