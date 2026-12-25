"""Area 2: inside the doll's house. x within +-2050, z within +-1400; ground floor at 0, upper floor at 800, attic at 1600.

The hall is in the middle (x -600..600) with the front door in its south wall; parlour east, kitchen west,
bedroom above the parlour, bathroom above the kitchen. Behind the parlour's fireplace a stair climbs between the
walls to the attic: the only way up there."""
import math

from mesh import *  # noqa: F401,F403
from mesh import Mesh, TAU, lerp
import art
import toys
from machines import PORTRAIT, model_id

X, Z = 2050, 1400
F1, F2, F3 = 0, 800, 1600        # floors
C1, C2 = 750, 1550               # ceilings
IN = (600, 700)                  # inner walls
STAIR = (-600, -60, -800, 500)   # hole in the upper floor: x0, x1, z0, z1
HATCH = (1200, 1600, 700, 1100)  # hole in the attic floor
FIRE = (1500, 340, 360)          # fireplace: middle, width, height of the opening
SECRET = (-1900, -1500)          # z of the hidden stair
TABLE = (1380, 420)
EYE = (X, 1240, 350)             # window with the eye


def opening(x0, x1, y0, y1, u0, u1, top, mat):
    """Wall facing +z in the plane z = 0 with a doorway from u0 to u1, given as quads."""
    out = Mesh()
    for a, b, c, d in ((x0, u0, y0, y1), (u1, x1, y0, y1), (u0, u1, top, y1)):
        if b > a and d > c:
            out += quad((a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0), mat)
    return out


