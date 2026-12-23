"""Average color error across radial edges in finished app renders.

usage: fringe.py <photo> <name=render.png>...   The first render picks the edges for all of them.

Each channel of each edge profile is scaled to its own dark and bright side, so the
scene's colors drop out and only a displacement or blur between channels remains.
Prints the largest |green - mean(red, blue)| of the average profile, in percent of the step.
"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

Image.MAX_IMAGE_PIXELS = None
REACH, SIDE, PER_GROUP = 6, 2.5, 6000
ZONES = [(0.0, 0.35), (0.35, 0.60), (0.60, 0.85)]


def load(path):
    image = np.asarray(Image.open(path))[..., :3]
    return image.astype(np.float32) / (65535 if image.dtype == np.uint16 else 255)


def linear(v):
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


photo, renders = sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]]
first = load(renders[0][1])
height, width = first.shape[:2]
cy, cx = (height - 1) / 2, (width - 1) / 2
half = np.hypot(cx, cy)
luma = gaussian_filter(first @ np.float32([0.25, 0.5, 0.25]), 1.0)
gy, gx = np.gradient(luma)
yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
dy, dx = yy - cy, xx - cx
radius = np.maximum(np.hypot(dx, dy), 1)
ux, uy = dx / radius, dy / radius
outward = gx * ux + gy * uy
size = np.hypot(gx, gy)
# Strong edges that cross the radial direction, at the steepest pixel along it.
good = (np.abs(outward) > 0.85 * size) & (size > 0.012)
good[:12] = good[-12:] = False
good[:, :12] = good[:, -12:] = False
ys, xs = np.nonzero(good)
here = size[ys, xs]
for sign in (-1, 1):
    near = map_coordinates(size, [ys + sign * uy[ys, xs], xs + sign * ux[ys, xs]], order=1)
    keep = here >= near
    ys, xs, here = ys[keep], xs[keep], here[keep]
rng = np.random.default_rng(1)
t = np.arange(-REACH, REACH + 0.01, 0.25)
groups = {}
for zone in ZONES:
    for direction, name in ((1, "outward"), (-1, "inward")):
        r = radius[ys, xs] / half
        chosen = np.nonzero((r >= zone[0]) & (r < zone[1]) & (np.sign(outward[ys, xs]) == direction))[0]
        if len(chosen) > PER_GROUP * 10:
            chosen = rng.choice(chosen, PER_GROUP * 10, replace=False)
        groups[zone, name] = (ys[chosen], xs[chosen], direction)


def profiles(image, group):
    y, x, direction = group
    at = [y[:, None] + t * uy[y, x][:, None], x[:, None] + t * ux[y, x][:, None]]
    return np.stack([map_coordinates(image[..., c], at, order=1)[:, ::direction] for c in range(3)], -1)


valid = {}
for key, group in groups.items():
    p = profiles(first, group)
    dark, bright = p[:, t < -SIDE].mean(1), p[:, t > SIDE].mean(1)
    flat = np.maximum(p[:, t < -SIDE].std(1), p[:, t > SIDE].std(1)).max(1)
    step = (bright - dark).min(1)
    # Clean steps in every channel, away from clipping.
    ok = (step > 0.06) & (flat < 0.35 * step) & (p.max((1, 2)) < 0.985) & (p.min((1, 2)) > 0.01)
    valid[key] = np.nonzero(ok)[0][:PER_GROUP]
print(photo, f"{width}x{height}", "edges", {f"{int(z[0]*100)}-{int(z[1]*100)}% {n}": len(v) for (z, n), v in valid.items()})
for name, path in renders:
    image = first if path == renders[0][1] else load(path)
    cells = []
    for key, group in groups.items():
        chosen = valid[key]
        if len(chosen) < 100:
            cells.append("   -  ")
            continue
        p = linear(profiles(image, tuple(g[chosen] if isinstance(g, np.ndarray) else g for g in group)))
        dark, bright = p[:, t < -SIDE].mean(1, keepdims=True), p[:, t > SIDE].mean(1, keepdims=True)
        mean = ((p - dark) / np.maximum(bright - dark, 0.01)).mean(0)
        cells.append(f"{100 * np.abs(mean[:, 1] - (mean[:, 0] + mean[:, 2]) / 2).max():5.1f}%")
    print(f"  {name:10}", *cells)
