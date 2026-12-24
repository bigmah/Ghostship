"""The carnival's own textures: canvas, bulbs, wet cobbles, signs, posters. Everything is drawn with texgen."""
import math

import numpy as np

import texgen as tg
from texgen import (draw, fbm, grid, mask_circle, mask_poly, mask_rect, mix, noise, ramp, rgb, shade, solid, star_points, supersample, text,
                    with_alpha)

CREAM, RED, GOLD, NIGHT = "#f2dfb4", "#b8242a", "#e0a838", "#1a1838"


def rock(w=64, h=64, dark="#2c2944", light="#8480a4", seed=3):
    """Layered cliff: broad slanted beds with cracks."""
    x, y = grid(w, h)
    n = fbm(w, h, 4, 4, seed)
    beds = np.abs(((y * 4 + n * 1.6) % 1) - 0.5) * 2
    lumps = tg.cobble(w, h, "#ffffff", "#000000", 9, seed + 1, 0.25)[..., 0]
    t = np.clip(0.45 * beds + 0.35 * n + 0.45 * (lumps - 0.35), 0, 1)
    return np.clip(shade(ramp(t, dark, light), tg.emboss(0.6 * beds + n, 0.45)), 0, 1)


def grass(w=32, h=32):
    n = 0.5 * fbm(w, h, 8, 3, 4) + 0.5 * noise(w, h, 16, 9, cells_y=6)
    return ramp((n - n.min()) / np.ptp(n), "#1c4a45", "#3f8a62", "#7cc078")


def dirt(w=32, h=32):
    n = fbm(w, h, 8, 3, 12)
    return shade(ramp(n, "#5a4238", "#96745a"), 0.8 + 0.4 * noise(w, h, 16, 5))


def canvas(a, b, w=64, h=64, folds=0.22):
    """Tent cloth: two stripes with soft folds, a stain or two."""
    img = tg.stripes(w, h, a, b, repeat=1)
    x, y = grid(w, h)
    f = 1 - folds + folds * np.cos(x * math.tau * 4 + 0.6 * np.sin(y * math.tau)) - 0.1 * np.clip(fbm(w, h, 4, 3, 7) - 0.55, 0, 1) * 4
    seam = 1 - 0.35 * np.clip(1 - np.abs(((x * 2 + 0.5) % 1) - 0.5) * 40, 0, 1)
    return shade(img, f * seam)


def valance(a, b, w=64, h=32):
    """Scalloped edge of an awning, cut out below."""
    img = np.zeros((h, w, 4), np.float32)
    for i in range(4):
        c = a if i % 2 == 0 else b
        m = np.maximum(mask_circle(w, h, (i + 0.5) / 4, 0.62, 0.125), mask_rect(w, h, i / 4, -0.2, (i + 1) / 4, 0.62))
        img = draw(img, m, c)
        edge = np.clip(m - np.maximum(mask_circle(w, h, (i + 0.5) / 4, 0.55, 0.108), mask_rect(w, h, i / 4 + .015, -0.2, (i + 1) / 4 - .015, 0.58)), 0, 1)
        img = draw(img, edge, shade(solid(w, h, c), 0.6))
    img = draw(img, mask_rect(w, h, -1, 0, 2, 0.14), GOLD)
    img[..., 3] = (img[..., 3] > 0.5) * 1.0
    return img


def bulbs(on="#fff2b0", halo="#ffb040", off="#8a4a20", board="#5a1420", lit=(1, 1, 0, 0), h=16, edge=GOLD):
    """A painted board with a row of bulbs, some of them lit; a stepped scroll makes the light run."""
    w = h * len(lit)
    img = solid(w, h, board)
    if edge:
        img[:2] = rgb(edge); img[-2:] = rgb(edge) * 0.6
    x, y = grid(w, h)
    for i, l in enumerate(lit):
        cx = (i + 0.5) / len(lit)
        d = np.hypot((x - cx) * len(lit), y - 0.5)
        if l:
            img = mix(img, solid(w, h, halo), np.clip(1 - d * 1.7, 0, 1) ** 1.2)
        img = draw(img, np.clip((0.27 - d) * 14, 0, 1), on if l else off)
        if l:
            img = draw(img, np.clip((0.14 - d) * 14, 0, 1), "#ffffff")
    return img


