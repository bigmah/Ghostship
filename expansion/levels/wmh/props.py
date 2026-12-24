"""Everything that stands on the land: houses, bridges, machines, plants. Functions return a Mesh (or several), standing on y = 0 unless they say otherwise."""
import math
import random

from mesh import *  # noqa: F401,F403
from mesh import Mesh, TAU, norm, cross, dot, length, lerp, polygon_normal
from sm64kit import modify, text3d

V = lambda *p: p


def beam(a, b, w, mat="wood", h=None, up=(0, 1, 0), caps=False):
    """Square timber from a to b. Its ends are open unless caps=True: mostly they stick in something."""
    h = w if h is None else h
    t = norm(tuple(b[i] - a[i] for i in range(3)))
    r = norm(cross(t, up if abs(dot(t, up)) < .98 else (0, 0, 1)))
    u = cross(r, t)
    c = lambda p, s, q: tuple(p[i] + r[i] * s * w / 2 + u[i] * q * h / 2 for i in range(3))
    l = length(tuple(b[i] - a[i] for i in range(3)))
    out = Mesh()
    ring_ = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for k in range(4):
        p, q = ring_[k], ring_[(k + 1) % 4]
        out.face(c(a, *p), c(a, *q), c(b, *q), c(b, *p), mat=mat, uv=[(0, 0), (0, w), (l, w), (l, 0)])
    if caps:
        out.face(*[c(a, *p) for p in ring_[::-1]], mat=mat).face(*[c(b, *p) for p in ring_], mat=mat)
    return out if dot(cross(r, u), t) > 0 else out.flip()


def slab(poly, t, mat, edge=None, under="planks"):
    """A roof plane: polygon seen from outside, t thick downwards along its normal."""
    n = polygon_normal(poly)
    low = [tuple(p[i] - n[i] * t for i in range(3)) for p in poly]
    out = Mesh().face(*poly, mat=mat)
    out.face(*low[::-1], mat=under)
    for k in range(len(poly)):
        j = (k + 1) % len(poly)
        out.face(low[k], low[j], poly[j], poly[k], mat=edge or mat)
    return out


def bale(x, y, z, r=130, w=210, yaw=0, n=10):
    """Round hay bale on its side. -> (nothing, picture, collision)"""
    m = lathe([(r, -w / 2), (r, w / 2)], n, "hay_side", smooth=True)
    for s in (-1, 1):
        ring_ = circle(0, 0, r, n)
        pts = [(px, s * w / 2, pz) for px, pz in (ring_ if s > 0 else ring_[::-1])]
        m.face(*pts, mat="hay_end")
    m = m.rot_z(90).rot_y(yaw).move(x, y + r, z)
    col = lathe([(r, -w / 2), (r, w / 2)], 8, "hay_side", start=22.5)
    for s in (-1, 1):
        ring_ = circle(0, 0, r, 8, start=math.radians(22.5))
        col.face(*[(px, s * w / 2, pz) for px, pz in (ring_ if s > 0 else ring_[::-1])], mat="hay_side")
    return Mesh(), m, col.rot_z(90).rot_y(yaw).move(x, y + r, z)


def cube_bale(x, y, z, w=260, h=200, d=260, yaw=0):
    return Mesh(), bevel_box(x, y, z, w, h, d, 20, {"top": "hay_top", "side": "hay_side", "edge": "hay_top"}, yaw), cbox(x, y, z, w, h, d, "hay_side", yaw)


def pumpkin(x, y, z, r, yaw=0, squash=.76, ribs=8, stem=True, rows=4):
    """Ribbed pumpkin; the centre lies at r * squash * 0.9 above y. Small ones (rows < 4) have flat ribs."""
    fine = rows > 3
    n = ribs * 2 if fine else ribs
    ry = r * squash
    out = Mesh()
    P = []
    for j in range(rows + 1):
        a = math.radians(lerp(-72, 84, j / rows))
        row = []
        for i in range(n):
            t = TAU * i / n
            k = r * math.cos(a) * (1 if i % 2 or not fine else .88)
            row.append((k * math.sin(t), ry * (math.sin(a) if j < rows else .84), k * math.cos(t)))
        P.append(row)
    for j in range(rows):
        for i in range(n):
            q = (i + 1) % n
            u0, u1 = ((0, .5) if i % 2 == 0 else (.5, 1)) if fine else (0, 1)
            v0, v1 = j / rows, (j + 1) / rows
            out.face(P[j][i], P[j][q], P[j + 1][q], P[j + 1][i], mat="pumpkin", uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)], smooth=True)
    out.face(*P[-1], mat="pumpkin_dark")
    if stem:
        s = r * .16
        path = [(0, ry * .8, 0), (0, ry * 1.12, 0), (s, ry * 1.32, s * .6)] if fine else [(0, ry * .8, 0), (s * .6, ry * 1.3, s * .4)]
        out += tube(path, s, 6 if fine else 4, "stem", scales=[1.5, .8, .75] if fine else [1.4, .8])
    return out.rot_y(yaw).move(x, y + ry * .9, z)


def pumpkin_hull(x, y, z, r, squash=.76):
    """Its collision: a six-sided dome that can be stood on."""
    ry = r * squash
    return lathe([(r * .95, -30), (r * .95, ry * 1.05), (r * .42, ry * 1.74)], 7, "wood", smooth=False).move(x, y, z) + disc(x, y + ry * 1.74, z, r * .42, 7, "wood")


def lantern(x, y, z, h=330, yaw=0, arm=70):
    """Post with a hanging lamp. The light itself is baked by the caller. -> (nothing, picture, collision)"""
    m = cbox(0, 20, 0, 32, h - 20, 32, "darkwood", skip=("bottom",)) + cbox(0, 0, 0, 66, 26, 66, "stone", skip=("bottom",))
    m += beam((0, h - 24, 0), (arm + 24, h - 24, 0), 24, "darkwood") + beam((0, h - 100, 0), (arm * .7, h - 30, 0), 18, "darkwood")
    m += cbox(arm, h - 118, 0, 48, 66, 48, "lamp", skip=("top", "bottom")) + cbox(arm, h - 54, 0, 68, 18, 68, "iron", skip=("top",)) + cbox(arm, h - 126, 0, 56, 10, 56, "iron", skip=("top",))
    return Mesh(), m.rot_y(yaw).move(x, y, z), cbox(x, y - 20, z, 60, h + 20, 60, "wood", skip=("bottom",))


def lamp_pos(x, y, z, h=330, yaw=0, arm=70):
    a = math.radians(yaw)
    return (x + arm * math.cos(a), y + h - 90, z - arm * math.sin(a))


def crate(x, y, z, s=150, yaw=0):
    m = cbox(x, y, z, s, s, s, "crate", yaw, skip=("bottom",))
    return Mesh(), m, m


def barrel(x, y, z, r=70, h=170, lying=None):
    m = lathe([(r * .8, 0), (r, h * .3), (r, h * .7), (r * .8, h)], 9, "barrel", smooth=True)
    for f in m.faces:
        f.uv = None
    m = Mesh()
    prof = [(r * .8, 0), (r, h * .3), (r, h * .7), (r * .8, h)]
    n = 9
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + 1) / n
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            m.face((r0 * math.sin(a0), y0, r0 * math.cos(a0)), (r0 * math.sin(a1), y0, r0 * math.cos(a1)), (r1 * math.sin(a1), y1, r1 * math.cos(a1)), (r1 * math.sin(a0), y1, r1 * math.cos(a0)),
                   mat="barrel", uv=[(i / 3, y0 / h), ((i + 1) / 3, y0 / h), ((i + 1) / 3, y1 / h), (i / 3, y1 / h)], smooth=True)
    m += disc(0, h - 8, 0, r * .8, n, "endgrain")
    c = cylinder(0, 0, 0, r * .95, h - 6, 6, "wood", bottom=lying is not None)
    if lying is not None:
        m += disc(0, 0, 0, r * .8, n, "endgrain").flip()
        m, c = [q.move(0, -h / 2, 0).rot_x(90).rot_y(lying).move(0, r, 0) for q in (m, c)]
    return Mesh(), m.move(x, y, z), c.move(x, y, z)