def build(L):
    a = L.area(2)
    v, c = Mesh(), Mesh()            # seen and solid
    dw, dh = 320, 440                # doorways

    # -- floors and ceilings --------------------------------------------------------------------------------------
    def slab(x0, x1, z0, z1, y, mat, hole=None, up=True):
        out = Mesh()
        rects = [(x0, x1, z0, z1)]
        if hole:
            a0, a1, b0, b1 = hole
            rects = [r for r in ((x0, x1, z0, b0), (x0, x1, b1, z1), (x0, a0, b0, b1), (a1, x1, b0, b1)) if r[1] > r[0] and r[3] > r[2]]
        for p0, p1, q0, q1 in rects:
            out += quad((p0, y, q1), (p1, y, q1), (p1, y, q0), (p0, y, q0), mat)
        return out if up else out.flip()
    m = 650
    for y, mats in ((F1, ("house_tile", "shelf", "oak")), (F2, ("house_tile_blue", "shelf", "oak"))):
        for (x0, x1), mat in zip(((-X, -m), (-m, m), (m, X)), mats):
            s = slab(x0, x1, -Z, Z, y, mat, STAIR if y == F2 and mat == "shelf" else None)
            v += s
            c += s
    s = slab(-X, X, -Z, Z, F3, "oak_dark", HATCH)
    v += s
    c += s
    s = slab(-X, X, -Z, Z, C1, "house_ceiling", STAIR, False) + slab(-X, X, -Z, Z, C2, "house_ceiling", HATCH, False)
    v += s
    c += s
    for (x0, x1, z0, z1), y0, y1 in ((STAIR, C1, F2), (HATCH, C2, F3)):   # edges of the holes
        s = box(x0, y0, z0, x1, y1, z1, "oak_dark", skip=("top", "bottom")).flip()
        v += s
        c += s

    # -- walls ----------------------------------------------------------------------------------------------------
    papers = {(0, F1): "house_paper_green", (1, F1): "house_paper_rose", (2, F1): "house_paper_gold",
              (0, F2): "house_paper_blue", (1, F2): "house_paper_rose", (2, F2): "house_paper_lilac"}
    rooms = ((-X, -IN[1]), (-IN[0], IN[0]), (IN[1], X))
    fx, fw, fh = FIRE
    for y0, y1 in ((F1, C1), (F2, C2)):
        dz = 700 if y0 == F1 else -1050          # doorways to the side rooms
        for i, (x0, x1) in enumerate(rooms):
            mat = papers[(i, y0)]
            north = opening(x0, x1, y0, y1, fx - fw / 2, fx + fw / 2, y0 + fh, mat) if (i, y0) == (2, F1) else quad((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), mat)
            w = north.move(0, 0, -Z) + quad((-x1, y0, 0), (-x0, y0, 0), (-x0, y1, 0), (-x1, y1, 0), mat).rot_y(180).move(0, 0, Z)
            # west wall of the room faces +x, east wall faces -x
            west = quad((-Z, y0, 0), (Z, y0, 0), (Z, y1, 0), (-Z, y1, 0), mat) if i == 0 else opening(-Z, Z, y0, y1, -dz - dw / 2, -dz + dw / 2, y0 + dh, mat)
            w += west.rot_y(90).move(x0, 0, 0)
            if i < 2:
                w += opening(-Z, Z, y0, y1, dz - dw / 2, dz + dw / 2, y0 + dh, mat).rot_y(270).move(x1, 0, 0)
                c += w
            elif y0 == F1:
                w += quad((-Z, y0, 0), (Z, y0, 0), (Z, y1, 0), (-Z, y1, 0), mat).rot_y(270).move(x1, 0, 0)
                c += w
            else:                                 # the window with the eye: open to look at, solid to walk into
                e = quad((-Z, y0, 0), (Z, y0, 0), (Z, y1, 0), (-Z, y1, 0), mat).rot_y(270).move(x1, 0, 0)
                c += w + e
                ez, r = EYE[2], 190
                w += opening(-Z, Z, y0, y1, ez - r, ez + r, EYE[1] + r, mat).rot_y(270).move(x1, 0, 0)
                w += quad((ez - r, y0, 0), (ez + r, y0, 0), (ez + r, EYE[1] - r, 0), (ez - r, EYE[1] - r, 0), mat).rot_y(270).move(x1, 0, 0)
            v += w
        for s in (-1, 1):                         # doorways: reveal and frame
            x0, x1 = sorted((s * IN[0], s * IN[1]))
            r = quad((x0, y0, dz - dw / 2), (x0, y0 + dh, dz - dw / 2), (x1, y0 + dh, dz - dw / 2), (x1, y0, dz - dw / 2), "trim").flip()
            r += quad((x0, y0, dz + dw / 2), (x0, y0 + dh, dz + dw / 2), (x1, y0 + dh, dz + dw / 2), (x1, y0, dz + dw / 2), "trim")
            r += quad((x0, y0 + dh, dz - dw / 2), (x0, y0 + dh, dz + dw / 2), (x1, y0 + dh, dz + dw / 2), (x1, y0 + dh, dz - dw / 2), "trim")
            for f in r.faces:                     # they all look into the opening
                mid = [sum(p[k] for p in f.pts) / 4 for k in range(3)]
                to = ((x0 + x1) / 2 - mid[0], y0 + dh / 2 - mid[1], dz - mid[2])
                if dot(polygon_normal(f.pts), to) < 0:
                    f.pts.reverse()
                    f.uv = f.uv[::-1] if f.uv else f.uv
            v += r
            c += r
            for x in (x0 - 12, x1):
                for z0, z1, ya, yb in ((dz - dw / 2 - 40, dz - dw / 2, y0, y0 + dh + 40), (dz + dw / 2, dz + dw / 2 + 40, y0, y0 + dh + 40), (dz - dw / 2, dz + dw / 2, y0 + dh, y0 + dh + 40)):
                    v += box(x, ya, z0, x + 12, yb, z1, "trim")
        for x0, x1 in rooms:                      # skirting along the north and south walls
            for z0, z1, sk in ((-Z, -Z + 14, "back"), (Z - 14, Z, "front")):
                if (y0, z0) == (F1, -Z) and x0 > 0:
                    v += box(x0, y0, z0, fx - fw / 2 - 90, y0 + 44, z1, "trim", skip=(sk, "bottom")) + box(fx + fw / 2 + 90, y0, z0, x1, y0 + 44, z1, "trim", skip=(sk, "bottom"))
                else:
                    v += box(x0, y0, z0, x1, y0 + 44, z1, "trim", skip=(sk, "bottom"))
        # panels to Mario's shoulders under the paper, all round
        for i, (x0, x1) in enumerate(rooms):
            col_ = ("paint_teal", "oak", "paint_cream", "paint_cream", "oak", "paint_teal")[i + (3 if y0 else 0)]
            gaps = {"n": (fx - fw / 2 - 90, fx + fw / 2 + 90) if (i, y0) == (2, F1) else None, "s": (-160, 160) if (i, y0) == (1, F1) else None,
                    "w": None if i == 0 else (dz - dw / 2 - 40, dz + dw / 2 + 40), "e": None if i == 2 else (dz - dw / 2 - 40, dz + dw / 2 + 40)}
            for side, (p, q) in {"n": (x0, x1), "s": (x0, x1), "w": (-Z, Z), "e": (-Z, Z)}.items():
                spans = [(p, q)] if gaps[side] is None else [(p, gaps[side][0]), (gaps[side][1], q)]
                for u0, u1 in spans:
                    n = max(1, round((u1 - u0) / 190))
                    m = Mesh()
                    for k in range(n):
                        a0, a1 = lerp(u0, u1, k / n), lerp(u0, u1, (k + 1) / n)
                        m += quad((a0, 40, 5), (a1, 40, 5), (a1, 206, 5), (a0, 206, 5), col_) + quad((a0 + 26, 72, 7), (a1 - 26, 72, 7), (a1 - 26, 178, 7), (a0 + 26, 178, 7), "panel_shade")
                        m += quad((a0 + 33, 78, 8), (a1 - 27, 78, 8), (a1 - 27, 171, 8), (a0 + 33, 171, 8), col_)
                    m += box(u0, 204, 0, u1, 222, 18, "trim", skip=("back", "left", "right"))
                    if side == "n":
                        v += m.move(0, y0, -Z)
                    elif side == "s":
                        v += m.move(-(u0 + u1) / 2, 0, 0).rot_y(180).move((u0 + u1) / 2, y0, Z)
                    elif side == "w":
                        v += m.move(-(u0 + u1) / 2, 0, 0).rot_y(90).move(x0, y0, (u0 + u1) / 2)
                    else:
                        v += m.move(-(u0 + u1) / 2, 0, 0).rot_y(270).move(x1, y0, (u0 + u1) / 2)
    a.add("house_walls", v, col=False)
    # the walls go on between a ceiling and the floor above, or Mario grabs that floor through the ceiling
    for y0, y1 in ((C1, F2), (C2, F3)):
        for x0, x1 in rooms:
            c += box(x0, y0 - 5, -Z, x1, y1 + 5, Z, skip=("top", "bottom")).flip()
    a.collision("house_walls_col", c)

    stairs_(L, a)
    attic(L, a)
    hall(L, a)
    parlour(L, a)
    kitchen(L, a)
    bedroom(L, a)
    bathroom(L, a)
    things(L, a)

    # half dark: a lamp in every room, the rest is left to the imagination
    for g in a.parts:
        if g.vis:
            g.mesh.paint(col=lambda p: (0.62, 0.55, 0.74))
    warm = (1.0, 0.70, 0.36)
    a.light(0, 640, 900, warm, 1700, 1.5)
    a.light(TABLE[0], 610, TABLE[1], warm, 1800, 1.6)
    a.light(fx, 170, -Z + 60, (1.0, 0.45, 0.15), 1000, 1.1)
    a.light(-1350, 640, 0, warm, 1700, 1.4)
    a.light(150, 1440, -1000, warm, 1500, 1.2)
    a.light(1250, 1220, -950, (1.0, 0.62, 0.4), 1500, 1.3)
    a.light(-1400, 1440, 200, (0.6, 0.85, 1.0), 1700, 1.3)
    a.light(-1300, 2150, 300, (0.55, 0.7, 1.0), 1900, 1.2)
    a.light(400, 900, -1700, (0.9, 0.5, 1.0), 1500, 0.8, False)
    a.camera("CAMERA_MODE_CLOSE", focus=(0, 0, 0), near=60, far=12000)
    a.sky((0.05, 0.03, 0.09))
    return a


