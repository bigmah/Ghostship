"""Textures, sky and materials of Windmill Hollow. Only numpy and texgen: `python3 art.py out.png` draws a contact sheet."""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "kit"))
import texgen as tg  # noqa: E402
from texgen import rgb, draw, grid, fbm, noise, ramp, mix, shade, solid, with_alpha  # noqa: E402

PURPLE = "#4a3560"  # the colour of every shadow in the valley


def rnd(seed):
    return np.random.default_rng(seed)


def down(big, w, h):
    """Averages a big RGBA picture down, colours weighted by alpha, and makes the edge hard."""
    k = big.shape[0] // h
    a = big[..., 3:4]
    s = lambda v: v.reshape(h, k, w, k, -1).mean((1, 3))
    alpha = s(a)
    col = s(big[..., :3] * a) / np.maximum(alpha, 1e-3)
    return np.dstack([col, (alpha[..., 0] > 0.45) * 1.0]).astype(np.float32)


def shrink(big, w, h):
    """The same for a picture without holes."""
    return np.clip(big, 0, 1).reshape(h, big.shape[0] // h, w, big.shape[1] // w, 3).mean((1, 3)).astype(np.float32)


def bleed(img, n=6):
    """Spreads colours into the transparent pixels, so that filtering doesn't make a dark rim."""
    img = img.copy()
    known = img[..., 3] > 0.5
    for _ in range(n):
        s, c = np.zeros(img.shape[:2] + (3,), np.float32), np.zeros(img.shape[:2], np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            k = np.roll(np.roll(known, dy, 0), dx, 1)
            s += np.roll(np.roll(img[..., :3], dy, 0), dx, 1) * k[..., None]
            c += k
        new = (~known) & (c > 0)
        img[new, :3] = s[new] / c[new][:, None]
        known |= new
    return img


# -- ground -------------------------------------------------------------------------------------------------------
MEADOW = ("#6f6a22", "#8f8a2e", "#aea03a", "#c6b24c")


def meadow(w=64, h=64, seed=3):
    n = 0.45 * fbm(w, h, w // 10, 3, seed) + 0.35 * noise(w, h, w // 2, seed + 5, cells_y=max(2, h // 5)) + 0.20 * noise(w, h, w // 2, seed + 8, cells_y=h // 2)
    img = ramp((n - n.min()) / np.ptp(n), *MEADOW)
    r, (x, y) = rnd(seed), np.meshgrid(np.arange(w) + .5, np.arange(h) + .5)
    for i in range(w * h // 90):  # single blades, light tip and dark foot
        cx, cy, l = r.random() * w, r.random() * h, 1.6 + 1.8 * r.random()
        dx, dy = (x - cx + w / 2) % w - w / 2, (y - cy + h / 2) % h - h / 2
        m = np.clip(1.0 - np.abs(dx + .25 * dy * (1 if i % 2 else -1)), 0, 1) * (np.abs(dy) < l)
        img = draw(img, m * (dy < 0), "#dcc868", .55)
        img = draw(img, m * (dy >= 0), "#5f5a1e", .45)
    return img


def scatter_leaves(img, n, seed, colors=("#d8571c", "#f0912a", "#b5301c", "#f4be45"), size=(1.6, 2.6)):
    h, w = img.shape[:2]
    r, (x, y) = rnd(seed), np.meshgrid(np.arange(w) + 0.5, np.arange(h) + 0.5)
    for i in range(n):
        cx, cy, a = r.random() * w, r.random() * h, r.random() * math.pi
        c, s = rgb(colors[r.integers(len(colors))]), size[0] + (size[1] - size[0]) * r.random()
        dx, dy = (x - cx + w / 2) % w - w / 2, (y - cy + h / 2) % h - h / 2
        u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        img = draw(img, np.clip((1 - np.hypot(u / s, v / s / 0.55)) * 2.2, 0, 1), c * 0.42, 0.55) if i % 3 == 0 else img
        img = draw(img, np.clip((1 - np.hypot((u + .4) / s, (v + .4) / s / 0.55)) * 2.2, 0, 1), c * (0.8 + 0.3 * r.random()))
    return img


def litter():
    return scatter_leaves(meadow(64, 64, 9) * 0.92, 85, 4)


def dirt(w=32, h=32, seed=5, a="#8a5a3c", b="#c99a68"):
    n = 0.6 * fbm(w, h, 5, 4, seed) + 0.4 * noise(w, h, 16, seed + 3)
    img = ramp((n - n.min()) / np.ptp(n), a, "#ad7a50", b)
    r = rnd(seed)
    for _ in range(w * h // 110):  # pebbles
        cx, cy = r.random() * w, r.random() * h
        x, y = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5)
        d = np.hypot((x - cx + w / 2) % w - w / 2, ((y - cy + h / 2) % h - h / 2) * 1.3)
        img = draw(img, np.clip(1.9 - d, 0, 1), "#6b4630", .6)
        img = draw(img, np.clip(1.5 - np.hypot((x - cx + .6 + w / 2) % w - w / 2, ((y - cy + .6 + h / 2) % h - h / 2) * 1.3), 0, 1), "#e0bd94", .9)
    return img


def road():
    """u runs across: ragged grass on both sides, two wheel ruts."""
    w, h = 64, 64
    d, g = dirt(w, h, 8), meadow(w, h, 3)
    x, y = grid(w, h)
    edge = 0.10 + 0.07 * noise(w, h, 1, 2, cells_y=8)[:, :1] + 0.03 * noise(w, h, 1, 7, cells_y=20)[:, :1]
    e2 = 0.10 + 0.07 * noise(w, h, 1, 12, cells_y=7)[:, :1] + 0.03 * noise(w, h, 1, 17, cells_y=20)[:, :1]
    blade = 0.03 * noise(w, h, 32, 6, cells_y=32)
    dist = np.minimum(x - edge, (1 - x) - e2) + blade - 0.015
    rut = np.exp(-((x - 0.33) / 0.055) ** 2) + np.exp(-((x - 0.67) / 0.055) ** 2)
    d = shade(d, 1 - 0.20 * rut + 0.05)
    d = shade(d, np.clip(0.72 + dist * 5, 0, 1))  # the grass throws a little shadow
    mid = np.exp(-((x - 0.5) / 0.05) ** 2) * (noise(w, h, 8, 21, cells_y=6) > 0.62)
    img = mix(d, g, np.clip(mid, 0, .8))
    return mix(img, g, (dist < 0.0) * 1.0)


def soil():
    """Ploughed field: rows run along v."""
    w, h = 32, 32
    x, y = grid(w, h)
    row = 0.5 + 0.5 * np.cos(x * math.tau * 2)
    n = fbm(w, h, 6, 3, 4)
    img = ramp(np.clip(0.15 + 0.62 * row + 0.45 * (n - 0.5), 0, 1), "#4a2a1c", "#7a4a2c", "#a56c40")
    return img


def stubble():
    w, h = 32, 32
    n = 0.35 * fbm(w, h, 4, 3, 2) + 0.65 * noise(w, h, 16, 5, cells_y=4)
    img = ramp((n - n.min()) / np.ptp(n), "#a9782c", "#d6a744", "#f2d174")
    return img


def rim(kind):
    """The rim of a field or a trodden place, u across from inside (clear) over full to outside (ragged)."""
    w, h = 32, 32
    base = {"stubble": stubble, "dirt": dirt}[kind]()
    x, y = grid(w, h)
    end = .60 + .22 * noise(w, h, 1, 4, cells_y=7)[:, :1] + .10 * noise(w, h, 1, 9, cells_y=16)[:, :1] + .05 * noise(w, h, 16, 6, cells_y=16)
    alpha = np.clip((end - x) * 9, 0, 1) * np.clip((x - .04) / .30, 0, 1)
    dark = {"stubble": .80, "dirt": .90}[kind]
    base = shade(base[..., :3], np.clip(dark + (end - x) * 1.6, dark, 1))  # the grass throws a little shadow
    return np.dstack([base, alpha]).astype(np.float32)


def pebbles():
    return tg.cobble(32, 32, "#b3967c", "#6a5548", 26, 5, 0.32)


def straw():
    w, h = 32, 32
    img = dirt(w, h, 14, "#8b6335", "#c79c58")
    r, (x, y) = rnd(5), np.meshgrid(np.arange(w) + .5, np.arange(h) + .5)
    for i in range(46):
        cx, cy, a, l = r.random() * w, r.random() * h, r.random() * math.pi, 2.5 + 3 * r.random()
        dx, dy = (x - cx + w / 2) % w - w / 2, (y - cy + h / 2) % h - h / 2
        u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        img = draw(img, (np.abs(u) < l) * np.clip(1.1 - np.abs(v), 0, 1), ("#e9c878", "#c8963e", "#f3dc9c")[i % 3], .85)
    return img


# -- plants -------------------------------------------------------------------------------------------------------
def blob_tree(palette, seed, w=64, h=64, blobs=None, trunk="#6b4426", lean=0.0, k=4):
    """A round tree like the game's own: bubbles of leaves lit from the left, a short trunk. The picture is the whole tree."""
    W, H = w * k, h * k
    x, y = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
    img = np.zeros((H, W, 4), np.float32)
    r = rnd(seed)
    # trunk with a flared foot
    cx = 0.5 + lean * (y - 0.6)
    half = 0.040 + 0.055 * np.clip((y - 0.9) / 0.1, 0, 1) ** 2 + 0.01 * np.clip((0.7 - y) / 0.2, 0, 1)
    m = ((np.abs(x - cx) < half) & (y > 0.5)) * 1.0
    s = np.clip(0.95 - (x - cx) / half * 0.42, 0, 2) * (0.85 + 0.3 * noise(W, H, 32, seed, cells_y=4))
    img[..., :3] = np.clip(rgb(trunk) * s[..., None] * 1.15, 0, 1) * m[..., None]
    img[..., 3] = m
    blobs = blobs or [(0.50, 0.42, 0.24), (0.24, 0.50, 0.17), (0.76, 0.50, 0.17), (0.33, 0.30, 0.18), (0.67, 0.30, 0.18), (0.50, 0.17, 0.16),
                      (0.40, 0.60, 0.15), (0.62, 0.60, 0.15), (0.50, 0.46, 0.19)]
    leaf = noise(W, H, 30, seed + 1, cells_y=30) * 0.6 + noise(W, H, 14, seed + 2, cells_y=14) * 0.4
    for bx, by, br in blobs:
        bx, by, br = bx + (r.random() - .5) * .03, by + (r.random() - .5) * .03, br * (0.95 + .1 * r.random())
        dx, dy = (x - bx) / br, (y - by) / br
        rim = 1 + 0.10 * (leaf - 0.5) + 0.03 * np.sin(np.arctan2(dy, dx) * 11 + seed)
        d = np.hypot(dx, dy) / rim
        m = (d < 1) * 1.0
        z = np.sqrt(np.clip(1 - d * d, 0, 1))
        l = np.clip(0.52 * z + 0.50 * (-dx * 0.75 - dy * 0.65) + 0.20 - 0.16 * (by - .35), 0, 1.25)
        l = np.clip(l + 0.30 * (leaf - 0.5), 0, 1) - 0.25 * np.clip((d - 0.86) / 0.14, 0, 1) * (dx + dy > -0.3)
        c = ramp(np.clip(l, 0, 1), *palette)
        img[..., :3] = img[..., :3] * (1 - m[..., None]) + c * m[..., None]
        img[..., 3] = np.maximum(img[..., 3], m)
    return bleed(down(img, w, h))


def poplar(w=32, h=64, k=4):
    """A slender flame of leaves, brushed upwards."""
    W, H = w * k, h * k
    x, y = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
    leaf = noise(W, H, 13, 3, cells_y=26) * .6 + noise(W, H, 26, 4, cells_y=60) * .4
    t = np.clip((y - .02) / .84, 0, 1)
    half = .40 * np.sin(np.pi * t ** .72) ** .62 * (1 + .30 * (leaf - .5) + .06 * np.sin(y * 70 + 9 * x))
    cx = .5 + .025 * np.sin(y * 9)
    m = (np.abs(x - cx) < half) & (y > .02) & (y < .86)
    s = np.clip((x - cx) / np.maximum(half, 1e-3), -1, 1)
    tufts = .5 + .5 * np.sin((y * 21 + 3.4 * np.abs(s - .1) + 2.6 * leaf + 1.3 * np.sin(x * 21)) * 2)
    l = np.clip(.60 - .42 * s - .16 * s * s + .30 * (tufts - .5) + .55 * (leaf - .5), 0, 1)
    img = np.zeros((H, W, 4), np.float32)
    trunk = (np.abs(x - .5) < .055 + .05 * np.clip((y - .94) / .06, 0, 1)) & (y > .8)
    img[trunk, :3] = rgb("#6b4426")
    img[..., :3] *= np.clip(1.1 - (x - .5) * 3, .5, 1.5)[..., None]
    img[..., :3] = np.where(m[..., None], ramp(l, "#5a3a1a", "#94631c", "#cf9a2c", "#eec552", "#fff0a8"), img[..., :3])
    img[..., 3] = np.maximum(m, trunk)
    return bleed(down(np.clip(img, 0, 1), w, h))


ORANGE = ("#5e1f1c", "#a63c17", "#e06d1b", "#f7a035", "#ffd273")
CRIMSON = ("#3d1022", "#7d1722", "#bb2a22", "#e4553a", "#ff9a68")
GOLD = ("#6a3d14", "#a86a18", "#dc9f26", "#f6cb48", "#fff0a0")
APPLE = ("#26351a", "#4a6424", "#7c9430", "#b4b848", "#e6dc82")
OLIVE = ("#2e331c", "#4c5524", "#748030", "#a3a644", "#d2cc70")


def shade_edge():
    """The rim of a shadow: clear on the left, full on the right."""
    x, _ = np.meshgrid((np.arange(32) + .5) / 32, np.arange(8))
    t = np.clip((x - .06) / .82, 0, 1)
    return np.dstack([np.ones((8, 32, 3)), t * t * (3 - 2 * t)]).astype(np.float32)


def treeline(seed=1):
    """Distant wood along the ridges, tiles sideways."""
    w, h, k = 64, 64, 4
    W, H = w * k, h * k
    x, y = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
    img, r = np.zeros((H, W, 4), np.float32), rnd(seed)
    pals = (ORANGE, CRIMSON, GOLD, ORANGE, OLIVE, GOLD)
    leaf = noise(W, H, 32, seed + 1, cells_y=32)
    rows = [(0.34, 0.16, 7), (0.52, 0.17, 7), (0.72, 0.18, 6), (0.92, 0.2, 6)]
    for ri, (cy, br, n) in enumerate(rows):
        for i in range(n):
            bx, by, rr, pal = (i + 0.5 * (ri % 2) + .3 * r.random()) / n, cy + .07 * (r.random() - .5), br * (.8 + .4 * r.random()), pals[r.integers(6)]
            dx, dy = ((x - bx + .5) % 1 - .5) / rr, (y - by) / rr
            d = np.hypot(dx, dy) / (1 + .12 * (leaf - .5))
            m = (d < 1) * 1.0
            l = np.clip(0.45 * np.sqrt(np.clip(1 - d * d, 0, 1)) - 0.35 * dx - 0.35 * dy + 0.30 + 0.35 * (leaf - .5), 0, 1) * (0.78 + 0.22 * (3 - ri) / 3)
            img[..., :3] = img[..., :3] * (1 - m[..., None]) + ramp(l, *pal) * m[..., None]
            img[..., 3] = np.maximum(img[..., 3], m)
    img[int(H * .8):, :, 3] = 1
    out = bleed(down(img, w, h))
    return out


def bush(palette, seed):
    b = [(0.28, 0.72, 0.24), (0.72, 0.72, 0.24), (0.5, 0.55, 0.28), (0.5, 0.80, 0.24)]
    w = h = 32
    t = blob_tree(palette, seed, w, h, b, k=8)
    x, y = grid(w, h)
    return t


def fringe(top="#b9a43e"):
    """Grass hanging over a wall: opaque at the top, ragged below."""
    w, h = 64, 16
    g = meadow(64, 64, 3)[:16]
    _, y = grid(w, h)
    x, _ = grid(w, h)
    hang = np.minimum(.84, 0.42 + 0.30 * noise(w, h, 9, 2, cells_y=1) + 0.42 * (noise(w, h, 32, 4, cells_y=1) - .35))  # the last rows stay empty
    m = (y < hang) * 1.0
    img = shade(g, 1.08 - 0.62 * np.clip(y / hang, 0, 1))
    return bleed(np.dstack([img, m]).astype(np.float32))


def leaf_fringe(colors, seed, long=.9, n=150, base="#5a4a1e", w=64, h=32):
    """Creepers that hang over a wall in strands, thick at the top."""
    k = 4
    W, H = w * k, h * k
    x, y = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
    img, r = np.zeros((H, W, 4), np.float32), rnd(seed)
    m = (y < .16 + .10 * noise(W, H, 16, seed, cells_y=1)) * 1.0
    img = draw(img, m, base)
    strands = [(r.random(), .35 + (long - .35) * r.random() ** 1.2) for _ in range(15)]
    for i in range(n):
        if i % 3:
            cx, end = strands[i % len(strands)]
            cy = r.random() * end
            cx += .012 * math.sin(cy * 14 + i % 7) + .012 * (r.random() - .5)
        else:
            cx, cy = r.random(), .20 * r.random()
        s, a = (.022 + .012 * r.random()) * (1.15 - .5 * cy), r.random() * math.pi
        dx, dy = ((x - cx + .5) % 1 - .5), (y - cy) * h / w
        u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        c = rgb(colors[int(r.integers(len(colors)))]) * (1.12 - .45 * cy)
        img = draw(img, np.clip((1.25 - np.hypot(u / s, v / s / .7)) * 3, 0, 1), np.clip(c * .45, 0, 1))
        img = draw(img, np.clip((1 - np.hypot(u / s, v / s / .7)) * 3, 0, 1), np.clip(c, 0, 1))
        img = draw(img, np.clip((.5 - np.hypot((u + s * .3) / s, (v + s * .2) / s / .7)) * 3, 0, 1), np.clip(c * 1.35, 0, 1), .8)
    return bleed(down(np.clip(img, 0, 1), w, h))


def earthbank():
    """Second terrace: a cut bank of red earth with stones and roots. v runs once from foot to top."""
    w, h, k = 64, 64, 3
    W, H = w * k, h * k
    x, y = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
    wob = .05 * noise(W, H, 5, 3, cells_y=2)
    strata = np.interp(((y + wob) * 1.0) % 1, np.linspace(0, 1, 24), rnd(12).random(24))
    n = fbm(W, H, 7, 4, 5)
    img = ramp(np.clip(.26 + .30 * strata + .55 * (n - .3), 0, 1), "#54261c", "#8a4a30", "#b06a42", "#d29562")
    img = shade(img, 1.06 - .42 * np.clip((.30 - y) / .30, 0, 1) - .18 * np.clip((y - .8) / .2, 0, 1))
    r = rnd(21)
    for i in range(22):  # stones stick out of it, bigger ones at the foot
        cy = .30 + .68 * r.random() ** .7
        cx, a, b = r.random(), (.030 + .045 * r.random()) * (.6 + .7 * cy), .55 + .3 * r.random()
        dx, dy = (x - cx + .5) % 1 - .5, y - cy
        d = np.hypot(dx / a, dy / a / b) + .16 * (noise(W, H, 18, 40 + i) - .5)
        c = rgb(("#a8988c", "#c2a888", "#8d7f86", "#b99a7c")[i % 4])
        img = draw(img, np.clip((1.22 - d) * 4, 0, 1), "#3e1d1c", .75)
        img = draw(img, np.clip((1 - d) * 5, 0, 1), c * .78)
        img = draw(img, np.clip((.72 - np.hypot((dx + a * .16) / a, (dy + a * b * .22) / a / b)) * 5, 0, 1), np.clip(c * 1.16, 0, 1))
    for i in range(13):  # roots, hanging from the turf
        cx, end, amp, f, th = r.random(), .28 + .52 * r.random(), .02 + .03 * r.random(), 5 + 7 * r.random(), .006 + .008 * r.random()
        c = cx + amp * np.sin(y * f * 2 + i) + (r.random() - .5) * .25 * y
        t = th * np.clip(1.15 - y / end, 0, 1) ** .6
        dx = (x - c + .5) % 1 - .5
        m = (y < end)
        img = draw(img, m * np.clip((t * 1.7 - np.abs(dx - .006)) * W * .7, 0, 1), "#3a1c18", .8)
        img = draw(img, m * np.clip((t - np.abs(dx)) * W * .8, 0, 1), "#c08a5a")
        img = draw(img, m * np.clip((t * .4 - np.abs(dx + t * .4)) * W, 0, 1), "#ecbd84")
    return np.clip(img, 0, 1).reshape(h, k, w, k, 3).mean((1, 3)).astype(np.float32)


def logs():
    """Third terrace: upright logs, tied to two rails; 420 high, of which the upper 80 stand over the edge. (picture of the wall, of the tips)"""
    w, k, N = 64, 3, 6
    W, H = w * k, 420
    x, y = np.meshgrid((np.arange(W) + .5) / W, H - (np.arange(H) + .5))  # y in units, upwards
    img, r = np.zeros((H, W, 4), np.float32), rnd(8)
    img[..., :3], img[..., 3] = rgb("#241019"), (y < 336)
    grain = noise(W, H, 48, 3, cells_y=6) * .6 + noise(W, H, 20, 5, cells_y=12) * .4
    for i in range(N):
        cx, half, top = (i + .5) / N + .008 * math.sin(i * 2.1), .5 / N * .95, 372 + 38 * r.random()
        u = ((x - cx + .5) % 1 - .5) / half
        edge = top - 26 * np.abs(u) ** 1.4  # cut to a blunt point
        m = (np.abs(u) < 1) & (y < edge)
        l = .60 - .34 * u - .30 * u * u + .42 * (grain - .5) - .16 * np.clip((60 - y) / 60, 0, 1)
        c = ramp(np.clip(l, 0, 1), "#3a1f22", "#7a4a34", "#b57c50", "#e6b57e") * (.86 + .24 * r.random())
        c = np.where((y > edge - 15)[..., None], rgb("#ecc897") * (1.0 - .25 * u)[..., None], c)
        img[m] = np.dstack([c, np.ones_like(u)])[m]
        ky, kx = 60 + 180 * r.random(), (r.random() - .5) * .7
        d = np.hypot((u - kx) / .34, (y - ky) / 11)
        img[..., :3] = draw(img[..., :3], np.clip((1 - d) * 3, 0, 1) * m, "#4a2a22", .8)
        img[..., :3] = draw(img[..., :3], np.clip((.5 - d) * 4, 0, 1) * m, "#8a5a3c")
    rgb_ = img[..., :3]
    for ry in (92, 268):  # the rails and the ropes that hold them
        q = (ry - y) / 15
        c = ramp(np.clip(.62 - .5 * q + .3 * (noise(W, H, 8, 14, cells_y=40) - .5), 0, 1), "#4a2a24", "#8f5c3c", "#cf9a66")
        rgb_ = draw(rgb_, np.clip((1 - np.abs(q - 1.3)) * 2, 0, 1), "#241019", .55)
        rgb_ = np.where((np.abs(q) < 1)[..., None], c, rgb_)
        for i in range(0, N, 2):
            u = ((x - (i + .5) / N + .5) % 1 - .5) / (.5 / N)
            m = (np.abs(u) < .55) & (np.abs(q) < 1.5)
            rgb_ = np.where(m[..., None], ramp(.5 + .5 * np.sin((u * 1.2 + q) * 9), "#8a6234", "#ecd08c"), rgb_)
    img[..., :3] = np.clip(rgb_, 0, 1)
    rows = lambda y1, y0, n: np.stack([img[int(H - y1 + (y1 - y0) * t / n):int(H - y1 + (y1 - y0) * (t + 1) / n)].mean(0) for t in range(n)])
    cols = lambda q: q.reshape(q.shape[0], w, k, 4).mean(2)
    wall, tips = cols(rows(340, 0, 64)), cols(rows(420, 340, 16))
    tips[..., 3] = (tips[..., 3] > .5) * 1.0
    return wall[..., :3].astype(np.float32), bleed(tips.astype(np.float32))


def whitestone():
    """Fourth terrace, the miller's own: field stones under many coats of whitewash. v runs once from foot to top."""
    w, h = 64, 64
    img, r = solid(w, h, "#9c8674"), rnd(14)
    grain = fbm(w, h, 8, 3, 16)
    yy = 0
    rows = (9, 11, 10, 12, 10, 12)
    for ri, bh in enumerate(rows):
        x0, off = 0, int(r.integers(64))
        while x0 < w:
            bw = int(r.integers(9, 18))
            bw = w - x0 if w - x0 - bw < 8 else bw
            xs, ys = (np.arange(bw - 1) + x0 + off) % w, np.arange(bh - 1) + yy
            c = rgb(("#ead9bc", "#f4e6cc", "#e0cdb0", "#efdfc6")[r.integers(4)]) * (.93 + .1 * r.random())
            if r.random() < .16:  # here the wash has come off
                c = rgb(("#b08a6c", "#a3908a")[r.integers(2)])
            b = solid(bw - 1, bh - 1, c) * (.88 + .2 * grain[np.ix_(ys, xs)])[..., None]
            b[0] *= 1.07; b[-1] *= .86; b[:, -1] *= .9
            for cy, cx in ((0, 0), (0, -1), (-1, 0), (-1, -1)):
                b[cy, cx] = b[cy, cx] * .8
            img[np.ix_(ys, xs)] = b
            x0 += bw
        yy += bh
    x, y = grid(w, h)
    img = mix(img, rgb("#fbf0d8"), .30 * noise(w, h, 6, 5))
    damp = np.clip((y - .78 + .10 * noise(w, h, 9, 7, cells_y=1)) / .16, 0, 1)  # splashed at the foot, streaks from the top
    img = mix(img, img * np.array([.72, .60, .50], np.float32), damp)
    streak = np.clip((noise(w, h, 30, 11, cells_y=1) - .62) * 4, 0, 1) * np.clip(1 - y * 1.5, 0, 1)
    return np.clip(mix(img, img * np.array([.70, .62, .55], np.float32), streak * .8), 0, 1).astype(np.float32)


def corn():
    """A wall of ripe maize: stalks, leaves, a few cobs."""
    w, h, k = 64, 64, 3
    W, H = w * k, h * k
    x, y = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
    img = ramp(noise(W, H, 24, 3, cells_y=3) * 0.7 + 0.2 * (1 - y), "#4a2f0e", "#7a5418", "#96702a")
    r = rnd(7)
    for i in range(22):  # stalks, the far ones darker
        cx, t = r.random(), 0.62 + 0.42 * i / 22
        wob = cx + 0.012 * np.sin(y * 9 + i)
        d = np.abs((x - wob + .5) % 1 - .5)
        img = draw(img, np.clip((0.011 - d) * W * .8, 0, 1), rgb("#d3a640") * t)
        img = draw(img, np.clip((0.004 - np.abs((x - wob + .5 + .004) % 1 - .5)) * W, 0, 1), rgb("#f6d880") * t)
    for i in range(80):  # arching leaves
        cx, cy, t = r.random(), r.random(), 0.66 + 0.42 * i / 80
        s, l = r.choice((-1, 1)), 0.10 + 0.13 * r.random()
        u = ((x - cx + .5) % 1 - .5) * s / l
        dy = (y - cy + .5) % 1 - .5
        arc = -0.16 * np.sin(np.clip(u, 0, 1) * 2.3) + 0.12 * np.clip(u, 0, 1) ** 2
        th = 0.017 * np.clip(1 - u, 0, 1) ** .6 + .003
        m = ((u > 0) & (u < 1)) * np.clip((th - np.abs(dy - arc)) * H * .8, 0, 1)
        col = ("#e8b944", "#cf9a32", "#b59a38", "#f6d470", "#8f9a3c")[r.integers(5)]
        img = draw(img, m, rgb(col) * t)
        img = draw(img, m * (dy < arc - th * .3), np.clip(rgb(col) * t * 1.3, 0, 1), .7)
    for i in range(7):  # cobs
        cx, cy = (i + .4 * r.random()) / 7, 0.3 + 0.35 * r.random()
        dx, dy = (x - cx + .5) % 1 - .5, y - cy
        img = draw(img, np.clip((1 - np.hypot(dx / .026, dy / .075)) * 5, 0, 1), "#7f7a2a")
        cob = np.clip((1 - np.hypot(dx / .019, (dy + .028) / .055)) * 5, 0, 1)
        img = draw(img, cob, np.clip(rgb("#ffc62e") * 1.0, 0, 1))
        img = draw(img, cob * (((x * W // 3) + (y * H // 3)) % 2 == 0), "#e79a1c", .8)
    return np.clip(img, 0, 1).reshape(h, k, w, k, 3).mean((1, 3))


def tassels():
    """The ragged top of the maize."""
    w, h, k = 64, 32, 4
    W, H = w * k, h * k
    x, y = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
    img, r = np.zeros((H, W, 4), np.float32), rnd(3)
    for i in range(70):
        t, cx, tip, bend = .55 + .45 * i / 70, r.random(), 0.05 + 0.5 * r.random(), .07 * (r.random() - .5)
        q = np.clip((1 - y) / (1 - tip), 0, 1)
        d = np.abs((x - cx - bend * q * q + .5) % 1 - .5)
        m = (y > tip) * np.clip((0.013 * (1 - .75 * q) - d) * W, 0, 1)
        img = draw(img, m, np.clip(rgb(("#e2b347", "#f7dc87", "#c78f2d", "#9b8c34")[i % 4]) * t * (0.6 + .5 * q)[..., None], 0, 1))
    img[int(H * .86):, :, 3] = 1
    return bleed(down(img, w, h))


def pumpkin():
    """u goes round one rib, v from below to above."""
    w, h = 32, 32
    x, y = grid(w, h)
    l = 0.30 + 0.62 * np.sin(x * math.pi) ** .8 + 0.10 * (fbm(w, h, 6, 3, 2) - .5) + 0.12 * (1 - y)
    return ramp(np.clip(l, 0, 1), "#8a2f0e", "#d55f14", "#f58a22", "#ffb950")


def vine():
    """Ivy and pumpkin vines."""
    img = tg.leaves(32, 32, "#54601f", "#7c8a2c", "#a8a83c", "#c98a2c", n=26, seed=8, cutout=True)
    return bleed(img)


def reeds():
    w, h, k = 32, 64, 4
    W, H = w * k, h * k
    x, y = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
    img, r = np.zeros((H, W, 4), np.float32), rnd(6)
    for i in range(16):
        cx, tip, bend = .1 + .8 * r.random(), .05 + .5 * r.random(), .28 * (r.random() - .5)
        q = np.clip((1 - y) / (1 - tip), 0, 1)
        c = cx + bend * q ** 2
        m = (y > tip) * np.clip((.028 * (1 - .8 * q) - np.abs(x - c)) * W * .6, 0, 1)
        img = draw(img, m, np.clip(rgb(("#8f8a34", "#b9a748", "#6e7430")[i % 3]) * (.55 + .5 * q)[..., None], 0, 1))
        if i % 3 == 0:
            m = np.clip((1 - np.hypot((x - c) / .038, (y - tip - .09) / .085)) * 4, 0, 1)
            img = draw(img, m, shade(solid(W, H, "#7a4524"), 1.25 - 6 * np.clip(x - c + .02, 0, .1)))
    return bleed(down(img, w, h))


def lily():
    w = h = 32
    x, y = grid(w, h)
    a, d = np.arctan2(y - .5, x - .5), np.hypot(x - .5, y - .5) * 2
    m = (d < .93) & ~((np.abs(a - .6) < .28) & (d > .12))
    img = ramp(np.clip(.35 + .35 * np.cos(a * 9) * .3 + .4 * d - .5 * (d > .85), 0, 1), "#3f5a22", "#6f8a34", "#a9b554")
    return bleed(np.dstack([img, m * 1.0]).astype(np.float32))


def tuft():
    """Grass tuft with little flowers, for crossed planes."""
    w, h, k = 32, 32, 4
    W, H = w * k, h * k
    x, y = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
    img, r = np.zeros((H, W, 4), np.float32), rnd(8)
    for i in range(26):
        cx, tip, bend = .22 + .56 * r.random(), .18 + .5 * r.random(), .5 * (r.random() - .5)
        q = np.clip((1 - y) / (1 - tip), 0, 1)
        c = cx + bend * q ** 2
        m = (y > tip) * np.clip((.032 * (1 - .85 * q) - np.abs(x - c)) * W * .6, 0, 1)
        img = draw(img, m, np.clip(rgb(("#8f8a2e", "#c6b24c", "#a4742a", "#d9c866")[i % 4]) * (.5 + .55 * q)[..., None], 0, 1))
        if i % 6 == 0:
            f = np.clip((1 - np.hypot(x - c, y - tip) / .06) * 4, 0, 1)
            img = draw(img, f, ("#f8f0d8", "#c77ad0", "#ffb84a")[i // 6 % 3])
    return bleed(down(img, w, h))


# -- rock, wood, buildings ----------------------------------------------------------------------------------------
def cliff():
    """Layered warm rock."""
    w, h = 64, 64
    x, y = grid(w, h)
    wob = noise(w, h, 4, 3) * .10 + noise(w, h, 10, 5) * .04
    s = (y + wob) % 1
    lay = noise(8, 64, 1, 11, cells_y=9)[:, :1].repeat(1, 1)
    band = np.interp(s.ravel(), np.linspace(0, 1, 64, endpoint=False), lay[:, 0], period=1).reshape(h, w)
    n = fbm(w, h, 6, 4, 2)
    crack = np.clip(np.abs(noise(w, h, 7, 21, cells_y=3) - .5) * 9, 0, 1)
    t = np.clip(.42 * band + .55 * n + .05, 0, 1)
    img = ramp(t, "#5b4148", "#8a6257", "#b88768", "#dcae84")
    img = shade(img, .72 + .28 * crack)
    return np.clip(shade(img, tg.emboss(tg.blur((band + n)[..., None], 1)[..., 0], 1.1)), 0, 1)


def drystone():
    """Terrace walls: flat stones without mortar."""
    w, h = 64, 64
    img, r = solid(w, h, "#3f3542"), rnd(4)
    grain = fbm(w, h, 10, 3, 6)
    y = 0
    while y < h:
        bh = int(r.integers(7, 12))
        bh = h - y if h - y - bh < 6 else bh
        x, off = 0, int(r.integers(64))
        while x < w:
            bw = int(r.integers(10, 21))
            bw = w - x if w - x - bw < 8 else bw
            xs, ys = (np.arange(bw - 1) + x + off) % w, np.arange(bh - 1) + y
            c = rgb(("#a89a98", "#b9a795", "#95899a", "#c4b29a", "#8c8088")[r.integers(5)]) * (.85 + .25 * r.random())
            b = solid(bw - 1, bh - 1, c) * (.80 + .36 * grain[np.ix_(ys, xs)])[..., None]
            b[0] *= 1.22; b[:, 0] *= 1.1; b[-1] *= .70; b[:, -1] *= .78
            for cy, cx in ((0, 0), (0, -1), (-1, 0), (-1, -1)):
                b[cy, cx] = b[cy, cx] * .5
            img[np.ix_(ys, xs)] = b
            x += bw
        y += bh
    # moss
    m = np.clip((noise(w, h, 5, 9) - .62) * 5, 0, 1) * np.clip(noise(w, h, 24, 10) * 2 - .5, 0, 1)
    return np.clip(draw(img, m, "#8f8a3a", .75), 0, 1)


def boards(color, n=4, seed=1, vertical=True, w=64, h=64, dark=.55):
    img = tg.planks(w, h, color, n, vertical, seed, dark, True)
    wear = np.clip((noise(w, h, 16 if vertical else 3, seed + 2, cells_y=3 if vertical else 16) - .72) * 4, 0, 1)
    return np.clip(draw(img, wear, np.clip(rgb(color) * 1.35 + .08, 0, 1), .5), 0, 1)


def plaster():
    w, h = 64, 64
    n = fbm(w, h, 5, 4, 8)
    img = ramp(np.clip(n * .8 + .15, 0, 1), "#c7ab92", "#ead7bd", "#fff3dc")
    crack = (np.abs(noise(w, h, 6, 31) - noise(w, h, 9, 32)) < .012) & (noise(w, h, 3, 33) > .5)
    return draw(img, crack * 1.0, "#a98c78", .7)


def halftimber():
    """Plaster with beams; one repeat is one bay."""
    w, h = 64, 64
    img = plaster()
    x, y = grid(w, h)
    wood = shade(solid(w, h, "#6a4028"), .75 + .5 * noise(w, h, 24, 2, cells_y=4))
    wood2 = shade(solid(w, h, "#6a4028"), .75 + .5 * noise(w, h, 4, 2, cells_y=24))
    def beam(img, d, half, tex):
        img = draw(img, np.clip((half + .03 - np.abs(d - .012)) * 40, 0, 1), "#8c705e", .55)
        return draw(img, np.clip((half - np.abs(d)) * 64 + .5, 0, 1), tex)
    img = beam(img, (x + .5) % 1 - .5, .055, wood)
    img = beam(img, (y + .5) % 1 - .5, .055, wood2)
    dg = (y - .5) - (x - .5)
    img = beam(img, dg * .7, .035, wood) if True else img
    img = beam(img, (x + .5) % 1 - .5, .055, wood)
    return np.clip(beam(img, (y + .5) % 1 - .5, .055, wood2), 0, 1)


def window():
    """Glowing window with shutters in a wooden frame."""
    def big(W, H):
        img = solid(W, H, "#5a3422")
        x, y = grid(W, H)
        img = shade(img, .8 + .4 * noise(W, H, 12, 3, cells_y=3))
        pane = tg.mask_rect(W, H, .14, .12, .86, .86)
        g = ramp(np.clip(1.1 - np.hypot(x - .5, y - .62) * 1.3, 0, 1), "#d86a1c", "#ffb63a", "#fff0a8")
        img = draw(img, pane, g)
        for a in (.5,):
            img = draw(img, tg.mask_rect(W, H, a - .035, .1, a + .035, .88), "#6d4128")
        for a in (.37, .62):
            img = draw(img, tg.mask_rect(W, H, .12, a - .03, .88, a + .03), "#6d4128")
        img = draw(img, tg.mask_rect(W, H, .02, .86, .98, .97), "#8f5f3c")
        img = draw(img, tg.mask_rect(W, H, .02, .86, .98, .89), "#c79368")
        return img
    return tg.supersample(big, 32, 32)


def door():
    def big(W, H):
        img = tg.planks(W, H, "#8c5230", 4, True, 4, .5, False)
        x, y = grid(W, H)
        img = shade(img, .85 + .2 * (1 - x))
        for cy in (.18, .52, .84):
            img = draw(img, tg.mask_rect(W, H, .04, cy - .022, .74, cy + .022), "#3a2c30")
            img = draw(img, tg.mask_rect(W, H, .04, cy - .022, .74, cy - .008), "#77656a")
            for cx in (.12, .4, .66):
                img = draw(img, tg.mask_circle(W, H, cx, cy, .022), "#b8a8a8")
        img = draw(img, tg.mask_circle(W, H, .83, .56, .05), "#5a4430")
        img = draw(img, tg.mask_circle(W, H, .82, .553, .038), "#e8b84c")
        return img
    return tg.supersample(big, 32, 64)


def barn_door():
    def big(W, H):
        img = tg.planks(W, H, "#8e2a20", 8, True, 6, .6, False)
        for r in ((0, 0, 1, .07), (0, .93, 1, 1), (0, 0, .07, 1), (.93, 0, 1, 1), (0, .47, 1, .53)):
            img = draw(img, tg.mask_rect(W, H, *r), "#f2e2c8")
        for y0, y1 in ((.07, .47), (.53, .93)):
            for a in ((.07, .93), (.93, .07)):
                img = draw(img, tg.mask_poly(W, H, [(a[0], y0), (a[0] + .06, y0), (a[1] + .03, y1), (a[1] - .05, y1)]), "#e4cfae")
        for r in ((0, .065, 1, .08), (0, .525, 1, .54)):
            img = draw(img, tg.mask_rect(W, H, *r), "#8b6a5c", .7)
        return img
    return tg.supersample(big, 64, 64, 2)


def roof(color, seed=0):
    img = tg.shingles(64, 64, color, 5 if False else 4, 4, seed)
    m = np.clip((noise(64, 64, 4, seed + 5) - .6) * 4, 0, 1) * np.clip(noise(64, 64, 24, seed + 6) * 2 - .6, 0, 1)
    return np.clip(draw(img, m, "#a58a3a", .5), 0, 1)


def hay_side():
    w, h = 32, 32
    n = .7 * noise(w, h, 5, 3, cells_y=16) + .3 * noise(w, h, 16, 4)
    img = ramp((n - n.min()) / np.ptp(n), "#a06a20", "#d9a23c", "#f8d878")
    x, _ = grid(w, h)
    for c in (.25, .75):
        img = draw(img, np.clip((.05 - np.abs(x - c)) * 32, 0, 1), "#7a3f1c", .9)
    return img


def hay_end():
    def big(W, H):
        x, y = grid(W, H)
        d, a = np.hypot(x - .5, y - .5) * 2, np.arctan2(y - .5, x - .5) / math.tau
        s = .5 + .5 * np.sin((d * 5.5 + a) * math.tau)
        img = ramp(np.clip(s * .75 + .35 * (noise(W, H, 24, 2) - .3), 0, 1), "#8d5a1c", "#d59c38", "#f9da80")
        return shade(img, np.where(d > .93, .7, 1.0))
    return tg.supersample(big, 32, 32)


def sailcloth():
    """Lattice of a mill sail with cloth: v runs along the arm. Transparent between the bars where the cloth is reefed."""
    def big(W, H):
        x, y = grid(W, H)
        cloth = shade(solid(W, H, "#fff0d0"), .86 + .16 * np.sin((x * 1.0) * math.pi) + .10 * (noise(W, H, 4, 3) - .5))
        img = with_alpha(cloth, 1.0)
        bars = np.zeros((H, W))
        for c in (0.03, .35, .66, .97):
            bars = np.maximum(bars, np.clip((.035 - np.abs(x - c)) * W, 0, 1))
        r = np.minimum(y * 4 % 1, 1 - y * 4 % 1)
        bars = np.maximum(bars, np.clip((.085 - r) * W / 4, 0, 1))
        sh = np.roll(np.roll(bars, W // 40, 1), H // 60, 0)
        img[..., :3] = draw(img[..., :3], sh, "#a8866c", .8)
        return draw(img, bars, shade(solid(W, H, "#8a4a2a"), .8 + .4 * noise(W, H, 16, 5)))
    return tg.supersample(big, 32, 64)[..., :3]


def lattice():
    """Open lattice, for the covered bridge and the sails' outer half."""
    def big(W, H):
        x, y = grid(W, H)
        m = np.zeros((H, W))
        for d in ((x + y) % 1, (x - y) % 1):
            m = np.maximum(m, np.clip((.10 - np.abs(d - .5)) * W * .7, 0, 1))
        c = shade(solid(W, H, "#a56a40"), .8 + .4 * noise(W, H, 8, 2))
        c = draw(c, np.clip((.03 - np.abs((x + y) % 1 - .42)) * W * .7, 0, 1), "#e0a878")
        c = draw(c, np.clip((.03 - np.abs((x + y) % 1 - .59)) * W * .7, 0, 1), "#5c3420")
        return np.dstack([c, m])
    return bleed(down(big(128, 128).astype(np.float32), 32, 32))


def ropes():
    """Two sagging ropes between posts, for the hanging bridge. One repeat is one post gap."""
    def big(W, H):
        x, y = grid(W, H)
        img = np.zeros((H, W, 4), np.float32)
        for y0 in (.12, .55):
            d = np.abs(y - y0 - .10 * np.sin(x * math.pi))
            m = np.clip((.045 - d) * H * .6, 0, 1)
            tw = .75 + .35 * np.sin((x * 14 + y * 6) * math.tau)
            img = draw(img, m, np.clip(rgb("#c99a62") * tw[..., None], 0, 1))
        post = np.clip((.07 - np.minimum(x, 1 - x)) * W * .6, 0, 1)
        img = draw(img, post, shade(solid(W, H, "#8a5a38"), .8 + .4 * noise(W, H, 16, 2, cells_y=3)))
        return img
    return bleed(down(big(256, 128), 64, 32))


def fence():
    """Split-rail fence, one bay per repeat."""
    def big(W, H):
        x, y = grid(W, H)
        img = np.zeros((H, W, 4), np.float32)
        g = .75 + .5 * noise(W, H, 4, 2, cells_y=32)
        for y0, sl in ((.30, .05), (.62, -.04)):
            d = y - y0 - sl * (x - .5) - .015 * np.sin(x * 9)
            img = draw(img, np.clip((.085 - np.abs(d)) * H * .5, 0, 1), np.clip(rgb("#a8764a") * (g - d * 5)[..., None], 0, 1))
        p = np.minimum(x, 1 - x)
        s = np.where(x < .5, x, x - 1)
        m = np.clip((.075 - p) * W * .6, 0, 1) * (y > .07)
        img = draw(img, m, np.clip(rgb("#8c5c38") * (.95 - s * 5 + .3 * (noise(W, H, 32, 7, cells_y=4) - .5))[..., None], 0, 1))
        img = draw(img, m * (y < .12), "#d3a070")
        return img
    return bleed(down(big(256, 128), 64, 32))


def balloon():
    """Two panels of the envelope: cream and crimson, with a seam and a star band further up in the mesh colours."""
    w, h = 32, 32
    x, y = grid(w, h)
    a = .82 + .25 * np.sin((x * 2 % 1) * math.pi)
    img = np.where((x < .5)[..., None], rgb("#ffe9c0"), rgb("#d8361f")).astype(np.float32)
    img = shade(img, a + .05 * (noise(w, h, 8, 3) - .5))
    for c in (0, .5, 1):
        img = draw(img, np.clip((.035 - np.abs(x - c)) * 32, 0, 1), "#8a4a20", .8)
    return img


def wicker():
    w, h = 32, 32
    x, y = grid(w, h)
    cell = ((x * 8).astype(int) + (y * 8).astype(int)) % 2
    l = np.where(cell == 0, .5 + .5 * np.sin((y * 8 % 1) * math.pi), .35 + .5 * np.sin((x * 8 % 1) * math.pi))
    return ramp(np.clip(l, 0, 1), "#5a3318", "#a86c30", "#e8b468")


def sign():
    """The board over the gate."""
    img = tg.planks(128, 32, "#9a6238", 3, False, 3, .6, False)
    x, y = grid(128, 32)
    img = draw(img, (np.minimum(np.minimum(x * 128, 128 - x * 128), np.minimum(y * 32, 32 - y * 32)) < 2) * 1.0, "#5a3420")
    return tg.text(img, "WINDMILL HOLLOW", 19, 12, "#ffe7a0", 1, "#4a2414")


def scareface():
    """Carved pumpkin face, for the front of the scarecrow's head."""
    def big(W, H):
        img = np.dstack([solid(W, H, "#f08a26"), np.zeros((H, W))]).astype(np.float32)
        def cut(p):
            nonlocal img
            m = tg.mask_poly(W, H, p) if not callable(p) else p
            img = draw(img, m, "#5a1c08")
            q = [(a + (.5 - a) * .16, b + .018) for a, b in p]
            img = draw(img, tg.mask_poly(W, H, q), "#ffd84a")
        cut([(.14, .40), (.30, .20), (.43, .42)])
        cut([(.86, .40), (.70, .20), (.57, .42)])
        cut([(.45, .56), (.50, .46), (.55, .56)])
        cut([(.12, .60), (.24, .68), (.30, .62), (.38, .72), (.46, .65), (.54, .72), (.62, .65), (.70, .72), (.76, .62), (.88, .60), (.76, .82), (.50, .90), (.24, .82)])
        return img
    return bleed(down(big(128, 128), 32, 32))


def patchwork():
    img = tg.checker(32, 32, "#b7402c", "#7a2a30", 8)
    img = shade(img, .85 + .3 * noise(32, 32, 16, 3))
    img[4:14, 5:16] = rgb("#5a6a9a") * 1.0
    img[4:14, 5:16] *= .85 + .3 * noise(11, 10, 5, 2)[..., None]
    for i in range(5, 16, 2):
        img[3, i] = img[14, i] = rgb("#f0d8a0")
    for i in range(4, 14, 2):
        img[i, 4] = img[i, 16] = rgb("#f0d8a0")
    return img


def water():
    a, b = fbm(32, 32, 4, 3, 3), fbm(32, 32, 4, 3, 12)
    t = np.clip(1 - np.abs(a - b) * 3.4, 0, 1) ** 2.4
    return ramp(np.clip(.82 * t + .30 * a, 0, 1), "#1c5480", "#2f7c9c", "#5fa9b4", "#f4dcae")


def falls():
    w, h = 32, 64
    n = .65 * noise(w, h, 8, 2, cells_y=2) + .35 * noise(w, h, 16, 5, cells_y=5)
    return ramp((n - n.min()) / np.ptp(n), "#3f7fae", "#8cc6dc", "#eafaf6", "#ffffff")


def foam():
    w = h = 32
    n = fbm(w, h, 6, 3, 5)
    x, y = grid(w, h)
    d = np.hypot(x - .5, y - .5) * 2
    return with_alpha(solid(w, h, "#fff6e4"), np.clip((n + .45 - d) * 2.2, 0, 1) * (d < .97))


def soft_disc():
    w = h = 32
    x, y = grid(w, h)
    return with_alpha(solid(w, h, "#ffffff"), np.clip(1.15 - np.hypot(x - .5, y - .5) * 2.3, 0, 1) ** .7)


def endgrain():
    def big(W, H):
        x, y = grid(W, H)
        d = np.hypot(x - .5, y - .5) * 2
        s = .5 + .5 * np.sin(d * 30 + 2 * noise(W, H, 4, 2))
        return shade(ramp(s, "#b98050", "#e0b07a"), np.where(d > .88, .5, 1.0))
    return tg.supersample(big, 32, 32)


def gear_wood():
    return boards("#a5713f", 4, 9, False)


def millstone():
    def big(W, H):
        x, y = grid(W, H)
        d, a = np.hypot(x - .5, y - .5) * 2, np.arctan2(y - .5, x - .5)
        img = shade(solid(W, H, "#a59a94"), .8 + .4 * fbm(W, H, 16, 3, 2))
        g = np.abs(((a / math.tau * 12 + d * .8) % 1) - .5)
        img = shade(img, np.where((g < .07) & (d > .25) & (d < .9), .6, 1.0))
        return shade(img, np.where(d > .93, .7, 1.0))
    return tg.supersample(big, 64, 64, 3)


def sack():
    img = tg.speckle(32, 32, "#cfae7c", .18, 16, 3)
    x, y = grid(32, 32)
    img = shade(img, 1 - .10 * (((x * 32).astype(int) + (y * 32).astype(int)) % 2))
    return img


# -- sky ----------------------------------------------------------------------------------------------------------
SUN_X = 0.308  # where the sun stands in the picture; in the game the middle of the screen shows x = .625 looking north, .875 east, .125 south, .375 west


def crate():
    """Boards in a frame with a cross brace."""
    img = down(boards("#b07a48", 4, 11, True, 128, 128), 32, 32) if False else boards("#a8713f", 4, 11, True, 64, 64)[::2, ::2].copy()
    f = boards("#c08a54", 4, 12, False, 64, 64)[::2, ::2]
    y, x = np.mgrid[0:32, 0:32]
    d = np.abs(x - y)
    img = np.where((d < 3)[..., None], f, img)
    img = np.where((d == 3)[..., None], img * .55, img)
    e = np.minimum(np.minimum(x, 31 - x), np.minimum(y, 31 - y))
    img = np.where((e < 4)[..., None], f * 1.02, img)
    img = np.where((e == 4)[..., None], img * .5, img)
    img = np.where((e == 0)[..., None], img * .72, img)
    for a, b in ((2, 2), (2, 29), (29, 2), (29, 29)):
        img[a, b] = rgb("#5b4a48")
    return np.clip(img, 0, 1)


def barrel():
    """Staves with two iron hoops."""
    img = boards("#96603a", 4, 21, True, 64, 64)[::2, ::2].copy()
    for a, b in ((5, 8), (23, 26)):
        img[a:b] = rgb("#57506a")
        img[a] = rgb("#8d86a4")
        img[b] *= .6
    img[:2] *= .75
    img[-2:] *= .65
    return np.clip(img, 0, 1)


def cartwheel():
    k, n = 4, 32
    y, x = np.mgrid[0:n * k, 0:n * k]
    x, y = (x + .5) / k - n / 2, (y + .5) / k - n / 2
    r, a = np.hypot(x, y), np.arctan2(y, x)
    spoke = np.abs((a / (math.tau / 8) + .5) % 1 - .5) * (math.tau / 8) * r < 1.25
    m = ((r < 15.6) & (r > 12.3)) | (r < 3.6) | (spoke & (r < 13))
    c = np.broadcast_to(rgb("#8a5a38"), (n * k, n * k, 3)).copy()
    c[(r > 14.7)] = rgb("#5a5066")
    c[(r < 13.2) & (r > 12.3)] = rgb("#5f3a2a")
    c[spoke & (r < 12.3)] = rgb("#a87246")
    c[r < 3.6] = rgb("#6a4632")
    c[r < 1.6] = rgb("#5a5066")
    c *= (1 - .012 * y)[..., None]
    img = np.dstack([c * m[..., None], m.astype(np.float32)]).reshape(n, k, n, k, 4).mean((1, 3))
    img[..., :3] /= np.maximum(img[..., 3:], 1e-3)
    return bleed(np.clip(img, 0, 1))


def mushcap():
    return tg.supersample(lambda w, h: tg.dots(w, h, "#d23426", "#fff0d8", 2, .30), 32, 32)


def slabstone():
    """Dressed stone: soft grain, a joint now and then."""
    n = tg.fbm(32, 32, 4, 4, 8)
    img = ramp(n, "#a08a86", "#c4aca2", "#dcc8b8")
    img[0] = img[0] * .62
    img[:, 0] = img[:, 0] * .72
    img[1] = np.clip(img[1] * 1.1, 0, 1)
    return img


def gearface():
    """Face of a wooden gear: rim, four broad spokes, bolts."""
    k, n = 3, 64
    y, x = np.mgrid[0:n * k, 0:n * k]
    x, y = (x + .5) / k - n / 2, (y + .5) / k - n / 2
    r, a = np.hypot(x, y), np.arctan2(y, x)
    grain = noise(n * k, n * k, 6, 4, cells_y=60)
    radial = noise(n * k, n * k, 40, 5, cells_y=8)
    img = ramp(grain * .8 + .1, "#4e3022", "#6e4630", "#84583a")           # boards between the spokes
    img = np.where((np.abs(x % 11) < .7)[..., None], img * .6, img)
    sp = np.minimum(np.abs(x), np.abs(y)) < 6
    e = np.minimum(np.abs(x), np.abs(y))
    wood = ramp(radial * .7 + .2, "#8a5a36", "#ad7848", "#cc985e")
    img = np.where((sp & (r < 26))[..., None], wood * np.where(e > 5.1, .6, 1)[..., None], img)
    rim = (r > 23)
    img = np.where(rim[..., None], ramp(radial * .7 + .2, "#94603a", "#b98350", "#d8a468"), img)
    img = np.where((np.abs(r - 23) < .6)[..., None], img * .5, img)
    img = np.where((r > 31)[..., None], img * .7, img)
    seg = np.abs((a / (math.tau / 8)) % 1 - .5) < .012
    img = np.where((rim & seg)[..., None], img * .55, img)
    for i in range(16):
        t = math.tau * (i + .5) / 16
        d = np.hypot(x - 27 * math.cos(t), y - 27 * math.sin(t))
        img = np.where((d < 1.5)[..., None], rgb("#5a5066") * (1.3 - .25 * d)[..., None], img)
    hub = r < 9
    img = np.where(hub[..., None], ramp(radial * .4 + .4, "#5a5066", "#7a7088", "#a49ab0"), img)
    img = np.where((np.abs(r - 9) < .7)[..., None], img * .5, img)
    return np.clip(img, 0, 1).reshape(n, k, n, k, 3).mean((1, 3))


def lampface():
    """One side of a lantern: a flame behind glass, a rim, a bar across."""
    w, h, k = 16, 32, 6
    y, x = np.mgrid[0:h * k, 0:w * k]
    x, y = (x + .5) / (w * k) * 2 - 1, (y + .5) / (h * k) * 2 - 1
    d = np.hypot(x * .9, (y - .1) * .8)
    img = ramp(np.clip(1.12 - d, 0, 1), "#c4561e", "#f09a34", "#ffd872", "#fff2b0")
    f = np.clip((1 - np.hypot(x / (.34 * np.clip(.95 - (.35 - y) * .8, .05, 1)), (y - .15) / .5)) * 4, 0, 1)
    img = draw(img, f, "#fffbe4")
    img = draw(img, np.clip((1 - np.hypot(x / .14, (y - .42) / .16)) * 3, 0, 1), "#ff9a3a", .8)
    img = draw(img, (np.abs(y + .30) < .035) * 1.0, "#7a3418")
    img = draw(img, ((np.abs(x) > .80) | (np.abs(y) > .92)) * 1.0, "#5a2a1c")
    img = draw(img, (((np.abs(x) > .80) & (np.abs(x) < .88)) | ((np.abs(y) > .92) & (np.abs(y) < .945))) * 1.0, "#d8822c")
    return shrink(img, w, h)


def apple_tree():
    """Low and broad, green going yellow, full of red apples."""
    n, k = 64, 4
    img = blob_tree(APPLE, 21, blobs=[(.50, .40, .22), (.22, .47, .17), (.78, .47, .17), (.34, .28, .17), (.66, .28, .17), (.50, .22, .16), (.37, .55, .14), (.64, .55, .14)], trunk="#7a5236")
    y, x = np.mgrid[0:n * k, 0:n * k]
    x, y = (x + .5) / (n * k), (y + .5) / (n * k)
    big = img.repeat(k, 0).repeat(k, 1)
    r = rnd(17)
    for ax, ay in ((.20, .42), (.33, .24), (.31, .50), (.45, .36), (.52, .18), (.56, .52), (.63, .33), (.76, .42), (.70, .56), (.44, .58), (.85, .51), (.15, .53), (.66, .20)):
        d = np.hypot(x - ax, y - ay) / .031
        big[..., :3] = draw(big[..., :3], np.clip((1.25 - d) * 5, 0, 1), "#5a1518")
        big[..., :3] = draw(big[..., :3], np.clip((1 - d) * 5, 0, 1), ("#d2281e", "#e8451e", "#c01c22")[int(r.integers(3))])
        big[..., :3] = draw(big[..., :3], np.clip((1 - np.hypot(x - ax + .010, y - ay + .012) / .012) * 4, 0, 1), "#ffc9a0")
    return bleed(down(big, n, n))


def stalks(seed=3):
    """Two or three whole maize plants, with leaves that hang over."""
    w, h, k = 32, 64, 5
    W, H = w * k, h * k
    x, y = np.meshgrid((np.arange(W) + .5) / W, 1 - (np.arange(H) + .5) / H)  # y upwards
    img, r = np.zeros((H, W, 4), np.float32), rnd(seed)
    for i, (cx, top, t) in enumerate(((.30, .86, .74), (.72, .80, .82), (.50, .94, 1.0))):
        bend = lambda q: cx + (.05 * math.sin(i * 2 + 1)) * q ** 2 * 2
        th = .030 * (1 - .45 * y)
        img = draw(img, (y < top) * np.clip((th - np.abs(x - bend(y))) * W * .8, 0, 1), rgb("#a98a38") * t)
        img = draw(img, (y < top) * np.clip((th * .4 - np.abs(x - bend(y) + th * .3)) * W, 0, 1), rgb("#ecd07a") * t)
        for j in range(7):  # leaves
            y0, s, l = .10 + .105 * j + .03 * r.random(), (1, -1)[(j + i) % 2], .28 + .12 * r.random()
            u = (x - bend(y0)) * s / l
            arc = y0 + .115 * np.sin(np.clip(u, 0, 1) * 2.5) - .10 * np.clip(u, 0, 1) ** 2.2
            m = (u > 0) * (u < 1) * np.clip((.023 * np.clip(1 - u, 0, 1) ** .55 - np.abs(y - arc)) * H * .8, 0, 1)
            c = rgb(("#d8ae40", "#c89232", "#a8a040", "#eccb68")[int(r.integers(4))]) * t
            img = draw(img, m, c)
            img = draw(img, m * (y > arc + .004), np.clip(c * 1.28, 0, 1), .8)
        ay, ax = .42 + .08 * i, bend(.42) + .05 * (1, -1)[i % 2]  # a cob
        img = draw(img, np.clip((1 - np.hypot((x - ax) / .055, (y - ay) / .075)) * 5, 0, 1), rgb("#8f8a34") * t)
        img = draw(img, np.clip((1 - np.hypot((x - ax) / .040, (y - ay - .025) / .055)) * 5, 0, 1), rgb("#ffcb3a") * t)
        for j in range(5):  # the tassel
            a = (j - 2) * .30
            q = np.clip((y - top + .02) / (1 - top + .02 - .01 * j), 0, 1)
            m = (y > top - .02) * (q < 1) * np.clip((.012 - np.abs(x - bend(top) - math.tan(a) * (y - top) * .8)) * W, 0, 1)
            img = draw(img, m, rgb("#f0cf78") * t)
    return bleed(down(np.clip(img, 0, 1), w, h))


def lock():
    """A plate with a padlock, so that everybody sees what this gate wants."""
    n, k = 32, 6
    y, x = np.mgrid[0:n * k, 0:n * k]
    x, y = (x + .5) / (n * k) * 2 - 1, (y + .5) / (n * k) * 2 - 1
    img = shade(solid(n * k, n * k, "#7a3a9a"), 1.12 - .25 * (y + 1) / 2)
    edge = np.maximum(np.abs(x), np.abs(y))
    img = draw(img, (edge > .88) * 1.0, "#f0c040")
    img = draw(img, (edge > .96) * 1.0, "#8a5a18")
    d = np.hypot(x, (y + .28))
    img = draw(img, ((d > .26) & (d < .44) & (y < .02)) * 1.0, "#d8d2e0")
    img = draw(img, ((np.abs(x) < .56) & (y > -.06) & (y < .70)) * 1.0, "#3a1a1a")
    img = draw(img, ((np.abs(x) < .50) & (y > .0) & (y < .64)) * 1.0, np.clip(rgb("#f4c23a") * (1.12 - .4 * (y[..., None])), 0, 1))
    img = draw(img, np.clip((1 - np.hypot(x, y - .22) / .13) * 6, 0, 1), "#3a1a1a")
    img = draw(img, ((np.abs(x) < .055) & (y > .22) & (y < .52)) * 1.0, "#3a1a1a")
    return shrink(img, n, n)


def strand():
    """One strand of the waterfall: white threads, torn at both sides. Runs on from above to below."""
    w, h, k = 32, 64, 3
    W, H = w * k, h * k
    x, y = np.meshgrid((np.arange(W) + .5) / W * 2 - 1, (np.arange(H) + .5) / H)
    n = .55 * noise(W, H, 9, 4, cells_y=2) + .30 * noise(W, H, 18, 6, cells_y=4) + .15 * noise(W, H, 32, 7, cells_y=12)
    n = (n - n.min()) / np.ptp(n)
    side = .80 + .30 * (noise(W, H, 2, 9, cells_y=5) - .5) + .22 * (noise(W, H, 2, 10, cells_y=16) - .5)
    a = np.clip((side - np.abs(x)) * 4.5, 0, 1) * np.clip(.25 + 1.5 * n, 0, 1)
    img = ramp(np.clip(.25 + .85 * n, 0, 1), "#6fb4d8", "#c8e8f0", "#ffffff")
    big = np.dstack([img, a]).reshape(h, k, w, k, 4).mean((1, 3))
    return big.astype(np.float32)


def foam_ring():
    """Foam round the foot of the fall: torn rings, open in the middle where the water beats down."""
    n, k = 64, 3
    y, x = np.mgrid[0:n * k, 0:n * k]
    x, y = (x + .5) / (n * k) * 2 - 1, (y + .5) / (n * k) * 2 - 1
    d, a = np.hypot(x, y), np.arctan2(y, x)
    wob = .05 * np.sin(a * 5 + 1) + .035 * np.sin(a * 9 + 2.2) + .02 * np.sin(a * 17)
    q = noise(n * k, n * k, 13, 5) * .6 + noise(n * k, n * k, 27, 6) * .4
    al = np.zeros_like(d)
    for r0, th in ((.86, .10), (.62, .12), (.34, .16)):
        al = np.maximum(al, np.clip((1 - np.abs(d + wob - r0) / th) * 2.4, 0, 1) * np.clip((q - .30) * 5, 0, 1))
    al *= np.clip((.985 - d) * 12, 0, 1)
    return np.dstack([solid(n * k, n * k, "#fff8ea"), al]).reshape(n, k, n, k, 4).mean((1, 3)).astype(np.float32)


def puff():
    n, k = 32, 4
    y, x = np.mgrid[0:n * k, 0:n * k]
    x, y = (x + .5) / (n * k) * 2 - 1, (y + .5) / (n * k) * 2 - 1
    a = np.zeros((n * k, n * k), np.float32)
    lit = np.zeros_like(a)
    for bx, by, br in ((0, .10, .56), (-.38, .22, .36), (.40, .20, .38), (-.18, -.26, .42), (.24, -.24, .38)):
        q = np.clip(1.25 - np.hypot(x - bx, y - by) / br, 0, 1)
        lit = np.where(q > a, .5 - .5 * (y - by) / br, lit)
        a = np.maximum(a, q)
    img = ramp(np.clip(lit, 0, 1), "#c9a2a8", "#f0d2c0", "#fff4e4")
    return np.dstack([img, np.clip(a * 1.6, 0, 1) * np.clip((1 - np.hypot(x, y)) * 6, 0, 1)]).reshape(n, k, n, k, 4).mean((1, 3)).astype(np.float32)


def embers():
    """The mouth of the oven."""
    n, k = 32, 4
    y, x = np.mgrid[0:n * k, 0:n * k]
    x, y = (x + .5) / (n * k) * 2 - 1, (y + .5) / (n * k)
    f = noise(n * k, n * k, 7, 3, cells_y=3)
    t = np.clip(1.25 * (y - .28 - .55 * f + .25 * (1 - np.abs(x))), 0, 1)
    img = ramp(t, "#3a120e", "#9a2a12", "#e8641a", "#ffb838", "#fff0a8")
    coal = np.clip((noise(n * k, n * k, 14, 8) - .5) * 5, 0, 1) * np.clip((y - .82) * 8, 0, 1)
    return shrink(draw(img, coal, "#4a1410", .85), n, n)


def round_door():
    """The front door of somebody small: boards, iron bands, a knob in the middle."""
    n, k = 64, 3
    y, x = np.mgrid[0:n * k, 0:n * k]
    x, y = (x + .5) / (n * k) * 2 - 1, (y + .5) / (n * k) * 2 - 1
    d = np.hypot(x, y)
    b = (x * 3.5 + .5) % 1
    g = noise(n * k, n * k, 40, 4, cells_y=5)
    img = ramp(np.clip(.34 + .42 * g + .16 * np.sin(np.floor(x * 3.5 + .5) * 2.3), 0, 1), "#1f4a34", "#2f7a4a", "#66a85a")
    img = shade(img, np.where(b < .10, .45, np.where(b < .18, 1.25, 1.0)))
    for yy in (-.46, .46):
        img = draw(img, (np.abs(y - yy) < .075) * 1.0, "#3a333f")
        img = draw(img, (np.abs(y - yy + .05) < .02) * 1.0, "#7c7484")
        for i in range(-3, 4):
            img = draw(img, np.clip((1 - np.hypot((x - i * .27) / .035, (y - yy) / .035)) * 3, 0, 1), "#c9b98c")
    img = draw(img, np.clip((1 - np.hypot(x + .02, y + .02) / .13) * 6, 0, 1), "#6a4a1c")
    img = draw(img, np.clip((1 - np.hypot(x, y) / .105) * 6, 0, 1), "#e8b23c")
    img = draw(img, np.clip((1 - np.hypot(x + .03, y + .04) / .04) * 4, 0, 1), "#fff0b8")
    img = shade(img, np.where(d > .93, .5, 1.0))
    return shrink(img, n, n)


def round_window():
    """Lit from inside, with a cross of wood and half a curtain."""
    n, k = 32, 5
    y, x = np.mgrid[0:n * k, 0:n * k]
    x, y = (x + .5) / (n * k) * 2 - 1, (y + .5) / (n * k) * 2 - 1
    d = np.hypot(x, y - .15)
    img = ramp(np.clip(1.1 - d * .8, 0, 1), "#d8762a", "#ffb84a", "#ffe89a", "#fffbe0")
    cur = np.clip((np.abs(x) - .34 - .16 * (y + .6)) * 9, 0, 1) * (y < .55)
    img = draw(img, cur, np.clip(rgb("#c23a34") * (1.0 + .28 * np.sin(x * 34))[..., None], 0, 1), .9)
    img = draw(img, ((np.abs(x) < .055) | (np.abs(y) < .055)) * 1.0, "#6a3a22")
    return shrink(img, n, n)


def leaf():
    k, n = 6, 16
    y, x = np.mgrid[0:n * k, 0:n * k]
    x, y = (x + .5) / k - n / 2, (y + .5) / k - n / 2
    a, r = np.arctan2(x, -y), np.hypot(x, y)
    lobes = 5.0 + 2.6 * np.abs(np.cos(a * 2.5)) ** .8 - 1.2 * (np.abs(a) > 2.6)
    m = (r < lobes) | ((np.abs(x) < .6) & (y > 0) & (y < 7.6))
    c = ramp(np.clip(.75 - r / 14 + .1 * np.cos(a * 5), 0, 1), "#a83a18", "#e8751e", "#ffc04a")
    c = np.where((np.minimum(np.abs(x), np.abs(np.abs(x) + y * .7)) < .4)[..., None], c * .7, c)
    img = np.dstack([c * m[..., None], m.astype(np.float32)]).reshape(n, k, n, k, 4).mean((1, 3))
    img[..., :3] /= np.maximum(img[..., 3:], 1e-3)
    return bleed(np.clip(img, 0, 1))


def burner():
    """Gas flame: blue at the foot, orange, pale tip; soft."""
    y, x = np.mgrid[0:64, 0:32]
    v, u = 1 - (y + .5) / 64, (x + .5) / 16 - 1        # v: 0 foot, 1 tip
    w = .16 + .74 * np.clip(v / .3, 0, 1) ** .6 * np.clip(1 - v, 0, 1) ** .7
    m = np.clip((w - np.abs(u) * (1 + .1 * np.sin(v * 19))) / .22, 0, 1)
    c = ramp(np.clip(v * 1.1 + .25 * np.abs(u), 0, 1), "#7aa6ff", "#ffe9a0", "#ffb838", "#f06018")
    return np.dstack([c, m * np.clip(v * 7, 0, 1)]).astype(np.float32)


def sunbeam():
    """Light that falls in through a window: soft at the sides, fading downwards. Grey + alpha."""
    y, x = np.mgrid[0:32, 0:32] / 31.0
    a = np.clip(np.minimum(x, 1 - x) * 4.5, 0, 1) ** 1.4 * (1 - y) ** 1.3
    a *= .75 + .25 * noise(32, 32, 9, 3, cells_y=1)
    a[-1] = 0; a[:, 0] = a[:, -1] = 0
    return np.dstack([np.ones((32, 32, 3), np.float32), a.astype(np.float32)])


def ladder():
    img = np.zeros((32, 32, 4), np.float32)
    img[..., :3] = rgb("#8a5a38")
    for x0, x1 in ((0, 6), (26, 32)):
        img[:, x0:x1, 3] = 1
        img[:, x0:x1, :3] = rgb("#8a5a38")
        img[:, x0, :3] = rgb("#a87246")
        img[:, x1 - 1, :3] = rgb("#5a3828")
    img[12:19, :, 3] = 1
    img[12:19, 6:26, :3] = rgb("#a87246")
    img[12, 6:26, :3] = rgb("#c89060")
    img[17:19, 6:26, :3] = rgb("#6a4430")
    return img


def sky():
    w = h = 504
    img = tg.sky_gradient((0, "#232452"), (.16, "#3f3470"), (.28, "#7c4683"), (.37, "#c25f78"), (.435, "#ee8a5e"), (.48, "#ffbe66"),
                          (.505, "#ffdf96"), (.53, "#f4bd7c"), (.60, "#d99a72"), (.75, "#a8705f"), (1, "#7a5058"))
    x, y = grid(w, h)
    dx = np.abs((x - SUN_X + .5) % 1 - .5)
    ang = np.hypot(dx * 1.33, (y - .475)) # the picture is wider than high on screen
    glow = np.exp(-(ang / .16) ** 1.3)
    img = mix(img, rgb("#ffe08a"), np.clip(glow * .75, 0, 1))
    away = np.clip(dx * 2, 0, 1)  # the far side is cooler
    img = mix(img, img * np.array([.86, .84, 1.0], np.float32) + np.array([.0, .0, .04], np.float32), away)
    img = tg.stars(img, 90, 5, .17, "#fff0e0", .05)
    # long banks of cloud, lit from below on the sunny side
    for seed, y0, y1, cells, cover, cy, top, bot, st in (
            (11, .02, .20, 3, .42, 13, "#5b4487", "#c06a92", .75), (23, .15, .36, 3, .50, 13, "#8a4a86", "#ff9a78", .85),
            (37, .31, .455, 4, .47, 15, "#b0567c", "#ffc27a", .85), (41, .42, .49, 6, .34, 22, "#d8706a", "#fff0b0", .8)):
        n = np.zeros((h, w), np.float32)
        amp = 1.0
        for o in range(5):
            n += amp * noise(w, h, cells << o, seed + o, cells_y=cy << o)
            amp *= .55
        n = (n - n.min()) / np.ptp(n)
        band = np.clip((y - y0) / .05, 0, 1) * np.clip((y1 - y) / .05, 0, 1)
        m = np.clip((n - (1 - cover)) * 5.5, 0, 1) * band
        under = np.clip((n - np.roll(n, -5, 0)) * 9 + .35 + .5 * glow, 0, 1)
        img = mix(img, mix(solid(w, h, top), solid(w, h, bot), under), m * st)
    disc = np.clip((.024 - np.hypot(dx * 1.33, y - .462)) * 260, 0, 1)
    halo = np.clip((.045 - np.hypot(dx * 1.33, y - .462)) * 40, 0, 1)
    img = mix(img, rgb("#fff2b0"), halo * .55)
    img = mix(img, rgb("#fffbe2"), disc)
    # hills behind hills, each a bit darker and warmer
    r = rnd(2)
    for k, (base, amp, col, lit) in enumerate(((.497, .020, "#c98a7e", "#f0b078"), (.512, .022, "#a86a72", "#dc9468"), (.532, .026, "#84505f", "#bf7650"))):
        xs = np.arange(w) / w
        ridge = np.zeros(w)
        for o in range(1, 7):
            ridge += np.sin(xs * math.tau * (o * 2 + k) + r.random() * 7) / o ** .9
        ridge = base - amp * ridge / 2.2
        under = np.clip((y - ridge[None]) * h, 0, 1)
        shine = np.clip(noise(w, h, 22 + 6 * k, 60 + k, cells_y=60) * 1.6 - .45, 0, 1)
        c = mix(np.broadcast_to(rgb(col), (h, w, 3)), rgb(lit), shine * np.clip(1 - (y - ridge[None]) * 16, 0, 1))
        haze = np.clip((y - ridge[None]) * 9, 0, 1)
        c = mix(c, rgb("#d99a72"), haze * .75)
        c = mix(c, rgb("#ffd890"), np.clip(glow * .8, 0, 1))
        img = mix(img, c, under)
    return np.clip(img, 0, 1)


ALL = dict(meadow=meadow, litter=litter, road=road, dirt=dirt, soil=soil, stubble=stubble, pebbles=pebbles, straw=straw,
           tree_orange=lambda: blob_tree(ORANGE, 1), tree_crimson=lambda: blob_tree(CRIMSON, 5), tree_gold=lambda: blob_tree(GOLD, 9),
           poplar=poplar,
           treeline=treeline, bush_red=lambda: bush(CRIMSON, 3), bush_gold=lambda: bush(OLIVE, 7), fringe=fringe, corn=corn, tassels=tassels, pumpkin=pumpkin, vine=vine,
           fringe_red=lambda: leaf_fringe(("#c0361f", "#e2632a", "#f2a13a", "#8f2320", "#d98a2c"), 5), fringe_ivy=lambda: leaf_fringe(("#7f8a34", "#a5a642", "#5f6c2a", "#f0a8b4", "#8f9a3a"), 9, .7),
           earthbank=earthbank, palisade=lambda: logs()[0], logtips=lambda: logs()[1], whitestone=whitestone,
           reeds=reeds, lily=lily, tuft=tuft, cliff=cliff, drystone=drystone, redboards=lambda: boards("#b23a28", 4, 3), planks=lambda: boards("#a06a40", 4, 1, False),
           darkwood=lambda: boards("#6e4630", 4, 7, True), greyboards=lambda: boards("#8f8078", 4, 5, True), plaster=plaster, halftimber=halftimber, window=window,
           door=door, barn_door=barn_door, roof_red=lambda: roof("#b8492e", 1), roof_blue=lambda: roof("#5f6a94", 2), hay_side=hay_side, hay_end=hay_end,
           sailcloth=sailcloth, lattice=lattice, ropes=ropes, fence=fence, balloon=balloon, wicker=wicker, sign=sign, scareface=scareface, patchwork=patchwork,
           water=water, falls=falls, endgrain=endgrain, millstone=millstone, sack=sack, gear_wood=gear_wood,
           crate=crate, barrel=barrel, cartwheel=cartwheel, mushcap=mushcap, gearface=gearface, leaf=leaf, ladder=ladder, lampface=lampface, round_door=round_door, round_window=round_window,
           apple_tree=apple_tree, stalks=stalks, lock=lock, strand=strand, foam_ring=foam_ring, puff=puff)

if __name__ == "__main__":
    out = sys.argv[1]
    cells = []
    for name, fn in ALL.items():
        t = fn()
        t = t if t.shape[2] == 4 else np.dstack([t, np.ones(t.shape[:2], np.float32)])
        t = np.tile(t, (max(1, 64 // t.shape[0]) * 2 if t.shape[0] < 64 else 1, max(1, 64 // t.shape[1]) if t.shape[1] < 64 else 1, 1))[:64, :128]
        t = t.repeat(3, 0).repeat(3, 1)
        cells.append((name, t))
    cols, s = 9, 200
    rows = math.ceil(len(cells) / cols)
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (cols * s, rows * (s + 14)), (70, 90, 130))
    d = ImageDraw.Draw(im)
    for i, (name, t) in enumerate(cells):
        p = Image.fromarray((np.clip(t, 0, 1) * 255).astype(np.uint8), "RGBA").crop((0, 0, min(t.shape[1], 192), 192))
        im.paste(p, (i % cols * s + 4, i // cols * (s + 14) + 14), p)
        d.text((i % cols * s + 4, i // cols * (s + 14)), name, fill=(255, 255, 255))
    im.save(out)
    tg.write_png(out.replace(".png", "_sky.png"), sky(), 2)