def sack(x, y, z, s=1.0, yaw=0):
    m = sphere(0, 66, 0, 74, 8, 4, "sack", 72, lo=-62) + cylinder(0, 122, 0, 20, 34, 6, "sack", 30, bottom=False)
    return Mesh(), m.scale(s, s, s * .85).rot_y(yaw).move(x, y, z), cylinder(x, y, z, 66 * s, 118 * s, 6, "wood", bottom=False)


def rail(path, y0=0, h=105, t=40):
    """Split-rail fence: the picture (two-sided) and its collision."""
    vis, col = Mesh(), Mesh()
    run = 0
    for (xa, ya, za), (xb, yb, zb) in zip(path, path[1:]):
        l = math.hypot(xb - xa, zb - za)
        bays = max(1, round(l / 230))
        q = Mesh().face((xa, ya + y0 - 12, za), (xb, yb + y0 - 12, zb), (xb, yb + y0 + h, zb), (xa, ya + y0 + h, za), mat="fence",
                        uv=[(0, .01), (bays, .01), (bays, .97), (0, .97)])
        vis += q.two_sided()
        n = ((zb - za) / l * t / 2, 0, -(xb - xa) / l * t / 2)
        A, B, C, D = [(xa + s * n[0], za + s * n[2]) for s in (1, -1)] + [(xb + s * n[0], zb + s * n[2]) for s in (-1, 1)]
        col += prism([A, B, C, D], lambda x, z, a=(xa, za), y=(ya, yb), b=(xb, zb), l=l: lerp(y[0], y[1], min(1, math.hypot(x - a[0], z - a[1]) / l)) + y0 - 60,
                     lambda x, z, a=(xa, za), y=(ya, yb), b=(xb, zb), l=l: lerp(y[0], y[1], min(1, math.hypot(x - a[0], z - a[1]) / l)) + y0 + h - 10, "wood", bottom=False)
    return vis, col


def stone_wall(path, h=120, t=90, mat="drystone"):
    """Dry stone wall with cap stones along (x, y, z) points."""
    out = Mesh()
    for (xa, ya, za), (xb, yb, zb) in zip(path, path[1:]):
        l = math.hypot(xb - xa, zb - za)
        nx, nz = (zb - za) / l, -(xb - xa) / l
        def strip(w, y0, y1, m, e=0):
            tx, tz = (xb - xa) / l * e, (zb - za) / l * e
            c = [(xa - tx + nx * w, za - tz + nz * w), (xa - tx - nx * w, za - tz - nz * w), (xb + tx - nx * w, zb + tz - nz * w), (xb + tx + nx * w, zb + tz + nz * w)]
            ya_, yb_ = ya, yb
            f = lambda x, z, d: lerp(ya_, yb_, max(0, min(1, ((x - xa) * (xb - xa) + (z - za) * (zb - za)) / l / l))) + d
            return prism(c, lambda x, z: f(x, z, y0), lambda x, z: f(x, z, y1), m, bottom=False)
        out += strip(t / 2, -60, h - 18, mat) + strip(t / 2 + 9, h - 18, h, {"top": "stone", "side": "stone"}, 9)
    return out


# == the windmill =================================================================================================
def windmill():
    """Axis at (0, 0), on the plateau. -> (solid parts, parts without collision, invisible collision)"""
    n = 12
    bay = lambda r: r * TAU / n
    m, deco, col = Mesh(), Mesh(), Mesh()
    L = lambda prof, mat, smooth=False, k=n: lathe(prof, k, mat, smooth=smooth, start=15)
    m += L([(742, -30), (742, 22), (716, 22)], "stone")
    m += L([(706, 0), (660, 470)], "drystone", True)
    m += L([(640, 460), (700, 470), (700, 540), (640, 540)], "beam")
    body = L([(640, 540), (520, 1120)], "halftimber", False)
    for f in body.faces:  # one timber bay on each side
        f.uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    m += body
    # the gallery
    m += L([(520, 1110), (850, 1120), (850, 1180), (480, 1180)], ["dark", "beam", "deck"])
    for i in range(n):
        a = math.radians(30 * i)
        p = lambda r, y: (r * math.sin(a), y, r * math.cos(a))
        deco += beam(p(575, 860), p(820, 1112), 40, "darkwood")
    for i in range(n):  # the railing leaves an opening in front, towards the sails, and one at the back
        if i in (0, 11, 6):
            continue
        a0, a1 = math.radians(15 + 30 * i), math.radians(45 + 30 * i)
        r = 836
        A, B = (r * math.sin(a0), 1180, r * math.cos(a0)), (r * math.sin(a1), 1180, r * math.cos(a1))
        v, c = rail([A, B], h=112, t=36)
        deco += v
        col += c
    m += L([(482, 1180), (446, 1480)], "plaster", True)
    m += L([(440, 1470), (560, 1486), (566, 1540), (520, 1548)], "beam", False)
    # the cap, with a nest for the weathercock on top
    m += lathe([(556, 1540), (548, 1640), (500, 1780), (400, 1900), (262, 1978)], 16, "roof_cap", smooth=True)
    m += lathe([(258, 1960), (276, 1984), (276, 2030), (236, 2030)], 16, ["darkwood", "beam", "deck"], smooth=False)
    m += disc(0, 2030, 0, 236, 16, "deck")
    deco += beam((0, 1990, -225), (0, 2560, -225), 22, "iron") + weathercock().move(0, 2470, -225)
    # bearing and axle of the sails
    m += bevel_box(0, 1520, 470, 330, 300, 300, 26, {"top": "roof_red", "side": "redboards", "edge": "white"})
    deco += cylinder(0, 0, 0, 62, 330, 10, "beam").rot_x(90).move(0, 1650, 600)
    # tail beams, down to a winch on the plateau
    for s in (-1, 1):
        deco += beam((s * 300, 1560, -440), (0, 70, -1130), 44, "darkwood")
    deco += beam((0, 1600, -520), (0, 60, -1150), 60, "darkwood")
    m += cylinder(0, -20, -1130, 90, 110, 8, {"top": "endgrain", "side": "bark"})
    # doors and windows
    def on_wall(mesh, deg, r, y, lean=0):
        return mesh.rot_x(-lean).move(0, y, r).rot_y(deg)
    for deg, r, y, w, h, lean in ((90, 676, 235, 150, 150, 5.6), (-90, 676, 235, 150, 150, 5.6), (30, 592, 800, 190, 210, 11.7), (-30, 592, 800, 190, 210, 11.7), (150, 592, 800, 190, 210, 11.7),
                                  (-120, 592, 800, 190, 210, 11.7), (180, 676, 235, 150, 150, 5.6), (-60, 464, 1330, 130, 150, 6.8), (180, 464, 1330, 130, 150, 6.8), (-120, 464, 1330, 130, 150, 6.8)):
        deco += on_wall(opening(w, h, "window", 20), deg, r - 8, y, lean)
    m += doorway().move(0, 0, 668) + doorway().move(0, 1180, 462).rot_y(90)
    # climbing roses
    for deg in (70, -50, 200):
        q = Mesh().face((-180, 0, 0), (180, 0, 0), (150, 420, 0), (-120, 380, 0), mat="vine")
        deco += on_wall(q, deg, 712, 0, 5.6)
    c = [(706, -30), (650, 505), (520, 1110), (850, 1120), (850, 1180), (480, 1180), (446, 1480), (560, 1486), (552, 1600), (400, 1900), (262, 1980), (276, 2030)]
    hard = lathe(c, 12, ["drystone", "halftimber", "dark", "beam", "deck", "plaster", "beam", "roof_cap", "roof_cap", "roof_cap", "deck"], start=15) + disc(0, 2030, 0, 276, 12, "deck")
    for porch in (Mesh() + cbox(-141, -20, 685, 46, 235, 110, "beam") + cbox(141, -20, 685, 46, 235, 110, "beam") + cbox(0, 215, 690, 390, 44, 150, "beam"),):
        hard += porch + porch.move(0, 1180, 462 - 668).rot_y(90)
    hard += box(-165, 1520, 320, 165, 1820, 620, "redboards") + cylinder(0, -20, -1130, 90, 110, 6, "bark", bottom=False)
    return Mesh(), m + deco, col, hard