def stairs_(L, a):
    x0, x1, z0, z1 = STAIR
    n, out = 16, Mesh()
    for i in range(n):
        y, za, zb = F2 * (i + 1) / n, lerp(z1, z0, i / n), lerp(z1, z0, (i + 1) / n)
        out += quad((x0, y, za), (x1, y, za), (x1, y, zb), (x0, y, zb), "cloth_red")
        out += quad((x0, y - F2 / n, za), (x1, y - F2 / n, za), (x1, y, za), (x0, y, za), "oak")
        out += quad((x1, 0, za), (x1, 0, zb), (x1, y, zb), (x1, y, za), "oak_v")
        if i % 2 == 0:
            out += box(x1 - 22, y, (za + zb) / 2 - 11, x1, y + 130, (za + zb) / 2 + 11, "trim", skip=("top", "bottom"))
    # hand rail and the railing round the hole upstairs
    out += sweep([(-16, -10), (16, -10), (16, 10), (-16, 10)], [(x1 - 11, 185, z1 - 40), (x1 - 11, F2 + 145, z0 + 20)], "oak_dark", caps=True)
    rail = Mesh()
    for z in range(z0 + 40, z1, 90):
        rail += box(x1 + 14, F2, z - 9, x1 + 32, F2 + 130, z + 9, "trim", skip=("top", "bottom"))
    for x in range(x0 + 50, x1, 90):
        rail += box(x - 9, F2, z1 + 14, x + 9, F2 + 130, z1 + 32, "trim", skip=("top", "bottom"))
    rail += box(x1 + 6, F2 + 130, z0, x1 + 40, F2 + 152, z1 + 40, "oak_dark") + box(x0, F2 + 130, z1 + 6, x1 + 6, F2 + 152, z1 + 40, "oak_dark")
    a.add("stairs", out + rail, col=False)
    c = Mesh().face((x0, 0, z1), (x1, 0, z1), (x1, F2, z0), (x0, F2, z0))
    c.face((x1, 0, z1), (x1, 0, z0), (x1, F2, z0))
    c += box(x1, F2, z0, x1 + 50, F2 + 150, z1 + 50) + box(x0, F2, z1, x1, F2 + 150, z1 + 50)
    a.collision("stairs_col", c)
    # the far end of the stairs, seen from the hall below
    back = quad((x1, 0, z0), (x0, 0, z0), (x0, C1, z0), (x1, C1, z0), "oak_v")
    a.add("stairs_back", back)

    # hidden stair behind the fireplace, between the walls
    fx, fw, fh = FIRE
    sz0, sz1 = SECRET
    v, c = Mesh(), Mesh()
    xa, xb = 1200, -1000                      # foot and top of the stair
    w = quad((fx - fw / 2, 0, -Z), (fx - fw / 2, 0, sz1), (fx + fw / 2, 0, sz1), (fx + fw / 2, 0, -Z), "house_brick").flip()
    w += quad((fx - fw / 2, fh, -Z), (fx - fw / 2, fh, sz1), (fx + fw / 2, fh, sz1), (fx + fw / 2, fh, -Z), "house_brick")
    w += quad((fx - fw / 2, 0, sz1), (fx - fw / 2, 0, -Z), (fx - fw / 2, fh, -Z), (fx - fw / 2, fh, sz1), "house_brick").flip()
    w += quad((fx + fw / 2, 0, -Z), (fx + fw / 2, 0, sz1), (fx + fw / 2, fh, sz1), (fx + fw / 2, fh, -Z), "house_brick").flip()
    for f in w.faces:
        mid = [sum(p[k] for p in f.pts) / 4 for k in range(3)]
        if dot(polygon_normal(f.pts), (fx - mid[0], fh / 2 - mid[1], (sz1 - Z) / 2 - mid[2])) < 0:
            f.pts.reverse()
            f.uv = f.uv[::-1] if f.uv else f.uv
    v += w
    c += w
    v += quad((xa, 0, sz1), (X, 0, sz1), (X, 0, sz0), (xa, 0, sz0), "oak_dark")
    c += quad((xa, 0, sz1), (X, 0, sz1), (X, 0, sz0), (xa, 0, sz0))
    n = 32
    for i in range(n):
        y, p, q = F3 * (i + 1) / n, lerp(xa, xb, i / n), lerp(xa, xb, (i + 1) / n)
        v += quad((q, y, sz1), (p, y, sz1), (p, y, sz0), (q, y, sz0), "oak_dark")
        v += quad((p, y - F3 / n, sz1), (p, y - F3 / n, sz0), (p, y, sz0), (p, y, sz1), "oak")
    # 36 degrees: on an ordinary floor he would crawl up at a quarter of his speed
    a.collision("secret_stair_way", Mesh().face((xb, F3, sz1), (xa, 0, sz1), (xa, 0, sz0), (xb, F3, sz0)), "SURFACE_NOT_SLIPPERY")
    # nightlights show the way up
    for x in (950, 250, -450, -1250):
        y = F3 * min(1, (xa - x) / (xa - xb)) + 250
        v += box(x - 34, y, sz0, x + 34, y + 12, sz0 + 62, "brass", skip=("back",)) + cylinder(x, y + 12, sz0 + 34, 17, 40, 7, "paint_cream", bottom=False)
        v += picture(x, y + 74, sz0 + 34, 40, 52, "house_fire")
        a.light(x, y + 110, sz0 + 120, (1.0, 0.62, 0.3), 900, 0.8)
    end = -1500
    v += quad((end, F3, sz1), (xb, F3, sz1), (xb, F3, sz0), (end, F3, sz0), "oak_dark")
    c += quad((end, F3, sz1), (xb, F3, sz1), (xb, F3, sz0), (end, F3, sz0))
    # its walls: bare boards, and a low slanting roof
    top = lambda x: 620 + F3 * min(1.0, max(0.0, (xa - x) / (xa - xb)))
    xs = [end, xb, xb + 550, xb + 1100, xb + 1650, xa, X]
    for p, q in zip(xs, xs[1:]):
        lo = lambda x: max(0.0, top(x) - 620)
        n_ = Mesh().face((p, lo(p) - 2, sz0), (q, lo(q) - 2, sz0), (q, top(q), sz0), (p, top(p), sz0), mat="house_boards")
        s_ = Mesh().face((q, lo(q) - 2, sz1), (p, lo(p) - 2, sz1), (p, top(p), sz1), (q, top(q), sz1), mat="house_boards")
        if p == xa:                            # opening of the fireplace
            s_ = opening(-X, -xa, -2, 620, -fx - fw / 2, -fx + fw / 2, fh, "house_boards").rot_y(180).move(0, 0, sz1)
        if p == end:                           # way out into the attic
            s_ = Mesh().face((q, F3 + 480, sz1), (p, F3 + 480, sz1), (p, top(p), sz1), (q, top(q), sz1), mat="house_boards")
        r_ = Mesh().face((p, top(p), sz0), (q, top(q), sz0), (q, top(q), sz1), (p, top(p), sz1), mat="house_boards")
        v += n_ + s_ + r_
        c += n_ + s_ + r_
    e = quad((X, 0, sz0), (X, 0, sz1), (X, 620, sz1), (X, 620, sz0), "house_boards").flip()
    e2 = quad((end, F3, sz1), (end, F3, sz0), (end, top(end), sz0), (end, top(end), sz1), "house_boards")
    if polygon_normal(e.faces[0].pts)[0] > 0:
        e = e.flip()
    if polygon_normal(e2.faces[0].pts)[0] < 0:
        e2 = e2.flip()
    v += e + e2
    c += e + e2
    # between the stair well (z -1500) and the attic (z -1400)
    g = quad((end, F3, sz1), (xb, F3, sz1), (xb, F3, -Z), (end, F3, -Z), "oak_dark").flip()
    if polygon_normal(g.faces[0].pts)[1] < 0:
        g = g.flip()
    g += quad((end, F3 + 480, sz1), (xb, F3 + 480, sz1), (xb, F3 + 480, -Z), (end, F3 + 480, -Z), "trim")
    if polygon_normal(g.faces[1].pts)[1] > 0:
        g.faces[1].pts.reverse()
    for x, s in ((end, 1), (xb, -1)):
        q = quad((x, F3, sz1), (x, F3, -Z), (x, F3 + 480, -Z), (x, F3 + 480, sz1), "trim")
        g += q if polygon_normal(q.faces[0].pts)[0] * s > 0 else q.flip()
    v += g
    c += g
    a.add("secret_stair", v, col=False, max_edge=600)
    a.collision("secret_stair_col", c)


