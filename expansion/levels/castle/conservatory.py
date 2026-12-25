"""Area 4, room 3: the conservatory. x -1300..1300, z -5300..-2602; glass from 170 up, a round glass roof on iron ribs, and behind it an
October evening that never ends."""
import math
import random

import texgen as tg
import textures as tx
from shell import *
from sm64kit import *

X, S, N = 1300, -2602, -5300     # half width, south wall, north wall
WALL_H, SPRING, APEX = 170, 640, 1420
RIBS = steps(N, S, 6)
PALMS = [(-830, -3230), (830, -3230)]
FZ = -3480                       # fountain
BEAM_Y = 640
GOLD = (1.42, 1.22, 0.98)


def materials(L):
    L.material("terracotta", tex=tx.terracotta(), tile=410)
    L.material("garden_stone", tex=tx.garden_stone(), tile=420)
    L.material("frond", tex=tx.frond(), fit=True, layer="alpha", two_sided=True, foliage=True, collide=False)
    L.material("frond_dry", tex=tx.frond("#b08a34", "#e0b850"), fit=True, layer="alpha", two_sided=True, foliage=True, collide=False)
    L.material("ivy", tex=tx.ivy(), tile=(330, 330), layer="alpha", two_sided=True, foliage=True, collide=False, clamp=False)
    L.material("ivy_fit", tex="ivy", fit=True, layer="alpha", two_sided=True, foliage=True, collide=False)
    L.material("ferns", tex=tx.fern_bed(), tile=300, foliage=True)
    L.material("flowers_y", tex=tx.flowers(), fit=True, layer="alpha", two_sided=True, foliage=True, collide=False)
    L.material("flowers_r", tex=tx.flowers("#e8566a", "#fff0a0", 4), fit=True, layer="alpha", two_sided=True, foliage=True, collide=False)
    L.material("iron", tint=(0.20, 0.34, 0.30))
    L.material("iron_light", tint=(0.34, 0.52, 0.45))
    L.material("palm_bark", tex=tg.bark(32, 32, "#8a6236", 3), tile=(140, 90))
    L.material("soil", tex=tg.speckle(32, 32, "#4a3020", 0.4, 12, 2), tile=200)
    L.material("pane", tex=tx.pane(), tile=460, layer="transparent", alpha=0.34, shade=False, tint=(1.0, 0.86, 0.66), two_sided=True, collide=False)
    L.material("evening", shade=False, collide=False)
    L.material("wood_far", tex=tx.autumn_wood(0.55), tile=380, shade=False, collide=False)
    L.material("wood_near", tex=tx.autumn_wood(0.04), tile=380, shade=False, collide=False)
    L.material("fountain_water", tex=tx.ripples(), tile=260, layer="transparent", alpha=0.80, shade=False, scroll=(0.05, 0.12), collide=False)
    L.material("fountain_fall", tex=tx.fall(), tile=(1, 240), layer="transparent", alpha=0.72, shade=False, scroll=(0.0, 1.4), two_sided=True, collide=False, tint=(0.95, 1.0, 1.0))
    L.material("sunbeam", tex=tx.beam(), fit=True, shade=False, layer="transparent", alpha=0.16, tint=(1.0, 0.76, 0.42), collide=False, two_sided=True)
    L.material("sunpatch", tex=tx.moon_patch(), fit=True, shade=False, layer="transparent_decal", alpha=0.38, tint=(1.0, 0.78, 0.44), collide=False)
    L.material("sun_glow", tex=tg.glow(32, 32, "#fff2c0", 1.4), fit=True, shade=False, layer="transparent", alpha=0.95, collide=False, two_sided=True, tint=(1.0, 0.92, 0.7))
    L.material("pumpkin", tex=tx.pumpkin(), tile=(260, 170))
    L.material("clay", tint=(0.78, 0.42, 0.26))
    L.material("leafy", tex=tx.autumn_leaf(), fit=True, layer="alpha", two_sided=True, collide=False)
    L.material("tin", tex=tg.metal(32, 32, "#a8b0b0"), envmap=True, tint=(0.8, 0.8, 0.78), collide=False)


