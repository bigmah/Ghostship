"""Mesh building in game space: SM64 units, y up, +z towards the viewer. No Blender needed here.

A Mesh is a bag of polygons. Every function returns a Mesh, meshes add up with `+`, and transforms chain:

    tower = cylinder(0, 0, 0, 300, 900, mat="stone") + cone(0, 900, 0, 360, 400, mat="roof")
    level.add("tower", tower.rot_y(20).move(1200, 0, -800))

Faces are counter-clockwise seen from outside. UVs are measured in units, so a material's `tile` decides how many
units one repeat of its texture covers; a face without UVs is projected along its own plane when it's exported.
"""
import math

TAU = math.tau


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _mul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def length(a):
    return math.sqrt(dot(a, a))


def norm(a):
    l = length(a)
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-9 else (0.0, 1.0, 0.0)


def lerp(a, b, t):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * t for x, y in zip(a, b))
    return a + (b - a) * t


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))) if a != b else float(x >= b)
    return t * t * (3 - 2 * t)


def polygon_normal(pts):
    n = (0.0, 0.0, 0.0)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n = (n[0] + (a[1] - b[1]) * (a[2] + b[2]), n[1] + (a[2] - b[2]) * (a[0] + b[0]),
             n[2] + (a[0] - b[0]) * (a[1] + b[1]))
    return norm(n)


class Face:
    __slots__ = ("pts", "mat", "uv", "col", "smooth")

    def __init__(self, pts, mat=None, uv=None, col=None, smooth=False):
        self.pts = [tuple(float(c) for c in p) for p in pts]
        self.mat = mat
        self.uv = [tuple(t) for t in uv] if uv else None
        self.col = col  # None, one (r, g, b) in 0..1, or one per corner
        self.smooth = smooth

    def copy(self):
        return Face(self.pts, self.mat, self.uv, self.col, self.smooth)


