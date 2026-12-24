"""Area 4, room 4: the royal kitchen. x 802..3002, z -1800..-100, 900 high. Stove and copper hood on the north wall, the cake on its table,
counters and shelves of sweets on the south wall."""
import math
import random

import texgen as tg
import textures as tx
from shell import *
from sm64kit import *

X0, X1, Z0, Z1, H = 802, 3002, -1800, -100, 900
CAKE = (1490, -1330)
TABLE_H = 110
TIERS = [(330, 125), (262, 122), (196, 118), (130, 112), (66, 96)]  # radius, height
STOVE = (2210, 860)              # middle, width
WARM = (1.40, 1.28, 1.12)


def materials(L):
    I = "textures/inside/inside_castle_textures."
    L.material("kitchen_floor", tex=tx.kitchen_floor(), tile=410)
    L.material("delft", tex=tx.delft(), tile=220)
    L.material("cream_wall", tex=vanilla(I + "0A000"), tile=(413, 570))
    L.material("beams", tex=tx.beams(), tile=420)
    L.material("sponge", tex=tx.sponge(), tile=(150, 122))
    L.material("gingham", tex=tx.gingham(), tile=170)
    L.material("stove_iron", tex=tx.stove_iron(), tile=190)
    L.material("embers", tex=tx.embers(), tile=(170, 110), shade=False, scroll=(0.05, 0.22), collide=False)
    L.material("flame", tex=tx.flame(), fit=True, layer="transparent", shade=False, two_sided=True, collide=False)
    L.material("steam", tex=tx.steam(), tile=(150, 260), layer="transparent", alpha=0.42, shade=False, scroll=(0.0, -0.35), two_sided=True, collide=False)
    L.material("sack", tex=tx.sackcloth(), tile=140)
    L.material("copper", tex=tg.metal(32, 32, "#e08850"), envmap=True, tint=(1.0, 0.80, 0.68))
    L.material("copper_dull", tint=(0.72, 0.36, 0.20))
    for i, (f, l) in enumerate((("#e8566a", "#c83a3a"), ("#3fa85a", "#2f62b8"), ("#f0a020", "#7a4a24"), ("#8a5ad0", "#c83a3a"))):
        L.material(f"jar_{i}", tex=tx.jar(f, l, i), tile=(110, 84), collide=False)
    L.material("ginger", tex=tx.ginger(), fit=True, layer="alpha", two_sided=True, collide=False)
    L.material("i_pink", tint=(1.0, 0.56, 0.72))
    L.material("i_white", tint=(1.0, 0.97, 0.92))
    L.material("i_mint", tint=(0.60, 0.92, 0.76))
    L.material("i_choc", tint=(0.36, 0.18, 0.11))
    L.material("cherry", tint=(0.90, 0.08, 0.14), collide=False)
    L.material("mint_stripe", tex=tg.stripes(16, 16, "#e8283a", "#fff6f0", angle=45, repeat=1), tile=70, collide=False)
    L.material("fire_glow", tex=tg.glow(32, 32, "#ff9a3a", 1.4), fit=True, layer="transparent", alpha=0.75, shade=False, two_sided=True, collide=False)


def models(L):
    m = lathe([(0, 0), (62, 0), (84, 12), (90, 52), (96, 56), (92, 60)], 14, "copper") + lathe([(86, 56), (78, 16), (0, 8)], 14, "copper_dull")
    pan = m.rot_x(90).move(0, -250, 14) + tube([(0, -160, 0), (0, -60, 0), (0, 0, 0)], 9, 6, "dark_iron", scales=[1.2, 0.8, 0.8]) + torus(0, 0, 0, 16, 4, 8, 5, "dark_iron").rot_x(90)
    L.model("pan", lit=False, cull=500).add("pan", tint(pan.scale(0.86), (1.3, 1.15, 1.0)), col=False)
    f = Mesh()
    for t in (0, 60, 120):
        f += Mesh().face((-60, 0, 0), (60, 0, 0), (60, 150, 0), (-60, 150, 0), mat="flame", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]).rot_y(t)
    L.model("fire", lit=False, cull=300).add("fire", f, col=False)
    L.model("flame", lit=False, cull=200, billboard=True).add("flame", Mesh().face((-15, 0, 0), (15, 0, 0), (15, 40, 0), (-15, 40, 0), mat="flame", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]), col=False)