def bulb_string(w=64, h=32, colors=("#ffd070", "#ff9040", "#ffe8a0", "#ff7050")):
    """Bulbs hanging from a cable, to hang on a strip."""
    img = np.zeros((h, w, 4), np.float32)
    x, y = grid(w, h)
    img = draw(img, mask_rect(w, h, -1, 0.1, 2, 0.2), "#141020")
    for i, c in enumerate(colors):
        cx = (i + 0.5) / len(colors)
        img = draw(img, mask_rect(w, h, cx - 0.02, 0.15, cx + 0.02, 0.4), "#141020")
        d = np.hypot((x - cx) * w, (y - 0.62) * h)
        img = draw(img, np.clip(8.0 - d, 0, 1), c)
        img = draw(img, np.clip(4.5 - d, 0, 1), "#fffbe0")
    img[..., 3] = (img[..., 3] > 0.5) * 1.0
    return img


def lattice(w=64, h=64, wood="#cfc6b8"):
    """Trestle timbers: posts, rails and a cross, holes between."""
    x, y = grid(w, h)
    bar = lambda d, t: np.clip((t - np.abs(d)) * w, 0, 1)
    img = np.zeros((h, w, 4), np.float32)
    grain = shade(solid(w, h, wood), 0.75 + 0.4 * noise(w, h, 16, 3, cells_y=4))
    for m, k in ((bar(x - y, 0.075), 0.62), (bar(x + y - 1, 0.075), 0.74), (bar(y - 0.05, 0.06), 0.9), (bar(x, 0.075), 1.0), (bar(x - 1, 0.075), 0.95)):
        img = draw(img, m, shade(grain, k))
    img[..., 3] = (img[..., 3] > 0.5) * 1.0
    return img


def track(w=64, h=64):
    """Coaster deck from above: sleepers over darkness and two bright rails."""
    x, y = grid(w, h)
    img = solid(w, h, "#171226")
    s = (y * 4) % 1
    wood = shade(solid(w, h, "#9a7a5c"), 0.7 + 0.5 * noise(w, h, 4, 8, cells_y=32))
    img = mix(img, wood, np.clip((0.30 - np.abs(s - 0.5)) * 12, 0, 1))
    img = shade(img, 1 - 0.35 * np.clip((s - 0.62) * 6, 0, 1))
    for cx in (0.2, 0.8):
        img = draw(img, np.clip((0.055 - np.abs(x - cx)) * w, 0, 1), "#4a4660")
        img = draw(img, np.clip((0.025 - np.abs(x - cx)) * w, 0, 1), "#c8d0f0")
    for cx in (0.5,):
        img = draw(img, np.clip((0.07 - np.abs(x - cx)) * w, 0, 1), shade(solid(w, h, "#6a5040"), 0.8 + 0.4 * noise(w, h, 16, 2)))
    return img


def fence(w=64, h=64):
    """Wrought iron: spears with a curl."""
    img = np.zeros((h, w, 4), np.float32)
    x, y = grid(w, h)
    c = "#4c4a72"
    for i in range(4):
        cx = (i + 0.5) / 4
        img = draw(img, mask_rect(w, h, cx - 0.022, 0.14, cx + 0.022, 1.1), c)
        img = draw(img, mask_poly(w, h, [(cx, 0.0), (cx + 0.055, 0.12), (cx, 0.2), (cx - 0.055, 0.12)]), "#8a86b8")
        r = np.hypot((x - cx - 0.125 + 0.5) % 1 - 0.5, y - 0.42)
        img = draw(img, np.clip((0.028 - np.abs(r - 0.085)) * w, 0, 1), c)
    for y0 in (0.26, 0.58, 0.9):
        img = draw(img, mask_rect(w, h, -1, y0 - 0.022, 2, y0 + 0.022), "#6a679a")
    img[..., 3] = (img[..., 3] > 0.5) * 1.0
    return img


