"""Review sheets for generated art: big, labeled, on water."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(__file__)
FINAL = os.path.join(HERE, "final2")
OUT = os.path.join(HERE, "preview")
os.makedirs(OUT, exist_ok=True)

FISH = ["smallreef", "clownfish", "bluetang", "goldfish", "koi", "tropical", "exotic",
        "angelfish", "butterflyfish", "pufferfish", "lionfish", "turtle", "crab",
        "royalgramma", "moorishidol"]
PROPS = ["coral_branching", "coral_brain", "coral_seafan", "anemone", "rock",
         "seaweed", "kelp", "shell", "shipwreck", "treasure"]


def load(name):
    p = os.path.join(FINAL, name + ".png")
    return Image.open(p).convert("RGBA")


def checker_bg(w, h, scale):
    im = Image.new("RGBA", (w, h), (17, 27, 38, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, h, 12):
        for x in range(0, w, 12):
            if (x // 12 + y // 12) % 2 == 0:
                d.rectangle([x, y, x + 11, y + 11], fill=(22, 35, 48, 255))
    return im


def sheet(names, out, cols=1, scale=5):
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 16)
    except Exception:
        font = ImageFont.load_default()
    # build rows: one row per item, both frames
    row_imgs = []
    for name in names:
        frames = [load(f"{name}_{i}") for i in range(2)] if os.path.exists(os.path.join(FINAL, name + "_0.png")) else [load(name)]
        pair = Image.new("RGBA", (sum(f.width for f in frames) + 12 * (len(frames) - 1), max(f.height for f in frames)), (0, 0, 0, 0))
        x = 0
        for f in frames:
            pair.alpha_composite(f, (x, 0))
            x += f.width + 12
        row_imgs.append((name, pair))
    cell_w = max(p.width for _, p in row_imgs) * scale + 40
    row_h = [p.height * scale + 34 for _, p in row_imgs]
    total_h = sum(row_h) + 20
    im = checker_bg(cell_w, total_h, scale)
    d = ImageDraw.Draw(im)
    y = 10
    for (name, pair), rh in zip(row_imgs, row_h):
        d.text((14, y + 2), name, font=font, fill=(255, 240, 200, 255))
        big = pair.resize((pair.width * scale, pair.height * scale), Image.NEAREST)
        # drop shadow
        sh = Image.new("RGBA", big.size, (0, 0, 0, 90))
        im.alpha_composite(sh, (20 + 4, y + 26 + 4))
        im.alpha_composite(big, (20, y + 26))
        y += rh
    im.save(os.path.join(OUT, out))
    print("saved", out, im.size)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "fish"
    if which == "fish":
        for i in range(0, len(FISH), 5):
            sheet(FISH[i:i + 5], f"review_fish_{i//5 + 1}.png", scale=5)
    elif which == "props":
        for i in range(0, len(PROPS), 4):
            sheet(PROPS[i:i + 4], f"review_props_{i//4 + 1}.png", scale=4)
