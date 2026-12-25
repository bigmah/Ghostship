"""The wing's own textures. Run it to look at them: python3 expansion/levels/castle/textures.py out.png"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "kit"))
import texgen as tg  # noqa: E402
from texgen import draw, fbm, grid, mask_circle, mask_poly, mask_rect, mix, noise, ramp, rgb, shade, solid, star_points, supersample, with_alpha  # noqa: E402


def lines(w, h, pts, width):
    """Mask of a polyline; points and width in fractions of the width."""
    x, y = grid(w, h)
    y = y * h / w
    d = np.full((h, w), 9.0, np.float32)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        ay, by = ay * h / w, by * h / w
        l2 = max(1e-9, (bx - ax) ** 2 + (by - ay) ** 2)
        t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l2, 0, 1)
        d = np.minimum(d, np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
    return np.clip((width / 2 - d) * w + 0.5, 0, 1)


# -- gallery --------------------------------------------------------------------------------------------------------
def runner(seed=4):
    """A long carpet that used to be red: gold border along both edges, lozenges, worn down the middle."""
    w, h = 64, 64
    x, y = grid(w, h)
    pile = 0.82 + 0.3 * noise(w, h, 32, seed) * 1.0
    img = solid(w, h, "#7d2536")
    d = np.abs((x - 0.5) * 2.2) + np.abs(((y * 1) % 1) - 0.5) * 2
    img = np.where((d < 0.78)[..., None], rgb("#91364a"), img)
    img = np.where(((d > 0.60) & (d < 0.70))[..., None], rgb("#b98a4c"), img)
    img = np.where((d < 0.22)[..., None], rgb("#b98a4c"), img)
    for a, b, c in ((0.0, 0.045, "#59202c"), (0.045, 0.10, "#c39a55"), (0.10, 0.13, "#59202c"), (0.13, 0.155, "#a87f45")):
        edge = np.minimum(x, 1 - x)
        img = np.where(((edge >= a) & (edge < b))[..., None], rgb(c), img)
    worn = np.clip(1 - np.abs(x - 0.5) * 3.2, 0, 1) * (0.35 + 0.65 * fbm(w, h, 6, 3, seed + 1))
    img = mix(img, solid(w, h, "#a5838a"), worn * 0.62)
    return np.clip(shade(img, pile), 0, 1)


def night_vault(seed=9, worn=1.0):
    """Ceiling paint: midnight blue with gold stars, flaking off."""
    w = h = 64
    img = shade(solid(w, h, "#26346e"), 0.78 + 0.45 * fbm(w, h, 5, 3, seed))
    for cx, cy, r in ((0.20, 0.22, 0.105), (0.70, 0.12, 0.05), (0.56, 0.46, 0.075), (0.16, 0.72, 0.06), (0.80, 0.74, 0.115), (0.42, 0.88, 0.045), (0.93, 0.40, 0.035)):
        img = draw(img, mask_poly(w, h, star_points(cx, cy, r, 0.42)), "#d6b45e")
    n = fbm(w, h, 5, 4, seed + 3)
    flake = np.clip((n - 0.74) * 14, 0, 1)
    img = mix(img, shade(solid(w, h, "#8d8a96"), 0.8 + 0.4 * noise(w, h, 16, seed)), flake * 0.75 * worn)
    return np.clip(img, 0, 1)


def lattice(moon=False, w=32, h=64):
    """A leaded window by night. Full bright."""
    def big(W, H):
        x, y = grid(W, H)
        sky = ramp(np.clip(y * 1.05 + 0.10 * (fbm(W, H, 3, 4, 5) - 0.5), 0, 1), "#0d1c4c", "#1d3b86", "#3f6fc0", "#8db6ea")
        r = np.random.default_rng(3 if moon else 8)
        for _ in range(16):
            sx, sy = r.random(), r.random() * 0.55
            sky = draw(sky, mask_circle(W, H, sx, sy, 0.014), "#e8f0ff", 0.9)
        if moon:
            d = np.hypot(x - 0.5, (y - 0.33) * H / W)
            sky = mix(sky, solid(W, H, "#cfe0ff"), np.clip(1 - d / 0.62, 0, 1) ** 1.6 * 0.75)
            sky = draw(sky, mask_circle(W, H, 0.5, 0.33, 0.25), "#fffbe6")
            for cx, cy, cr in ((0.42, 0.30, 0.055), (0.57, 0.36, 0.07), (0.50, 0.265, 0.035), (0.46, 0.385, 0.03)):
                sky = draw(sky, mask_circle(W, H, cx, cy, cr), "#e6dcb4")
        u, v = x * 3, y * 6
        a, b = np.abs(((u + v) % 1) - 0.5), np.abs(((u - v) % 1) - 0.5)
        lead = np.maximum(np.clip((a - 0.425) * 30, 0, 1), np.clip((b - 0.425) * 30, 0, 1))
        return mix(sky, solid(W, H, "#151a30"), lead * 0.92)
    return supersample(big, w, h)


def moon_patch(w=32, h=64):
    """The light such a window throws on the floor, as a soft alpha."""
    def big(W, H):
        x, y = grid(W, H)
        u, v = x * 3, y * 6
        a, b = np.abs(((u + v) % 1) - 0.5), np.abs(((u - v) % 1) - 0.5)
        lead = np.maximum(np.clip((a - 0.40) * 14, 0, 1), np.clip((b - 0.40) * 14, 0, 1))
        r = 0.44
        arch = np.where(y * H / W < r + 0.06, np.hypot(x - 0.5, y * H / W - r - 0.06) < r, np.abs(x - 0.5) < r)
        soft = np.clip((r - np.abs(x - 0.5)) * 9, 0, 1) * np.clip((1 - y) * 7, 0, 1) * arch
        m = soft * (1 - 0.72 * lead) * (0.72 + 0.28 * np.clip(1 - y, 0, 1))
        return with_alpha(solid(W, H, "#ffffff"), m)
    return supersample(big, w, h)


def beam(w=32, h=32):
    """Dusty light: strong at the top, gone at the bottom, soft sides."""
    x, y = grid(w, h)
    a = np.clip(1 - y, 0, 1) ** 1.3 * np.clip(y * 6, 0, 1) * np.clip((0.5 - np.abs(x - 0.5)) * 5, 0, 1) * (0.8 + 0.2 * noise(w, h, 6, 2, cells_y=1))
    return with_alpha(solid(w, h, "#ffffff"), a)


def cone_light():
    """The light under a lamp, seen from the side: 18 % at the shade, nothing at the bottom."""
    x, y = grid(32, 32)
    return with_alpha(solid(32, 32, "#ffffff"), 0.18 * np.clip(1 - y, 0, 1) ** 0.8)


def linen(seed=3):
    """Dust sheets: greyish white with soft creases and yellowed patches."""
    w = h = 32
    crease = np.abs(fbm(w, h, 4, 3, seed) - 0.5) * 2
    img = ramp(np.clip(0.35 + 0.75 * crease, 0, 1), "#a9a7ae", "#dcd8d2", "#f4f0e6")
    img = mix(img, solid(w, h, "#c9b48c"), np.clip((fbm(w, h, 3, 2, seed + 7) - 0.68) * 3, 0, 1) * 0.6)
    return shade(img, 0.92 + 0.16 * noise(w, h, 16, seed + 2))


def gilded(seed=0, color="#c08d3a"):
    """Moulding of a picture frame, light on top."""
    w = h = 32
    x, y = grid(w, h)
    band = 0.70 + 0.42 * np.sin(y * math.tau * 2 + 0.6) + 0.18 * np.sin(y * math.tau * 5)
    beads = np.where(np.abs(y - 0.5) < 0.09, 0.75 + 0.5 * np.cos(x * math.tau * 4), 1.0)
    return np.clip(shade(solid(w, h, color), band * beads * (0.85 + 0.3 * noise(w, h, 8, seed))), 0, 1)


def blank_canvas(seed=1, tone="#574a3c"):
    """What's left in an empty frame: the dark ghost of a picture."""
    w = h = 32
    x, y = grid(w, h)
    img = shade(solid(w, h, tone), 0.62 + 0.6 * fbm(w, h, 4, 4, seed))
    vig = np.clip(1.15 - np.hypot(x - 0.5, y - 0.5) * 1.1, 0.35, 1)
    img = shade(img, vig)
    crack = np.clip((np.abs(fbm(w, h, 5, 3, seed + 5) - 0.5) * -1 + 0.03) * 40, 0, 1)
    return mix(img, solid(w, h, "#2a221c"), crack * 0.6)


