"""Procedural textures in the style of the game: small, tileable, painterly. Everything is a numpy image
(height, width, 3 or 4), floats 0..1, row 0 at the top. All generators tile unless they say otherwise.

    wood = planks(64, 64, (0.55, 0.35, 0.2), n=4, seed=1)
    write_png("preview.png", wood)
"""
import math
import pathlib
import struct
import zlib

import numpy as np


# -- files --------------------------------------------------------------------------------------------------------
def read_png(path):
    """8-bit PNG -> float image (h, w, 4)."""
    data = pathlib.Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path} isn't a PNG")
    pos, idat, palette, trns = 8, b"", None, None
    while pos < len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + size]
        pos += 12 + size
        if kind == b"IHDR":
            w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat += body
        elif kind == b"PLTE":
            palette = np.frombuffer(body, np.uint8).reshape(-1, 3)
        elif kind == b"tRNS":
            trns = body
    if depth != 8 or interlace:
        raise ValueError(f"{path}: only plain 8-bit PNGs")
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    raw, stride = zlib.decompress(idat), w * ch
    out, prev = np.zeros((h, stride), np.uint8), np.zeros(stride, np.int32)
    for y in range(h):
        f = raw[y * (stride + 1)]
        line = np.frombuffer(raw, np.uint8, stride, y * (stride + 1) + 1).astype(np.int32)
        if f == 2:
            line = (line + prev) & 255
        elif f:
            line = line.copy()
            for x in range(stride):
                a = line[x - ch] if x >= ch else 0
                b, c = prev[x], prev[x - ch] if x >= ch else 0
                if f == 1:
                    p = a
                elif f == 3:
                    p = (a + b) // 2
                else:
                    pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                    p = a if pa <= pb and pa <= pc else b if pb <= pc else c
                line[x] = (line[x] + p) & 255
        out[y], prev = line, line
    px = out.reshape(h, w, ch)
    if ctype == 3:
        rgb = palette[px[..., 0]]
        a = np.full((h, w), 255, np.uint8)
        if trns:
            table = np.full(256, 255, np.uint8)
            table[:len(trns)] = np.frombuffer(trns, np.uint8)
            a = table[px[..., 0]]
        px = np.dstack([rgb, a])
    elif ch == 1:
        px = np.dstack([px, px, px, np.full((h, w), 255, np.uint8)])
    elif ch == 2:
        px = np.dstack([px[..., :1]] * 3 + [px[..., 1:]])
    elif ch == 3:
        px = np.dstack([px, np.full((h, w), 255, np.uint8)])
    return px.astype(np.float32) / 255


def write_png(path, img, zoom=1):
    img = np.clip(np.asarray(img, np.float32) * 255 + 0.5, 0, 255).astype(np.uint8)
    if zoom > 1:
        img = img.repeat(zoom, 0).repeat(zoom, 1)
    h, w, ch = img.shape
    raw = b"".join(b"\0" + img[y].tobytes() for y in range(h))
    chunk = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2 if ch == 3 else 6, 0, 0, 0)) +
                                   chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# -- basics -------------------------------------------------------------------------------------------------------
def rgb(c):
    """"#rrggbb" or (r, g, b) in 0..1"""
    if isinstance(c, str):
        c = c.lstrip("#")
        return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    return np.array(c, np.float32)


def solid(w, h, color):
    return np.ones((h, w, 3), np.float32) * rgb(color)


def grid(w, h):
    """x, y arrays of pixel centres in 0..1"""
    return np.meshgrid((np.arange(w) + 0.5) / w, (np.arange(h) + 0.5) / h)


def noise(w, h, cells=4, seed=0, cells_y=None):
    """Smooth tileable value noise, 0..1. cells: how many blobs across."""
    cy = cells_y or max(1, round(cells * h / w))
    r = np.random.default_rng(seed).random((cy, cells), np.float32)
    x, y = (np.arange(w) + 0.5) / w * cells - 0.5, (np.arange(h) + 0.5) / h * cy - 0.5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, (y - y0)[:, None]
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    g = lambda i, j: r[np.ix_((y0 + j) % cy, (x0 + i) % cells)]
    return (g(0, 0) * (1 - fx) + g(1, 0) * fx) * (1 - fy) + (g(0, 1) * (1 - fx) + g(1, 1) * fx) * fy


