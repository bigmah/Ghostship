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


def night_vault(seed=9):
    """Ceiling paint: midnight blue with gold stars, flaking off."""
    w = h = 64
    img = shade(solid(w, h, "#26346e"), 0.78 + 0.45 * fbm(w, h, 5, 3, seed))
    for cx, cy, r in ((0.20, 0.22, 0.105), (0.70, 0.12, 0.05), (0.56, 0.46, 0.075), (0.16, 0.72, 0.06), (0.80, 0.74, 0.115), (0.42, 0.88, 0.045), (0.93, 0.40, 0.035)):
        img = draw(img, mask_poly(w, h, star_points(cx, cy, r, 0.42)), "#d6b45e")
    n = fbm(w, h, 5, 4, seed + 3)
    flake = np.clip((n - 0.74) * 14, 0, 1)
    img = mix(img, shade(solid(w, h, "#8d8a96"), 0.8 + 0.4 * noise(w, h, 16, seed)), flake * 0.75)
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
    a = np.clip(1 - y, 0, 1) ** 1.3 * np.clip((0.5 - np.abs(x - 0.5)) * 5, 0, 1) * (0.8 + 0.2 * noise(w, h, 6, 2, cells_y=1))
    return with_alpha(solid(w, h, "#ffffff"), a)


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


def star_sign(number):
    """The star on a door that asks for more than three of them."""
    def big(W, H):
        x, y = grid(W, H)
        img = np.zeros((H, W, 4), np.float32)
        outer, inner = star_points(0.5, 0.53, 0.53, 0.50), star_points(0.5, 0.53, 0.43, 0.50)
        lit = np.clip(0.62 + 0.75 * (1 - y) + 0.25 * (0.5 - x), 0, 1.25)
        img[..., :3] = rgb("#e79a16") * lit[..., None]
        img[..., 3] = mask_poly(W, H, outer) > 0.5
        img = draw(img, mask_poly(W, H, inner), ramp(np.clip((y - 0.2) * 1.5, 0, 1), "#fff27a", "#ffd62a", "#f0a818"))
        return img
    img = supersample(big, 32, 32)
    img[..., 3] = img[..., 3] > 0.5
    img[..., :3] = np.clip(img[..., :3] / np.maximum(0.25, supersample(lambda W, H: np.repeat(mask_poly(W, H, star_points(0.5, 0.53, 0.53, 0.50))[..., None], 3, 2), 32, 32)), 0, 1)
    x = 16 - 3 * len(number)
    out = img.copy()
    for ox, oy in ((0, 1), (1, 0), (1, 1), (-1, 0), (0, -1), (-1, -1), (1, -1), (-1, 1)):
        out = tg.text(out, number, x + ox, 13 + oy, "#ffe98c")
    out = tg.text(out, number, x, 13, "#c81410")
    out = tg.text(out, number, x + 1, 13, "#c81410") if len(number) == 1 else out
    out[..., 3] = img[..., 3]
    return out


if __name__ == "__main__":
    own = [runner(), night_vault(), lattice(), lattice(True), moon_patch(), beam(), linen(), gilded(), blank_canvas(), portrait(), cobweb(),
           velvet(), star_sign("5"), star_sign("10")]
    big = []
    for t in own:
        if t.shape[2] == 4:
            t = np.dstack([t[..., :3] * t[..., 3:] + np.array([0.25, 0.25, 0.3]) * (1 - t[..., 3:]), np.ones(t.shape[:2])])
        big.append(t.astype(np.float32))
    tg.sheet(sys.argv[1], big, 4, 7)