def ghost_canvas(kind, seed=1):
    """An empty canvas on which one can still see, paler, what used to be painted there."""
    def big(W, H):
        x, y = grid(W, H)
        img = shade(solid(W, H, "#8a6a4a"), 0.72 + 0.5 * fbm(W, H, 4, 4, seed)) * np.clip(1.22 - np.hypot(x - 0.5, y - 0.5) * 0.9, 0.5, 1)[..., None]
        pale = np.zeros((H, W), np.float32)
        put = lambda m, k=1.0: np.maximum(pale, m * k)
        if kind == "mill":
            pale = put(mask_poly(W, H, [(0.40, 0.92), (0.44, 0.46), (0.56, 0.46), (0.60, 0.92)]), 0.8)
            pale = put(mask_circle(W, H, 0.5, 0.45, 0.075))
            for k in range(4):
                t = math.radians(28 + 90 * k)
                c, s_ = math.cos(t), math.sin(t)
                q = [(0.06, -0.012), (0.36, -0.012), (0.36, 0.085), (0.10, 0.085)]
                pale = put(mask_poly(W, H, [(0.5 + u * c - v * s_, 0.42 + u * s_ + v * c) for u, v in q]))
        elif kind == "cake":
            for x0, x1, y0, y1 in ((0.16, 0.84, 0.66, 0.86), (0.25, 0.75, 0.46, 0.64), (0.34, 0.66, 0.28, 0.44)):
                pale = put(mask_rect(W, H, x0, y0, x1, y1, 0.02), 0.85)
                pale = put(mask_rect(W, H, x0 - 0.02, y0 - 0.01, x1 + 0.02, y0 + 0.045, 0.02))
            for cx in (0.42, 0.50, 0.58):
                pale = put(mask_rect(W, H, cx - 0.010, 0.16, cx + 0.010, 0.28))
        elif kind == "moon":
            pale = put(mask_circle(W, H, 0.5, 0.5, 0.22))
            u, v = (x - 0.5) * 0.93 + (y - 0.5) * 0.37, (y - 0.5) * 0.93 - (x - 0.5) * 0.37
            q = np.hypot(u, v * 3.4)
            band = np.clip((0.045 - np.abs(q - 0.37)) * 40, 0, 1)
            pale = put(band * np.where((v < 0) & (np.hypot(x - 0.5, y - 0.5) < 0.23), 0, 1))
        else:  # a cap over a big moustache
            pale = put(mask_circle(W, H, 0.5, 0.36, 0.20) * (y < 0.40))
            pale = put(mask_rect(W, H, 0.24, 0.37, 0.76, 0.425, 0.02))
            pale = put(mask_circle(W, H, 0.5, 0.52, 0.075))
            for s_ in (-1, 1):
                pale = put(mask_circle(W, H, 0.5 + 0.075 * s_, 0.62, 0.062))
                pale = put(mask_circle(W, H, 0.5 + 0.165 * s_, 0.605, 0.048))
        n = fbm(W, H, 5, 3, seed + 5)
        img = mix(img, shade(solid(W, H, "#f0dcae"), 0.9 + 0.2 * n), pale * np.clip(0.62 + (n - 0.5) * 1.6, 0.25, 0.92))
        crack = np.clip((0.022 - np.abs(fbm(W, H, 5, 3, seed + 9) - 0.5)) * 40, 0, 1)
        return mix(img, solid(W, H, "#3a2a1e"), crack * 0.45)
    return np.clip(supersample(big, 64, 64), 0, 1)


def portrait(seed=0):
    """A portrait that has faded to a silhouette with a crown."""
    w = h = 64
    img = shade(solid(w, h, "#6d5a4a"), 0.62 + 0.6 * fbm(w, h, 4, 4, seed + 2))
    dark = "#3a2d2c"
    img = draw(img, mask_circle(w, h, 0.5, 0.40, 0.165), dark, 0.85)
    img = draw(img, mask_poly(w, h, [(0.18, 1.0), (0.26, 0.70), (0.42, 0.60), (0.58, 0.60), (0.74, 0.70), (0.82, 1.0)]), dark, 0.85)
    img = draw(img, mask_poly(w, h, [(0.30, 0.36), (0.22, 0.62), (0.36, 0.66), (0.40, 0.4)]), dark, 0.8)
    img = draw(img, mask_poly(w, h, [(0.70, 0.36), (0.78, 0.62), (0.64, 0.66), (0.60, 0.4)]), dark, 0.8)
    img = draw(img, mask_poly(w, h, [(0.36, 0.27), (0.34, 0.12), (0.43, 0.19), (0.5, 0.09), (0.57, 0.19), (0.66, 0.12), (0.64, 0.27)]), "#a5803c", 0.9)
    img = draw(img, mask_circle(w, h, 0.5, 0.215, 0.028), "#7f2b34")
    x, y = grid(w, h)
    return np.clip(shade(img, np.clip(1.2 - np.hypot(x - 0.5, y - 0.5) * 1.1, 0.4, 1) * (0.92 + 0.16 * noise(w, h, 32, seed))), 0, 1)


def cobweb(w=32, h=32):
    """Fills the corner at the top left."""
    def big(W, H):
        x, y = grid(W, H)
        r, a = np.hypot(x, y), np.arctan2(y, x) / (math.pi / 2)
        m = np.zeros((H, W), np.float32)
        for k in (0.0, 0.2, 0.42, 0.66, 0.85, 1.0):
            m = np.maximum(m, np.clip(1 - np.abs(a - k) * math.pi / 2 * np.maximum(r, 0.05) / 0.018, 0, 1) * (r < 0.98))
        seg = np.abs(((a * 5) % 1) - 0.5) * 2
        for k in (0.22, 0.38, 0.55, 0.73, 0.92):
            m = np.maximum(m, np.clip(1 - np.abs(r - k * (0.90 + 0.10 * seg)) / 0.016, 0, 1) * (a > 0.0))
        return with_alpha(solid(W, H, "#ffffff"), m)
    img = supersample(big, w, h)
    img[..., 3] = np.clip(img[..., 3] * 1.3, 0, 0.8)
    img[..., :3] = 1
    return img


def velvet(color="#5c2550", seed=2):
    """Heavy curtain cloth with vertical nap."""
    w = h = 32
    n = noise(w, h, 16, seed, cells_y=3) * 0.7 + noise(w, h, 8, seed + 1, cells_y=2) * 0.5
    return shade(solid(w, h, color), 0.62 + 0.62 * n)


def door_spill(near, far):
    """Light that falls out under a door, brightest at the sill: v = 1 is the door's side."""
    x, y = grid(32, 32)
    img = np.zeros((32, 32, 4), np.float32)
    d = 1 - y                                      # 0 at the door
    img[..., :3] = np.array(near) * (1 - d[..., None]) + np.array(far) * d[..., None]
    side = np.clip((0.5 - np.abs(x - 0.5)) * (2.6 + 5 * (1 - d)), 0, 1)
    img[..., 3] = np.clip((0.86 * (1 - d) ** 1.8 + 0.5 * np.exp(-(d / 0.07) ** 2)) * side * np.clip((1 - d) * 5, 0, 1), 0, 1)
    return img