def frame(w, h, t, mat="white"):
    """Board behind a window or door that sticks out as a surround, facing +z."""
    a, b = w / 2 + t, h / 2 + t
    return box(-a, -b, -30, a, b, 6, mat, skip=("back",))


def opening(w, h, mat, t=20):
    """Window or door on a wall whose face is z = 0."""
    return picture(0, 0, 13, w, h, mat) + frame(w, h, t)


def doorway(w=190, h=215, d=70):
    """Timber porch around a warp door. The door object stands at z = 0, facing +z."""
    a = w / 2
    m = box(-a - 46, -20, -110, -a, h, d, "beam") + box(a, -20, -110, a + 46, h, d, "beam")
    m += box(-a - 70, h, -120, a + 70, h + 44, d + 24, "beam")
    m += quad((-a, -20, -8), (a, -20, -8), (a, h, -8), (-a, h, -8), "black")
    m += slab([(-a - 96, h + 44, d + 46), (0, h + 130, d + 46), (0, h + 130, -120), (-a - 96, h + 44, -120)][::1], 16, "roof_red", "white")
    m += slab([(0, h + 130, d + 46), (a + 96, h + 44, d + 46), (a + 96, h + 44, -120), (0, h + 130, -120)], 16, "roof_red", "white")
    m += Mesh().face((-a - 80, h + 40, d + 26), (a + 80, h + 40, d + 26), (0, h + 116, d + 26), mat="redboards")
    return m


def weathercock():
    """Flat brass cock on an arrow, seen from both sides."""
    body = [(-150, 20), (-118, 95), (-150, 150), (-95, 120), (-58, 62), (10, 48), (52, 84), (58, 140), (80, 168), (98, 150), (100, 128), (128, 118), (100, 104), (92, 60), (60, 8), (10, -18), (-70, -14)]
    m = Mesh()
    from mesh import triangulate
    for t in triangulate(body):
        m.face(*[(body[i][0], body[i][1], 0) for i in t], mat="brass")
    m += Mesh().face((80, 160, 0), (88, 160, 0), (110, 196, 0), (84, 190, 0), mat="red")
    m = m.two_sided()
    m += beam((-190, -40, 0), (190, -40, 0), 14, "brass")
    m += Mesh().face((190, -72, 0), (250, -40, 0), (190, -8, 0), mat="brass").two_sided()
    return m + sphere(0, -90, 0, 26, 8, 4, "brass")


def sails(r=1240):
    """Hub at the origin, arms in the x/y plane, facing +z. -> (picture, collision of the four arms)"""
    m, col = Mesh(), Mesh()
    for k in range(4):
        arm = box(-26, 60, -22, 26, r, 22, "beam")
        w0, w1, y0, y1 = 26, 330, 240, r - 20
        tilt = lambda x, y: -14 - (x - 26) * .20
        n = 3
        cloth = Mesh()
        for i in range(n):
            a, b = lerp(y0, y1, i / n), lerp(y0, y1, (i + 1) / n)
            cloth.face((w0, a, tilt(w0, a)), (w1, a, tilt(w1, a)), (w1, b, tilt(w1, b)), (w0, b, tilt(w0, b)), mat="sailcloth",
                       uv=[(0, a), (1, a), (1, b), (0, b)])
        arm += cloth.two_sided()
        arm += beam((-150, y0 + 40, 0), (26, y0 + 40, -10), 18, "beam") + beam((-150, y1 - 60, 0), (26, y1 - 60, -10), 18, "beam") + beam((-150, y0 + 20, 0), (-150, y1 - 40, 0), 20, "beam")
        arm += Mesh().face((-150, y0 + 40, 0), (-26, y0 + 40, 0), (-26, y1 - 60, 0), (-150, y1 - 60, 0), mat="lattice").two_sided()
        m += arm.rot_z(90 * k)
        col += box(-150, 200, -30, 330, r - 20, 6, "wood").rot_z(90 * k)
    m += cylinder(0, 0, 0, 120, 90, 12, {"top": "red", "side": "beam"}).rot_x(90).move(0, 0, -40)
    m += cone(0, 0, 0, 86, 110, 12, "red").rot_x(90).move(0, 0, 48)
    return m, col


def sail_plank(w=430, d=250, drop=170):
    """Hangs from a pin on a sail arm: the pin is the origin, the board's top lies drop below."""
    m = box(-w / 2, -drop - 34, -d / 2, w / 2, -drop, d / 2, {"top": "deck", "side": "beam", "bottom": "dark"})
    for s in (-1, 1):
        m += beam((s * (w / 2 - 26), -drop, 0), (0, 0, 0), 20, "darkwood")
    m += cylinder(0, 0, 0, 30, d * .8, 8, "iron").rot_x(90).move(0, 0, -d * .4)
    return m, box(-w / 2, -drop - 34, -d / 2, w / 2, -drop, d / 2, "wood")


def water_wheel(r, w, paddles=12):
    """Axis along x, centre at the origin. -> (picture, collision: the paddles)"""
    m, col = Mesh(), Mesh()
    for s in (-1, 1):
        x = s * (w / 2 - 22)
        q = lathe([(r * .80, -16), (r * .94, -16), (r * .94, 16), (r * .80, 16), (r * .80, -16)], 24, "beam", smooth=False)
        m += q.rot_z(-90).move(x, 0, 0)
        for k in range(6):
            m += beam((0, 0, 0), (0, r * .84, 0), 40, "darkwood", 26, (0, 0, 1)).rot_x(60 * k).move(x, 0, 0)
    for k in range(paddles):
        p = box(-w / 2, r * .66, -13, w / 2, r, 13, "planks")
        m += p.rot_x(360 * k / paddles)
        col += box(-w / 2, r * .60, -15, w / 2, r, 15, "wood").rot_x(360 * k / paddles)
    m += cylinder(0, 0, 0, 64, w + 230, 10, {"top": "endgrain", "side": "bark"}).rot_z(-90).move(-w / 2 - 80, 0, 0)
    return m, col


# == the watermill ================================================================================================
def watermill(x0, z0, x1, z1, y0, loft):
    """-> (solid, decoration, invisible collision). The river side is x0; the first 270 units are one storey high."""
    m, deco, col = Mesh(), Mesh(), Mesh()
    xm, top = x0 + 270, loft + 560
    m += box(x0, y0 - 60, z0, x1, loft - 40, z1, {"side": "drystone", "top": "stone"}, skip=("bottom", "top"))
    m += box(x0 - 26, loft - 40, z0 - 26, x1 + 26, loft, z1 + 26, {"top": "deck", "side": "beam", "bottom": "dark"})
    # upper storey
    w = box(xm, loft, z0 + 40, x1 - 20, top, z1 - 40, "halftimber2", skip=("bottom", "top"))
    m += w
    # gable roof, ridge along z
    e, xr, yr = 100, (xm + x1 - 20) / 2, top + 470
    za, zb = z0 - 60, z1 + 60
    ye = top - 40
    m += slab([(xm - e, ye, zb), (xr, yr, zb), (xr, yr, za), (xm - e, ye, za)], 40, "roof_blue", "beam")
    m += slab([(xr, yr, zb), (x1 - 20 + e, ye, zb), (x1 - 20 + e, ye, za), (xr, yr, za)], 40, "roof_blue", "beam")
    for z, s in ((z1 - 40, 1), (z0 + 40, -1)):
        t = [(xm, top - 60, z), (x1 - 20, top - 60, z), (xr, yr - 40, z)]
        m.face(*(t if s > 0 else t[::-1]), mat="redboards")
    m += cbox((xm + x1) / 2 + 260, yr - 420, z0 + 420, 170, 520, 170, "drystone") + cbox((xm + x1) / 2 + 260, yr + 100, z0 + 420, 200, 34, 200, "stone")
    # windows, doors
    for z in (z0 + 330, (z0 + z1) / 2, z1 - 330):
        if z != (z0 + z1) / 2:
            deco += (opening(170, 190, "window", 20)).rot_y(-90).move(xm, loft + 270, z)
        deco += (opening(170, 190, "window", 20)).rot_y(90).move(x1 - 20, loft + 270, z)
        deco += (opening(160, 160, "window", 20)).rot_y(90).move(x1, y0 + 560, z)
    deco += (opening(190, 330, "door", 26)).rot_y(-90).move(xm, loft + 165, (z0 + z1) / 2)
    xc = (x0 + x1) / 2
    deco += (opening(230, 380, "door", 30)).move(xc + 60, y0 + 190, z1)
    for x in (xc - 400, xc + 450):
        deco += (opening(170, 170, "window", 20)).move(x, y0 + 470, z1)
    deco += (opening(200, 230, "window", 20)).move(xr, loft + 300, z1 - 40)
    deco += (opening(200, 230, "window", 20)).rot_y(180).move(xr, loft + 300, z0 + 40)
    # hoist beam and sack over the yard
    deco += beam((xr, yr - 130, z1 - 60), (xr, yr - 130, z1 + 260), 44, "darkwood") + beam((xr, yr - 150, z1 + 220), (xr, y0 + 640, z1 + 220), 12, "rope")
    deco += sack(xr, y0 + 520, z1 + 220, 1.2)[1]
    # bearing of the wheel
    m += box(x0 - 40, 250, -1400 - 130, x0 + 10, 470 - 64, -1400 + 130, "stone")
    # railing along the terrace, open where the wheel comes up
    for path in ([(x0 + 6, loft, z1), (x0 + 6, loft, z1 - 330)], [(x0 + 6, loft, z1), (xm, loft, z1)], [(x0 + 6, loft, z0 + 260), (x0 + 6, loft, z0 + 30)]):
        v, c = rail(path, h=112, t=36)
        deco += v
        col += c
    return m, deco, col