def attic(L, a):
    eaves, ridge = F3 + 330, 2950
    v = Mesh()
    roof = lambda x: ridge - (ridge - eaves) * abs(x) / X
    for s in (-1, 1):
        q = Mesh().face((s * X, eaves, -Z), (s * X, eaves, Z), (0, ridge, Z), (0, ridge, -Z), mat="house_boards")
        v += q if polygon_normal(q.faces[0].pts)[1] < 0 else q.flip()
        q = Mesh().face((s * X, F3, -Z), (s * X, F3, Z), (s * X, eaves, Z), (s * X, eaves, -Z), mat="house_boards")
        v += q if polygon_normal(q.faces[0].pts)[0] * s < 0 else q.flip()
    south = Mesh().face((-X, F3, Z), (X, F3, Z), (X, eaves, Z), (0, ridge, Z), (-X, eaves, Z), mat="house_boards")
    v += south if polygon_normal(south.faces[0].pts)[2] < 0 else south.flip()
    end, xb = -1500, -1000                    # doorway from the hidden stair
    for poly in ([(-X, F3), (end, F3), (end, roof(end)), (-X, eaves)], [(end, F3 + 480), (xb, F3 + 480), (xb, roof(xb)), (end, roof(end))],
                 [(xb, F3), (X, F3), (X, eaves), (0, ridge), (xb, roof(xb))]):
        q = Mesh().face(*[(x, y, -Z) for x, y in poly], mat="house_boards")
        v += q if polygon_normal(q.faces[0].pts)[2] > 0 else q.flip()
    a.add("attic", v, max_edge=900)
    b, bc = Mesh(), Mesh()
    for z in (-900, 0, 900):                  # beams
        b += box(-X, F3 + 620, z - 30, X, F3 + 680, z + 30, "oak_dark", skip=("left", "right")).warp(lambda p: p)
    b += picture(-300, F3 + 850, Z - 6, 420, 420, "house_moon", yaw=180)
    for x, z, s, ch, col, yaw, y in ((-1700, 900, 260, ["A", "star"], ["red", "blue"], 12, F3), (-1390, 1010, 220, ["M", "moon"], ["green", "yellow"], -20, F3), (-1680, 900, 190, ["U", "ball"], ["purple", "orange"], 30, F3 + 260),
                                     (300, -1150, 240, ["O", "star"], ["blue", "green"], 5, F3), (1750, -900, 240, ["W", "ball"], ["yellow", "red"], -8, F3)):
        b += toys.block(L, s, ch, col, skip=("bottom",)).rot_y(yaw).move(x, y, z)
        bc += toys.solid_block(s).rot_y(yaw).move(x, y, z)
    b += bevel_box(-300, F3, 1080, 620, 230, 340, 26, "paint_teal") + box(-330, F3 + 90, 905, -270, F3 + 170, 912, "brass")
    bc += cbox(-300, F3, 1080, 620, 230, 340)
    for x, z in ((600, 500), (-900, -300)):   # sheeted furniture
        b += lathe([(210, 0), (190, 160), (150, 330), (70, 400), (0, 415)], 9, "sheet", smooth=True).move(x, F3, z)
        bc += cylinder(x, F3, z, 180, 390, 8, None, 90)
    a.add("attic_things", b, col=False, max_edge=1100)
    a.collision("attic_things_col", bc)


