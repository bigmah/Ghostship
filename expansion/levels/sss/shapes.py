"""Shapes of Sweet, Sweet Summit: everything that is baked, piped or dripped. Angles are degrees like Mario's yaw:
0 = +z (south, towards the start), 90 = +x (east)."""
import math
import random

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from sm64kit import *  # noqa: F401,F403
from mesh import dot, norm, polygon_normal, length

rad = math.radians


def pol(cx, cz, r, th, y=0.0):
    return (cx + r * math.sin(rad(th)), y, cz + r * math.cos(rad(th)))


def facing(pts, direction, **kw):
    """One polygon, turned so that it looks along direction."""
    pts = list(pts)
    if dot(polygon_normal(pts), direction) < 0:
        pts.reverse()
        if kw.get("uv"):
            kw["uv"] = list(reversed(kw["uv"]))
    return Mesh().face(*pts, **kw)


def arc_steps(t0, t1, step=7.5):
    n = max(1, round(abs(t1 - t0) / step))
    return [t0 + (t1 - t0) * i / n for i in range(n + 1)]


def arc_wall(cx, cz, r, t0, t1, bands, step=7.5, inward=False):
    """Upright curved wall. bands: [(y0, y1, mat) or (y0, y1, mat, bulge)] from bottom to top."""
    prof, mats = [], []
    for b in bands:
        y0, y1, m, bulge = (*b, 0)[:4]
        if not prof:
            prof.append((r, y0))
        if bulge:
            prof += [(r + bulge, (y0 + y1) / 2), (r, y1)]
            mats += [m] * 2
        else:
            prof.append((r, y1))
            mats.append(m)
    m = lathe(prof, max(1, round(abs(t1 - t0) / step)), mats, cx, cz, True, t1 - t0, t0)
    return m.flip() if inward else m


def radial_wall(cx, cz, th, r0, r1, bands, side, cols=2):
    """Flat wall along a radius: the cut face of a cake. side: +1 looks towards larger angles."""
    d = (side * math.cos(rad(th)), 0, -side * math.sin(rad(th)))
    out = Mesh()
    for b in bands:
        y0, y1, m = b[:3]
        for i in range(cols):
            a, c = r0 + (r1 - r0) * i / cols, r0 + (r1 - r0) * (i + 1) / cols
            out += facing([pol(cx, cz, a, th, y0), pol(cx, cz, c, th, y0), pol(cx, cz, c, th, y1), pol(cx, cz, a, th, y1)], d, mat=m,
                          uv=[(a, y0), (c, y0), (c, y1), (a, y1)])
    return out


def ring_floor(cx, cz, radii, y, t0, t1, mat, step=7.5, smooth=False):
    """Flat piece of ring facing up, split at the given radii."""
    ts, out = arc_steps(t0, t1, step), Mesh()
    for a, b in zip(ts, ts[1:]):
        for r0, r1 in zip(radii, radii[1:]):
            pts = [pol(cx, cz, r1, a, y), pol(cx, cz, r1, b, y)] + ([pol(cx, cz, r0, b, y)] if r0 > 0 else []) + [pol(cx, cz, r0, a, y)]
            out.face(*pts, mat=mat, smooth=smooth)
    return out