def fir(w=32, h=64, seed=1):
    """A dark spruce for crossed planes."""
    rng = np.random.default_rng(seed)
    img = np.zeros((h, w, 4), np.float32)
    img = draw(img, mask_rect(w, h, 0.44, 0.85, 0.56, 1.1), "#3a2a30")
    for i in range(6, -1, -1):
        y0, y1, r = 0.02 + i * 0.115, 0.27 + i * 0.115, 0.12 + 0.058 * i
        pts = [(0.5, y0)]
        n = 5
        for k in range(n + 1):
            t = k / n
            pts += [(0.5 + r - 2 * r * t, y1 + 0.03 * rng.random() - 0.045 * math.sin(math.pi * t))]
            if k < n:
                pts += [(0.5 + r - 2 * r * (t + 0.5 / n), y1 - 0.05)]
        m = mask_poly(w, h, pts)
        x, y = grid(w, h)
        tone = shade(ramp(np.clip((y - y0) / (y1 - y0), 0, 1), "#5aa08c", "#1c4a4c", "#0f2a34"), 0.8 + 0.4 * noise(w, h, 8, seed + i))
        img = draw(img, m, tone)
    img[..., 3] = (img[..., 3] > 0.5) * 1.0
    return img


def treeline(w=128, h=32, seed=5, dark="#0c1430", light="#1c2c50"):
    """Far trees as one cut-out strip."""
    rng = np.random.default_rng(seed)
    img = np.zeros((h, w, 4), np.float32)
    for i in range(26):
        cx, top, r = rng.random(), rng.random() * 0.55, 0.035 + 0.03 * rng.random()
        c = mix(rgb(dark), rgb(light), np.float32(rng.random()))
        for s in (-1, 0, 1):
            pts = [(cx + s, top)]
            for k in range(1, 5):
                pts += [(cx + s + r * k / 4 * 1.0, top + (1.05 - top) * k / 4), (cx + s + r * k / 4 * 0.5, top + (1.05 - top) * k / 4 - 0.02)]
            pts += [(cx + s, 1.1)]
            pts += [(2 * (cx + s) - px, py) for px, py in reversed(pts[1:-1])]
            img = draw(img, mask_poly(w, h, pts), c)
    img = draw(img, mask_rect(w, h, -1, 0.82, 2, 1.2), dark)
    img[..., 3] = (img[..., 3] > 0.5) * 1.0
    return img


def board(string, w=64, h=32, paint="#7a1c2c", ink="#ffe9a8", line=GOLD, zoom=1, icon=None):
    """A painted sign with a double border."""
    img = shade(solid(w, h, paint), 0.85 + 0.3 * fbm(w, h, 4, 3, len(string)))
    img = draw(img, mask_rect(w, h, 0, 0, 1, 1) - mask_rect(w, h, 2 / w, 2 / h, 1 - 2 / w, 1 - 2 / h), line)
    img = draw(img, np.clip(mask_rect(w, h, 3 / w, 3 / h, 1 - 3 / w, 1 - 3 / h) - mask_rect(w, h, 4 / w, 4 / h, 1 - 4 / w, 1 - 4 / h), 0, 1),
               shade(solid(w, h, line), 0.55))
    rows = string.split("\n")
    for i, r in enumerate(rows):
        x = (w - (len(r) * 6 - 1) * zoom) // 2
        y = (h - len(rows) * 9 * zoom + 2 * zoom) // 2 + i * 9 * zoom
        img = text(img, r, x, y, ink, zoom, "#2a0c14")
    return img