class Mesh:
    def __init__(self, faces=None):
        self.faces = faces or []

    def __add__(self, other):
        return Mesh(self.faces + other.faces)

    def __iadd__(self, other):
        self.faces += other.faces
        return self

    def __radd__(self, other):
        return self if other == 0 else NotImplemented

    def copy(self):
        return Mesh([f.copy() for f in self.faces])

    def face(self, *pts, mat=None, uv=None, col=None, smooth=False):
        """Adds one polygon, counter-clockwise from the front."""
        self.faces.append(Face(pts, mat, uv, col, smooth))
        return self

    def warp(self, fn):
        """Moves every point: fn((x, y, z)) -> (x, y, z)."""
        out = self.copy()
        for f in out.faces:
            f.pts = [tuple(fn(p)) for p in f.pts]
        return out

    def move(self, dx=0, dy=0, dz=0):
        return self.warp(lambda p: (p[0] + dx, p[1] + dy, p[2] + dz))

    def scale(self, sx, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        out = self.warp(lambda p: (p[0] * sx, p[1] * sy, p[2] * sz))
        return out.flip() if sx * sy * sz < 0 else out

    def rot_y(self, deg, cx=0, cz=0):
        """Same sense as an object's yaw: 90 turns +z towards +x."""
        s, c = math.sin(math.radians(deg)), math.cos(math.radians(deg))
        return self.warp(lambda p: (cx + (p[0] - cx) * c + (p[2] - cz) * s, p[1], cz - (p[0] - cx) * s + (p[2] - cz) * c))

    def rot_x(self, deg, cy=0, cz=0):
        s, c = math.sin(math.radians(deg)), math.cos(math.radians(deg))
        return self.warp(lambda p: (p[0], cy + (p[1] - cy) * c - (p[2] - cz) * s, cz + (p[1] - cy) * s + (p[2] - cz) * c))

    def rot_z(self, deg, cx=0, cy=0):
        s, c = math.sin(math.radians(deg)), math.cos(math.radians(deg))
        return self.warp(lambda p: (cx + (p[0] - cx) * c - (p[1] - cy) * s, cy + (p[0] - cx) * s + (p[1] - cy) * c, p[2]))

    def flip(self):
        """Turns every face around."""
        out = self.copy()
        for f in out.faces:
            f.pts.reverse()
            if f.uv:
                f.uv.reverse()
            if f.col and isinstance(f.col[0], (tuple, list)):
                f.col = list(reversed(f.col))
        return out

    def two_sided(self):
        return self + self.flip()

    def paint(self, mat=None, col=None, smooth=None, where=None):
        """Changes material, colour or smoothing, of all faces or those where(normal, centre) is true.
        col may be a function of the point: col((x, y, z)) -> (r, g, b)."""
        out = self.copy()
        for f in out.faces:
            if where:
                centre = tuple(sum(p[i] for p in f.pts) / len(f.pts) for i in range(3))
                if not where(polygon_normal(f.pts), centre):
                    continue
            if mat is not None:
                f.mat = mat
            if col is not None:
                f.col = [tuple(col(p)) for p in f.pts] if callable(col) else col
            if smooth is not None:
                f.smooth = smooth
        return out

    def remove(self, where):
        """Drops faces where(normal, centre) is true."""
        out = Mesh()
        for f in self.faces:
            centre = tuple(sum(p[i] for p in f.pts) / len(f.pts) for i in range(3))
            if not where(polygon_normal(f.pts), centre):
                out.faces.append(f.copy())
        return out

    def bounds(self):
        pts = [p for f in self.faces for p in f.pts]
        return tuple(min(p[i] for p in pts) for i in range(3)), tuple(max(p[i] for p in pts) for i in range(3))


def _mats(mat, *names):
    """mat is one name for everything or a dict with keys like top/side/bottom."""
    if isinstance(mat, dict):
        fallback = mat.get("side", next(iter(mat.values())))
        return [mat.get(n, fallback) for n in names]
    return [mat] * len(names)


def quad(a, b, c, d, mat=None, uv=None, col=None):
    return Mesh().face(a, b, c, d, mat=mat, uv=uv, col=col)


def box(x0, y0, z0, x1, y1, z1, mat=None, skip=()):
    """Axis-aligned box. mat: name or {top, bottom, side, front(+z), back(-z), left(-x), right(+x)}.
    skip: faces to leave out, by those names."""
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    m = mat if isinstance(mat, dict) else {"side": mat}
    side = m.get("side")
    faces = {
        "top": [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)],
        "bottom": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
        "front": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
        "back": [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)],
        "right": [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)],
        "left": [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
    }
    out = Mesh()
    for name, pts in faces.items():
        if name not in skip:
            out.face(*pts, mat=m.get(name, side))
    return out


def cbox(cx, y0, cz, w, h, d, mat=None, yaw=0, skip=()):
    """Box standing on y0, centred on (cx, cz)."""
    return box(-w / 2, 0, -d / 2, w / 2, h, d / 2, mat, skip).rot_y(yaw).move(cx, y0, cz)


def bevel_box(cx, y0, cz, w, h, d, b, mat=None, yaw=0):
    """Box with chamfered top and vertical edges, for toy blocks, cushions, cakes..."""
    top, side, bottom, edge = _mats(mat, "top", "side", "bottom", "edge")
    if isinstance(mat, dict) and "edge" not in mat:
        edge = side
    x, z = w / 2, d / 2
    ring = [(x - b, z), (-x + b, z), (-x, z - b), (-x, -z + b), (-x + b, -z), (x - b, -z), (x, -z + b), (x, z - b)]
    inner = [(x - b, z - b), (-x + b, z - b), (-x + b, z - b), (-x + b, -z + b), (-x + b, -z + b), (x - b, -z + b),
             (x - b, -z + b), (x - b, z - b)]
    out = Mesh()
    for i in range(8):
        a, c = ring[i], ring[(i + 1) % 8]
        out.face((c[0], 0, c[1]), (a[0], 0, a[1]), (a[0], h - b, a[1]), (c[0], h - b, c[1]), mat=side if i % 2 == 0 else edge)
        p, q = inner[i], inner[(i + 1) % 8]
        pts = [(c[0], h - b, c[1]), (a[0], h - b, a[1]), (p[0], h, p[1])]
        if p != q:
            pts.append((q[0], h, q[1]))
        out.face(*pts, mat=edge)
    out.face((-x + b, h, z - b), (x - b, h, z - b), (x - b, h, -z + b), (-x + b, h, -z + b), mat=top)
    out.face(*[(p[0], 0, p[1]) for p in ring], mat=bottom)
    return out.rot_y(yaw).move(cx, y0, cz)