def arc_ramp(cx, cz, r0, r1, stations, ybot, top, side_bands, step=7.5, start=True, end=True, inner=False, crown=0):
    """Solid ramp round a centre. stations: [(angle, y)]; side_bands: [(depth below the top, mat)] from the top down."""
    pts = []
    for (ta, ya), (tb, yb) in zip(stations, stations[1:]):
        ts = arc_steps(ta, tb, step)
        pts += [(t, ya + (yb - ya) * (t - ta) / (tb - ta)) for t in (ts if not pts else ts[1:])]
    out, rm, run = Mesh(), (r0 + r1) / 2, 0.0
    for (ta, ya), (tb, yb) in zip(pts, pts[1:]):
        l = rad(tb - ta) * rm
        out.face(pol(cx, cz, r1, ta, ya), pol(cx, cz, r1, tb, yb), pol(cx, cz, r0, tb, yb), pol(cx, cz, r0, ta, ya), mat=top,
                 uv=[(run, 0), (run + l, 0), (run + l, r1 - r0), (run, r1 - r0)])
        for r, on, s in ((r1, True, 1), (r0, inner, -1)):
            if not on:
                continue
            for k, (dep, m) in enumerate(side_bands):
                nxt = side_bands[k + 1][0] if k + 1 < len(side_bands) else 1e9
                bot = ybot if not callable(ybot) else None
                a0, a1 = ya - dep, max(ybot, ya - nxt)
                b0, b1 = yb - dep, max(ybot, yb - nxt)
                a0, b0 = max(a0, ybot), max(b0, ybot)
                if a0 - a1 < 1 and b0 - b1 < 1:
                    continue
                d = pol(0, 0, s, (ta + tb) / 2)
                lo = [pol(cx, cz, r, ta, a1), pol(cx, cz, r, tb, b1)]
                hi = [pol(cx, cz, r, tb, b0), pol(cx, cz, r, ta, a0)]
                uv = [(run, a1 - ya), (run + l, b1 - yb), (run + l, b0 - yb), (run, a0 - ya)]
                q = [p for p in zip(lo + hi, uv)]
                if a0 - a1 < 1:
                    q.pop(0)
                elif b0 - b1 < 1:
                    q.pop(1)
                out += facing([p for p, _ in q], d, mat=m, uv=[u for _, u in q])
        run += l
    for on, (t, y), s in ((start, pts[0], -1), (end, pts[-1], 1)):
        if on and y - ybot > 1:
            out += facing([pol(cx, cz, r0, t, ybot), pol(cx, cz, r1, t, ybot), pol(cx, cz, r1, t, y), pol(cx, cz, r0, t, y)],
                          (s * math.cos(rad(t)), 0, -s * math.sin(rad(t))), mat=side_bands[-1][1])
    return out


DRIP_U = (0.0, 0.2, 0.4, 0.62, 0.82)
DRIP_L = (0.0, 0.62, 1.0, 0.96, 0.55)