def shadow_blot():
    """Somebody's feet in front of the light."""
    x, y = grid(32, 32)
    img = np.zeros((32, 32, 4), np.float32)
    img[..., :3] = 0.05
    img[..., 3] = 0.8 * np.clip((0.5 - np.abs(x - 0.5)) * 6, 0, 1) * np.clip(y * 1.4, 0, 1)
    return img


def water_ring():
    x, y = grid(32, 32)
    d = np.hypot(x - 0.5, y - 0.5) * 2
    img = np.ones((32, 32, 4), np.float32)
    img[..., 3] = np.clip(1 - np.abs(d - 0.78) * 7, 0, 1) * 0.75 + np.clip(1 - np.abs(d - 0.40) * 8, 0, 1) * 0.35
    return img


DIGITS = {  # 6 x 13, strokes three wide where the shape allows it, like the 1 and the 3 on the castle's own doors
    "1": ("..###.", ".####.", "#####.", "..###.", "..###.", "..###.", "..###.", "..###.", "..###.", "..###.", "..###.", "######", "######"),
    "3": (".####.", "######", "##.###", "...###", "...###", "..###.", "..###.", "...###", "...###", "...###", "##.###", "######", ".####."),
    "5": ("######", "######", "###...", "###...", "#####.", "######", "...###", "...###", "...###", "...###", "##.###", "######", ".####."),
    "0": (".####.", "######", "###.##", "###.##", "###.##", "###.##", "###.##", "###.##", "###.##", "###.##", "###.##", "######", ".####."),
}


def star_sign(number):
    """The star on a door that asks for more than three of them: dull gold with a bright and a dark edge, dark red figures."""
    pts = star_points(0.5, 0.535, 0.535, 0.62)
    def big(W, H):
        x, y = grid(W, H)
        img = np.zeros((H, W, 4), np.float32)
        m = mask_poly(W, H, pts) > 0.5
        img[..., :3] = shade(solid(W, H, "#cdb414"), 1.12 - 0.26 * y + 0.06 * (0.5 - x))
        k = W * 2 // 32
        inside = lambda dx, dy: np.roll(np.roll(m, dy * k, 0), dx * k, 1)
        light = m & ~(inside(1, 1) & inside(1, 0))   # the two pixels that look to the top left
        dark = m & ~(inside(-1, -1) & inside(-1, 0))
        img[..., :3][dark] = rgb("#5a4a08")
        img[..., :3][light] = rgb("#f0ecd0")
        img[..., 3] = m
        return img
    img = supersample(big, 32, 32)
    alpha = img[..., 3] > 0.5
    img[..., :3] = np.clip(img[..., :3] / np.maximum(0.3, img[..., 3:]) if img[..., :3].max() < 0 else img[..., :3], 0, 1)
    x0 = 16 - (6 * len(number) + (len(number) - 1)) // 2
    for i, d in enumerate(number):
        for j, row in enumerate(DIGITS[d]):
            for k, c in enumerate(row):
                if c == "#":
                    below = j + 1 >= len(DIGITS[d]) or DIGITS[d][j + 1][k] != "#"
                    img[11 + j, x0 + i * 7 + k, :3] = rgb("#7a0808" if below else "#b80c0c")
    img[..., 3] = alpha
    return img


# -- nursery --------------------------------------------------------------------------------------------------------
def star_paper(seed=1):
    """Pastel stripes with stars and moons."""
    def big(W, H):
        x, y = grid(W, H)
        img = np.where((((x * 4) % 1) < 0.5)[..., None], rgb("#9cc0f4"), rgb("#c8e0ff"))
        for cx, cy, r, c in ((0.125, 0.18, 0.085, "#fff2b8"), (0.625, 0.18, 0.045, "#ffffff"), (0.375, 0.43, 0.045, "#ffffff"), (0.875, 0.43, 0.085, "#ffd9ea"),
                             (0.125, 0.70, 0.045, "#ffffff"), (0.625, 0.70, 0.085, "#fff2b8"), (0.375, 0.93, 0.055, "#ffd9ea"), (0.875, 0.93, 0.040, "#ffffff")):
            img = draw(img, mask_poly(W, H, star_points(cx, cy, r, 0.48)), c)
        return img
    return np.clip(shade(supersample(big, 64, 64), 0.97 + 0.04 * noise(64, 64, 32, seed)), 0, 1)


def toy_frieze():
    """A border of ducks and balls on cream."""
    def big(W, H):
        img = solid(W, H, "#fff0cf")
        img = draw(img, mask_rect(W, H, 0, 0, 1, 0.10), "#e8607c")
        img = draw(img, mask_rect(W, H, 0, 0.90, 1, 1), "#5a94e0")
        for cx in (0.25,):  # a duck, 2:1 picture
            img = draw(img, mask_poly(W, H, [(cx - 0.17, 0.50), (cx - 0.11, 0.60), (cx + 0.10, 0.60), (cx + 0.13, 0.52), (cx + 0.10, 0.80), (cx - 0.10, 0.80)]), "#ffc928")
            img = draw(img, mask_circle(W, H, cx + 0.07, 0.37, 0.075), "#ffc928")
            img = draw(img, mask_poly(W, H, [(cx + 0.13, 0.34), (cx + 0.21, 0.40), (cx + 0.13, 0.46)]), "#f07820")
            img = draw(img, mask_circle(W, H, cx + 0.085, 0.33, 0.014), "#30241c")
            img = draw(img, mask_poly(W, H, [(cx - 0.06, 0.60), (cx + 0.04, 0.60), (cx - 0.01, 0.73)]), "#e8a010")
        x, y = grid(W, H)
        d = np.hypot((x - 0.74) * W / H, y - 0.53)
        a = np.arctan2(y - 0.53, (x - 0.74) * W / H)
        wedge = ((a / math.tau * 6) % 1) < 0.5
        ball = np.where(wedge[..., None], rgb("#e23a4c"), rgb("#ffffff")) * (1.12 - 0.5 * np.clip(d + (y - 0.45), 0, 1))[..., None]
        return np.where((d < 0.27)[..., None], np.clip(ball, 0, 1), img)
    return supersample(big, 64, 32)


def beadboard(color="#eee6dc"):
    """White-painted boards with grooves."""
    w = h = 32
    x, y = grid(w, h)
    g = np.abs(((x * 4) % 1) - 0.5) * 2
    k = np.where(g > 0.86, 0.72, np.where(g > 0.72, 1.06, 0.98)) * (0.95 + 0.08 * noise(w, h, 12, 5, cells_y=3))
    return np.clip(shade(solid(w, h, color), k), 0, 1)


def letter_face(ch, color):
    """One side of an alphabet block."""
    def big(W, H):
        img = solid(W, H, color)
        img = draw(img, mask_rect(W, H, 0.08, 0.08, 0.92, 0.92, 0.10), "#f7e2b8")
        x, y = grid(W, H)
        return shade(img, 1.05 - 0.14 * y)
    img = supersample(big, 32, 32)
    img = tg.text(img, ch, 9, 6, color, 3)
    return np.clip(shade(img, 0.94 + 0.12 * noise(32, 32, 10, ord(ch), cells_y=3)), 0, 1)


def boards(color="#c99462", seed=2):
    return tg.planks(64, 64, color, n=4, seed=seed, gap=0.72)


def fur(color="#9a6236", seed=6):
    return shade(solid(32, 32, color), 0.72 + 0.55 * noise(32, 32, 20, seed) * (0.7 + 0.5 * noise(32, 32, 7, seed + 1)))


def quilt():
    """Patchwork for the cot."""
    cols = ["#f08aa8", "#fff0d0", "#7fb4ee", "#ffd66a", "#a8dca0", "#f4b0d0", "#8ac8e8", "#fff0d0"]
    def big(W, H):
        x, y = grid(W, H)
        i, j = np.floor(x * 4).astype(int), np.floor(y * 4).astype(int)
        img = np.array([rgb(c) for c in cols], np.float32)[(i + j * 3) % 8]
        e = np.minimum(np.minimum((x * 4) % 1, 1 - (x * 4) % 1), np.minimum((y * 4) % 1, 1 - (y * 4) % 1))
        return shade(img, 0.62 + 0.5 * np.clip(e * 5, 0, 1) ** 0.6)
    return supersample(big, 32, 32)