def poster_boo(w=32, h=64):
    img = shade(solid(w, h, "#d8c090"), 0.8 + 0.3 * fbm(w, h, 4, 4, 3))
    img = draw(img, mask_rect(w, h, 0.08, 0.05, 0.92, 0.95), "#30285c")
    img = draw(img, mask_circle(w, h, 0.5, 0.42, 0.34), "#f4d468")
    img = draw(img, mask_circle(w, h, 0.5, 0.42, 0.26), "#f4f0ff")
    for x in (0.4, 0.6):
        img = draw(img, mask_circle(w, h, x, 0.38, 0.055), "#181028")
    img = draw(img, mask_rect(w, h, 0.38, 0.46, 0.62, 0.52, 0.03), "#a02030")
    img = draw(img, mask_rect(w, h, 0.08, 0.72, 0.92, 0.9), RED)
    return text(img, "BOO", 8, 48, "#ffe9a8")


def poster_star(w=32, h=64):
    img = shade(solid(w, h, "#d8c090"), 0.8 + 0.3 * fbm(w, h, 4, 4, 8))
    img = draw(img, mask_rect(w, h, 0.08, 0.05, 0.92, 0.95), "#1c6a68")
    x, y = grid(w, h)
    rays = np.sin(np.arctan2(y - 0.45, (x - 0.5) * 0.5) * 12) > 0
    img = np.where((rays & (mask_rect(w, h, 0.08, 0.05, 0.92, 0.95) > 0.5))[..., None], rgb("#2c8c80"), img).astype(np.float32)
    img = draw(img, mask_poly(w, h, [(px, 0.45 + (py - 0.45) * w / h) for px, py in star_points(0.5, 0.45, 0.4)]), "#ffd84a")
    return text(img, "WIN!", 5, 48, "#ffffff", 1, "#0c3a3a")


def poster_moon(w=32, h=64):
    img = shade(solid(w, h, "#d8c090"), 0.8 + 0.3 * fbm(w, h, 4, 4, 15))
    img = draw(img, mask_rect(w, h, 0.08, 0.05, 0.92, 0.95), "#a83a28")
    m = np.clip(mask_circle(w, h, 0.5, 0.4, 0.34) - mask_circle(w, h, 0.66, 0.36, 0.3), 0, 1)
    img = draw(img, m, "#ffe9a8")
    img = draw(img, mask_circle(w, h, 0.36, 0.36, 0.03), "#401010")
    return text(img, "12AM", 5, 48, "#ffe9a8", 1, "#401010")


def shelf(w=64, h=64, seed=0):
    """Prizes: two rows of little toys in front of a dark back wall."""
    rng = np.random.default_rng(seed)
    img = tg.stripes(w, h, "#3a2050", "#2c1840", repeat=4)
    cols = ["#e84848", "#f0c040", "#58b0e8", "#60c860", "#e888c0", "#f4ead8"]
    for r in range(2):
        y = 0.40 + r * 0.46
        for i in range(5):
            cx, c = (i + 0.5) / 5, cols[int(rng.integers(6))]
            kind = int(rng.integers(3))
            if kind == 0:
                img = draw(img, mask_circle(w, h, cx, y - 0.09, 0.075), c)
                img = draw(img, mask_circle(w, h, cx, y - 0.2, 0.055), c)
                for s in (-1, 1):
                    img = draw(img, mask_circle(w, h, cx + s * 0.045, y - 0.245, 0.022), c)
            elif kind == 1:
                img = draw(img, mask_poly(w, h, star_points(cx, y - 0.1, 0.1)), "#ffd84a")
            else:
                img = draw(img, mask_rect(w, h, cx - 0.035, y - 0.2, cx + 0.035, y, 0.02), c)
                img = draw(img, mask_rect(w, h, cx - 0.016, y - 0.26, cx + 0.016, y - 0.18), "#f4ead8")
            for s in (-1, 1):
                if kind == 0:
                    img = draw(img, mask_circle(w, h, cx + s * 0.02, y - 0.205, 0.011), "#181020")
        img = draw(img, mask_rect(w, h, -1, y, 2, y + 0.06), "#a8743c")
        img = draw(img, mask_rect(w, h, -1, y + 0.045, 2, y + 0.075), "#4c2c1c")
    return img