def head_deck(x0, z0, x1, z1, y):
    """Deck on trestles in the river, where flume, hanging bridge and mill terrace meet."""
    m, deco, col = Mesh(), Mesh(), Mesh()
    m += box(x0, y - 50, z0, x1, y, z1, {"top": "deck", "side": "beam", "bottom": "dark"})
    for x in (x0 + 60, (x0 + x1) / 2 + 60, x1 - 60):
        for z in (z0 + 50, z1 - 50):
            m += box(x - 28, -430, z - 28, x + 28, y - 50, z + 28, "bark", skip=("top", "bottom"))
    for z in (z0 + 50, z1 - 50):
        for xa, xb in ((x0 + 60, (x0 + x1) / 2 + 60), ((x0 + x1) / 2 + 60, x1 - 60)):
            deco += beam((xa, 120, z), (xb, 620, z), 34, "darkwood") + beam((xb, 120, z), (xa, 620, z), 34, "darkwood") + beam((xa, 640, z), (xb, 640, z), 36, "darkwood")
            deco += beam((xa, 660, z), (xb, y - 80, z), 34, "darkwood") + beam((xb, 660, z), (xa, y - 80, z), 34, "darkwood")
    for path in ([(x0 + 10, y, z1 - 10), (x1 - 240, y, z1 - 10)], [(x1 - 10, y, z0 + 10), (x1 - 10, y, z1 - 10)], [(x0 + 640, y, z0 + 10), (x1 - 10, y, z0 + 10)], [(x0 + 10, y, z0 + 10), (x0 + 260, y, z0 + 10)]):
        v, c = rail(path, h=112, t=36)
        deco += v
        col += c
    return m, deco, col


def flume(path, ground):
    """Wooden trough with running water, on trestles. path: (x, z, y) of the bottom. -> (solid, decoration)"""
    pts = [(x, y, z) for x, z, y in path]
    pts = spline(pts, 3)
    m = road(pts, 260, {"top": "flume_floor", "side": "planks", "bottom": "dark", "wall": "planks"}, 36, 58, 30)
    deco = Mesh()
    w = [tuple(p) for p in pts]
    s = sweep([(-98, 22), (98, 22)], w, "flume_water")
    deco += s
    for p, q in zip(pts[::2], pts[1::2]):
        x, z = (p[0] + q[0]) / 2, (p[2] + q[2]) / 2
        y = (p[1] + q[1]) / 2
        g = ground(x, z)
        t = norm((q[0] - p[0], 0, q[2] - p[2]))
        r = (-t[2], 0, t[0])
        if y - g < 300:
            continue
        a, b = (x + r[0] * 90, z + r[2] * 90), (x - r[0] * 90, z - r[2] * 90)
        k = 1.9
        A, B = (x + r[0] * 90 * k, g - 60, z + r[2] * 90 * k), (x - r[0] * 90 * k, g - 60, z - r[2] * 90 * k)
        m += beam(A, (a[0], y - 30, a[1]), 48, "bark") + beam(B, (b[0], y - 30, b[1]), 48, "bark")
        for h0, h1 in ((.15, .5), (.55, .9)):
            f = lambda S, T, h: tuple(lerp(S[i], T[i], h) for i in range(3))
            ta, tb = (a[0], y - 30, a[1]), (b[0], y - 30, b[1])
            deco += beam(f(A, ta, h0), f(B, tb, h1), 30, "darkwood") + beam(f(B, tb, h0), f(A, ta, h1), 30, "darkwood")
        deco += beam((x + r[0] * 150, y - 52, z + r[2] * 150), (x - r[0] * 150, y - 52, z - r[2] * 150), 40, "darkwood")
    return m, deco


def hanging_bridge(a, b, sag=170, width=260, n=12):
    """Planks on ropes between two (x, y, z) points."""
    pts = [(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n) - sag * 4 * (i / n) * (1 - i / n), lerp(a[2], b[2], i / n)) for i in range(n + 1)]
    m = road(pts, width, {"top": "gangway", "side": "beam", "bottom": "dark"}, 26)
    deco, col = Mesh(), Mesh()
    t = norm((b[0] - a[0], 0, b[2] - a[2]))
    r = (-t[2], 0, t[0])
    for s in (-1, 1):
        o = s * (width / 2 - 8)
        run = 0
        for p, q in zip(pts, pts[1:]):
            l = math.dist(p, q)
            P, Q = (p[0] + r[0] * o, p[1], p[2] + r[2] * o), (q[0] + r[0] * o, q[1], q[2] + r[2] * o)
            f = Mesh().face(P, Q, (Q[0], Q[1] + 118, Q[2]), (P[0], P[1] + 118, P[2]), mat="ropes", uv=[(run / 210, .02), ((run + l) / 210, .02), ((run + l) / 210, .97), (run / 210, .97)])
            deco += f.two_sided()
            run += l
        for e, k in ((a, 1), (b, -1)):
            deco += cbox(e[0] + r[0] * o * 1.12, e[1] - 60, e[2] + r[2] * o * 1.12, 54, 290, 54, "bark") + sphere(e[0] + r[0] * o * 1.12, e[1] + 236, e[2] + r[2] * o * 1.12, 38, 8, 4, "darkwood")
    return m, deco, pts


