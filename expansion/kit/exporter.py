"""Turns a sm64kit Level into <repo>/levels/<name>/<name>_assets.inc.c and a .blend. Used through Level.export()."""
import math
import pathlib
import time
from collections import defaultdict
from itertools import groupby

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from mesh import TAU, cross, dot, length, norm, polygon_normal, triangulate, lerp
from sm64kit import LAYERS, GBI_FORMATS, REPO, SCALE, to_blender, Area, Model

FORCE_SURFACES = {"SURFACE_0004", "SURFACE_FLOWING_WATER", "SURFACE_DEEP_MOVING_QUICKSAND", "SURFACE_SHALLOW_MOVING_QUICKSAND",
                  "SURFACE_MOVING_QUICKSAND", "SURFACE_HORIZONTAL_WIND", "SURFACE_INSTANT_MOVING_QUICKSAND"}
LAYER_ORDER = ["opaque", "decal", "alpha", "transparent", "transparent_decal", "transparent_late"]
COINS = {"bhvYellowCoin": 1, "bhvOneCoin": 1, "bhvRedCoin": 2, "bhvThreeCoinsSpawn": 3, "bhvTenCoinsSpawn": 10,
         "bhvHiddenBlueCoin": 5, "bhvGoomba": 1, "bhvBobomb": 1}


def key(p):
    return (round(p[0], 1), round(p[1], 1), round(p[2], 1))


class Tri:
    __slots__ = ("p", "uv", "col", "mat", "part", "n", "smooth", "nrm", "rgb")

    def __init__(self, p, uv, col, mat, part, n, smooth):
        self.p, self.uv, self.col, self.mat, self.part, self.n, self.smooth = p, uv, col, mat, part, n, smooth


def project_uv(pts, n):
    """UVs in units along the face's own plane, v up."""
    if abs(n[1]) > 0.7:
        return [(p[0], -p[2]) for p in pts]
    side = norm((n[2], 0, -n[0]))
    up = cross(n, side)
    return [(dot(p, side), dot(p, up)) for p in pts]


def triangles(level, group):
    """All visible triangles of a group with UVs in texture repeats (v down, like the hardware)."""
    out = []
    for part in group.parts:
        if not part.vis:
            continue
        for f in part.mesh.faces:
            m = level.materials[f.mat]
            n = polygon_normal(f.pts)
            uv = f.uv
            if m["fit"]:
                if uv is None or len(uv) != len(f.pts):
                    uv = [(0, 0), (1, 0), (1, 1), (0, 1)][:len(f.pts)] if len(f.pts) <= 4 else project_fit(f.pts, n)
                uv = [(u, 1 - v) for u, v in uv]
            else:
                uv = uv or project_uv(f.pts, n)
                if m["rot"]:
                    s, c = math.sin(math.radians(m["rot"])), math.cos(math.radians(m["rot"]))
                    uv = [(u * c - v * s, u * s + v * c) for u, v in uv]
                uv = [(u / m["tile"][0], -v / m["tile"][1]) for u, v in uv]
            col = f.col
            if col is None:
                col = [(1, 1, 1)] * len(f.pts)
            elif not isinstance(col[0], (tuple, list)):
                col = [tuple(col)] * len(f.pts)
            for idx in polygon_triangles(f.pts, n):
                tn = polygon_normal([f.pts[i] for i in idx])
                if length(cross(sub(f.pts[idx[1]], f.pts[idx[0]]), sub(f.pts[idx[2]], f.pts[idx[0]]))) < 0.5:
                    continue
                out.append(Tri([f.pts[i] for i in idx], [uv[i] for i in idx], [col[i] for i in idx], f.mat, part, tn, f.smooth))
    return out


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def project_fit(pts, n):
    uv = project_uv(pts, n)
    u0, u1 = min(u for u, _ in uv), max(u for u, _ in uv)
    v0, v1 = min(v for _, v in uv), max(v for _, v in uv)
    return [((u - u0) / max(1e-6, u1 - u0), (v - v0) / max(1e-6, v1 - v0)) for u, v in uv]


def polygon_triangles(pts, n):
    if len(pts) == 3:
        return [(0, 1, 2)]
    if len(pts) == 4:
        # The shorter diagonal, unless it would fold a concave quad over
        def ok(tris):
            return all(dot(cross(sub(pts[b], pts[a]), sub(pts[c], pts[a])), n) > -1e-6 for a, b, c in tris)
        a, b = [(0, 1, 2), (0, 2, 3)], [(0, 1, 3), (1, 2, 3)]
        if length(sub(pts[0], pts[2])) > length(sub(pts[1], pts[3])) + 1e-3:
            a, b = b, a
        return a if ok(a) else b
    side = norm(cross((0, 1, 0), n)) if abs(n[1]) < 0.9 else (1, 0, 0)
    up = cross(n, side)
    return triangulate([(dot(p, side), dot(p, up)) for p in pts])