def drips(r, y, h, mat, seed, n):
    """Icing: a lid with a wavy, thick edge that has run down the side."""
    rng = random.Random(seed)
    m = lathe([(r + 13, y - 20), (r + 15, y - 5), (r + 4, y + 7), (max(0, r - 16), y + 8)], n * 2, mat)
    k = 2 * n
    low = [rng.uniform(0.10, 0.26) * h if i % 2 else rng.uniform(0.40, 0.72) * h for i in range(k)]
    for i in range(k):
        a0, a1, am = TAU * i / k, TAU * (i + 1) / k, TAU * (i + 0.5) / k
        p = lambda a, y_, e=13: ((r + e) * math.sin(a), y_, (r + e) * math.cos(a))
        l0, l1 = (low[i] + low[i - 1]) / 2, (low[i] + low[(i + 1) % k]) / 2
        mid = low[i]
        m.face(p(a0, y - 18 - l0, 9), p(am, y - 18 - mid, 9), p(am, y - 18), p(a0, y - 18), mat=mat, smooth=True)
        m.face(p(am, y - 18 - mid, 9), p(a1, y - 18 - l1, 9), p(a1, y - 18), p(am, y - 18), mat=mat, smooth=True)
        m.face(p(a0, y - 18 - l0, 0), p(am, y - 18 - mid - 5, 0), p(am, y - 18 - mid, 9), p(a0, y - 18 - l0, 9), mat=mat)
        m.face(p(am, y - 18 - mid - 5, 0), p(a1, y - 18 - l1, 0), p(a1, y - 18 - l1, 9), p(am, y - 18 - mid, 9), mat=mat)
    return m


def cake():
    """An absurdly tall cake on (0, 0, 0). Returns the mesh, its collision and where the candles burn."""
    m, solid, y, flames = Mesh(), Mesh(), 0, []
    ice = ["i_pink", "i_white", "i_mint", "i_pink", "i_white"]
    for i, (r, h) in enumerate(TIERS):
        n = [24, 20, 16, 12, 10][i]
        m += cylinder(0, y, 0, r, h, n, "sponge", bottom=False, top=False)
        m += drips(r, y + h, h, ice[i], i * 7 + 2, [11, 9, 7, 5, 4][i]) + disc(0, y + h + 7.5, 0, r - 8, n, ice[i])
        for k in range([18, 15, 11, 8, 0][i]):  # a string of cream along the foot of the next tier
            a = TAU * k / [18, 15, 11, 8, 1][i]
            q = r - 14
            m += sphere(q * math.sin(a), y + h + 9, q * math.cos(a), 15, 6, 4, "i_white" if ice[i] != "i_white" else "i_pink", 13)
        if i < 4:
            nr = TIERS[i + 1][0]
            for k in range(3 + (i == 0) * 2):
                a = TAU * (k + 0.3 * i) / (3 + (i == 0) * 2) + 0.4
                q = (r + nr) / 2 - 4
                m += sphere(q * math.sin(a), y + h + 24, q * math.cos(a), 18, 8, 5, "cherry")
        solid += cylinder(0, y, 0, r + 6, h + 8, n, bottom=False)
        y += h
    for k in range(5):
        a = TAU * k / 5
        x, z = 40 * math.sin(a), 40 * math.cos(a)
        m += cylinder(x, y + 4, z, 6, 62, 6, "mint_stripe")
        flames.append((x, y + 64, z))
    return m, solid, flames, y


def cupboard(w, h, d, doors=2):
    """Base unit with doors; +z is the front."""
    m = cbox(0, 0, 0, w, h - 16, d - 14, "p_sky", skip=("bottom", "top", "back")) + cbox(0, h - 16, 4, w + 12, 16, d + 14, "column", skip=("back",))
    dw = (w - 20) / doors
    for i in range(doors):
        x = -w / 2 + 10 + dw * (i + 0.5)
        m += cbox(x, 14, d / 2 - 4, dw - 14, h - 46, 10, "p_white", skip=("back",)) + cbox(x, 30, d / 2 + 1, dw - 48, h - 78, 7, "p_sky", skip=("back",))
        m += sphere(x + (dw / 2 - 16) * (1 if i % 2 == 0 else -1), h * 0.55, d / 2 + 8, 7, 6, 4, "gilded")
    return m