# == bridges ======================================================================================================
def covered_bridge(x, z0, z1, y, w):
    """-> (solid, decoration)"""
    m, deco = Mesh(), Mesh()
    a, e = w / 2, w / 2 + 40
    for s0, s1 in ((z0 - 90, z0 + 170), (z1 - 170, z1 + 90)):
        m += box(x - a - 90, -160, s0, x + a + 90, y - 6, s1, {"side": "drystone", "top": "stone"}, skip=("bottom",))
    zc = (z0 + z1) / 2
    m += prism([(x - 330, zc), (x - 230, zc - 90), (x + 230, zc - 90), (x + 330, zc), (x + 230, zc + 90), (x - 230, zc + 90)], -460, y - 90, {"side": "drystone", "top": "stone"}, bottom=False)
    m += box(x - e, y - 60, z0, x + e, y, z1, {"top": "deck_close", "side": "beam", "bottom": "dark"})
    for s in (-1, 1):
        deco += beam((x + s * (a - 60), y - 84, z0), (x + s * (a - 60), y - 84, z1), 56, "darkwood")
        xw = x + s * (a + 8)
        m += box(xw - 16, y, z0, xw + 16, y + 118, z1, "redboards", skip=("bottom",)) + box(xw - 26, y + 118, z0, xw + 26, y + 142, z1, "white")
        m += box(xw - 20, y + 372, z0, xw + 20, y + 452, z1, "redboards")
        n = 6
        for i in range(n + 1):
            z = lerp(z0 + 24, z1 - 24, i / n)
            m += box(xw - 24, y + 142, z - 24, xw + 24, y + 372, z + 24, "white", skip=("top", "bottom"))
            if i < n:
                q = lerp(z0 + 24, z1 - 24, (i + 1) / n)
                deco += beam((xw, y + 142, z), (xw, y + 372, q), 16, "white") if i % 2 == 0 else beam((xw, y + 372, z), (xw, y + 142, q), 16, "white")
    yr, ye, o = y + 640, y + 425, a + 120
    zo0, zo1 = z0 - 70, z1 + 70
    m += slab([(x - o, ye, zo1), (x, yr, zo1), (x, yr, zo0), (x - o, ye, zo0)], 34, "roof_red", "white")
    m += slab([(x, yr, zo1), (x + o, ye, zo1), (x + o, ye, zo0), (x, yr, zo0)], 34, "roof_red", "white")
    for z, s in ((z1 + 2, 1), (z0 - 2, -1)):  # gables with an arched portal
        g = []
        half = a - 24
        arc = [(half * math.cos(math.pi * i / 8), y + 262 + 100 * math.sin(math.pi * i / 8)) for i in range(9)]
        out = [(a + 24, y), (a + 24, y + 455), (0, yr - 40), (-a - 24, y + 455), (-a - 24, y)]
        poly = [(-half, y)] + [(-px, py) for px, py in arc][::1]
        # built from vertical slices, so that nothing is concave
        xs = sorted({-a - 24, a + 24, 0} | {px for px, _ in arc})
        top = lambda px: lerp(yr - 36, y + 455, min(1, abs(px) / (a + 24)))
        def low(px):
            return y if abs(px) >= half - .1 else y + 262 + 100 * math.sin(math.acos(max(-1, min(1, px / half))))
        for p, q in zip(xs, xs[1:]):
            mid = (p + q) / 2
            lp, lq = (y, y) if abs(mid) > half else (max(low(p), y + 262), max(low(q), y + 262))
            for sgn, dz in ((s, 14 * s), (-s, -14 * s)):
                f = [(x + p, lp, z + dz), (x + q, lq, z + dz), (x + q, top(q), z + dz), (x + p, top(p), z + dz)]
                g.append(f if sgn > 0 else f[::-1])
            f = [(x + p, lp, z + 14), (x + p, lp, z - 14), (x + q, lq, z - 14), (x + q, lq, z + 14)]
            if abs(mid) < half:
                m.face(*f, mat="white")
        for f in g:
            m.face(*f, mat="redboards")
        m += box(x - half - 24, y, z - 24, x - half, y + 270, z + 24, "white", skip=("bottom",)) + box(x + half, y, z - 24, x + half + 24, y + 270, z + 24, "white", skip=("bottom",))
    for z in (lerp(z0, z1, .28), lerp(z0, z1, .72)):  # tie beams with a lamp
        m += box(x - a, y + 392, z - 26, x + a, y + 440, z + 26, "darkwood")
        deco += cbox(x, y + 300, z, 40, 56, 40, "lamp") + cbox(x, y + 356, z, 58, 12, 58, "iron") + cbox(x, y + 366, z, 8, 30, 8, "iron")
    return m, deco


def plank_bridge(x0, x1, z, y, w=300):
    m, deco, col = Mesh(), Mesh(), Mesh()
    n = 6
    P = [(lerp(x0, x1, i / n), y + 46 * math.sin(math.pi * i / n), z) for i in range(n + 1)]
    m += road(P, w, {"top": "gangway", "side": "beam", "bottom": "dark"}, 40)
    for s in (-1, 1):
        v, c = rail([(p[0], p[1], z + s * (w / 2 - 14)) for p in P], h=110, t=34)
        deco += v
        col += c
        for i in (2, 4):
            m += box(P[i][0] - 30, -430, z + s * (w / 2 - 40) - 30, P[i][0] + 30, P[i][1] - 30, z + s * (w / 2 - 40) + 30, "bark", skip=("top", "bottom"))
    for i in (2, 4):
        deco += beam((P[i][0], 60, z - 120), (P[i][0], P[i][1] - 50, z + 120), 26, "darkwood") + beam((P[i][0], 60, z + 120), (P[i][0], P[i][1] - 50, z - 120), 26, "darkwood")
    return m, deco, col


def stone_bridge(x, z0, z1, y, w=330):
    """Two arches of field stone, with parapets."""
    l = z1 - z0
    hump = lambda t: y + 70 * math.sin(math.pi * t)
    n = 4
    out = Mesh()
    r, piers = l * .185, (.27, .73)
    def under(t):
        for c in piers:
            d = abs(t - c) * l
            if d < r:
                return max(-460, 120 - 150 + 150 * math.sqrt(1 - (d / r) ** 2))
        return -460
    ts = sorted({i / n for i in range(n + 1)} | {c + s * r * k / l for c in piers for s in (-1, 1) for k in (1, .86, .5)} | set(piers))
    for a, b in zip(ts, ts[1:]):
        if b - a < 1e-6:
            continue
        e = (b - a) * 1e-4
        za, zb, ua, ub = z0 + l * a, z0 + l * b, under(a + e), under(b - e)
        for s in (1, -1):
            X = x + s * w / 2
            f = [(X, ua, zb if False else za), (X, ub, zb), (X, hump(b) + 62, zb), (X, hump(a) + 62, za)]
            out.face(*(f[::-1] if s > 0 else f), mat="drystone", uv=[(p[2], p[1]) for p in (f[::-1] if s > 0 else f)])
            Xi = x + s * (w / 2 - 44)
            g = [(Xi, hump(a), za), (Xi, hump(b), zb), (Xi, hump(b) + 62, zb), (Xi, hump(a) + 62, za)]
            out.face(*(g if s > 0 else g[::-1]), mat="drystone")
            t = [(X, hump(a) + 62, za), (X, hump(b) + 62, zb), (Xi, hump(b) + 62, zb), (Xi, hump(a) + 62, za)]
            out.face(*(t[::-1] if s < 0 else t), mat="stone")
        out.face((x - w / 2 + 44, hump(b), zb), (x + w / 2 - 44, hump(b), zb), (x + w / 2 - 44, hump(a), za), (x - w / 2 + 44, hump(a), za), mat="cobble")
        out.face((x - w / 2, ua, za), (x + w / 2, ua, za), (x + w / 2, ub, zb), (x - w / 2, ub, zb), mat="drystone")
    for c in piers:  # the straight sides of the openings
        for s in (-1, 1):
            z = z0 + l * c + s * r
            f = [(x - w / 2, -460, z), (x + w / 2, -460, z), (x + w / 2, -30, z), (x - w / 2, -30, z)]
            out.face(*(f if s < 0 else f[::-1]), mat="drystone")
    for t, s in ((0, -1), (1, 1)):  # ends of the parapets
        z = z0 + l * t
        for q in (-1, 1):
            xa, xb = sorted((x + q * w / 2, x + q * (w / 2 - 44)))
            f = [(xa, y - 200, z), (xb, y - 200, z), (xb, y + 62, z), (xa, y + 62, z)]
            out.face(*(f if s > 0 else f[::-1]), mat="drystone")
    return out


