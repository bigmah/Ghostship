"""The valley floor of Windmill Hollow: one height function, cut along drawn lines.

A Land is described with closed outlines. `region` changes the height inside an outline (where two regions meet at different
heights a wall is built), `paint` only changes the material. The whole valley is then triangulated at once, with every outline
as an edge, so paths, banks and walls are crisp and nothing overlaps or cracks.
"""
import math
from collections import defaultdict

import numpy as np
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector

from mesh import Mesh, norm, cross, dot, polygon_normal


def inside(poly, x, z):
    """Even-odd test; x and z may be arrays."""
    p = np.asarray(poly, float)
    x, z = np.asarray(x, float), np.asarray(z, float)
    res = np.zeros(np.broadcast(x, z).shape, bool)
    j = len(p) - 1
    for i in range(len(p)):
        (xi, zi), (xj, zj) = p[i], p[j]
        if zi != zj:
            res ^= ((zi > z) != (zj > z)) & (x < (xj - xi) * (z - zi) / (zj - zi) + xi)
        j = i
    return res


class Path:
    """A smooth curve through (x, z) or (x, z, y) points with distances, for roads and the river."""

    def __init__(self, pts, step=150, closed=False):
        pts = [tuple(p) + ((0,) if len(p) == 2 else ()) for p in pts]
        out, n = [], len(pts)
        for i in range(n if closed else n - 1):
            q = [pts[(i + k) % n] if closed else pts[max(0, min(n - 1, i + k))] for k in (-1, 0, 1, 2)]
            m = max(1, round(math.dist(q[1][:2], q[2][:2]) / step))
            for s in range(m):
                t = s / m
                out.append([.5 * (2 * q[1][c] + (q[2][c] - q[0][c]) * t + (2 * q[0][c] - 5 * q[1][c] + 4 * q[2][c] - q[3][c]) * t * t
                                  + (3 * q[1][c] - q[0][c] - 3 * q[2][c] + q[3][c]) * t ** 3) for c in range(3)])
        if not closed:
            out.append(list(pts[-1]))
        a = np.array(out, float)
        self.closed, self.p, self.y = closed, a[:, :2], a[:, 2]
        d = np.diff(self.p, axis=0, append=self.p[:1] if closed else self.p[-1:])
        self.len = np.hypot(d[:, 0], d[:, 1])
        self.s = np.concatenate([[0], np.cumsum(self.len)[:-1]])
        t = np.gradient(self.p, axis=0) if not closed else np.roll(self.p, -1, 0) - np.roll(self.p, 1, 0)
        t /= np.maximum(1e-6, np.hypot(t[:, 0], t[:, 1]))[:, None]
        self.right = np.stack([-t[:, 1], t[:, 0]], 1)  # to the right when looking along the path from above (x east, z south)

    def near(self, x, z):
        """-> (distance, y, length along the path, signed offset: right is positive)"""
        a, b = (self.p, np.roll(self.p, -1, 0)) if self.closed else (self.p[:-1], self.p[1:])
        ya, yb = (self.y, np.roll(self.y, -1)) if self.closed else (self.y[:-1], self.y[1:])
        d = b - a
        t = np.clip(((x - a[:, 0]) * d[:, 0] + (z - a[:, 1]) * d[:, 1]) / np.maximum(1e-6, (d ** 2).sum(1)), 0, 1)
        q = a + d * t[:, None]
        r = np.hypot(q[:, 0] - x, q[:, 1] - z)
        i = int(r.argmin())
        side = d[i, 0] * (z - a[i, 1]) - d[i, 1] * (x - a[i, 0])
        return float(r[i]), float(ya[i] + (yb[i] - ya[i]) * t[i]), float(self.s[i] + math.sqrt((d[i] ** 2).sum()) * t[i]), float(math.copysign(r[i], side))

    def strip(self, w, w2=None):
        """Outline of a band w wide."""
        w2 = w if w2 is None else w2
        k = np.linspace(w, w2, len(self.p))[:, None] / 2
        return [tuple(p) for p in self.p + self.right * k] + [tuple(p) for p in (self.p - self.right * k)[::-1]]


