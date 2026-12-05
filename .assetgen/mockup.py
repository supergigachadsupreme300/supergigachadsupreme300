"""Old vs new comparison at real in-game screen size."""
import os
from PIL import Image, ImageDraw, ImageFont
import pixelart_proto2 as art

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "supergigachadsupreme300"))
OLD = os.path.join(os.path.dirname(__file__), "..", "aquarium", "assets", "sprites")
OUT = os.path.join(os.path.dirname(__file__), "preview")
os.makedirs(OUT, exist_ok=True)

W, H = 1280, 720
img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
d = ImageDraw.Draw(img)
for y in range(H):
    t = y / H
    if t < 0.25:
        a, b, f = (79, 211, 255), (41, 182, 246), t / 0.25
    elif t < 0.5:
        a, b, f = (41, 182, 246), (2, 136, 209), (t - 0.25) / 0.25
    elif t < 0.75:
        a, b, f = (2, 136, 209), (1, 87, 155), (t - 0.5) / 0.25
    else:
        a, b, f = (1, 87, 155), (0, 63, 107), (t - 0.75) / 0.75
    col = tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))
    d.line([(0, y), (W, y)], fill=col)
# sand
seabed = int(H * 0.84)
d.rectangle([0, seabed, W, H], fill=(232, 195, 122))
d.rectangle([0, seabed, W, seabed + 8], fill=(242, 214, 138))
# light shafts
veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
vd = ImageDraw.Draw(veil)
for i in range(8):
    x = 80 + i * 160
    vd.polygon([(x, 0), (x + 60, 0), (x + 220, seabed), (x + 120, seabed)], fill=(255, 255, 255, 10))
img.alpha_composite(veil)
d = ImageDraw.Draw(img)

def load(name):
    return Image.open(os.path.join(OLD, name)).convert("RGBA")

def old_scaled(name):
    im = load(name)
    return im.resize((max(1, int(im.width * 0.28 * 4)), max(1, int(im.height * 0.28 * 4))), Image.NEAREST)

def new_scaled(im):
    return im.resize((im.width * 2, im.height * 2), Image.NEAREST)

def put(im, cx, cy, flip=False):
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    img.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

try:
    font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 22)
    small = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 16)
except Exception:
    font = ImageFont.load_default()
    small = font

# label bands
d.text((30, 24), "OLD", font=font, fill=(255, 255, 255, 220))
d.text((660, 24), "NEW", font=font, fill=(255, 255, 255, 220))
d.line([(640, 10), (640, 620)], fill=(255, 255, 255, 60), width=2)

# old fish
put(old_scaled("clownfish_0.png"), 230, 150)
put(old_scaled("bluetang_0.png"), 450, 250, flip=True)
put(old_scaled("angelfish_0.png"), 250, 380)
put(old_scaled("smallreef_0.png"), 470, 430, flip=True)
put(old_scaled("pufferfish_0.png"), 130, 510)
# old props
put(old_scaled("coral_branching.png"), 360, 590)
put(old_scaled("rock.png"), 180, 650)
put(old_scaled("kelp.png"), 540, 620)

# new fish
put(new_scaled(art.clownfish(0)), 880, 140)
put(new_scaled(art.bluetang(0)), 1110, 240, flip=True)
put(new_scaled(art.clownfish(1)), 900, 350)
put(new_scaled(art.bluetang(1)), 1140, 430)
# new props
put(new_scaled(art.coral_branching()), 1010, 570)
put(new_scaled(art.rock()), 850, 650)
put(new_scaled(art.coral_branching()), 1190, 620)
# actual-size silhouettes at 1x new art
put(art.clownfish(0), 700, 480)
d.text((660, 500), "1x", font=small, fill=(255, 255, 255, 160))
img.save(os.path.join(OUT, "comparison.png"))
print("saved comparison", img.size)

# isolated new set at 2x on water strip
setimg = Image.new("RGBA", (760, 220), (0, 0, 0, 0))
sd = ImageDraw.Draw(setimg)
for y in range(setimg.height):
    t = y / setimg.height
    col = (int(41 - 41 * t), int(182 - 119 * t), int(246 - 139 * t), 255)
    sd.line([(0, y), (760, y)], fill=col)
x = 20
for im in [art.clownfish(0), art.bluetang(0), art.coral_branching(), art.rock()]:
    s = new_scaled(im)
    setimg.alpha_composite(s, (x, 110 - s.height // 2))
    x += s.width + 30
setimg.save(os.path.join(OUT, "new_set.png"))
print("saved new_set")