def fbm(w, h, cells=4, octaves=4, seed=0, gain=0.5):
    """Layered noise, normalised to 0..1."""
    out, amp = np.zeros((h, w), np.float32), 1.0
    for o in range(octaves):
        if cells << o > w:
            break
        out += amp * noise(w, h, cells << o, seed + o * 17)
        amp *= gain
    return (out - out.min()) / max(1e-6, float(np.ptp(out)))


def ramp(t, *stops):
    """Maps 0..1 values through colours: ramp(noise, "#203010", "#90c040") or ((position, colour), ...)."""
    if not isinstance(stops[0], tuple) or len(stops[0]) != 2:
        stops = [(i / max(1, len(stops) - 1), c) for i, c in enumerate(stops)]
    pos = [p for p, _ in stops]
    cols = np.array([rgb(c) for _, c in stops])
    return np.stack([np.interp(t, pos, cols[:, i]) for i in range(3)], -1).astype(np.float32)


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    return a + (b - a) * (t[..., None] if t.ndim == 2 else t)


def shade(img, amount):
    """Multiplies brightness by an array or number."""
    a = np.asarray(amount, np.float32)
    out = np.array(img, np.float32)
    out[..., :3] = np.clip(out[..., :3] * (a[..., None] if a.ndim == 2 else a), 0, 1)
    return out


def with_alpha(img, alpha):
    return np.dstack([img[..., :3], np.broadcast_to(np.asarray(alpha, np.float32), img.shape[:2])])


def emboss(height, strength=1.0):
    """Light from the top left over a tileable height field -> brightness factor around 1."""
    dx = np.roll(height, -1, 1) - np.roll(height, 1, 1)
    dy = np.roll(height, -1, 0) - np.roll(height, 1, 0)
    return np.clip(1 - (dx + dy) * strength, 0.3, 1.7)