def panel(paint="#7a1c2c", line=GOLD, w=32, h=32, seed=0):
    """Painted wood with a gold moulding, for wagons, stalls and booths."""
    img = shade(solid(w, h, paint), 0.78 + 0.4 * noise(w, h, 8, seed, cells_y=3))
    a = mask_rect(w, h, 0.1, 0.1, 0.9, 0.9, 0.12) - mask_rect(w, h, 0.17, 0.17, 0.83, 0.83, 0.08)
    img = draw(img, np.clip(a, 0, 1), line)
    b = np.clip(mask_rect(w, h, 0.14, 0.14, 0.93, 0.93, 0.12) - mask_rect(w, h, 0.1, 0.1, 0.9, 0.9, 0.12), 0, 1)
    return shade(img, 1 - 0.4 * b)


def carousel_panel(w=64, h=64):
    """A painted night landscape in a gold frame with a mirror-bright moon."""
    img = ramp(grid(w, h)[1], "#2a2c80", "#7a50a8", "#f09a80")
    img = draw(img, mask_circle(w, h, 0.66, 0.34, 0.14), "#fff4c0")
    img = draw(img, mask_circle(w, h, 0.25, 0.98, 0.36), "#2c6a5c")
    img = draw(img, mask_circle(w, h, 0.78, 1.04, 0.36), "#1c4a54")
    for x, y in ((0.2, 0.2), (0.35, 0.36), (0.45, 0.17), (0.85, 0.16), (0.15, 0.42)):
        img = draw(img, mask_poly(w, h, star_points(x, y, 0.035)), "#ffffff")
    f = 1 - mask_rect(w, h, 0.09, 0.09, 0.91, 0.91, 0.18)
    img = draw(img, f, GOLD)
    ring = np.clip(mask_rect(w, h, 0.03, 0.03, 0.97, 0.97, 0.1) - mask_rect(w, h, 0.065, 0.065, 0.935, 0.935, 0.14), 0, 1)
    img = draw(img, ring, "#8a4a18")
    for x, y in ((0.07, 0.07), (0.93, 0.07), (0.07, 0.93), (0.93, 0.93)):
        img = draw(img, mask_circle(w, h, x, y, 0.06), "#fff2b0")
    return img


def window(w=32, h=32):
    x, y = grid(w, h)
    img = shade(ramp(y, "#fff0a8", "#ffb850", "#e07828"), 1.08 - 0.5 * np.hypot(x - 0.5, y - 0.4))
    frame = np.maximum.reduce([1 - mask_rect(w, h, 0.09, 0.09, 0.91, 0.91), mask_rect(w, h, 0.45, 0, 0.55, 1), mask_rect(w, h, 0, 0.45, 1, 0.55)])
    return draw(img, frame, "#4a2c22")


def ring_kerb(w=64, h=32):
    img = shade(solid(w, h, "#a81c28"), 0.85 + 0.25 * noise(w, h, 8, 2))
    img[:3] = rgb(GOLD); img[-3:] = rgb(GOLD) * 0.7
    for i in range(2):
        img = draw(img, mask_poly(w, h, [(px, 0.52 + (py - 0.52) * w / h) for px, py in star_points((i + 0.5) / 2, 0.52, 0.17)]), "#ffe9a8")
    return img


def star_canvas(w=64, h=64, back="#242060", star="#f0d070"):
    img = shade(solid(w, h, back), 0.85 + 0.25 * fbm(w, h, 4, 3, 5))
    for x, y, r in ((0.25, 0.25, 0.13), (0.75, 0.72, 0.13), (0.72, 0.24, 0.06), (0.22, 0.75, 0.06), (0.5, 0.5, 0.04)):
        img = draw(img, mask_poly(w, h, star_points(x, y, r)), star)
    return img