def drips(path, y, mat, pitch=600, short=90, long=(180, 420), thick=42, seed=0, closed=False, flat=False, lite=False):
    """Icing running over an edge, as real geometry. path: [(x, z, nx, nz)] along the edge with the outward direction
    as third and fourth value. y: height of the edge, or a function of the path fraction. lite: half the triangles, for small ones."""
    rng = random.Random(seed)
    dist = [0.0]
    for a, b in zip(path, path[1:]):
        dist.append(dist[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = dist[-1]
    n = max(1, round(total / pitch))
    p = total / n
    cols = []
    for i in range(n):
        L = rng.uniform(*long)
        jit = rng.uniform(-.06, .06)
        for u, k in zip(DRIP_U, DRIP_L):
            cols.append(((i + min(.97, max(0, u + (jit if u else 0)))) * p, short + (L - short) * k))
    cols.append((total, cols[0][1] if closed else short))

    def at(s):
        s = min(max(s, 0), total)
        k = 0
        while k < len(dist) - 2 and dist[k + 1] < s:
            k += 1
        t = (s - dist[k]) / max(1e-6, dist[k + 1] - dist[k])
        a, b = path[k], path[k + 1]
        nx, nz = a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t
        l = math.hypot(nx, nz)
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, nx / l, nz / l

    out, prev = Mesh(), None
    for s, L in cols:
        x, z, nx, nz = at(s)
        yy = y(s / total) if callable(y) else y
        prof = [(-14 if flat else 0, 0, 0.0), (thick * .72, -7, .10), (thick, -42, .26), (thick * .86, -(L - 26), .84), (0, -L, 1.0)]
        if L < 90:
            prof[2], prof[3] = (thick, -L * .4, .26), (thick * .86, -L * .75, .84)
        if lite:
            prof = [(-8, 0, .06), (thick, -min(40, L * .4), .26), (4, -L, .985)]
        prof[-1] = (*prof[-1][:2], .985)
        cur = [((x + nx * o, yy + d, z + nz * o), (s, v)) for o, d, v in prof]
        if prev:
            for k in range(len(prof) - 1):
                q = [prev[k], prev[k + 1], cur[k + 1], cur[k]]
                mid = ((prev[k][0][0] + cur[k][0][0]) / 2 - x + nx * 60, 0, 0)
                pts = [v[0] for v in q]
                uv = [(v[1][0], 1 - v[1][1]) for v in q]
                want = (nx, .6 if k < 1 else 0, nz)
                out += facing(pts, want, mat=mat, uv=uv, smooth=True)
        prev = cur
    return out


def arc_path(cx, cz, r, t0, t1, step=3.75):
    return [(cx + r * math.sin(rad(t)), cz + r * math.cos(rad(t)), math.sin(rad(t)), math.cos(rad(t))) for t in arc_steps(t0, t1, step)]


def line_path(a, b, n):
    return [(a[0], a[1], n[0], n[1]), (b[0], b[1], n[0], n[1])]


def shell_border(cx, cz, r, y, t0, t1, mat, size=70, step=7.5):
    """Piped cream along the foot of a tier: texture repeats once per shell (material tile (size*1.6, 1))."""
    ts = arc_steps(t0, t1, step)
    total = rad(t1 - t0) * r
    k = max(1, round(total / (size * 1.6))) * size * 1.6 / total
    prof = [(r + size, y - 2, 0.0), (r + size * .92, y + size * .55, .4), (r + size * .3, y + size, .8), (r - size * .4, y + size * .95, 1)]
    out = Mesh()
    for a, b in zip(ts, ts[1:]):
        ua, ub = rad(a - t0) * r * k, rad(b - t0) * r * k
        for (r0, y0, v0), (r1, y1, v1) in zip(prof, prof[1:]):
            out.face(pol(cx, cz, r0, a, y0), pol(cx, cz, r0, b, y0), pol(cx, cz, r1, b, y1), pol(cx, cz, r1, a, y1), mat=mat, smooth=True,
                     uv=[(ua, v0), (ub, v0), (ub, v1), (ua, v1)])
    return out


def berry(x, y, z, s, yaw=0, tilt=0):
    """Strawberry standing on its leaves, tip up. s: radius."""
    m = lathe([(.74, 0), (1.0, .42), (.82, 1.05), (.40, 1.56), (0, 1.72)], 7, "strawberry").scale(s)
    leaf = Mesh()
    for i in range(5):
        a = 72 * i
        leaf += Mesh().face(pol(0, 0, .35, a - 34, .10), pol(0, 0, 1.28, a, -.0), pol(0, 0, .35, a + 34, .10), mat="leaf")
    return (m + leaf.scale(s)).rot_x(tilt).rot_y(yaw).move(x, y, z)


def cherry(x, y, z, s, stem=True, yaw=0):
    m = lathe([(.55, .1), (1.0, .72), (.88, 1.30), (.42, 1.62), (0, 1.5)], 9, "cherry").scale(s)
    if stem:
        m += tube([(0, 1.5 * s, 0), (.12 * s, 2.2 * s, 0), (.55 * s, 2.9 * s, .1 * s)], .07 * s, 4, "stem")
    return m.rot_y(yaw).move(x, y, z)


def dollop(x, y, z, r, h, mat="cream", n=10, yaw=0):
    """Piped rosette: ribbed, ending in a tip."""
    out = Mesh()
    prof = [(1.0, 0), (1.02, .2), (.78, .5), (.45, .78), (0, 1.0)]
    for i in range(n * 2):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            q = []
            for rr, yy, k in ((r0, y0, i), (r0, y0, i + 1), (r1, y1, i + 1), (r1, y1, i)):
                rib = 1.0 if k % 2 == 0 else .80
                p = pol(0, 0, rr * r * rib, 180 * k / n + yy * 50, yy * h)
                if not q or length((p[0] - q[-1][0], p[1] - q[-1][1], p[2] - q[-1][2])) > .5:
                    q.append(p)
            if len(q) > 2:
                out.face(*q, mat=mat, smooth=True)
    return out.rot_y(yaw).move(x, y, z)


def gumdrop(x, y, z, r, mat, n=7):
    return lathe([(1, -.15), (.97, .35), (.70, .88), (0, 1.12)], n, mat).scale(r).move(x, y, z)


def lollipop(x, y, z, h, R, mat, rim, yaw=0, thick=46):
    """Disc centre at y + h - R*0.9; the pole object ends at y + h."""
    c = h - R * .82
    m = cylinder(0, -40, 0, 24, c + 40, 6, "stick", top=False, bottom=False)
    for s in (1, -1):
        pts = [(R * math.sin(TAU * i / 14), c + R * math.cos(TAU * i / 14), s * thick / 2) for i in range(14)]
        uv = [(.5 + .5 * math.sin(TAU * i / 14), .5 + .5 * math.cos(TAU * i / 14)) for i in range(14)]
        m += facing(pts, (0, 0, s), mat=mat, uv=uv)
    edge = lathe([(R, -thick / 2), (R, thick / 2)], 14, rim).rot_x(90).move(0, c, 0)
    return (m + edge).rot_y(yaw).move(x, y, z)


def candy_cane(x, y, z, h, yaw=0, r=38, hook=125, mat="cane"):
    path = [(0, -40, 0), (0, h * .5, 0), (0, h, 0)] + [(hook - hook * math.cos(rad(a)), h + hook * math.sin(rad(a)), 0) for a in (45, 90, 135, 180)] + \
           [(2 * hook, h - 70, 0)]
    return tube(path, r, 6, mat).rot_y(yaw).move(x, y, z)


def offset_path(path, w):
    """Left and right edges of a flat strip along 3D points; w may be a list."""
    L, R = [], []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        dx, dz = b[0] - a[0], b[2] - a[2]
        l = math.hypot(dx, dz)
        ww = w[i] if isinstance(w, (list, tuple)) else w
        L.append((p[0] + dz / l * ww, p[2] - dx / l * ww))
        R.append((p[0] - dz / l * ww, p[2] + dx / l * ww))
    return L, R


def ribbon(points, w, per=4):
    """Outline (x, z) of a path through (x, z) points; round ends."""
    path = spline([(x, 0, z) for x, z in points], per)
    L, R = offset_path(path, w / 2)
    return L + R[::-1]


def blob(cx, cz, r, n=16, amp=.12, seed=0, rz=None):
    rng = random.Random(seed)
    ph = [rng.random() * TAU for _ in range(3)]
    out = []
    for i in range(n):
        a = TAU * i / n
        k = 1 + amp * (.6 * math.sin(2 * a + ph[0]) + .5 * math.sin(3 * a + ph[1]) + .35 * math.sin(5 * a + ph[2]))
        out.append((cx + r * k * math.sin(a), cz + (rz or r) * k * math.cos(a)))
    return out


def inside(poly, x, z):
    c = False
    for (xa, za), (xb, zb) in zip(poly, poly[1:] + poly[:1]):
        if (za > z) != (zb > z) and x < (xb - xa) * (z - za) / (zb - za) + xa:
            c = not c
    return c


def seg_dist(x, z, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / max(1e-9, dx * dx + dz * dz)))
    return math.hypot(x - a[0] - dx * t, z - a[1] - dz * t)


def resample(poly, step, closed=True):
    out = []
    pts = poly + poly[:1] if closed else poly
    for a, b in zip(pts, pts[1:]):
        n = max(1, math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return out if closed else out + [poly[-1]]


def flat_map(outline, regions, classify, spacing=500, step=430, clear=170, seed=1, keep=()):
    """Triangulates the inside of outline with crisp borders of all regions (constrained Delaunay).
    classify(x, z) -> material name, "" (hole) or None (hole that gets banks). -> triangles [(points, mat)], bank edges [(a, b)]"""
    pts, edges, segs = [], [], []
    for poly, st in [(outline, 0)] + [(r, step) for r in regions]:
        poly = resample(poly, st) if st else list(poly)
        k = len(pts)
        pts += poly
        edges += [(k + i, k + (i + 1) % len(poly)) for i in range(len(poly))]
        segs += list(zip(poly, poly[1:] + poly[:1]))
    rng = random.Random(seed)
    xs, zs = [p[0] for p in outline], [p[1] for p in outline]
    z, row = min(zs), 0
    while z < max(zs):
        x = min(xs) + (spacing / 2 if row % 2 else 0)
        while x < max(xs):
            q = (x + rng.uniform(-.13, .13) * spacing, z + rng.uniform(-.13, .13) * spacing)
            if inside(outline, *q) and classify(*q) and all(seg_dist(*q, a, b) > clear for a, b in segs):
                pts.append(q)
            x += spacing
        z += spacing * .866
        row += 1
    v, _, faces, *_ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 0, 2.0)
    v = [(round(p.x), round(p.y)) for p in v]
    tris, banks, owner = [], [], {}
    for f in faces:
        for i in range(1, len(f) - 1):
            t = [v[f[0]], v[f[i]], v[f[i + 1]]]
            if len(set(t)) < 3:
                continue
            c = (sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3)
            m = classify(*c) if inside(outline, *c) else ""
            if (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) > 0:
                t.reverse()  # counter-clockwise seen from above
            for a, b in zip(t, t[1:] + t[:1]):
                owner[(a, b)] = m
            if m:
                tris.append((t, m))
    for (a, b), m in owner.items():
        if m and owner.get((b, a), "x") is None:
            banks.append((a, b))
    return tris, banks


def chain(edges):
    """Joins (a, b) pairs into lines of points."""
    nxt = dict(edges)
    starts = [a for a in nxt if a not in set(nxt.values())]
    out, seen = [], set()
    for s in starts + list(nxt):
        if s in seen:
            continue
        line = [s]
        seen.add(s)
        while line[-1] in nxt and nxt[line[-1]] != s:
            q = nxt[line[-1]]
            if q in seen:
                break
            line.append(q)
            seen.add(q)
        if nxt.get(line[-1]) == s:
            line.append(s)
        out.append(line)
    return [l for l in out if len(l) > 1]
