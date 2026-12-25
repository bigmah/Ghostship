"""Textures and the sky of Sweet, Sweet Summit. Everything is painted here with texgen; run it alone for a preview:
python3 candy.py <folder>"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "kit"))
import texgen as tg
from texgen import rgb, ramp, noise, fbm, shade, solid, draw, grid, mix, emboss, mask_circle, mask_rect, mask_poly

SPRINKLES = ("#ff3f6e", "#ffd23a", "#36b6f0", "#ffffff", "#7ddc4a", "#a05cf0")


def capsule(w, h, cx, cy, ang, length, r):
    """Soft tileable capsule mask."""
    x, y = grid(w, h)
    dx, dy = (x - cx + 0.5) % 1 - 0.5, ((y - cy + 0.5) % 1 - 0.5) * h / w
    u, v = dx * math.cos(ang) + dy * math.sin(ang), -dx * math.sin(ang) + dy * math.cos(ang)
    d = np.hypot(np.maximum(np.abs(u) - length, 0), v)
    return np.clip((r - d) * w + 0.5, 0, 1)


def sprinkled(img, n=16, seed=0, length=0.045, r=0.022, colors=SPRINKLES):
    """Hundreds and thousands, each with a little shadow and a light side."""
    rng = np.random.default_rng(seed)
    h, w = img.shape[:2]
    pts = []
    for i in range(n):
        for _ in range(60):
            c = rng.random(2)
            if all(np.hypot(*((c - p + .5) % 1 - .5)) > 0.62 / math.sqrt(n) for p in pts):
                break
        pts.append(c)
        a = rng.random() * math.pi
        img = draw(img, capsule(w, h, c[0] + .5 / w, c[1] + 1.3 / h, a, length, r), "#3a1020", 0.35)
        col = rgb(colors[i % len(colors)])
        img = draw(img, capsule(w, h, c[0], c[1], a, length, r), col * 0.92)
        img = draw(img, capsule(w, h, c[0] - .2 / w, c[1] - .8 / h, a, length * .7, r * .4), np.clip(col * 1.1 + 0.25, 0, 1), 0.8)
    return img


def icing(color, seed=0, w=32, h=32, amount=0.13):
    """Soft, slightly swirled frosting."""
    n = fbm(w, h, 3, 3, seed)
    x, y = grid(w, h)
    s = 0.5 + 0.5 * np.sin((x + y * 2 + n * 0.8) * math.tau)
    t = 0.6 * n + 0.4 * s
    c = rgb(color)
    return ramp((t - t.min()) / np.ptp(t), tuple(c * (1 - amount * 1.25)), tuple(c), tuple(np.clip(c * (1 + amount * .6) + amount * 0.5, 0, 1)))


def drip(color, w=32, h=64, seed=0):
    """Icing hanging over an edge, top to bottom: a bright line of gloss on the bend, darker towards the tip. Tiles sideways."""
    x, y = grid(w, h)
    c = rgb(color)
    wob = (noise(w, h, 4, seed, cells_y=2) - 0.5) * 0.05
    t = y + wob
    img = ramp(t, (0, tuple(c * 1.0)), (0.35, tuple(c)), (0.8, tuple(c * 0.90)), (1, tuple(c * 0.76)))
    gl = np.exp(-((t - 0.17) / 0.045) ** 2) * (0.62 + 0.38 * noise(w, h, 6, seed + 3, cells_y=1))
    img = mix(img, rgb("#ffffff"), np.clip(gl, 0, 1) * 0.85)
    gl2 = np.exp(-((t - 0.30) / 0.03) ** 2) * (noise(w, h, 5, seed + 5, cells_y=1) > 0.55)
    return np.clip(mix(img, rgb("#ffffff"), gl2 * 0.35), 0, 1)


def sponge(color, w=64, h=64, seed=0, pores=34):
    """Cake crumb with bubbles."""
    rng = np.random.default_rng(seed)
    c = rgb(color)
    n = 0.55 * fbm(w, h, 8, 3, seed) + 0.45 * noise(w, h, 28, seed + 4)
    img = ramp((n - n.min()) / np.ptp(n), tuple(c * 0.78), tuple(c), tuple(np.clip(c * 1.12 + .03, 0, 1)))
    x, y = grid(w, h)
    for i in range(pores):
        cx, cy, r = rng.random(), rng.random(), 0.012 + 0.03 * rng.random() ** 2
        for ox, oy, k, col in ((0, 0.6 * r, 1.0, np.clip(c * 1.25, 0, 1)), (0, 0, 1.0, c * 0.5)):
            d = np.hypot(((x - cx - ox + .5) % 1 - .5), ((y - cy - oy + .5) % 1 - .5) * 1.25)
            img = draw(img, np.clip((r * k - d) * w + .5, 0, 1), col, 0.85)
    return img


def wafer(w=64, h=64, color="#dba75c", n=4):
    """Ice-cream wafer: a grid of pressed squares."""
    x, y = grid(w, h)
    c = rgb(color)
    fx, fy = (x * n) % 1, (y * n) % 1
    d = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy))
    height = np.clip(1 - d * 6, 0, 1)                     # ridges between the squares
    img = shade(solid(w, h, c), (0.72 + 0.36 * height) * (0.92 + .16 * fbm(w, h, 6, 3, 3)))
    img = shade(img, np.where((fx < 0.28) | (fy < 0.28), 0.84, 1.03))
    img = shade(img, np.where(((fx > 0.93) | (fy > 0.93)), 1.16, 1))
    return img


def wafer_edge(w=32, h=32):
    """Side of a filled wafer: biscuit, cream, biscuit, cream."""
    _, y = grid(w, h)
    n = fbm(w, h, 8, 2, 5)
    img = np.where(((y * 4) % 1 < 0.45)[..., None], rgb("#fff0d2"), rgb("#cf9548")).astype(np.float32)
    sh = 1 - 0.28 * np.clip(1 - np.abs((y * 4) % 1 - 0.45) * 9, 0, 1)
    return shade(img, sh * (0.88 + 0.2 * n))


def waffle(w=32, h=32, color="#d08a3c"):
    """Diagonal lattice of a cone."""
    x, y = grid(w, h)
    a, b = (x + y) % 1 * 2 % 1, (x - y) % 1 * 2 % 1
    d = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b))
    c = rgb(color)
    img = shade(solid(w, h, c), 0.66 + 0.42 * np.clip(1 - d * 5, 0, 1))
    img = shade(img, np.where((a < 0.35) & (b > 0.4), 0.86, 1.05))
    return shade(img, 0.92 + .16 * fbm(w, h, 4, 3, 8))


def biscuit(w=64, h=64, color="#dca45a", holes=True, seed=0, dark=0.0):
    c = rgb(color)
    n = 0.7 * fbm(w, h, 4, 4, seed) + 0.3 * noise(w, h, 30, seed + 2)
    img = ramp((n - n.min()) / np.ptp(n), tuple(c * 0.8), tuple(c), tuple(np.clip(c * 1.13, 0, 1)))
    if dark:
        img = mix(img, rgb("#22120a"), np.clip(fbm(w, h, 3, 3, seed + 9) * 1.7 - 0.75, 0, 1) * dark)
    if holes:
        for i in range(3):
            for j in range(3):
                cx, cy = (i + .5) / 3, (j + .5) / 3
                img = draw(img, mask_circle(w, h, cx, cy + .6 / h, 0.034), np.clip(c * 1.2, 0, 1), .7)
                img = draw(img, mask_circle(w, h, cx, cy - .3 / h, 0.03), c * 0.42)
    return img


def cookie(w=64, h=64):
    """Whole chocolate-chip cookie, seen from above."""
    img = biscuit(w, h, "#d99a4e", holes=False, seed=11)
    x, y = grid(w, h)
    r = np.hypot(x - .5, y - .5) * 2
    img = shade(img, 1.08 - .38 * np.clip((r - .72) / .28, 0, 1) ** 1.5)
    rng = np.random.default_rng(4)
    pts = [(.5, .5)]
    for _ in range(400):
        p = rng.random(2)
        if len(pts) < 11 and np.hypot(*(p - .5)) < .38 and all(np.hypot(p[0] - q[0], p[1] - q[1]) > .18 for q in pts):
            pts.append(tuple(p))
    for cx, cy in pts:
        rr = .045 + .025 * rng.random()
        img = draw(img, mask_circle(w, h, cx + .012, cy + .02, rr * 1.12), "#8a5424", .8)
        img = draw(img, mask_circle(w, h, cx, cy, rr), "#4a2210")
        img = draw(img, mask_circle(w, h, cx - rr * .3, cy - rr * .35, rr * .35), "#a8683c")
    return img


def cracked(img, seed=5):
    """Cracks from the middle to the edge, as on a cookie that has gone soft."""
    h, w = img.shape[:2]
    rng = np.random.default_rng(seed)
    for i in range(6):
        a = i / 6 * math.tau + rng.uniform(-.3, .3)
        x, y, pts = .5, .5, [(.5, .5)]
        for k in range(6):
            a += rng.uniform(-.55, .55)
            x, y = x + .085 * math.cos(a), y + .085 * math.sin(a)
            pts.append((x, y))
        for k, (p, q) in enumerate(zip(pts, pts[1:])):
            dx, dy = q[0] - p[0], q[1] - p[1]
            l, t = math.hypot(dx, dy) or 1, .006 + .003 * k
            n = (-dy / l * t, dx / l * t)
            quad = [(p[0] + n[0], p[1] + n[1]), (q[0] + n[0], q[1] + n[1]), (q[0] - n[0], q[1] - n[1]), (p[0] - n[0], p[1] - n[1])]
            img = draw(img, mask_poly(w, h, quad), "#4a200c")
    return img


def choc_bar(w=64, h=64, color="#6a3518"):
    """One repeat = 2x2 segments of a bar, each with a raised, shiny face."""
    def big(W, H):
        x, y = grid(W, H)
        fx, fy = (x * 2) % 1, (y * 2) % 1
        img = np.ones((H, W, 3), np.float32) * rgb(color)
        l, r, t, b = fx, 1 - fx, fy, 1 - fy
        d = np.minimum(np.minimum(l, r), np.minimum(t, b))
        k = np.ones_like(d)
        rim = d < 0.17
        k = np.where(rim & (d == t), 1.55, k)
        k = np.where(rim & (d == l), 1.25, k)
        k = np.where(rim & (d == r), 0.74, k)
        k = np.where(rim & (d == b), 0.55, k)
        k = np.where(d < 0.035, 0.42, k)
        gl = np.clip(1 - np.abs((fx + fy * 0.8) - 0.75) * 7, 0, 1) * (~rim) * 0.28
        return img * k[..., None] + gl[..., None] * rgb("#ffd9b0")
    return shade(tg.supersample(big, w, h), 0.94 + 0.12 * fbm(w, h, 4, 3, 2))


def fudge(w=64, h=64, seed=3):
    """Hot fudge: dark and glossy, folded ribbons of caramel stretched along the river (v)."""
    x, y = grid(w, h)
    a = noise(w, h, 3, seed, cells_y=2) * .65 + noise(w, h, 6, seed + 9, cells_y=3) * .35
    f = 0.5 + 0.5 * np.sin((x * 2 + a * 1.5) * math.tau)
    g = 0.5 + 0.5 * np.sin((x * 3 - a * 1.1 + .3) * math.tau + 2 * math.sin(1) * np.sin(y * math.tau))
    t = .62 * f + .38 * g
    img = ramp(t, (0, "#431506"), (.34, "#6b2a0c"), (.58, "#a84a12"), (.74, "#f0861e"), (.86, "#ffae38"), (1, "#ffdc82"))
    gl = np.exp(-((t - .80) / .035) ** 2) * noise(w, h, 5, seed + 4, cells_y=3)
    return np.clip(mix(img, rgb("#fff2c0"), np.clip(gl * 1.1, 0, 1) * .7), 0, 1)


def mint(w=64, h=64, dark="#4fc592", light="#a4f2c6", seed=2):
    """The meadow: mint sugar with grains and curls."""
    n = 0.5 * fbm(w, h, 6, 4, seed) + 0.3 * noise(w, h, 30, seed + 5, cells_y=16) + 0.2 * noise(w, h, 32, seed + 8)
    n = (n - n.min()) / np.ptp(n)
    img = ramp(n, dark, tuple((rgb(dark) + rgb(light)) / 2 * .97), light)
    rng = np.random.default_rng(seed)
    for _ in range(26):     # sugar grains catching the light
        x, y = rng.integers(w), rng.integers(h)
        img[y, x] = img[y, x] * .35 + rgb("#eafff0") * .65
    return img


def sugar(color, w=32, h=32, seed=0):
    """Granulated sugar over a colour: gumdrops, sugar cubes, paths."""
    rng = np.random.default_rng(seed)
    c = rgb(color)
    n = .5 * fbm(w, h, 4, 3, seed) + .5 * noise(w, h, w // 2, seed + 1)
    img = ramp((n - n.min()) / np.ptp(n), tuple(c * .82), tuple(c), tuple(np.clip(c * 1.08 + .06, 0, 1)))
    for i in range(w * h // 26):
        x, y = rng.integers(w), rng.integers(h)
        k = .75 if i % 3 else -.35
        img[y, x] = np.clip(img[y, x] + (1 - img[y, x]) * k if k > 0 else img[y, x] * (1 + k), 0, 1)
    return img


def crumbs(w=64, h=64, base="#c98a45", seed=1):
    """Path of crushed biscuits."""
    c = tg.cobble(w, h, "#edbf7c", "#c08646", n=34, seed=seed, vary=0.22)
    return mix(c, solid(w, h, base), 0.22)


def scoop(color, chips=None, w=64, h=64, seed=0):
    """Ice cream: ragged ridges left by the spoon, chips if wanted."""
    c = rgb(color)
    n = 0.55 * noise(w, h, 4, seed, cells_y=10) + 0.30 * noise(w, h, 10, seed + 3, cells_y=20) + 0.15 * noise(w, h, 32, seed + 6)
    img = np.clip(shade(solid(w, h, c), emboss(n, 0.9)), 0, 1)
    img = mix(img, ramp((n - n.min()) / np.ptp(n), tuple(c * .8), tuple(c), tuple(np.clip(c * 1.1 + .05, 0, 1))), 0.55)
    if chips:
        rng = np.random.default_rng(seed + 5)
        for _ in range(9):
            cx, cy, a, s = rng.random(), rng.random(), rng.random() * math.pi, 0.02 + .02 * rng.random()
            img = draw(img, capsule(w, h, cx, cy + .8 / h, a, s, .018), np.clip(c * 1.15 + .1, 0, 1), .7)
            img = draw(img, capsule(w, h, cx, cy, a, s, .02), chips)
    return img


def strawberry(w=32, h=32):
    img = shade(solid(w, h, "#e01f3c"), 0.86 + 0.28 * fbm(w, h, 4, 3, 2))
    for i in range(4):
        for j in range(4):
            cx, cy = (i + (.5 if j % 2 else 0) + .25) / 4, (j + .5) / 4
            img = draw(img, capsule(w, h, cx, cy + .9 / h, math.pi / 2, .022, .03), "#8c0d22", .8)
            img = draw(img, capsule(w, h, cx, cy, math.pi / 2, .016, .022), "#ffd86a")
    return img


def piping(color="#fff4dd", w=32, h=32):
    """Shell border squeezed from a bag; one shell per repeat."""
    x, y = grid(w, h)
    t = (x + 0.30 * np.sin((y - .15) * math.pi)) % 1
    k = 0.70 + 0.42 * np.sin(np.clip(t * 1.08, 0, 1) * math.pi) ** 0.7
    rib = 0.93 + 0.09 * np.sin(t * math.tau * 3)
    img = shade(solid(w, h, color), k * rib * (1.05 - 0.25 * y))
    return np.clip(img * np.array([1, 0.985, 0.97], np.float32) + (1 - k)[..., None] * np.array([.05, 0, .02], np.float32), 0, 1)


def candy_stripes(a="#e8203c", b="#fff6f4", w=32, h=32, thin=None):
    """Diagonal stripes for canes and poles, shaded round (u across half the pole)."""
    def big(W, H):
        x, y = grid(W, H)
        t = (x + y) % 1
        img = np.where((t < .5)[..., None], rgb(a), rgb(b)).astype(np.float32)
        if thin:
            img = np.where(((t > .68) & (t < .8))[..., None], rgb(thin), img)
        return img
    return tg.supersample(big, w, h)


def lolly(a, b, w=64, h=64, arms=1):
    """Spiral on a round sweet; corners are cut out."""
    img = tg.swirl(w, h, a, b, arms=arms, turns=3.2 / arms)
    x, y = grid(w, h)
    r = np.hypot(x - .5, y - .5) * 2
    img = shade(img, 1.06 - 0.34 * np.clip((r - .72) / .28, 0, 1) ** 2)
    img = draw(img, np.exp(-(((x - .33) / .10) ** 2 + ((y - .27) / .055) ** 2)), "#ffffff", 0.75)
    return img


def peppermint(a="#e8203c", b="#fffaf6", w=64, h=64, n=6):
    """Round mint with bent stripes."""
    def big(W, H):
        x, y = grid(W, H)
        ang, r = np.arctan2(y - .5, x - .5) / math.tau, np.hypot(x - .5, y - .5) * 2
        t = ((ang + r * .13) * n) % 1
        img = np.where((t < .5)[..., None], rgb(a), rgb(b)).astype(np.float32)
        return np.where((r < .16)[..., None], rgb(b), img)
    img = tg.supersample(big, w, h)
    x, y = grid(w, h)
    r = np.hypot(x - .5, y - .5) * 2
    return shade(img, 1.04 - .25 * np.clip((r - .8) / .2, 0, 1))


def gingerbread(w=64, h=64):
    c = biscuit(w, h, "#a9602c", holes=False, seed=4)
    return shade(c, 0.95 + .1 * noise(w, h, 3, 6))


def porcelain(w=32, h=32, color="#f7f3ee"):
    return shade(solid(w, h, color), .95 + .07 * fbm(w, h, 2, 2, 1))


def plate_band(w=64, h=32):
    """Decor on the rim of the plate: a gold line, pink scallops and blue dots."""
    img = solid(w, h, "#fbf6f2")
    x, y = grid(w, h)
    img = draw(img, ((y > .05) & (y < .16)).astype(np.float32), "#e2ad3e")
    for i in range(2):
        img = draw(img, mask_circle(w, h, (i + .5) / 2, .88, .22), "#f08bb0")
        img = draw(img, mask_circle(w, h, (i + .5) / 2, .93, .15), "#fbe3ea")
        for k in (0, .5):
            cx = (i + .5 + k * 1.0) / 2 % 1
            img = draw(img, mask_circle(w, h, cx if cx else 0, .30, .035), "#5a9fe0")
    img = draw(img, mask_circle(w, h, 0, .30, .035), "#5a9fe0")
    img = draw(img, mask_circle(w, h, 1, .30, .035), "#5a9fe0")
    return img


def milk(w=32, h=32):
    a, b = fbm(w, h, 3, 3, 4), fbm(w, h, 3, 3, 11)
    return ramp(np.clip(1 - np.abs(a - b) * 2.8, 0, 1) ** 2, "#f090b0", "#ffb6cc", "#ffe9ee")


def jelly(color="#ff5a78", w=32, h=32):
    x, y = grid(w, h)
    c = rgb(color)
    n = fbm(w, h, 2, 3, 9)
    img = shade(solid(w, h, c), .8 + .35 * n)
    return mix(img, rgb("#ffffff"), np.clip(noise(w, h, 5, 4) * 3 - 2.1, 0, 1) * .6)


def cloud_card(w=64, h=64, seed=0):
    """A puff of candy floss with a soft edge (RGBA)."""
    rng = np.random.default_rng(seed)
    x, y = grid(w, h)
    img, al = np.zeros((h, w, 3), np.float32) + rgb("#ffd0e4"), np.zeros((h, w), np.float32)
    for i in range(30):
        t = rng.random()
        cx = .5 + (t - .5) * .72
        top = .34 + 1.0 * abs(t - .5) ** 1.6
        cy = top + rng.random() * (.80 - top)
        r = .10 + .07 * rng.random()
        d = np.hypot(x - cx, (y - cy) * 1.05)
        m = np.clip((r - d) / .05, 0, 1)
        lit = np.clip(.62 - (y - cy) / r * .42 + (1 - cy) * .15, 0, 1)
        col = ramp(lit, "#e889b8", "#ffb4d4", "#fff0f6")
        img = mix(img, col, m)
        al = np.maximum(al, m)
    al *= np.clip((.97 - y) / .16, 0, 1)
    return tg.with_alpha(np.clip(img, 0, 1), al)


def gingerman(w=32, h=64):
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = rgb("#a9602c")
    def disc(cx, cy, r, c):
        nonlocal img
        img = draw(img, mask_circle(w, h, cx, cy, r), c)
    for c, g in (("#6e3614", .045), ("#c07a3c", 0)):
        disc(.5, .2, .27 + g, c)
        for a in np.linspace(0, 1, 9):
            disc(.5, .34 + .3 * a, .2 + g, c)
            disc(.5 - .36 * a, .42 + .02 * a, .12 + g, c); disc(.5 + .36 * a, .42 + .02 * a, .12 + g, c)
            disc(.5 - .18 * a, .62 + .28 * a, .15 + g, c); disc(.5 + .18 * a, .62 + .28 * a, .15 + g, c)
    for cx in (.40, .60):
        disc(cx, .17, .05, "#2c1408")
    for i in range(5):
        disc(.38 + .06 * i, .235 + .012 * (1 - abs(i - 2) / 2), .03, "#ffffff")
    for i, c in enumerate(("#ff3f6e", "#36b6f0", "#7ddc4a")):
        disc(.5, .40 + .09 * i, .055, c)
    img[..., 3] = (img[..., 3] > .5)
    return img


def flower(c="#ff6fa8", w=32, h=64):
    """A sugar flower on a liquorice stalk, for crossed planes."""
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = rgb("#2f9e5b")
    img = draw(img, mask_rect(w, h, .455, .3, .545, 1), "#2a8a4c")
    for s in (-1, 1):
        img = draw(img, mask_poly(w, h, [(.5, .82), (.5 + s * .34, .62), (.5 + s * .16, .78)]), "#46b86a")
    for i in range(6):
        a = math.tau * i / 6
        img = draw(img, mask_circle(w, h, .5 + .23 * math.cos(a), .24 + .115 * math.sin(a), .19), np.asarray(rgb(c)) * (.86 if i in (1, 2) else 1))
    img = draw(img, mask_circle(w, h, .5, .24, .15), "#ffe070")
    img = draw(img, mask_circle(w, h, .46, .225, .06), "#fff8d0")
    img[..., 3] = (img[..., 3] > .45)
    return img


def gloss(color, high="#ffffff", low=None, w=32, h=32):
    """Reflection of a bright window in something round and polished, for envmap materials."""
    x, y = grid(w, h)
    c = rgb(color)
    lo = rgb(low) if low else c * .45
    img = ramp(y, tuple(np.clip(c * 1.25 + .1, 0, 1)), tuple(c), tuple(lo), tuple(c * .8))
    img = draw(img, np.exp(-(((x - .36) / .11) ** 2 + ((y - .27) / .08) ** 2)), high, 1.0)
    return draw(img, np.exp(-(((x - .66) / .16) ** 2 + ((y - .80) / .04) ** 2)), high, .35)


def window(w=32, h=32):
    """Sugar-glass window with an icing frame and warm light behind it."""
    x, y = grid(w, h)
    img = ramp(y, "#ffe9a0", "#ffc24a", "#f0902a")
    for cx in (.31, .69):
        for cy in (.31, .69):
            img = draw(img, mask_circle(w, h, cx - .05, cy - .06, .07, .1), "#fffbe0", .8)
    fr = 1 - mask_rect(w, h, .13, .13, .87, .87, .1)
    fr = np.maximum(fr, np.maximum((np.abs(x - .5) < .05), (np.abs(y - .5) < .05)))
    return draw(shade(img, 1), fr, "#fff4ea")


def door(w=32, h=64):
    c = tg.planks(w, h, "#7a3f1c", 4, True, 3, nails=False)
    img = np.asarray(c, np.float32)
    x, y = grid(w, h)
    img = draw(img, 1 - mask_rect(w, h, .10, .05, .90, 1.2, .3), "#fff4ea")
    img = draw(img, mask_circle(w, h, .76, .58, .06), "#ffd23a")
    img = draw(img, mask_circle(w, h, .5, .30, .17), "#ff5a8a")
    return draw(img, mask_circle(w, h, .5, .30, .10), "#ffe070")


def oven(w=64, h=32):
    """The fire in the oven behind its grate."""
    x, y = grid(w, h)
    n = fbm(w, h, 8, 3, 4)
    img = ramp(np.clip(1.15 - y * 1.1 + (n - .5) * .9, 0, 1), "#fff0a0", "#ffb030", "#e8501a", "#5a1408")
    return shade(img, np.where((x * 8 % 1) < .22, .25, 1) * np.where((y > .46) & (y < .54), .3, 1))


def tunnel(w=32, h=64):
    """Looking into the cake: sponge that gets dark."""
    x, y = grid(w, h)
    d = np.hypot((x - .5) * 1.5, (y - .62) * 1.1)
    return ramp(np.clip(d * 1.5, 0, 1), "#1a0608", "#3a1410", "#7a3a24")


def halo(w=64, h=64):
    """Glow round a lamp."""
    x, y = grid(w, h)
    d = np.clip(1 - np.hypot(x - .5, y - .5) * 2, 0, 1) ** 2.2
    return np.dstack([solid(w, h, "#ffe6a8"), d * .6]).astype(np.float32)


def steel(w=64, h=32):
    """Polished silver: streaks along the handle. u runs across it."""
    x, y = grid(w, h)
    img = ramp(np.abs(x - .5) * 2, (0, "#eef3fa"), (.16, "#c4ccda"), (.42, "#8f9ab0"), (.62, "#dfe6f0"), (.8, "#a8b2c6"), (1, "#6e788e"))
    return img


def dough(w=64, h=64):
    c = tg.speckle(w, h, "#e2a04a", .13, 6, 3)
    return np.asarray(c, np.float32)


def roof(w=64, h=64):
    """Icing with rows of chocolate buttons pressed in."""
    img = icing("#fff3e2", 4, w, h)
    for r in range(2):
        for i in range(2):
            cx, cy = (i + (.25 if r else .75)) / 2, (r + .5) / 2
            img = draw(img, mask_circle(w, h, cx, cy + 1.6 / h, .135), "#cdb3a4", .8)
            img = draw(img, mask_circle(w, h, cx, cy, .13), ("#7a3f1e", "#ff6fa0")[r])
            img = draw(img, mask_circle(w, h, cx, cy, .085), ("#8e4e28", "#ff8ab4")[r])
            img = draw(img, mask_circle(w, h, cx - .04, cy - .05, .03), "#ffffff", .8)
    return img


def arrow(w=32, h=32):
    """Icing arrow, pointing up."""
    img = np.zeros((h, w, 4), np.float32) + np.append(rgb("#ff5a8a"), 0).astype(np.float32)
    img = draw(img, mask_poly(w, h, [(.5, .04), (.94, .5), (.68, .5), (.68, .96), (.32, .96), (.32, .5), (.06, .5)]), "#ffffff")
    img[..., 3] = img[..., 3] > .5
    return img


def toffee(w=64, h=64):
    """Banks of the river: soft caramel in layers."""
    x, y = grid(w, h)
    n = fbm(w, h, 4, 3, 6)
    t = .5 + .5 * np.sin((y * 3 + n * .55) * math.tau)
    img = ramp(np.clip(.55 * t + .45 * n, 0, 1), "#a8662c", "#cd8d48", "#e6b26a")
    return shade(img, .94 + .12 * noise(w, h, 24, 3))


def cocoa(w=64, h=64):
    """Ground hazelnuts with cocoa powder dusted over them."""
    n = fbm(w, h, 5, 4, 4)
    n = (n - n.min()) / np.ptp(n)
    img = ramp(.55 * n + .45 * noise(w, h, 32, 6), "#a87448", "#c99a6a", "#e2bd8c")
    img = mix(img, ramp(noise(w, h, 32, 8), "#6e4226", "#8c5834"), np.clip((fbm(w, h, 3, 3, 15) - .52) * 5, 0, 1) * .75)
    rng = np.random.default_rng(3)
    for _ in range(22):
        a, b = rng.integers(w), rng.integers(h)
        img[b, a] = img[b, a] * .4 + rgb("#f6dcb0") * .6
    return img


def ragged(tex, seed=0, fine=False, w=64, h=32):
    """Border strip with cut-out alpha: solid at the lower edge, bits strewn towards the upper one."""
    rng = np.random.default_rng(seed)
    x, y = grid(w, h)
    img = np.asarray(tex, np.float32)[:h, :w, :3].copy()
    al = np.zeros((h, w), np.float32)
    al = np.maximum(al, (y > .80 + .10 * np.sin(x * math.tau * 3 + seed) * noise(w, h, 5, seed, cells_y=1)).astype(np.float32))
    for i in range(130 if fine else 46):
        cy = 1 - (rng.random() ** 1.5) * .96
        r = (.012 + .016 * rng.random() if fine else .022 + .032 * rng.random()) * (.55 + .6 * cy)
        cx, sq = rng.random(), rng.uniform(.8, 1.3)
        d = np.hypot((x - cx + .5) % 1 - .5, (y - cy) * h / w * sq)
        m = d < r
        al = np.where(m, 1, al)
        k = np.clip(1.12 - .5 * np.clip((d / r), 0, 1) ** 3, .6, 1.2)
        if not fine:
            img = np.where(m[..., None], np.clip(img * k[..., None], 0, 1), img)
    return tg.with_alpha(np.clip(img, 0, 1), al)


def _cells(w, h, n, seed):
    """Distance to the border between two cells of a tileable Voronoi pattern, 0 on the border."""
    rng = np.random.default_rng(seed)
    x, y = grid(w, h)
    p = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + rng.uniform(.12, .88, (n * n, 2))) / n
    d = np.sort(np.stack([np.hypot((x - a + .5) % 1 - .5, (y - b + .5) % 1 - .5) for a, b in p]), 0)
    return d[1] - d[0]


def ember(w=64, h=64, n=4, seed=8):
    """Charred biscuit whose cracks still glow."""
    img = ramp(fbm(w, h, 6, 4, seed), "#2c140a", "#4e2612", "#7a4220")
    c, hot = _cells(w, h, n, seed), noise(w, h, 4, seed + 1)
    hot = np.clip((hot - .30) * 2.6, 0, 1)
    img = mix(img, rgb("#ff6a14"), np.clip(1 - c / (.02 + .055 * hot), 0, 1) * np.clip(hot * 1.4, .06, 1))
    return mix(img, rgb("#ffd560"), np.clip(1 - c / .030, 0, 1) * np.clip(hot * 1.6 - .5, 0, 1))


def boss_face(w=64, h=64):
    """Front of the burnt bully: golden in the middle, black at the edge, cracks that glow towards the rim, pricked with a fork."""
    x, y = grid(w, h)
    r = np.hypot(x - .5, y - .5) * 2
    img = ramp(fbm(w, h, 8, 4, 3), "#c07c38", "#dba257", "#edbf78")
    img = mix(img, rgb("#5a2c14"), np.clip((r - .55 + (fbm(w, h, 6, 3, 9) - .5) * .5) * 2.6, 0, 1) * .92)
    c = _cells(w, h, 5, 21)
    k = np.clip((r - .58) * 3.4, 0, 1)
    img = mix(img, rgb("#ff6a14"), np.clip(1 - c / .030, 0, 1) * k)
    img = mix(img, rgb("#ffd560"), np.clip(1 - c / .012, 0, 1) * k)
    for i in range(12):
        a = math.tau * (i + .5) / 12
        img = draw(img, mask_circle(w, h, .5 + .36 * math.cos(a), .5 + .36 * math.sin(a), .014), "#6a3818", .8)
    return img


def glass(w=32, h=32):
    """Clear glass with two gleams, for the dome."""
    x, y = grid(w, h)
    img = ramp(y, "#bfe4ff", "#d8f0ff", "#ffffff")
    return mix(img, rgb("#ffffff"), np.clip(1 - np.abs(((x * 2) % 1) - .4) * 7, 0, 1) * .9)


def heat(w=32, h=32):
    """Glow that rises from the hot fudge, fading upwards."""
    x, y = grid(w, h)
    n = noise(w, h, 5, 4, cells_y=1) * .22
    return tg.with_alpha(ramp(y, "#ff7a1c", "#ff9a30", "#ffd880"), np.clip((y - .08 - n) / .95, 0, 1) ** 1.35)


def foil(w=32, h=32):
    """Crumpled gold foil, for envmap."""
    n = noise(w, h, 7, 3) * .6 + noise(w, h, 14, 8) * .4
    return ramp((n - n.min()) / np.ptp(n), (0, "#8a5208"), (.35, "#d8921c"), (.6, "#ffcf4a"), (.82, "#fff0a0"), (1, "#ffffff"))


def sugarglass(w=64, h=64):
    """Pane of boiled sugar: pink, with bubbles and a broad gleam."""
    x, y = grid(w, h)
    img = ramp(fbm(w, h, 3, 3, 12), "#ff6fa6", "#ff9cc4", "#ffc4dc")
    img = mix(img, rgb("#ffffff"), np.clip(1 - np.abs(((x + y * .6) % 1) - .45) * 9, 0, 1) * .5)
    rng = np.random.default_rng(2)
    for _ in range(12):
        img = draw(img, mask_circle(w, h, rng.random(), rng.random(), .012 + .02 * rng.random()), "#ffeef6", .6)
    return img


# -- sky ---------------------------------------------------------------------------------------------------------
def sky(w=504, h=504):
    """Candy-floss dusk: layers of round puffs over a pink to turquoise sky, milky haze at the horizon."""
    x, y = grid(w, h)
    img = ramp(y, (0, "#2c80d8"), (.24, "#45a2ea"), (.38, "#5cb9f0"), (.45, "#86d2f4"), (.485, "#bfe6f2"), (.51, "#ffe6dc"), (.53, "#ffeed8"), (.62, "#ffc7da"), (1, "#f49ac2"))
    rng = np.random.default_rng(5)

    def puff(cx, cy, r, tones, soft=2.5, light=0.0):
        nonlocal img
        px, py = (x * w - cx + w / 2) % w - w / 2, y * h - cy
        d = np.hypot(px, py)
        m = np.clip((r - d) / soft, 0, 1)
        lit = np.clip(.56 + light - py / r * .34 - px / r * .14, 0, 1)
        img = mix(img, ramp(lit, *tones), m)

    def bank(cx, cy, width, height, tones, n, soft=2.5):
        pts = []
        for _ in range(n):
            t = rng.random() * 2 - 1
            top = height * (1 - abs(t) ** 1.7)
            u = rng.random()
            pts.append((cx + t * width, cy - top * u, (0.38 + .3 * rng.random()) * height * (1 - .5 * u) * (1 - .45 * abs(t)), u * (1 - abs(t))))
        for px, py, r, u in sorted(pts, key=lambda p: p[1] - .3 * p[2]):
            puff(px, py, r, tones, soft, (u - .42) * .55)                  # dark below, bright on top

    pink, peach = ("#d97fb8", "#ffa9cf", "#ffd9e8", "#fffafa"), ("#f08fb4", "#ffbfcf", "#ffe3d8", "#fffaf0")
    # A quarter of the width fills the screen, so these are small. The rows from 190 to 235 are the ones one sees while playing.
    high = ("#c094e2", "#f8b0da", "#ffdcee", "#ffffff")
    for cx, cy, a, b, n in ((30, 60, 34, 14, 40), (170, 96, 40, 17, 50), (300, 48, 30, 13, 36), (420, 104, 42, 18, 54), (85, 140, 30, 13, 40), (250, 150, 26, 11, 34), (490, 152, 28, 12, 36),
                            (40, 206, 33, 17, 60), (118, 222, 20, 10, 34), (190, 200, 38, 19, 70), (262, 226, 24, 12, 40), (330, 208, 30, 15, 54), (402, 196, 24, 12, 40), (452, 224, 34, 17, 60)):
        bank(cx, cy, a, b, high, n, 1.4)
    for i in range(7):          # soft towers standing on the horizon
        bank(i * 72 + rng.integers(-16, 16), 280 + rng.integers(0, 8), rng.integers(30, 52), rng.integers(22, 52), peach, 26, 4)
    for row, (cy, s) in enumerate(((306, 24), (340, 34), (384, 46), (440, 60), (500, 70))):   # the floss sea underneath
        for i in range(8):
            bank(i * 63 + row * 27 + rng.integers(-10, 10), cy + s * .5, 58, s, pink, 18)
    # the game keeps 32 steps of each colour: a fine pattern hides them
    k = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 26 - .29
    return np.clip(img + (np.tile(k, (h // 4 + 1, w // 4 + 1))[:h, :w] / 31)[..., None], 0, 1)


TEXTURES = {
    "mint": lambda: mint(),
    "mint_deep": lambda: mint(dark="#2f9f80", light="#74dcb0", seed=7),
    "crumbs": lambda: crumbs(),
    "cocoa": lambda: cocoa(),
    "icing_sugar": lambda: sugar("#f6dfe6", 64, 64, 3),
    "vanilla_ice": lambda: scoop("#ffe6b4", seed=1),
    "strawberry_ice": lambda: scoop("#ff9dba", seed=2),
    "mint_ice": lambda: scoop("#8fe3bf", chips="#4a2412", seed=3),
    "choc_ice": lambda: scoop("#8e532f", seed=4),
    "ic_pink": lambda: icing("#ff6fa0", 1), "ic_mint": lambda: icing("#56d6ac", 2),
    "ic_choc": lambda: icing("#6e371c", 3), "ic_white": lambda: icing("#fff3e2", 4),
    "ic_pink_s": lambda: sprinkled(icing("#ff6fa0", 1, 64, 64), 12, 2),
    "ic_mint_s": lambda: sprinkled(icing("#56d6ac", 2, 64, 64), 12, 3, colors=("#ffffff", "#ff5f8a", "#6e371c", "#ffe070")),
    "ic_choc_s": lambda: sprinkled(icing("#6e371c", 3, 64, 64), 14, 4),
    "ic_white_s": lambda: sprinkled(icing("#fff3e2", 4, 64, 64), 14, 5),
    "drip_pink": lambda: drip("#ff6a9c", seed=1), "drip_mint": lambda: drip("#50d4a8", seed=2),
    "drip_choc": lambda: drip("#743a1d", seed=3), "drip_white": lambda: drip("#fff0dc", seed=4),
    "sp_vanilla": lambda: sponge("#f2c25e", seed=1), "sp_choc": lambda: sponge("#9c5832", seed=2),
    "sp_pink": lambda: sponge("#f58aa0", seed=3), "cream": lambda: icing("#fff1d6", 6, amount=.09),
    "jam": lambda: icing("#c81f45", 8, amount=.3),
    "piping": lambda: piping(), "piping_pink": lambda: piping("#ffb0cc"),
    "wafer": lambda: wafer(), "wafer_edge": lambda: wafer_edge(), "waffle": lambda: waffle(),
    "cookie": lambda: cookie(), "biscuit": lambda: biscuit(), "burnt": lambda: biscuit(color="#8a5230", dark=.95, seed=5), "burnt_edge": lambda: biscuit(32, 32, "#4a2818", False, 6),
    "ginger": lambda: gingerbread(), "choc": lambda: choc_bar(), "fudge": lambda: fudge(),
    "strawberry": lambda: strawberry(), "cane": lambda: candy_stripes(), "cane_green": lambda: candy_stripes("#25a55a", "#fff6f4", thin="#e8203c"),
    "lolly_a": lambda: lolly("#ff4f8e", "#fff2b0"), "lolly_b": lambda: lolly("#35b0ee", "#ffffff"), "lolly_c": lambda: lolly("#8a4fd8", "#ffd23a"),
    "mintdisc": lambda: peppermint(), "mintdisc_g": lambda: peppermint("#22a862"),
    "porcelain": lambda: porcelain(), "plate_band": lambda: plate_band(), "milk": lambda: milk(),
    "sugar_white": lambda: sugar("#f4f0ee"), "gum_r": lambda: sugar("#f0405a", seed=1), "gum_g": lambda: sugar("#4cc25a", seed=2),
    "gum_y": lambda: sugar("#ffc22e", seed=3), "gum_p": lambda: sugar("#a45be0", seed=4), "gum_o": lambda: sugar("#ff8a2a", seed=5),
    "jelly": lambda: jelly(), "cloud": lambda: cloud_card(seed=3), "gingerman": lambda: gingerman(), "flower": lambda: flower(), "flower_b": lambda: flower("#8f7bff"),
}

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    ims = []
    for name, fn in TEXTURES.items():
        im = np.asarray(fn(), np.float32)
        assert im.shape[0] in (32, 64) and im.shape[1] in (32, 64), name
        if im.shape[2] == 4:
            im = mix(solid(im.shape[1], im.shape[0], "#405060"), im[..., :3], im[..., 3])
        z = 128 // max(im.shape[:2])
        im = im.repeat(z, 0).repeat(z, 1)
        ims.append(np.pad(im, ((2, 130 - im.shape[0]), (2, 130 - im.shape[1]), (0, 0))))
    cols = 10
    while len(ims) % cols:
        ims.append(np.zeros_like(ims[0]))
    rows = [np.concatenate(ims[i:i + cols], 1) for i in range(0, len(ims), cols)]
    tg.write_png(out / "textures.png", np.concatenate(rows, 0))
    tg.write_png(out / "sky.png", sky())