def truss(w=64, h=32, metal="#b8bce0"):
    """The wheel's rim and spokes: two rails and a zigzag."""
    x, y = grid(w, h)
    img = np.zeros((h, w, 4), np.float32)
    z = np.abs(((x * 2) % 1) - 0.5) * 2
    img = draw(img, np.clip((0.12 - np.abs(z * 0.8 + 0.1 - y)) * h, 0, 1), shade(solid(w, h, metal), 0.6))
    for y0 in (0.1, 0.9):
        img = draw(img, np.clip((0.1 - np.abs(y - y0)) * h, 0, 1), metal)
    img[..., 3] = (img[..., 3] > 0.5) * 1.0
    return img


def bleacher(w=64, h=64):
    img = tg.planks(w, h, "#7a5040", 4, seed=6)
    return shade(img, 1.0)


def sawdust(w=64, h=64):
    n = fbm(w, h, 8, 4, 21)
    return shade(ramp(n, "#8a6038", "#c89858", "#e8c488"), 0.85 + 0.3 * noise(w, h, 32, 6))


def moon_water(w=64, h=64):
    a, b = fbm(w, h, 4, 2, 2), fbm(w, h, 4, 2, 31)
    v = np.clip(1 - np.abs(a - b) * 3.0, 0, 1) ** 2
    return ramp(v, (0, "#0e1e52"), (0.6, "#1c3a80"), (0.9, "#4a74c8"), (1, "#c0d8ff"))


def pebbles(w=64, h=64):
    return tg.cobble(w, h, "#8c86a8", "#3a3658", 60, 5, 0.35)


def ghost_eye(w=32, h=32):
    """Tall black oval with a burning pupil, cut out."""
    x, y = grid(w, h)
    img = with_alpha(solid(w, h, "#120a20"), mask_circle(w, h, 0.5, 0.5, 0.49) > 0.5)
    d = np.hypot((x - 0.52) / 0.8, (y - 0.58))
    c = mix(img[..., :3], ramp(np.clip(1 - d * 3, 0, 1), "#c02020", "#ffb030", "#fff8d0"), np.clip((0.3 - d) * 14, 0, 1))
    return np.dstack([c, img[..., 3]]).astype(np.float32)


def ghost_head(w=64, h=64):
    """A painted boo with a hole for the visitor's face."""
    img = np.zeros((h, w, 4), np.float32)
    img = draw(img, np.maximum(mask_circle(w, h, 0.5, 0.46, 0.44), mask_poly(w, h, [(0.3, 0.8), (0.74, 0.84), (0.96, 0.98), (0.6, 0.95)])), "#e8eafa")
    img = draw(img, mask_circle(w, h, 0.5, 0.5, 0.2), "#120a20")
    for s in (-1, 1):
        img = draw(img, mask_circle(w, h, 0.5 + s * 0.17, 0.2, 0.055), "#120a20")
        img = draw(img, mask_circle(w, h, 0.5 + s * 0.31, 0.44, 0.06), "#f0a0b0")
    img[..., 3] = (img[..., 3] > 0.5) * 1.0
    return img