def lamp_(x, y, z, drop):
    """Hanging lamp: y is the ceiling."""
    out = cylinder(x, y - drop, z, 5, drop, 5, "black", bottom=False, top=False)
    return out + lathe([(110, y - drop - 60), (40, y - drop + 20)], 10, "lampshade", x, z) + lathe([(40, y - drop + 20), (110, y - drop - 60)], 10, "lampshade", x, z)


def hall(L, a):
    v, c = Mesh(), Mesh()
    v += box(60, 0, -1000, 420, 5, 1180, {"side": "rug_cream", "top": "cloth_purple"}, skip=("bottom",))
    v += lamp_(0, C1, 900, 90) + lamp_(150, C2, -1000, 80)
    # tall clock at the end of the hall: it stopped at bedtime
    v += bevel_box(330, 0, -1290, 230, 90, 190, 12, "oak") + box(245, 90, -1370, 415, 430, -1215, "oak_v", skip=("top", "bottom")) + bevel_box(330, 430, -1290, 240, 210, 190, 14, "oak")
    v += picture(330, 535, -1193, 170, 170, "house_clock") + picture(330, 260, -1213, 90, 260, "house_dark") + sphere(330, 200, -1205, 34, 8, 5, "brass")
    v += prism([(-130, 640), (130, 640), (0, 715)], -90, 90, "oak").warp(lambda p: (p[0] + 330, p[2], p[1] - 1290)).flip()
    c += cbox(330, 0, -1290, 240, C1 + 10, 190, skip=("top", "bottom"))
    # coat stand with a very small hat
    v += cylinder(480, 0, 1240, 12, 380, 6, "oak_dark") + cylinder(480, 0, 1240, 70, 16, 8, "oak_dark") + cylinder(480, 372, 1240, 62, 8, 10, "cloth_blue") + cylinder(480, 380, 1240, 38, 44, 10, "cloth_blue")
    c += cylinder(480, 0, 1240, 50, 400, 6)
    for x, k in ((-420, "house"), (420, "boat")):
        v += picture(x, 430, Z - 8, 190, 190, "draw_" + k, yaw=180)
    # upstairs: a runner, a table with a telephone, and an ancestor who doesn't take his eyes off Mario
    v += box(80, F2, -1250, 400, F2 + 5, 1250, {"side": "rug_cream", "top": "cloth_purple"}, skip=("bottom",)) + box(150, F2 + 5, -1190, 330, F2 + 6, 1190, "cloth_pink", skip=("bottom",))
    p = PORTRAIT
    x, y, z = 240, F2 + 440, Z - 26
    v += bevel_box(x, y - p / 2 - 40, z + 13, p + 80, p + 80, 26, 10, "brass") + picture(x, y, z - 1, p, p, "house_portrait_blind", yaw=180)
    a.obj(model_id("portrait_eyes"), "bhvTbtPortraitEyes", (x, y + p * 0.05, z - 4), 180)
    v += cylinder(520, F2, 960, 12, 176, 6, "oak_dark", bottom=False) + lathe([(70, 0), (20, 26)], 8, "oak_dark", 520, 960, False).move(0, F2, 0) + cylinder(520, F2 + 176, 960, 74, 14, 12, "oak_dark")
    v += bevel_box(520, F2 + 190, 960, 74, 30, 60, 10, "black") + cylinder(0, 0, 0, 20, 6, 10, "brass").rot_z(62).move(488, F2 + 210, 960)
    v += tube([(520, F2 + 236, 915), (520, F2 + 246, 935), (520, F2 + 246, 985), (520, F2 + 236, 1005)], 10, 6, "black") + sphere(520, F2 + 232, 914, 15, 6, 4, "black") + sphere(520, F2 + 232, 1006, 15, 6, 4, "black")
    c += cylinder(520, F2, 960, 74, 190, 8)
    a.obj(model_id("rocking_horse"), "bhvTbtRocker", (-330, F2, 880), 60)
    v += picture(-598, 1210, 880, 230, 260, "house_portrait", yaw=90)
    a.add("hall", v, col=False)
    a.collision("hall_col", c)


def chair(color, back=True):
    """Seat at 110; the back is towards -z."""
    out = bevel_box(0, 90, 0, 190, 24, 190, 6, f"paint_{color}")
    for x in (-80, 80):
        for z in (-80, 80):
            out += box(x - 10, 0, z - 10, x + 10, 92, z + 10, f"paint_{color}", skip=("top", "bottom"))
        out += box(x - 10, 114, -90, x + 10, 330, -70, f"paint_{color}", skip=("bottom",))
    out += box(-70, 250, -86, 70, 310, -74, f"paint_{color}") + box(-70, 160, -86, 70, 190, -74, f"paint_{color}")
    return out


def chair_col():
    return cbox(0, 0, 0, 200, 114, 200) + box(-100, 114, -120, 100, 330, -60)


# chairs round the tea table: angle, colour, who sits there (None: that's Mario's)
SEATS = [(0, "red", "doll_a"), (90, "blue", "doll_b"), (180, "purple", "doll_c"), (270, "yellow", None)]