def soft_sky():
    """Nursery ceiling: a pale evening sky with round clouds."""
    img = shade(solid(64, 64, "#8eb8ee"), 0.96 + 0.08 * fbm(64, 64, 3, 2, 3))
    for cx, cy, k in ((0.26, 0.30, 1.0), (0.74, 0.72, 1.2)):
        for dx, dy, r in ((-0.10, 0.02, 0.06), (-0.03, -0.02, 0.09), (0.06, 0.0, 0.075), (0.13, 0.03, 0.05)):
            img = draw(img, mask_circle(64, 64, cx + dx * k, cy + dy * k, r * k), "#f4f8ff", 0.95)
    for cx, cy, r in ((0.72, 0.24, 0.05), (0.20, 0.76, 0.05), (0.46, 0.55, 0.03), (0.94, 0.45, 0.03)):
        img = draw(img, mask_poly(64, 64, star_points(cx, cy, r, 0.45)), "#fff4c0")
    return img


def dollhouse():
    """Front of a doll's house: door, windows with light in them."""
    def big(W, H):
        img = tg.stripes(W, H, "#f2b8c8", "#eeb0c2", angle=90, repeat=8)
        for x0, y0 in ((0.10, 0.12), (0.62, 0.12), (0.10, 0.58), (0.62, 0.58)):
            img = draw(img, mask_rect(W, H, x0 - 0.02, y0 - 0.02, x0 + 0.30, y0 + 0.30), "#ffffff")
            img = draw(img, mask_rect(W, H, x0 + 0.02, y0 + 0.02, x0 + 0.26, y0 + 0.26), "#ffd873")
            img = draw(img, mask_rect(W, H, x0 + 0.13, y0, x0 + 0.15, y0 + 0.28), "#ffffff")
            img = draw(img, mask_rect(W, H, x0, y0 + 0.13, x0 + 0.28, y0 + 0.15), "#ffffff")
        img = draw(img, mask_rect(W, H, 0.41, 0.62, 0.59, 1.0), "#ffffff")
        img = draw(img, mask_rect(W, H, 0.43, 0.65, 0.57, 1.0), "#4a86c8")
        return draw(img, mask_circle(W, H, 0.545, 0.83, 0.014), "#ffd23a")
    return supersample(big, 64, 64)


def glow_dots(seed=4):
    """Stars that shine in the dark, for the room behind the wall."""
    img = solid(64, 64, "#141a44")
    r = np.random.default_rng(seed)
    for _ in range(26):
        img = draw(img, mask_circle(64, 64, r.random(), r.random(), 0.012), "#8fa8f0")
    for cx, cy, k in ((0.24, 0.26, 0.10), (0.72, 0.62, 0.12), (0.62, 0.16, 0.055), (0.20, 0.74, 0.07), (0.47, 0.44, 0.045), (0.88, 0.32, 0.05)):
        img = draw(img, mask_poly(64, 64, star_points(cx, cy, k * 1.3, 0.45)), "#5a7a3a")
        img = draw(img, mask_poly(64, 64, star_points(cx, cy, k, 0.45)), "#d8ff8a")
    return img


# -- conservatory ---------------------------------------------------------------------------------------------------------
def terracotta(seed=3):
    """Old floor tiles, some of them mossy, laid diagonally with small blue insets."""
    def big(W, H):
        x, y = grid(W, H)
        base = shade(solid(W, H, "#c9794c"), 0.78 + 0.40 * fbm(W, H, 5, 3, seed))
        base = mix(base, solid(W, H, "#8a9a4a"), np.clip((fbm(W, H, 3, 3, seed + 4) - 0.66) * 5, 0, 1) * 0.65)
        gx, gy = np.abs(((x * 2) % 1) - 0.5) * 2, np.abs(((y * 2) % 1) - 0.5) * 2
        j = np.maximum(gx, gy)
        base = shade(base, np.where(j > 0.94, 0.52, np.where(j > 0.86, 1.10, 1.0)))
        for cx in (0, 0.5, 1.0):
            for cy in (0, 0.5, 1.0):
                r = np.abs(x - cx) + np.abs(y - cy)
                base = np.where((r < 0.105)[..., None], rgb("#5d4434"), base)
                base = np.where((r < 0.085)[..., None], rgb("#3f8f8a") * (0.9 + 0.35 * (cy - y + 0.05)[..., None] / 0.1), base)
        return np.clip(base, 0, 1)
    return supersample(big, 64, 64)


def garden_stone(seed=11):
    """Big pale blocks with moss in the joints."""
    img = tg.bricks(64, 64, "#cdbd9e", "#7d7a5c", rows=4, cols=2, joint=1, seed=seed, vary=0.16, bevel=0.28)
    return mix(img, solid(64, 64, "#6f8a3c"), np.clip((fbm(64, 64, 4, 4, seed + 2) - 0.60) * 4, 0, 1) * 0.6)


def frond(color="#4a9a34", tip="#a6c83c", w=32, h=64):
    """A palm leaf, stem at the bottom."""
    def big(W, H):
        img = np.zeros((H, W, 4), np.float32)
        y = grid(W, H)[1]
        img[..., :3] = mix(solid(W, H, color), solid(W, H, tip), np.clip(1.1 - y * 1.2, 0, 1))
        for i in range(17):
            t = i / 16
            y0 = 0.96 - 0.90 * t
            l = 0.48 * math.sin(math.pi * min(1, 0.16 + 0.90 * (1 - t))) ** 0.75
            for s in (-1, 1):
                a = (0.5, y0)
                tipx, tipy = 0.5 + s * l, y0 - 0.10 - 0.04 * t
                leaf = mask_poly(W, H, [(a[0], a[1] + 0.012), (0.5 + s * l * 0.55, (a[1] + tipy) / 2 + 0.030), (tipx, tipy), (0.5 + s * l * 0.5, (a[1] + tipy) / 2 - 0.016), (a[0], a[1] - 0.026)])
                img[..., 3] = np.maximum(img[..., 3], leaf)
                line = mask_poly(W, H, [(a[0], a[1] + 0.006), (tipx, tipy), (a[0], a[1] - 0.006)])
                img[..., :3] = mix(img[..., :3], solid(W, H, "#d6e88a"), line * 0.45)
        stem = mask_rect(W, H, 0.475, 0.05, 0.525, 1.0)
        img[..., 3] = np.maximum(img[..., 3], stem)
        img[..., :3] = mix(img[..., :3], solid(W, H, "#8a9a3a"), stem)
        return img
    return cut(supersample(big, w, h))


def cut(img, level=0.45, grow=3):
    """Hard edges for a cut-out; the colour runs on a little under the edge."""
    a = img[..., 3:]
    c = img[..., :3] / np.maximum(a, 0.05) if img[..., :3].max() < 0 else img[..., :3].copy()
    out = np.dstack([c, (a[..., 0] > level).astype(np.float32)])
    return np.clip(out, 0, 1)


def ivy(seed=2, w=64, h=64, dense=1.0):
    """Hanging ivy, thick at the top."""
    r = np.random.default_rng(seed)
    def big(W, H):
        img = np.zeros((H, W, 4), np.float32)
        img[..., :3] = rgb("#2f5e22")
        rr = np.random.default_rng(seed)
        strands = [(rr.random(), 0.35 + 0.65 * rr.random(), rr.random() * 6) for _ in range(11)]
        for x0, l, ph in strands:
            n = int(l * 30)
            for i in range(n):
                t = i / 30
                cx = (x0 + 0.03 * math.sin(t * 9 + ph)) % 1
                s = (0.040 + 0.028 * rr.random()) * (1.15 - 0.5 * t)
                a = rr.random() * 1.6 - 0.8
                col = rgb(["#3f7f2a", "#56983a", "#2f6a24", "#78ac3e", "#b8862a"][int(rr.random() ** 1.5 * 4.99)])
                px = cx + (rr.random() - 0.5) * 0.09
                for ox in (-1, 0, 1):
                    pts = [(0, 1.0), (0.9, 0.35), (0.62, -0.5), (0, -0.15), (-0.62, -0.5), (-0.9, 0.35)]
                    m = mask_poly(W, H, [(px + ox + s * (u * math.cos(a) - v * math.sin(a)), t + s * (u * math.sin(a) + v * math.cos(a))) for u, v in pts])
                    if m.max() > 0:
                        img[..., :3] = mix(img[..., :3], np.broadcast_to(col, (H, W, 3)), m)
                        img[..., 3] = np.maximum(img[..., 3], m)
        return img
    return cut(supersample(big, w, h, 2), 0.4)