def contour(f, x0, z0, x1, z1, step=70, tol=14, longest=330):
    """Outlines of f(x, z) = 0 by marching squares, simplified. -> list of (points, closed)"""
    nx, nz = int((x1 - x0) / step) + 1, int((z1 - z0) / step) + 1
    xs, zs = x0 + step * np.arange(nx + 1), z0 + step * np.arange(nz + 1)
    v = np.array([[f(x, z) for x in xs] for z in zs])
    v[v == 0] = 1e-6
    links = defaultdict(list)
    def cut(j0, i0, j1, i1):
        a, b = v[j0, i0], v[j1, i1]
        t = a / (a - b)
        return (round(float(xs[i0] + (xs[i1] - xs[i0]) * t), 2), round(float(zs[j0] + (zs[j1] - zs[j0]) * t), 2))
    for j in range(nz):
        for i in range(nx):
            c = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            pts = [cut(*c[k], *c[(k + 1) % 4]) for k in range(4) if (v[c[k]] > 0) != (v[c[(k + 1) % 4]] > 0)]
            for k in range(0, len(pts) - 1, 2):
                if pts[k] != pts[k + 1]:
                    links[pts[k]].append(pts[k + 1])
                    links[pts[k + 1]].append(pts[k])
    out, seen = [], set()
    starts = [p for p in links if len(links[p]) == 1] + list(links)
    for s in starts:
        if s in seen:
            continue
        line, p, prev = [s], s, None
        seen.add(s)
        while True:
            q = next((n for n in links[p] if n not in seen), None)
            if q is None:
                break
            seen.add(q)
            line.append(q)
            p = q
        closed = len(line) > 3 and s in links[p]
        out.append((resample(line, closed, tol, longest), closed))
    return out


