"""Side-by-side crops of finished app renders at 400%.

usage: crops.py find <out folder> <photo> <target.png>             contact sheet of the places that change most
       crops.py make <out folder> <photo> <x> <y> <size> <target.png>
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
mode, folder, photo = sys.argv[1:4]
# Never show the child in the stroller.
SKIP = {"yellow-flowers-and-stroller": (0.0, 0.0, 0.56, 0.62)}
NAMES = [("default", "Off"), ("align", "Align layers"), ("defringe", "Align layers + Defringe")]
images = [Image.open(f"{folder}/{name}/{photo}.png").convert("RGB") for name, _ in NAMES]
width, height = images[0].size
font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 26)


def strip(x, y, size, zoom, label=True):
    side, gap, top = size * zoom, 12, 44 if label else 0
    sheet = Image.new("RGB", (3 * side + 2 * gap, side + top), "white")
    draw = ImageDraw.Draw(sheet)
    for i, (image, (_, title)) in enumerate(zip(images, NAMES)):
        crop = image.crop((x, y, x + size, y + size)).resize((side, side), Image.NEAREST)
        sheet.paste(crop, (i * (side + gap), top))
        if label:
            draw.text((i * (side + gap) + 4, 4), title, fill="black", font=font)
    return sheet


if mode == "make":
    x, y, size = map(int, sys.argv[4:7])
    strip(x, y, size, 4).save(sys.argv[7], optimize=True)
    r = np.hypot(x + size / 2 - width / 2, y + size / 2 - height / 2) / np.hypot(width / 2, height / 2)
    print(photo, f"x {x}..{x + size}, y {y}..{y + size}, {100 * r:.0f}% of the way from the center to the corner")
else:
    first, last = (np.asarray(images[i]).astype(np.float32) for i in (0, 2))
    chroma = lambda v: v[..., 1] - (v[..., 0] + v[..., 2]) / 2
    change = np.abs(chroma(first) - chroma(last))
    n = 120
    h, w = height // n, width // n
    blocks = change[: h * n, : w * n].reshape(h, n, w, n).mean((1, 3))
    left, top, right, bottom = SKIP.get(photo, (0, 0, 0, 0))
    for by in range(h):
        for bx in range(w):
            if left <= bx / w < right and top <= by / h < bottom:
                blocks[by, bx] = 0
    radius = np.hypot((np.arange(h)[:, None] + 0.5) * n - height / 2, (np.arange(w) + 0.5) * n - width / 2) / np.hypot(width / 2, height / 2)
    blocks[(radius < float(sys.argv[5]) if len(sys.argv) > 5 else 0) | (radius > 0.9)] = 0
    places = []
    for at in np.argsort(blocks, axis=None)[::-1]:
        by, bx = divmod(int(at), w)
        if all(abs(by - py) + abs(bx - px) > 3 for py, px in places):
            places.append((by, bx))
        if len(places) == 6:
            break
    rows = [strip(bx * n, by * n, n, 2, False) for by, bx in places]
    sheet = Image.new("RGB", (rows[0].width, sum(r.height + 8 for r in rows)), "white")
    y = 0
    for row, (by, bx) in zip(rows, places):
        sheet.paste(row, (0, y))
        y += row.height + 8
        print(photo, "x", bx * n, "y", by * n, f"change {blocks[by, bx]:.2f}")
    sheet.save(sys.argv[4])