def parlour(L, a):
    v, c = Mesh(), Mesh()
    tx, tz = TABLE
    v += lathe([(700, 0), (690, 6), (0, 6)], 20, ["rug_cream", "cloth_teal"], tx, tz, False) + ring(tx, 7, tz, 560, 630, 20, "rug_cream")
    v += lathe([(0, 176), (300, 176), (318, 190), (318, 206), (300, 212), (0, 212)], 16, ["oak_dark", "oak_dark", "paint_white", "cloth_white", "cloth_white"], tx, tz, False) + cylinder(tx, 6, tz, 46, 170, 8, "oak_dark") + cone(tx, 6, tz, 150, 60, 8, "oak_dark")
    c += cylinder(tx, 176, tz, 318, 36, 12) + cylinder(tx, 0, tz, 60, 176, 6)
    # tea for four
    pot = sphere(0, 60, 0, 66, 10, 6, "paint_pink", 56) + sphere(0, 122, 0, 14, 6, 4, "paint_yellow") + tube([(50, 60, 0), (90, 78, 0), (108, 118, 0)], 13, 5, "paint_pink") + tube([(-55, 90, 0), (-100, 95, 0), (-100, 45, 0), (-58, 35, 0)], 9, 5, "paint_pink")
    v += pot.rot_y(30).move(tx, 212, tz)
    for ang, col, who in SEATS:
        s, k = math.sin(math.radians(ang)), math.cos(math.radians(ang))
        v += chair(col).rot_y(ang + 180).move(tx + 520 * s, 6, tz + 520 * k)
        c += chair_col().rot_y(ang + 180).move(tx + 520 * s, 0, tz + 520 * k)
        v += lathe([(20, 0), (62, 10), (60, 14), (0, 8)], 10, "paint_white").move(tx + 215 * s, 212, tz + 215 * k)
        v += lathe([(18, 10), (34, 52), (30, 52), (0, 40)], 8, [f"paint_{col}", f"paint_{col}", "oak_dark"]).move(tx + 215 * s, 212, tz + 215 * k)
        if who:
            pos = (tx + 520 * s, 120, tz + 520 * k)
            a.obj(model_id(who), "bhvTbtDoll", pos, ang + 180, "0")
            a.obj(model_id(who + "_head"), "bhvTbtDollHead", (pos[0], 325, pos[2]), ang + 180, "0")
    v += lamp_(tx, C1, tz, 80)
    # fireplace
    fx, fw, fh = FIRE
    for s in (-1, 1):
        v += box(fx + s * (fw / 2 + 45) - 45, 0, -Z, fx + s * (fw / 2 + 45) + 45, fh + 50, -Z + 70, "house_brick", skip=("back", "bottom", "top"))
        c += box(fx + s * (fw / 2 + 45) - 45, 0, -Z, fx + s * (fw / 2 + 45) + 45, fh + 50, -Z + 70, skip=("back", "bottom", "top"))
    v += box(fx - fw / 2, fh, -Z, fx + fw / 2, fh + 50, -Z + 70, "house_brick", skip=("back", "left", "right", "top"))
    v += bevel_box(fx, fh + 50, -Z + 55, fw + 260, 34, 130, 8, "paint_white")
    c += box(fx - fw / 2 - 130, fh, -Z, fx + fw / 2 + 130, fh + 84, -Z + 120, skip=("back",))
    v += picture(fx, fh + 210, -Z + 8, 230, 230, "house_portrait") + sphere(fx - 200, fh + 124, -Z + 60, 40, 8, 5, "paint_blue") + cone(fx + 200, fh + 84, -Z + 60, 36, 110, 8, "paint_red")
    a.obj(model_id("fire"), "bhvTbtFire", (fx, 0, -Z - 5))     # the fire on its log: an object, because it steps aside
    a.obj(model_id("fire_panel"), "bhvTbtFirePanel", (fx, 0, -Z - 60))
    # sofa, plant and shelf
    v += bevel_box(1000, 0, -1180, 420, 110, 230, 24, "cloth_green").move(0, 0, 0) + bevel_box(1000, 100, -1290, 420, 190, 80, 30, "cloth_green")
    for x in (-220, 220):
        v += bevel_box(1000 + x, 0, -1190, 70, 180, 260, 24, "cloth_green")
        c += cbox(1000 + x, 0, -1190, 70, 180, 260)
    c += cbox(1000, 0, -1180, 420, 110, 230) + cbox(1000, 0, -1320, 420, 290, 150)
    v += lathe([(70, 0), (95, 120), (80, 120), (0, 100)], 10, ["paint_orange", "paint_orange", "under"], 1900, 1240) + cross_planes(1900, 100, 1240, 330, 330, "weed", 3)
    c += cylinder(1900, 0, 1240, 85, 200, 6)
    v += picture(X - 6, 420, 420, 420, 420, "house_night", yaw=270) + box(X - 40, 180, 180, X, 208, 660, "trim", skip=("right",))
    for z in (150, 690):
        v += box(X - 34, 150, z - 60, X - 6, 700, z + 60, "curtain", skip=("right",))
    a.add("parlour", v, col=False)
    a.collision("parlour_col", c)