def blur(img, n=1):
    """Tileable 3x3 box blur, n times."""
    for _ in range(n):
        img = sum(np.roll(np.roll(img, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
    return img


def supersample(fn, w, h, k=4):
    """Draws fn(w*k, h*k) and averages it down: smooth edges."""
    big = fn(w * k, h * k)
    return big.reshape(h, k, w, k, -1).mean((1, 3))


def resize(img, w, h):
    """Smooth resize to any size (area average down, bilinear up)."""
    img = np.asarray(img, np.float32)
    H, W = img.shape[:2]
    if W >= w and H >= h:
        ys, xs = np.linspace(0, H, h + 1).astype(int), np.linspace(0, W, w + 1).astype(int)
        c = np.pad(img.cumsum(0).cumsum(1), ((1, 0), (1, 0), (0, 0)))
        area = np.maximum(1, np.diff(ys)[:, None] * np.diff(xs)[None])[..., None]
        return ((c[ys[1:]][:, xs[1:]] - c[ys[:-1]][:, xs[1:]] - c[ys[1:]][:, xs[:-1]] + c[ys[:-1]][:, xs[:-1]]) / area).astype(np.float32)
    y, x = np.clip((np.arange(h) + 0.5) * H / h - 0.5, 0, H - 1), np.clip((np.arange(w) + 0.5) * W / w - 0.5, 0, W - 1)
    y0, x0 = y.astype(int), x.astype(int)
    y1, x1 = np.minimum(y0 + 1, H - 1), np.minimum(x0 + 1, W - 1)
    fy, fx = (y - y0)[:, None, None], (x - x0)[None, :, None]
    return ((img[y0][:, x0] * (1 - fx) + img[y0][:, x1] * fx) * (1 - fy) + (img[y1][:, x0] * (1 - fx) + img[y1][:, x1] * fx) * fy).astype(np.float32)


def paste(img, top, x, y):
    """Lays an RGBA image over img with its top left corner at pixel x, y (wraps around)."""
    out = np.array(img, np.float32)
    h, w = top.shape[:2]
    ys, xs = (np.arange(h) + y) % out.shape[0], (np.arange(w) + x) % out.shape[1]
    a = top[..., 3:4] if top.shape[2] == 4 else np.ones((h, w, 1), np.float32)
    region = out[np.ix_(ys, xs)]
    region[..., :3] = region[..., :3] * (1 - a) + top[..., :3] * a
    if region.shape[2] == 4:
        region[..., 3:] = np.maximum(region[..., 3:], a)
    out[np.ix_(ys, xs)] = region
    return out


# -- shapes: masks in 0..1 with soft edges -----------------------------------------------------------------------
def mask_circle(w, h, cx, cy, r, soft=None):
    """cx, cy, r as fractions of the width/height."""
    x, y = grid(w, h)
    d = np.hypot(x - cx, (y - cy) * h / w)
    s = soft or 1.0 / w
    return np.clip((r - d) / s + 0.5, 0, 1)


def mask_rect(w, h, x0, y0, x1, y1, r=0.0):
    """Rounded rectangle in fractions."""
    x, y = grid(w, h)
    k = h / w
    dx, dy = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r, (np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2) * k + r
    d = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r
    return np.clip(-d * w + 0.5, 0, 1)


def mask_poly(w, h, pts):
    """Polygon with corners in fractions, y down. Even-odd rule, smooth edges."""
    k = 4
    x, y = grid(w * k, h * k)
    inside = np.zeros((h * k, w * k), bool)
    for (xa, ya), (xb, yb) in zip(pts, list(pts[1:]) + [pts[0]]):
        if ya == yb:
            continue
        inside ^= ((ya > y) != (yb > y)) & (x < (xb - xa) * (y - ya) / (yb - ya) + xa)
    return inside.reshape(h, k, w, k).mean((1, 3)).astype(np.float32)


def star_points(cx, cy, r, inner=0.45, n=5, turn=0.0):
    out = []
    for i in range(n * 2):
        a, q = math.pi * i / n + turn, r if i % 2 == 0 else r * inner
        out.append((cx + q * math.sin(a), cy - q * math.cos(a)))
    return out


def draw(img, mask, color, alpha=1.0):
    """Paints color (or another image) through a mask."""
    c = color if isinstance(color, np.ndarray) and color.ndim == 3 else rgb(color)
    out = np.array(img, np.float32)
    m = (mask * alpha)[..., None]
    out[..., :3] = out[..., :3] * (1 - m) + c[..., :3] * m
    if out.shape[2] == 4:
        out[..., 3] = np.maximum(out[..., 3], mask * alpha)
    return out


# -- materials ---------------------------------------------------------------------------------------------------
def speckle(w, h, color, amount=0.25, cells=8, seed=0, octaves=3):
    """Mottled colour: plaster, sand, stone, dirt."""
    return shade(solid(w, h, color), 1 - amount + 2 * amount * fbm(w, h, cells, octaves, seed))


def grass(w=32, h=32, dark="#1f6a1a", light="#58b52e", seed=0):
    n = 0.55 * fbm(w, h, 8, 3, seed) + 0.45 * noise(w, h, w // 2, seed + 5, cells_y=max(2, h // 6))
    return ramp((n - n.min()) / np.ptp(n), dark, light)


def planks(w=64, h=64, color="#8a5a33", n=4, vertical=False, seed=0, gap=0.55, nails=True):
    """n boards with grain, dark joints, optional nails."""
    if vertical:
        return planks(h, w, color, n, False, seed, gap, nails).transpose(1, 0, 2)
    rng, bh = np.random.default_rng(seed), h // n
    img = np.zeros((h, w, 3), np.float32)
    for i in range(n):
        grain = noise(w, bh, 3, seed + i * 7, cells_y=max(2, bh // 2)) * 0.6 + noise(w, bh, 8, seed + i * 7 + 3, cells_y=bh) * 0.4
        board = shade(solid(w, bh, color), (0.82 + 0.3 * rng.random()) * (0.78 + 0.42 * grain))
        board[0] *= 1.18
        board[-1] *= gap
        cut = int(rng.integers(w))
        board[:, cut] *= gap
        if nails:
            for dx in (3, w - 4):
                board[bh // 2, (cut + dx) % w] *= 0.45
        img[i * bh:(i + 1) * bh] = board
    return np.clip(img, 0, 1)


def bricks(w=64, h=64, color="#9c5a3c", mortar="#6b6258", rows=4, cols=2, joint=1, seed=0, vary=0.25, bevel=0.25):
    """Running bond. Also good for stone blocks, tiles (shift=False: see tiles) and chocolate."""
    return _blocks(w, h, color, mortar, rows, cols, joint, seed, vary, bevel, True)


def tiles(w=64, h=64, color="#d8d2c0", color2=None, mortar="#8a8478", n=2, joint=1, seed=0, vary=0.08, bevel=0.2):
    """Square tiles, checkered when color2 is given (n even)."""
    img = _blocks(w, h, color, mortar, n, n, joint, seed, vary, bevel, False)
    if color2 is not None:
        other = _blocks(w, h, color2, mortar, n, n, joint, seed + 1, vary, bevel, False)
        yy, xx = np.mgrid[0:h, 0:w]
        img = np.where((((yy * n // h) + (xx * n // w)) % 2 == 0)[..., None], img, other)
    return img


def _blocks(w, h, color, mortar, rows, cols, joint, seed, vary, bevel, stagger):
    rng, img = np.random.default_rng(seed), np.array(speckle(w, h, mortar, 0.1, 8, seed + 1))
    grain, bh, bw = fbm(w, h, 8, 3, seed + 2), h // rows, w // cols
    for r in range(rows):
        for c in range(cols):
            x0 = c * bw + (bw // 2 if stagger and r % 2 else 0)
            xs, ys = (np.arange(bw - joint) + x0) % w, np.arange(bh - joint) + r * bh
            k = 1 + vary * (rng.random() * 2 - 1)
            b = solid(len(xs), len(ys), color) * k * (0.88 + 0.24 * grain[np.ix_(ys, xs)])[..., None]
            b[0] *= 1 + bevel; b[:, 0] *= 1 + bevel * 0.7
            b[-1] *= 1 - bevel; b[:, -1] *= 1 - bevel * 0.7
            img[np.ix_(ys, xs)] = b
    return np.clip(img, 0, 1)


def cobble(w=64, h=64, color="#8f8f96", gap="#4a4a50", n=20, seed=0, vary=0.3):
    """Rounded stones of random shape (tileable Voronoi)."""
    rng = np.random.default_rng(seed)
    pts, x, y = rng.random((n, 2)), *grid(w, h)
    for _ in range(4):  # spread the points out
        d = np.stack([np.hypot((x - px + 0.5) % 1 - 0.5, (y - py + 0.5) % 1 - 0.5) for px, py in pts])
        own = d.argmin(0)
        for i in range(n):
            m = own == i
            if m.any():
                pts[i] = ((pts[i][0] + ((x[m] - pts[i][0] + 0.5) % 1 - 0.5).mean()) % 1,
                          (pts[i][1] + ((y[m] - pts[i][1] + 0.5) % 1 - 0.5).mean()) % 1)
    d = np.stack([np.hypot((x - px + 0.5) % 1 - 0.5, (y - py + 0.5) % 1 - 0.5) for px, py in pts])
    s = np.sort(d, 0)
    edge = np.clip((s[1] - s[0]) * math.sqrt(n) * 2.2, 0, 1)
    tone = (1 - vary + 2 * vary * rng.random(n))[d.argmin(0)]
    img = shade(solid(w, h, color), tone * (0.65 + 0.45 * np.sqrt(edge)) * emboss(edge, 0.25) * (0.9 + 0.2 * fbm(w, h, 8, 3, seed + 3)))
    return np.clip(mix(solid(w, h, gap), img, np.clip(edge * 4, 0, 1)), 0, 1)


def stripes(w, h, *colors, angle=0, repeat=1):
    """Even stripes. angle: 0 vertical bars, 90 horizontal, 45 diagonal (tiles when w == h and repeat is whole)."""
    def big(W, H):
        x, y = grid(W, H)
        t = {0: x, 90: y, 45: x + y, -45: x - y}[angle] * repeat % 1
        return np.stack([rgb(c) for c in colors])[np.minimum((t * len(colors)).astype(int), len(colors) - 1)]
    return supersample(big, w, h)


def checker(w, h, a, b, n=2):
    x, y = grid(w, h)
    return np.where((((x * n).astype(int) + (y * n).astype(int)) % 2 == 0)[..., None], rgb(a), rgb(b)).astype(np.float32)


def dots(w, h, background, color, n=2, r=0.28):
    """Polka dots, n x n, every other row shifted."""
    def big(W, H):
        x, y = grid(W, H)
        gx, gy = x * n, y * n
        d = np.hypot((gx + 0.5 * (gy.astype(int) % 2)) % 1 - 0.5, gy % 1 - 0.5)
        return np.where((d < r)[..., None], rgb(color), rgb(background))
    return supersample(big, w, h)


def shingles(w=64, h=64, color="#a8432f", rows=4, cols=4, seed=0):
    """Rounded roof tiles."""
    rng = np.random.default_rng(seed)
    img = shade(solid(w, h, color), 0.45)
    tone = rng.random((rows + 1, cols + 1))
    for r in range(rows - 1, -2, -1):  # lower rows first, so upper ones overlap them
        for c in range(cols + 1):
            cx, y0 = (c + (0.5 if r % 2 else 0)) / cols, r / rows
            m = np.maximum(mask_rect(w, h, cx - 0.47 / cols, y0 - 0.2 / rows, cx + 0.47 / cols, y0 + 0.75 / rows),
                           mask_circle(w, h, cx, y0 + 0.75 / rows, 0.47 / cols))
            _, y = grid(w, h)
            t = np.clip((y - y0) * rows, 0, 1.4)
            img = draw(img, m, shade(solid(w, h, color), (0.72 + 0.4 * tone[r % rows, c % cols]) * (0.7 + 0.4 * t)))
    return img


def leaves(w=32, h=32, *colors, n=60, seed=0, cutout=False):
    """Overlapping leaf blobs. cutout=True leaves holes (use layer="alpha")."""
    colors = colors or ("#1d5a1a", "#2f8424", "#58ac34")
    rng = np.random.default_rng(seed)
    img = np.zeros((h, w, 4), np.float32)
    img[..., :3] = rgb(colors[0]) * 0.7
    img[..., 3] = 0 if cutout else 1
    x, y = grid(w, h)
    for i in range(n):
        cx, cy, a, c = rng.random(), rng.random(), rng.random() * math.pi, rgb(colors[rng.integers(len(colors))])
        dx, dy = (x - cx + 0.5) % 1 - 0.5, (y - cy + 0.5) % 1 - 0.5
        u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        d = np.hypot(u / 0.13, v / 0.07)
        m = np.clip((1 - d) * 4, 0, 1)
        lit = 0.75 + 0.35 * i / n + 0.2 * np.clip(-dy / 0.1, -1, 1)
        img[..., :3] = img[..., :3] * (1 - m[..., None]) + np.clip(c * lit[..., None], 0, 1) * m[..., None]
        img[..., 3] = np.maximum(img[..., 3], (m > 0.4) * 1.0)
    return img if cutout else img[..., :3]


def water(w=32, h=32, deep="#1450b4", light="#7cc4ff", seed=0):
    a, b = fbm(w, h, 4, 3, seed), fbm(w, h, 4, 3, seed + 9)
    return ramp(np.clip(1 - np.abs(a - b) * 3.2, 0, 1) ** 2, deep, light)


def swirl(w, h, a, b, arms=3, turns=1.0):
    """Lollipop spiral (doesn't tile)."""
    def big(W, H):
        x, y = grid(W, H)
        ang, r = np.arctan2(y - 0.5, x - 0.5) / math.tau, np.hypot(x - 0.5, y - 0.5) * 2
        return np.where((((ang + r * turns) * arms) % 1 < 0.5)[..., None], rgb(a), rgb(b))
    return supersample(big, w, h)


def bark(w=32, h=32, color="#6b4a2f", seed=0):
    n = noise(w, h, 8, seed, cells_y=2) * 0.6 + noise(w, h, 16, seed + 1, cells_y=4) * 0.4
    return shade(solid(w, h, color), 0.55 + 0.9 * n)


def metal(w=32, h=32, color="#b08a3c", seed=0):
    """A soft fake reflection; good with envmap=True."""
    _, y = grid(w, h)
    band = 0.5 + 0.5 * np.sin(y * math.tau * 1.0 + 1.2) + 0.35 * np.sin(y * math.tau * 3)
    return np.clip(solid(w, h, color) * (0.55 + 0.6 * band[..., None]) + 0.25 * np.clip(band - 1, 0, 1)[..., None], 0, 1)


def glow(w=32, h=32, color="#ffd070", power=2.0):
    """Soft round light, RGBA, for layer="transparent" (doesn't tile)."""
    x, y = grid(w, h)
    return with_alpha(solid(w, h, color), np.clip(1 - np.hypot(x - 0.5, y - 0.5) * 2, 0, 1) ** power)


FONT = {c: r.split("/") for c, r in {
    "A": "01110/10001/10001/11111/10001/10001/10001", "B": "11110/10001/10001/11110/10001/10001/11110",
    "C": "01111/10000/10000/10000/10000/10000/01111", "D": "11110/10001/10001/10001/10001/10001/11110",
    "E": "11111/10000/10000/11110/10000/10000/11111", "F": "11111/10000/10000/11110/10000/10000/10000",
    "G": "01111/10000/10000/10011/10001/10001/01111", "H": "10001/10001/10001/11111/10001/10001/10001",
    "I": "11111/00100/00100/00100/00100/00100/11111", "J": "00111/00010/00010/00010/00010/10010/01100",
    "K": "10001/10010/10100/11000/10100/10010/10001", "L": "10000/10000/10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10101/10001/10001/10001", "N": "10001/11001/10101/10011/10001/10001/10001",
    "O": "01110/10001/10001/10001/10001/10001/01110", "P": "11110/10001/10001/11110/10000/10000/10000",
    "Q": "01110/10001/10001/10001/10101/10010/01101", "R": "11110/10001/10001/11110/10100/10010/10001",
    "S": "01111/10000/10000/01110/00001/00001/11110", "T": "11111/00100/00100/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/10001/10001/01110", "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/11011/10001", "X": "10001/10001/01010/00100/01010/10001/10001",
    "Y": "10001/10001/01010/00100/00100/00100/00100", "Z": "11111/00001/00010/00100/01000/10000/11111",
    "0": "01110/10011/10101/10101/10101/11001/01110", "1": "00100/01100/00100/00100/00100/00100/01110",
    "2": "01110/10001/00001/00110/01000/10000/11111", "3": "11110/00001/00001/01110/00001/00001/11110",
    "4": "00010/00110/01010/10010/11111/00010/00010", "5": "11111/10000/11110/00001/00001/10001/01110",
    "6": "01110/10000/11110/10001/10001/10001/01110", "7": "11111/00001/00010/00100/01000/01000/01000",
    "8": "01110/10001/10001/01110/10001/10001/01110", "9": "01110/10001/10001/01111/00001/00001/01110",
    "!": "00100/00100/00100/00100/00100/00000/00100", "?": "01110/10001/00001/00110/00100/00000/00100",
    "-": "00000/00000/00000/11111/00000/00000/00000", ".": "00000/00000/00000/00000/00000/00000/00100",
    "'": "00100/00100/00000/00000/00000/00000/00000", " ": "00000/00000/00000/00000/00000/00000/00000",
}.items()}


def text(img, string, x, y, color, zoom=1, outline=None):
    """Blocky capital letters, 6 pixels apart times zoom; x, y is the top left pixel."""
    out = np.array(img, np.float32)
    def put(ox, oy, c):
        c = rgb(c)
        for i, ch in enumerate(string.upper()):
            for r, row in enumerate(FONT[ch]):
                for k, bit in enumerate(row):
                    if bit == "1":
                        ya, xa = y + oy + r * zoom, x + ox + (i * 6 + k) * zoom
                        ys, xs = slice(max(0, ya), max(0, ya + zoom)), slice(max(0, xa), max(0, xa + zoom))
                        out[ys, xs, :3] = c
                        if out.shape[2] == 4:
                            out[ys, xs, 3] = 1
    if outline is not None:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            put(ox, oy, outline)
    put(0, 0, color)
    return out


def sky_gradient(*stops, w=504, h=504):
    """Vertical gradient for skyboxes. stops: colours from top to bottom or (position, colour). The horizon is near 0.5."""
    _, y = grid(w, h)
    return ramp(y, *stops)


def clouds(img, color="#ffffff", cover=0.5, seed=0, y0=0.0, y1=0.55, cells=4, strength=0.9):
    """Painted cloud bank over part of a sky; tiles left to right."""
    h, w = img.shape[:2]
    n, (_, y) = fbm(w, h, cells, 6, seed), grid(w, h)
    band = np.clip((y - y0) / 0.12, 0, 1) * np.clip((y1 - y) / 0.12, 0, 1)
    m = np.clip((n - (1 - cover)) * 4, 0, 1) * band * strength
    lit = np.clip(0.82 + 0.5 * (np.roll(n, 6, 0) - n) * 3, 0.55, 1.1)
    return img * (1 - m[..., None]) + np.clip(rgb(color) * lit[..., None], 0, 1) * m[..., None]


def stars(img, n=400, seed=0, y1=0.6, color="#ffffff", big=0.08):
    """Stars over the upper part of a sky."""
    out, rng = np.array(img, np.float32), np.random.default_rng(seed)
    h, w = img.shape[:2]
    for _ in range(n):
        x, y, b = int(rng.integers(w)), int(rng.integers(int(h * y1))), 0.35 + 0.65 * rng.random()
        out[y, x] = np.maximum(out[y, x], rgb(color) * b)
        if rng.random() < big:
            for dx, dy, k in ((1, 0, .5), (-1, 0, .5), (0, 1, .5), (0, -1, .5), (2, 0, .2), (-2, 0, .2), (0, 2, .2), (0, -2, .2)):
                out[(y + dy) % h, (x + dx) % w] = np.maximum(out[(y + dy) % h, (x + dx) % w], rgb(color) * b * k)
    return out


def sheet(path, images, zoom=4, cols=6):
    """Writes several textures onto one preview PNG, each repeated 2x2."""
    cells = [np.tile(np.dstack([i, np.ones(i.shape[:2], np.float32)]) if i.shape[2] == 3 else i, (2, 2, 1)) for i in images]
    s = max(max(c.shape[:2]) for c in cells) + 4
    rows = math.ceil(len(cells) / cols)
    out = np.ones((rows * s, cols * s, 4), np.float32) * np.array([0.2, 0.2, 0.25, 1], np.float32)
    for k, c in enumerate(cells):
        out = paste(out, c, (k % cols) * s + 2, (k // cols) * s + 2)
    write_png(path, out[..., :3], zoom)