def fern_bed(seed=1):
    """Undergrowth from above and from the side."""
    return tg.leaves(64, 64, "#1f4a1c", "#356f28", "#4f9434", "#86b43e", n=150, seed=seed)


def flowers(petal="#f0c040", heart="#a0481c", seed=0):
    """A clump of leaves with blossoms, cut out."""
    def big(W, H):
        img = np.zeros((H, W, 4), np.float32)
        img[..., :3] = rgb("#3f7f2e")
        rr = np.random.default_rng(seed)
        for i in range(26):
            x0, l = 0.5 + (rr.random() - 0.5) * 0.30, 0.35 + 0.6 * rr.random()
            x1 = 0.5 + (rr.random() - 0.5) * 0.95
            m = mask_poly(W, H, [(x0 - 0.03, 1), (x0 + 0.03, 1), ((x0 + x1) / 2 + 0.045, 1 - l * 0.55), (x1, 1 - l), ((x0 + x1) / 2 - 0.045, 1 - l * 0.6)])
            img[..., :3] = mix(img[..., :3], np.broadcast_to(rgb(["#2f6a26", "#4a8f34", "#6cab3c"][i % 3]), (H, W, 3)), m)
            img[..., 3] = np.maximum(img[..., 3], m)
        for cx, cy, r in ((0.28, 0.30, 0.115), (0.70, 0.22, 0.125), (0.50, 0.47, 0.10), (0.84, 0.52, 0.085), (0.15, 0.58, 0.08)):
            for k in range(6):
                a = math.tau * k / 6
                m = mask_circle(W, H, cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a), r * 0.46)
                img[..., :3] = mix(img[..., :3], np.broadcast_to(rgb(petal) * (0.86 + 0.14 * math.cos(a)), (H, W, 3)), m)
                img[..., 3] = np.maximum(img[..., 3], m)
            img[..., :3] = mix(img[..., :3], solid(W, H, heart), mask_circle(W, H, cx, cy, r * 0.36))
        return img
    return cut(supersample(big, 32, 32), 0.45)


def autumn_wood(haze=0.0, seed=5):
    """A wood of round treetops far away behind the glass, rows upon rows, lit from the left. haze: how much of the sky lies over it."""
    def big(W, H):
        img = solid(W, H, "#8a3a26")
        r = np.random.default_rng(seed)
        cols = [rgb(c) for c in ("#c8602c", "#d87a34", "#b8502c", "#dc8c3a", "#c86a30")]
        x, y = grid(W, H)
        for row in range(9):
            for k in range(7):
                cx, cy, rad = (k + 0.5 * (row % 2) + 0.5 * r.random()) / 7, (row + 0.4 * r.random()) / 9, 0.085 + 0.035 * r.random()
                c = cols[int(r.integers(5))]
                for ox in (-1, 0, 1):
                    for oy in (-1, 0, 1):
                        dx, dy = x - cx - ox, y - cy - oy
                        m = np.clip((rad - np.hypot(dx, dy)) * 60, 0, 1)
                        if m.max() > 0:
                            k_ = np.clip(1.02 - (dx + 1.3 * dy) / rad * 0.26, 0.62, 1.3)
                            img = mix(img, np.clip(c * k_[..., None], 0, 1), m)
        return img
    return np.clip(mix(supersample(big, 64, 64), solid(64, 64, "#ffb86b"), haze), 0, 1)


def autumn_leaf():
    def big(W, H):
        img = np.zeros((H, W, 4), np.float32)
        img[..., :3] = rgb("#e87a1e")
        pts = [(0.50, 0.02), (0.60, 0.24), (0.80, 0.16), (0.76, 0.38), (0.98, 0.46), (0.76, 0.60), (0.80, 0.80), (0.56, 0.72), (0.53, 0.98), (0.47, 0.98), (0.44, 0.72), (0.20, 0.80), (0.24, 0.60), (0.02, 0.46), (0.24, 0.38), (0.20, 0.16), (0.40, 0.24)]
        img[..., 3] = mask_poly(W, H, pts)
        x, y = grid(W, H)
        img[..., :3] = mix(img[..., :3], solid(W, H, "#ffc83a"), np.clip(1 - np.hypot(x - 0.5, y - 0.5) * 2.4, 0, 1) * 0.8)
        for (x1, y1) in ((0.5, 0.12), (0.90, 0.46), (0.10, 0.46), (0.72, 0.72), (0.28, 0.72)):
            img[..., :3] = mix(img[..., :3], solid(W, H, "#b03c14"), lines(W, H, [(0.5, 0.60), (x1, y1)], 0.03) * 0.7)
        return img
    return cut(supersample(big, 16, 16), 0.4)


def pane(w=32, h=32):
    """Reflections on glass."""
    x, y = grid(w, h)
    d = x + y
    a = np.where(((d > 0.55) & (d < 0.80)) | ((d > 0.90) & (d < 0.98)), 0.75, 0.16) * (0.8 + 0.4 * noise(w, h, 5, 3))
    return with_alpha(solid(w, h, "#fff4dc"), np.clip(a, 0, 1))


def fall(seed=5):
    """A narrow stream of water with soft sides."""
    w = h = 32
    x = grid(w, h)[0]
    n = noise(w, h, 7, seed, cells_y=3)
    img = ramp(np.clip(0.25 + 0.75 * n, 0, 1), "#58b8c4", "#a8ecdf", "#ffffff")
    return with_alpha(img, np.clip((0.5 - np.abs(x - 0.5)) * 3.4, 0, 1) * (0.62 + 0.38 * n))


def ripples(seed=2):
    w = h = 32
    n = np.abs(fbm(w, h, 4, 2, seed) - 0.5) * 2
    img = ramp(np.clip(1 - n * 2.2, 0, 1), "#2a8a9a", "#46aeb4", "#a8ecdf", "#f4fff0")
    return img


def pumpkin():
    x, y = grid(32, 32)
    k = 0.70 + 0.42 * np.abs(np.cos(x * math.pi * 4)) ** 0.6
    return np.clip(shade(solid(32, 32, "#ee7a16"), k * (1.08 - 0.25 * y) * (0.94 + 0.1 * noise(32, 32, 12, 4))), 0, 1)


# -- royal kitchen --------------------------------------------------------------------------------------------------------
def kitchen_floor(seed=2):
    """Cream and brick-red tiles, polished by many feet."""
    img = tg.tiles(64, 64, "#f0e2c4", "#b4483a", "#6a4a3c", n=2, joint=1, seed=seed, vary=0.05, bevel=0.22)
    x, y = grid(64, 64)
    return np.clip(shade(img, 0.90 + 0.22 * fbm(64, 64, 4, 3, seed)), 0, 1)