def kitchen(L, a):
    v, c = Mesh(), Mesh()
    top = 230
    # counter along the west wall, stove at its end, cupboards above
    for i in range(5):
        z0 = -1180 + i * 300
        col = ("blue", "yellow")[i % 2]
        if i == 3:
            v += box(-X, 0, z0, -X + 330, top - 20, z0 + 300, "paint_white", skip=("bottom", "left")) + box(-X + 330, 40, z0 + 40, -X + 336, 170, z0 + 260, "house_dark", skip=("left",))
            v += picture(-X + 338, 100, z0 + 150, 190, 90, "house_fire", yaw=90)
            for dx in (90, 240):
                for dz in (80, 220):
                    v += disc(-X + dx, top + 1, z0 + dz, 52, 10, "plastic_red" if (dx, dz) == (240, 80) else "black")
            v += lathe([(70, 0), (86, 20), (86, 100), (76, 100), (70, 30), (0, 30)], 10, "paint_teal").move(-X + 240, top, z0 + 80)
        else:
            v += box(-X, 0, z0, -X + 310, top - 20, z0 + 300, f"paint_{col}", skip=("bottom", "left"))
            v += box(-X + 310, 30, z0 + 24, -X + 318, top - 50, z0 + 276, "paint_cream", skip=("left",)) + sphere(-X + 326, 150, z0 + 60, 11, 6, 4, "brass")
    v += box(-X, top - 20, -1180, -X + 340, top, 320, "shelf", skip=("left",))
    c += box(-X, 0, -1180, -X + 340, top, 320, skip=("bottom", "left"))
    for i in range(3):
        z0 = -1180 + i * 330
        v += box(-X, 470, z0, -X + 230, 690, z0 + 320, "paint_blue", skip=("left",)) + box(-X + 230, 490, z0 + 20, -X + 238, 670, z0 + 300, "paint_cream", skip=("left",))
    c += box(-X, 470, -1180, -X + 230, C1 + 10, -200, skip=("left", "top"))    # up to the ceiling: a floor less than 160 below it lets him through
    v += box(-X + 60, top, -520, -X + 280, top + 3, -330, "house_dark", skip=("bottom",)) + tube([(-X + 40, top, -425), (-X + 40, top + 120, -425), (-X + 130, top + 130, -425), (-X + 140, top + 85, -425)], 13, 6, "brass")
    # ice box, twice as high as Mario
    v += bevel_box(-1300, 0, -1230, 420, 600, 320, 26, "paint_white") + box(-1480, 330, -1072, -1120, 336, -1066, "paint_blue") + box(-1460, 380, -1070, -1440, 540, -1050, "brass") + box(-1460, 150, -1070, -1440, 290, -1050, "brass")
    v += picture(-1230, 470, -1068, 130, 130, "draw_castle")
    c += cbox(-1300, 0, -1230, 420, C1 + 10, 320, skip=("top", "bottom"))
    # table with a cake
    v += bevel_box(-1250, 170, 250, 520, 30, 380, 8, "paint_red")
    for x in (-1470, -1030):
        for z in (100, 400):
            v += box(x - 16, 0, z - 16, x + 16, 172, z + 16, "paint_red", skip=("top", "bottom"))
    c += cbox(-1250, 0, 250, 520, 200, 380)
    v += cylinder(-1250, 200, 250, 120, 6, 14, "paint_white") + cylinder(-1250, 206, 250, 100, 70, 14, {"side": "cloth_pink", "top": "cloth_white"}) + cylinder(-1250, 276, 250, 62, 50, 12, {"side": "cloth_cream", "top": "cloth_pink"}) + sphere(-1250, 340, 250, 20, 7, 5, "plastic_red")
    c += cylinder(-1250, 200, 250, 100, 76, 8) + cylinder(-1250, 276, 250, 60, 50, 8)
    v += chair("yellow").rot_y(200).move(-1200, 0, 610) + toys.brick(2, 2, "green", 110).move(-950, 0, -1180)
    c += chair_col().rot_y(200).move(-1200, 0, 610) + toys.brick_col(2, 2, 110).move(-950, 0, -1180)
    v += lamp_(-1350, C1, 0, 80) + picture(-1350, 430, Z - 6, 380, 380, "house_night", yaw=180)
    a.add("kitchen", v, col=False)
    a.collision("kitchen_col", c)


def bedroom(L, a):
    v, c = Mesh(), Mesh()
    y = F2
    # a proper little bed
    v += box(1700, y + 90, -560, X, y + 150, 60, "oak", skip=("right",)) + bevel_box(1880, y + 140, -250, 330, 90, 600, 30, "cloth_white") + box(1690, y, -590, X, y + 360, -560, "oak_v", skip=("right", "bottom")) + box(1690, y, 60, X, y + 230, 84, "oak_v", skip=("right", "bottom"))
    v += bevel_box(1880, y + 215, -480, 260, 50, 120, 22, "pillow") + bevel_box(1872, y + 146, -120, 356, 96, 360, 20, "quilt_5")
    c += box(1700, y, -560, X, y + 235, 60, skip=("right", "bottom")) + box(1690, y, -640, X, y + 360, -560, skip=("right", "bottom")) + box(1690, y, 60, X, y + 235, 130, skip=("right", "bottom"))
    # wardrobe, half open and quite empty
    v += box(850, y, -Z, 1230, y + 480, -1130, "oak", skip=("back", "bottom")) + box(870, y + 40, -1132, 1210, y + 440, -1128, "house_dark", skip=("back",))
    v += box(0, 0, -8, 165, 400, 8, "oak_v").rot_y(-65).move(870, y + 40, -1122) + box(1045, y + 40, -1126, 1210, y + 440, -1112, "oak_v", skip=("back",)) + sphere(1068, y + 230, -1102, 12, 6, 4, "brass")
    v += picture(955, y + 250, -1124, 150, 75, "eyes")
    c += box(850, y, -Z, 1230, y + 480, -1130, skip=("back", "bottom"))
    # night light, rug, tiny train
    v += cylinder(1520, y, -1290, 90, 150, 10, "paint_pink") + lathe([(80, y + 200), (40, y + 300)], 10, "lampshade", 1520, -1290) + cylinder(1520, y + 150, -1290, 12, 60, 6, "brass")
    c += cylinder(1520, y, -1290, 85, 280, 6)
    v += lathe([(330, y), (324, y + 5), (0, y + 5)], 18, ["rug_cream", "cloth_pink"], 1300, -300, False)
    for i, col in enumerate(("red", "yellow", "blue")):
        v += toys.block(L, 90, ["A", "B"], [col, "green"], skip=("bottom",)).rot_y(i * 25).move(900 + i * 130, y, 1000 + 60 * i)
        c += toys.solid_block(90).rot_y(i * 25).move(900 + i * 130, y, 1000 + 60 * i)
    # the window: somebody very big is looking in
    x, ey, ez = EYE
    r = 190
    v += box(x, ey - r - 60, ez - r - 60, x + 700, ey + r + 60, ez + r + 60, "house_deep", skip=("left",)).flip()
    v += sphere(x + 560, ey, ez, 480, 14, 9, "fur") + picture(x + 74, ey - 6, ez + 10, 300, 300, "button_eye", yaw=270)
    for s in (-1, 1):
        v += box(x - 16, ey - r - 24, ez + s * (r + 12) - 14, x + 10, ey + r + 24, ez + s * (r + 12) + 14, "trim") + box(x - 16, ey + s * (r + 12) - 14, ez - r - 24, x + 10, ey + s * (r + 12) + 14, ez + r + 24, "trim")
    v += box(x - 4, ey - 7, ez - r, x + 8, ey + 7, ez + r, "trim") + box(x - 4, ey - r, ez - 7, x + 8, ey + r, ez + 7, "trim")
    a.add("bedroom", v, col=False)
    a.collision("bedroom_col", c)