def models(L):
    m = Mesh().face((-16, 0, 16), (16, 0, 16), (16, 0, -16), (-16, 0, -16), mat="leafy", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    L.model("leaf", lit=False).add("leaf", tint(m, (1.5, 1.4, 1.3)), col=False)


def leaf_strip(w, l, rise, droop, mat="frond", n=5, tw=0):
    """A frond that arches away from the origin towards +z."""
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((l * (t - 0.16 * t * t), rise * math.sin(t * 1.9) - droop * t * t * t))
    out = Mesh()
    for i in range(n):
        (z0, y0), (z1, y1) = pts[i], pts[i + 1]
        t0, t1 = i / n, (i + 1) / n
        for s in (-1, 1):  # a shallow roof shape along the midrib
            a, b = (0, y0, z0), (0, y1, z1)
            c, d = (s * w / 2, y1 - w * 0.17, z1), (s * w / 2, y0 - w * 0.17, z0)
            uv = [(0.5, t0), (0.5, t1), (0.5 + s / 2, t1), (0.5 + s / 2, t0)]
            f = [a, b, c, d]
            if s > 0:
                out.face(*f, mat=mat, uv=uv)
            else:
                out.face(*f[::-1], mat=mat, uv=uv[::-1])
    return out


def palm(h=620, seed=0):
    rng = random.Random(seed)
    m = Mesh()
    m += lathe([(150, 0), (178, 18), (150, 40), (172, 150), (196, 176), (196, 200), (166, 200), (160, 178)], 14, "clay") + disc(0, 178, 0, 162, 14, "soil")
    prof, y, k = [], 176, 0
    while y < h:
        r = lerp(46, 30, (y - 176) / (h - 176))
        prof += [(r, y), (r * 1.22, y + 34)]
        y += 36
        k += 1
    prof.append((14, h + 10))
    m += lathe(prof, 9, "palm_bark", smooth=False)
    for i in range(11):
        t = 360 * i / 11 + rng.uniform(-9, 9)
        m += leaf_strip(190, rng.uniform(430, 540), rng.uniform(80, 170), rng.uniform(210, 330), "frond" if i % 5 else "frond_dry").rot_y(t).move(0, h - 6, 0)
    for i in range(6):
        m += leaf_strip(150, rng.uniform(270, 340), rng.uniform(210, 260), rng.uniform(20, 80)).rot_y(60 * i + 20).move(0, h, 0)
    for i in range(4):
        a = TAU * i / 4 + 0.5
        m += sphere(30 * math.sin(a), h - 26, 30 * math.cos(a), 26, 8, 6, "wood")
    return m


def clump(kind, s=130):
    m = Mesh()
    for k in range(3):
        m += Mesh().face((-s / 2, 0, 0), (s / 2, 0, 0), (s / 2, s, 0), (-s / 2, s, 0), mat="flowers_" + kind, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]).rot_y(60 * k)
    return m


def fern(n=8, l=190, seed=0):
    rng, m = random.Random(seed), Mesh()
    for i in range(n):
        m += leaf_strip(76, l * rng.uniform(0.8, 1.15), rng.uniform(80, 130), rng.uniform(40, 100), n=3).rot_y(360 * i / n + rng.uniform(-12, 12))
    return m


def pumpkin(r=60):
    """Grooved, with a stalk."""
    n, m = 16, Mesh()
    rows = [(-80, 0.30), (-52, 0.74), (-18, 0.98), (18, 1.0), (50, 0.80), (74, 0.42), (84, 0.16)]
    pt = lambda k, i: (r * rows[k][1] * (1.0 if i % 2 else 0.86) * math.sin(TAU * i / n), r * 0.74 * (1 + math.sin(math.radians(rows[k][0]))) , r * rows[k][1] * (1.0 if i % 2 else 0.86) * math.cos(TAU * i / n))
    for k in range(len(rows) - 1):
        for i in range(n):
            m.face(pt(k, i), pt(k, i + 1), pt(k + 1, i + 1), pt(k + 1, i), mat="pumpkin", smooth=True, uv=[(i * r * 0.39, k * 30), ((i + 1) * r * 0.39, k * 30), ((i + 1) * r * 0.39, k * 30 + 30), (i * r * 0.39, k * 30 + 30)])
    return m + tube([(0, r * 1.38, 0), (4, r * 1.62, 2), (r * 0.2, r * 1.82, 6)], r * 0.13, 5, "p_green")


