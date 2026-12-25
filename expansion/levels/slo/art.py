"""Textures and sky of Starlight Orrery, all painted here. `python3 art.py out.png` writes a contact sheet."""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "kit"))
import texgen as tg
from texgen import rgb, grid, noise, fbm, ramp, mix, draw, shade, solid, supersample, star_points, mask_poly, mask_circle, mask_rect

TAU = math.tau
NAVY, INK, GOLD, PALE = "#16245e", "#0b1236", "#e8b440", "#fff0b0"


def edge(img, px=1, hi=1.35, lo=0.55):
    """Bevelled border: light top and left, dark bottom and right."""
    out = np.array(img, np.float32)
    h, w = out.shape[:2]
    for i in range(px):
        out[i, i:w - i, :3] *= hi
        out[i:h - i, i, :3] *= hi * 0.96
        out[h - 1 - i, i:w - i, :3] *= lo
        out[i:h - i, w - 1 - i, :3] *= lo * 1.08
    return np.clip(out, 0, 1)


def rivet(img, x, y, r=1.6, color="#ffe9a0"):
    """Domed nail, x and y in pixels."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    d = np.hypot(xx - x, yy - y)
    img = draw(img, np.clip(r + 0.9 - d, 0, 1), shade(np.array(img[..., :3]), 0.45), 0.9)
    lit = np.clip(1.05 - ((xx - x) + (yy - y)) / (3.2 * r), 0.45, 1.3)
    return draw(img, np.clip(r + 0.2 - d, 0, 1), np.clip(rgb(color) * lit[..., None], 0, 1))


# -- metal and wood ----------------------------------------------------------------------------------------------
def sheen(t, w, h, seed=0, dirt=0.05):
    """Colours of polished brass for a reflection value 0..1: hard edges between dark and light make it metal, not wood."""
    t = np.clip(t + dirt * (noise(w, h, 8, seed + 40) - 0.5) * 2, 0, 1)
    return ramp(t, (0.0, "#3c1e0c"), (0.16, "#6e3e12"), (0.34, "#b0741e"), (0.52, "#d8982c"), (0.70, "#f0bc48"), (0.84, "#ffe28c"), (1.0, "#fffbe0"))


def brass(w=32, h=32, seed=0):
    """Polished sheet: upright reflections of a dark room with one bright window. u goes round a pillar."""
    x, y = grid(w, h)
    x = (x + 0.02 * np.sin(y * TAU + seed)) % 1
    t = 0.50 + 0.14 * np.sin(x * TAU + 0.6)
    band = lambda c, r, soft=0.035: np.clip((r - np.abs((x - c + 0.5) % 1 - 0.5)) / soft + 0.5, 0, 1)
    for c, r, v in ((0.30, 0.10, 0.86), (0.315, 0.035, 1.0), (0.47, 0.055, 0.14), (0.58, 0.05, 0.68), (0.80, 0.09, 0.30), (0.93, 0.03, 0.80)):
        t = t * (1 - band(c, r)) + v * band(c, r)
    return sheen(t, w, h, seed)


def brass_plate(w=32, h=32, seed=4):
    """Rolled sheet for flat tops: a broad soft gleam across, framed and riveted."""
    x, y = grid(w, h)
    d = (x + y * 0.55) % 1
    t = 0.56 + 0.16 * np.sin(d * TAU) + 0.26 * np.clip(1 - np.abs(d - 0.32) * 9, 0, 1)
    img = edge(sheen(t, w, h, seed, 0.03), 1, 1.35, 0.5)
    for px, py in ((4, 4), (w - 4, 4), (4, h - 4), (w - 4, h - 4)):
        img = rivet(img, px, py, 1.5)
    return img


def shine_map(size=32):
    """What a golden thing mirrors (envmap): glowing sky above, a bright horizon, the dark floor, a window of light."""
    x, y = grid(size, size)
    u, v = x * 2 - 1, y * 2 - 1
    t = np.where(v < 0.42, 0.40 + 0.22 * np.abs(v + 0.1) ** 1.2, 0.14 + 0.5 * np.clip(v - 0.42, 0, 1) ** 1.2)
    t = np.where(np.abs(v - 0.34) < 0.09, 0.92, t)
    spot = np.clip(1.35 - np.hypot((u + 0.34) / 0.26, (v + 0.46) / 0.20), 0, 1)
    t = t * (1 - spot) + spot
    t = np.maximum(t, 0.62 * np.clip(1 - np.abs(u - 0.62) * 7, 0, 1) * (v > 0.1))
    return sheen(t, size, size, 2, 0.0)


def moulding(w=16, h=32):
    """Round mouldings seen from the side: v is height. Each roll has a highlight line and a dark foot."""
    y = (np.arange(h) + 0.5) / h
    bands = [(0.0, 0.14), (0.14, 0.24), (0.24, 0.76), (0.76, 0.86), (0.86, 1.0)]
    t = np.zeros(h)
    for a, b in bands:
        m = (y >= a) & (y < b)
        q = (y[m] - a) / (b - a)
        t[m] = np.interp(q, [0, 0.12, 0.26, 0.36, 0.44, 0.62, 0.80, 0.88, 1.0], [0.34, 0.62, 0.92, 1.0, 0.72, 0.52, 0.22, 0.30, 0.10])
    return sheen(t[:, None] * np.ones((1, w)), w, h, 5, 0.03)


def gear_plate(w=64, h=64, hot=False):
    """Floor of the great wheel: cool gunmetal in a brass frame, with slots and rivets. hot: gold, and fire in the slots."""
    x, y = grid(w, h)
    d = (x + y * 0.5) % 1
    t = 0.42 + 0.2 * np.sin(d * TAU) + 0.22 * np.clip(1 - np.abs(d - 0.3) * 8, 0, 1) + 0.12 * (fbm(w, h, 8, 3, 11) - 0.5)
    img = ramp(np.clip(t, 0, 1), "#c07c20", "#e8a838", "#ffcf60", "#fff0b0") if hot else ramp(np.clip(t, 0, 1), "#5a6076", "#8088a0", "#aab2c6", "#d8def0")
    frame = mask_rect(w, h, 0.0, 0.0, 1.0, 1.0, 0.0) - mask_rect(w, h, 0.075, 0.075, 0.925, 0.925, 0.05)
    img = draw(img, frame, "#5c4a9c" if hot else brass_plate(w, h, 6))
    img = draw(img, mask_rect(w, h, 0.075, 0.075, 0.925, 0.925, 0.05) - mask_rect(w, h, 0.10, 0.10, 0.925, 0.925, 0.04), "#2a2434", 0.85)
    for x0, x1 in ((0.2, 0.44), (0.56, 0.8)):
        img = draw(img, mask_rect(w, h, x0 - 0.025, 0.27, x1 + 0.025, 0.77, 0.12), "#fff0b0" if hot else "#eec060")
        img = draw(img, mask_rect(w, h, x0 - 0.01, 0.28, x1 + 0.01, 0.755, 0.115), "#6a3c12")
        slot = mask_rect(w, h, x0, 0.29, x1, 0.74, 0.11)
        img = draw(img, slot, ramp(np.clip(np.abs(x - (x0 + x1) / 2) * 9 + 0.25 * fbm(w, h, 6, 3, 3), 0, 1), "#fff0a0", "#ffb030", "#ff7010", "#c03008") if hot else "#141022")
        if not hot:
            img = draw(img, mask_rect(w, h, x0 + 0.03, 0.56, x1 - 0.03, 0.72, 0.08), "#3a2a5c", 0.8)
    for px, py in ((9, 9), (55, 9), (9, 55), (55, 55), (32, 9), (32, 55)):
        img = rivet(img, px, py, 1.7, "#ffe28c")
    return edge(img, 1, 1.15, 0.6)


def walnut(w=64, h=64, color="#6a2c22", n=4, seed=2):
    """Polished parquet boards with a thin brass line."""
    img = tg.planks(w, h, color, n, seed=seed, gap=0.6, nails=False)
    sheen = 0.86 + 0.3 * fbm(w, h, 2, 2, seed + 7)
    return np.clip(shade(img, sheen), 0, 1)


def panel_side(w=64, h=64):
    """Walnut wainscot in a brass frame, for skirts and walls."""
    img = walnut(w, h, "#54201c", 2, 5)
    img = draw(img, mask_rect(w, h, 0.12, 0.2, 0.88, 0.8, 0.02), shade(walnut(w, h, "#742f24", 2, 8), 1.05))
    inner = mask_rect(w, h, 0.09, 0.17, 0.91, 0.83, 0.03) - mask_rect(w, h, 0.13, 0.215, 0.87, 0.785, 0.02)
    img = draw(img, inner, "#d8a244")
    img = draw(img, np.roll(inner, (1, 1), (0, 1)) * (1 - inner), "#2a1408", 0.7)
    y = (np.arange(h) + 0.5) / h
    for a, b in ((0.0, 0.075), (0.925, 1.0)):
        m = ((y >= a) & (y < b))[:, None] * np.ones((1, w))
        q = np.clip((y - a) / (b - a), 0, 1)[:, None] * np.ones((1, w))
        img = draw(img, m, ramp(np.sin(q * math.pi) * (1.1 - 0.5 * q), "#6a4012", "#d8a040", "#fff0a8"))
    return img


# -- enamel ------------------------------------------------------------------------------------------------------
def star_mask(w, h, cx, cy, r, inner, n, turn=0.0):
    return mask_poly(w, h, star_points(cx, cy, r, inner, n, turn))


def compass(img, cx, cy, r, light=PALE, dark="#b87c22", n=4, turn=0.0, inner=0.3):
    """n-pointed star with facets, half light and half dark."""
    h, w = img.shape[:2]
    pts = star_points(cx, cy, r, inner, n, turn)
    k = len(pts)
    for i in range(k):
        a, b = pts[i], pts[(i + 1) % k]
        img = draw(img, mask_poly(w, h, [(cx, cy), a, b]), light if i % 2 == 0 else dark)
    return img


def enamel(w=32, h=32, color=NAVY, seed=1):
    t = fbm(w, h, 2, 3, seed)
    c = rgb(color)
    return ramp(t, tuple(c * 0.72), tuple(c * 1.0), tuple(np.clip(c * 1.35 + 0.03, 0, 1)))


def dial(w=64, h=64, base=NAVY, frame="#6e3024"):
    """One panel of the promenade: walnut frame, brass line, blue enamel with a compass star."""
    img = walnut(w, h, frame, 4, 3)
    img = draw(img, mask_rect(w, h, 0.075, 0.075, 0.925, 0.925, 0.16), "#2a1810", 0.7)
    img = draw(img, mask_rect(w, h, 0.09, 0.09, 0.91, 0.91, 0.15), "#e0ac4c")
    img = draw(img, mask_rect(w, h, 0.125, 0.125, 0.875, 0.875, 0.12), enamel(w, h, base, 3))
    ringm = mask_circle(w, h, 0.5, 0.5, 0.335) - mask_circle(w, h, 0.5, 0.5, 0.305)
    img = draw(img, ringm, "#c8983c", 0.85)
    img = compass(img, 0.5, 0.5, 0.21, "#c89434", "#8a5c1c", 4, math.pi / 4, 0.36)
    img = compass(img, 0.5, 0.5, 0.30, PALE, "#cc9030", 4, 0.0, 0.26)
    for x, y in ((0.2, 0.2), (0.8, 0.2), (0.2, 0.8), (0.8, 0.8)):
        img = draw(img, star_mask(w, h, x, y, 0.055, 0.4, 5), "#ffe48a")
    return np.clip(img, 0, 1)


def star_field(w=64, h=64, base=NAVY, seed=5, n=16):
    """Enamel with scattered gold stars, for domes and undersides (tiles)."""
    img = enamel(w, h, base, seed)
    rng = np.random.default_rng(seed)
    big = [(0.25, 0.25, 0.1), (0.75, 0.75, 0.1), (0.72, 0.22, 0.06), (0.2, 0.74, 0.06)]
    for x, y, r in big:
        img = draw(img, star_mask(w, h, x, y, r, 0.42, 5), "#ffd868")
    for _ in range(n):
        x, y = rng.integers(2, w - 2), rng.integers(2, h - 2)
        img[y, x] = np.maximum(img[y, x], rgb("#d8c890") * (0.6 + 0.4 * rng.random()))
    return img


def numeral(text, w=64, h=64):
    """Hour medallion of the promenade."""
    img = np.zeros((h, w, 4), np.float32)
    img = draw(img, mask_circle(w, h, 0.5, 0.5, 0.49), "#5a3812")
    img = draw(img, mask_circle(w, h, 0.5, 0.5, 0.465), "#e6b452")
    img = draw(img, mask_circle(w, h, 0.5, 0.5, 0.40), "#8a5a1c")
    img = draw(img, mask_circle(w, h, 0.5, 0.5, 0.385), "#f4ead0")
    y = np.linspace(1.05, 0.86, h)[:, None]
    img[..., :3] *= np.clip(y, 0, 1)[..., None]
    k = 6                                                       # letters with serifs, drawn large
    big = np.zeros((h * k, w * k))
    widths = {"I": 0.42, "V": 0.95, "X": 0.92}
    size = min(0.40, 0.58 / (sum(widths[c] for c in text) + 0.08 * (len(text) - 1)))
    left = 0.5 - size * (sum(widths[c] for c in text) + 0.08 * (len(text) - 1)) / 2
    top, tall = 0.5 - min(size, 0.36) * 0.62, min(size, 0.36) * 1.24

    def stroke(xa, xb, thick, y0=0.0, y1=1.0):
        q = [(left + size * (xa - thick / 2), top + tall * y0), (left + size * (xa + thick / 2), top + tall * y0),
             (left + size * (xb + thick / 2), top + tall * y1), (left + size * (xb - thick / 2), top + tall * y1)]
        np.maximum(big, mask_poly(w * k, h * k, q), out=big)

    for c in text:
        m = widths[c] / 2
        if c == "I":
            stroke(m, m, 0.24); stroke(m, m, 0.42, 0, 0.1); stroke(m, m, 0.42, 0.9, 1)
        elif c == "V":
            stroke(0.2, m + 0.02, 0.24); stroke(0.78, m + 0.02, 0.13)
            stroke(0.2, 0.2, 0.4, 0, 0.1); stroke(0.78, 0.78, 0.32, 0, 0.1)
        else:
            stroke(0.2, 0.74, 0.24); stroke(0.74, 0.18, 0.12)
            for u in (0.19, 0.74):
                stroke(u, u, 0.36, 0, 0.1); stroke(u, u, 0.36, 0.9, 1)
        left += size * (widths[c] + 0.08)
    letters = big.reshape(h, k, w, k).mean((1, 3))
    img[..., :3] = draw(img[..., :3], letters, "#1a2a70")
    return img


def rail(w=32, h=32):
    """Balustrade: rail, balusters with a bulge, and a star in between. Cut out."""
    k = 4
    W, H = w * k, h * k
    x, y = grid(W, H)
    a = np.zeros((H, W))
    a = np.maximum(a, (y < 0.17) * 1.0)
    a = np.maximum(a, (y > 0.9) * 1.0)
    d = np.minimum(np.abs(x - 0.0), np.abs(x - 1.0))
    bulge = 0.052 + 0.045 * np.exp(-((y - 0.72) / 0.1) ** 2) + 0.03 * np.exp(-((y - 0.24) / 0.05) ** 2)
    a = np.maximum(a, (d < bulge) * 1.0)
    star = mask_poly(W, H, star_points(0.5, 0.55, 0.25, 0.45, 5)) > 0.5
    a = np.maximum(a, star * 1.0)
    a = np.maximum(a, ((np.abs(x - 0.5) < 0.03) & ((y < 0.33) | (y > 0.72))) * 1.0)
    lit = np.where(y < 0.17, 0.62 + 0.55 * np.sin(np.clip(y / 0.17, 0, 1) * math.pi), 0.95)
    lit = np.where(y > 0.9, 0.78, lit)
    lit = np.where((d < bulge) & (y >= 0.17) & (y <= 0.9), 0.72 + 0.5 * np.clip(1 - d / np.maximum(bulge, 1e-3), 0, 1), lit)
    lit = np.where(star, 1.18, lit)
    big = np.dstack([np.clip(rgb("#dca648") * lit[..., None], 0, 1), a])
    img = big.reshape(h, k, w, k, 4).mean((1, 3))
    col = (big[..., :3] * big[..., 3:]).reshape(h, k, w, k, 3).mean((1, 3)) / np.maximum(img[..., 3:], 1e-3)
    img[..., :3] = np.where(img[..., 3:] > 0.02, col, rgb("#a87830"))
    img[..., 3] = (img[..., 3] > 0.42) * 1.0
    return img.astype(np.float32)


def truss(w=64, h=32):
    """Lattice of the arms, cut out."""
    k = 4
    W, H = w * k, h * k
    x, y = grid(W, H)
    u = x * 2
    a = (y < 0.18) | (y > 0.82)
    for s in (1, -1):
        t = (u * s) % 1
        a |= np.abs(t - y) < 0.12
    a |= np.abs((u + 0.5) % 1 - 0.5) < 0.07
    lit = 0.7 + 0.45 * np.sin(np.clip(np.where(y < 0.18, y / 0.18, np.where(y > 0.82, (y - 0.82) / 0.18, 0.45)), 0, 1) * math.pi)
    big = np.dstack([np.clip(rgb("#b8803a") * lit[..., None], 0, 1), a * 1.0])
    img = big.reshape(h, k, w, k, 4).mean((1, 3))
    img[..., :3] = np.clip(rgb("#b8803a") * lit.reshape(h, k, w, k).mean((1, 3))[..., None], 0, 1)
    img[..., 3] = (img[..., 3] > 0.45) * 1.0
    for cx in (0, 32, 63):
        for cy in (3, 28):
            img[..., :3] = rivet(img[..., :3], cx, cy, 1.4)
    return img.astype(np.float32)


def walkway(w=64, h=64):
    """Deck of the arms and ramps: cross boards between brass hems. u goes across."""
    img = tg.planks(w, h, "#74342a", 4, seed=9, gap=0.55, nails=False)
    x, _ = grid(w, h)
    e = np.minimum(x, 1 - x)
    q = np.clip(e / 0.13, 0, 1)
    img = draw(img, (e < 0.13) * 1.0, ramp(np.sin(np.clip(q, 0, 1) * math.pi) * (1.05 - 0.3 * q), "#6a4012", "#cf963a", "#ffe9a0"))
    img = draw(img, ((e >= 0.13) & (e < 0.16)) * 1.0, "#2c180c", 0.8)
    img = draw(img, ((e >= 0.3) & (e < 0.325)) * 1.0, "#d8a648")
    for y in (h // 8, h * 5 // 8):
        for px in (4, w - 4):
            img = rivet(img, px, y, 1.6)
    return img


def clock(size=64):
    """Clock face for the column of the hub."""
    img = numeral("I", size, size)
    k = 4
    n = size * k
    x, y = grid(n, n)
    x, y = x * 2 - 1, y * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(x, -y)
    big = np.ones((n, n, 3), np.float32) * rgb("#f6ecd2")
    tick = np.abs((a / TAU * 12 + 0.5) % 1 - 0.5) * r * TAU / 12
    big = draw(big, ((tick < 0.03) & (r > 0.56) & (r < 0.72)) * 1.0, "#1a2a70")
    for deg, l, w in ((300, 0.4, 0.045), (58, 0.6, 0.03)):
        t = math.radians(deg)
        u, v = x * math.sin(t) - y * math.cos(t), x * math.cos(t) + y * math.sin(t)
        big = draw(big, ((u > -0.1) & (u < l) & (np.abs(v) < w * (1.2 - u / l * 0.7))) * 1.0, "#241a50")
    big = draw(big, (r < 0.075) * 1.0, "#d8a040")
    small = big.reshape(size, k, size, k, 3).mean((1, 3))
    m = mask_circle(size, size, 0.5, 0.5, 0.385)
    return draw(img, m, small)


def rose_compass(size=64):
    """Round inlay with a sixteen-pointed star, cut out."""
    img = np.zeros((size, size, 4), np.float32)
    img = draw(img, mask_circle(size, size, 0.5, 0.5, 0.49), "#e2ae4e")
    img = draw(img, mask_circle(size, size, 0.5, 0.5, 0.455), "#6a4414")
    img = draw(img, mask_circle(size, size, 0.5, 0.5, 0.44), enamel(size, size, NAVY, 3))
    img[..., :3] = compass(img, 0.5, 0.5, 0.33, "#b8842c", "#7a5018", 8, math.pi / 8, 0.42)[..., :3]
    img[..., :3] = compass(img, 0.5, 0.5, 0.37, "#e8bc58", "#a87424", 4, math.pi / 4, 0.3)[..., :3]
    img[..., :3] = compass(img, 0.5, 0.5, 0.43, PALE, "#cc9030", 4, 0.0, 0.24)[..., :3]
    img[..., 3] = (img[..., 3] > 0.5) * 1.0
    return img


def socket(size=32):
    """Ring on the star chart where a star switch goes."""
    img = np.zeros((size, size, 4), np.float32)
    img = draw(img, mask_circle(size, size, 0.5, 0.5, 0.48), "#8a5c1c")
    img = draw(img, mask_circle(size, size, 0.5, 0.5, 0.44), "#f0c868")
    img = draw(img, mask_circle(size, size, 0.5, 0.5, 0.34), "#0e1a4c")
    img[..., :3] = draw(img[..., :3], star_mask(size, size, 0.5, 0.52, 0.27, 0.45, 5), "#5870c8")
    img[..., 3] = (img[..., 3] > 0.5) * 1.0
    return img


def crater_floor(size=64):
    """Dark basalt with a pale central peak, for lying in a crater (fit)."""
    x, y = grid(size, size)
    r = np.hypot(x * 2 - 1, y * 2 - 1)
    img = shade(moondust(size, size), 0.62 + 0.3 * np.clip(r, 0, 1) ** 2)
    img = draw(img, np.clip((0.2 - r) * 9, 0, 1), "#a8a6b8", 0.7)
    return np.clip(img * rgb("#d8d8f8") * 1.05, 0, 1)


def carpet(w=32, h=32):
    """Runner of the grand stairs: u across. Crimson with a gold hem."""
    img = shade(solid(w, h, "#a01c34"), 0.86 + 0.24 * noise(w, h, 16, 2, cells_y=16))
    x, _ = grid(w, h)
    for a, b, c in ((0.0, 0.05, "#6a0f22"), (0.05, 0.13, "#e8b848"), (0.13, 0.16, "#6a0f22")):
        for m in ((x >= a) & (x < b), (x > 1 - b) & (x <= 1 - a)):
            img = draw(img, m * 1.0, c)
    img = draw(img, star_mask(w, h, 0.5, 0.5, 0.2, 0.42, 5), "#f0c050")
    return img


# -- the terrace -------------------------------------------------------------------------------------------------
def marble_checker(w=64, h=64):
    a = ramp(np.clip(np.abs(fbm(w, h, 3, 4, 3) - fbm(w, h, 3, 4, 9)) * 3.4, 0, 1), "#a79f94", "#dcd4c6", "#efe8da")
    b = ramp(np.clip(np.abs(fbm(w, h, 3, 4, 5) - fbm(w, h, 3, 4, 7)) * 3.0, 0, 1), "#5a74b8", "#2c3f86", "#22316c")
    x, y = grid(w, h)
    c = ((x * 2).astype(int) + (y * 2).astype(int)) % 2 == 0
    img = np.where(c[..., None], a, b)
    for i in (0, w // 2):
        img[:, i] = img[:, i] * 0.35 + rgb("#d8a848") * 0.65
        img[i, :] = img[i, :] * 0.35 + rgb("#d8a848") * 0.65
        img[:, (i - 1) % w] *= 0.72
        img[(i - 1) % h, :] *= 0.72
    return np.clip(img, 0, 1)


def ivory(w=64, h=64):
    """Blocks of warm stone."""
    return tg.bricks(w, h, "#d6c8ac", "#8c7a68", rows=4, cols=2, joint=1, seed=6, vary=0.1, bevel=0.14)


def window(w=32, h=64):
    img = shade(solid(w, h, "#c8b898"), 0.9 + 0.2 * noise(w, h, 8, 3))
    hole = np.maximum(mask_rect(w, h, 0.16, 0.28, 0.84, 0.93), mask_circle(w, h, 0.5, 0.28, 0.34))
    rim = np.maximum(mask_rect(w, h, 0.08, 0.28, 0.92, 0.97), mask_circle(w, h, 0.5, 0.28, 0.42))
    img = draw(img, rim, "#b07c30")
    x, y = grid(w, h)
    glow = np.clip(1.1 - np.hypot((x - 0.5) * 1.1, (y - 0.62) * 1.1), 0, 1)
    img = draw(img, hole, ramp(glow, "#a04810", "#f09020", "#ffd860", "#fff6c0"))
    for m in (np.abs(x - 0.5) < 0.035, np.abs(y - 0.45) < 0.018, np.abs(y - 0.68) < 0.018):
        img = draw(img, (m * hole), "#6a4018")
    return img


def copper(w=64, h=64):
    """Dome plates: verdigris over copper with ribs. u goes round."""
    n = fbm(w, h, 4, 4, 2)
    img = ramp(n, "#2f7f86", "#4aa8a0", "#7fd0b8")
    x, y = grid(w, h)
    img = shade(img, 0.8 + 0.3 * np.sin(((x * 2) % 1) * math.pi))
    seam = np.abs((x * 2) % 1 - 0.0) < 0.05
    img = draw(img, seam * 1.0, "#1c4f58")
    row = np.abs((y * 2) % 1 - 0.02) < 0.03
    return draw(img, row * 1.0, "#1f5a62", 0.7)


# -- planets -----------------------------------------------------------------------------------------------------
def moss(w=64, h=64):
    n = 0.5 * fbm(w, h, 6, 4, 1) + 0.5 * noise(w, h, 24, 6)
    img = ramp((n - n.min()) / np.ptp(n), "#1c6a3c", "#38a044", "#74cc4a")
    rng = np.random.default_rng(3)
    for i in range(9):
        x, y = rng.random(), rng.random()
        c = ("#fff2b8", "#ffc8e0", "#ffffff")[i % 3]
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                img = draw(img, mask_circle(w, h, x + dx, y + dy, 0.017), c)
    return img


def moss_side(w=64, h=64):
    """Grass that hangs over earthy green rock. v up: the grass is at the top of the image."""
    img = shade(tg.cobble(w, h, "#5a7a52", "#2c4434", 14, 4), 0.95)
    x, y = grid(w, h)
    drip = 0.24 + 0.13 * noise(w, 1, 8, 4, cells_y=1)[0] + 0.05 * noise(w, 1, 20, 9, cells_y=1)[0]
    img = draw(img, np.clip((drip + 0.06 - y) * h, 0, 1), "#17402c", 0.7)
    return draw(img, np.clip((drip - y) * h, 0, 1), ramp(fbm(w, h, 8, 3, 3), "#2a8040", "#7cd250"))


def bands(stops, w=32, h=64, seed=0, wobble=0.05):
    """Latitude stripes for the underside of a planet, with a wavy border. u goes round (tiles), v is latitude."""
    x, y = grid(w, h)
    wave = (fbm(w, h, 3, 3, seed) - 0.5) * wobble * 2
    img = ramp(np.clip(y + wave, 0, 1), *stops)
    return shade(img, 0.93 + 0.14 * fbm(w, h, 6, 3, seed + 5))


def sand(w=64, h=64):
    x, y = grid(w, h)
    wob = (fbm(w, h, 3, 3, 2) - 0.5) * 1.2
    rip = 0.5 + 0.5 * np.sin((y * 6 + wob) * TAU)
    t = 0.24 + 0.4 * rip + 0.36 * fbm(w, h, 8, 3, 8)
    return ramp(np.clip(t, 0, 1), "#b04a22", "#d8743a", "#f0a05a")


def strata(w=64, h=64):
    """Layers of red rock, v up."""
    x, y = grid(w, h)
    wave = (fbm(w, h, 2, 3, 5) - 0.5) * 0.05
    v = (y + wave) % 1
    cols = ["#c8582c", "#e08a4a", "#a83c22", "#d06a34", "#f0b878", "#b84a28", "#8a2f1e", "#d8743c"]
    edges = [0, .14, .24, .4, .52, .6, .74, .86, 1.0]
    img = np.zeros((h, w, 3), np.float32)
    for c, a, b in zip(cols, edges, edges[1:]):
        m = (v >= a) & (v < b)
        q = np.clip((v - a) / (b - a), 0, 1)
        img = np.where(m[..., None], rgb(c) * (1.14 - 0.36 * q[..., None]), img)
    cracks = noise(w, h, 10, 7, cells_y=3) > 0.86
    img = np.where(cracks[..., None], img * 0.72, img)
    return np.clip(shade(img, 0.9 + 0.2 * fbm(w, h, 10, 2, 4)), 0, 1)


def snow(w=64, h=64):
    t = 0.6 * fbm(w, h, 3, 3, 1) + 0.4 * fbm(w, h, 12, 2, 6)
    img = ramp(t, "#a8c8f0", "#dcecff", "#ffffff")
    rng = np.random.default_rng(4)
    for _ in range(16):
        img[rng.integers(h), rng.integers(w)] = rgb("#ffffff")
    return img


def ice(w=64, h=64):
    """Frozen lake: white cracks in deep blue, tileable."""
    base = ramp(fbm(w, h, 3, 4, 3), "#3f8fdc", "#7cc4f4", "#b8ecff")
    vein = np.abs(fbm(w, h, 4, 3, 8) - 0.5)
    img = mix(base, solid(w, h, "#f4ffff"), np.clip(1 - vein * 26, 0, 1) * 0.85)
    glint = np.clip(noise(w, h, 5, 12) - 0.72, 0, 1) * 2.2
    return np.clip(mix(img, solid(w, h, "#ffffff"), glint), 0, 1)


def crystal(w=32, h=64):
    x, y = grid(w, h)
    img = ramp(y, "#f0feff", "#a0e4ff", "#4a9ce8", "#2c58b8")
    f = np.clip(0.75 + 0.6 * np.abs(((x + y * 0.4) * 2) % 1 - 0.5), 0, 1.25)
    return np.clip(shade(img, f), 0, 1)


def ice_side(w=64, h=64):
    """Snow that hangs over blue ice, with icicles. v up."""
    x, y = grid(w, h)
    col = noise(w, h, 12, 3, cells_y=2)
    img = ramp(np.clip(0.75 * col + 0.35 * (1 - y), 0, 1), "#2f66b4", "#5ea4e4", "#a8dcfa")
    k = 8
    saw = np.abs((x * k) % 1 - 0.5) * 2
    big = 0.16 + 0.2 * (1 - saw) * (0.45 + 0.55 * noise(w, 1, 8, 5, cells_y=1)[0])
    img = draw(img, np.clip((big + 0.05 - y) * h, 0, 1), "#244f96", 0.55)
    return draw(img, np.clip((big - y) * h, 0, 1), snow(w, h))


def moondust(w=64, h=64):
    t = 0.55 * fbm(w, h, 3, 4, 2) + 0.45 * fbm(w, h, 10, 3, 9)
    img = ramp(t, "#77788c", "#a4a4b2", "#cfcdd2")
    rng = np.random.default_rng(8)
    for _ in range(10):
        x, y, r = rng.random(), rng.random(), 0.018 + 0.035 * rng.random()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                img = draw(img, mask_circle(w, h, x + dx + r * 0.4, y + dy + r * 0.4, r), "#dcdae0", 0.8)
                img = draw(img, mask_circle(w, h, x + dx, y + dy, r), "#6c6c84", 0.9)
    return img


def moon_rock(w=64, h=64):
    return shade(tg.cobble(w, h, "#8e8ea2", "#4c4c66", 12, 9, 0.22), 1.0)


def gas(w=64, h=64):
    """Stripes of the ringed planet with swirls. u goes round, v up."""
    x, y = grid(w, h)
    wob = 0.035 * np.sin(x * TAU * 2 + 6 * np.sin(y * TAU)) + (fbm(w, h, 3, 3, 4) - 0.5) * 0.07
    img = ramp((y + wob) % 1, "#f6d8a0", "#e8a860", "#d47c58", "#f0c890", "#b8709c", "#e0a0a8", "#f8e4b8", "#eab870", "#f6d8a0")
    d = np.hypot((x - 0.62) * 1.0, (y - 0.46) * 1.9)
    img = draw(img, np.clip(1.5 - np.abs(d - 0.13) * 28, 0, 1), "#fff0d0", 0.7)
    img = draw(img, np.clip((0.105 - d) * 30, 0, 1), "#c05848", 0.85)
    return shade(img, 0.94 + 0.12 * fbm(w, h, 8, 2, 6))


def ring_top(c0, c1, c2, w=64, h=64, seed=0):
    """Fine grooves of a ring: u goes round, v across."""
    _, y = grid(w, h)
    line = noise(1, h, 1, seed, cells_y=20)[:, :1] * 0.7 + noise(1, h, 1, seed + 3, cells_y=9)[:, :1] * 0.5
    t = np.clip(line * np.ones((1, w)) + 0.14 * (fbm(w, h, 6, 3, seed + 1) - 0.5), 0, 1)
    img = ramp(t, c0, c1, c2)
    rng = np.random.default_rng(seed + 9)
    for _ in range(22):
        xx, yy = rng.integers(w), rng.integers(h)
        img[yy, xx] = np.minimum(1, img[yy, xx] * 1.25 + 0.12)
    e = np.minimum(y, 1 - y)
    img = np.where((e < 0.05)[..., None], rgb("#ffe8b0") * 0.96, img)
    return np.where(((e >= 0.05) & (e < 0.08))[..., None], img * 0.6, img)


def rock(w=64, h=64, a="#4c3f5e", b="#8a7496", c="#b9a2b8"):
    """Asteroid: dark violet stone with specks of gold."""
    t = 0.6 * fbm(w, h, 4, 4, 5) + 0.4 * fbm(w, h, 12, 2, 2)
    img = shade(ramp(t, a, b, c), tg.emboss(fbm(w, h, 6, 3, 11), 1.6))
    rng = np.random.default_rng(6)
    for _ in range(7):
        img = draw(img, mask_circle(w, h, rng.random(), rng.random(), 0.022), "#ffd870", 0.9)
    return img


def mushroom(w=64, h=64):
    return tg.dots(w, h, "#d8386c", "#fff4e0", 3, 0.27)


# -- the sun -----------------------------------------------------------------------------------------------------
def sun_gold(w=32, h=32):
    return ramp(np.clip(0.2 + 0.8 * fbm(w, h, 3, 4, 7), 0, 1), "#f08a14", "#ffb428", "#ffd850", "#fff2a0")


RIM = "#ea8210"                                                # colour of the sun's face at its edge


def sun_face(size=127, mood="awake"):
    """Friendly brass face: cheeks, nose, a smile, and the tall black eyes that stars have in this world.
    mood: awake, blink, laugh or gasp."""
    k = 4
    n = size * k
    x, y = grid(n, n)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    img = ramp(np.clip(r, 0, 1), (0, "#fff0a0"), (0.45, "#ffd550"), (0.8, "#fbac26"), (0.97, RIM), (1.0, RIM))
    el = lambda cx, cy, rx, ry: np.hypot((x - cx) / rx, (y - cy) / ry)
    soft = lambda d, a, b: np.clip((b - d) / (b - a), 0, 1)
    brow_y = {"awake": -0.32, "blink": -0.30, "laugh": -0.36, "gasp": -0.42}[mood]
    for s in (-1, 1):
        img = draw(img, soft(el(0.52 * s, 0.24, 0.27, 0.22), 0.2, 1.0), "#ff7a3c", 0.9 if mood == "laugh" else 0.75)       # cheeks
        img = draw(img, soft(el(0.50 * s, 0.17, 0.13, 0.08), 0.1, 1.0), "#ffd8a0", 0.5)
        if mood in ("awake", "gasp"):
            ry = 0.24 if mood == "awake" else 0.27
            img = draw(img, soft(el(0.25 * s, -0.16, 0.135, ry + 0.03), 0.93, 1.0), "#a04c0c", 0.55)    # socket
            img = draw(img, soft(el(0.25 * s, -0.16, 0.105, ry), 0.96, 1.0), "#140a14")          # eye
            img = draw(img, soft(el(0.225 * s + 0.012, -0.27, 0.042, 0.075), 0.9, 1.0), "#ffffff")
            img = draw(img, soft(el(0.27 * s, -0.06, 0.05, 0.035), 0.6, 1.0), "#5a4a80", 0.7)
        elif mood == "blink":                                   # lids with lashes below
            img = draw(img, soft(el(0.25 * s, -0.16, 0.14, 0.26), 0.9, 1.0), "#f2a838", 0.9)
            arc = np.abs(el(0.25 * s, -0.19, 0.125, 0.12) - 1.0)
            img = draw(img, soft(arc, 0.12, 0.24) * (y > -0.17), "#3a1408")
        else:                                                   # laughing: two arches
            arc = np.abs(el(0.25 * s, -0.06, 0.135, 0.17) - 1.0)
            img = draw(img, soft(arc, 0.14, 0.24) * (y < -0.06), "#2a0c08")
        brow = np.abs(el(0.27 * s, brow_y, 0.23, 0.2) - 1.0)
        img = draw(img, soft(brow, 0.09, 0.16) * (y < brow_y - 0.10), "#c8640c", 0.9)
    img = draw(img, soft(el(0.0, 0.12, 0.12, 0.10), 0.7, 1.05), "#e88018", 0.8)                 # nose
    img = draw(img, soft(el(-0.01, 0.095, 0.095, 0.075), 0.3, 1.0), "#ffe890")
    if mood == "gasp":
        img = draw(img, soft(el(0.0, 0.50, 0.17, 0.21), 0.94, 1.04), "#a8480c")
        img = draw(img, soft(el(0.0, 0.50, 0.135, 0.175), 0.94, 1.02), "#7a1420")
        img = draw(img, soft(el(0.0, 0.62, 0.09, 0.07), 0.7, 1.05), "#f06858")
    else:
        w, d, top = (0.42, 0.42, 0.33) if mood == "laugh" else (0.36, 0.34, 0.355)
        mouth = np.abs(el(0.0, 0.18, w, d) - 1.0)
        inside = (el(0.0, 0.18, w, d) < 1.0) & (y > top)
        half = w * math.sqrt(max(0.0, 1 - ((top - 0.18) / d) ** 2))
        img = draw(img, soft(np.where(y > 0.30, mouth, 9), 0.08, 0.16), "#a8480c", 0.9)
        img = draw(img, inside * 1.0, "#7a1420")
        if mood == "laugh":
            img = draw(img, inside * (y < top + 0.07) * (np.abs(x) < half - 0.03) * 1.0, "#fff8e8")
        img = draw(img, inside * soft(el(0.0, 0.18 + d * 1.1, w * 0.56, d * 0.36), 0.8, 1.05), "#f06858")
        img = draw(img, (np.abs(y - top) < 0.012) * (np.abs(x) < half) * 1.0, "#a8480c")
    return img.reshape(size, k, size, k, 3).mean((1, 3)).astype(np.float32)


def sun_back(size=127):
    """The far side: tongues of flame that curl round a slow whirl, the colour of the face at the rim."""
    k = 3
    n = size * k
    x, y = grid(n, n)
    x, y = x * 2 - 1, y * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(y, x)
    twist = a + 2.6 * (1 - np.clip(r, 0, 1)) + 0.25 * np.sin(r * 14)
    f = 0.5 + 0.5 * np.cos(twist * 7)
    img = ramp(np.clip(0.16 + 0.62 * f + 0.4 * (0.5 - r), 0, 1), "#c4500a", "#ea8210", "#ffb428", "#ffe070")
    img = mix(img, solid(n, n, "#fff0a0"), np.clip(1 - r / 0.16, 0, 1))
    img = mix(img, solid(n, n, RIM), np.clip((r - 0.74) / 0.24, 0, 1))
    return img.reshape(size, k, size, k, 3).mean((1, 3)).astype(np.float32)


def halo(size=64, rays=16):
    """Glow with long and short rays (RGBA)."""
    x, y = grid(size, size)
    x, y = x * 2 - 1, y * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(x, y)
    beam = 0.5 + 0.5 * np.cos(a * rays / 2)
    beam2 = 0.5 + 0.5 * np.cos(a * rays / 2 + math.pi)
    g = np.clip(1 - r, 0, 1)
    al = 0.62 * g ** 1.3 + 0.75 * beam ** 5 * np.clip(1 - r, 0, 1) ** 0.75 + 0.6 * beam2 ** 7 * np.clip(0.8 - r, 0, 1) ** 0.8
    return tg.with_alpha(ramp(np.clip(r, 0, 1), "#fff8d0", "#ffdc70", "#ff9a30", "#ff7030"), np.clip(al, 0, 1) * (r < 0.99))


def spark(size=32):
    """Soft light with a small cross of rays: sparks, embers, trails."""
    x, y = grid(size, size)
    x, y = np.abs(x * 2 - 1), np.abs(y * 2 - 1)
    r = np.hypot(x, y)
    cross = np.clip(1 - r, 0, 1) * np.clip(1 - np.minimum(x, y) * 9, 0, 1)
    al = np.clip(1 - r * 1.15, 0, 1) ** 1.7 + 0.8 * cross
    return tg.with_alpha(ramp(np.clip(r * 1.3, 0, 1), "#ffffff", "#fff2a0", "#ffb040", "#ff7828"), np.clip(al, 0, 1) * (r < 0.99))


def beam(w=32, h=8):
    """Light to both sides of a line that runs from top to bottom."""
    x, _ = grid(w, h)
    d = np.abs(x * 2 - 1)
    return tg.with_alpha(ramp(np.clip(d, 0, 1), "#fff6c0", "#ffd860", "#ff9a40"), np.clip(1 - d * 1.05, 0, 1) ** 1.6)


def target_mark(size=64):
    """Hot shadow of a falling meteor: dark disc, glowing ring."""
    x, y = grid(size, size)
    r = np.hypot(x * 2 - 1, y * 2 - 1)
    ring = np.clip(1 - np.abs(r - 0.8) * 9, 0, 1)
    img = mix(solid(size, size, "#1a0610"), solid(size, size, "#ff7a28"), ring)
    img = mix(img, solid(size, size, "#ffe080"), np.clip(1 - np.abs(r - 0.8) * 22, 0, 1))
    return tg.with_alpha(img, np.where(r < 0.95, np.clip(0.55 * (r < 0.8) + ring, 0, 1), 0))


def lamp(w=32, h=32):
    return tg.glow(w, h, "#ffd070", 1.6)


# -- star chart --------------------------------------------------------------------------------------------------
def chart(size=127):
    """Glass map of the sky: rings, spokes and faint figures. The seven switches of the constellation lie on top."""
    k = 3
    n = size * k
    x, y = grid(n, n)
    x, y = x * 2 - 1, y * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(x, -y)
    img = ramp(np.clip(r + 0.18 * (fbm(n, n, 4, 4, 3) - 0.5), 0, 1), "#2a4aa8", "#1c2f80", "#101c58")
    milky = np.clip(1 - np.abs(x * 0.5 + y * 0.85 + 0.25 * (fbm(n, n, 3, 4, 8) - 0.5)) * 3.2, 0, 1)
    img = mix(img, solid(n, n, "#7a86e0"), milky * 0.4)
    line = lambda d, w: np.clip((w - np.abs(d)) / 0.006 + 0.5, 0, 1)
    for q in (0.3, 0.6, 0.88):
        img = draw(img, line(r - q, 0.006), "#8fb0f0", 0.8)
    for i in range(12):
        t = (a / TAU * 12 + 0.5) % 1 - 0.5
    img = draw(img, line(t * r * TAU / 12, 0.004) * (r > 0.1) * (r < 0.88), "#7c9ce4", 0.6)
    ticks = np.abs((a / TAU * 60 + 0.5) % 1 - 0.5) * r * TAU / 60
    img = draw(img, (ticks < 0.008) * (r > 0.9) * (r < 0.955), "#f0d080", 0.95)
    img = draw(img, line(r - 0.965, 0.012), "#e8b850")
    rng = np.random.default_rng(12)
    for _ in range(70):
        px, py = rng.random(2) * 1.7 - 0.85
        d = np.hypot(x - px, y - py)
        img = draw(img, np.clip((0.008 + 0.008 * rng.random() - d) / 0.006, 0, 1), "#eaf4ff", 0.5 + 0.5 * rng.random())
    return img.reshape(size, k, size, k, 3).mean((1, 3)).astype(np.float32)


def quarters(img):
    """Splits a square picture of 127 pixels into its top left, top right, bottom left and bottom right. They share the
    middle row and column, so that no seam shows (use QUV for the texture coordinates)."""
    assert img.shape[0] == 127
    return img[:64, :64], img[:64, 63:], img[63:, :64], img[63:, 63:]


def quv(t):
    """0..1 across a quarter -> 0..1 of its texture, from pixel centre to pixel centre."""
    return (0.5 + 63 * min(1.0, max(0.0, t))) / 64


# -- the core (area 2) -------------------------------------------------------------------------------------------
def core_wall(w=64, h=64, window=False):
    """Plum enamel in a brass frame, with a pale clockwork drawn on it, or with an amber window."""
    x, y = grid(w, h)
    img = ramp(np.clip(0.15 + 0.55 * (1 - y) + 0.5 * (fbm(w, h, 2, 3, 6) - 0.5), 0, 1), "#160f34", "#241a52", "#33267a")
    if window:
        g = np.clip(1.15 - np.hypot((x - 0.5) * 1.5, (y - 0.5) * 1.1), 0, 1)
        img = draw(img, mask_rect(w, h, 0.2, 0.09, 0.8, 0.91, 0.18), "#e0a03c")
        img = draw(img, mask_rect(w, h, 0.225, 0.11, 0.775, 0.89, 0.16), "#5a3010")
        img = draw(img, mask_rect(w, h, 0.25, 0.135, 0.75, 0.865, 0.14), ramp(g, "#5a1c10", "#a8481c", "#d88a30", "#f0b858"))
        for yy in (0.375, 0.625):
            img = draw(img, (np.abs(y - yy) < 0.02) * (np.abs(x - 0.5) < 0.25), "#5a3010")
    else:
        r, a = np.hypot((x - 0.5) * 0.64, y - 0.5), np.arctan2(x - 0.5, y - 0.5)
        teeth = 0.235 + 0.018 * np.clip(np.cos(a * 14) * 3, -1, 1)
        img = draw(img, np.clip(1 - np.abs(r - teeth) * 60, 0, 1), "#7a68c8", 0.75)
        img = draw(img, np.clip(1 - np.abs(r - 0.10) * 70, 0, 1), "#7a68c8", 0.6)
        img = draw(img, (np.abs((a / TAU * 6 + 0.5) % 1 - 0.5) * r < 0.004) * (r > 0.1) * (r < 0.22) * 1.0, "#7a68c8", 0.6)
        for px, py, q in ((0.2, 0.14, 0.05), (0.8, 0.14, 0.05), (0.2, 0.86, 0.05), (0.8, 0.86, 0.05)):
            img = draw(img, star_mask(w, h, px, py, q, 0.4, 4), "#e8c060")
    e = np.minimum(x, 1 - x)
    img = draw(img, (e < 0.075) * 1.0, sheen(np.interp(e / 0.075, [0, 0.25, 0.45, 0.8, 1], [0.35, 0.95, 0.7, 0.45, 0.12]), w, h, 3))
    v = np.minimum(y, 1 - y)
    img = draw(img, (v < 0.045) * 1.0, sheen(np.interp(v / 0.045, [0, 0.5, 1], [0.3, 0.85, 0.15]), w, h, 4))
    for px in (3, 61):
        for py in (6, 32, 58):
            img = rivet(img, px, py, 1.6, "#ffe28c")
    return img


def core_under(w=32, h=64):
    """The underside of what hangs in the sun: plum enamel between gold ribs."""
    img = core_wall(64, 128)[::2, ::2][:h, :w].copy()
    x, y = grid(w, h)
    base = ramp(np.clip(0.25 + 0.5 * y + 0.2 * (fbm(w, h, 4, 3, 5) - 0.5), 0, 1), "#24123c", "#3c1e60", "#5a2c80")
    img = draw(base, 1 - mask_rect(w, h, 0.12, 0.05, 0.88, 0.95, 0.10), brass(w, h, 4))
    img = draw(img, mask_rect(w, h, 0.12, 0.05, 0.88, 0.95, 0.10) - mask_rect(w, h, 0.17, 0.07, 0.86, 0.94, 0.09), "#140820", 0.8)
    for py in (0.25, 0.5, 0.75):
        img = draw(img, np.clip(1.6 - np.hypot((x - 0.5) * w, (y - py) * h) / 2.2, 0, 1), "#ffce5c")
    return img


def piston(w=32, h=32):
    """A polished rod with a ring round it."""
    x, y = grid(w, h)
    t = 0.40 + 0.34 * np.sin(x * TAU * 2) + 0.12 * np.sin(x * TAU * 5 + 1)
    img = sheen(np.clip(t, 0, 1), w, h, 3, 0.02)
    ring = (y < 0.22).astype(float)
    return draw(img, ring, moulding(w, h)[np.clip((np.arange(h) / 0.22).astype(int), 0, h - 1)])


def core_dome(w=64, h=64):
    """Inside of the sun's shell: tongues of light that climb to the crown's shaft. v up."""
    x, y = grid(w, h)
    wob = 0.12 * np.sin(y * 7) + 0.05 * np.sin(y * 15 + 1)
    f = 0.5 + 0.5 * np.cos((x + wob) * TAU)
    f2 = 0.5 + 0.5 * np.cos((x * 2 - wob * 1.6 + 0.25) * TAU)
    t = np.clip(0.62 * f + 0.25 * f2 + 0.55 * (0.5 - y), 0, 1)
    return ramp(t, "#4a1440", "#8a2438", "#d0501c", "#f59a28", "#ffe078")


def net(size=32):
    """Knotted rope net, cut out."""
    k = 4
    x, y = grid(size * k, size * k)
    u, v = (x + y) % 0.5, (x - y) % 0.5
    d = np.minimum(np.minimum(u, 0.5 - u), np.minimum(v, 0.5 - v)) / math.sqrt(2)
    knot = np.hypot(np.minimum(u, 0.5 - u), np.minimum(v, 0.5 - v)) < 0.085
    twist = 0.82 + 0.18 * np.sin((x + 0.3 * y) * TAU * 10)
    big = np.dstack([np.clip(rgb("#f0d898") * twist[..., None] * (1 - 0.25 * knot[..., None]), 0, 1), ((d < 0.036) | knot) * 1.0])
    img = big.reshape(size, k, size, k, 4).mean((1, 3)).astype(np.float32)
    img[..., 3] = (img[..., 3] > 0.45) * 1.0
    img[..., :3] = np.where(img[..., 3:] > 0, img[..., :3], rgb("#c8a868"))
    return img


def core_glass(w=64, h=64):
    """Only the panes of the window in core_wall, to lay glowing over it."""
    img = np.zeros((h, w, 4), np.float32)
    x, y = grid(w, h)
    pane = mask_rect(w, h, 0.26, 0.145, 0.74, 0.855, 0.13) > 0.5
    pane &= (np.abs(y - 0.375) > 0.03) & (np.abs(y - 0.625) > 0.03)
    g = np.clip(1.12 - np.hypot((x - 0.5) * 1.5, (y - 0.5) * 1.05), 0, 1)
    img[..., :3] = ramp(g, "#6a2010", "#b0501c", "#d88a30", "#f4c468")
    img[..., 3] = pane
    return img


def girder(w=32, h=32):
    """Pilaster of the round room, laid round its three sides: u 0..1/4 left side, 1/4..3/4 front, then the right side.
    The front is a polished plate with rounded edges, a dark groove down the middle and a rivet on either side of it."""
    x, y = grid(w, h)
    f = np.clip((x - 0.25) / 0.5, 0, 1)
    t = 0.60 + 0.10 * np.sin((y + f * 0.4) * TAU) + 0.20 * np.clip(1 - np.abs((y + f * 0.4) % 1 - 0.35) * 7, 0, 1)
    t = np.where(np.minimum(f, 1 - f) < 0.14, np.where(f < 0.5, 0.97, 0.30), t)
    t = np.where(np.abs(f - 0.5) < 0.17, 0.42, t)
    t = np.where(np.abs(f - 0.40) < 0.05, 0.16, t)
    t = np.where(np.abs(f - 0.62) < 0.05, 0.88, t)
    side = 0.30 - 0.16 * np.abs(x - 0.5) + 0.05 * np.sin(y * TAU)
    img = sheen(np.where((x < 0.25) | (x >= 0.75), side, t), w, h, 9, 0.03)
    for py in (h * 0.25, h * 0.75):
        img = rivet(img, w * 0.5 + 0.4, py, 1.9)
    return img


def sheet_rod(w=32, h=32):
    """The brass sheet lying on its side, for rings: v goes round the rod."""
    return np.transpose(brass(h, w), (1, 0, 2)).copy()


def molten(w=32, h=32):
    return tg.water(w, h, "#d84808", "#ffe468", 4)


# -- small things ------------------------------------------------------------------------------------------------
def bulb(size=16):
    """Glass ball of a lamp: white in the middle, amber at the edge."""
    x, y = grid(size, size)
    return ramp(np.clip(np.hypot(x - 0.5, y - 0.5) * 2, 0, 1), "#ffffff", "#fff4c0", "#ffd870", "#f0a030")


def knob(size=16):
    """Brass ball on a post, lit from above."""
    x, y = grid(size, size)
    t = np.interp(y, [0, 0.18, 0.34, 0.52, 0.75, 1.0], [0.72, 1.0, 0.8, 0.5, 0.2, 0.32])
    return sheen(t, size, size, 3, 0.02)


def jewel(dark, mid, light, size=16):
    """A polished stone, lit from above."""
    x, y = grid(size, size)
    return ramp(y, (0, light), (0.16, "#ffffff"), (0.30, light), (0.52, mid), (0.80, dark), (1.0, mid))


def crystal_facet(w=32, h=64):
    """Ice, v up: pale tip, deep foot, one sharp glint."""
    x, y = grid(w, h)
    img = ramp(np.clip(y + 0.10 * (x - 0.5), 0, 1), (0, "#ffffff"), (0.22, "#dcf8ff"), (0.6, "#a4dcff"), (1.0, "#5c9cec"))
    glint = np.clip(1 - np.abs(((x + y * 0.55) % 1) - 0.42) * 14, 0, 1) + 0.6 * np.clip(1 - np.abs(((x + y * 0.55) % 1) - 0.58) * 24, 0, 1)
    return np.clip(mix(img, solid(w, h, "#ffffff"), np.clip(glint, 0, 1) * 0.8), 0, 1)


def rocket_hull(w=64, h=64):
    """Skin of the toy rocket: v up, red and white checks between riveted rings. u goes round twice."""
    x, y = grid(w, h)
    img = solid(w, h, "#f6efe0") * (0.80 + 0.26 * np.sin(np.clip((x * 2 % 1), 0, 1) * math.pi))[..., None]
    check = (y > 0.10) & (y < 0.30)
    red = ((x * 8).astype(int) + (y > 0.20)) % 2 == 0
    img = np.where((check & red)[..., None], rgb("#d02830") * (0.8 + 0.3 * np.sin((x * 2 % 1) * math.pi))[..., None], img)
    img = draw(img, (y < 0.055) * 1.0, "#c02430")
    img = draw(img, (y > 0.90) * 1.0, "#c02430")
    for yy in (0.08, 0.32, 0.62, 0.885):
        img = draw(img, (np.abs(y - yy) < 0.012) * 1.0, "#6a5c70")
    img = draw(img, (np.abs((x * 2) % 1 - 0.5) < 0.012) * (y > 0.33) * (y < 0.88), "#a89cac", 0.8)
    for i in range(8):
        img = rivet(img, 4 + 8 * i, int(0.355 * h), 1.0, "#d8d0dc")
        img = rivet(img, 4 + 8 * i, int(0.86 * h), 1.0, "#d8d0dc")
    return np.clip(img, 0, 1).astype(np.float32)


def fin(w=32, h=32):
    x, y = grid(w, h)
    img = ramp(np.clip(0.3 + 0.6 * (1 - y) + 0.15 * np.sin(x * 9), 0, 1), "#7a1420", "#c8242c", "#f0564a")
    for i in range(3):
        img = rivet(img, 6 + 10 * i, h - 5, 1.2, "#ffd0b0")
    return img


def cactus_skin(w=32, h=32):
    """Ribs with a light back and tufts of thorns."""
    x, y = grid(w, h)
    r = (x * 2) % 1
    img = ramp(np.interp(r, [0, 0.12, 0.5, 0.88, 1], [0.0, 0.35, 1.0, 0.35, 0.0]) * 0.86 + 0.10 * noise(w, h, 8, 3), "#0e4434", "#2c8a4c", "#6cc860", "#a8e078")
    for i in range(2):
        for j in range(2):
            px, py = 8 + 16 * i, 6 + 16 * j + 8 * i
            for dx, dy in ((0, 0), (-1, -1), (1, -1), (-2, 1), (2, 1)):
                img[(py + dy) % h, (px + dx) % w] = rgb("#fff4c8") if (dx, dy) != (0, 0) else rgb("#f0c060")
    return img


def stem_skin(w=32, h=32):
    x, y = grid(w, h)
    t = 0.6 + 0.24 * np.sin(x * TAU * 4) * (0.5 + 0.5 * noise(w, h, 8, 2)) + 0.14 * (1 - y)
    return ramp(np.clip(t, 0, 1), "#c0a07c", "#efe0bc", "#fffaea")


def cheese(w=64, h=64):
    """Golden cheese with holes that have a lit edge and a dark inside (tiles)."""
    img = ramp(fbm(w, h, 4, 3, 4), "#e8a828", "#ffc83c", "#ffe884")
    for cx, cy, r in ((0.24, 0.3, 0.15), (0.72, 0.2, 0.08), (0.66, 0.68, 0.18), (0.2, 0.78, 0.09), (0.92, 0.46, 0.06), (0.42, 0.55, 0.05)):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                img = draw(img, mask_circle(w, h, cx + dx + 0.012, cy + dy + 0.02, r * 1.1), "#fff4b0")
                img = draw(img, mask_circle(w, h, cx + dx, cy + dy, r), "#a8640c")
                img = draw(img, mask_circle(w, h, cx + dx + r * 0.10, cy + dy + r * 0.22, r * 0.8), "#d08c1c")
    return img


def rose(w=32, h=64):
    """The rose, cut out: it always turns to whoever looks at it."""
    k = 4
    W, H = w * k, h * k
    x, y = grid(W, H)
    img = np.zeros((H, W, 4), np.float32)
    u, v = (x - 0.5) * 32, (1 - y) * 64                          # in pixels, v from the ground
    bend = 1.6 * np.sin(v * 0.10)
    lay = lambda m, c: img.__setitem__(Ellipsis, np.where((m > 0.5)[..., None], np.dstack([np.broadcast_to(c, (H, W, 3)) if np.ndim(c) == 1 else c, np.ones((H, W))]), img))
    lay((np.abs(u - bend) < 1.5) & (v < 40), rgb("#1c6a34"))
    lay((np.abs(u - bend + 0.5) < 0.6) & (v < 40), rgb("#58b050"))
    for s, y0, tilt in ((1, 14, 0.5), (-1, 21, 0.62), (1, 29, 0.55)):   # leaves
        a, b = (u * s - 7.0), (v - y0 - 3.2 - (u * s) * tilt)
        d = np.hypot(a / 6.8, b / 3.4)
        lay((d < 1) & (u * s > 0.6), rgb("#17582c"))
        lay((d < 0.8) & (u * s > 0.6), ramp(np.clip(0.5 + b / 6, 0, 1), "#2c8a3c", "#7ccc5c"))
    for s in (-1, 1):                                            # sepals
        lay(np.hypot((u - s * 4 - bend) / 5, (v - 40) / 2.4) < 1, rgb("#2c7a38"))
    for cx, cy, rx, ry, c0, c1 in ((0, 49, 11.5, 11, "#6a0820", "#a8102c"), (-5.6, 47.5, 7.2, 8.5, "#a01028", "#e03048"), (5.6, 47.5, 7.2, 8.5, "#901028", "#d42840"),
                                   (0, 45.5, 7.8, 7.0, "#c01c34", "#ff5a64"), (-2.6, 53, 6.4, 5.0, "#a01028", "#f04458"), (3.2, 53.6, 5.6, 4.4, "#80081c", "#d02c40")):
        d = np.hypot((u - cx - bend * 0.4) / rx, (v - cy) / ry)
        lay(d < 1, rgb(c0) * 0.55)
        lay(d < 0.9, ramp(np.clip(0.45 + (v - cy) / (2 * ry) + 0.12, 0, 1), c0, c1))
    sw = np.hypot(u - 0.2, (v - 53) * 1.3)
    lay((np.abs(sw - 2.6) < 0.55) & (v > 51), rgb("#ff9a98"))
    lay(sw < 1.0, rgb("#5a0418"))
    small = img.reshape(h, k, w, k, 4)
    al = small[..., 3].mean((1, 3))
    col = (small[..., :3] * small[..., 3:]).sum((1, 3)) / np.maximum(small[..., 3:].sum((1, 3)), 1e-3)
    return np.dstack([np.where((al > 0.02)[..., None], col, rgb("#6a0820")), (al > 0.45) * 1.0]).astype(np.float32)


def moon_phase(k, w=64, h=64):
    """Panel of a chime box: blue enamel in brass, the moon as a crescent, half or full (k = 0, 1, 2)."""
    img = brass_plate(w, h, 8)
    img = draw(img, mask_rect(w, h, 0.11, 0.11, 0.89, 0.89, 0.10), "#3c1e0c")
    img = draw(img, mask_rect(w, h, 0.135, 0.135, 0.875, 0.875, 0.09), enamel(w, h, "#1c2c74", 3))
    for px, py in ((0.24, 0.26), (0.77, 0.3), (0.25, 0.76), (0.74, 0.77)):
        img = draw(img, star_mask(w, h, px, py, 0.055, 0.4, 4), "#ffe48a")
    x, y = grid(w, h)
    u, v = (x - 0.5) / 0.27, (y - 0.5) / 0.27
    disc_ = np.clip((1 - np.hypot(u, v)) * 9, 0, 1)
    img = draw(img, disc_, "#2c3c8c")
    edge_ = np.sqrt(np.clip(1 - v * v, 0, 1)) * (0.52, 0.0, -1.0)[k]
    img = draw(img, disc_ * np.clip((u - edge_) * 9 + 0.5, 0, 1), ramp(fbm(w, h, 5, 3, 7), "#e0c878", "#fff2c0", "#ffffff"))
    return img


def chevron(size=32, back="#b0202c", arrow="#ffd860"):
    """Arrow inlay that points up the picture, cut out."""
    img = np.zeros((size, size, 4), np.float32)
    v = lambda dy, t: [(0.08, 0.62 + dy), (0.5, 0.16 + dy), (0.92, 0.62 + dy), (0.92, 0.62 + dy + t), (0.5, 0.16 + dy + t), (0.08, 0.62 + dy + t)]
    img = draw(img, mask_poly(size, size, v(-0.04, 0.38)), "#5a3410")
    img = draw(img, mask_poly(size, size, v(0.01, 0.28)), arrow)
    img = draw(img, mask_poly(size, size, v(0.17, 0.10)), "#fff4c0")
    img[..., 3] = (img[..., 3] > 0.5) * 1.0
    return img


def launch_star(size=64):
    """Floor plate of a launch star: rings that glow, a five-pointed star."""
    x, y = grid(size, size)
    r = np.hypot(x * 2 - 1, y * 2 - 1)
    img = np.zeros((size, size, 4), np.float32)
    img[..., :3] = ramp(np.clip(r, 0, 1), "#3050d0", "#2438a0", "#141c5c")
    img[..., :3] = draw(img[..., :3], np.clip(1 - np.abs(r - 0.90) * 16, 0, 1), "#ffe080")
    img[..., :3] = draw(img[..., :3], np.clip(1 - np.abs(r - 0.74) * 26, 0, 1), "#78b8ff")
    img[..., :3] = draw(img[..., :3], star_mask(size, size, 0.5, 0.5, 0.34, 0.46, 5), "#b87818")
    img[..., :3] = draw(img[..., :3], star_mask(size, size, 0.5, 0.5, 0.295, 0.46, 5), "#fff0a0")
    img[..., 3] = (r < 0.97) * 1.0
    return img


# -- sky ---------------------------------------------------------------------------------------------------------
def sky(n=504):
    """Night all round: a nebula band, stars, two spiral galaxies. Wraps from left to right."""
    x, y = grid(n, n)
    img = ramp(y, (0, "#080a26"), (0.28, "#141046"), (0.5, "#2a1a66"), (0.66, "#181448"), (1.0, "#060820"))
    wave = 0.47 + 0.13 * np.sin(x * TAU + 0.6) + 0.04 * np.sin(x * TAU * 3 + 1.0)
    a, b, c = fbm(n, n, 4, 6, 3), fbm(n, n, 5, 6, 21), fbm(n, n, 7, 5, 40)
    band = np.exp(-((y - wave) / 0.17) ** 2)
    body = np.clip(band * (0.35 + 1.1 * a) - 0.28, 0, 1)
    img = mix(img, ramp(b, "#3a2a9a", "#8a3cb0", "#e0609c", "#ffa070"), np.clip(body * 1.05, 0, 0.8))
    teal = np.clip(np.exp(-((y - wave - 0.13) / 0.13) ** 2) * c * 1.5 - 0.5, 0, 1)
    img = mix(img, solid(n, n, "#36b8c8"), teal * 0.62)
    core = np.clip(np.exp(-((y - wave) / 0.055) ** 2) * a * 1.35 - 0.42, 0, 1)
    img = mix(img, solid(n, n, "#ffe0c0"), core * 0.85)
    dust = np.clip((fbm(n, n, 6, 6, 60) - 0.56) * 4, 0, 1) * np.exp(-((y - wave + 0.02) / 0.07) ** 2)
    img = mix(img, solid(n, n, "#140c34"), dust * 0.7)
    rng = np.random.default_rng(5)
    for gx, gy, s, tilt, col in ((0.18, 0.27, 0.055, 0.5, "#ffd8f0"), (0.7, 0.72, 0.04, -0.6, "#c8e8ff"), (0.56, 0.2, 0.026, 0.9, "#fff0c8")):
        dx, dy = (x - gx + 0.5) % 1 - 0.5, y - gy
        u, v = dx * math.cos(tilt) + dy * math.sin(tilt), (-dx * math.sin(tilt) + dy * math.cos(tilt)) * 2.1
        r, t = np.hypot(u, v) / s, np.arctan2(v, u)
        arms = (0.5 + 0.5 * np.cos(2 * t - 5.0 * np.log(r + 0.12))) ** 1.5
        g = np.clip(np.exp(-r * 1.5) * (0.3 + 1.5 * arms) + np.exp(-(r * 3.4) ** 2), 0, 1)
        img = mix(img, solid(n, n, col), g * 0.85)
    cols = [rgb(q) for q in ("#ffffff", "#d8e4ff", "#fff0d0", "#ffd8c8", "#c8f0ff")]
    img = img.astype(np.float32)
    for i in range(900):
        px, py = int(rng.integers(n)), int(rng.integers(n))
        q = cols[rng.integers(5)] * (0.3 + 0.7 * rng.random() ** 2)
        img[py, px] = np.maximum(img[py, px], q)
    for i in range(60):
        px, py, q = int(rng.integers(n)), int(rng.integers(8, n - 8)), cols[rng.integers(5)]
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                f = 1.0 if dx == dy == 0 else (0.62 / abs(dx + dy) if (dx == 0 or dy == 0) and (i % 3 == 0 or abs(dx + dy) == 1) else 0.16 if abs(dx) + abs(dy) == 2 else 0)
                img[(py + dy) % n, (px + dx) % n] = np.maximum(img[(py + dy) % n, (px + dx) % n], q * f)
    return np.clip(img, 0, 1)


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1])
    tg.sheet(out, [brass(), brass_plate(), moulding(), gear_plate(), walnut(), panel_side(), dial(), star_field(), numeral("VIII")[..., :3],
                   rail(), truss(), carpet(), marble_checker(), ivory(), window(), copper(), moss(), moss_side(), sand(), strata(), snow(), ice(),
                   crystal(), ice_side(), moondust(), moon_rock(), gas(), ring_top("#8a6a50", "#d8b888", "#f8e8c0"), rock(), mushroom(), sun_gold(),
                   core_wall(), gear_plate(hot=True), core_wall(window=True), core_dome(), molten(), shine_map(), bulb(), knob(), crystal_facet(), rocket_hull(), fin(),
                   cactus_skin(), stem_skin(), cheese(), rose(), moon_phase(0), moon_phase(1), moon_phase(2), chevron(), launch_star()], 2, 10)
    for m in ("awake", "blink", "laugh", "gasp"):
        tg.write_png(out.with_name(f"face_{m}.png"), sun_face(mood=m), 3)
    tg.write_png(out.with_name("sun_back.png"), sun_back(), 3)
    tg.write_png(out.with_name("chart.png"), chart(), 3)
