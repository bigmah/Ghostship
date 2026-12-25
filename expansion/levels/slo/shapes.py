"""Shapes that several parts of the orrery share. Everything is a kit Mesh."""
import math

from mesh import *  # noqa: F401,F403
from mesh import Mesh, TAU, lerp, norm, cross, length, polygon_normal
from plan import P


def at(mesh, deg, r, y=0.0):
    """Moves a mesh built round (0, 0, 0) with +z pointing away from the axis to its place."""
    return mesh.rot_y(deg).move(*P(deg, r, y))


def spin(profile, n, mats, start=0.0, arc=360.0, smooth=True, skip=None):
    """Like lathe(), but textures can be laid as whole pictures. Each entry of mats is a material name (texture by
    size) or (name, repeats per segment, v at the start, v at the end of this part of the profile).
    skip(i, k): leaves out segment i of profile part k."""
    out = Mesh()
    full = arc >= 360
    ang = [math.radians(start + arc * i / n) for i in range(n + (0 if full else 1))]
    rmax, run = max(r for r, _ in profile), [0.0]
    for a, b in zip(profile, profile[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    for i in range(n):
        a0, a1 = ang[i], ang[(i + 1) % len(ang)]
        for k, ((r0, y0), (r1, y1)) in enumerate(zip(profile, profile[1:])):
            m = mats[k] if isinstance(mats, list) else mats
            if m is None or (skip and skip(i, k)):
                continue
            if isinstance(m, tuple):
                name, rep, v0, v1 = m
                u0, u1 = i * rep, (i + 1) * rep
            else:
                name, v0, v1 = m, run[k], run[k + 1]
                u0, u1 = rmax * math.radians(arc) * i / n, rmax * math.radians(arc) * (i + 1) / n
            pts, uv = [], []
            for r, y, a, u, v in ((r0, y0, a0, u0, v0), (r0, y0, a1, u1, v0), (r1, y1, a1, u1, v1), (r1, y1, a0, u0, v1)):
                q = (r * math.sin(a), y, r * math.cos(a))
                if not pts or min(length((q[0] - p[0], q[1] - p[1], q[2] - p[2])) for p in pts) > 1e-6:
                    pts.append(q)
                    uv.append((u, v))
            if len(pts) > 2:
                out.face(*pts, mat=name, uv=uv, smooth=smooth)
    return out


def polar(radii, n, height, mat, start=0.0, smooth=True, inner=0.0):
    """Ground on rings of points round the middle. height(x, z) -> y, mat: name or mat(x, y, z, normal)."""
    ang = [math.radians(start) + TAU * i / n for i in range(n)]
    pt = lambda r, a: (r * math.sin(a), height(r * math.sin(a), r * math.cos(a)), r * math.cos(a))
    out = Mesh()

    def tri(*t):
        nn = polygon_normal(t)
        c = [sum(p[i] for p in t) / 3 for i in range(3)]
        out.face(*t, mat=mat(*c, nn) if callable(mat) else mat, smooth=smooth)

    for i in range(n):
        a0, a1 = ang[i], ang[(i + 1) % n]
        if radii[0] == 0:
            tri((0, height(0, 0), 0), pt(radii[1], a0), pt(radii[1], a1))
        for r0, r1 in zip(radii[1 if radii[0] == 0 else 0:], radii[2 if radii[0] == 0 else 1:]):
            a, b, c, d = pt(r0, a0), pt(r1, a0), pt(r1, a1), pt(r0, a1)
            if abs(a[1] - c[1]) <= abs(b[1] - d[1]):
                tri(a, b, c); tri(a, c, d)
            else:
                tri(a, b, d); tri(b, c, d)
    return out


def strip(path, width, mat, lift=0.0, tile=None):
    """A flat ribbon along a path, facing up."""
    out, run = Mesh(), 0.0
    side = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        side.append(norm((-(b[2] - a[2]), 0, b[0] - a[0])))
    w = width if isinstance(width, (list, tuple)) else [width] * len(path)
    for i in range(len(path) - 1):
        a, b, s, t = path[i], path[i + 1], side[i], side[i + 1]
        l = length((b[0] - a[0], b[1] - a[1], b[2] - a[2]))
        q = lambda p, s, k: (p[0] + s[0] * k, p[1] + lift, p[2] + s[2] * k)
        pts = [q(a, s, -w[i] / 2), q(a, s, w[i] / 2), q(b, t, w[i + 1] / 2), q(b, t, -w[i + 1] / 2)]
        uv = [(0, run), (w[i], run), (w[i + 1], run + l), (0, run + l)]
        if polygon_normal(pts)[1] < 0:
            pts, uv = pts[::-1], uv[::-1]
        out.face(*pts, mat=mat, uv=uv, smooth=True)
        run += l
    return out


def inward(path, height, closed=False, toward=None, drop=30):
    """Invisible one-sided wall along a path of floor points; toward: a point (x, z) on the side Mario walks on."""
    out = Mesh()
    pts = list(path) + ([path[0]] if closed else [])
    for a, b in zip(pts, pts[1:]):
        q = [(a[0], a[1] - drop, a[2]), (b[0], b[1] - drop, b[2]), (b[0], b[1] + height, b[2]), (a[0], a[1] + height, a[2])]
        n = polygon_normal(q)
        t = toward if not callable(toward) else toward(a, b)
        if n[0] * (t[0] - a[0]) + n[2] * (t[1] - a[2]) < 0:
            q.reverse()
        out.face(*q, mat=None)
    return out


def offset_path(path, d):
    """The path moved sideways in the plan (positive: to the right when walking along it)."""
    out = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        s = norm((-(b[2] - a[2]), 0, b[0] - a[0]))
        out.append((p[0] + s[0] * d, p[1], p[2] + s[2] * d))
    return out


def ball(x, y, z, r, mat, n=6):
    return sphere(x, y, z, r, n, 4 if n > 6 else 3, mat)


def knob(x, y, z, r, mat="knob"):
    """Shaded brass ball: the picture runs from its top to its bottom."""
    b = sphere(0, 0, 0, r, 8, 5, mat)
    for f in b.faces:
        f.uv = [(0.5, 0.5 + p[1] / r / 2.1) for p in f.pts]
    return b.move(x, y, z)


def post(x, y, z, h, mat, w=30, ball_mat="knob", ball_r=30):
    """Rail post with a shaded brass ball."""
    knob = sphere(0, 0, 0, ball_r, 6, 4, ball_mat)
    for f in knob.faces:                                        # the picture runs from the top to the bottom of the ball
        f.uv = [(0.5, 0.5 + p[1] / ball_r / 2.1) for p in f.pts]
    return cbox(x, y, z, w, h, w, mat, skip=("bottom",)) + knob.move(x, y + h + ball_r * 0.7, z)


def stair_flight(p0, p1, width, n, tread, riser, side, runner=None, runner_w=0.5, thick=90):
    """Steps down from p0 to p1 (middle of the edges). Looks only; pair it with a ramp for the collision."""
    dx, dz = p1[0] - p0[0], p1[2] - p0[2]
    run, drop = math.hypot(dx, dz), p0[1] - p1[1]
    out, hw, rw = Mesh(), width / 2, width * runner_w / 2
    cols = [(-hw, -rw, tread, riser), (-rw, rw, runner, runner), (rw, hw, tread, riser)] if runner else [(-hw, hw, tread, riser)]
    v = 0.0
    for i in range(n):
        z0, z1, y = run * i / n, run * (i + 1) / n, -drop * i / n
        ylow = -drop * (i + 1) / n
        for x0, x1, mt, mr in cols:
            iscar = runner is not None and mt == runner
            uv = lambda v0, v1: [(0, v0), (1, v0), (1, v1), (0, v1)] if iscar else None
            l = (z1 - z0) / 340
            out.face((x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), mat=mt, uv=uv(v + l, v))
            out.face((x0, ylow, z1), (x1, ylow, z1), (x1, y, z1), (x0, y, z1), mat=mr, uv=uv(v + l + 0.12, v + l),
                     col=(0.8, 0.8, 0.84))
        v += (z1 - z0) / 340 + 0.12
        for s in (1, -1):
            q = [(s * hw, y - thick - drop / n, z1), (s * hw, y - thick, z0), (s * hw, y, z0), (s * hw, y, z1)]
            out.face(*(q if s > 0 else q[::-1]), mat=side)
    q = [(-hw, -thick, 0), (hw, -thick, 0), (hw, -drop - thick, run), (-hw, -drop - thick, run)]
    out.face(*q, mat=side)
    out.face((-hw, -drop - thick, run), (hw, -drop - thick, run), (hw, -drop, run), (-hw, -drop, run), mat=side)
    return out.rot_y(math.degrees(math.atan2(dx, dz))).move(*p0)


def tilt_about(mesh, deg, pivot):
    """Leans a mesh so that its far side (+z) rises."""
    return mesh.rot_x(-deg, pivot[1], pivot[2])