def bathroom(L, a):
    v, c = Mesh(), Mesh()
    y = F2
    # tub on lion's feet, full of cotton wool
    tub = lathe([(150, 20), (215, 60), (235, 190), (255, 200), (255, 215), (220, 215), (210, 150)], 16, "paint_white").warp(lambda p: (p[0], p[1], p[2] * 1.9))
    v += tub.move(-1700, y, 250)
    for sx in (-1, 1):
        for sz in (-1, 1):
            v += sphere(-1700 + sx * 130, y + 24, 250 + sz * 270, 30, 6, 4, "brass")
    for i in range(12):
        t = i * 2.4
        rr = 60 + 9 * i
        v += sphere(-1700 + rr * math.sin(t), y + 190 + 14 * math.sin(i * 1.7), 250 + 1.9 * rr * math.cos(t), 86, 7, 4, "cloth_white", 62, lo=-30)
    v += toys.ball(56, "yellow", "yellow", 8, 5).move(-1650, y + 235, 60) + cone(-1650, y + 285, 118, 18, 40, 5, "paint_orange").rot_x(0)
    c += cbox(-1700, y, 250, 480, 235, 900)
    v += tube([(-1700, y, -290), (-1700, y + 330, -290), (-1700, y + 350, -230), (-1700, y + 300, -200)], 14, 6, "brass")
    c += cylinder(-1700, y, -290, 40, 350, 6)
    # basin and mirror, ladder of towels, stool
    v += lathe([(60, 0), (40, 150), (150, 200), (165, 220), (150, 220), (90, 185), (0, 180)], 12, "paint_white", -1000, -1240).move(0, y, 0) + picture(-1000, y + 420, -Z + 8, 240, 280, "house_mirror")
    c += cylinder(-1000, y, -1240, 150, 220, 8)
    v += bevel_box(-1480, y, -1190, 260, 260, 260, 20, "paint_blue") + bevel_box(-1850, y, -1190, 300, 520, 300, 20, "paint_blue")
    c += cbox(-1480, y, -1190, 260, 260, 260) + cbox(-1850, y, -1190, 300, 520, 300)
    for i, col in enumerate(("cloth_pink", "cloth_cream", "cloth_teal")):
        v += bevel_box(-1850, y + 520 + i * 44, -1190, 220, 42, 240, 16, col, yaw=i * 7 - 6)
    v += lathe([(250, y), (246, y + 6), (0, y + 6)], 14, ["rug_cream", "cloth_blue"], -1150, 250, False)
    v += lamp_(-1400, C2, 200, 80) + picture(-1400, y + 430, Z - 6, 360, 360, "house_night", yaw=180)
    v += lathe([(80, 0), (110, 150), (100, 150), (0, 130)], 10, ["paint_red", "paint_red", "cloth_white"], -900, 1220).move(0, y, 0)
    c += cylinder(-900, y, 1220, 105, 150, 8)
    a.add("bathroom", v, col=False)
    a.collision("bathroom_col", c)


def things(L, a):
    """Coins, extra lives, the sign."""
    # Its front is the outside of the house: a warp door puts Mario on the side he was walking to
    a.obj("MODEL_CASTLE_WOODEN_DOOR", "bhvDoorWarp", (0, 0, Z - 20), 0, "0x000B0000")
    v = Mesh()
    for s in (-1, 1):
        v += box(s * 100 - 20, 0, Z - 26, s * 100 + 20, 290, Z, "trim", skip=("front", "bottom"))
    v += box(-120, 260, Z - 26, 120, 300, Z, "trim", skip=("front",)) + box(-82, 0, Z - 4, 82, 262, Z, "house_dark", skip=("front", "bottom"))
    a.add("door_frame", v, col=False)
    a.obj("MODEL_WOODEN_SIGNPOST", "bhvMessagePanel", (-330, 0, 1020), 180, "DIALOG_187 << 16")
    a.obj("MODEL_WOODEN_SIGNPOST", "bhvMessagePanel", (830, 0, 1150), 230, "DIALOG_188 << 16")
    a.coin_line((240, 0, 500), (240, 0, -700), 5)
    a.coin_ring((TABLE[0], 270, TABLE[1]), 170, 6)
    a.coin_line((-X + 180, 230, -1000), (-X + 180, 230, 150), 5)
    a.coin_line((-330, 420, -100), (-330, 760, -700), 3)
    a.coin_ring((1300, F2, -300), 200, 8)
    a.coin_line((-1700, F2 + 300, 50), (-1700, F2 + 300, 450), 3)
    a.coin_line((900, 230, -1700), (-700, 1400, -1700), 6)
    # what else lives here
    a.obj("MODEL_BOO", "bhvBoo", (-1000, F2 + 60, 700), 90)
    a.obj("MODEL_BOO", "bhvBoo", (1500, F2 + 60, 500), 180)
    a.obj("MODEL_BOO", "bhvBoo", (0, F3 + 60, -300), 0)
    a.obj("MODEL_HAUNTED_CHAIR", "bhvTbtChair", (-1650, 0, 760), 90)
    a.obj("MODEL_HAUNTED_CHAIR", "bhvTbtChair", (-1650, 0, 60), 90)
    a.obj("MODEL_1UP", "bhv1Up", (-1850, F2 + 700, -1190))
    for x in (-420, -300, -180):
        a.obj("MODEL_1UP", "bhv1Up", (x, F3 + 280, 1080))
    a.coin_ring((0, F3, 0), 420, 10)