def _area2(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
               for i in range(len(poly)))


def triangulate(poly):
    """Ear clipping for a simple 2D polygon; returns index triples with the polygon's own winding."""
    idx = list(range(len(poly)))
    sign = 1 if _area2(poly) > 0 else -1
    out = []

    def cr(o, a, b):
        return ((a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])) * sign

    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for k in range(len(idx)):
            i, j, l = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i], poly[j], poly[l]
            if cr(a, b, c) <= 1e-9:
                continue
            if any(cr(a, b, poly[m]) >= -1e-9 and cr(b, c, poly[m]) >= -1e-9 and cr(c, a, poly[m]) >= -1e-9
                   for m in idx if m not in (i, j, l) and poly[m] not in (a, b, c)):
                continue
            out.append((i, j, l))
            idx.pop(k)
            break
        else:
            idx.pop(0)
    out.append(tuple(idx))
    return out


def prism(poly, y0, y1, mat=None, caps=True, bottom=True):
    """Extrudes a polygon of (x, z) points from y0 to y1. y1 may be a function of (x, z) for a sloped top.
    mat: name or {top, side, bottom}. Concave outlines are fine."""
    top, side, bot = _mats(mat, "top", "side", "bottom")
    poly = [tuple(p[:2]) for p in poly]
    if _area2(poly) > 0:  # want clockwise in (x, z), i.e. counter-clockwise seen from above
        poly = poly[::-1]
    ht = y1 if callable(y1) else (lambda x, z: y1)
    lo = y0 if callable(y0) else (lambda x, z: y0)
    out = Mesh()
    n = len(poly)
    run = 0.0
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        ya0, yb0, ya1, yb1 = lo(*a), lo(*b), ht(*a), ht(*b)
        out.face((a[0], ya0, a[1]), (b[0], yb0, b[1]), (b[0], yb1, b[1]), (a[0], ya1, a[1]), mat=side,
                 uv=[(run, ya0), (run + l, yb0), (run + l, yb1), (run, ya1)])
        run += l
    if caps:
        for t in triangulate(poly):
            out.face(*[(poly[i][0], ht(*poly[i]), poly[i][1]) for i in t], mat=top)
            if bottom:
                out.face(*[(poly[i][0], lo(*poly[i]), poly[i][1]) for i in reversed(t)], mat=bot)
    return out


def circle(cx, cz, r, n=16, rz=None, start=0.0):
    """Outline of (x, z) points for prism()."""
    rz = r if rz is None else rz
    return [(cx + r * math.sin(start + TAU * i / n), cz + rz * math.cos(start + TAU * i / n)) for i in range(n)]


def lathe(profile, n=16, mat=None, cx=0, cz=0, smooth=True, arc=360, start=0):
    """Spins a profile of (radius, y) points, listed from bottom to top with the outside facing out.
    mat may be a list with one name per profile segment."""
    out = Mesh()
    full = arc >= 360
    angles = [math.radians(start) + math.radians(arc) * i / n for i in range(n + (0 if full else 1))]
    run = [0.0]
    for (r0, y0), (r1, y1) in zip(profile, profile[1:]):
        run.append(run[-1] + math.hypot(r1 - r0, y1 - y0))
    rmax = max(r for r, _ in profile)
    for i in range(n):
        a0, a1 = angles[i], angles[(i + 1) % len(angles)]
        u0, u1 = rmax * math.radians(arc) * i / n, rmax * math.radians(arc) * (i + 1) / n
        for k, ((r0, y0), (r1, y1)) in enumerate(zip(profile, profile[1:])):
            m = mat[k] if isinstance(mat, (list, tuple)) else mat
            p = lambda r, y, a: (cx + r * math.sin(a), y, cz + r * math.cos(a))
            pts, uv = [], []
            for r, y, a, u, v in ((r0, y0, a0, u0, run[k]), (r0, y0, a1, u1, run[k]), (r1, y1, a1, u1, run[k + 1]),
                                  (r1, y1, a0, u0, run[k + 1])):
                q = p(r, y, a)
                if pts and length(_sub(q, pts[-1])) < 1e-6:
                    continue
                pts.append(q)
                uv.append((u, v))
            if len(pts) > 2 and length(_sub(pts[0], pts[-1])) < 1e-6:
                pts.pop()
                uv.pop()
            if len(pts) > 2:
                out.face(*pts, mat=m, uv=uv, smooth=smooth)
    return out