def subdivide(tris, max_edge):
    """Splits long edges at their middle. The choice only depends on the edge, so neighbours stay closed."""
    def limit(t):
        return t.part.max_edge or max_edge
    out, todo = [], list(tris)
    shared = defaultdict(lambda: 1e9)
    for t in todo:  # an edge shared by two parts uses the finer limit
        for i in range(3):
            e = frozenset((key(t.p[i]), key(t.p[(i + 1) % 3])))
            shared[e] = min(shared[e], limit(t))
    while todo:
        t = todo.pop()
        cut = []
        for i in range(3):
            a, b = t.p[i], t.p[(i + 1) % 3]
            lim = shared[frozenset((key(a), key(b)))]
            cut.append(length(sub(a, b)) > lim)
        if not any(cut):
            out.append(t)
            continue
        mid = lambda i: (lerp(t.p[i], t.p[(i + 1) % 3], .5), lerp(t.uv[i], t.uv[(i + 1) % 3], .5), lerp(t.col[i], t.col[(i + 1) % 3], .5))
        cor = lambda i: (t.p[i], t.uv[i], t.col[i])
        n = sum(cut)
        if n == 3:
            m = [mid(i) for i in range(3)]
            new = [(cor(0), m[0], m[2]), (m[0], cor(1), m[1]), (m[2], m[1], cor(2)), (m[0], m[1], m[2])]
        elif n == 1:
            i = cut.index(True)
            m = mid(i)
            new = [(cor(i), m, cor((i + 2) % 3)), (m, cor((i + 1) % 3), cor((i + 2) % 3))]
        else:
            i = cut.index(False)  # edges i+1 and i+2 are cut; they meet at corner i+2
            a, b, c = cor(i), cor((i + 1) % 3), cor((i + 2) % 3)
            m1, m2 = mid((i + 1) % 3), mid((i + 2) % 3)
            if length(sub(a[0], m1[0])) < length(sub(b[0], m2[0])):
                new = [(m1, c, m2), (a, m1, m2), (a, b, m1)]
            else:
                new = [(m1, c, m2), (a, b, m2), (b, m1, m2)]
        for tri in new:
            for i in range(3):
                e = frozenset((key(tri[i][0]), key(tri[(i + 1) % 3][0])))
                if e not in shared:
                    shared[e] = limit(t)
            todo.append(Tri([v[0] for v in tri], [v[1] for v in tri], [v[2] for v in tri], t.mat, t.part, t.n, t.smooth))
        # halves of a shared edge inherit its limit, whichever side is split first
        for i in range(3):
            if cut[i]:
                a, b = t.p[i], t.p[(i + 1) % 3]
                lim, m = shared[frozenset((key(a), key(b)))], lerp(a, b, .5)
                for q in (a, b):
                    e = frozenset((key(q), key(m)))
                    shared[e] = min(shared[e], lim)
    # a triangle emitted before a neighbour lowered an edge's limit is cut again
    again = [t for t in out if any(length(sub(t.p[i], t.p[(i + 1) % 3])) > shared[frozenset((key(t.p[i]), key(t.p[(i + 1) % 3])))]
                                   for i in range(3))]
    if again:
        cut_again = set(again)
        keep = [t for t in out if t not in cut_again]
        return keep + subdivide_with(again, shared, max_edge)
    return out


def subdivide_with(tris, shared, max_edge):
    out, todo = [], list(tris)
    while todo:
        t = todo.pop()
        lengths = [length(sub(t.p[i], t.p[(i + 1) % 3])) for i in range(3)]
        over = [i for i in range(3) if lengths[i] > shared.get(frozenset((key(t.p[i]), key(t.p[(i + 1) % 3]))), max_edge)]
        if not over:
            out.append(t)
            continue
        i = max(over, key=lambda k: lengths[k])
        j, k = (i + 1) % 3, (i + 2) % 3
        m = (lerp(t.p[i], t.p[j], .5), lerp(t.uv[i], t.uv[j], .5), lerp(t.col[i], t.col[j], .5))
        for a, b in ((i, None), (None, j)):
            pts = [(t.p[x], t.uv[x], t.col[x]) if x is not None else m for x in (a, b, k)]
            todo.append(Tri([v[0] for v in pts], [v[1] for v in pts], [v[2] for v in pts], t.mat, t.part, t.n, t.smooth))
    return out


def smooth_normals(tris, crease=0.55):
    """Corner normals: averaged over smooth neighbours of the same part whose faces are within about 57 degrees."""
    at = defaultdict(list)
    for t in tris:
        a = length(cross(sub(t.p[1], t.p[0]), sub(t.p[2], t.p[0])))
        for p in t.p:
            at[(id(t.part), key(p))].append((t, a))
    for t in tris:
        t.nrm = []
        for p in t.p:
            if not t.smooth:
                t.nrm.append(t.n)
                continue
            s = (0.0, 0.0, 0.0)
            for o, a in at[(id(t.part), key(p))]:
                if o.smooth and dot(o.n, t.n) > crease:
                    s = (s[0] + o.n[0] * a, s[1] + o.n[1] * a, s[2] + o.n[2] * a)
            t.nrm.append(norm(s))


def hemisphere(n=28):
    """Directions over the hemisphere around +y, denser towards the top (cosine weighted)."""
    out = []
    for i in range(n):
        r, a = math.sqrt((i + 0.5) / n), i * 2.399963
        out.append((r * math.cos(a), math.sqrt(max(0.0, 1 - r * r)), r * math.sin(a)))
    return out


def bake(level, group, tris):
    """Vertex colours: ambient from sky and ground, corner darkening, sun with shadows, lamps."""
    baked_area = isinstance(group, Area)
    solid = [t for t in tris if level.materials[t.mat]["layer"] in ("opaque", "alpha") and t.part.ao]
    bvh = None
    if solid:
        verts = [p for t in solid for p in t.p]
        bvh = BVHTree.FromPolygons(verts, [(i, i + 1, i + 2) for i in range(0, len(verts), 3)])
    rays, sun, cache = hemisphere(), level.sun_dir, {}
    centre_sum = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
    for t in tris:
        c = tuple(sum(p[i] for p in t.p) / 3 for i in range(3))
        for p, n in zip(t.p, t.nrm):
            if level.materials[t.mat]["foliage"]:
                n = (0.0, 1.0, 0.0)
            s = centre_sum[(key(p), key((n[0] * 9, n[1] * 9, n[2] * 9)))]
            s[0] += c[0]; s[1] += c[1]; s[2] += c[2]; s[3] += 1

    def light_at(p, n):
        k = (key(p), key((n[0] * 9, n[1] * 9, n[2] * 9)))
        if k in cache:
            return cache[k]
        s = centre_sum[k]
        c = (s[0] / s[3], s[1] / s[3], s[2] / s[3])
        d = sub(c, p)
        sink = min(0.0, dot(d, n))           # round shapes: the centres of the faces lie below the corner, don't dive in
        d = tuple(d[i] - n[i] * sink for i in range(3))
        pull = min(0.25, 30 / max(1.0, length(d)))
        o = Vector([p[i] + d[i] * pull + n[i] * 6 for i in range(3)])
        occ = 0.0
        if bvh and level.ao > 0:
            side = norm(cross((0, 1, 0), n)) if abs(n[1]) < 0.95 else (1, 0, 0)
            fwd = cross(side, n)
            for r in rays:
                v = Vector([side[i] * r[0] + n[i] * r[1] + fwd[i] * r[2] for i in range(3)])
                hit = bvh.ray_cast(o, v, level.ao_dist)
                if hit[0] is not None:
                    occ += 1 - hit[3] / level.ao_dist
            occ /= len(rays)
        ao = 1 - level.ao * min(1.0, occ * 1.6)
        t = n[1] * 0.5 + 0.5
        col = [lerp(level.ground[i], level.ambient[i], t) * ao for i in range(3)]
        d = dot(n, sun)
        if d > 0:
            lit = d
            if bvh and level.shadow > 0 and baked_area and bvh.ray_cast(o, Vector(sun), 30000)[0] is not None:
                lit *= 1 - level.shadow
            col = [col[i] + level.sun_color[i] * lit for i in range(3)]
        for pos, color, radius, intensity, shadow in group.lights:
            v = sub(pos, o)
            dist = length(v)
            if dist >= radius:
                continue
            u = (v[0] / max(dist, 1), v[1] / max(dist, 1), v[2] / max(dist, 1))
            f = max(0.0, dot(n, u) * 0.8 + 0.2) * (1 - (dist / radius) ** 2) ** 2 * intensity
            if f > 0.01 and shadow and bvh and bvh.ray_cast(o, Vector(u), max(1.0, dist - 40))[0] is not None:
                f *= 0.15
            col = [col[i] + color[i] * f for i in range(3)]
        cache[k] = col
        return col

    for t in tris:
        m = level.materials[t.mat]
        t.rgb = []
        for p, n, c in zip(t.p, t.nrm, t.col):
            l = light_at(p, (0.0, 1.0, 0.0) if m["foliage"] else n) if m["shade"] else (1, 1, 1)
            t.rgb.append(tuple(min(1.0, max(0.0, l[i] * m["tint"][i] * c[i])) for i in range(3)))