def delft():
    """White wall tiles with a blue flower on every other one."""
    def big(W, H):
        img = solid(W, H, "#f2f2ec")
        for cx, cy in ((0.25, 0.25), (0.75, 0.75)):
            for k in range(8):
                a = math.tau * k / 8
                img = draw(img, mask_circle(W, H, cx + 0.10 * math.cos(a), cy + 0.10 * math.sin(a), 0.040 if k % 2 else 0.055), "#2f62b8" if k % 2 else "#5a8ed8")
            img = draw(img, mask_circle(W, H, cx, cy, 0.045), "#f4c03a")
        for cx, cy in ((0.0, 0.0), (0.5, 0.0), (1.0, 0.0), (0.0, 0.5), (0.5, 0.5), (1.0, 0.5), (0.0, 1.0), (0.5, 1.0), (1.0, 1.0)):
            img = draw(img, mask_circle(W, H, cx, cy, 0.075), "#7aa4de")
        x, y = grid(W, H)
        j = np.maximum(np.abs(((x * 2) % 1) - 0.5), np.abs(((y * 2) % 1) - 0.5)) * 2
        return shade(img, np.where(j > 0.93, 0.66, np.where(j > 0.85, 1.04, 0.97)))
    return np.clip(supersample(big, 64, 64), 0, 1)


def sponge(seed=1):
    """Cake: two layers of sponge with jam and cream between them."""
    w, h = 32, 32
    x, y = grid(w, h)
    img = shade(solid(w, h, "#efb765"), 0.80 + 0.40 * noise(w, h, 16, seed))
    pores = noise(w, h, 24, seed + 3)
    img = mix(img, solid(w, h, "#c4803a"), np.clip((pores - 0.72) * 6, 0, 1) * 0.7)
    wob = 0.03 * np.sin(x * math.tau * 2)
    img = np.where((np.abs(y - 0.5 + wob) < 0.115)[..., None], rgb("#fff3e2"), img)
    img = np.where((np.abs(y - 0.5 + wob) < 0.055)[..., None], rgb("#d02a4a"), img)
    return np.clip(img, 0, 1)


def copper_plate():
    """One plate of the kitchen's hood: seams with rivets left and right, bright above, black from the smoke below."""
    def big(W, H):
        x, y = grid(W, H)
        img = ramp(np.clip(1 - y + 0.10 * (fbm(W, H, 3, 3, 6) - 0.5), 0, 1), "#7a3a1c", "#b45a2c", "#dc8448", "#f6b070")
        img = shade(img, 0.92 + 0.26 * np.exp(-((x - 0.32) / 0.12) ** 2) + 0.14 * (fbm(W, H, 4, 2, 3) - 0.5))
        e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y) * 2.4)
        img = shade(img, np.where(e < 0.025, 0.55, np.where(e < 0.06, 1.22, 1.0)))
        for k in range(5):
            for cx in (0.12, 0.88):
                img = draw(img, mask_circle(W, H, cx + 0.012, 0.11 + 0.195 * k + 0.012, 0.036), "#6a3018", 0.8)
                img = draw(img, mask_circle(W, H, cx, 0.11 + 0.195 * k, 0.032), "#ffc890")
        return img
    return np.clip(supersample(big, 32, 64), 0, 1)


def gingham(color="#d8404a"):
    w = h = 32
    x, y = grid(w, h)
    a, b = ((x * 4) % 1) < 0.5, ((y * 4) % 1) < 0.5
    img = np.where((a & b)[..., None], rgb(color), np.where((a | b)[..., None], (rgb(color) + 1.15) / 2, rgb("#fffaf2")))
    return np.clip(shade(img, 0.92 + 0.12 * noise(w, h, 24, 3)), 0, 1)


def stove_iron():
    w = h = 32
    x, y = grid(w, h)
    img = shade(solid(w, h, "#4c4e5a"), 0.82 + 0.3 * noise(w, h, 9, 4))
    e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    img = shade(img, np.where(e < 0.04, 0.55, np.where(e < 0.09, 1.35, 1.0)))
    for cx in (0.13, 0.87):
        for cy in (0.13, 0.87):
            img = draw(img, mask_circle(w, h, cx, cy, 0.045), "#8c90a4")
    return np.clip(img, 0, 1)


def embers():
    """Behind the stove door."""
    n = fbm(32, 32, 5, 3, 8)
    y = grid(32, 32)[1]
    return ramp(np.clip(n * 0.9 + (y - 0.4) * 0.7, 0, 1), "#7a1404", "#e8480c", "#ffa424", "#fff0a0")


def flame():
    def big(W, H):
        x, y = grid(W, H)
        img = np.zeros((H, W, 4), np.float32)
        w = 0.36 * np.clip(np.sin(np.clip((y - 0.02) * 0.98, 0, 1) ** 1.7 * math.pi), 0, 1) ** 0.7
        d = np.abs(x - 0.5 - 0.05 * np.sin(y * 7)) / np.maximum(w, 0.001)
        img[..., :3] = ramp(np.clip(1.1 - d, 0, 1), "#ff5a10", "#ffb020", "#fff4b0")
        img[..., 3] = np.clip((1 - d) * 5, 0, 1)
        return img
    return supersample(big, 32, 32)


def steam():
    n = fbm(32, 32, 4, 3, 5)
    x, y = grid(32, 32)
    a = np.clip((n - 0.38) * 2.2, 0, 1) * np.clip((0.5 - np.abs(x - 0.5)) * 3.4, 0, 1)
    return with_alpha(solid(32, 32, "#ffffff"), a)


def sackcloth(seed=2):
    w = h = 32
    x, y = grid(w, h)
    weave = 0.86 + 0.12 * np.sin(x * math.tau * 16) * np.sin(y * math.tau * 16) + 0.2 * (fbm(w, h, 4, 3, seed) - 0.5)
    return np.clip(shade(solid(w, h, "#c8a878"), weave), 0, 1)


def jar(fill="#e8566a", lid="#c83a3a", seed=0):
    """Sweets in a glass jar, seen from the side."""
    def big(W, H):
        img = solid(W, H, "#bcd8e4")
        rr = np.random.default_rng(seed)
        cols = [rgb(fill), np.clip(rgb(fill) * 1.25 + 0.1, 0, 1), rgb("#fff4d8"), np.clip(rgb(fill) * 0.8, 0, 1)]
        for i in range(70):
            cy = 1 - 0.78 * (i / 70)
            m = mask_circle(W, H, rr.random(), cy, 0.085)
            img = mix(img, np.broadcast_to(cols[i % 4], (H, W, 3)), m)
            img = mix(img, solid(W, H, "#ffffff"), mask_circle(W, H, rr.random(), cy, 0.012))
        x, y = grid(W, H)
        img = draw(img, mask_rect(W, H, 0, 0, 1, 0.12), lid)
        return shade(img, 0.82 + 0.36 * np.clip(1 - np.abs(x - 0.3) * 3, 0, 1) + 0.0 * y)
    return np.clip(supersample(big, 32, 32), 0, 1)


def ginger():
    """A gingerbread man."""
    def big(W, H):
        img = np.zeros((H, W, 4), np.float32)
        img[..., :3] = rgb("#b86a2c")
        m = np.maximum.reduce([mask_circle(W, H, 0.5, 0.21, 0.17), mask_rect(W, H, 0.36, 0.30, 0.64, 0.72, 0.1), mask_poly(W, H, [(0.10, 0.36), (0.90, 0.36), (0.94, 0.50), (0.06, 0.50)]),
                               mask_poly(W, H, [(0.36, 0.62), (0.52, 0.62), (0.44, 0.98), (0.22, 0.98)]), mask_poly(W, H, [(0.48, 0.62), (0.64, 0.62), (0.78, 0.98), (0.56, 0.98)])])
        img[..., 3] = m
        for cx, cy, r, c in ((0.43, 0.18, 0.025, "#fff6e0"), (0.57, 0.18, 0.025, "#fff6e0"), (0.5, 0.46, 0.035, "#d8303a"), (0.5, 0.60, 0.035, "#3a9a4a")):
            img[..., :3] = mix(img[..., :3], solid(W, H, c), mask_circle(W, H, cx, cy, r))
        for pts in ([(0.42, 0.26), (0.5, 0.30), (0.58, 0.26)], [(0.12, 0.40), (0.12, 0.47)], [(0.88, 0.40), (0.88, 0.47)], [(0.26, 0.90), (0.42, 0.92)], [(0.58, 0.92), (0.74, 0.90)]):
            img[..., :3] = mix(img[..., :3], solid(W, H, "#fff6e0"), lines(W, H, pts, 0.035))
        return img
    return cut(supersample(big, 32, 32), 0.45)