def cylinder(cx, y0, cz, r, h, n=16, mat=None, r2=None, smooth=True, top=True, bottom=True):
    """Upright cylinder or truncated cone. mat: name or {top, side, bottom}."""
    mt, ms, mb = _mats(mat, "top", "side", "bottom")
    r2 = r if r2 is None else r2
    out = lathe([(r, y0), (r2, y0 + h)], n, ms, cx, cz, smooth)
    if top and r2 > 0:
        out.face(*[(x, y0 + h, z) for x, z in circle(cx, cz, r2, n)], mat=mt)
    if bottom:
        out.face(*[(x, y0, z) for x, z in reversed(circle(cx, cz, r, n))], mat=mb)
    return out


def cone(cx, y0, cz, r, h, n=16, mat=None, smooth=True, bottom=True):
    return cylinder(cx, y0, cz, r, h, n, mat, 0, smooth, False, bottom)


def disc(cx, y, cz, r, n=16, mat=None):
    return Mesh().face(*[(x, y, z) for x, z in circle(cx, cz, r, n)], mat=mat)


def ring(cx, y, cz, r0, r1, n=24, mat=None, arc=360, start=0):
    """Flat ring facing up."""
    return lathe([(r1, y), (r0, y)], n, mat, cx, cz, False, arc, start)


def sphere(cx, cy, cz, r, n=14, rings=8, mat=None, ry=None, smooth=True, lo=-90, hi=90):
    """Sphere or ellipsoid; lo/hi cut it by latitude in degrees (lo=0 is a dome)."""
    ry = r if ry is None else ry
    prof = []
    for i in range(rings + 1):
        a = math.radians(lo + (hi - lo) * i / rings)
        prof.append((max(0.0, r * math.cos(a)) if abs(math.cos(a)) > 1e-6 else 0.0, cy + ry * math.sin(a)))
    return lathe(prof, n, mat, cx, cz, smooth)


def dome(cx, y0, cz, r, h, n=16, rings=5, mat=None, bottom=False):
    out = sphere(cx, y0, cz, r, n, rings, mat, h, lo=0)
    if bottom:
        out.face(*[(x, y0, z) for x, z in reversed(circle(cx, cz, r, n))], mat=mat)
    return out


def torus(cx, cy, cz, r, tube, n=20, m=8, mat=None):
    """Lying flat (axis = y); rotate it for a hoop."""
    prof = [(r + tube * math.cos(TAU * i / m), cy + tube * math.sin(TAU * i / m)) for i in range(m + 1)]
    return lathe(prof, n, mat, cx, cz)


def _frames(path, closed, up=(0, 1, 0)):
    n = len(path)
    out = []
    for i in range(n):
        a = path[i - 1] if (i > 0 or closed) else path[i]
        b = path[(i + 1) % n] if (i < n - 1 or closed) else path[i]
        t = norm(_sub(b, a))
        ref = up if abs(dot(t, up)) < 0.98 else (0, 0, 1)
        right = norm(cross(t, ref))
        out.append((t, right, cross(right, t)))
    return out