# -- C output -----------------------------------------------------------------------------------------------------
def words(data):
    """Bytes as u64 literals (little endian machine, so the bytes stay in order)."""
    data = data + b"\0" * (-len(data) % 8)
    v = np.frombuffer(data, "<u8")
    return "\n".join("    " + " ".join(f"0x{x:016X}," for x in v[i:i + 6]) for i in range(0, len(v), 6))


def combiner(m):
    if m["layer"].startswith("transparent"):
        # opacity from the primitive colour: it survives fog, which takes over the vertex alpha
        return ("gsDPSetCombineLERP(TEXEL0, 0, SHADE, 0, TEXEL0, 0, PRIMITIVE, 0, TEXEL0, 0, SHADE, 0, TEXEL0, 0, PRIMITIVE, 0)"
                if m["tex"] else "gsDPSetCombineLERP(0, 0, 0, SHADE, 0, 0, 0, PRIMITIVE, 0, 0, 0, SHADE, 0, 0, 0, PRIMITIVE)")
    if not m["tex"]:
        return "gsDPSetCombineMode(G_CC_SHADE, G_CC_SHADE)"
    if m["layer"] in ("alpha", "decal"):
        return ("gsDPSetCombineLERP(TEXEL0, 0, SHADE, 0, 0, 0, 0, TEXEL0, TEXEL0, 0, SHADE, 0, 0, 0, 0, TEXEL0)")
    return "gsDPSetCombineLERP(TEXEL0, 0, SHADE, 0, 0, 0, 0, 1, TEXEL0, 0, SHADE, 0, 0, 0, 0, 1)"


def second_cycle(c):
    head, body = c.split("(", 1)
    if head == "gsDPSetCombineMode":
        return "gsDPSetCombineMode(G_CC_SHADE, G_CC_PASS2)"
    first = body.rstrip(")").split(", ")[:8]
    return f"{head}({', '.join(first)}, 0, 0, 0, COMBINED, 0, 0, 0, COMBINED)"


def upright(tri, exact):
    """A wall must stay a wall: rounding can tilt a tall triangle so far (normal y over 0.01) that the game takes it for a floor or a ceiling.
    Cut at the upright line through the middle corner, both halves are exactly upright. exact: normal before rounding."""
    n = norm(polygon_normal(tri))
    if abs(exact[1]) > 0.004 or not 0.01 < abs(n[1]) < 0.2:
        return [tri]
    far = max(range(3), key=lambda i: math.hypot(tri[i][0] - tri[i - 1][0], tri[i][2] - tri[i - 1][2]))
    a, b, m = tri[far - 1], tri[far], tri[(far + 1) % 3]
    dx, dz = b[0] - a[0], b[2] - a[2]
    t = ((m[0] - a[0]) * dx + (m[2] - a[2]) * dz) / ((dx * dx + dz * dz) or 1)
    cut = (m[0], int(round(a[1] + (b[1] - a[1]) * t)), m[2])
    return [t for t in ([a, cut, m], [cut, b, m]) if len(set(t)) == 3]