def beams(seed=7):
    return tg.planks(64, 64, "#7a5030", n=4, seed=seed, gap=0.6, nails=False)


# -- observatory ----------------------------------------------------------------------------------------------------------
def deep_sky(seed=3):
    """Stars and a nebula, tiles."""
    def big(W, H):
        a, b = fbm(W, H, 3, 4, seed), fbm(W, H, 3, 4, seed + 9)
        img = shade(solid(W, H, "#0a1244"), 0.8 + 0.4 * a)
        img = mix(img, solid(W, H, "#5a2aa0"), np.clip((a - 0.52) * 2.6, 0, 1) * 0.65)
        img = mix(img, solid(W, H, "#2a78c8"), np.clip((b - 0.56) * 2.8, 0, 1) * 0.6)
        r = np.random.default_rng(seed)
        for _ in range(60):
            img = draw(img, mask_circle(W, H, r.random(), r.random(), 0.006 + 0.004 * r.random()), "#dfe8ff", 0.9)
        for cx, cy, s in ((0.2, 0.3, 0.05), (0.7, 0.15, 0.035), (0.55, 0.7, 0.055), (0.88, 0.55, 0.03)):
            img = draw(img, mask_poly(W, H, star_points(cx, cy, s, 0.20, 4)), "#ffffff")
        return img
    return np.clip(supersample(big, 64, 64), 0, 1)


def books(seed=1):
    """Two shelves full of books."""
    def big(W, H):
        img = solid(W, H, "#2a160c")
        r = np.random.default_rng(seed)
        cols = ["#8a2430", "#2a4a8a", "#2f6a3c", "#b0802c", "#5a2f6e", "#7a4a2a", "#26606a", "#a8482c"]
        for row in (0, 1):
            y1 = (row + 0.90) / 2
            x0 = 0.015
            while x0 < 0.97:
                w = 0.035 + 0.035 * r.random()
                h = 0.32 + 0.09 * r.random()
                if r.random() < 0.07:
                    x0 += 0.05
                    continue
                c = rgb(cols[int(r.integers(len(cols)))])
                x1 = min(0.985, x0 + w)
                m = mask_rect(W, H, x0, y1 - h, x1, y1)
                xx = grid(W, H)[0]
                k = 0.66 + 0.55 * np.clip(1 - np.abs((xx - x0) / (x1 - x0) - 0.4) * 1.7, 0, 1)
                img = mix(img, np.broadcast_to(c, (H, W, 3)) * k[..., None], m)
                for yy in (0.18, 0.78):
                    img = draw(img, mask_rect(W, H, x0 + 0.004, y1 - h * yy - 0.012, x1 - 0.004, y1 - h * yy), "#e0b856", 0.9)
                x0 = x1 + 0.003
            img = draw(img, mask_rect(W, H, 0, y1, 1, (row + 1) / 2), "#6e4222")
            img = draw(img, mask_rect(W, H, 0, y1, 1, y1 + 0.02), "#9a6434")
        return img
    return np.clip(supersample(big, 64, 64), 0, 1)


def walnut(seed=4):
    """Dark panelling: a frame with a raised field."""
    def big(W, H):
        x, y = grid(W, H)
        grain = 0.80 + 0.36 * noise(W, H, 6, seed, cells_y=2) * 0.6 + 0.16 * noise(W, H, 24, seed + 1, cells_y=3)
        img = shade(solid(W, H, "#6a3f22"), grain)
        d = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
        k = np.where(d < 0.012, 0.45, np.where(np.abs(d - 0.13) < 0.018, 0.42, np.where(np.abs(d - 0.165) < 0.018, 1.45, np.where(np.abs(d - 0.235) < 0.012, 0.70, 1.0))))
        return shade(img, k)
    return np.clip(supersample(big, 64, 64), 0, 1)


def marble(color="#22346e", seed=2):
    n = fbm(64, 64, 4, 5, seed)
    img = shade(solid(64, 64, color), 0.78 + 0.45 * n)
    return mix(img, solid(64, 64, "#9ab4e8"), np.clip((0.022 - np.abs(fbm(64, 64, 3, 4, seed + 4) - 0.5)) * 40, 0, 1) * 0.10)


def star_chart(seed=1):
    """An old map of the sky on parchment."""
    def big(W, H):
        img = shade(solid(W, H, "#dcc490"), 0.80 + 0.32 * fbm(W, H, 4, 4, seed))
        x, y = grid(W, H)
        for r in (0.42, 0.40, 0.26, 0.10):
            d = np.hypot(x - 0.5, y - 0.5)
            img = mix(img, solid(W, H, "#5a4a7a"), np.clip(1 - np.abs(d - r) / 0.008, 0, 1) * 0.8)
        disc_ = np.hypot(x - 0.5, y - 0.5) < 0.40
        img = np.where(disc_[..., None], mix(img, solid(W, H, "#2c3f7e"), 0.72), img)
        rr = np.random.default_rng(seed)
        for _ in range(4):
            a, d = rr.random() * math.tau, 0.12 + 0.18 * rr.random()
            px, py = 0.5 + d * math.cos(a), 0.5 + d * math.sin(a)
            pts = [(px, py)]
            for _ in range(4):
                b = rr.random() * math.tau
                q = (pts[-1][0] + 0.10 * math.cos(b), pts[-1][1] + 0.10 * math.sin(b))
                if math.hypot(q[0] - 0.5, q[1] - 0.5) < 0.37:
                    pts.append(q)
            if len(pts) > 1:
                img = mix(img, solid(W, H, "#c8d4ff"), lines(W, H, pts, 0.008) * 0.8)
            for q in pts:
                img = draw(img, mask_poly(W, H, star_points(q[0], q[1], 0.030, 0.4)), "#ffe07a")
        e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
        return shade(img, np.where(e < 0.02, 0.6, 1.0))
    return np.clip(supersample(big, 64, 64), 0, 1)


def planet(kind):
    x, y = grid(32, 32)
    n = fbm(32, 32, 4, 4, sum(map(ord, kind)))
    if kind == "moss":
        return ramp(n, "#2f7fc0", "#48a8dc", "#4f9a3a", "#8fc84a")
    if kind == "desert":
        return shade(ramp(np.clip(n + 0.12 * np.sin(y * 40), 0, 1), "#a8401c", "#d8682c", "#f0a058"), 1.0)
    if kind == "ice":
        return ramp(n, "#5ab4ec", "#a8e0fc", "#f4fcff")
    bands = 0.5 + 0.5 * np.sin(y * math.tau * 3 + n * 2.5)
    return ramp(bands, "#c87840", "#f0c890", "#fff0c8", "#d89058")