def sweep(profile, path, mat=None, closed=False, smooth=False, caps=False, banks=None, scales=None):
    """Drags an outline along a 3D path. profile: (right, up) points, clockwise seen along the path so the outside
    faces out; an open profile listed from left to right faces up. banks: roll in degrees per path point. scales: size per path point.
    mat may be a list with one name per profile segment."""
    frames = _frames(path, closed)
    rings_, dist = [], [0.0]
    for i, p in enumerate(path):
        t, right, up = frames[i]
        b = math.radians(banks[i]) if banks else 0.0
        s = scales[i] if scales else 1.0
        r2 = _add(_mul(right, math.cos(b)), _mul(up, math.sin(b)))
        u2 = _sub(_mul(up, math.cos(b)), _mul(right, math.sin(b)))
        rings_.append([_add(p, _add(_mul(r2, x * s), _mul(u2, y * s))) for x, y in profile])
        if i:
            dist.append(dist[-1] + length(_sub(p, path[i - 1])))
    run = [0.0]
    for a, b in zip(profile, profile[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    out = Mesh()
    n = len(path)
    if closed:
        dist.append(dist[-1] + length(_sub(path[0], path[-1])))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(len(profile) - 1):
            m = mat[k] if isinstance(mat, (list, tuple)) else mat
            out.face(rings_[i][k], rings_[i][k + 1], rings_[j][k + 1], rings_[j][k], mat=m, smooth=smooth,
                     uv=[(run[k], dist[i]), (run[k + 1], dist[i]), (run[k + 1], dist[i + 1]), (run[k], dist[i + 1])])
    if caps and not closed:
        m = mat[0] if isinstance(mat, (list, tuple)) else mat
        out.face(*reversed(rings_[0][:-1]), mat=m).face(*rings_[-1][:-1], mat=m)
    return out


def tube(path, r, n=8, mat=None, closed=False, caps=True, scales=None):
    """Round pipe or rope along a path."""
    prof = [(r * math.cos(-TAU * i / n), r * math.sin(-TAU * i / n)) for i in range(n + 1)]
    return sweep(prof, path, mat, closed, True, caps, scales=scales)


def road(path, width, mat=None, thick=60, walls=0, wall_thick=40, closed=False, banks=None):
    """Solid strip to walk or slide on, with optional side walls. path is the centre of the surface.
    width may be one number or one per point. mat: name or {top, side, bottom, wall}."""
    top, side, bot, wall = _mats(mat, "top", "side", "bottom", "wall")
    if isinstance(mat, dict) and "wall" not in mat:
        wall = side
    w = width if isinstance(width, (list, tuple)) else [width] * len(path)
    h = 0.5
    if walls:
        t = wall_thick / w[0]
        prof = [(-h, -thick), (-h, walls), (-h + t, walls), (-h + t, 0), (h - t, 0), (h - t, walls), (h, walls),
                (h, -thick), (-h, -thick)]
        mats = [wall, wall, wall, top, wall, wall, wall, bot]
    else:
        prof = [(-h, -thick), (-h, 0), (h, 0), (h, -thick), (-h, -thick)]
        mats = [side, top, side, bot]
    frames = _frames(path, closed)
    dist = [0.0]
    for a, b in zip(path, path[1:]):
        dist.append(dist[-1] + length(_sub(a, b)))
    if closed:
        dist.append(dist[-1] + length(_sub(path[0], path[-1])))
    rings_ = []
    for i, p in enumerate(path):
        tan = frames[i][0]
        flat = norm((tan[0], 0, tan[2])) if math.hypot(tan[0], tan[2]) > 1e-6 else (0, 0, 1)
        right = norm(cross(flat, (0, 1, 0)))
        b = math.radians(banks[i]) if banks else 0.0
        r2 = (right[0] * math.cos(b), math.sin(b), right[2] * math.cos(b))
        rings_.append([(p[0] + r2[0] * x * w[i], p[1] + r2[1] * x * w[i] + y, p[2] + r2[2] * x * w[i]) for x, y in prof])
    out = Mesh()
    n = len(path)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(len(prof) - 1):
            pts = [rings_[i][k], rings_[j][k], rings_[j][k + 1], rings_[i][k + 1]]
            acr0 = 0.0
            acr1 = length(_sub(rings_[i][k + 1], rings_[i][k]))
            out.face(*reversed(pts), mat=mats[k],
                     uv=[(acr1, dist[i]), (acr1, dist[i + 1]), (acr0, dist[i + 1]), (acr0, dist[i])])
    if not closed:
        out.face(*[rings_[0][k] for k in range(len(prof) - 1)][::-1], mat=side)
        out.face(*[rings_[-1][k] for k in range(len(prof) - 1)], mat=side)
        if walls:  # the end outline is concave: use separate pieces
            out.faces = out.faces[:-2]
            for r, rev in ((rings_[0], True), (rings_[-1], False)):
                for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 3, 4, 7)):
                    pts = [r[k] for k in q]
                    out.face(*(pts[::-1] if rev else pts), mat=side)
    return out


