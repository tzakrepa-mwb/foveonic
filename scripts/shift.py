"""Displacement of red and blue against green along the radius in finished renders, in pixels.

For a scaled step the integral of (green - channel) is the channel's displacement. It changes sign with the
edge's direction, while tone curve and blur effects do not, so half the difference isolates it ("move") and
half the sum holds the rest ("rest"). Positive is outward. Errors are standard errors.
"""
import sys
import numpy as np
src = open(sys.argv[1], encoding="utf-8").read().split("for name, path in renders:")[0]
sys.argv = [sys.argv[0]] + sys.argv[2:]
exec(src)
dt = t[1] - t[0]
for name, path in renders:
    image = first if path == renders[0][1] else load(path)
    line = []
    for zone in ZONES:
        S = {}
        for d in ("outward", "inward"):
            chosen = valid[zone, d]; group = groups[zone, d]
            if len(chosen) < 100: break
            p = linear(profiles(image, (group[0][chosen], group[1][chosen], group[2])))
            dark, bright = p[:, t < -SIDE].mean(1, keepdims=True), p[:, t > SIDE].mean(1, keepdims=True)
            n = (p - dark) / np.maximum(bright - dark, 0.01)
            shift = np.stack([(n[..., 1] - n[..., c]).sum(1) * dt for c in (0, 2)], 1)
            lo, hi = np.percentile(shift, [5, 95], axis=0)
            kept = [np.clip(shift[:, c], lo[c], hi[c]) for c in (0, 1)]
            S[d] = [(k.mean(), k.std() / np.sqrt(len(k) / 4)) for k in kept]
        if len(S) < 2: line.append("too few edges"); continue
        cell = []
        for c, label in ((0, "R"), (1, "B")):
            (o, eo), (i, ei) = S["outward"][c], S["inward"][c]
            cell.append(f"{label} move {(o - i) / 2:+.3f}±{np.hypot(eo, ei) / 2:.3f} rest {(o + i) / 2:+.3f}")
        line.append("  ".join(cell))
    print(f"  {name:9}", " | ".join(line), flush=True)