# -- old cellar ------------------------------------------------------------------------------------------------------------
def poster(kind, seed=0):
    """A fair's bill, faded and torn."""
    def big(W, H):
        paper, ink = {"wheel": ("#d8b87c", "#8a2c34"), "tent": ("#ccb68c", "#a83428"), "ghost": ("#b8a0b4", "#3c2c5c"), "strong": ("#d4a868", "#2c4a6c")}[kind]
        img = shade(solid(W, H, paper), 0.86 + 0.24 * fbm(W, H, 4, 4, seed + 1))
        a = H / W  # y runs 0..1 over the height; circles need it
        c = lambda cx, cy, r: (np.hypot(grid(W, H)[0] - cx, (grid(W, H)[1] - cy) * a) < r).astype(np.float32)
        img = draw(img, mask_rect(W, H, 0.05, 0.03, 0.95, 0.97) - mask_rect(W, H, 0.09, 0.055, 0.91, 0.945), ink, 0.85)
        if kind == "wheel":
            img = np.where((np.abs(np.hypot(grid(W, H)[0] - 0.5, (grid(W, H)[1] - 0.45) * a) - 0.30) < 0.022)[..., None], rgb(ink), img)
            for k in range(8):
                t = math.tau * k / 8
                img = mix(img, solid(W, H, ink), lines(W, H, [(0.5, 0.45), (0.5 + 0.30 * math.cos(t), 0.45 + 0.30 * math.sin(t) / a)], 0.022))
                img = mix(img, solid(W, H, ["#e0b03a", "#3a7a8a"][k % 2]), c(0.5 + 0.30 * math.cos(t), 0.45 + 0.30 * math.sin(t) / a, 0.07))
            img = mix(img, solid(W, H, ink), lines(W, H, [(0.30, 0.74), (0.5, 0.45), (0.70, 0.74)], 0.04))
        elif kind == "tent":
            for i in range(6):
                x0, x1 = 0.18 + 0.64 * i / 6, 0.18 + 0.64 * (i + 1) / 6
                col = ink if i % 2 == 0 else "#f0dcb0"
                img = draw(img, mask_poly(W, H, [(0.5, 0.20), (x1, 0.46), (x0, 0.46)]), col)
                img = draw(img, mask_rect(W, H, x0, 0.46, x1, 0.70), col)
            img = draw(img, mask_poly(W, H, [(0.5, 0.48), (0.60, 0.70), (0.40, 0.70)]), "#2a1a24")
            img = draw(img, mask_poly(W, H, [(0.5, 0.12), (0.66, 0.15), (0.5, 0.18)]), "#e0b03a")
        elif kind == "ghost":
            img = mix(img, solid(W, H, "#f0e8f4"), c(0.5, 0.42, 0.27))
            for s in (-1, 1):
                img = mix(img, solid(W, H, ink), c(0.5 + s * 0.10, 0.385, 0.045))
                img = mix(img, solid(W, H, "#f0e8f4"), c(0.5 + s * 0.27, 0.45, 0.075))
            img = mix(img, solid(W, H, "#a83448"), c(0.5, 0.49, 0.085))
        else:
            img = draw(img, mask_rect(W, H, 0.46, 0.16, 0.54, 0.70), ink)
            img = mix(img, solid(W, H, "#e0b03a"), c(0.5, 0.17, 0.11))
            for k in range(5):
                img = draw(img, mask_rect(W, H, 0.38, 0.28 + 0.08 * k, 0.62, 0.30 + 0.08 * k), "#a83428")
            img = draw(img, mask_rect(W, H, 0.28, 0.66, 0.72, 0.72), ink)
        for i, (y0, w) in enumerate(((0.78, 0.60), (0.84, 0.44), (0.895, 0.52))):
            for k in range(9):
                x0 = 0.5 - w / 2 + w * k / 9
                if (k * 7 + i * 3 + seed) % 5:
                    img = draw(img, mask_rect(W, H, x0, y0, x0 + w / 11, y0 + 0.030), ink, 0.8)
        n = fbm(W, H, 4, 4, seed + 7)
        img = mix(img, solid(W, H, "#efe0bc"), np.clip((n - 0.60) * 5, 0, 1) * 0.55)
        x, y = grid(W, H)
        edge = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y) * a) + 0.10 * (n - 0.5)
        torn = (edge > 0.005) & ~((x + (1 - y) * 0.8 > 1.62 + 0.4 * (n - 0.5)) & (seed % 2 == 0))
        return with_alpha(img, torn.astype(np.float32))
    return cut(supersample(big, 32, 64), 0.5)


def cobbles(seed=4):
    return tg.cobble(64, 64, "#8a7f7c", "#3a3236", n=26, seed=seed, vary=0.24)


def canvas_stripes(a="#b8343c", b="#e8d6b0", seed=3):
    img = tg.stripes(32, 32, a, b, repeat=2)
    n = fbm(32, 32, 4, 3, seed)
    return np.clip(mix(shade(img, 0.82 + 0.32 * n), solid(32, 32, "#8a7a68"), np.clip((n - 0.62) * 4, 0, 1) * 0.5), 0, 1)


def ticket_sign():
    img = solid(64, 32, "#7a2030")
    img = draw(img, mask_rect(64, 32, 0.03, 0.06, 0.97, 0.94, 0.03), "#e8c060")
    img = draw(img, mask_rect(64, 32, 0.055, 0.12, 0.945, 0.88, 0.03), "#5a1626")
    img = tg.text(img, "TICKETS", 11, 7, "#ffe39a")
    img = tg.text(img, "CLOSED", 14, 18, "#d88a70")
    return np.clip(shade(img, 0.84 + 0.26 * noise(64, 32, 16, 3)), 0, 1)


def barrel_wood(seed=5):
    return tg.planks(32, 32, "#8a5a34", n=4, vertical=True, seed=seed, gap=0.55, nails=False)


def damp_brick(patched=True, seed=6):
    """Old brick; patched: with a trace of whitewash."""
    img = tg.bricks(64, 64, "#836250", "#5c4c46", rows=8, cols=4, joint=1, seed=seed, vary=0.24, bevel=0.2)
    if not patched:
        return img
    n = fbm(64, 64, 3, 4, seed + 2)
    return np.clip(mix(img, shade(solid(64, 64, "#9a7c68"), 0.86 + 0.3 * noise(64, 64, 20, 2)), np.clip((n - 0.60) * 3, 0, 1) * 0.3), 0, 1)


def whitewash(seed=3):
    """One big patch of whitewash that is still on the wall, crumbling at its edge."""
    def big(W, H):
        x, y = grid(W, H)
        n = fbm(W, H, 7, 4, seed)
        d = (np.abs((x - 0.5) * 2.0) ** 4 + np.abs((y - 0.5) * 2.0) ** 4) ** 0.25  # nearly a rectangle
        a = np.clip((0.86 - d + (n - 0.5) * 1.1) * 9, 0, 1)
        img = shade(solid(W, H, "#d8c6aa"), 0.78 + 0.32 * fbm(W, H, 6, 3, seed + 3) + 0.06 * (0.5 - y))
        return with_alpha(mix(img, solid(W, H, "#8a7260"), np.clip(1 - a, 0, 1) * 0.8), a)
    return supersample(big, 64, 32)


if __name__ == "__main__":
    own = [ghost_canvas("mill"), ghost_canvas("cake"), ghost_canvas("moon"), ghost_canvas("cap"), copper_plate(), fall(), runner(), night_vault(), lattice(), lattice(True), moon_patch(), beam(), linen(), gilded(), blank_canvas(), portrait(), cobweb(),
           velvet(), star_sign("5"), star_sign("10"),
           star_paper(), toy_frieze(), beadboard(), letter_face("A", "#d8303a"), boards(), fur(), quilt(), soft_sky(), dollhouse(), glow_dots(),
           terracotta(), garden_stone(), frond(), ivy(), fern_bed(), flowers(), flowers("#e8566a", "#fff0a0", 4), autumn_wood(), autumn_leaf(), pane(), ripples(), pumpkin(),
           kitchen_floor(), delft(), sponge(), gingham(), stove_iron(), embers(), flame(), steam(), sackcloth(), jar(), jar("#3fa85a", "#2f62b8", 3), ginger(), beams(),
           deep_sky(), books(), walnut(), marble(), star_chart(), planet("moss"), planet("desert"), planet("ice"), planet("rings"),
           poster("wheel", 1), poster("tent", 2), poster("ghost", 3), poster("strong", 4), whitewash(), cobbles(), canvas_stripes(), ticket_sign(), barrel_wood(), damp_brick()]
    if len(sys.argv) > 2:
        own = own[int(sys.argv[2]):]
    big = []
    for t in own:
        if t.shape[2] == 4:
            t = np.dstack([t[..., :3] * t[..., 3:] + np.array([0.25, 0.25, 0.3]) * (1 - t[..., 3:]), np.ones(t.shape[:2])])
        big.append(t.astype(np.float32))
    tg.sheet(sys.argv[1], big, 4, 7)