def stairs(cx, y0, cz, width, steps, rise, run, mat=None, yaw=0):
    """Climbs towards +z from (cx, cz) before yaw. mat: name or {top, side}."""
    out = Mesh()
    for i in range(steps):
        out += box(-width / 2, 0, i * run, width / 2, (i + 1) * rise, (i + 1) * run, mat, skip=("bottom",))
    return out.rot_y(yaw).move(cx, y0, cz)


def ramp(cx, y0, cz, width, length_, height, mat=None, yaw=0):
    """Wedge climbing towards +z from (cx, cz) before yaw."""
    top, side, bot = _mats(mat, "top", "side", "bottom")
    w = width / 2
    out = Mesh()
    out.face((-w, 0, 0), (-w, height, length_), (w, height, length_), (w, 0, 0), mat=top)
    out.face((w, 0, length_), (w, height, length_), (-w, height, length_), (-w, 0, length_), mat=side)
    out.face((w, 0, 0), (w, height, length_), (w, 0, length_), mat=side)
    out.face((-w, 0, length_), (-w, height, length_), (-w, 0, 0), mat=side)
    out.face((-w, 0, length_), (-w, 0, 0), (w, 0, 0), (w, 0, length_), mat=bot)
    return out.rot_y(yaw).move(cx, y0, cz)


def arch(width, height, depth, open_w, open_h, mat=None, n=8, square=False):
    """Wall with a round-topped (or square) opening at floor level, centred on x=0, z=0, standing on y=0.
    mat: name or {side, inner, top}."""
    side, inner, top = _mats(mat, "side", "inner", "top")
    r = open_w / 2
    pts = [(-r, 0), (-r, open_h - (0 if square else r))]
    if square:
        pts += [(r, open_h), (r, 0)]
    else:
        pts += [(-r * math.cos(math.pi * i / n), open_h - r + r * math.sin(math.pi * i / n)) for i in range(1, n)]
        pts += [(r, open_h - r), (r, 0)]
    out = Mesh()
    w, d = width / 2, depth / 2
    for s in (1, -1):
        z = d * s
        f = lambda *p: out.face(*[(x, y, z) for x, y in (p if s > 0 else p[::-1])], mat=side)
        f((-w, 0), (-r, 0), (-r, height), (-w, height))
        f((r, 0), (w, 0), (w, height), (r, height))
        for a, b in zip(pts[1:], pts[2:-1]):
            f(a, b, (b[0], height), (a[0], height))
    for a, b in zip(pts, pts[1:]):
        out.face((a[0], a[1], d), (a[0], a[1], -d), (b[0], b[1], -d), (b[0], b[1], d), mat=inner)
    out.face((-w, height, d), (w, height, d), (w, height, -d), (-w, height, -d), mat=top)
    out.face((w, 0, d), (w, 0, -d), (w, height, -d), (w, height, d), mat=side)
    out.face((-w, 0, -d), (-w, 0, d), (-w, height, d), (-w, height, -d), mat=side)
    return out


