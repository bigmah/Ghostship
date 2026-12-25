"""Terrain out of flat zones: outlines are cut into one triangle mesh, and where two neighbouring zones differ in height a
wall closes the step. Nothing overlaps and every edge is shared, so there are no cracks."""
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from mesh import Mesh


class Zone:
    """height: number or height(x, z). Later zones lie over earlier ones. wall: material of the steps down from this zone.
    within: a second outline; the zone only counts where both overlap."""

    def __init__(self, name, outline, height, mat, wall=None, within=None):
        self.name, self.outline, self.mat, self.wall, self.within = name, outline, mat, wall, within
        self.height = height if callable(height) else (lambda x, z: height)


def _inside(p, poly):
    c, n = False, len(poly)
    for i in range(n):
        (xa, za), (xb, zb) = poly[i], poly[(i + 1) % n]
        if (za > p[1]) != (zb > p[1]) and p[0] < (xb - xa) * (p[1] - za) / (zb - za) + xa:
            c = not c
    return c


def _distance(p, a, b):
    d = (b[0] - a[0], b[1] - a[1])
    t = max(0, min(1, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / max(1e-6, d[0] ** 2 + d[1] ** 2)))
    return ((p[0] - a[0] - d[0] * t) ** 2 + (p[1] - a[1] - d[1] * t) ** 2) ** 0.5


class Land:
    def __init__(self, zones, points=(), clearance=170):
        self.zones = zones
        verts, edges = [], []
        for z in zones:
            n0, n = len(verts), len(z.outline)
            verts += [Vector(p) for p in z.outline]
            edges += [(n0 + i, n0 + (i + 1) % n) for i in range(n)]
        lines = [(verts[a], verts[b]) for a, b in edges]
        verts += [Vector(p) for p in points if all(_distance(p, a, b) > clearance for a, b in lines)]
        co, _, faces, *_ = delaunay_2d_cdt(verts, edges, [], 0, 1.0)
        self.co = [(int(round(v[0])), int(round(v[1]))) for v in co]
        self.tris = []
        for f in faces:
            a, b, c = (self.co[i] for i in f)
            area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(area) < 2:
                continue
            f = tuple(f) if area < 0 else tuple(reversed(f))      # counter-clockwise seen from above (z points down on a map)
            self.tris.append((f, self.zone(sum(self.co[i][0] for i in f) / 3, sum(self.co[i][1] for i in f) / 3)))
        self.tris = [t for t in self.tris if t[1]]

    def zone(self, x, z):
        for s in reversed(self.zones):
            if _inside((x, z), s.outline) and (s.within is None or _inside((x, z), s.within)):
                return s

    def height(self, x, z):
        s = self.zone(x, z)
        return s.height(x, z) if s else None

    def meshes(self):
        """{zone name: floor}, {zone name: walls below it}"""
        floors, walls, edge = {}, {}, {}
        for f, s in self.tris:
            pts = [(self.co[i][0], int(round(s.height(*self.co[i]))), self.co[i][1]) for i in f]
            floors.setdefault(s.name, Mesh()).face(*pts, mat=s.mat, smooth=True)
            for k in range(3):
                edge[(f[k], f[(k + 1) % 3])] = (pts[k], pts[(k + 1) % 3], s)
        for (i, j), (a, b, s) in edge.items():
            if (j, i) not in edge or i > j:
                continue
            q, p, t = edge[(j, i)]                                 # the neighbour's heights at the same two corners
            da, db = a[1] - p[1], b[1] - q[1]
            if abs(da) < 1 and abs(db) < 1:
                continue
            up = s if da + db > 0 else t
            quad = [p, q, b, a]                                    # faces the lower side whichever that is
            pts = [c for n, c in enumerate(quad) if c != quad[n - 1]]
            if len(pts) > 2:
                walls.setdefault(up.name, Mesh()).face(*pts, mat=up.wall or up.mat)
        return floors, walls