def jar(i, s=1.0):
    return lathe([(34 * s, 0), (36 * s, 6), (36 * s, 72 * s), (30 * s, 78 * s), (30 * s, 92 * s), (0, 94 * s)], 9, f"jar_{i % 4}")


def sack(seed=0):
    m = lathe([(66, 0), (82, 24), (80, 84), (60, 118), (34, 132), (44, 152), (30, 158)], 10, "sack") + lathe([(37, 128), (40, 134), (37, 140)], 10, "wood")
    rng = random.Random(seed)
    return m.warp(lambda p: (p[0] * 1.1 + p[1] * 0.10 * rng.choice((1, 1)), p[1], p[2]))


def build(L, a):
    r = Room(L, a, 4, WARM)
    xc, zc = (X0 + X1) / 2, (Z0 + Z1) / 2
    west, east = Wall(X0, zc, 90, Z1 - Z0), Wall(X1, zc, 270, Z1 - Z0)
    north, south = Wall(xc, Z0, 0, X1 - X0), Wall(xc, Z1, 180, X1 - X0)
    west.door()
    east.painting()
    south.window(-60, 400, 340, 340, 0)
    bands = [(-30, 330, "delft"), (330, H, "cream_wall")]
    for n, w in dict(west=west, east=east, north=north, south=south).items():
        gaps = [(-90, 90)] if n == "west" else []
        r.add(n, w.mesh(bands, us=steps(-w.w / 2, w.w / 2, 6), ys=(170, 600)))
        r.add("skirt_" + n, rail(w, 0, 26, 12, "wood", gaps=gaps), col=False)
        r.add("dado_" + n, rail(w, 322, 22, 18, "wood", gaps=[(-320, 320)] if n == "east" else []), col=False)
    r.add("ceiling", slab(steps(X0, X1, 6), steps(Z0, Z1, 5), H, "beams", up=False))
    joists = Mesh()
    for i in range(6):
        joists += box(lerp(X0, X1, (i + 0.5) / 6) - 34, H - 62, Z0, lerp(X0, X1, (i + 0.5) / 6) + 34, H, Z1, "wood", skip=("top", "front", "back"))
    r.add("joists", joists, col=False)
    r.add("window", south.reveal(-60, 400, 340, 340, 60, "column", 0, "column"))
    r.add("glass", south.put(Mesh().face((-170, 0, -60), (170, 0, -60), (170, 340, -60), (-170, 340, -60), mat="lattice", uv=[(0, 0.2), (1, 0.2), (1, 1), (0, 1)]), -60, 400), mood=False, ao=False)
    curtains = Mesh()
    for s in (-1, 1):
        for i in range(5):
            x0, x1 = s * (200 - i * 24), s * (200 - (i + 1) * 24)
            q = [(x1, 0, 14 + 9 * ((i + 1) % 2)), (x0, 0, 14 + 9 * (i % 2)), (x0, 372, 14 + 9 * (i % 2)), (x1, 372, 14 + 9 * ((i + 1) % 2))]
            curtains.face(*(q if s < 0 else q)[::1 if s > 0 else -1], mat="gingham")
    for i in range(10):
        curtains.face((-210 + i * 42, 310, 26 + 9 * (i % 2)), (-168 + i * 42, 310, 26 + 9 * ((i + 1) % 2)), (-168 + i * 42, 376, 26 + 9 * ((i + 1) % 2)), (-210 + i * 42, 376, 26 + 9 * (i % 2)), mat="gingham")
    r.prop("curtains", south.put(curtains + tube([(-224, 378, 22), (224, 378, 22)], 8, 6, "gilded"), -60, 390))
    xs, zs = [*steps(X0, X1 - 102, 6), X1], sorted({*steps(Z0, Z1, 6), zc - 307, zc + 307, zc - 102, zc + 102})
    r.add("floor", slab(xs, zs, 0, "kitchen_floor", skip=lambda x, z: x > X1 - 102 and abs(z - zc) < 307))

    # table and cake
    cx, cz = CAKE
    t = Mesh()
    t += cbox(0, TABLE_H - 16, 0, 830, 16, 780, "wood") + cbox(0, TABLE_H, 0, 700, 2, 786, "gingham", skip=("bottom",))
    for s in (-1, 1):
        n = 14
        for i in range(n):
            x0, x1 = -350 + 700 * i / n, -350 + 700 * (i + 1) / n
            d0, d1 = 48 + 10 * (i % 2), 48 + 10 * ((i + 1) % 2)
            q = [(x0, TABLE_H - d0, 398 * s), (x1, TABLE_H - d1, 398 * s), (x1, TABLE_H + 2, 393 * s), (x0, TABLE_H + 2, 393 * s)]
            t.face(*(q if s > 0 else q[::-1]), mat="gingham")
        for z in (-330, 330):
            t += lathe([(30, 0), (34, 10), (22, 26), (30, 60), (24, 94)], 8, "wood", 370 * s, z)
    r.prop("table", t.move(cx, 0, cz), cbox(cx, 0, cz, 830, TABLE_H + 2, 786))
    plate = lathe([(350, 0), (372, 10), (372, 14), (330, 6), (0, 6)], 24, "p_white")
    m, solid, flames, top = cake()
    r.prop("cake", (plate + m.move(0, 6, 0)).move(cx, TABLE_H + 2, cz), solid.move(cx, TABLE_H + 8, cz))
    for i, (x, y, z) in enumerate(flames):
        a.obj("MODEL_WING_FLAME", "bhvWingFlicker", (cx + x, TABLE_H + 8 + y, cz + z), 0, "0x1C000000")
    a.obj("MODEL_1UP", "bhv1Up", (cx, TABLE_H + 8 + top + 12, cz), 0, 0, note="on top of the cake")
    a.light(cx, 860, cz + 60, (1.0, 0.78, 0.5), 620, 0.6, shadow=False)
    mess = Mesh()
    for i, (x, z, yaw) in enumerate(((330, 350, 20), (-372, 300, 140), (372, -100, 70))):
        mess += lathe([(30, 0), (44, 40), (40, 44)], 9, "p_white").move(x * 1.02, 0, z) if i < 2 else Mesh()
    r.prop("bowls", mess.move(cx, TABLE_H + 2, cz))

    # stove, hood, pots
    sx, sw = STOVE
    sz = Z0 + 140
    st = cbox(0, 0, 0, sw, 190, 280, "stove_iron", skip=("bottom", "back", "top")) + cbox(0, 190, 6, sw + 24, 16, 300, "stove_iron", skip=("back",))
    for x in (-270, 0, 270):
        w = 180
        st += box(x - w / 2 - 14, 44, 140, x + w / 2 + 14, 58, 152, "copper_dull") + box(x - w / 2 - 14, 144, 140, x + w / 2 + 14, 158, 152, "copper_dull")
        st += box(x - w / 2 - 14, 58, 140, x - w / 2, 144, 152, "copper_dull") + box(x + w / 2, 58, 140, x + w / 2 + 14, 144, 152, "copper_dull")
        for i in range(1, 5):
            st += box(x - w / 2 + w * i / 5 - 5, 58, 140, x - w / 2 + w * i / 5 + 5, 144, 149, "dark_iron")
    r.prop("stove", st.move(sx, 0, sz), cbox(sx, -10, sz, sw + 24, 216, 296))
    glow = Mesh()
    for x in (-270, 0, 270):
        glow.face((sx + x - 90, 58, sz + 141), (sx + x + 90, 58, sz + 141), (sx + x + 90, 144, sz + 141), (sx + x - 90, 144, sz + 141), mat="embers")
        glow.face((sx + x - 190, 5, sz + 380), (sx + x + 190, 5, sz + 380), (sx + x + 190, 5, sz + 110), (sx + x - 190, 5, sz + 110), mat="fire_glow", uv=[(0, 0.1), (1, 0.1), (1, 0.62), (0, 0.62)])
        a.light(sx + x, 90, sz + 230, (1.0, 0.46, 0.14), 640, 1.0, shadow=False)
    r.add("glow", glow, mood=False, ao=False)
    pots, steam = Mesh(), Mesh()
    for x, s, lid in ((-280, 1.0, False), (-30, 1.25, True), (270, 0.9, False)):
        p = lathe([(60, 0), (72, 10), (72, 90), (80, 94), (80, 100), (66, 100)], 14, "copper") + disc(0, 84, 0, 72, 14, "i_choc" if x < 0 else "i_pink")
        if lid:
            p += lathe([(80, 100), (60, 120), (14, 130), (14, 142), (22, 150), (0, 158)], 14, "copper")
        for q in (-1, 1):
            p += tube([(72 * q, 74, -22), (102 * q, 78, 0), (72 * q, 74, 22)], 7, 5, "dark_iron")
        pots += p.scale(s).move(sx + x, 206, sz + 20)
        if not lid:
            for t in (0, 90):
                steam += Mesh().face((-58, 0, 0), (58, 0, 0), (84, 250, 0), (-84, 250, 0), mat="steam", uv=[(0, 0), (150, 0), (150, 250), (0, 250)]).rot_y(t + 30).move(sx + x, 206 + 88 * s, sz + 20)
    r.prop("pots", pots, cbox(sx, 206, sz + 20, 700, 100, 130))
    r.add("steam", steam, mood=False, ao=False, col=False)
    # the hood: copper, wide at the bottom, into the ceiling
    hood = Mesh()
    lv = [(480, 450, 170), (450, 486, 160), (300, 640, 100), (160, 740, 62), (150, H, 58)]  # half width, y, half depth
    pt = lambda k, sx_, sz_: (sx + sx_ * lv[k][0], lv[k][1], Z0 + 2 + (lv[k][2] * 2 if sz_ > 0 else 0))
    for k in range(len(lv) - 1):
        hood.face(pt(k, -1, 1), pt(k, 1, 1), pt(k + 1, 1, 1), pt(k + 1, -1, 1), mat="copper")
        hood.face(pt(k, 1, 1), pt(k, 1, -1), pt(k + 1, 1, -1), pt(k + 1, 1, 1), mat="copper")
        hood.face(pt(k, -1, -1), pt(k, -1, 1), pt(k + 1, -1, 1), pt(k + 1, -1, -1), mat="copper")
    hood.face(pt(0, -1, -1), pt(0, 1, -1), pt(0, 1, 1), pt(0, -1, 1), mat="copper_dull")
    hood += box(sx - 492, 442, Z0 + 2, sx + 492, 462, Z0 + 356, "gilded", skip=("back",)) + box(sx - 312, 632, Z0 + 2, sx + 312, 650, Z0 + 212, "gilded", skip=("back",))
    r.add("hood", hood)
    a.light(sx, 400, sz + 160, (1.0, 0.56, 0.24), 700, 0.6, shadow=False)

    # pans on their rail
    rack = tube([(1980, 640, -1410), (2760, 640, -1410)], 9, 6, "dark_iron")
    for x in (2000, 2740):
        rack += tube([(x, 640, -1410), (x, H - 40, -1410)], 7, 5, "dark_iron")
    r.prop("rack", rack, ao=False)
    for i in range(4):
        a.obj("MODEL_WING_PAN", "bhvWingDangle", (2070 + i * 200, 630, -1410), 0, "0x30010000", note="pan: jump against it")

    # south side: counters, sink, shelves
    for i, (x, w, d) in enumerate(((1130, 420, 2), (1560, 420, 2), (1990, 420, 2), (2420, 420, 2))):
        r.prop(f"unit_{i}", cupboard(w, 150, 190, d).rot_y(180).move(x, 0, Z1 - 96), cbox(x, -10, Z1 - 100, w + 14, 160, 204))
    shelf = Mesh()
    for y in (400, 560):
        for x0, x1 in ((940, 1660), (2200, 2720)):
            shelf += box(x0, y - 18, Z1 - 100, x1, y, Z1, "wood", skip=("back",))
            for x in (x0 + 40, x1 - 40):
                shelf += prism([(0, 0), (0, -70), (12, -70), (80, -10), (80, 0)], -9, 9, "wood").rot_x(-90).rot_y(90).move(x, y - 18, Z1)
    r.add("shelves", shelf)
    goods, rng = Mesh(), random.Random(12)
    for y in (400, 560):
        for x0, x1 in ((970, 1640), (2230, 2700)):
            x, i = x0 + 40, 0
            while x < x1 - 20:
                k = rng.random()
                if k < 0.66:
                    s = rng.uniform(0.85, 1.2)
                    goods += jar(rng.randrange(4), s).move(x, y, Z1 - 50)
                    x += 86 * s
                elif k < 0.85:
                    goods += lathe([(48, 0), (50, 8), (8, 10), (6, 40), (52, 50), (54, 54), (0, 52)], 12, "p_white").move(x + 16, y, Z1 - 50) + sphere(x + 16, y + 62, Z1 - 50, 28, 8, 5, "i_pink", 22) + sphere(x + 16, y + 90, Z1 - 50, 9, 6, 4, "cherry")
                    x += 124
                else:
                    x += 60
    for i in range(5):
        goods += Mesh().face((-38, 0, 0), (38, 0, 0), (38, 84, 0), (-38, 84, 0), mat="ginger", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]).rot_x(-14).rot_y(180).move(1420 + i * 84, 152, Z1 - 60)
    goods += cbox(1590, 150, Z1 - 70, 440, 8, 110, "p_white")
    goods += lathe([(60, 0), (84, 40), (80, 46), (60, 40)], 14, "copper").move(2340, 150, Z1 - 110) + sphere(2340, 186, Z1 - 110, 66, 12, 5, "i_white", 34)
    goods += tube([(2352, 196, Z1 - 116), (2412, 290, Z1 - 150)], 8, 6, "wood", scales=[1.5, 1])
    goods += (cylinder(0, 0, 0, 24, 170, 10, "wood") + cylinder(0, -34, 0, 10, 238, 8, "wood")).rot_z(90).rot_y(14).move(2110, 176, Z1 - 100)
    r.prop("goods", goods)
    # sink
    sink = box(1010, 152, Z1 - 176, 1250, 158, Z1 - 30, "p_white") + tube([(1130, 158, Z1 - 34), (1130, 226, Z1 - 34), (1130, 240, Z1 - 66), (1130, 214, Z1 - 92)], 9, 6, "gilded")
    r.prop("sink", sink + slab([1026, 1234], [Z1 - 162, Z1 - 46], 159, "fountain_water"), ao=False)
    # flour, candy canes, a barrel of them beside the painting
    bags = sack(1).move(1010, 0, -1650) + sack(2).rot_y(80).scale(0.9).move(1010, 0, -1480) + sack(3).rot_y(200).scale(0.8).move(1130, 0, -1690)
    r.prop("sacks", bags, cbox(1040, -10, -1600, 230, 140, 330))
    barrel = lathe([(74, 0), (92, 60), (92, 100), (76, 158), (66, 158)], 12, "wood") + lathe([(88, 34), (92, 42), (93, 52)], 12, "gilded") + lathe([(93, 108), (92, 118), (88, 126)], 12, "gilded") + disc(0, 144, 0, 70, 12, "i_choc")
    canes = Mesh()
    rng = random.Random(4)
    for i in range(7):
        t = TAU * i / 7
        h = rng.uniform(250, 330)
        path = [(0, 140, 0), (0, h, 0)] + [(34 - 34 * math.cos(math.pi * k / 4), h + 34 * math.sin(math.pi * k / 4), 0) for k in range(1, 5)] + [(68, h - 24, 0)]
        canes += tube(path, 10, 6, "mint_stripe").rot_z(rng.uniform(-9, 9)).rot_y(math.degrees(t)).move(36 * math.cos(t), 0, 36 * math.sin(t))
    for i, z in enumerate((-1560, -330)):
        r.prop(f"barrel_{i}", (barrel + canes).rot_y(40 * i).move(2890, 0, z), cylinder(2890, -10, z, 90, 170, 10))
    lolly = Mesh()
    a.light(xc + 500, 760, zc, (1.0, 0.86, 0.62), 1500, 0.55, shadow=False)
    a.light(X1 - 330, 420, zc, (1.0, 0.84, 0.66), 760, 0.35, shadow=False)
    lamp = Mesh()
    for x in (2320,):
        lamp += tube([(x, 700, zc), (x, H, zc)], 5, 5, "dark_iron", caps=False) + lathe([(120, 640), (112, 650), (60, 700), (16, 716), (0, 720)], 14, "copper", x, zc) + disc(x, 652, zc, 104, 14, "lamp_white").flip() + sphere(x, 640, zc, 30, 8, 6, "lamp_white")
    r.prop("lamp", lamp, ao=False)
    for i in range(4):
        a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (sx - 330 + 220 * i, 470, Z0 + 270), 0, 0, note="on the hood's rim")
    a.obj("MODEL_TOAD", "bhvToadMessage", (1900, 0, -480), 160, "DIALOG_175 << 24")
    r.painting(east, 2, 0x34, 0x66, 0x21, "LEVEL_SSS", floor_mat="kitchen_floor")
    return dict(door=west)