def sky():
    """Midnight: stars, a huge moon in the north, violet mist and far woods along the horizon."""
    W = 504
    img = tg.sky_gradient((0, "#05061c"), (0.22, "#0c0e38"), (0.38, "#1e1a58"), (0.47, "#4a2c74"), (0.505, "#6a3f86"), (0.56, "#3a2660"), (1, "#2a1c4a"))
    img = tg.stars(img, 420, 3, 0.44, "#dfe6ff", 0.1)
    x, y = grid(W, W)
    cx, cy, ry = 0.592, 0.432, 0.052             # north of the park; the sky is stretched to 4:3 on screen
    d = np.hypot((x - cx) * 4 / 3, y - cy) / ry
    img = np.clip(img + (np.clip(1 - d / 4.2, 0, 1) ** 2.2)[..., None] * rgb("#6a62b0") * 0.9, 0, 1)
    face = 0.86 + 0.16 * fbm(W, W, 24, 4, 11)
    craters = np.zeros((W, W), np.float32)
    for u, v, r in ((-0.35, -0.25, 0.24), (0.28, 0.12, 0.3), (-0.1, 0.5, 0.18), (0.42, -0.42, 0.14), (-0.55, 0.28, 0.13), (0.02, -0.55, 0.12)):
        craters += np.clip(1.2 - np.hypot((x - cx) * 4 / 3 / ry - u, (y - cy) / ry - v) / r, 0, 1)
    disc = shade(solid(W, W, "#fff3cc"), face * (1 - 0.2 * np.clip(craters, 0, 1)) * (1.04 - 0.16 * d ** 3))
    img = mix(img, disc, np.clip((1 - d) * 14, 0, 1))
    img = tg.clouds(img, "#5a4690", 0.42, 6, 0.30, 0.53, 5, 0.55)
    for k, (h0, amp, c) in enumerate(((0.492, 0.030, "#3a2a68"), (0.507, 0.020, "#241c4c"))):
        ridge = h0 - amp * (fbm(W, 8, 6, 4, 40 + k)[0] - 0.2)
        spikes = 0.006 * np.abs(np.sin(np.arange(W) * (0.9 + 0.3 * k) + 3 * noise(W, 8, 40, 9 + k)[0])) * (k + 1)
        img = mix(img, solid(W, W, c), np.clip((y - (ridge - spikes)[None]) * 200, 0, 1) * np.clip((0.60 - y) * 14, 0, 1))
    return img.astype(np.float32)


def crate(w=32, h=32):
    img = tg.planks(w, h, "#9a7048", 4, vertical=True, seed=9)
    f = 1 - mask_rect(w, h, 0.14, 0.14, 0.86, 0.86)
    img = draw(img, np.clip((0.09 - np.abs(grid(w, h)[0] - grid(w, h)[1])) * w, 0, 1), "#a87c50")
    img = draw(img, f, shade(solid(w, h, "#b48858"), 0.8 + 0.4 * noise(w, h, 8, 3)))
    edge = np.clip(mask_rect(w, h, 0.10, 0.10, 0.90, 0.90) - mask_rect(w, h, 0.15, 0.15, 0.85, 0.85), 0, 1)
    return shade(draw(img, edge, "#4a3020"), 1.0)


def barrel(w=64, h=32):
    img = tg.planks(w, h, "#8a5c3c", 8, vertical=True, seed=3, nails=False)
    for y0 in (0.12, 0.8):
        img = draw(img, mask_rect(w, h, -1, y0, 2, y0 + 0.1), "#6a6480")
    return img


def hub(w=32, h=32, paint="#d8a838", spokes=8):
    """Wagon wheel."""
    x, y = grid(w, h)
    a, r = np.arctan2(y - 0.5, x - 0.5), np.hypot(x - 0.5, y - 0.5)
    img = np.zeros((h, w, 4), np.float32)
    s = np.abs(((a / math.tau * spokes) % 1) - 0.5) * math.tau * r / spokes
    img = draw(img, np.clip((0.035 - s) * w, 0, 1), paint)
    img = draw(img, np.clip((np.abs(r - 0.43) < 0.075) * 1.0, 0, 1), RED)
    img = draw(img, np.clip((0.12 - r) * w, 0, 1), paint)
    img[..., 3] = (img[..., 3] > 0.4) * 1.0
    return img


def popcorn(w=32, h=32):
    img = np.array(tg.cobble(w, h, "#fff4c8", "#e09830", 26, 4, 0.12))
    return img