def settle_order(tris):
    """The game sorts floors (and ceilings) by the height of their FIRST corner and takes the first one that fits, so a flat board
    over a big slope can be missed. Turns the triangles (lists of three points) until the upper floor comes first wherever two
    overlap. -> number of pairs that stay wrong, mostly because they run through each other."""
    left = 0
    for sign in (1, -1):
        info, grid = {}, defaultdict(list)
        for i, (a, b, c) in enumerate(tris):
            n = cross(sub(b, a), sub(c, a))
            if n[1] * sign <= 0.01 * length(n):
                continue
            info[i] = [a, n, 0]
            for gx in range(min(a[0], b[0], c[0]) // 512, max(a[0], b[0], c[0]) // 512 + 1):
                for gz in range(min(a[2], b[2], c[2]) // 512, max(a[2], b[2], c[2]) // 512 + 1):
                    grid[(gx, gz)].append(i)
        pairs = set()
        for i in info:
            t = tris[i]
            mid = tuple(sum(p[k] for p in t) / 3 for k in range(3))
            for q in [mid] + [lerp(p, mid, .06) for p in t] + [lerp(lerp(p, r, .5), mid, .06) for p, r in zip(t, t[1:] + t[:1])]:
                hits = []
                for j in grid[(int(q[0] // 512), int(q[2] // 512))]:
                    if all((v[2] - u[2]) * (q[0] - u[0]) * sign - (v[0] - u[0]) * (q[2] - u[2]) * sign >= 0 for u, v in zip(tris[j], tris[j][1:] + tris[j][:1])):
                        o, n, _ = info[j]
                        hits.append((sign * (o[1] - (n[0] * (q[0] - o[0]) + n[2] * (q[2] - o[2])) / n[1]), j))
                pairs |= {(a, b) for ha, a in hits for hb, b in hits if ha > hb + 2 and info[a][1][1] * sign > .5 * length(info[a][1])}
        key = lambda i: sign * tris[i][info[i][2]][1]
        best = lambda i, f: f(range(3), key=lambda k: sign * tris[i][k][1])
        for _ in range(6):
            wrong = [(a, b) for a, b in pairs if key(a) <= key(b)]
            for a, b in wrong:
                if key(a) <= key(b):
                    info[b][2] = best(b, min)
                if key(a) <= key(b):
                    info[a][2] = best(a, max)
        left += sum(key(a) <= key(b) for a, b in pairs)
        for i, (_, _, k) in info.items():
            tris[i][:] = tris[i][k:] + tris[i][:k]
    return left


class Writer:
    def __init__(self, level):
        self.level, self.out, self.used_tex, self.scrolls = level, [], [], []
        self.stats = defaultdict(int)

    def texture_symbol(self, name):
        if name not in self.used_tex:
            self.used_tex.append(name)
        return f"{self.level.name}_tex_{name}"

    def material(self, m, lit, layer, scroll_split=False):
        """-> (commands that set it up, commands that undo it)"""
        fog = self.level.fog_def is not None and m["fog"] and layer in LAYERS and self.group_fog
        clear, setm = [], []
        if not lit:
            clear.append("G_LIGHTING")
        if m["two_sided"]:
            clear.append("G_CULL_BACK")
        begin = ["gsDPPipeSync()"]
        end = ["gsDPPipeSync()"]
        comb = combiner(m)
        mode = LAYERS[layer][1]
        own = next(q for name, q in LAYERS.values() if name == LAYERS[layer][0])  # what the layer's next list expects
        if fog:
            c, a, b = self.level.fog_def
            r, g, bl = (int(round(x * 255)) for x in c)
            begin += ["gsDPSetCycleType(G_CYC_2CYCLE)", f"gsDPSetRenderMode(G_RM_FOG_SHADE_A, {mode}2)",
                      f"gsDPSetFogColor({r}, {g}, {bl}, 255)", f"gsSPFogPosition({a}, {b})", "gsSPSetGeometryMode(G_FOG)"]
            end += ["gsDPSetCycleType(G_CYC_1CYCLE)", f"gsDPSetRenderMode({own}, {own}2)", "gsSPClearGeometryMode(G_FOG)"]
            comb = second_cycle(comb)
        elif mode != own:
            begin.append(f"gsDPSetRenderMode({mode}, {mode}2)")
            end.append(f"gsDPSetRenderMode({own}, {own}2)")
        if clear:
            begin.append(f"gsSPClearGeometryMode({' | '.join(clear)})")
            end.append(f"gsSPSetGeometryMode({' | '.join(clear)})")
        if m["envmap"]:
            begin.append("gsSPSetGeometryMode(G_LIGHTING | G_TEXTURE_GEN)")
            end.append("gsSPClearGeometryMode(G_TEXTURE_GEN)")
        begin.append(comb)
        end.append("gsDPSetCombineMode(G_CC_SHADE, G_CC_SHADE)")
        if layer.startswith("transparent"):
            begin.append(f"gsDPSetPrimColor(0, 0, 255, 255, 255, {int(round(m['alpha'] * 255))})")
        if lit or m["envmap"]:
            tint = m["tint"]
            k = (tuple(round(c, 3) for c in tint), m["shade"])
            sym = self.lights.setdefault(k, f"{self.level.name}_lights_{len(self.lights)}")
            begin += [f"gsSPLight(&{sym}.l, 1)", f"gsSPLight(&{sym}.a, 2)"]
        if m["tex"]:
            t = self.level.textures[m["tex"]]
            sym, (fmt, siz) = self.texture_symbol(m["tex"]), GBI_FORMATS[t.fmt]
            wrap = "G_TX_CLAMP" if m["clamp"] else "G_TX_MIRROR" if m["mirror"] else "G_TX_WRAP"
            macro = "gsDPLoadTextureBlock_4b" if siz == "G_IM_SIZ_4b" else "gsDPLoadTextureBlock"
            size = f"{fmt}, {t.w}, {t.h}" if siz == "G_IM_SIZ_4b" else f"{fmt}, {siz}, {t.w}, {t.h}"
            scale = "0x7C0, 0x7C0" if m["envmap"] and t.w == 32 else "0xF80, 0xF80" if m["envmap"] else "0xFFFF, 0xFFFF"
            begin += [f"gsSPTexture({scale}, 0, G_TX_RENDERTILE, G_ON)",
                      f"{macro}({sym}, {size}, 0, {wrap}, {wrap}, {int(math.log2(t.w))}, {int(math.log2(t.h))}, G_TX_NOLOD, G_TX_NOLOD)"]
            end.insert(0, "gsSPTexture(0xFFFF, 0xFFFF, 0, G_TX_RENDERTILE, G_OFF)")
        return begin, end

    def batches(self, tris, lit, m, prefix):
        """Vertex arrays of at most 60 and the commands that draw them."""
        t0 = self.level.textures[m["tex"]] if m["tex"] else None
        cmds, verts, index, order = [], [], {}, []
        def flush():
            nonlocal verts, index, order
            if not order:
                return
            name = f"{prefix}_vtx_{len(cmds)}"
            body = "\n".join("    " + v for v in verts)
            self.out.append(f"static const Vtx {name}[] = {{\n{body}\n}};\n")
            cmds.append(f"gsSPVertex({name}, {len(verts)}, 0)")
            for i in range(0, len(order) - 1, 2):
                a, b = order[i], order[i + 1]
                cmds.append(f"gsSP2Triangles({a[0]}, {a[1]}, {a[2]}, 0x0, {b[0]}, {b[1]}, {b[2]}, 0x0)")
            if len(order) % 2:
                a = order[-1]
                cmds.append(f"gsSP1Triangle({a[0]}, {a[1]}, {a[2]}, 0x0)")
            verts, index, order = [], {}, []
        for t in sorted(tris, key=lambda t: (round(t.p[0][0] / 1500), round(t.p[0][2] / 1500), round(t.p[0][1] / 1500))):
            if t0:
                lim_u, lim_v = 1000 / t0.w, 1000 / t0.h
                shift = []
                for i, lim in ((0, lim_u), (1, lim_v)):
                    lo, hi = min(uv[i] for uv in t.uv), max(uv[i] for uv in t.uv)
                    step = 8 if hi - math.floor(lo / 8) * 8 < lim else 2
                    base = math.floor(lo / step) * step if not (0 <= lo and hi < 8 and m["fit"]) else 0
                    if m["clamp"] or m["fit"]:
                        base = 0
                    elif hi - base >= lim:
                        raise ValueError(f"{t.part.name}: texture {m['tex']} repeats {hi - lo:.0f} times across one triangle; "
                                         f"raise tile or lower max_edge")
                    shift.append(base)
            corner = []
            for p, uv, n, c in zip(t.p, t.uv, t.nrm, t.rgb):
                st = (round((uv[0] - shift[0]) * t0.w * 32), round((uv[1] - shift[1]) * t0.h * 32)) if t0 else (0, 0)
                if lit or m["envmap"]:
                    cn = tuple(int(round(x * 127)) & 0xFF for x in n)
                else:
                    cn = tuple(int(round(x * 255)) for x in c)
                corner.append(f"{{{{{{ {p[0]:.7g}, {p[1]:.7g}, {p[2]:.7g} }}, 0, {{ {st[0]}, {st[1]} }}, {{ {cn[0]}, {cn[1]}, {cn[2]}, 255 }}}}}},")
            if len(set(corner)) < 3:
                continue
            if len(verts) + sum(c not in index for c in corner) > 60:
                flush()
            for c in corner:
                if c not in index:
                    index[c] = len(verts)
                    verts.append(c)
            order.append(tuple(index[c] for c in corner))
            self.stats["tris"] += 1
        flush()
        return cmds

    def display_lists(self, group, tris, lit, fog, static=True):
        """-> {(room, layer): [geo layout lines]}"""
        self.group_fog = fog
        prefix, nodes = f"{self.level.name}_{group.name}", defaultdict(list)
        by = defaultdict(lambda: defaultdict(list))
        for t in tris:
            by[(t.part.room, self.level.materials[t.mat]["layer"])][t.mat].append(t)
        for (room, layer) in sorted(by, key=lambda k: (k[0], LAYER_ORDER.index(k[1]))):
            base = f"{prefix}{f'_room_{room}' if room else ''}_{layer}"
            cmds = []
            for mat, ts in by[(room, layer)].items():
                m = self.level.materials[mat]
                begin, end = self.material(m, lit, layer)
                draw = self.batches(ts, lit, m, f"{base}_{mat}")
                if m["scroll"] and m["tex"]:
                    t = self.level.textures[m["tex"]]
                    self.dl(f"{base}_{mat}_begin", begin)
                    self.dl(f"{base}_{mat}_draw", draw + end)
                    per_frame = [m["scroll"][0] * t.w / 30, -m["scroll"][1] * t.h / 30]
                    nodes[(room, layer)].append(f"GEO_ASM({len(self.scrolls)}, {self.level.name}_geo_scroll),")
                    self.scrolls.append(f"{{ {base}_{mat}_begin, {base}_{mat}_draw, {t.w}, {t.h}, {per_frame[0]:.5f}f, "
                                        f"{per_frame[1]:.5f}f, {LAYERS[layer][0]}, {m['step'] * t.w:.3f}f }},")
                else:
                    cmds += begin + draw + end
            if cmds:
                self.dl(base, cmds, static)
                nodes[(room, layer)].insert(0, f"GEO_DISPLAY_LIST({LAYERS[layer][0]}, {base}),")
        return nodes

    def dl(self, name, cmds, static=True):
        self.out.append(f"{'static ' if static else ''}const Gfx {name}[] = {{\n" + "\n".join(f"    {c}," for c in cmds) + "\n    gsSPEndDisplayList(),\n};\n")

    def ceiling_shift(self, group):
        """{corner: (dx, dz)} that pulls the outline of all ceilings inwards. Where a floor and the ceiling under it end at the same
        line, rounding leaves spots with a ceiling and no floor, and Mario bumps into thin air when he jumps off there."""
        faces, count, shift = [], defaultdict(int), defaultdict(lambda: [0.0, 0.0])
        for part in group.parts:
            if part.col:
                for f in part.mesh.faces:
                    pts = [tuple(int(round(c)) for c in p) for p in f.pts]
                    if len(set(pts)) > 2 and polygon_normal(pts)[1] < -0.01:
                        faces.append(pts)
                        for a, b in zip(pts, pts[1:] + pts[:1]):
                            count[frozenset((a, b))] += 1
        for pts in faces:
            area = sum(a[0] * b[2] - b[0] * a[2] for a, b in zip(pts, pts[1:] + pts[:1]))
            for a, b in zip(pts, pts[1:] + pts[:1]):
                dx, dz = b[0] - a[0], b[2] - a[2]
                l = math.hypot(dx, dz)
                if count[frozenset((a, b))] == 1 and l > 0:
                    k = math.copysign(self.level.ceiling_inset / l, area)
                    for p in (a, b):
                        shift[p][0] -= dz * k
                        shift[p][1] += dx * k
        lim = self.level.ceiling_inset
        return {p: tuple(max(-lim, min(lim, v)) for v in d) for p, d in shift.items()}

    def collision(self, group, limit=None):
        """Welded integer collision. -> (symbol or None, room bytes)"""
        level, name = self.level, f"{self.level.name}_{group.name}_collision"
        tris, index, verts, dropped, kept = [], {}, [], 0, []
        inset = self.ceiling_shift(group) if level.ceiling_inset else {}
        for part in group.parts:
            if not part.col:
                continue
            for f in part.mesh.faces:
                m = level.materials.get(f.mat)
                if m and not m["collide"] and part.surface is None and part.vis:
                    continue
                surface = part.surface or (m["surface"] if m else "SURFACE_DEFAULT")
                force = m["force"] if m else None
                pts = [tuple(int(round(c)) for c in p) for p in f.pts]
                pts = [p for i, p in enumerate(pts) if p != pts[i - 1]]
                if len(pts) < 3:
                    continue
                n0, exact = polygon_normal(pts), polygon_normal(f.pts)
                if inset and n0[1] < -0.01:
                    pts = [(int(round(p[0] + inset[p][0])), p[1], int(round(p[2] + inset[p][1]))) if p in inset else p for p in pts]
                for idx in polygon_triangles(pts, n0):
                    tri = [pts[i] for i in idx]
                    if length(cross(sub(tri[1], tri[0]), sub(tri[2], tri[0]))) < 1:
                        dropped += 1
                        continue
                    orders = []
                    for t in upright(tri, exact):
                        # The game takes the first floor it finds and sorts them by the height of their first corner alone: start
                        # with the highest one (the lowest of a ceiling), or a ramp standing on the ground is found after the ground.
                        k = max(range(3), key=lambda i: t[i][1] * (1 if n0[1] >= 0 else -1))
                        orders.append(t[k:] + t[:k])
                    if m and m["two_sided"] and part.vis and abs(n0[1]) < 0.99:
                        orders += [t[::-1] for t in orders]
                    kept += [(list(o), surface, force, part.room) for o in orders]
        hidden = settle_order([k[0] for k in kept])
        if hidden:
            print(f"  {group.name}: {hidden} places where a sloping floor runs through another one and may win over it")
        for o, surface, force, room in kept:
            ids = []
            for p in o:
                if p not in index:
                    index[p] = len(verts)
                    verts.append(p)
                ids.append(index[p])
            n, first, low, high = norm(polygon_normal(o)), o[0][1], min(p[1] for p in o), max(p[1] for p in o)
            key = (0, -first, -low) if n[1] > 0.005 else (1, first, high) if n[1] < -0.005 else (2, surface, force or 0)
            tris.append((key, (surface, force), ids, room))
        for p in verts:
            if max(abs(c) for c in p) > 32767:
                raise ValueError(f"{group.name}: collision point {p} is out of range")
        # Floors that start at the same height are found in the order they are loaded: put the flat ones before the steep ones.
        tris.sort(key=lambda t: t[0])
        by = [(k, [t[2:] for t in run]) for k, run in groupby(tris, key=lambda t: t[1])]
        if not by and not group.water_boxes:
            return None, []
        if limit and len(verts) > limit:
            raise ValueError(f"{group.name}: {len(verts)} collision vertices, at most {limit} for an object")
        if len(verts) > 32767:
            raise ValueError(f"{group.name}: too many collision vertices")
        o = [f"const Collision {name}[] = {{", "    COL_INIT(),", f"    COL_VERTEX_INIT({len(verts)}),"]
        for i in range(0, len(verts), 6):
            o.append("    " + " ".join(f"COL_VERTEX({x}, {y}, {z})," for x, y, z in verts[i:i + 6]))
        rooms = []
        for (surface, force), ts in by:
            o.append(f"    COL_TRI_INIT({surface}, {len(ts)}),")
            if surface in FORCE_SURFACES:
                row = [f"COL_TRI_SPECIAL({a}, {b}, {c}, {force or 0})," for (a, b, c), _ in ts]
            else:
                row = [f"COL_TRI({a}, {b}, {c})," for (a, b, c), _ in ts]
            o += ["    " + " ".join(row[i:i + 8]) for i in range(0, len(row), 8)]
            rooms += [r for _, r in ts]
        o.append("    COL_TRI_STOP(),")
        if group.water_boxes:
            o.append(f"    COL_WATER_BOX_INIT({len(group.water_boxes)}),")
            o += [f"    COL_WATER_BOX({', '.join(str(int(round(v))) for v in w)})," for w in group.water_boxes]
        o += ["    COL_END(),", "};\n"]
        self.out.append("\n".join(o))
        self.stats["col"] += len(rooms)
        return name, rooms


def floor_tree(level, area):
    pts, polys = [], []
    for part in area.parts:
        if not part.col or part.surface == "SURFACE_DEATH_PLANE":
            continue
        for f in part.mesh.faces:
            m = level.materials.get(f.mat)
            if m and part.vis and (not m["collide"] or m["surface"] == "SURFACE_DEATH_PLANE"):
                continue
            n = polygon_normal(f.pts)
            if n[1] > 0.01:
                for idx in polygon_triangles(f.pts, n):
                    polys.append((len(pts), len(pts) + 1, len(pts) + 2))
                    pts += [f.pts[i] for i in idx]
    return BVHTree.FromPolygons(pts, polys) if polys else None


def check_objects(level, area):
    """Prints objects that are over nothing or inside the ground, and counts coins and stars."""
    tree, coins, reds, problems = floor_tree(level, area), 0, 0, []
    for o in area.objects:
        coins += COINS.get(o["behavior"], 0) if o["acts"] == "ALL_ACTS" else 0
        reds += o["behavior"] == "bhvRedCoin"
        if tree is None:
            continue
        x, y, z = o["pos"]
        hit = tree.ray_cast(Vector((x, y + 60, z)), Vector((0, -1, 0)), 20000)
        tag = f"{o['behavior']} at {o['pos']}" + (f" ({o['note']})" if o["note"] else "")
        if hit[0] is None:
            problems.append(f"  nothing below {tag}")
        elif hit[0].y > y + 8:
            problems.append(f"  {hit[0].y - y:.0f} units inside the ground: {tag}")
    return coins, reds, problems


def geo_area(level, area, nodes, rooms_used):
    pre = f"{level.name}_area_{area.index}"
    if area.background[0] == "sky":
        bg = area.background[1]
        if bg in level.skyboxes:
            bg = f"BACKGROUND_{level.name.upper()}" + ("" if len(level.skyboxes) == 1 else f"_{bg.upper()}")
        back = f"GEO_BACKGROUND({bg}, geo_skybox_main),"
    else:
        r, g, b = (int(round(c * 31)) for c in area.background[1])
        back = f"GEO_BACKGROUND_COLOR(0x{r << 11 | g << 6 | b << 1 | 1:04X}),"
    p, f = [int(round(c)) for c in area.cam_pos], [int(round(c)) for c in area.cam_focus]
    lines, inner, order = [], [], lambda ns: [l for layer in LAYER_ORDER for l in ns.get(layer, [])]
    if rooms_used:
        for r in range(1, max(rooms_used) + 1):
            seen = {r} | set(area.room_views.get(r, ()))
            lines.append(f"static const GeoLayout {pre}_room_{r}_geo[] = {{\n    GEO_NODE_START(),\n    GEO_OPEN_NODE(),")
            for layer in LAYER_ORDER:
                for s in sorted(seen):
                    lines += [f"        {l}" for l in nodes.get((s, layer), [])]
            for s in sorted(seen):
                lines += [f"        {l}" for l in area.room_nodes.get(s, [])]
            lines += ["    GEO_CLOSE_NODE(),", "    GEO_RETURN(),", "};\n"]
        inner += [f"GEO_SWITCH_CASE({max(rooms_used)}, geo_switch_area),", "GEO_OPEN_NODE(),"]
        inner += [f"    GEO_BRANCH(1, {pre}_room_{r}_geo)," for r in range(1, max(rooms_used) + 1)]
        inner += ["GEO_CLOSE_NODE(),"]
    inner += [l for layer in LAYER_ORDER for l in nodes.get((0, layer), [])]
    inner += list(area.extra_nodes) + ["GEO_RENDER_OBJ(),", f"GEO_ASM({area.envfx_mode}, geo_envfx_main),"]
    body = "\n".join("                    " + l for l in inner)
    lines.append(f"""const GeoLayout {pre}_geo[] = {{
    GEO_NODE_SCREEN_AREA(10, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2),
    GEO_OPEN_NODE(),
        GEO_ZBUFFER(0),
        GEO_OPEN_NODE(),
            GEO_NODE_ORTHO(100),
            GEO_OPEN_NODE(),
                {back}
            GEO_CLOSE_NODE(),
        GEO_CLOSE_NODE(),
        GEO_ZBUFFER(1),
        GEO_OPEN_NODE(),
            GEO_CAMERA_FRUSTUM_WITH_FUNC({area.fov}, {area.near}, {area.far}, geo_camera_fov),
            GEO_OPEN_NODE(),
                GEO_CAMERA({area.cam_mode}, {p[0]}, {p[1]}, {p[2]}, {f[0]}, {f[1]}, {f[2]}, geo_camera_main),
                GEO_OPEN_NODE(),
{body}
                GEO_CLOSE_NODE(),
            GEO_CLOSE_NODE(),
        GEO_CLOSE_NODE(),
        GEO_ZBUFFER(0),
        GEO_OPEN_NODE(),
            GEO_ASM(0, geo_cannon_circle_base),
        GEO_CLOSE_NODE(),
    GEO_CLOSE_NODE(),
    GEO_END(),
}};
""")
    return "\n".join(lines)


def geo_model(level, model, nodes):
    pre, body = f"{level.name}_{model.name}", []
    draw = [l for layer in LAYER_ORDER for l in nodes.get((0, layer), [])]
    if model.billboard:
        draw = ["GEO_BILLBOARD(),", "GEO_OPEN_NODE(),"] + ["    " + l for l in draw] + ["GEO_CLOSE_NODE(),"]
    if model.scale != 1:
        draw = [f"GEO_SCALE(0x00, {int(model.scale * 65536)}),", "GEO_OPEN_NODE(),"] + ["    " + l for l in draw] + ["GEO_CLOSE_NODE(),"]
    if model.shadow:
        draw = ["GEO_SHADOW({}, {}, {}),".format(*model.shadow), "GEO_OPEN_NODE(),"] + ["    " + l for l in draw] + ["GEO_CLOSE_NODE(),"]
    pts = [p for part in model.parts for f in part.mesh.faces for p in f.pts]
    cull = model.cull or int(max(length(p) for p in pts) * model.scale + 100)
    body = [f"GEO_CULLING_RADIUS({min(cull, 32000)}),", "GEO_OPEN_NODE(),"] + ["    " + l for l in draw] + ["GEO_CLOSE_NODE(),", "GEO_END(),"]
    return f"const GeoLayout {pre}_geo[] = {{\n" + "\n".join("    " + l for l in body) + "\n};\n"


def skybox_c(name, img):
    """8x8 tiles of 64x64 pixels (RGBA32) with one shared row/column; the last two columns repeat the first ones."""
    import texgen
    size = 8 * 63
    img = texgen.resize(img, size, size)
    v = np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8)
    v = np.dstack([v, np.full((size, size), 255, np.uint8)])
    o = ['#include "types.h"\n']
    for r in range(8):
        for c in range(8):
            ys, xs = np.minimum(np.arange(64) + r * 63, size - 1), (np.arange(64) + c * 63) % size
            o.append(f"static const u64 {name}_{r}_{c}[] = {{\n{words(v[np.ix_(ys, xs)].tobytes())}\n}};")
    o.append(f"u8 *{name}[80] = {{")
    for r in range(8):
        o.append("    " + " ".join(f"(u8 *) {name}_{r}_{c % 8}," for c in range(10)))
    return "\n".join(o) + "\n};\n"


# -- Blender scene ------------------------------------------------------------------------------------------------
def blender_scene(level, baked, path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mats = {}
    for name, m in level.materials.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out, emit = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
        col = nt.nodes.new("ShaderNodeVertexColor")
        col.layer_name = "Col"
        if m["tex"]:
            t = level.textures[m["tex"]]
            img = bpy.data.images.get(m["tex"]) or bpy.data.images.new(m["tex"], t.w, t.h, alpha=True)
            img.pixels.foreach_set(np.flipud(t.pixels).astype(np.float32).ravel())
            img.pack()
            tex, mul = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeMixRGB")
            tex.image, tex.interpolation = img, "Linear"
            mul.blend_type, mul.inputs[0].default_value = "MULTIPLY", 1
            nt.links.new(tex.outputs[0], mul.inputs[1])
            nt.links.new(col.outputs[0], mul.inputs[2])
            nt.links.new(mul.outputs[0], emit.inputs[0])
        else:
            nt.links.new(col.outputs[0], emit.inputs[0])
        nt.links.new(emit.outputs[0], out.inputs[0])
        for k in ("surface", "layer"):
            mat[k] = m[k]
        mats[name] = mat
    for group, tris in baked:
        coll = bpy.data.collections.new(group.name)
        scene.collection.children.link(coll)
        parts = defaultdict(list)
        for t in tris:
            parts[t.part.name].append(t)
        for pname, ts in parts.items():
            me = bpy.data.meshes.new(pname)
            me.from_pydata([to_blender(p) for t in ts for p in t.p], [], [(i * 3, i * 3 + 1, i * 3 + 2) for i in range(len(ts))])
            names = list(dict.fromkeys(t.mat for t in ts))
            for n in names:
                me.materials.append(mats[n])
            me.polygons.foreach_set("material_index", [names.index(t.mat) for t in ts])
            uv = me.uv_layers.new(name="UVMap")
            uv.data.foreach_set("uv", [c for t in ts for u in t.uv for c in (u[0], 1 - u[1])])
            col = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
            col.data.foreach_set("color_srgb", [c for t in ts for v in t.rgb for c in (*v, 1.0)])
            ob = bpy.data.objects.new(pname, me)
            coll.objects.link(ob)
        for o in getattr(group, "objects", []):
            e = bpy.data.objects.new(o["behavior"], None)
            e.empty_display_type, e.empty_display_size = "ARROWS", 1.0
            e.location, e.rotation_euler = to_blender(o["pos"]), (0, 0, math.radians(o["yaw"]))
            for k in ("model", "param", "acts"):
                e[k] = str(o[k])
            coll.objects.link(e)
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)


# -- everything ---------------------------------------------------------------------------------------------------
def export(level, blend=True):
    start, w, baked = time.time(), Writer(level), []
    w.lights = {}
    decl, tail, report = [], [], []
    groups = [level.areas[i] for i in sorted(level.areas)] + list(level.models.values())
    for g in groups:
        before = dict(w.stats)
        lit = isinstance(g, Model) and g.lit
        tris = subdivide(triangles(level, g), level.max_edge if isinstance(g, Area) else 1e9)
        smooth_normals(tris)
        bake(level, g, tris)
        baked.append((g, tris))
        nodes = w.display_lists(g, tris, lit, isinstance(g, Area) and g.fog)
        area = isinstance(g, Area)
        col, rooms = w.collision(g, None if area else 1000)
        pre = f"{level.name}_{g.name}"
        if area:
            used = {p.room for p in g.parts if p.room}
            if used:
                w.out.append(f"const s8 {pre}_rooms[] = {{\n" + "\n".join("    " + " ".join(f"{r}," for r in rooms[i:i + 40]) for i in range(0, len(rooms), 40)) + "\n};\n")
            tail.append(geo_area(level, g, nodes, used))
            rows = [f"    OBJECT_WITH_ACTS({o['model']}, {o['pos'][0]}, {o['pos'][1]}, {o['pos'][2]}, {o['pitch']}, {o['yaw']}, {o['roll']}, "
                    f"{o['param']}, {o['behavior']}, {'ALL_ACTS' if o['acts'] == 'ALL_ACTS' else '(' + o['acts'] + ')'})," for o in g.objects]
            tail.append(f"static const LevelScript {pre}_objects[] = {{\n" + "\n".join(rows) + "\n    RETURN(),\n};\n")
            coins, reds, problems = check_objects(level, g)
            report.append(f"{g.name}: {w.stats['tris'] - before.get('tris', 0)} triangles, {w.stats['col'] - before.get('col', 0)} collision, "
                          f"{len(g.objects)} objects, {coins} coins counted (formations and most enemies not included), {reds} red coins")
            report += problems
            decl.append(f"extern const GeoLayout {pre}_geo[];")
        else:
            tail.append(geo_model(level, g, nodes))
            report.append(f"model {g.name}: {w.stats['tris'] - before.get('tris', 0)} triangles, {w.stats['col'] - before.get('col', 0)} collision")
            decl.append(f"extern const GeoLayout {pre}_geo[];")
            if col:
                decl.append(f"extern const Collision {pre}_collision[];")
    head = [f"// Generated by expansion/levels/{level.source}/build.py. Don't edit: change that file and run it again.\n"]
    for name in w.used_tex:
        t, sym = level.textures[name], f"{level.name}_tex_{name}"
        if t.path:
            head.append(f'static const ALIGN_ASSET(2) char {sym}[] = "__OTR__{t.path}";')
        else:
            head.append(f"static const u64 {sym}[] = {{ // {t.w}x{t.h} {t.fmt}\n{words(t.data())}\n}};")
    for (tint, shade), sym in w.lights.items():
        d = [int(min(255, c * 255)) for c in tint]
        a = d if not shade else [int(min(255, c * 255 * k * 1.05)) for c, k in zip(tint, level.ambient)]
        head.append(f"static const Lights1 {sym} = gdSPDefLights1({a[0]}, {a[1]}, {a[2]}, {d[0]}, {d[1]}, {d[2]}, 0x28, 0x28, 0x28);")
    scroll = ""
    if w.scrolls:
        scroll = (f"static const struct ScrollingMaterial {level.name}_scrolls[] = {{\n    " + "\n    ".join(w.scrolls) +
                  f"\n}};\n\nstatic Gfx *{level.name}_geo_scroll(s32 callContext, struct GraphNode *node, UNUSED Mat4 mtx) {{\n"
                  f"    return geo_scroll_material(callContext, node, {level.name}_scrolls);\n}}\n")
    folder = REPO / "levels" / level.folder
    folder.mkdir(parents=True, exist_ok=True)
    text = "\n".join(head) + "\n\n" + "\n".join(w.out) + "\n" + scroll + "\n" + "\n".join(level.raw_c) + "\n" + "\n".join(tail)
    (folder / f"{level.name}_assets.inc.c").write_text(text)
    (folder / f"{level.name}_assets.h").write_text(
        f"// Generated by expansion/levels/{level.source}/build.py\n#pragma once\n#include \"types.h\"\n#include \"surface_terrains.h\"\n\n" + "\n".join(decl) + "\n")
    for name, img in level.skyboxes.items():
        sym = f"{level.name}_skybox" + ("" if len(level.skyboxes) == 1 else f"_{name}")
        (folder / f"{sym}.c").write_text(f"// Generated by expansion/levels/{level.source}/build.py\n" + skybox_c(sym, img))
    if blend:
        blender_scene(level, baked, REPO / "expansion" / "levels" / level.source / f"{level.name}.blend")
    print("\n".join(report))
    print(f"EXPORT OK: levels/{level.folder}/{level.name}_assets.inc.c ({len(text) // 1024} KB) in {time.time() - start:.1f} s")