def resample(line, closed, tol, longest):
    def dp(a, b):
        if b <= a + 1:
            return []
        p, q = line[a], line[b % len(line)]
        l = math.dist(p, q) or 1
        best, k = 0, None
        for i in range(a + 1, b):
            r = line[i]
            d = abs((q[0] - p[0]) * (p[1] - r[1]) - (p[0] - r[0]) * (q[1] - p[1])) / l if l > 1 else math.dist(p, r)
            if d > best:
                best, k = d, i
        if best > tol or (l > longest and k is None):
            return dp(a, k) + [k] + dp(k, b)
        if l > longest:
            k = (a + b) // 2
            return dp(a, k) + [k] + dp(k, b)
        return []
    n = len(line)
    idx = [0] + (dp(0, n // 2) + [n // 2] + dp(n // 2, n) if closed else dp(0, n - 1) + [n - 1])
    return [line[i] for i in idx]


def densify(poly, longest=330, closed=True):
    out = []
    n = len(poly)
    for i in range(n if closed else n - 1):
        a, b = poly[i], poly[(i + 1) % n]
        m = max(1, math.ceil(math.dist(a, b) / longest))
        out += [(a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m) for k in range(m)]
    return out if closed else out + [tuple(poly[-1])]


class Region:
    def __init__(self, name, poly, height, mat=None, wall="cliff", fringe=True, uv=None):
        self.name, self.poly, self.height, self.mat, self.wall, self.fringe, self.uv = name, poly, height, mat, wall, fringe, uv


class Land:
    def __init__(self, bounds, height, mat="meadow", spacing=520, seed=1):
        self.bounds, self.spacing = bounds, spacing
        self.base = Region("base", None, height, mat)
        self.regions, self.paints, self.lines = [], [], []
        self.rng = np.random.default_rng(seed)
        self.tris = []
        self.holes = []

    def region(self, name, poly, height, mat=None, wall="cliff", fringe=True, longest=330):
        """height: number or f(x, z). mat None keeps the paint below. wall: material of the wall down to lower neighbours."""
        h = height if callable(height) else (lambda x, z, y=height: y)
        self.regions.append(Region(name, densify(poly, longest), h, mat, wall, fringe))
        return self

    def paint(self, poly, mat, uv=None, longest=330, over=()):
        """mat: name, or None to restore the region's own. over: names of the regions it applies to (all if empty)."""
        self.paints.append((densify(poly, longest), mat, uv, set(over)))
        return self

    def line(self, pts, closed=False):
        """An extra edge, for creases such as a river bank."""
        self.lines.append((pts, closed))
        return self

    def spot(self, x, z):
        """Name of the region at a point, and its height."""
        for r in reversed(self.regions):
            if inside(r.poly, x, z):
                return r.name, r.height(x, z)
        return "base", self.base.height(x, z)

    def y(self, x, z):
        return self.spot(x, z)[1]

    def build(self):
        x0, z0, x1, z1 = self.bounds
        pts, edges, index = [], [], {}
        def add(p):
            p = (int(round(min(max(p[0], x0), x1))), int(round(min(max(p[1], z0), z1))))
            if p not in index:
                index[p] = len(pts)
                pts.append(p)
            return index[p]
        def chain(line, closed):
            ids = [add(p) for p in line]
            for a, b in zip(ids, ids[1:] + (ids[:1] if closed else [])):
                if a != b:
                    edges.append((a, b))
        chain(densify([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 900), True)
        for r in self.regions:
            chain(r.poly, True)
        for poly, *_ in self.paints:
            chain(poly, True)
        for l, c in self.lines:
            chain(l, c)
        # loose points between the lines
        E = np.array([(*pts[a], *pts[b]) for a, b in edges], float)
        s, j = self.spacing, 0
        z = z0 + s * .4
        while z < z1:
            x = x0 + s * (.3 if j % 2 else .8)
            while x < x1:
                px, pz = x + (self.rng.random() - .5) * s * .35, z + (self.rng.random() - .5) * s * .35
                dx, dz = E[:, 2] - E[:, 0], E[:, 3] - E[:, 1]
                t = np.clip(((px - E[:, 0]) * dx + (pz - E[:, 1]) * dz) / np.maximum(1, dx * dx + dz * dz), 0, 1)
                if np.hypot(E[:, 0] + dx * t - px, E[:, 1] + dz * t - pz).min() > s * .42:
                    add((px, pz))
                x += s
            z += s * .87
            j += 1
        v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 0, 9.0, False)
        v = np.round(np.array([tuple(p) for p in v])).astype(int)
        weld, remap = {}, []
        for p in map(tuple, v):
            remap.append(weld.setdefault(p, len(weld)))
        P = np.array(list(weld), int)
        T = []
        for a, b, c in f:
            a, b, c = remap[a], remap[b], remap[c]
            area = int((P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[c][0] - P[a][0]) * (P[b][1] - P[a][1]))
            if len({a, b, c}) == 3 and area:
                T.append((a, b, c) if area < 0 else (a, c, b))  # counter-clockwise seen from above
        T = np.array(T)
        C = P[T].mean(1)
        reg = np.zeros(len(T), int)
        for i, r in enumerate(self.regions):
            reg[inside(r.poly, C[:, 0], C[:, 1])] = i + 1
        paint, crossing = np.full(len(T), -1), np.zeros(len(T), bool)  # crossing: more than one path
        names = ["base"] + [r.name for r in self.regions]
        for i, (poly, mat, uv, over) in enumerate(self.paints):
            hit = inside(poly, C[:, 0], C[:, 1])
            if over:
                hit &= np.isin(reg, [k for k, n in enumerate(names) if n in over])
            if uv:
                cross_ = hit & (paint >= 0) & np.isin(paint, [k for k, q in enumerate(self.paints) if q[2]])
                paint[hit] = i
                crossing |= cross_
            else:
                paint[hit] = i
        regs = [self.base] + self.regions
        # heights per corner; nearly equal heights of neighbouring regions are made the same
        H = {}
        at = defaultdict(set)
        for t, r in zip(T, reg):
            for k in t:
                at[k].add(int(r))
        for k, rs in at.items():
            groups = []
            for r in sorted(rs, reverse=True):
                y = int(round(regs[r].height(float(P[k][0]), float(P[k][1]))))
                for g in groups:
                    if abs(g[0] - y) <= 7:
                        y = g[0]
                        break
                else:
                    groups.append((y,))
                H[(k, r)] = y
        self.P, self.T, self.reg, self.paint_id, self.H, self.regs, self.names, self.crossing = P, T, reg, paint, H, regs, names, crossing
        return self

    def floors(self, skip=(), crossing="dirt"):
        """crossing: material where two paths with their own UVs meet."""
        out = Mesh()
        for t, r, p, x in zip(self.T, self.reg, self.paint_id, self.crossing):
            if self.names[r] in skip:
                continue
            pts = [(int(self.P[k][0]), self.H[(k, r)], int(self.P[k][1])) for k in t]
            mat, uv = self.regs[r].mat, None
            if p >= 0 and self.paints[p][1] is not None:
                mat = self.paints[p][1]
                if x:
                    mat = crossing
                elif self.paints[p][2]:
                    uv = self.paints[p][2](pts)
            mat = mat or self.base.mat
            if callable(mat):
                mat = mat(sum(q[0] for q in pts) / 3, sum(q[1] for q in pts) / 3, sum(q[2] for q in pts) / 3, polygon_normal(pts))
            out.face(*pts, mat=mat, uv=uv, smooth=True)
        return out

    def walls(self, fringe_mat="fringe", fringe_h=95, min_fringe=110, cap=None):
        """-> (walls, fringe). u runs along the wall without breaks, v is the height."""
        edge = defaultdict(list)
        for i, (t, r) in enumerate(zip(self.T, self.reg)):
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                edge[(min(a, b), max(a, b))].append((i, int(r)))
        pairs = defaultdict(dict)
        for (a, b), ts in edge.items():
            if len(ts) != 2 or ts[0][1] == ts[1][1]:
                continue
            (t1, r1), (t2, r2) = ts
            h = lambda k, r: self.H[(k, r)]
            if h(a, r1) == h(a, r2) and h(b, r1) == h(b, r2):
                continue
            pairs[(min(r1, r2), max(r1, r2))][(a, b)] = (t1, r1, t2, r2)
        walls, fringe = Mesh(), Mesh()
        for (ra, rb), es in pairs.items():
            nxt = defaultdict(list)
            for a, b in es:
                nxt[a].append(b)
                nxt[b].append(a)
            left = set(es)
            starts = [k for k in nxt if len(nxt[k]) == 1] + list(nxt)
            for s in starts:
                k, run = s, 0.0
                while True:
                    n = next((q for q in nxt[k] if (min(k, q), max(k, q)) in left), None)
                    if n is None:
                        break
                    e = (min(k, n), max(k, n))
                    left.discard(e)
                    l = math.dist(self.P[k], self.P[n])
                    self._wall(walls, fringe, k, n, run, l, es[e], fringe_mat, fringe_h, min_fringe)
                    run += l
                    k = n
        return walls, fringe

    def _wall(self, walls, fringe, a, b, run, l, info, fringe_mat, fringe_h, min_fringe):
        t1, r1, t2, r2 = info
        ha, hb = (self.H[(a, r1)], self.H[(a, r2)]), (self.H[(b, r1)], self.H[(b, r2)])
        up1 = (ha[0] + hb[0]) >= (ha[1] + hb[1])
        hi, lo, tlo = (r1, r2, t2) if up1 else (r2, r1, t1)
        region = self.regs[hi]
        if region.wall is None:
            return
        A, B = self.P[a], self.P[b]
        c = self.P[self.T[tlo]].mean(0)
        u0, u1 = run, run + l
        if (B[0] - A[0]) * (c[1] - A[1]) - (B[1] - A[1]) * (c[0] - A[0]) < 0:  # the low side has to be in front
            A, B, a, b, u0, u1 = B, A, b, a, -u1 + 2 * run + l, -u0 + 2 * run + l
            u0, u1 = run + l, run
        ya, yb, Ya, Yb = self.H[(a, lo)], self.H[(b, lo)], self.H[(a, hi)], self.H[(b, hi)]
        pts = [(A[0], ya, A[1]), (B[0], yb, B[1]), (B[0], Yb, B[1]), (A[0], Ya, A[1])]
        uv = [(u0, ya), (u1, yb), (u1, Yb), (u0, Ya)]
        if Ya < ya or Yb < yb:  # the surfaces cross along this edge
            t = (ya - Ya) / ((ya - Ya) + (Yb - yb)) if Ya < ya else (Ya - ya) / ((Ya - ya) + (yb - Yb))
            x = tuple(A[i] + (B[i] - A[i]) * t for i in (0, 1))
            m, um = (x[0], ya + (yb - ya) * t, x[1]), (u0 + (u1 - u0) * t, ya + (yb - ya) * t)
            if Ya < ya:
                pts, uv = [m, pts[1], pts[2]], [um, uv[1], uv[2]]
                back = [(A[0], ya, A[1]), m, (A[0], Ya, A[1])], [(u0, ya), um, (u0, Ya)]
            else:
                pts, uv = [pts[0], m, pts[3]], [uv[0], um, uv[3]]
                back = [m, (B[0], yb, B[1]), (B[0], Yb, B[1])], [um, (u1, yb), (u1, Yb)]
            walls.face(*reversed(back[0]), mat=region.wall, uv=back[1][::-1], smooth=True)
        else:
            keep = [i for i in range(4) if not ((i == 3 and Ya == ya) or (i == 2 and Yb == yb))]
            pts, uv = [pts[i] for i in keep], [uv[i] for i in keep]
        if len(pts) >= 3:
            walls.face(*pts, mat=region.wall, uv=uv, smooth=True)
        if region.fringe and fringe_mat and Ya - ya > min_fringe and Yb - yb > min_fringe:
            n = norm((-(B[1] - A[1]), 0, B[0] - A[0]))
            o = 7
            f = [(A[0] + n[0] * o, Ya - fringe_h, A[1] + n[2] * o), (B[0] + n[0] * o, Yb - fringe_h, B[1] + n[2] * o),
                 (B[0] + n[0] * o, Yb + 3, B[1] + n[2] * o), (A[0] + n[0] * o, Ya + 3, A[1] + n[2] * o)]
            fringe.face(*f, mat=fringe_mat, uv=[(u0, 8), (u1, 8), (u1, 90), (u0, 90)], smooth=True)


# -- painted shadows ----------------------------------------------------------------------------------------------
class Shadows:
    """Crisp evening shadows: outlines are projected along the sunlight onto the ground's own triangles, so the pieces lie exactly in them."""

    def __init__(self, sun):
        self.s = norm(sun)
        self.u = norm(cross((0, 1, 0), self.s))
        self.v = cross(self.s, self.u)
        self.casters = []

    def to2(self, p):
        return dot(p, self.u), dot(p, self.v), dot(p, self.s)

    def hull(self, mesh, mat="shadow", grow=0):
        """Shadow of a solid shape: the outline of all its points (so use one call per convex part)."""
        q = [self.to2(p) for f in mesh.faces for p in f.pts]
        pts = sorted({(round(a, 1), round(b, 1)) for a, b, _ in q})
        def half(seq):
            h = []
            for p in seq:
                while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                    h.pop()
                h.append(p)
            return h[:-1]
        self.casters.append((half(pts) + half(pts[::-1]), max(t for *_, t in q), min(t for *_, t in q), mat, None))
        return self

    def picture(self, x, y, z, w, h, mat):
        """Shadow of an upright picture that faces the sun (a tree)."""
        cu, cv, t = self.to2((x, y, z))
        k = math.hypot(self.v[0], self.v[2]) and self.v[1]  # height as seen from the sun
        poly = [(cu - w / 2, cv), (cu + w / 2, cv), (cu + w / 2, cv + h * k), (cu - w / 2, cv + h * k)]
        self.casters.append((poly, t + h, t - 40, mat, (cu - w / 2, cv, w, h * k)))
        return self

    def cast(self, ground, max_len=4200, skip=()):
        out = Mesh()
        tris = [f for f in ground.faces if f.mat not in skip and dot(polygon_normal(f.pts), self.s) > 0.05]
        proj = [[self.to2(p) for p in f.pts] for f in tris]
        lo = np.array([[min(q[i] for q in t) for i in range(3)] for t in proj])
        hi = np.array([[max(q[i] for q in t) for i in range(3)] for t in proj])
        for poly, top, bottom, mat, box in self.casters:
            x0, x1 = min(p[0] for p in poly), max(p[0] for p in poly)
            y0, y1 = min(p[1] for p in poly), max(p[1] for p in poly)
            hit = np.where((lo[:, 0] < x1) & (hi[:, 0] > x0) & (lo[:, 1] < y1) & (hi[:, 1] > y0) & (lo[:, 2] < bottom + 30) & (hi[:, 2] > bottom - max_len))[0]
            for i in hit:
                p = [q[:2] for q in proj[i]]
                if (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0]) < 0:
                    p.reverse()
                for a, b in zip(poly, poly[1:] + poly[:1]):
                    r = []
                    side = lambda q: (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
                    for c, d in zip(p, p[1:] + p[:1]):
                        sc, sd = side(c), side(d)
                        if sc >= 0:
                            r.append(c)
                        if (sc > 0 > sd) or (sc < 0 < sd):
                            t = sc / (sc - sd)
                            r.append((c[0] + (d[0] - c[0]) * t, c[1] + (d[1] - c[1]) * t))
                    p = r
                    if len(p) < 3:
                        break
                if len(p) < 3 or abs(sum(p[k][0] * p[(k + 1) % len(p)][1] - p[(k + 1) % len(p)][0] * p[k][1] for k in range(len(p)))) < 1400:
                    continue
                n = polygon_normal(tris[i].pts)
                o, ns = tris[i].pts[0], dot(n, self.s)
                pts = []
                for q in p:
                    base = tuple(self.u[k] * q[0] + self.v[k] * q[1] for k in range(3))
                    t = dot(n, tuple(o[k] - base[k] for k in range(3))) / ns
                    pts.append(tuple(base[k] + self.s[k] * t for k in range(3)))
                if dot(polygon_normal(pts), n) < 0:
                    pts.reverse()
                    p.reverse()
                uv = [((q[0] - box[0]) / box[2], (q[1] - box[1]) / box[3]) for q in p] if box else None
                out.face(*pts, mat=mat, uv=uv, smooth=True)
        return out