def moon_face(w=64, h=64):
    x, y = grid(w, h)
    img = shade(solid(w, h, "#ffe9a0"), 0.88 + 0.2 * fbm(w, h, 4, 4, 3))
    for cx, cy, r in ((0.3, 0.3, 0.08), (0.7, 0.62, 0.1), (0.45, 0.8, 0.06)):
        img = draw(img, mask_circle(w, h, cx, cy, r), "#e8c878", 0.7)
    return img


def scale(w=32, h=128):
    """The high striker's ladder of marks."""
    y = grid(w, h)[1]
    img = ramp(1 - y, "#58b048", "#e8c040", "#d83030")
    for i in range(9):
        img = draw(img, mask_rect(w, h, 0.0, i / 9, 0.35 if i % 2 else 0.6, i / 9 + 0.012), "#fff4d0")
    img = draw(img, 1 - mask_rect(w, h, 0.08, -1, 0.92, 2), GOLD)
    return img


def plaster(color="#6a549c", amount=0.3, w=64, h=64):
    """Painted plaster with brush marks."""
    n = 0.6 * fbm(w, h, 4, 4, 14) + 0.4 * noise(w, h, 4, 3, cells_y=16)
    return shade(solid(w, h, color), 1 - amount / 2 + amount * n * 1.3)


def barber(a=RED, b=CREAM, w=64, h=64):
    """Slanting stripes for the helter-skelter's tower."""
    x, y = grid(w, h)
    t = (x + y) % 1
    img = mix(solid(w, h, a), solid(w, h, b), np.clip((np.abs(t - 0.5) - 0.25) * 40 + 0.5, 0, 1))
    return shade(img, 0.82 + 0.25 * fbm(w, h, 4, 4, 9) + 0.06 * np.cos(x * math.tau * 8))


def slide(w=64, h=64):
    """Worn, waxed boards along the slide."""
    img = tg.planks(w, h, "#d8923c", 6, vertical=True, seed=12, nails=False)
    x = grid(w, h)[0]
    return shade(img, 0.85 + 0.35 * np.exp(-((x - 0.5) / 0.2) ** 2))


def pad_star(w=32, h=32):
    img = solid(w, h, RED)
    img = draw(img, mask_circle(w, h, 0.5, 0.5, 0.48), CREAM)
    img = draw(img, mask_circle(w, h, 0.5, 0.5, 0.42), RED)
    return draw(img, mask_poly(w, h, star_points(0.5, 0.5, 0.36)), "#ffd848")


def carpet(w=32, h=32):
    img = shade(solid(w, h, "#6a1c3c"), 0.8 + 0.4 * noise(w, h, 16, 4))
    return draw(img, mask_poly(w, h, star_points(0.5, 0.5, 0.18)), "#a8622c", 0.7)


def crowd(w=128, h=32):
    """Rows of dim boos with eyes that catch the light."""
    img = np.zeros((h, w, 4), np.float32)
    for i, (dy, c) in enumerate(((0.10, "#5a5490"), (0.0, "#8480b8"), (0.16, "#665f9c"), (0.05, "#7a74ae"), (0.13, "#5a5490"), (0.02, "#8a86c0"), (0.11, "#6c66a4"), (0.06, "#766fae"))):
        cx, cy = (i + 0.5) / 8, 0.44 + dy
        img = draw(img, np.maximum(mask_circle(w, h, cx, cy, 0.062), mask_rect(w, h, cx - 0.058, cy, cx + 0.058, 2)), c)
        for s in (-1, 1):
            img = draw(img, mask_circle(w, h, cx + s * 0.02, cy - 0.02, 0.011), "#fff4b0")
        img = draw(img, mask_rect(w, h, cx - 0.018, cy + 0.2, cx + 0.018, cy + 0.28), "#1c1438")
    img[..., 3] = (img[..., 3] > 0.5) * 1.0
    return img


def balloon_star(w=32, h=32):
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = rgb("#ffe27a")
    img = draw(img, mask_poly(w, h, star_points(0.5, 0.5, 0.46)), "#ffe27a")
    img[..., 3] = (img[..., 3] > 0.5) * 1.0
    return img