# == the barn =====================================================================================================
def barn(w, d, wall=640, knee=1010, ridge=1235):
    """Ridge along z, doors in both gables. -> (solid, decoration)"""
    a, b, k = w / 2, d / 2, 430
    m, deco = Mesh(), Mesh()
    m += box(-a, -40, -b, a, 50, b, "drystone", skip=("bottom", "top"))
    m += box(-a + 6, 50, -b + 6, a - 6, wall, b - 6, "redboards", skip=("bottom", "top"))
    o, zo = 66, b + 80
    lo = wall - (knee - wall) / (a - k) * o * .8
    for s in (1, -1):
        f = [(-a - o, lo, zo), (-k, knee, zo), (-k, knee, -zo), (-a - o, lo, -zo)]
        g = [(-k, knee, zo), (0, ridge, zo), (0, ridge, -zo), (-k, knee, -zo)]
        fl = lambda q: q if s > 0 else [(-x, y, z) for x, y, z in q][::-1]
        m += slab(fl(f), 36, "roof_barn", "white") + slab(fl(g), 36, "roof_barn", "white")
        z = s * (b - 6)
        q = [(-a + 6, wall - 60), (a - 6, wall - 60), (a - 6, wall), (k, knee - 20), (0, ridge - 24), (-k, knee - 20), (-a + 6, wall)]
        q = [(x, y, z) for x, y in q]
        m.face(*(q if s > 0 else q[::-1]), mat="redboards")
        n = lambda q: q.rot_y(0 if s > 0 else 180)
        deco += n(opening(560, 480, "barn_door", 30).move(0, 250, b - 4))
        deco += n(quad((-130, 660, b + 9), (130, 660, b + 9), (130, 900, b + 9), (-130, 900, b + 9), "black") + frame(260, 240, 28).move(0, 780, b - 4))
        deco += n(cube_bale(-40, 660, b - 40, 170, 130, 150)[1] + beam((0, 980, b - 40), (0, 980, b + 260), 40, "darkwood") + beam((0, 970, b + 220), (0, 800, b + 220), 10, "rope"))
        for x in (-460, 460):
            deco += n(opening(150, 170, "window").move(x, 330, b - 4))
        for x in (-a + 14, a - 14):  # white corner boards
            m += cbox(x, 0, s * (b - 12), 40, wall - 20, 40, "white", skip=("top", "bottom"))
    for z in (-520, 0, 520):
        deco += opening(150, 170, "window").rot_y(90).move(a - 4, 380, z)
    return m, deco


def silo(r=330, h=1420):
    """-> (nothing, picture, collision)"""
    m = lathe([(r + 26, -40), (r + 26, 60), (r, 64), (r, h)], 12, ["drystone", "stone", "silo"], smooth=True)
    for k in (.3, .62):
        m += lathe([(r + 4, h * k), (r + 10, h * k + 30)], 12, "iron", smooth=True)
    m += lathe([(r - 4, h - 16), (r + 40, h - 16), (r + 40, h + 20), (r * .86, h + 170), (r * .5, h + 270), (110, h + 296)], 12, ["dark", "beam", "roof_blue", "roof_blue", "roof_blue"], smooth=True) + disc(0, h + 296, 0, 110, 12, "deck")
    x = -r - 62
    m += Mesh().face((x, -20, -52), (x, -20, 52), (x, h + 60, 52), (x, h + 60, -52), mat="ladder", uv=[(0, 0), (1, 0), (1, 10), (0, 10)]).two_sided()
    col = lathe([(r + 26, -40), (r, 64), (r, h - 16), (r + 40, h - 16), (r + 40, h + 20), (r * .86, h + 170), (r * .5, h + 270), (110, h + 296)], 8, "roof_blue", start=22.5) + disc(0, h + 296, 0, 110, 8, "deck")
    return Mesh(), m, col


def cart(x, y, z, yaw=0, load="pumpkin"):
    m = cbox(0, 130, 0, 420, 30, 220, "planks") + box(-210, 160, -110, 210, 230, -96, "planks") + box(-210, 160, 96, 210, 230, 110, "planks") + box(196, 160, -96, 210, 230, 96, "planks")
    m += beam((-210, 145, 60), (-470, 40, 40), 26, "darkwood", caps=True) + beam((-210, 145, -60), (-470, 40, -40), 26, "darkwood", caps=True) + beam((30, 112, -130), (30, 112, 130), 24, "darkwood")
    for s in (-1, 1):
        m += picture(30, 112, s * 132, 226, 226, "cartwheel").two_sided()
    if load == "pumpkin":
        for px, pz, r in ((-110, -26, 70), (20, 30, 82), (128, -24, 72), (-40, 62, 50)):
            m += pumpkin(px, 156, pz, r, px * 3, ribs=7, rows=3, stem=r > 60)
    elif load == "hay":
        m += sphere(0, 170, 0, 200, 10, 4, "hay_top", 130, lo=0).scale(1, 1, .55)
    col = cbox(0, 0, 0, 420, 235 if load != "hay" else 280, 260, "wood", skip=("bottom",))
    return tuple(q.rot_y(yaw).move(x, y, z) for q in (Mesh(), m, col))