def terrain(x0, z0, x1, z1, nx, nz, height, mat="grass", skip=None, smooth=True, skirt=None, skirt_mat=None):
    """Height field. height(x, z) -> y. mat: name or mat(x, y, z, normal) -> name. skip(x, z) leaves a cell out.
    skirt: y of the bottom of a wall hung around the outside edge."""
    xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
    zs = [z0 + (z1 - z0) * j / nz for j in range(nz + 1)]
    h = [[height(x, z) for x in xs] for z in zs]
    out = Mesh()
    for j in range(nz):
        for i in range(nx):
            if skip and skip((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2):
                continue
            a, b = (xs[i], h[j][i], zs[j]), (xs[i + 1], h[j][i + 1], zs[j])
            c, d = (xs[i + 1], h[j + 1][i + 1], zs[j + 1]), (xs[i], h[j + 1][i], zs[j + 1])
            # Split along the diagonal that bends least.
            tris = ((d, c, b), (d, b, a)) if abs(d[1] - b[1]) <= abs(a[1] - c[1]) else ((d, c, a), (c, b, a))
            for t in tris:
                n = polygon_normal(t)
                m = mat(sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3, sum(p[2] for p in t) / 3, n) if callable(mat) else mat
                out.face(*t, mat=m, smooth=smooth)
    if skirt is not None:
        edge = [(xs[i], h[-1][i], zs[-1]) for i in range(nx + 1)] + [(xs[-1], h[j][-1], zs[j]) for j in range(nz - 1, -1, -1)] + \
               [(xs[i], h[0][i], zs[0]) for i in range(nx - 1, -1, -1)] + [(xs[0], h[j][0], zs[j]) for j in range(1, nz + 1)]
        for a, b in zip(edge, edge[1:]):
            out.face((a[0], skirt, a[2]), (b[0], skirt, b[2]), b, a, mat=skirt_mat or (mat if not callable(mat) else None))
    return out


def fence(path, height, mat=None, closed=False):
    """Upright strip along a path of (x, y, z), visible from both sides; give it an alpha texture."""
    out = Mesh()
    pts = list(path) + ([path[0]] if closed else [])
    run = 0.0
    for a, b in zip(pts, pts[1:]):
        l = length(_sub(b, a))
        out.face(a, b, _add(b, (0, height, 0)), _add(a, (0, height, 0)), mat=mat,
                 uv=[(run, 0), (run + l, 0), (run + l, height), (run, height)])
        run += l
    return out.two_sided()


def cross_planes(cx, y0, cz, w, h, mat=None, n=2):
    """Crossed upright pictures for bushes and grass. The material needs fit=True."""
    out = Mesh()
    for i in range(n):
        q = Mesh().face((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0), mat=mat,
                        uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        out += q.two_sided().rot_y(180 * i / n)
    return out.move(cx, y0, cz)


def picture(cx, cy, cz, w, h, mat=None, yaw=0, pitch=0):
    """One upright rectangle facing +z before yaw, showing the whole texture. The material needs fit=True."""
    q = Mesh().face((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0), mat=mat,
                    uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    return q.rot_x(pitch).rot_y(yaw).move(cx, cy, cz)


def spline(points, per=8, closed=False):
    """Catmull-Rom curve through 3D points."""
    n = len(points)
    out = []
    for i in range(n if closed else n - 1):
        p = [points[(i + k) % n] if closed else points[max(0, min(n - 1, i + k))] for k in (-1, 0, 1, 2)]
        for s in range(per):
            t = s / per
            out.append(tuple(0.5 * (2 * p[1][c] + (p[2][c] - p[0][c]) * t + (2 * p[0][c] - 5 * p[1][c] + 4 * p[2][c] - p[3][c]) * t * t +
                                    (3 * p[1][c] - p[0][c] - 3 * p[2][c] + p[3][c]) * t ** 3) for c in range(3)))
    if not closed:
        out.append(tuple(float(c) for c in points[-1]))
    return out


def helix(cx, y0, cz, r, height, turns, per_turn=16, start=0, r2=None):
    """Path for a spiral ramp or slide."""
    n = max(2, int(turns * per_turn))
    r2 = r if r2 is None else r2
    return [(cx + lerp(r, r2, i / n) * math.sin(math.radians(start) + TAU * turns * i / n), y0 + height * i / n,
             cz + lerp(r, r2, i / n) * math.cos(math.radians(start) + TAU * turns * i / n)) for i in range(n + 1)]
