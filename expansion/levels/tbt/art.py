"""Textures and materials of Toybox Tumble. Everything here is painted by code; nothing comes from the original game."""
import functools
import math

import bpy
import numpy as np

import texgen as tg
from sm64kit import SCALE

COLORS = {
    "red": "#dc3a2c", "blue": "#2f6fd0", "green": "#3fa744", "yellow": "#f6c02a", "orange": "#f07f26",
    "purple": "#8d4fc0", "pink": "#f28fb4", "teal": "#2fb0a8", "cream": "#f6e6c4", "white": "#f7f3ea",
}
CYCLE = ["red", "blue", "green", "yellow", "purple", "orange"]


def tint(name, k=1.0):
    return tuple(float(min(1, c * k)) for c in tg.rgb(COLORS.get(name, name)))


# -- drawing helpers ----------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def glyph(text, w=64, h=64, size=0.62, bold=0.035):
    """Fat rounded letters as a mask, centred; size: height of a capital as a part of the picture."""
    cu = bpy.data.curves.new("glyph", "FONT")
    cu.body, cu.align_x, cu.resolution_u, cu.offset = text, "CENTER", 3, bold
    ob = bpy.data.objects.new("glyph", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    tris = [[(me.vertices[i].co.x, me.vertices[i].co.y) for i in p.vertices] for p in me.polygons]
    bpy.data.objects.remove(ob, do_unlink=True)
    xs, ys = [x for t in tris for x, _ in t], [y for t in tris for _, y in t]
    k = size / 0.73  # capitals of Blender's font are 0.73 high
    if (max(xs) - min(xs)) * k > 0.86 * w / h:
        k = 0.86 * w / h / (max(xs) - min(xs))
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    s = 4
    gx, gy = tg.grid(w * s, h * s)
    out = np.zeros((h * s, w * s), bool)
    for t in tris:
        p = [((x - cx) * k * h / w + 0.5, 0.5 - (y - cy) * k) for x, y in t]
        inside = np.zeros_like(out)
        for (xa, ya), (xb, yb) in zip(p, p[1:] + p[:1]):
            if ya != yb:
                inside ^= ((ya > gy) != (yb > gy)) & (gx < (xb - xa) * (gy - ya) / (yb - ya) + xa)
        out |= inside
    return out.reshape(h, s, w, s).mean((1, 3)).astype(np.float32)


def raised(img, mask, color, depth=0.5):
    """Paints a colour through a mask with a light edge at the top left and a shadow at the bottom right."""
    sh = np.roll(np.roll(mask, 2, 0), 2, 1)
    img = tg.shade(img, 1 - depth * np.clip(sh - mask, 0, 1))
    hi = np.clip(mask - np.roll(np.roll(mask, 1, 0), 1, 1), 0, 1)
    lo = np.clip(mask - np.roll(np.roll(mask, -1, 0), -1, 1), 0, 1)
    img = tg.draw(img, mask, color)
    return tg.shade(img, 1 + 0.35 * hi - 0.25 * lo)


def border(img, width, color, inner=None):
    h, w = img.shape[:2]
    m = 1 - tg.mask_rect(w, h, width, width * w / h, 1 - width, 1 - width * w / h, 0.03)
    return tg.draw(img, m, inner if inner is not None else color)


def wood(w, h, color, seed=0, streak=0.3, vertical=False):
    """Painted or varnished wood: soft streaks along the grain."""
    if vertical:
        return wood(h, w, color, seed, streak).transpose(1, 0, 2)
    n = 0.6 * tg.noise(w, h, 2, seed, cells_y=max(4, h // 4)) + 0.4 * tg.noise(w, h, 4, seed + 1, cells_y=max(8, h // 2))
    return tg.shade(tg.solid(w, h, color), 1 - streak + 2 * streak * (n - n.min()) / np.ptp(n) * 0.9)


# -- textures -----------------------------------------------------------------------------------------------------
def floorboards():
    img = np.zeros((64, 64, 3), np.float32)
    for i, (k, seed) in enumerate(((1.0, 3), (0.86, 11))):
        b = wood(64, 32, "#b9793f", seed, 0.2)
        g = tg.noise(64, 32, 3, seed + 5, cells_y=5)
        b = tg.shade(b, k * (1 - 0.13 * np.clip(1 - np.abs(g - 0.5) * 6, 0, 1)))  # dark rings of the grain
        b[0] *= 1.2; b[1] *= 1.08; b[-1] *= 0.42; b[-2] *= 0.72
        cut = 18 + 34 * i
        b[:, cut] *= 0.5; b[:, (cut + 1) % 64] *= 1.12
        for y in (8, 23):
            for dx in (-5, 5):
                b[y, (cut + dx) % 64] *= 0.45
        img[i * 32:(i + 1) * 32] = b
    return np.clip(img, 0, 1).transpose(1, 0, 2)


def block_face(ch, color, w=64):
    img = wood(w, w, "#f3dcae", ord(ch[0]), 0.09)
    m = tg.mask_rect(w, w, 0.1, 0.1, 0.9, 0.9, 0.06) - tg.mask_rect(w, w, 0.16, 0.16, 0.84, 0.84, 0.05)
    img = raised(img, np.clip(m, 0, 1), COLORS[color], 0.35)
    img = raised(img, glyph(ch, w, w, 0.5), COLORS[color], 0.45)
    edge = 1 - tg.mask_rect(w, w, 0.03, 0.03, 0.97, 0.97, 0.04)
    return tg.shade(img, 1 - 0.3 * edge)


def star_mask(w, h, cx, cy, r, inner=0.5, turn=0.0):
    k = w / h
    return tg.mask_poly(w, h, [(x, cy + (y - cy) * k) for x, y in tg.star_points(cx, cy, r, inner, 5, turn)])


def block_picture(kind, color, w=64):
    img = wood(w, w, "#f3dcae", 5, 0.09)
    m = tg.mask_rect(w, w, 0.1, 0.1, 0.9, 0.9, 0.06) - tg.mask_rect(w, w, 0.16, 0.16, 0.84, 0.84, 0.05)
    img = raised(img, np.clip(m, 0, 1), COLORS[color], 0.35)
    if kind == "star":
        img = raised(img, star_mask(w, w, 0.5, 0.52, 0.28), COLORS[color], 0.45)
    elif kind == "moon":
        m = np.clip(tg.mask_circle(w, w, 0.5, 0.5, 0.26) - tg.mask_circle(w, w, 0.62, 0.43, 0.23), 0, 1)
        img = raised(img, m, COLORS[color], 0.45)
    else:
        img = raised(img, tg.mask_circle(w, w, 0.5, 0.5, 0.24), COLORS[color], 0.45)
    edge = 1 - tg.mask_rect(w, w, 0.03, 0.03, 0.97, 0.97, 0.04)
    return tg.shade(img, 1 - 0.3 * edge)


def quilt_patch(kind, a, b, w=32):
    fabric = 0.93 + 0.14 * tg.noise(w, w, 16, 2)
    if kind == "dots":
        img = tg.dots(w, w, a, b, 3, 0.27)
    elif kind == "stripes":
        img = tg.stripes(w, w, a, b, a, b, a, b, angle=0)
    elif kind == "check":
        x, y = tg.grid(w, w)
        s = ((x * 4) % 1 < 0.5).astype(float) + ((y * 4) % 1 < 0.5)
        img = tg.mix(tg.solid(w, w, a), tg.solid(w, w, b), s / 2)
    elif kind == "star":
        img = tg.draw(tg.solid(w, w, a), star_mask(w, w, 0.5, 0.52, 0.34), b)
    elif kind == "heart":
        img = tg.solid(w, w, a)
        m = np.maximum(tg.mask_circle(w, w, 0.38, 0.4, 0.15), tg.mask_circle(w, w, 0.62, 0.4, 0.15))
        m = np.maximum(m, tg.mask_poly(w, w, [(0.245, 0.46), (0.755, 0.46), (0.5, 0.77)]))
        img = tg.draw(img, m, b)
    else:
        img = tg.solid(w, w, a)
    img = tg.shade(img, fabric)
    x, y = tg.grid(w, w)
    d = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) * w
    img = tg.shade(img, np.interp(d, [0, 1, 3, 6], [0.62, 0.8, 0.96, 1.0]))  # seams
    stitch = (np.abs(d - 2.5) < 0.6) & (((x * w).astype(int) + (y * w).astype(int)) % 4 < 2)
    return np.where(stitch[..., None], np.clip(img * 0.4 + 0.6, 0, 1), img).astype(np.float32)


def wall_clouds():
    """The horizon of the wallpaper: a bank of clouds under a night sky. Tiles sideways only."""
    w = h = 64
    _, y = tg.grid(w, h)
    img = tg.ramp(y, "#31488f", "#3f5ca6", "#5877bd")
    for x, yy, r in ((9, 9, 1), (30, 5, 1), (48, 15, 1), (20, 20, 1), (58, 4, 1)):
        img[yy, x] = tg.rgb("#ffe9a0")
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            img[(yy + dy) % h, (x + dx) % w] = img[(yy + dy) % h, (x + dx) % w] * 0.55 + tg.rgb("#ffe9a0") * 0.45
    def bank(img, base, puffs, color, dark):
        m = np.zeros((h, w), np.float32)
        for cx, cy, r in puffs:
            for ox in (-1, 0, 1):
                m = np.maximum(m, tg.mask_circle(w, h, cx + ox, cy, r))
        m = np.maximum(m, np.clip((y - base) * h, 0, 1))
        rim = np.clip(m - np.roll(m, 2, 0), 0, 1)
        img = tg.draw(img, m, tg.ramp(np.clip((y - 0.35) / 0.65, 0, 1), color, dark))
        return tg.draw(img, rim, "#ffffff", 0.55)
    img = bank(img, 0.72, [(0.1, 0.68, 0.13), (0.3, 0.6, 0.15), (0.52, 0.66, 0.13), (0.74, 0.58, 0.16), (0.92, 0.66, 0.11)], "#a9bfe8", "#8ea6d8")
    img = bank(img, 0.9, [(0.02, 0.86, 0.12), (0.2, 0.83, 0.13), (0.42, 0.8, 0.14), (0.62, 0.85, 0.12), (0.84, 0.82, 0.14)], "#e8eefc", "#c3d0ee")
    return img


def wall_stars():
    w = h = 64
    img = tg.shade(tg.solid(w, h, "#31488f"), 0.97 + 0.06 * tg.noise(w, h, 8, 3))
    for cx, cy, r, t in ((0.18, 0.2, 0.075, 0.1), (0.62, 0.34, 0.055, -0.2), (0.35, 0.72, 0.06, 0.3), (0.86, 0.82, 0.07, 0)):
        img = tg.draw(img, star_mask(w, h, cx, cy, r, 0.45, t), "#ffe38a")
    m = np.clip(tg.mask_circle(w, h, 0.8, 0.12, 0.075) - tg.mask_circle(w, h, 0.84, 0.095, 0.065), 0, 1)
    img = tg.draw(img, m, "#fff2c0")
    for x, y in ((5, 40), (28, 28), (45, 44), (52, 5), (12, 58), (33, 6)):
        img[y, x] = tg.rgb("#c8d4ff")
    return img


def dado():
    img = tg.stripes(32, 32, "#f2e3c2", "#f2e3c2", "#cfdcf0", "#cfdcf0")
    x, _ = tg.grid(32, 32)
    for c in (0.5, 0.0):
        img = tg.shade(img, 1 - 0.22 * np.exp(-((((x - c + 0.5) % 1) - 0.5) * 32) ** 2))
    return tg.shade(img, 0.96 + 0.08 * tg.noise(32, 32, 8, 4))


def frieze():
    """A strip of little wagons and stars on the rail at half height."""
    w, h = 128, 32
    img = tg.shade(tg.solid(w, h, "#fbe7b0"), 0.96 + 0.06 * tg.noise(w, h, 8, 4))
    img[:3] = tg.rgb("#c8452f"); img[-3:] = tg.rgb("#c8452f")
    img[3] *= 0.8; img[-4] *= 0.85
    for i, c in enumerate(("red", "blue", "green", "yellow")):
        cx = (i + 0.5) / 4
        if i % 2 == 0:
            img = tg.draw(img, tg.mask_rect(w, h, cx - 0.07, 0.38, cx + 0.07, 0.68, 0.01), COLORS[c])
            img = tg.draw(img, tg.mask_rect(w, h, cx + 0.02, 0.2, cx + 0.07, 0.5, 0.005), COLORS[c])
            for d in (-0.045, 0.045):
                img = tg.draw(img, tg.mask_circle(w, h, cx + d, 0.73, 0.026), "#40302a")
        else:
            img = tg.draw(img, star_mask(w, h, cx, 0.52, 0.062, 0.5), COLORS[c])
    return img


def ceiling():
    img = tg.shade(tg.solid(64, 64, "#1f2350"), 0.9 + 0.2 * tg.noise(64, 64, 4, 3))
    for cx, cy, r, t in ((0.2, 0.25, 0.07, 0.2), (0.7, 0.15, 0.05, 0), (0.5, 0.6, 0.085, 0.4), (0.85, 0.75, 0.05, 0.1), (0.15, 0.8, 0.045, 0.6)):
        img = tg.draw(img, tg.mask_circle(64, 64, cx, cy, r * 1.9, 0.1), "#4a6a7a", 0.35)
        img = tg.draw(img, star_mask(64, 64, cx, cy, r, 0.45, t), "#c9f0a0")
    return img


def shag(color, seed=0):
    n = 0.5 * tg.noise(32, 32, 16, seed) + 0.5 * tg.fbm(32, 32, 8, 2, seed + 2)
    return tg.shade(tg.solid(32, 32, color), 0.72 + 0.5 * n)


def track():
    """Wooden toy track, seen from above: two grooves, joints like jigsaw pieces. u across, v along."""
    w, h = 64, 64
    img = wood(w, h, "#d9a866", 7, 0.14, vertical=True)
    x, y = tg.grid(w, h)
    for c in (0.27, 0.73):
        d = np.abs(x - c) * w
        img = tg.shade(img, np.interp(d, [0, 3.2, 4, 5], [0.5, 0.56, 0.8, 1.0]))
        img = tg.shade(img, 1 + 0.25 * np.exp(-((x - c) * w + 5) ** 2))
    img[:, :2] *= 0.75; img[:, -2:] *= 0.75
    joint = (np.abs(y - 0.5) * h < 0.7) & (np.abs(x - 0.5) > 0.07)
    knob = tg.mask_circle(w, h, 0.5, 0.42, 0.085) - tg.mask_circle(w, h, 0.5, 0.42, 0.06)
    img = tg.shade(img, 1 - 0.5 * joint)
    return tg.shade(img, 1 - 0.5 * np.clip(knob, 0, 1))


def spine(kind, seed=0):
    """Back of a book in greys, to be tinted. Width x height."""
    w, h = 32, 64
    x, y = tg.grid(w, h)
    img = tg.shade(tg.solid(w, h, "#d8d8d8"), (0.62 + 0.42 * np.sin(np.clip(x, 0.02, 0.98) * math.pi) ** 0.6) * (0.95 + 0.1 * tg.noise(w, h, 16, seed)))
    gold = "#ffe9a8"
    if kind == 0:
        for b in (0.09, 0.14, 0.86, 0.91):
            img = tg.draw(img, (np.abs(y - b) * h < 0.8).astype(np.float32), gold)
        img = tg.draw(img, tg.mask_rect(w, h, 0.22, 0.26, 0.78, 0.6, 0.05), "#fff6dc")
        for i, l in enumerate((0.3, 0.38, 0.2)):
            img = tg.draw(img, tg.mask_rect(w, h, 0.5 - l / 2, 0.32 + i * 0.09, 0.5 + l / 2, 0.355 + i * 0.09), "#555060")
    elif kind == 1:
        for b in (0.12, 0.3, 0.7, 0.88):
            img = tg.shade(img, 1 - 0.45 * np.exp(-((y - b) * h / 1.2) ** 2) + 0.35 * np.exp(-((y - b) * h / 1.2 + 1.6) ** 2))
        img = tg.draw(img, star_mask(w, h, 0.5, 0.5, 0.26, 0.5), gold)
    else:
        img = tg.draw(img, tg.mask_rect(w, h, 0, 0.08, 1, 0.2), "#fffaf0")
        img = tg.draw(img, tg.mask_rect(w, h, 0, 0.78, 1, 0.94), "#8a8a8a")
        for i in range(4):
            img = tg.draw(img, tg.mask_circle(w, h, 0.5, 0.3 + i * 0.12, 0.12), gold)
    return img


def pages():
    n = tg.noise(32, 32, 2, 3, cells_y=16)
    return tg.shade(tg.solid(32, 32, "#f1e6c8"), 0.78 + 0.3 * n)


def copy_book():
    """Page of a copy book: blue lines, a red margin, a few words of ink nobody can read."""
    x, y = tg.grid(64, 64)
    img = tg.shade(tg.solid(64, 64, "#fbf8ee"), 0.97 + 0.05 * tg.noise(64, 64, 8, 3))
    img = tg.draw(img, ((y * 8) % 1 < 0.1) * 0.75, "#7aa4dc")
    img = tg.draw(img, (np.abs(x - 0.14) < 0.012) * 0.85, "#e0584a")
    word = (tg.noise(64, 8, 32, 9, cells_y=8) > 0.5).repeat(8, axis=0)
    line = np.abs(((y * 8) % 1) - 0.62 - 0.16 * np.sin(x * 130) * np.cos(x * 47)) < 0.12
    return tg.draw(img, (line & word & (x > 0.2) & (x < 0.93)) * 0.8, "#4a5a9a")


def cobweb():
    """Quarter of a web, its middle in the lower left corner. RGBA."""
    x, y = tg.grid(64, 64)
    y = 1 - y
    r, a = np.hypot(x, y), np.arctan2(y, x) / (math.pi / 2)
    spokes = np.abs(a * 6 - np.round(a * 6)) * r < 0.045
    sag = r * (1 + 0.10 * np.cos((a * 6 % 1 - 0.5) * math.pi))
    rings = np.zeros_like(x, bool)
    for q in (0.18, 0.32, 0.47, 0.63, 0.8, 0.98):
        rings |= np.abs(sag - q) < 0.011
    m = (spokes | rings) & (r < 1.0)
    return tg.with_alpha(tg.solid(64, 64, "#dfe2f0"), m * 1.0)


def siding():
    """Clapboards of the doll's house, greyish white for tinting."""
    _, y = tg.grid(32, 32)
    f = (y * 4) % 1
    return tg.shade(tg.solid(32, 32, "#f8f4f0"), np.interp(f, [0, 0.12, 0.8, 0.95, 1], [1.05, 1.0, 0.92, 0.62, 0.6]) * (0.97 + 0.06 * tg.noise(32, 32, 8, 2)))


def lit_window(w=32, h=32, frame="#fbf6ea"):
    x, y = tg.grid(w, h)
    img = tg.ramp(np.clip(np.hypot(x - 0.5, (y - 0.6)) * 1.5, 0, 1), "#fff3b8", "#ffd060", "#f0962c")
    for c in ("x", "y"):
        d = np.abs((x if c == "x" else y) - 0.5) * w
        img = tg.draw(img, np.clip(1.8 - d, 0, 1), frame)
    return border(img, 0.09, frame)


def door_panels():
    img = wood(32, 64, "#efe6d2", 3, 0.05, vertical=True)
    for y0, y1 in ((0.07, 0.46), (0.54, 0.93)):
        for x0, x1 in ((0.12, 0.46), (0.54, 0.88)):
            m = tg.mask_rect(32, 64, x0, y0, x1, y1)
            mi = tg.mask_rect(32, 64, x0 + 0.06, y0 + 0.03, x1 - 0.06, y1 - 0.03)
            img = tg.shade(img, 1 - 0.28 * np.clip(m - mi, 0, 1))
            img = tg.shade(img, 1 + 0.06 * mi)
    return img


def curtain():
    img = tg.shade(tg.solid(32, 32, "#c23a52"), 0.92 + 0.16 * tg.noise(32, 32, 16, 5))
    for cx, cy in ((0.25, 0.27), (0.75, 0.77)):
        img = tg.draw(img, star_mask(32, 32, cx, cy, 0.15, 0.5), "#ffd873")
    return img


def ruler():
    w, h = 64, 64
    img = wood(w, h, "#f2c548", 4, 0.1, vertical=True)
    for i in range(16):
        l = 0.42 if i % 8 == 0 else 0.3 if i % 4 == 0 else 0.18
        img[i * 4, : int(l * w)] *= 0.3
    for i, n in enumerate("12"):
        m = np.rot90(glyph(n, 24, 24, 0.75), 0)
        y0 = 4 + i * 32
        img[y0:y0 + 24, 34:58] = tg.draw(img[y0:y0 + 24, 34:58], m, "#6a4a18")
    img[:, 0] *= 0.7; img[:, -1] *= 0.7
    return img


def crayon():
    """Paper sleeve in greys, for tinting. u around, v along."""
    w, h = 32, 64
    x, y = tg.grid(w, h)
    img = tg.shade(tg.solid(w, h, "#e6e6e6"), 0.95 + 0.1 * tg.noise(w, h, 8, 1))
    for c in (0.1, 0.9):
        band = np.clip(2.6 - np.abs((y - c) * h + 1.6 * np.sin(x * math.tau * 2)), 0, 1)
        img = tg.draw(img, band, "#403a48")
    img = tg.draw(img, tg.mask_rect(w, h, 0.1, 0.36, 0.9, 0.64, 0.14), "#403a48")
    return tg.draw(img, tg.mask_rect(w, h, 0.2, 0.44, 0.8, 0.56, 0.08), "#e6e6e6")


def plastic():
    n = tg.noise(32, 32, 4, 4)
    return tg.shade(tg.solid(32, 32, "#f4f4f4"), 0.94 + 0.08 * n)


def stud():
    """Top of a building brick, one stud, to be tinted."""
    img = tg.solid(32, 32, "#eeeeee")
    sh = tg.mask_circle(32, 32, 0.57, 0.58, 0.32, 0.08)
    img = tg.shade(img, 1 - 0.42 * sh)
    m = tg.mask_circle(32, 32, 0.5, 0.5, 0.31)
    img = tg.draw(img, m, "#dedede")
    hi = np.clip(m - tg.mask_circle(32, 32, 0.535, 0.535, 0.29), 0, 1)
    lo = np.clip(m - tg.mask_circle(32, 32, 0.465, 0.465, 0.29), 0, 1)
    img = tg.shade(tg.draw(img, hi, "#ffffff"), 1 - 0.38 * lo)
    return tg.draw(img, tg.mask_circle(32, 32, 0.485, 0.485, 0.22), "#f6f6f6")


def chute():
    """Floor of the marble run: the marbles have worn two grooves, chevrons point uphill. u across, v uphill."""
    w = h = 64
    x, y = tg.grid(w, h)
    img = tg.shade(tg.solid(w, h, "#f5e4b6"), 0.95 + 0.08 * tg.noise(w, h, 4, 6, cells_y=8))
    for c in (0.27, 0.73):
        d = np.abs(x - c) * w
        img = tg.shade(img, np.interp(d, [0, 3.5, 5, 6.2], [0.74, 0.78, 0.94, 1.0]))
        img = tg.shade(img, 1 + 0.1 * np.exp(-((x - c) * w - 6) ** 2))
    for k, (c, a) in enumerate((("#e8862c", 0.0), ("#d9482f", 0.19))):
        m = np.clip(1.2 - np.abs((y - 0.3 - a - np.abs(x - 0.5) * 0.9) * h) / 2.6, 0, 1) * (np.abs(x - 0.5) < 0.15)
        img = tg.draw(img, m, c)
    return tg.shade(img, np.interp(np.minimum(x, 1 - x) * w, [0, 2, 5], [0.72, 0.9, 1.0]))


def light_fan():
    """Light that falls through the door on the boards: bright at the bottom of the picture, gone at the top. RGBA."""
    x, y = tg.grid(32, 32)
    a = np.clip(y, 0, 1) ** 1.3 * np.clip(np.minimum(x, 1 - x) * 5, 0, 1)
    return tg.with_alpha(tg.solid(32, 32, "#ffd98a"), a)


def scribble():
    """What a child drew on the side of the drawers, at its own height: transparent, RGBA."""
    w = h = 64
    x, y = tg.grid(w, h)
    img, a = tg.solid(w, h, "#d8402c"), np.zeros((h, w), np.float32)
    rough = 0.5 + 0.5 * (tg.noise(w, h, 32, 7) > 0.4)

    def stroke(pts, color, r=1.3):
        nonlocal img, a
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            dx, dy = xb - xa, yb - ya
            t = np.clip(((x - xa) * dx + (y - ya) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
            m = np.clip(r + 0.5 - np.hypot(x - xa - t * dx, y - ya - t * dy) * w, 0, 1) * rough
            img = tg.draw(img, (m > 0.05).astype(np.float32), color)
            a = np.maximum(a, m)
    spiral = [(0.27 + 0.03 * i / 9 * math.cos(i * 0.7) * 1.6, 0.3 + 0.03 * i / 9 * math.sin(i * 0.7) * 1.6) for i in range(36)]
    stroke(spiral, "#8d4fc0")
    stroke([(0.68, 0.44), (0.68, 0.72)], "#2f6fd0"); stroke([(0.55, 0.52), (0.82, 0.5)], "#2f6fd0")           # a stick man with a cap
    stroke([(0.68, 0.72), (0.58, 0.92)], "#2f6fd0"); stroke([(0.68, 0.72), (0.79, 0.92)], "#2f6fd0")
    stroke([(0.68 + 0.09 * math.cos(t * 0.6), 0.34 + 0.09 * math.sin(t * 0.6)) for t in range(12)], "#40302a", 1.0)
    stroke([(0.56, 0.27), (0.62, 0.2), (0.75, 0.2), (0.79, 0.28), (0.52, 0.28)], "#dc3a2c", 1.7)
    stroke([(0.05, 0.95), (0.18, 0.9), (0.3, 0.96), (0.42, 0.9), (0.5, 0.95)], "#3fa744", 1.6)
    return tg.with_alpha(img, np.clip(a, 0, 1))


def sticker(kind):
    """Round sticker with a white rim, RGBA."""
    w = h = 64
    bg = {"star": "#2f6fd0", "rocket": "#3a2a6a", "dino": "#f6c02a"}[kind]
    img = tg.draw(tg.solid(w, h, "#fffaf0"), tg.mask_circle(w, h, 0.5, 0.5, 0.42), bg)
    if kind == "star":
        img = raised(img, star_mask(w, h, 0.5, 0.52, 0.32), "#ffd95a", 0.4)
    elif kind == "rocket":
        for q, c in (([(0.4, 0.68), (0.24, 0.8), (0.4, 0.5)], "#dc3a2c"), ([(0.6, 0.68), (0.76, 0.8), (0.6, 0.5)], "#dc3a2c"),
                     ([(0.42, 0.72), (0.58, 0.72), (0.5, 0.9)], "#ffb02a"), ([(0.38, 0.72), (0.38, 0.38), (0.5, 0.14), (0.62, 0.38), (0.62, 0.72)], "#f4f0e6"),
                     ([(0.405, 0.34), (0.5, 0.14), (0.595, 0.34)], "#dc3a2c")):
            img = tg.draw(img, tg.mask_poly(w, h, q), c)
        img = tg.draw(img, tg.mask_circle(w, h, 0.5, 0.47, 0.07), "#58a8e0")
        for sx, sy in ((0.22, 0.4), (0.8, 0.34), (0.74, 0.2)):
            img = tg.draw(img, tg.mask_circle(w, h, sx, sy, 0.018), "#ffffff")
    else:
        g = "#3fa744"
        for cx, cy, r in ((0.5, 0.58, 0.17), (0.4, 0.62, 0.14), (0.66, 0.3, 0.1), (0.73, 0.33, 0.07)):
            img = tg.draw(img, tg.mask_circle(w, h, cx, cy, r), g)
        for q in ([(0.52, 0.6), (0.6, 0.28), (0.72, 0.34), (0.64, 0.62)], [(0.3, 0.72), (0.12, 0.5), (0.42, 0.52)], [(0.36, 0.68), (0.36, 0.84), (0.44, 0.84), (0.44, 0.68)], [(0.54, 0.68), (0.54, 0.84), (0.62, 0.84), (0.62, 0.66)]):
            img = tg.draw(img, tg.mask_poly(w, h, q), g)
        for i in range(4):
            cx, cy = 0.3 + 0.075 * i, 0.5 - 0.045 * i
            img = tg.draw(img, tg.mask_poly(w, h, [(cx - 0.04, cy + 0.03), (cx + 0.05, cy - 0.01), (cx - 0.02, cy - 0.08)]), "#e8862c")
        img = tg.draw(img, tg.mask_circle(w, h, 0.68, 0.28, 0.02), "#201018")
    return tg.with_alpha(img, (tg.mask_circle(w, h, 0.5, 0.5, 0.48) > 0.5) * 1.0)


def fur(color, seed=0):
    n = 0.5 * tg.fbm(32, 32, 8, 2, seed) + 0.5 * tg.noise(32, 32, 16, seed + 4)
    return tg.shade(tg.solid(32, 32, color), 0.72 + 0.5 * n)


def drawing(kind):
    """Crayon drawings a child pinned to the wall."""
    w = h = 64
    paper = tg.shade(tg.solid(w, h, "#fbf6e6"), 0.96 + 0.06 * tg.noise(w, h, 16, 2))
    rough = 0.55 + 0.45 * (tg.noise(w, h, 32, 7) > 0.35)
    def scrib(img, m, c):
        return tg.draw(img, m * rough, c)
    if kind == "house":
        img = scrib(paper, tg.mask_rect(w, h, 0.0, 0.78, 1, 1), "#4faa3c")
        img = scrib(img, tg.mask_rect(w, h, 0.28, 0.45, 0.68, 0.82), "#f0a0b8")
        img = scrib(img, tg.mask_poly(w, h, [(0.22, 0.46), (0.74, 0.46), (0.48, 0.2)]), "#d8402c")
        img = scrib(img, tg.mask_rect(w, h, 0.42, 0.6, 0.54, 0.82), "#7a4a28")
        img = scrib(img, tg.mask_circle(w, h, 0.84, 0.18, 0.11), "#f8c020")
        for a in range(8):
            p = [(0.84 + math.cos(a * math.pi / 4 + d) * r, 0.18 + math.sin(a * math.pi / 4 + d) * r) for d, r in ((-0.12, 0.14), (0.12, 0.14), (0, 0.21))]
            img = scrib(img, tg.mask_poly(w, h, p), "#f8c020")
        return border(img, 0.03, "#d8cfb8")
    if kind == "castle":
        img = scrib(paper, tg.mask_rect(w, h, 0.0, 0.8, 1, 1), "#4faa3c")
        img = scrib(img, tg.mask_rect(w, h, 0.22, 0.5, 0.78, 0.84), "#c8c0d8")
        for x in (0.18, 0.42, 0.66):
            top = 0.36 if x != 0.42 else 0.26
            img = scrib(img, tg.mask_rect(w, h, x, top, x + 0.16, 0.84), "#e6ddf0")
            img = scrib(img, tg.mask_poly(w, h, [(x - 0.03, top), (x + 0.19, top), (x + 0.08, top - 0.18)]), "#d8402c")
        img = scrib(img, tg.mask_circle(w, h, 0.5, 0.78, 0.07), "#6a4028")
        img = scrib(img, star_mask(w, h, 0.85, 0.16, 0.1), "#f8c020")
        return border(img, 0.03, "#d8cfb8")
    img = scrib(paper, tg.mask_rect(w, h, 0, 0.6, 1, 1), "#4a90e0")
    img = scrib(img, tg.mask_poly(w, h, [(0.2, 0.6), (0.8, 0.6), (0.68, 0.78), (0.32, 0.78)]), "#8a5028")
    img = scrib(img, tg.mask_poly(w, h, [(0.5, 0.14), (0.5, 0.55), (0.78, 0.55)]), "#f08030")
    img = scrib(img, tg.mask_poly(w, h, [(0.46, 0.2), (0.46, 0.55), (0.26, 0.55)]), "#f8d040")
    return border(img, 0.03, "#d8cfb8")


def button_eye():
    """The eye that looks into the doll's house."""
    w = h = 64
    x, y = tg.grid(w, h)
    d = np.hypot(x - 0.5, y - 0.5)
    img = fur("#a4703c", 3).repeat(2, 0).repeat(2, 1)
    img = tg.draw(img, tg.mask_circle(w, h, 0.5, 0.52, 0.44, 0.06), "#3a2414", 0.7)
    img = tg.draw(img, tg.mask_circle(w, h, 0.5, 0.5, 0.4), "#1c1512")
    ring = np.exp(-((d - 0.33) * 40) ** 2)
    img = np.clip(img + 0.22 * ring[..., None], 0, 1)
    for dx, dy in ((-0.09, -0.09), (0.09, -0.09), (-0.09, 0.09), (0.09, 0.09)):
        img = tg.draw(img, tg.mask_circle(w, h, 0.5 + dx, 0.5 + dy, 0.045), "#6a5a50")
    return tg.draw(img, tg.mask_circle(w, h, 0.37, 0.33, 0.07, 0.04), "#ffffff", 0.9)


def eyes():
    """A pair of glowing eyes, RGBA."""
    w, h = 64, 32
    m = np.maximum(tg.mask_circle(w, h, 0.27, 0.5, 0.17), tg.mask_circle(w, h, 0.73, 0.5, 0.17))
    img = tg.solid(w, h, "#ffe25a")
    for c in (0.31, 0.69):
        img = tg.draw(img, tg.mask_circle(w, h, c, 0.55, 0.07), "#201018")
    return tg.with_alpha(img, (m > 0.5) * 1.0)


def soft_shadow(round_=True):
    x, y = tg.grid(32, 32)
    if round_:
        a = np.clip(1 - np.hypot(x - 0.5, y - 0.5) * 2, 0, 1)
    else:
        a = np.clip((0.5 - np.abs(x - 0.5)) * 3.4, 0, 1) * np.clip((0.5 - np.abs(y - 0.5)) * 3.4, 0, 1)
    return tg.with_alpha(tg.solid(32, 32, "#000000"), a * a * (3 - 2 * a))


def night_sky():
    img = tg.sky_gradient((0, "#070a26"), (0.3, "#101a48"), (0.45, "#24356e"), (0.52, "#3f5490"), (0.6, "#28386c"), (1, "#0a0e24"))
    img = tg.stars(img, 700, seed=4, y1=0.52)
    h, w = img.shape[:2]
    x, y = tg.grid(w, h)
    # the moon hangs where the window faces
    mx, my = MOON
    d = np.hypot(((x - mx + 0.5) % 1 - 0.5) * 4 / 3, y - my) * 1.0
    img = np.clip(img + (np.exp(-(d / 0.04) ** 2) * 0.5)[..., None] * tg.rgb("#a8c0ff"), 0, 1)
    disc = np.clip((0.0165 - d) * h + 0.5, 0, 1)
    face = tg.shade(tg.solid(w, h, "#fff6d8"), 0.86 + 0.18 * tg.fbm(w, h, 32, 3, 8))
    img = tg.draw(img, disc, face)
    img = tg.clouds(img, "#8fa4dc", 0.42, seed=6, y0=0.3, y1=0.56, cells=4, strength=0.75)
    # roofs and trees far below
    ridge = 0.545 + 0.02 * np.sin(x[0] * math.tau * 3) + 0.012 * np.sin(x[0] * math.tau * 8 + 1) + 0.006 * np.sin(x[0] * math.tau * 23)
    img = tg.draw(img, np.clip((y - ridge[None]) * h, 0, 1), "#10183a")
    return img


MOON = (0.64, 0.42)


# -- materials ----------------------------------------------------------------------------------------------------
LETTERS = {}


def letter(L, ch, color):
    """Material of a block's side with a letter, a digit or a picture; made when first used."""
    name = f"block_{ch.lower()}_{color}"
    if name not in L.materials:
        img = block_picture(ch, color) if ch in ("star", "moon", "ball") else block_face(ch, color)
        L.material(name, tex=img, fit=True)
    return name


def materials(L):
    m = L.material
    carpet, grip = "SURFACE_NOISE_DEFAULT", "SURFACE_NOT_SLIPPERY"
    # room
    m("floor", tex=floorboards(), tile=860)
    m("dado", tex=dado(), tile=520)
    m("clouds", tex=wall_clouds(), tile=1650)
    m("stars", tex=wall_stars(), tile=1650)
    m("frieze", tex=frieze(), tile=(1100, 275))
    m("trim", tex=wood(32, 32, "#f4ecd8", 2, 0.07), tile=500)
    m("ceiling", tex=ceiling(), tile=2200, shade=False)
    m("door", tex=door_panels(), fit=True)
    m("hall", tint=(1.0, 1.0, 1.0), shade=False, fog=False)
    m("hall_deep", tint=(1.0, 0.72, 0.36), shade=False, fog=False)
    m("hall_floor", tex="floor", tile=860, tint=(1.0, 0.86, 0.56), shade=False, fog=False)
    m("glass_pane", tint=(0.55, 0.7, 1.0), layer="transparent", alpha=0.12, collide=False, shade=False)
    m("curtain", tex=curtain(), tile=520)
    m("brass", tex=tg.metal(32, 32, "#d8a84a"), envmap=True, tint=(1, 0.9, 0.62))
    for kind in ("house", "castle", "boat"):
        m("draw_" + kind, tex=drawing(kind), fit=True)
    # furniture
    m("oak", tex=wood(64, 64, "#9a5f30", 1, 0.22), tile=900)
    m("oak_v", tex=wood(64, 64, "#9a5f30", 1, 0.22, vertical=True), tile=900)
    m("oak_dark", tex=wood(32, 32, "#6a3d20", 5, 0.2), tile=600)
    m("shelf", tex=wood(64, 64, "#c98e52", 9, 0.16), tile=900)
    m("shelf_v", tex=wood(64, 64, "#b87e46", 9, 0.16, vertical=True), tile=900)
    m("under", tex=wood(32, 32, "#54341f", 5, 0.25), tile=600)
    # rug
    m("rug_dark", tex=shag("#2f8a3a", 1), tile=420, surface=carpet)
    m("rug_light", tex=shag("#5cb84a", 2), tile=420, surface=carpet)
    m("rug_cream", tex=shag("#f2e6b8", 3), tile=420, surface=carpet)
    # bed
    q = [("star", "#3c62b8", "#ffd95a"), ("dots", "#d8453a", "#fff0d8"), ("check", "#f8e8c0", "#58a848"), ("stripes", "#f0c040", "#f8ecc8"),
         ("heart", "#f0b0c4", "#d8344a"), ("plain", "#6aa6d8", "#ffffff"), ("dots", "#5aa84e", "#fbe58a"), ("star", "#8a58b4", "#fbe9ff")]
    for i, (kind, a, b) in enumerate(q):
        m(f"quilt_{i}", tex=quilt_patch(kind, a, b), tile=600, surface=carpet)
        m(f"quilt_grip_{i}", tex=f"quilt_{i}", tile=600, surface=grip)
    m("quilt_hem", tex=quilt_patch("plain", "#c8384a", "#ffffff"), tile=600, surface=grip)
    m("pillow", tex=tg.shade(tg.solid(32, 32, "#f6f2ff"), 0.93 + 0.1 * tg.noise(32, 32, 8, 3)), tile=500, surface=carpet)
    m("sheet", tex=tg.stripes(32, 32, "#eef2ff", "#d4def8", "#eef2ff", "#eef2ff"), tile=400)
    m("fur", tex=fur("#b57c44", 3), tile=300)
    m("fur_light", tex=fur("#e6c08c", 4), tile=300)
    m("dust", tex=fur("#a298ae", 9), tile=120)
    m("cotton", tint=(1.0, 0.99, 1.0))
    m("eye_white", tint=(1, 0.98, 0.9), shade=False)
    m("domino_way", tint=(1, 1, 1), surface=grip)
    m("black", tint=(0.1, 0.08, 0.09))
    m("white", tint=(1, 1, 1))
    # painted toys: one grey-white wood, tinted
    paint = L.texture("paint", wood(32, 32, "#f6f6f6", 6, 0.09))
    glossy = L.texture("plastic", plastic())
    cloth = L.texture("cloth", tg.shade(tg.solid(32, 32, "#ececec"), 0.86 + 0.22 * tg.noise(32, 32, 16, 9)))
    sleeve = L.texture("crayon", crayon())
    clap = L.texture("siding", siding())
    knobs = L.texture("stud", stud())
    spines = [L.texture(f"spine{i}", spine(i, i)) for i in range(3)]
    for c in COLORS:
        m("paint_" + c, tex=paint, tile=420, tint=tint(c))
        m("plastic_" + c, tex=glossy, tile=420, tint=tint(c))
        m("stud_" + c, tex=knobs, tile=200, tint=tint(c))
        m("cloth_" + c, tex=cloth, tile=360, tint=tint(c), surface=carpet)
        m("crayon_" + c, tex=sleeve, tile=(400, 800), tint=tint(c), clamp=False)
        for i, s in enumerate(spines):
            m(f"spine{i}_{c}", tex=s, fit=True, tint=tint(c, 1.1))
        m("clear_" + c, tint=tuple(0.35 * k + 0.65 for k in tint(c, 1.12)), layer="transparent", alpha=0.2, collide=False)      # a hint of the colour: the whole screen may be behind it
    m("chute", tex=chute(), tile=(420, 600))
    m("light_fan", tex=light_fan(), fit=True, layer="transparent_decal", alpha=0.8, shade=False, collide=False, fog=False)
    m("scribble", tex=scribble(), fit=True, layer="alpha", collide=False)
    for k in ("star", "rocket", "dino"):
        m("sticker_" + k, tex=sticker(k), fit=True, layer="alpha", collide=False)
    m("pages", tex=pages(), tile=300)
    m("copy_book", tex=copy_book(), tile=620)
    m("cobweb", tex=cobweb(), fit=True, layer="alpha", collide=False, two_sided=True)
    m("cookie", tint=(0.86, 0.6, 0.32))
    m("cookie_side", tint=(0.7, 0.44, 0.2))
    m("snow", tint=(0.93, 0.96, 1.0))
    m("yard_camera", surface="SURFACE_CLOSE_CAMERA")
    m("track", tex=track(), tile=(460, 700))
    m("track_ramp", tex="track", tile=(460, 700), surface="SURFACE_VERY_SLIPPERY")
    m("track_side", tex=wood(32, 32, "#b07e42", 7, 0.15), tile=400)
    m("ruler", tex=ruler(), tile=(400, 800))
    m("ivory", tex=tg.shade(tg.solid(32, 32, "#f8efd9"), 0.95 + 0.1 * tg.noise(32, 32, 8, 2)), tile=300)
    m("domino", tex="ivory", tile=300, tint=(1.0, 0.965, 0.87))
    m("domino_groove", tint=(0.36, 0.27, 0.2))
    m("moon_cheek", tint=(0.96, 0.52, 0.34))
    # doll's house
    m("siding_pink", tex=clap, tile=420, tint=(1.0, 0.66, 0.74))
    m("siding_cream", tex=clap, tile=420, tint=(1.0, 0.93, 0.78))
    m("house_roof", tex=tg.shingles(64, 64, "#4a62b8"), tile=520)
    m("house_window", tex=lit_window(), fit=True, shade=False)
    m("house_dark", tint=(0.12, 0.08, 0.12))
    house_materials(L)
    # glass and water
    m("glass", tint=(0.72, 0.9, 1.0), layer="transparent", alpha=0.22, collide=False, two_sided=True)
    m("water", tex=tg.water(32, 32, "#2a86c8", "#a8e4ff"), tile=600, layer="transparent", alpha=0.5, scroll=(0.06, 0.04), collide=False, two_sided=True)
    m("gravel", tex=tg.cobble(32, 32, "#e08a5a", "#8a4a3a", 14, 4, 0.5), tile=300)
    m("weed", tex=weed(), fit=True, layer="alpha", collide=False, foliage=True)
    # effects
    m("shadow", tex=soft_shadow(), fit=True, layer="transparent_decal", alpha=0.55, shade=False, collide=False)
    m("shadow_box", tex=soft_shadow(False), fit=True, layer="transparent_decal", alpha=0.55, shade=False, collide=False)
    m("lamp_glow", tex=tg.glow(32, 32, "#ffd890", 1.6), fit=True, layer="transparent", alpha=0.7, shade=False, collide=False, two_sided=True, fog=False)
    m("lampshade", tex=lampshade(), fit=False, tile=(800, 900), shade=False, fog=False)
    m("lantern", tex=lantern(), tile=(1400, 1500), shade=False, fog=False)
    m("eyes", tex=eyes(), fit=True, layer="alpha", shade=False, collide=False)


def house_paper(bg, line, flower):
    """Tiny wallpaper: stripes with a flower in every second one."""
    img = tg.stripes(32, 32, bg, bg, line, bg, bg, line)
    for cx, cy in ((0.17, 0.25), (0.67, 0.75)):
        for i in range(5):
            t = i * math.tau / 5
            img = tg.draw(img, tg.mask_circle(32, 32, cx + 0.07 * math.sin(t), cy + 0.07 * math.cos(t), 0.05), flower)
        img = tg.draw(img, tg.mask_circle(32, 32, cx, cy, 0.035), "#fff0b0")
    return tg.shade(img, 0.92 + 0.12 * tg.noise(32, 32, 8, 5))


def house_moon():
    img = tg.shade(tg.solid(32, 32, "#8fb4f0"), 1.0)
    img = tg.draw(img, tg.mask_circle(32, 32, 0.55, 0.45, 0.24), "#f4f8ff")
    img = tg.draw(img, tg.mask_circle(32, 32, 0.44, 0.38, 0.2), "#8fb4f0")
    for x, y in ((0.2, 0.7), (0.3, 0.2), (0.8, 0.8)):
        img = tg.draw(img, tg.mask_circle(32, 32, x, y, 0.035), "#ffffff")
    for c in tg.grid(32, 32):
        img = tg.draw(img, np.clip(1.8 - np.abs(c - 0.5) * 32, 0, 1), "#5a3a22")
    return border(img, 0.1, "#5a3a22")


def house_night():
    x, y = tg.grid(32, 32)
    img = tg.ramp(np.clip(y, 0, 1), "#1c2350", "#3a4488")
    for px, py in ((0.25, 0.25), (0.7, 0.2), (0.62, 0.62), (0.3, 0.7)):
        img = tg.draw(img, tg.mask_circle(32, 32, px, py, 0.03), "#ffffff")
    for c in (x, y):
        img = tg.draw(img, np.clip(1.6 - np.abs(c - 0.5) * 32, 0, 1), "#f2ead6")
    return border(img, 0.09, "#f2ead6")


def house_fire():
    """Paper flames, RGBA."""
    x, y = tg.grid(32, 32)
    img, a = tg.solid(32, 32, "#e84a1c"), np.zeros((32, 32))
    for k, c in ((1.0, "#e84a1c"), (0.68, "#ff9a24"), (0.36, "#fff08a")):
        m = np.zeros((32, 32))
        for cx, h in ((0.22, 0.6), (0.5, 0.95), (0.77, 0.7)):
            t = np.clip((1 - y) / (h * k), 0, 1)
            m = np.maximum(m, (np.abs(x - cx - 0.05 * np.sin(y * 9)) < 0.17 * k * (1 - t ** 1.6)) & ((1 - y) < h * k))
        img = tg.draw(img, m, c)
        a = np.maximum(a, m)
    return np.dstack([img[..., :3], a]).astype(np.float32)


def house_portrait(pupils=True):
    """A doll's portrait. The eyes are just a bit too far open. Without pupils: they are an object and move."""
    img = tg.shade(tg.solid(32, 32, "#4a3a5c"), 0.8 + 0.4 * tg.noise(32, 32, 4, 8))
    img = tg.draw(img, tg.mask_circle(32, 32, 0.5, 1.0, 0.3), "#7a2f48")
    img = tg.draw(img, tg.mask_circle(32, 32, 0.5, 0.42, 0.27), "#3a241a")
    img = tg.draw(img, tg.mask_circle(32, 32, 0.5, 0.48, 0.21), "#f0dcc0")
    for x in (0.41, 0.59):
        img = tg.draw(img, tg.mask_circle(32, 32, x, 0.45, 0.066), "#ffffff")
        if pupils:
            img = tg.draw(img, tg.mask_circle(32, 32, x, 0.45, 0.034), "#101010")
    img = tg.draw(img, tg.mask_rect(32, 32, 0.45, 0.59, 0.55, 0.62), "#b03040")
    return border(img, 0.12, "#c89a3c")


def house_clock():
    img = border(tg.solid(32, 32, "#8a5a30"), 0.05, "#5a3a20")
    img = tg.draw(img, tg.mask_circle(32, 32, 0.5, 0.5, 0.44), "#f8f0d8")
    for i in range(12):
        t = i * math.tau / 12
        img = tg.draw(img, tg.mask_circle(32, 32, 0.5 + 0.37 * math.sin(t), 0.5 + 0.37 * math.cos(t), 0.028), "#40302a")
    img = tg.draw(img, tg.mask_rect(32, 32, 0.475, 0.2, 0.525, 0.5), "#201814")
    return tg.draw(img, tg.mask_poly(32, 32, [(0.5, 0.46), (0.28, 0.4), (0.27, 0.45), (0.5, 0.54)]), "#201814")


def house_mirror():
    x, y = tg.grid(32, 32)
    img = tg.ramp(np.clip(x * 0.6 + y * 0.4, 0, 1), "#a8d4e8", "#e8f8ff", "#86b8d4")
    return border(img, 0.1, "#d8a84a")


def house_materials(L):
    m = L.material
    for name, colors in (("rose", ("#c86a7c", "#b4556a", "#f6cdd2")), ("green", ("#8fae78", "#7a9a66", "#f4e6a8")), ("gold", ("#c49a58", "#ae8446", "#f0dca8")),
                         ("blue", ("#7ea6bc", "#6a92aa", "#eaf6fa")), ("lilac", ("#9a86bc", "#8672aa", "#ecd8f6"))):
        m("house_paper_" + name, tex=house_paper(*colors), tile=260)
    m("house_tile", tex=tg.checker(32, 32, "#efe8d8", "#5a5468", 2), tile=300)
    m("house_tile_blue", tex=tg.checker(32, 32, "#e6eef2", "#6a94b8", 2), tile=300)
    m("house_ceiling", tex=wood(32, 32, "#d8ccb4", 11, 0.08), tile=700)
    m("house_boards", tex=wood(64, 64, "#7a5638", 12, 0.26, vertical=True), tile=520)
    m("house_brick", tex=tg.bricks(32, 32, "#a8503a", "#6a5a50", 4, 2), tile=190)
    m("house_deep", tint=(0.10, 0.07, 0.16), shade=False)
    m("house_moon", tex=house_moon(), fit=True, shade=False)
    m("house_night", tex=house_night(), fit=True, shade=False)
    m("house_fire", tex=house_fire(), fit=True, layer="alpha", shade=False, collide=False, two_sided=True)
    m("house_portrait", tex=house_portrait(), fit=True)
    m("house_portrait_blind", tex=house_portrait(False), fit=True)
    m("panel_shade", tint=(0.42, 0.34, 0.36))
    m("house_clock", tex=house_clock(), fit=True)
    m("house_mirror", tex=house_mirror(), fit=True)
    m("button_eye", tex=button_eye(), fit=True)


def weed():
    w = h = 32
    img = np.zeros((h, w, 4), np.float32)
    x, y = tg.grid(w, h)
    for i, (cx, top) in enumerate(((0.2, 0.25), (0.42, 0.02), (0.62, 0.15), (0.82, 0.35))):
        c = cx + 0.07 * np.sin(y * 9 + i * 2)
        m = (np.abs(x - c) < 0.075) & (y > top)
        img[..., :3] = np.where(m[..., None], tg.rgb("#4ab85a") * (0.55 + 0.6 * (1 - y))[..., None], img[..., :3])
        img[..., 3] = np.maximum(img[..., 3], m)
    img[..., :3] = np.where(img[..., 3:] > 0, img[..., :3], tg.rgb("#2f7a3a"))
    return np.clip(img, 0, 1)


def lampshade():
    x, y = tg.grid(32, 32)
    img = tg.ramp(np.clip(y, 0, 1), "#f0a040", "#ffd880", "#fff2c0", "#ffd070")
    return tg.draw(img, star_mask(32, 32, 0.5, 0.5, 0.2), "#fffbe0")


def lantern():
    """Paper globe: ribs across, brightest in the middle."""
    x, y = tg.grid(32, 64)
    img = tg.ramp(1 - np.abs(y - 0.5) * 2, "#f0a848", "#ffe098", "#fff4cc")
    return tg.shade(img, 1 - 0.16 * ((y * 8) % 1 < 0.14))