def scarecrow(h=1.0, yaw=0):
    """About 640 tall."""
    m = cbox(0, -40, 0, 44, 520, 40, "bark") + beam((-250, 372, 0), (250, 372, 0), 34, "bark")
    shirt = lathe([(150, 170), (128, 250), (112, 330), (60, 420)], 7, "patchwork", smooth=True).scale(1, 1, .62)
    m += shirt
    for s in (-1, 1):
        sleeve = lathe([(58, 60), (50, 150), (72, 214)], 6, "patchwork", smooth=True).rot_z(-90 * s).move(0, 380, 0)
        m += sleeve
        for k in range(3):  # straw hands
            a = math.radians(-46 + 46 * k)
            m += beam((s * 205, 380, 0), (s * (290 + 6 * k), 380 + 74 * math.sin(a), 34 * math.cos(a * 2)), 12, "straw_plain")
    for k in range(5):
        a = TAU * k / 5
        m += beam((90 * math.sin(a), 190, 60 * math.cos(a)), (150 * math.sin(a), 110, 96 * math.cos(a)), 13, "straw_plain")
    m += pumpkin(0, 412, 0, 104, 0, .84, 9, False, 3)
    m += Mesh().face((-74, 425, 99), (74, 425, 99), (74, 556, 92), (-74, 556, 92), mat="scareface", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    m += lathe([(210, 552), (196, 566), (92, 580), (78, 650), (16, 706)], 8, ["straw_plain", "straw_plain", "red", "straw_plain"], smooth=False) + lathe([(92, 572), (210, 552)], 8, "straw_dark", smooth=False)
    m += cbox(150, 402, 0, 60, 46, 90, "black") + cone(185, 440, 0, 20, 40, 5, "brass").rot_z(-60, 185, 440)  # a crow on the arm
    return m.scale(h).rot_y(yaw)


# == balloon ======================================================================================================
def balloon():
    """The floor of the basket is y = 0. -> (picture, collision: basket)"""
    m = Mesh()
    b, h, t = 190, 120, 20
    m += box(-b, -26, -b, b, 0, b, {"top": "deck", "side": "beam", "bottom": "dark"})
    walls = box(-b, 0, -b, b, h, -b + t, "wicker") + box(-b, 0, -b + t, -b + t, h, b, "wicker") + box(b - t, 0, -b + t, b, h, b, "wicker")
    m += walls  # the front stays open to step in
    for p, q in (((-b, h, -b), (b, h, -b)), ((-b, h, -b), (-b, h, b)), ((b, h, -b), (b, h, b))):
        m += beam(p, q, 26, "red")
    ring_y, n = 560, 16
    for sx in (-1, 1):
        for sz in (-1, 1):
            m += beam((sx * (b - 8), h if sz < 0 else 0, sz * (b - 8)), (sx * 150, ring_y, sz * 150), 12, "rope")
    m += lathe([(196, ring_y - 14), (224, ring_y - 14), (224, ring_y + 14), (196, ring_y + 14), (196, ring_y - 14)], 12, "darkwood", smooth=False)
    m += cylinder(0, 430, 0, 34, 60, 8, "iron", 48) + beam((-150, 470, 0), (150, 470, 0), 14, "iron")
    prof = [(196, ring_y + 10), (330, 720), (520, 920), (620, 1130), (640, 1300), (580, 1500), (430, 1670), (230, 1775), (0, 1810)]
    out = lathe(prof, n, "balloon", smooth=True)
    for i, f in enumerate(out.faces):
        pass
    k = len(prof) - 1
    for i in range(n):
        for j in range(k):
            f = out.faces[i * k + j]
            u0 = (i % 2) * .5
            uv = [(u0, 0), (u0 + .5, 0), (u0 + .5, 1), (u0, 1)]
            f.uv = uv if len(f.pts) == 4 else uv[:2] + [(u0 + .25, 1)]
            f.mat = "balloon" if j not in (4,) else "balloon_band"
    m += out + lathe([(0, 640), (330, 721)], n, "dark", smooth=True)  # dark mouth
    m += lathe([(646, 1290), (654, 1300), (648, 1312)], n, "brass")
    col = box(-b, -26, -b, b, 0, b, "wood") + walls
    return m, col


# == plants =======================================================================================================
def mushroom(x, y, z, r=70, h=110, mat="red", yaw=0):
    m = lathe([(r * .34, -10), (r * .28, h * .92)], 6, "mush_stem", smooth=True)
    n, prof = 8, [(r * .3, h * .90), (r, h * .86), (r * .80, h * 1.26), (r * .34, h * 1.48)]
    m += lathe(prof[:2], n, "mush_stem", smooth=True)
    for i in range(n):
        a0, a1 = yaw + TAU * i / n, yaw + TAU * (i + 1) / n
        for (r0, y0), (r1, y1) in zip(prof[1:], prof[2:]):
            m.face(*[(q * math.sin(a), k, q * math.cos(a)) for q, k, a in ((r0, y0, a0), (r0, y0, a1), (r1, y1, a1), (r1, y1, a0))], mat="mush_" + mat,
                   uv=[(i / 4, (y0 - h * .86) / h), ((i + 1) / 4, (y0 - h * .86) / h), ((i + 1) / 4, (y1 - h * .86) / h), (i / 4, (y1 - h * .86) / h)], smooth=True)
    top = [(r * .34 * math.sin(yaw + TAU * i / n), h * 1.48, r * .34 * math.cos(yaw + TAU * i / n)) for i in range(n)]
    m.face(*top, mat="mush_" + mat, uv=[(.02 * p[0] / r, .02 * p[2] / r) for p in top], smooth=True)
    return m.move(x, y, z)


def old_stone(r, h, seed=4):
    """A lonely pillar of rock with ledges; flat on top. y = 0 is the ground."""
    rnd = random.Random(seed)
    n, rows = 12, 8
    ph = [rnd.random() * TAU for _ in range(3)]
    def rad(i, j):
        t = j / rows
        a = TAU * i / n
        base = r * (1.55 - .95 * min(1, t * 1.5) ** .8 + .40 * max(0, t - .7) / .3)
        return base * (1 + .13 * math.sin(3 * a + ph[0] + t * 1.6) + .08 * math.sin(5 * a + ph[1])) * (1 + (.05 if j % 2 else -.03))
    P = [[(rad(i, j) * math.sin(TAU * i / n), -80 + (h + 80) * j / rows, rad(i, j) * math.cos(TAU * i / n)) for i in range(n)] for j in range(rows + 1)]
    out = Mesh()
    for j in range(rows):
        for i in range(n):
            q = (i + 1) % n
            u0, u1 = r * TAU * i / n, r * TAU * (i + 1) / n
            out.face(P[j][i], P[j][q], P[j + 1][q], P[j + 1][i], mat="cliff", smooth=True, uv=[(u0, P[j][i][1]), (u1, P[j][q][1]), (u1, P[j + 1][q][1]), (u0, P[j + 1][i][1])])
    out.face(*P[-1], mat="litter")
    fr = Mesh()
    run = 0
    for i in range(n):
        a, b = P[-1][i], P[-1][(i + 1) % n]
        c = lambda p: (p[0] * 1.02, p[1], p[2] * 1.02)
        l = math.dist(a, b)
        A, B = c(a), c(b)
        fr.face((A[0], h - 100, A[2]), (B[0], h - 100, B[2]), (B[0], h + 3, B[2]), (A[0], h + 3, A[2]), mat="fringe", uv=[(run, 3), (run + l, 3), (run + l, 92), (run, 92)])
        run += l
    return out, fr


def well(x, y, z, yaw=0):
    m = lathe([(120, -20), (120, 92), (84, 92), (84, -60)], 10, ["drystone", "stone", "black"], smooth=True) + disc(0, 6, 0, 84, 10, "well_water")
    for s in (-1, 1):
        m += cbox(s * 104, 80, 0, 26, 230, 26, "darkwood")
    m += slab([(-170, 280, 110), (170, 280, 110), (170, 372, 0), (-170, 372, 0)], 14, "roof_red", "beam") + slab([(170, 280, -110), (-170, 280, -110), (-170, 372, 0), (170, 372, 0)], 14, "roof_red", "beam")
    m += cylinder(0, 0, 0, 20, 208, 8, "bark").rot_z(-90).move(-104, 236, 0) + cylinder(20, 122, 0, 30, 44, 8, "planks", 36) + beam((20, 166, 0), (20, 236, 0), 8, "rope")
    return m.rot_y(yaw).move(x, y, z)


def log(x, y, z, l=520, r=120, yaw=0):
    """Hollow fallen trunk, lying along z before yaw."""
    n = 10
    m = lathe([(r, -l / 2), (r, l / 2), (r * .80, l / 2), (r * .80, -l / 2), (r, -l / 2)], n, ["bark", "endgrain_plain", "dark", "endgrain_plain"], smooth=True).rot_x(90)
    m += beam((r * .6, r * .5, 60), (r * 1.8, r * 1.2, 100), 50, "bark")
    return m.rot_y(yaw).move(x, y + r * .8, z)


def pillar(x, y, z, h=250):
    """Gate pillar of field stone with a lamp on top. -> (nothing, picture, collision)"""
    m = cbox(x, y - 60, z, 130, h + 60, 130, "drystone", skip=("bottom", "top")) + bevel_box(x, y + h, z, 170, 34, 170, 10, "stone")
    m += cbox(x, y + h + 34, z, 62, 80, 62, "lamp", skip=("bottom", "top")) + lathe([(66, 0), (8, 52)], 4, "iron", smooth=False, start=45).move(x, y + h + 114, z) + cbox(x, y + h + 34, z, 78, 10, 78, "iron")
    return Mesh(), m, cbox(x, y - 60, z, 150, h + 94, 150, "drystone")


def name_board(x, y, z, yaw=0, deep=30):
    """The board with the name of the valley, with a little roof. -> (nothing, picture, collision)"""
    m = Mesh()
    for s in (-1, 1):
        m += cbox(s * 250, -deep, 0, 46, 390 + deep, 46, "bark")
    m += picture(0, 268, 21, 560, 140, "sign") + box(-290, 188, -18, 290, 348, 18, "beam")
    m += slab([(-340, 372, 74), (340, 372, 74), (340, 446, 0), (-340, 446, 0)], 14, "roof_red", "white") + slab([(340, 372, -74), (-340, 372, -74), (-340, 446, 0), (340, 446, 0)], 14, "roof_red", "white")
    c = box(-290, -deep, -30, 290, 440, 30, "beam")
    return Mesh(), m.rot_y(yaw).move(x, y, z), c.rot_y(yaw).move(x, y, z)


def dock(l=520, w=220):
    """Jetty towards +z from the shore, deck at y = 60."""
    m = box(-w / 2, 24, 0, w / 2, 60, l, {"top": "deck", "side": "beam", "bottom": "dark"})
    for z in (60, l - 40):
        for s in (-1, 1):
            m += cbox(s * w / 2, -330, z, 44, 440, 44, "bark", skip=("bottom",))
    return m


def boat(yaw=0):
    """Rowing boat; the water is y = 0."""
    n = 6
    keel, side = [], []
    out = Mesh()
    sec = lambda t: (95 * math.sin(math.pi * min(1, max(0, .10 + t * .82))) ** .7, 60 + 34 * abs(2 * t - 1) ** 2, -26 + 34 * abs(2 * t - 1) ** 3)
    for i in range(n):
        a, b = i / n, (i + 1) / n
        za, zb = -220 + 440 * a, -220 + 440 * b
        (wa, ta, ka), (wb, tb, kb) = sec(a), sec(b)
        for s in (1, -1):
            o = [(s * wa, ta, za), (s * wa * .6, ka, za), (s * wb * .6, kb, zb), (s * wb, tb, zb)]
            out.face(*(o[::-1] if s < 0 else o)[::-1], mat="boat")
            i_ = [(x * .9, y + 2, z) for x, y, z in o]
            out.face(*(o if False else (i_[::-1] if s > 0 else i_))[::-1], mat="planks")
        out.face((-wa * .54, ka + 3, za), (-wb * .54, kb + 3, zb), (wb * .54, kb + 3, zb), (wa * .54, ka + 3, za), mat="planks")
    out += box(-86, 40, -60, 86, 52, -10, "wood") + box(-86, 40, 70, 86, 52, 120, "wood")
    return out.rot_y(yaw)


# == the works inside the windmill ================================================================================
def gear(r, h, teeth=20, tooth=70, width=None, hub=90):
    """Wooden gear lying flat, its top at y = 0. -> (picture, collision)"""
    n = teeth
    m = Mesh()
    ring_ = circle(0, 0, r, n)
    top = [(x, 0, z) for x, z in ring_]
    m.face(*top, mat="gearface", uv=[(.5 + x / r / 2.02, .5 - z / r / 2.02) for x, z in ring_])
    m.face(*[(x, -h, z) for x, z in ring_[::-1]], mat="gearface", uv=[(.5 + x / r / 2.02, .5 - z / r / 2.02) for x, z in ring_[::-1]])
    m += lathe([(r, -h), (r, 0)], n, "beam", smooth=False)
    w = width or TAU * r / n * .42
    for k in range(n):
        m += box(-w / 2, -h * .86, r - 12, w / 2, -h * .14, r + tooth, "gear_wood", skip=("back",)).rot_y(360 * (k + .5) / n)
    m += cylinder(0, -h - 30, 0, hub, h + 60, 8, {"top": "iron", "side": "iron"})
    c = lathe([(r + tooth * .45, -h), (r + tooth * .45, 0)], 12, "gear_wood", smooth=False) + disc(0, 0, 0, r + tooth * .45, 12, "gear_wood") + disc(0, -h, 0, r + tooth * .45, 12, "gear_wood").flip()
    return m, c


def runner_stone(r=400, h=100):
    """The upper millstone, its top at y = 0. -> (picture, collision)"""
    n = 16
    ring_ = circle(0, 0, r, n)
    m = lathe([(r, -h), (r, -16), (r - 18, 0)], n, "stone", smooth=True)
    m.face(*[(x * (r - 18) / r, 0, z * (r - 18) / r) for x, z in ring_], mat="millstone", uv=[(.5 + x / r / 2.02, .5 - z / r / 2.02) for x, z in ring_])
    m += lathe([(r + 3, -h * .72), (r + 8, -h * .5), (r + 3, -h * .28)], n, "iron", smooth=True)
    return m, cylinder(0, -h, 0, r, h, 10, "stone")


def hoist(rope=1900, w=340):
    """Pallet with a sack slung under it; its top is y = 0, the rope goes up. -> (picture, collision)"""
    m = cbox(0, -34, 0, w, 34, w, {"top": "deck", "side": "beam", "bottom": "dark"})
    a = w / 2 - 14
    for x in (-a, a):
        for z in (-a, a):
            m += beam((x, 0, z), (0, 330, 0), 9, "rope")
    m += beam((0, 330, 0), (0, rope, 0), 14, "rope") + cbox(0, 306, 0, 40, 44, 40, "iron")
    m += sack(0, -200, 0, 1.45)[1] + beam((0, -40, 0), (0, -10, 0), 20, "rope")
    return m, cbox(0, -34, 0, w, 34, w, "deck")


def maze_gate(w=430, h=330):
    """Farm gate that closes a passage of the maze: along x, foot at y = 0. -> (picture, collision)"""
    m = Mesh()
    for y in (20, 120, 220):
        m += box(-w / 2, y, -14, w / 2, y + 62, 14, "redboards", skip=())
    for x in (-w / 2 + 24, 0, w / 2 - 24):
        m += box(x - 24, 0, -24, x + 24, h, 24, "white", skip=("bottom",))
    for s in (-1, 1):
        m += beam((-w / 2 + 40, 40, s * 20), (w / 2 - 40, h - 60, s * 20), 26, "white", 14)
    m += box(-60, 226, -30, 60, 330, 30, "purple", skip=())
    return m, box(-w / 2, 0, -30, w / 2, h + 330, 30, "wood", skip=("bottom", "top"))


def sector(r0, r1, a0, a1, y, thick=46, mat="deck", n=None, edge="beam", under="dark"):
    """Piece of a ring-shaped floor. Angles in degrees, 0 = +z, 90 = +x."""
    n = n or max(2, round((a1 - a0) / 11.25))
    p = lambda r, k, h: (r * math.sin(math.radians(lerp(a0, a1, k / n))), h, r * math.cos(math.radians(lerp(a0, a1, k / n))))
    m = Mesh()
    lo = y - thick
    for k in range(n):
        m.face(p(r1, k, y), p(r1, k + 1, y), p(r0, k + 1, y), p(r0, k, y), mat=mat)
        m.face(p(r0, k, lo), p(r0, k + 1, lo), p(r1, k + 1, lo), p(r1, k, lo), mat=under)
        m.face(p(r0, k + 1, lo), p(r0, k, lo), p(r0, k, y), p(r0, k + 1, y), mat=edge)
        m.face(p(r1, k, lo), p(r1, k + 1, lo), p(r1, k + 1, y), p(r1, k, y), mat=edge)
    m.face(p(r0, 0, lo), p(r1, 0, lo), p(r1, 0, y), p(r0, 0, y), mat=edge)
    m.face(p(r1, n, lo), p(r0, n, lo), p(r0, n, y), p(r1, n, y), mat=edge)
    return m


def winding_stairs(r0, r1, a0, a1, y0, y1, rise=46):
    """Open treads along a round wall. -> (nothing, picture, collision: a smooth ramp)"""
    n = max(2, round((y1 - y0) / rise))
    m, c = Mesh(), Mesh()
    da = (a1 - a0) / n
    for k in range(n):
        y = lerp(y0, y1, (k + 1) / n)
        m += sector(r0, r1, a0 + da * k - da * .12, a0 + da * (k + 1), y, 30, "deck", 1, "beam", "dark")
    p = lambda r, a, h: (r * math.sin(math.radians(a)), h, r * math.cos(math.radians(a)))
    for a, b, ya, yb in [(lerp(a0, a1, k / 8), lerp(a0, a1, (k + 1) / 8), lerp(y0, y1, k / 8), lerp(y0, y1, (k + 1) / 8)) for k in range(8)]:
        for r in (r0 + 14,):  # the string under the open side
            m.face(p(r, a, ya - 60), p(r, b, yb - 60), p(r, b, yb + 6), p(r, a, ya + 6), mat="darkwood").face(p(r, b, yb - 60), p(r, a, ya - 60), p(r, a, ya + 6), p(r, b, yb + 6), mat="darkwood")
        t = 4
        c.face(p(r0, a, ya + t), p(r1, a, ya + t), p(r1, b, yb + t), p(r0, b, yb + t), mat="deck")
        c.face(p(r1, a, ya - 56), p(r0, a, ya - 56), p(r0, b, yb - 56), p(r1, b, yb - 56), mat="deck")
        c.face(p(r0, b, yb - 56), p(r0, a, ya - 56), p(r0, a, ya + t), p(r0, b, yb + t), mat="deck")
    # both ends reach a little over the landings, so that no gap of a unit is left between the two
    c.face(p(r0, a0 - 1.5, y0 + 4), p(r1, a0 - 1.5, y0 + 4), p(r1, a0, y0 + 4), p(r0, a0, y0 + 4), mat="deck")
    c.face(p(r0, a1, y1 + 4), p(r1, a1, y1 + 4), p(r1, a1 + 1.5, y1 + 4), p(r0, a1 + 1.5, y1 + 4), mat="deck")
    c.face(p(r0, a1, y1 - 56), p(r1, a1, y1 - 56), p(r1, a1, y1 + 4), p(r0, a1, y1 + 4), mat="deck")
    return Mesh(), m, c


def leaf(s=46):
    return Mesh().face((-s, 0, s), (s, 0, s), (s, 0, -s), (-s, 0, -s), mat="leaf", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]).two_sided()