def sky_colour(p):
    """Evening behind the glass, from the horizon to overhead."""
    h = min(1.0, max(0.0, (p[1] + 60) / 2300))
    stops = [(0.0, (1.0, 0.86, 0.50)), (0.16, (1.0, 0.70, 0.36)), (0.34, (0.95, 0.50, 0.40)), (0.58, (0.66, 0.40, 0.56)), (1.0, (0.34, 0.30, 0.60))]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if h <= b:
            c = [lerp(x, y, (h - a) / (b - a)) for x, y in zip(ca, cb)]
            break
    west = max(0.0, -p[0] / 2700) ** 2
    return tuple(min(1.0, v + west * w) for v, w in zip(c, (0.10, 0.14, 0.05)))


def outside(r):
    """Sky, sun, and wooded hills beyond the glass."""
    zc = (N + S) / 2
    sky = lathe([(2700, -260), (2700, 120), (2640, 520), (2440, 1000), (2080, 1480), (1480, 1900), (700, 2150), (0, 2220)], 24, "evening", 0, zc).flip()
    sky = sky.warp(lambda p: (p[0], p[1], min(p[2], S + 14))).remove(lambda n, c: c[2] > S + 13)
    # the gallery lies behind the south wall, so the sky is flat there, and open behind the door
    side = Mesh()
    xs, ys = [-2720, -2200, -1750, -1290, -700, 0, 700, 1290, 1750, 2200, 2720], [-262, 68, 398, 738, 1138, 1538, 1968]
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            if abs(x0 + x1) / 2 > 700 or y0 > 700:
                side.face((x1, y0, S + 12), (x0, y0, S + 12), (x0, y1, S + 12), (x1, y1, S + 12), mat="evening")
    r.a.add("r3_sky_south", side.paint(col=sky_colour), col=False, room=3, ao=False)
    r.a.add("r3_sky", sky.paint(col=sky_colour), col=False, room=3, ao=False, max_edge=520)
    hills = Mesh()
    ridges = ((2350, 330, 170, "wood_far", 1.0), (2050, 170, 150, "wood_near", 2.4))
    n = 40
    top = lambda i, base, amp, seed: base + amp * (0.5 * math.sin(i * 0.9 + seed) + 0.3 * math.sin(i * 2.1 + seed * 2) + 0.35 * math.sin(i * 0.37 + seed))
    sink = lambda y, z: lerp(-120, y, min(1, max(0, (S - 40 - z) / 900)) ** 0.6)  # no cut edge where the hills meet the flat sky in the south
    for rad, base, amp, mat, seed in ridges:
        for i in range(n):
            a0, a1 = TAU * i / n, TAU * (i + 1) / n
            p0, p1 = (rad * math.sin(a0), zc + rad * math.cos(a0)), (rad * math.sin(a1), zc + rad * math.cos(a1))
            if min(p0[1], p1[1]) > S + 60:
                continue
            f = Mesh().face((p1[0], -260, p1[1]), (p0[0], -260, p0[1]), (p0[0], sink(top(i % n, base, amp, seed), p0[1]), p0[1]), (p1[0], sink(top((i + 1) % n, base, amp, seed), p1[1]), p1[1]), mat=mat)
            hills += f.paint(col=lambda p: (lerp(0.74, 1.08, min(1, max(0, (p[1] + 60) / 420))),) * 3)
    # single trees along the near ridge, lit by the low sun in the west
    rng = random.Random(6)
    rad, base, amp, _, seed = ridges[1]
    for k in range(34):
        i = rng.uniform(8, 32)
        t, big = TAU * i / n, rng.uniform(56, 108)
        x, z, y = (rad - 12) * math.sin(t), zc + (rad - 12) * math.cos(t), lerp(top(int(i), base, amp, seed), top(int(i) + 1, base, amp, seed), i % 1)
        y = sink(y, z)
        if z > S - 60 or math.hypot(x + 2000, z + 3300) < 300:
            continue
        col = [(0.90, 0.42, 0.18), (0.95, 0.56, 0.20), (0.80, 0.30, 0.18), (0.98, 0.68, 0.28)][k % 4]
        tree = sphere(0, big * 0.10, 0, big, 9, 6, "evening", big * 0.80)
        for t2 in range(3):  # lumps, like the trees in the course
            tree += sphere(big * 0.62 * math.sin(k + t2 * 2.1), big * (0.30 + 0.16 * (t2 % 2)), big * 0.62 * math.cos(k + t2 * 2.1), big * 0.58, 7, 5, "evening")
        hills += tree.move(x, y + big * 0.10, z).paint(
            col=lambda p, x=x, y=y, big=big, col=col: tuple(min(1.0, c * lerp(0.62, 1.22, min(1, max(0, 0.5 + (p[1] - y - big * 0.30) / big * 0.42 - (p[0] - x) / big * 0.24)))) for c in col))
    r.a.add("r3_hills", hills, col=False, room=3, ao=False, max_edge=600)
    # Windmill Hollow, a long way off
    mill = cylinder(0, -120, 0, 190, 110, 10, "evening").paint(col=(0.55, 0.42, 0.42)) + cylinder(0, -10, 0, 130, 60, 10, "evening").paint(col=(0.62, 0.48, 0.46))
    mill += cylinder(0, 50, 0, 62, 150, 8, "evening", r2=44).paint(col=(0.96, 0.78, 0.58)) + dome(0, 200, 0, 52, 46, 8, 3, "evening").paint(col=(0.68, 0.26, 0.18))
    sails = Mesh()
    for k in range(4):
        sails += (box(-4, 0, 0, 4, 168, 6, "evening").paint(col=(0.38, 0.22, 0.16)) + box(4, 34, 0, 42, 164, 3, "evening").paint(col=(1.0, 0.90, 0.72))).rot_z(28 + 90 * k)
    r.a.add("r3_mill", (mill + sails.move(0, 196, 62)).rot_y(78).move(-1930, 278, -3300) + cylinder(-1950, -120, -3300, 560, 330, 14, "wood_near", r2=170, top=False, bottom=False), col=False, room=3, ao=False)
    r.a.add("r3_ground", slab(steps(-2700, 2700, 6), steps(-6700, S + 140, 6), -110, "wood_near").paint(col=(0.66, 0.56, 0.52)), col=False, room=3, ao=False)
    sun = Mesh().face((0, -330, 330), (0, -330, -330), (0, 330, -330), (0, 330, 330), mat="sun_glow", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    r.a.add("r3_sun", sun.move(-2420, 560, -4350), col=False, room=3, ao=False)


def build(L, a):
    r = Room(L, a, 3, GOLD)
    zc, w = (N + S) / 2, S - N
    west, east = Wall(-X, zc, 90, w), Wall(X, zc, 270, w)
    south, north = Wall(0, S, 180, 2 * X), Wall(0, N, 0, 2 * X)
    south.door()
    north.painting()
    outside(r)

    arc = lambda k, n=12, rx=X, h=APEX - SPRING: (rx * math.cos(math.pi * k / n), SPRING + h * math.sin(math.pi * k / n))
    stone = [(-30, WALL_H, "garden_stone")]
    r.add("west", west.mesh(stone)).add("east", east.mesh(stone))
    r.add("sill", rail(west, WALL_H - 22, 22, 26, "column") + rail(east, WALL_H - 22, 22, 26, "column"))
    r.add("south", south.mesh([(-30, SPRING, "garden_stone")], us=steps(-X, X, 8), ys=(340,)))
    r.add("north", north.mesh([(-30, 780, "garden_stone")], us=steps(-X, X, 8), ys=(340,)))
    r.add("north_cap", rail(north, 760, 30, 30, "column"), col=False)
    gable = Mesh()
    pts = [arc(k) for k in range(13)]
    for p, q in zip(pts, pts[1:]):
        gable.face((0, SPRING, 0), (p[0], p[1], 0), (q[0], q[1], 0), mat="garden_stone")
    r.add("south_gable", south.put(gable))
    # glass: what stops Mario and the camera, and the panes one sees
    r.a.collision("r3_glass", west.put(quad((-w / 2, WALL_H, 0), (w / 2, WALL_H, 0), (w / 2, SPRING, 0), (-w / 2, SPRING, 0))) + east.put(quad((-w / 2, WALL_H, 0), (w / 2, WALL_H, 0), (w / 2, SPRING, 0), (-w / 2, SPRING, 0))), room=3)
    roof = Mesh()
    for k in range(0, 12, 2):
        (xa, ya), (xb, yb) = arc(k), arc(k + 2)
        roof.face((xa, ya, N), (xa, ya, S), (xb, yb, S), (xb, yb, N))
    ng = Mesh()
    for p, q in zip(pts[::2], pts[2::2]):
        ng.face((0, 780, 0), (p[0], max(780, p[1]), 0), (q[0], max(780, q[1]), 0))
    r.a.collision("r3_roof", roof + north.put(ng), room=3)
    panes = Mesh()
    for s in (-1, 1):
        for z0, z1 in zip(RIBS, RIBS[1:]):
            panes.face((s * X, WALL_H, z0), (s * X, WALL_H, z1), (s * X, SPRING, z1), (s * X, SPRING, z0), mat="pane")
    for z0, z1 in zip(RIBS, RIBS[1:]):
        for k in range(0, 12, 3):
            (xa, ya), (xb, yb) = arc(k), arc(k + 3)
            (xm, ym), (xn, yn) = arc(k + 1), arc(k + 2)
            for (x0, y0), (x1, y1) in (((xa, ya), (xm, ym)), ((xm, ym), (xn, yn)), ((xn, yn), (xb, yb))):
                panes.face((x0, y0, z0), (x0, y0, z1), (x1, y1, z1), (x1, y1, z0), mat="pane")
    r.a.add("r3_panes", panes, col=False, room=3, ao=False)
    # iron
    iron = Mesh()
    for i, z in enumerate(RIBS):
        d = 22
        for k in range(12):
            (xa, ya), (xb, yb) = arc(k), arc(k + 1)
            (xc, yc), (xd, yd) = arc(k, rx=X - 40, h=APEX - SPRING - 40), arc(k + 1, rx=X - 40, h=APEX - SPRING - 40)
            iron.face((xc, yc, z - d), (xc, yc, z + d), (xd, yd, z + d), (xd, yd, z - d), mat="iron_light")
            for s in (1, -1):
                q = ((xc, yc, z + d * s), (xa, ya, z + d * s), (xb, yb, z + d * s), (xd, yd, z + d * s))
                iron.face(*(q if s > 0 else q[::-1]), mat="iron")
        for s in (-1, 1):
            iron += box(min(s * X, s * (X - 40)), WALL_H, z - d, max(s * X, s * (X - 40)), SPRING, z + d, "iron_light", skip=("top", "bottom"))
    for s in (-1, 1):
        iron += box(min(s * X, s * (X - 34)), SPRING - 20, N, max(s * X, s * (X - 34)), SPRING + 20, S, "iron_light", skip=("front", "back"))
        iron += box(min(s * X, s * (X - 22)), 400, N, max(s * X, s * (X - 22)), 418, S, "iron", skip=("front", "back"))
        for z0, z1 in zip(RIBS, RIBS[1:]):
            iron += box(min(s * X, s * (X - 22)), WALL_H, (z0 + z1) / 2 - 9, max(s * X, s * (X - 22)), SPRING, (z0 + z1) / 2 + 9, "iron", skip=("top", "bottom"))
    for k in (2, 4, 6, 8, 10):
        x, y = arc(k, rx=X - 16, h=APEX - SPRING - 16)
        iron += cbox(x, y - 13, zc, 26, 26, w, "iron", skip=("front", "back"))
    # fan in the north gable
    fan = Mesh()
    for k in range(1, 12):
        x, y = arc(k)
        if y > 800:
            fan += tube([(0, 790, 0), (x * 0.985, y - 12, 0)], 9, 4, "iron_light", caps=False)
    for q in (0.42, 0.72):
        fan += tube([(X * q * math.cos(math.pi * i / 12), 790 + (APEX - 790) * q * math.sin(math.pi * i / 12), 0) for i in range(13)], 9, 4, "iron_light", caps=False)
    r.add("iron", iron + north.put(fan, 0, 0, 6), col=False, ao=False)

    # floor
    xs = [-X, -1040, -620, -307, -102, 102, 307, 620, 1040, X]
    zs = sorted({N, N + 102, *steps(N + 102, S, 7)})
    r.add("floor", slab(xs, zs, 0, "terracotta", skip=lambda x, z: abs(x) < 307 and z < N + 102))
    # beds along the glass
    for s in (-1, 1):
        x0, x1 = sorted((s * X, s * 1040))
        bed = box(x0, 0, N + 40, x1, 96, S - 260, "garden_stone", skip=("bottom", "top")) + box(min(s * 1040, s * 1072), 96, N + 40, max(s * 1040, s * 1072), 108, S - 260, "column")
        r.add(f"bed_{s}", bed + slab([min(s * 1072, s * X), max(s * 1072, s * X)], steps(N + 40, S - 260, 5), 98, "ferns"))
        r.a.collision(f"r3_bed_end_{s}", box(x0, -10, N - 10, x1, 108, N + 40), room=3)  # no gap behind it that Mario could be pressed into
        rng = random.Random(3 + s)
        green = Mesh()
        for i in range(9):
            z = lerp(N + 160, S - 380, i / 8)
            if i % 3 == 1:
                green += sphere(0, 0, 0, 104, 9, 6, "ferns", 92).move(s * 1200, 150, z)
            else:
                green += fern(8, 180, i).move(s * (1170 + rng.uniform(-20, 40)), 100, z)
            green += clump("yr"[(i + (s > 0)) % 2], 150).rot_y(rng.uniform(0, 60)).move(s * 1130, 98, z + 120)
        r.add(f"green_{s}", green, col=False, ao=False)
    # ivy on the stone and on the ribs
    vines = Mesh()
    def drape(wall, u0, u1, top, l):
        return wall.put(Mesh().face((u0, top - l, 9), (u1, top - l, 9), (u1, top, 9), (u0, top, 9), mat="ivy_fit", uv=[(0, 0.02), (max(1, round((u1 - u0) / 300)), 0.02), (max(1, round((u1 - u0) / 300)), 1), (0, 1)]))
    for wl, spans in ((north, ((-1290, -690, 770, 420), (-690, -390, 770, 250), (400, 1000, 770, 330), (1000, 1290, 770, 520))), (south, ((-1290, -690, 660, 420), (-300, 300, 660, 260), (690, 1290, 660, 380)))):
        for sp in spans:
            vines += drape(wl, *sp)
    for z, x in ((RIBS[1], -520), (RIBS[2], 560), (RIBS[4], -480), (RIBS[5], 300), (RIBS[3], 0)):
        y = SPRING + (APEX - SPRING - 40) * math.sqrt(max(0, 1 - (x / (X - 40)) ** 2))
        for t in (0, 90):
            vines += Mesh().face((-110, -330, 0), (110, -330, 0), (110, 0, 0), (-110, 0, 0), mat="ivy_fit", uv=[(0, 0.02), (1, 0.02), (1, 1), (0, 1)]).rot_y(t + 20).move(x, y + 6, z)
    r.add("ivy", vines, col=False, ao=False)
    # palms: climb them
    for i, (x, z) in enumerate(PALMS):
        r.prop(f"palm_{i}", palm(620, i + 2).rot_y(40 * i).move(x, 0, z), cylinder(x, -10, z, 190, 205, 10), ao=False)
        a.obj("MODEL_NONE", "bhvPoleGrabbing", (x, 196, z), 0, "0x00290000", note="palm")
    # the iron beam between them, with a basket over the fountain
    beam = box(-640, BEAM_Y - 26, PALMS[0][1] - 34, 640, BEAM_Y, PALMS[0][1] + 34, "iron_light")
    r.add("beam", beam, ao=False)
    hang = Mesh()
    for x in (-560, 560):
        hang += tube([(x, BEAM_Y, PALMS[0][1]), (x, SPRING + (APEX - SPRING) * math.sqrt(1 - (x / X) ** 2) - 20, PALMS[0][1])], 8, 5, "iron", caps=False)
    hang += lathe([(0, BEAM_Y - 150), (70, BEAM_Y - 140), (112, BEAM_Y - 84), (118, BEAM_Y - 70)], 10, "wood", 0, PALMS[0][1]) + fern(9, 150, 5).move(0, BEAM_Y - 92, PALMS[0][1])
    for k in range(3):
        t = TAU * k / 3
        hang += tube([(112 * math.sin(t), BEAM_Y - 74, PALMS[0][1] + 112 * math.cos(t)), (0, BEAM_Y - 20, PALMS[0][1])], 4, 4, "iron", caps=False)
    r.add("basket", hang, col=False, ao=False)
    for i in range(5):
        a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (-480 + 240 * i, BEAM_Y, PALMS[0][1]), 0, 0, note="on the beam")

    # fountain. The camera stands 125 high at the door, so whatever is higher than about 120 here covers the painting: only water is
    f = lathe([(352, 0), (352, 20), (332, 27), (332, 56), (356, 66), (356, 84), (298, 84), (292, 22), (0, 22)], 16, "column", 0, FZ, smooth=False)
    f += lathe([(98, 22), (72, 40), (54, 58), (52, 74), (72, 88)], 12, "column", 0, FZ)
    f += lathe([(72, 88), (134, 98), (160, 113), (165, 123), (143, 123), (120, 112), (0, 108)], 14, "column", 0, FZ)
    f += lathe([(30, 108), (19, 122), (29, 132), (18, 143), (0, 148)], 10, "iron_light", 0, FZ)
    solid = lathe([(356, 0), (356, 84), (296, 84), (290, 22), (0, 22)], 12, None, 0, FZ) + lathe([(152, 20), (165, 123), (143, 123), (122, 110), (0, 110)], 10, None, 0, FZ)
    for k in range(4):  # frogs on the rim, spitting into the middle
        t = 45 + 90 * k
        frog = sphere(0, 24, 4, 34, 10, 6, "iron_light", 27) + sphere(0, 44, -16, 25, 9, 6, "iron_light", 19) + tube([(-15, 40, -35), (0, 36, -41), (15, 40, -35)], 4, 5, "iron")
        for sx in (-1, 1):
            frog += sphere(14 * sx, 62, -14, 9, 6, 4, "iron_light") + sphere(14 * sx, 64, -21, 5, 5, 3, "p_yellow")
            frog += sphere(30 * sx, 13, 14, 15, 7, 5, "iron_light", 20) + tube([(20 * sx, 26, -18), (25 * sx, 5, -26)], 7, 5, "iron_light")
        x, z = 327 * math.sin(math.radians(t)), FZ + 327 * math.cos(math.radians(t))
        f += frog.scale(0.92).rot_y(t).move(x, 84, z)
        solid += cylinder(x, 80, z, 30, 56, 6)
    r.prop("fountain", f, solid)
    water = disc(0, 62, FZ, 294, 16, "fountain_water") + disc(0, 117, FZ, 146, 14, "fountain_water")
    falls = Mesh()
    def stream(t, row, wide):
        run = 0
        for (r1, y1), (r0, y0) in zip(row, row[1:]):  # from the top down
            l = math.hypot(r1 - r0, y1 - y0)
            side_ = lambda q, y, s, w: (q * math.sin(t) + s * w * math.cos(t), y, FZ + q * math.cos(t) - s * w * math.sin(t))
            w1, w0 = (lerp(*wide, k) for k in ((row.index((r1, y1))) / (len(row) - 1), (row.index((r0, y0))) / (len(row) - 1)))
            falls.face(side_(r0, y0, -1, w0), side_(r0, y0, 1, w0), side_(r1, y1, 1, w1), side_(r1, y1, -1, w1), mat="fountain_fall", uv=[(0, -run - l), (1, -run - l), (1, -run), (0, -run)])
            run += l
    for k in range(10):
        stream(TAU * k / 10, [(157, 122), (175, 119), (190, 102), (198, 82), (202, 63)], (13, 17))
    for k in range(6):  # the jet on top
        stream(TAU * k / 6, [(3, 146), (12, 176), (28, 188), (52, 181), (74, 152), (90, 119)], (7, 11))
    for k in range(4):
        stream(TAU * (k + 0.5) / 4, [(286, 118), (270, 134), (250, 134), (230, 112), (218, 64)], (5, 9))
    r.add("water", water + falls, mood=False, ao=False)
    a.obj("MODEL_NONE", "bhvWingFountain", (0, 66, FZ), 0, 0, note="sound, and rings where the water comes down")
    a.obj("MODEL_1UP", "bhv1Up", (0, BEAM_Y - 74, PALMS[0][1] + 84), 0, 0, note="on the rim of the hanging basket: drop off the beam")
    for k in range(3):
        a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (236 * math.sin(TAU * k / 3), 24, FZ + 236 * math.cos(TAU * k / 3)), 0, 0, note="wishes")

    # benches, pots, a wheelbarrow of pumpkins, leaves on the floor
    bench = Mesh()
    for s in (-1, 1):
        bench += cbox(118 * s, 0, 0, 22, 74, 84, "iron") + cbox(118 * s, 74, -40, 18, 92, 14, "iron")
    for k in range(3):
        bench += cbox(0, 74, -26 + 28 * k, 290, 12, 22, "wood")
    for k in range(2):
        bench += cbox(0, 108 + 36 * k, -48, 290, 24, 12, "wood")
    for i, (x, z, yaw) in enumerate(((900, -4050, 270), (-900, -4050, 90))):
        r.prop(f"bench_{i}", bench.rot_y(yaw).move(x, 0, z), box(x - 52, -10, z - 145, x + 52, 86, z + 145))
    pk = Mesh()
    for x, z, s, y in ((660, -5120, 74, 0), (800, -5160, 58, 0), (735, -5010, 50, 0), (905, -5060, 66, 0), (-640, -5150, 60, 0)):
        pk += pumpkin(s).rot_y(x).move(x, y, z)
    r.prop("pumpkins", pk, cbox(780, -10, -5100, 330, 100, 200) + cbox(-640, -10, -5150, 110, 90, 110))
    barrow = prism([(-70, -60), (70, -60), (90, 80), (-90, 80)], 60, 130, "clay", bottom=True) + tube([(-60, 66, 60), (-66, 96, 200)], 9, 6, "wood") + tube([(60, 66, 60), (66, 96, 200)], 9, 6, "wood")
    barrow += torus(0, 0, 0, 44, 10, 12, 6, "iron").rot_z(90).move(0, 54, -110) + tube([(-58, 64, -50), (0, 54, -110), (58, 64, -50)], 8, 5, "iron") + cbox(-60, 0, 60, 12, 62, 12, "iron") + cbox(60, 0, 60, 12, 62, 12, "iron")
    barrow += pumpkin(46).move(-30, 116, 10) + pumpkin(38).move(38, 116, -16) + pumpkin(34).move(26, 118, 46)
    r.prop("barrow", barrow.rot_y(150).move(-860, 0, -4990), cbox(-860, -10, -4990, 230, 150, 260))
    can = lathe([(44, 0), (46, 76), (30, 92), (30, 88)], 10, "tin") + tube([(40, 26, 0), (86, 60, 0), (104, 104, 0)], 9, 6, "tin") + tube([(-44, 20, 0), (-84, 60, 0), (-40, 84, 0)], 6, 5, "tin")
    r.prop("can", can.rot_y(30).move(560, 0, -3820), cylinder(560, -10, -3820, 50, 100, 8))
    litter, rng = Mesh(), random.Random(9)
    for i in range(46):
        x, z = rng.gauss(0, 330), N + 110 + abs(rng.gauss(0, 520))
        if abs(x) > 980 or z > -4000:
            continue
        s = rng.uniform(17, 27)
        litter += Mesh().face((-s, 3 + i * 0.05, s), (s, 3 + i * 0.05, s), (s, 3 + i * 0.05, -s), (-s, 3 + i * 0.05, -s), mat="leafy", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]).rot_y(rng.uniform(0, 360)).move(x, 0, z)
    r.add("litter", litter, col=False, ao=False)

    # evening sun from the west
    for i, (z0, z1) in enumerate(zip(RIBS, RIBS[1:])):
        z = (z0 + z1) / 2
        a.light(-X + 90, 470, z, (1.0, 0.62, 0.30), 1500, 0.85, shadow=False)
        a.light(-X + 420, 1050, z, (1.0, 0.70, 0.42), 1100, 0.45, shadow=False)
        if i % 2 == 0:
            m = Mesh()
            for k, y1 in enumerate((SPRING - 20, 420)):
                m.face((-X + 1250 - 330 * k, 6, z + 190), (-X + 1250 - 330 * k, 6, z - 190), (-X + 46, y1, z - 150), (-X + 46, y1, z + 150), mat="sunbeam", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
            r.add(f"beam_{i}", m, mood=False, ao=False)
        for side in (-1, 1):
            zz = z + side * 108
            p = Mesh().face((-X + 330, 0, zz + 92), (-X + 1180, 0, zz + 92), (-X + 1180, 0, zz - 92), (-X + 330, 0, zz - 92), mat="sunpatch", uv=[(0, 0), (0, 1), (1, 1), (1, 0)])
            r.add(f"patch_{i}_{side}", p, mood=False, ao=False)
    a.obj("MODEL_NONE", "bhvWingLeaves", (0, 420, N + 30), 0, 0, note="leaves from the painting")
    a.obj("MODEL_TOAD", "bhvToadMessage", (560, 0, -4320), 215, "DIALOG_174 << 24")
    r.painting(north, 1, 0x33, 0x65, 0x20, "LEVEL_WMH", floor_mat="terracotta")
    return dict(door=south)
