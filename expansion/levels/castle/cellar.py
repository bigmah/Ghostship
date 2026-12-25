"""Area 6: the old cellar. x -1100..1100, z -1500 (painting) .. 1500 (door). A vaulted nave with an aisle on both sides, where somebody has put
away a whole fair. A hole behind the barrels in the west aisle leads to a small den."""
import math
import random

import texgen as tg
import textures as tx
from shell import *
from sm64kit import *

X, Z = 1100, 1500
NAVE, PIER = 600, 110            # half width of the nave, thickness of the arcades
SPRING, APEX = 520, 900
ASPRING, AAPEX = 500, 640
BAYS = [1200, 600, 0, -600, -1200]
LAMP_Z = 130
DEN = (-1202, -1700, 200, 760)   # x0, x1, z0, z1 behind the west wall
DUSK = (1.02, 0.90, 0.96)


def materials(L):
    L.material("damp_brick", tex=tx.damp_brick(), tile=420)
    L.material("clean_brick", tex=tx.damp_brick(False), tile=420)
    L.material("whitewash", tex=tx.whitewash(), fit=True, layer="transparent_decal", collide=False)
    L.material("cobbles", tex=tx.cobbles(), tile=470)
    L.material("canvas_red", tex=tx.canvas_stripes(), tile=(240, 240))
    L.material("canvas_blue", tex=tx.canvas_stripes("#3a4a8c", "#d8d0c0", 5), tile=(240, 240))
    L.material("ticket_sign", tex=tx.ticket_sign(), fit=True, collide=False)
    L.material("barrel", tex=tx.barrel_wood(), tile=(120, 150))
    L.material("crate", tex=tg.planks(32, 32, "#9a7040", n=3, seed=8), tile=130)
    for k, s in (("wheel", 1), ("tent", 2), ("ghost", 3), ("strong", 4)):
        L.material("poster_" + k, tex=tx.poster(k, s), fit=True, layer="alpha", collide=False)
    L.material("bulb_on", tint=(1.0, 0.84, 0.46), shade=False, collide=False)
    L.material("bulb_off", tint=(0.45, 0.42, 0.40), collide=False)
    L.material("glass_lamp", tint=(1.0, 0.93, 0.70), shade=False, collide=False)
    L.material("lampcone", tex=tx.cone_light(), fit=True, layer="transparent", shade=False, tint=(1.0, 0.82, 0.48), collide=False)
    L.material("lamppool", tex=tg.glow(32, 32, "#ffffff", 1.1), fit=True, layer="transparent_decal", shade=False, alpha=0.55, tint=(1.0, 0.76, 0.40), collide=False)
    L.material("violet", tex=tg.glow(32, 32, "#ffffff", 1.2), fit=True, layer="transparent_decal", shade=False, alpha=0.40, tint=(0.62, 0.36, 1.0), collide=False)
    L.material("grate_beam", tex=tx.beam(), fit=True, layer="transparent", shade=False, alpha=0.20, tint=(0.70, 0.66, 1.0), two_sided=True, collide=False)
    L.material("horse_paint", tint=(0.93, 0.90, 0.88))


def models(L):
    rope = -470
    m = tube([(0, 0, 0), (0, rope + 60, 0)], 5, 5, "dark_iron", caps=False) + lathe([(96, rope - 4), (88, rope + 10), (40, rope + 44), (14, rope + 62), (0, rope + 66)], 12, "p_green")
    m += lathe([(90, rope - 2), (36, rope + 40), (0, rope + 44)], 12, "glass_lamp").flip() + sphere(0, rope + 6, 0, 24, 9, 6, "glass_lamp", 30)
    cone_ = Mesh()
    for k in range(12):  # an open cone of light, seen from outside only
        a0, a1 = TAU * k / 12, TAU * (k + 1) / 12
        p = lambda t, q, y: (q * math.sin(t), y, q * math.cos(t))
        cone_.face(p(a0, 330, rope - 400), p(a1, 330, rope - 400), p(a1, 80, rope), p(a0, 80, rope), mat="lampcone", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    L.model("lamp", lit=False, cull=1200).add("lamp", m, col=False).add("cone", cone_, col=False)
    L.model("lamp_pool", lit=False, cull=900).add("pool", Mesh().face((-430, 0, 430), (430, 0, 430), (430, 0, -430), (-430, 0, -430), mat="lamppool", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]), col=False)
    b = sphere(0, 0, 0, 46, 12, 8, "p_red", 54) + cone(0, -66, 0, 9, 14, 6, "p_red") + tube([(0, -64, 0), (6, -120, 4), (-5, -180, -3), (4, -240, 0)], 2, 4, "p_white", caps=False)
    L.model("balloon", lit=False, cull=500).add("balloon", b, col=False)


def barrel(r=70, h=170):
    """Standing on (0, 0, 0)."""
    m = lathe([(r * 0.80, 0), (r * 0.96, h * 0.25), (r, h * 0.5), (r * 0.96, h * 0.75), (r * 0.80, h), (r * 0.72, h), (r * 0.70, h - 10), (0, h - 10)], 12, "barrel")
    for t in (0.10, 0.30, 0.70, 0.90):
        w = lerp(r * 0.80, r, math.sin(math.pi * t) ** 0.7) + 3
        m += lathe([(w - 2, h * t - 7), (w + 2, h * t - 6), (w + 2, h * t + 6), (w - 2, h * t + 7)], 12, "dark_iron")
    return m


def cask(r=120, l=230):
    """A big barrel on its side, axis along x, with a tap."""
    m = barrel(r, l).move(0, -l / 2, 0) + lathe([(0, 0), (r * 0.72, 0)], 12, "barrel").move(0, -l / 2 + 8, 0).flip()
    return m.rot_z(-90).move(0, r, 0)


def crate(s=120):
    t = s * 0.1
    m = cbox(0, 4, 0, s - 14, s - 14, s - 14, "crate")
    for x in (-1, 1):
        for z in (-1, 1):
            m += cbox(x * (s - t) / 2, 0, z * (s - t) / 2, t, s, t, "wood")
    for y in (0, s - t):
        m += box(-s / 2, y, -s / 2, s / 2, y + t, -s / 2 + t, "wood") + box(-s / 2, y, s / 2 - t, s / 2, y + t, s / 2, "wood")
        m += box(-s / 2, y, -s / 2, -s / 2 + t, y + t, s / 2, "wood") + box(s / 2 - t, y, -s / 2, s / 2, y + t, s / 2, "wood")
    return m


def carousel_horse():
    """On its brass pole, leaping; most of it under a dust sheet that has slipped."""
    m = sphere(0, 0, 0, 58, 12, 8, "horse_paint", 112).rot_x(86).move(0, 262, 0)
    m += tube([(0, 280, 70), (0, 344, 116), (0, 398, 138)], 42, 9, "horse_paint", scales=[1.25, 0.9, 0.78]) + tube([(0, 402, 126), (0, 392, 172), (0, 350, 214)], 31, 8, "horse_paint", scales=[1.0, 0.95, 0.62])
    for s in (-1, 1):
        m += cone(17 * s, 426, 122, 11, 34, 6, "horse_paint") + sphere(29 * s, 402, 158, 8, 6, 4, "p_ink", 10)
        for hip, knee, hoof, r0 in (((30 * s, 236, 80), (40 * s, 184, 150 - 20 * s), (38 * s, 128, 120 - 20 * s), 24), ((32 * s, 240, -84), (42 * s, 184, -140 - 16 * s), (40 * s, 122, -198 - 16 * s), 27)):
            m += tube([hip, knee], r0, 8, "horse_paint", scales=[1.15, 0.72]) + sphere(*knee, r0 * 0.74, 8, 6, "horse_paint") + tube([knee, hoof], r0, 8, "horse_paint", scales=[0.70, 0.55])
            m += cylinder(hoof[0], hoof[1] - 14, hoof[2], r0 * 0.74, 24, 8, "brass_dark")
    for i in range(7):
        t = i / 6
        m += sphere(0, lerp(446, 316, t), lerp(100, 34, t), 20, 7, 5, "p_yellow", 27)
    m += tube([(0, 290, -104), (0, 306, -150), (0, 250, -196), (0, 180, -214)], 22, 7, "p_yellow", scales=[0.7, 1, 0.95, 0.3])
    m += tube([(-36, 380, 176), (0, 372, 208), (36, 380, 176)], 6, 5, "p_red") + tube([(-34, 420, 140), (0, 442, 120), (34, 420, 140)], 6, 5, "p_red")
    m += cylinder(0, 26, 20, 11, 620, 8, "brass_flat") + lathe([(120, 0), (124, 14), (40, 26), (22, 40)], 14, "brass_dark", 0, 20)
    # the sheet: over the back, down to both sides
    sheet = Mesh()
    nz, nx = 12, 14
    rng = random.Random(3)
    pt = {}
    for j in range(nz + 1):
        z = lerp(-150, 70, j / nz)
        back = 326 + 14 * math.cos((z + 40) / 60)
        low = lerp(96, 150, j / nz)
        for i in range(nx + 1):
            t = 2 * i / nx - 1
            d = abs(t)
            x = (76 * math.sin(min(1, d * 2.6) * math.pi / 2) + 22 * d * (1 + 0.6 * math.sin(j * 1.9 + (t > 0) * 2))) * (1 if t > 0 else -1)
            y = back - (back - low) * max(0, (d - 0.22) / 0.78) ** 1.1 - 10 * d
            if d > 0.99:
                y += rng.uniform(-18, 14)
            pt[i, j] = (x, y, z)
    for j in range(nz):
        for i in range(nx):
            sheet.face(pt[i, j + 1], pt[i + 1, j + 1], pt[i + 1, j], pt[i, j], mat="linen", smooth=True)
    return m + sheet + sheet.flip()


def booth():
    """Ticket booth, 300 wide, 460 high; +z is the front."""
    m = cbox(0, 0, 0, 290, 170, 250, "canvas_red", skip=("bottom", "top")) + cbox(0, 0, 0, 306, 26, 266, "wood", skip=("bottom",)) + cbox(0, 170, 10, 330, 18, 290, "wood")
    for s in (-1, 1):
        for z in (-112, 112):
            m += cbox(133 * s, 188, z, 24, 190, 24, "wood", skip=("top", "bottom"))
        m += cbox(135 * s, 188, 0, 12, 190, 200, "canvas_red", skip=("top", "bottom"))
    m += cbox(0, 188, -118, 250, 190, 12, "canvas_red", skip=("top", "bottom"))
    # shutter half down, black behind it
    m += cbox(0, 188, -20, 240, 190, 4, "black", skip=("top", "bottom")) + cbox(0, 262, 96, 244, 116, 8, "crate")
    m += cbox(0, 372, 0, 320, 22, 280, "wood")
    # scalloped roof
    for k in range(4):
        a, b = [(-172, 150), (172, 150), (172, -150), (-172, -150)][k], [(172, 150), (172, -150), (-172, -150), (-172, 150)][k]
        m += Mesh().face((a[0], 394, a[1]), (b[0], 394, b[1]), (0, 520, 0), mat="canvas_red")
        n = 6
        for i in range(n):
            p, q = [lerp(a[j], b[j], i / n) for j in (0, 1)], [lerp(a[j], b[j], (i + 1) / n) for j in (0, 1)]
            mid = [(p[j] + q[j]) / 2 for j in (0, 1)]
            m += Mesh().face((p[0], 396, p[1]), (p[0], 372, p[1]), (mid[0], 352, mid[1]), (q[0], 372, q[1]), (q[0], 396, q[1]), mat="p_yellow" if i % 2 else "p_red").two_sided()
    m += sphere(0, 528, 0, 16, 8, 6, "brass_flat")
    m += Mesh().face((-112, 396, 156), (112, 396, 156), (112, 500, 148), (-112, 500, 148), mat="ticket_sign", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]) + cbox(0, 392, 148, 236, 8, 14, "wood") + cbox(0, 392, 142, 232, 112, 6, "wood")
    for i in range(7):
        m += sphere(-114 + 38 * i, 508, 154, 9, 6, 4, "bulb_on" if i in (1, 5) else "bulb_off")
    return m


def build(L, a):
    r = Room(L, a, 1, DUSK)
    south, north = Wall(0, Z, 180, 2 * X), Wall(0, -Z, 0, 2 * X)
    west, east = Wall(-X, 0, 90, 2 * Z), Wall(X, 0, 270, 2 * Z)
    south.door()
    north.painting()
    den_z = (DEN[2] + DEN[3]) / 2
    west.window(-den_z, 0, 170, 230, 85)
    east.window(-600, 330, 240, 150, 0)
    aisle = [(-30, 60, "garden_stone"), (60, 260, "clean_brick"), (260, ASPRING, "damp_brick", -200)]
    r.add("west", west.mesh(aisle, us=steps(-Z, Z, 10), ys=(260,))).add("east", east.mesh(aisle, us=steps(-Z, Z, 10), ys=(260,)))
    ends = Mesh()
    for w, n in ((south, "south"), (north, "north")):
        r.add(n, w.mesh([(-30, 60, "garden_stone"), (60, 260, "clean_brick"), (260, 720, "damp_brick", -200)], us=(-NAVE, NAVE), ys=(260, SPRING)))
        lun = Mesh()
        pts = [(NAVE * math.cos(math.pi * i / 12), SPRING + (APEX - SPRING) * math.sin(math.pi * i / 12)) for i in range(13)]
        for p, q in zip(pts, pts[1:]):
            pa, qa = (p[0], max(p[1], 720)), (q[0], max(q[1], 720))
            if pa[1] > 720 or qa[1] > 720:
                lun.face((p[0], 720, 0), pa + (0,), qa + (0,), (q[0], 720, 0), mat="damp_brick") if min(pa[1], qa[1]) > 720 else lun.face(*[c for c in ((p[0], 720, 0), pa + (0,), qa + (0,), (q[0], 720, 0)) if True][0:4], mat="damp_brick")
        lun.faces = [f for f in lun.faces if len({tuple(round(c, 3) for c in p) for p in f.pts}) >= 3]
        for f in lun.faces:  # drop doubled corners
            seen = []
            for p in f.pts:
                if not seen or max(abs(a_ - b_) for a_, b_ in zip(seen[-1], p)) > 0.01:
                    seen.append(p)
            f.pts, f.uv = seen, [(p[0], p[1] - 60) for p in seen]
        r.add(n + "_lunette", w.put(lun))

    # arcades between the nave and the aisles
    for s in (-1, 1):
        faces = [Wall(s * NAVE, 0, 270 if s > 0 else 90, 2 * Z), Wall(s * (NAVE + PIER), 0, 90 if s > 0 else 270, 2 * Z)]
        for k, w in enumerate(faces):
            for z in BAYS:
                u = (z if w.yaw == 270 else -z)
                w.window(u, 0, 440, 470, 190)
            r.add(f"arcade_{s}_{k}", w.mesh([(-30, 60, "garden_stone"), (60, 260, "clean_brick"), (260, SPRING if k == 0 else ASPRING, "damp_brick", -200)], us=[], ys=(140, 280)))
        for i, z in enumerate(BAYS):
            w = faces[0]
            r.add(f"arch_{s}_{i}", w.reveal(z if w.yaw == 270 else -z, 0, 440, 470, PIER, "brick", 190))
        caps = Mesh()
        for z in [Z, 900, 300, -300, -900, -Z]:
            caps += cbox(s * (NAVE + PIER / 2), 262, z, PIER + 26, 22, 186, "column") + cbox(s * (NAVE + PIER / 2), 0, z, PIER + 30, 40, 190, "column", skip=("bottom",))
        r.add(f"caps_{s}", caps, col=False)
    # vaults
    def barrel_vault(xc, half, spring, apex, name, n=12):
        m, run = Mesh(), 0
        pts = [(xc + half * math.cos(math.pi * i / n), spring + (apex - spring) * math.sin(math.pi * i / n)) for i in range(n + 1)]
        zs = steps(-Z, Z, 10)
        for p, q in zip(pts, pts[1:]):
            l = math.dist(p, q)
            for z0, z1 in zip(zs, zs[1:]):
                m.face((p[0], p[1], z0), (p[0], p[1], z1), (q[0], q[1], z1), (q[0], q[1], z0), mat="damp_brick", smooth=True, uv=[(z0, run), (z1, run), (z1, run + l), (z0, run + l)])
            run += l
        r.add(name, m)
        return pts
    barrel_vault(0, NAVE, SPRING, APEX, "vault")
    for s in (-1, 1):
        c, h = s * (NAVE + PIER + X) / 2, (X - NAVE - PIER) / 2
        barrel_vault(c, h, ASPRING, AAPEX, f"vault_{s}", 8)
    ribs = Mesh()
    for z in (900, 300, -300, -900):
        n = 12
        arc = lambda k, d: ((NAVE - d) * math.cos(math.pi * k / n), SPRING + (APEX - SPRING - d) * math.sin(math.pi * k / n))
        for k in range(n):
            a_, b_, c_, d_ = arc(k, 0), arc(k + 1, 0), arc(k + 1, 34), arc(k, 34)
            ribs.face((d_[0], d_[1], z - 44), (d_[0], d_[1], z + 44), (c_[0], c_[1], z + 44), (c_[0], c_[1], z - 44), mat="brick")
            for sg in (1, -1):
                q = [(d_[0], d_[1], z + 44 * sg), (a_[0], a_[1], z + 44 * sg), (b_[0], b_[1], z + 44 * sg), (c_[0], c_[1], z + 44 * sg)]
                ribs.face(*(q if sg > 0 else q[::-1]), mat="brick")
        for s in (-1, 1):
            ribs += cbox(s * (NAVE - 14), 284, z, 34, SPRING - 284, 88, "brick", skip=("bottom", "top"))
    r.add("ribs", ribs, col=False)
    xs = [-X, -NAVE - PIER, -NAVE, -307, 0, 307, NAVE, NAVE + PIER, X]
    r.add("floor", slab(xs, sorted({*steps(-Z, Z, 8), -Z + 102}), 0, "cobbles", skip=lambda x, z: abs(x) < 307 and z < -Z + 102))

    # grate high up in the east wall, moonlight
    r.add("grate_reveal", east.reveal(-600, 330, 240, 150, 90, "brick", 0, "column"))
    g = Mesh().face((-120, 0, -90), (120, 0, -90), (120, 150, -90), (-120, 150, -90), mat="deep_sky")
    for i in range(1, 6):
        g += cbox(-120 + 40 * i, 0, -40, 9, 150, 9, "dark_iron", skip=("top", "bottom"))
    r.add("grate", east.put(g, -600, 330), mood=False, col=False)
    r.a.collision("grate_solid", east.put(quad((-120, 0, -20), (120, 0, -20), (120, 150, -20), (-120, 150, -20)), -600, 330), room=1)
    shaft = Mesh().face((X - 520, 6, -600 - 150), (X - 520, 6, -600 + 150), (X - 14, 470, -600 + 118), (X - 14, 470, -600 - 118), mat="grate_beam", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    r.add("shaft", shaft, mood=False, ao=False, col=False)
    a.light(X - 260, 200, -600, (0.52, 0.46, 1.0), 620, 0.9, shadow=False)

    # the den behind the hole
    x0, x1, z0, z1 = DEN
    r.add("hole", west.reveal(-den_z, 0, 170, 230, 102, "brick", 85, "cobbles"))
    dw = Wall(x0, den_z, 270, z1 - z0).window(0, 0, 170, 230, 85).mesh([(-10, 480, "damp_brick")], bottom=-10) + Wall(x1, den_z, 90, z1 - z0).mesh([(-10, 480, "damp_brick")], bottom=-10)
    dw += Wall((x0 + x1) / 2, z0, 0, x0 - x1).mesh([(-10, 480, "damp_brick")], bottom=-10) + Wall((x0 + x1) / 2, z1, 180, x0 - x1).mesh([(-10, 480, "damp_brick")], bottom=-10)
    r.add("den", dw + slab([x1, x0], [z0, den_z, z1], 0, "canvas_red") + slab([x1, x0], [z0, z1], 480, "wood", up=False))
    toys = teddy_and_prizes()
    r.prop("prizes", toys.rot_y(90).move(x1 + 90, 0, den_z), cbox(x1 + 60, -10, den_z, 120, 160, 330))
    lan = cbox(0, 0, 0, 44, 8, 44, "dark_iron") + cbox(0, 8, 0, 30, 46, 30, "glass_lamp") + cone(0, 54, 0, 34, 26, 4, "dark_iron") + torus(0, 0, 0, 14, 3, 10, 5, "dark_iron").rot_x(90).move(0, 90, 0)
    r.prop("lantern", lan.move(x0 - 80, 0, z1 - 80), cbox(x0 - 80, -10, z1 - 80, 46, 90, 46))
    a.light((x0 + x1) / 2, 200, den_z + 60, (1.0, 0.72, 0.38), 640, 1.25, shadow=False)
    a.obj("MODEL_1UP", "bhv1Up", (-1400, 0, z1 - 90), 0, 0, note="den behind the barrels")
    for i in range(3):
        a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", ((x0 + x1) / 2 + 40, 0, den_z - 90 + 90 * i), 0, 0)

    # west aisle: casks and barrels that hide the hole
    solid, m = Mesh(), Mesh()
    for i, (z, y) in enumerate(((-200, 0), (-452, 0), (-704, 0), (-326, 208), (-578, 208))):
        m += cask(126, 240).rot_y(0).move(-X + 150, y + 6, z) + (cylinder(0, 0, 0, 11, 36, 6, "brass_flat").rot_z(-90) + cylinder(26, -4, 0, 6, 26, 6, "brass_flat")).move(-X + 262, y + 74, z)
    solid += box(-X, -10, -836, -X + 278, 244, -70) + box(-X, 244, -710, -X + 278, 452, -196)
    for x, z, s in ((-840, 330, 1.0), (-835, 505, 1.06), (-965, 180, 0.94), (-840, 170, 1.0), (-1010, 800, 1.0)):
        m += barrel(70 * s, 170 * s).move(x, 0, z)
        solid += cylinder(x, -10, z, 74 * s, 172 * s + 10, 8)
    r.prop("casks", m, solid)
    m, solid = Mesh(), Mesh()
    for x, z, y, yaw, s in ((-960, 1120, 0, 8, 150), (-960, 1290, 0, -6, 140), (-965, 1200, 150, 20, 120), (-800, 1310, 0, 14, 110), (960, 1240, 0, 10, 150), (955, 1080, 0, -8, 130), (985, 1210, 150, 30, 100)):
        m += crate(s).rot_y(yaw).move(x, y, z)
        solid += cbox(x, y, z, s, s, s, yaw=yaw)
    r.prop("crates", m, solid)

    # what's left of the fair
    r.prop("booth", booth().rot_y(56).move(-540, 0, -1190), cbox(-540, -10, -1190, 300, 420, 262, yaw=56) + prism([(-160, -140), (160, -140), (160, 140), (-160, 140)], 390, 400).rot_y(56).move(-540, 0, -1190))
    r.prop("horse", carousel_horse().rot_y(215).move(390, 0, 520), cbox(390, -10, 520, 130, 350, 260, yaw=35) + cbox(390, -10, 520, 70, 60, 200, yaw=35))
    # patches of old whitewash
    patch = lambda w, h: Mesh().face((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0), mat="whitewash", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    r.add("whitewash", north.put(patch(330, 220), -455, 590, 2) + north.put(patch(260, 170).rot_z(180), 480, 420, 2) + west.put(patch(300, 200), -1130, 330, 2) + south.put(patch(360, 230).rot_z(180), 330, 470, 2) + east.put(patch(320, 200), 1000, 360, 2), col=False, ao=False)
    # posters on the east wall and over the crates
    rng = random.Random(2)
    m = Mesh()
    for i, (kind, u, y, w, tilt) in enumerate((("ghost", -40, 110, 170, 3), ("wheel", 160, 95, 180, -2), ("strong", 360, 120, 165, 4), ("tent", 560, 100, 185, -3), ("ghost", 760, 118, 160, 2), ("wheel", -240, 100, 175, -4), ("tent", 60, 240, 150, 6))):
        h = w * 1.8
        q = Mesh().face((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0), mat="poster_" + kind, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        if i < 6:
            m += east.put(q.rot_z(tilt), u, y + h / 2 - 20, 6 + i * 0.6)
    for kind, x, tilt in (("tent", 430, -3), ("ghost", -430, 4)):
        q = Mesh().face((-85, -153, 0), (85, -153, 0), (85, 153, 0), (-85, 153, 0), mat="poster_" + kind, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        m += south.put(q.rot_z(tilt), x, 270, 6)
    r.prop("posters", m, ao=False)
    # high striker taken apart, rolls of canvas, a drum, bunting
    m = cbox(0, 0, 0, 46, 620, 30, "p_red").rot_z(0)
    for i in range(6):
        m += cbox(0, 70 + 90 * i, 17, 34, 10, 6, "p_yellow")
    m = m + sphere(0, 636, 0, 34, 10, 6, "brass_flat") + cbox(0, 0, 0, 120, 26, 90, "p_blue")
    r.prop("striker", m.rot_z(0).rot_x(-21).rot_y(270).move(828, 0, -1330), cbox(900, -10, -1330, 220, 200, 110))
    m = Mesh()
    for i, (x, z, rr, l, mt) in enumerate(((900, 690, 46, 420, "canvas_red"), (1000, 690, 46, 400, "canvas_blue"), (950, 690, 44, 380, "canvas_red"))):
        m += (cylinder(0, -l / 2, 0, rr, l, 10, mt)).rot_x(90).move(x, rr + (82 if i == 2 else 0), z)
    r.prop("rolls", m, cbox(950, -10, 690, 200, 140, 420))
    drum = lathe([(84, 0), (84, 96)], 14, "p_red") + lathe([(88, 0), (92, 4), (92, 14), (86, 18)], 14, "p_yellow") + lathe([(86, 80), (92, 84), (92, 96), (84, 98), (0, 94)], 14, "p_white")
    r.prop("drum", drum.move(500, 0, 860), cylinder(500, -10, 860, 90, 106, 10))
    ball_ = sphere(0, 0, 0, 96, 14, 9, "p_blue").paint(mat="p_yellow", where=lambda n, c: math.atan2(c[0], c[2]) % (TAU / 4) < TAU / 8).rot_x(24).rot_z(16)
    r.prop("ball", ball_.move(-450, 96, 900), sphere(-450, 96, 900, 94, 8, 4))
    # strings of bulbs from pier to pier; a few still glow
    m, k = Mesh(), 0
    for s in (-1, 1):
        zs = [Z - 20, 900, 300, -300, -900, -Z + 20]
        for z0, z1 in zip(zs, zs[1:]):
            prev = None
            for i in range(9):
                t = i / 8
                p = (s * (NAVE - 40), 500 - 64 * math.sin(math.pi * t), lerp(z0, z1, t))
                if prev:
                    m += tube([prev, p], 3, 4, "p_ink", caps=False)
                prev = p
                if 0 < i < 8:
                    on = (k * 7) % 5 == 0 or p[2] < -900
                    m += sphere(p[0], p[1] - 15, p[2], 12, 7, 5, "bulb_on" if on else "bulb_off", 15)
                    k += 1
    r.prop("bulbs", m, ao=False)
    for s in (-1, 1):
        a.light(s * (NAVE - 60), 440, -1200, (1.0, 0.70, 0.36), 520, 0.7, shadow=False)
        for z in (600, 0, -600):
            a.light(s * (NAVE - 60), 440, z, (1.0, 0.66, 0.36), 420, 0.35, shadow=False)
    # webs, light
    m = Wall(0, Z, 180, 2 * NAVE).put(webs(220), -NAVE, SPRING + 30) + east.put(webs(200), -Z, ASPRING) + west.put(webs(230), -Z, ASPRING)
    r.prop("webs", m, ao=False)
    r.add("violet", Mesh().face((-560, 0, -Z + 780), (560, 0, -Z + 780), (560, 0, -Z + 104), (-560, 0, -Z + 104), mat="violet", uv=[(0, 0.0), (1, 0.0), (1, 0.55), (0, 0.55)]), mood=False, ao=False, col=False)
    a.light(0, 380, -Z + 260, (0.66, 0.42, 1.0), 900, 0.8, shadow=False)
    a.light(0, 460, LAMP_Z, (1.0, 0.74, 0.42), 1250, 1.15)
    a.obj("MODEL_WING_LAMP", "bhvWingDangle", (0, APEX, LAMP_Z), 90, "0x20020000", note="the only lamp")
    a.obj("MODEL_WING_BALLOON", "bhvWingSpin", (300, 770, -420), 0, "0x0E060000", note="somebody let it go")
    a.obj("MODEL_TOAD", "bhvToadMessage", (-330, 0, -560), 40, "DIALOG_177 << 24")
    r.painting(north, 4, 0x32, 0x64, 0x1F, "LEVEL_MNC", floor_mat="cobbles")
    return south


def webs(size):
    return Mesh().face((0, -size, 6), (size, -size, 6), (size, 0, 6), (0, 0, 6), mat="cobweb", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


def teddy_and_prizes():
    """Prizes nobody has won: +z is the front."""
    import nursery
    m = nursery.teddy().scale(0.52).move(-80, 0, 20) + nursery.teddy().scale(0.40).rot_y(20).move(88, 0, 30)
    m += sphere(20, 40, -10, 40, 9, 6, "p_yellow") + sphere(-6, 36, 74, 36, 9, 6, "p_blue") + nursery.star_flat(48, 16, "p_yellow").move(24, 122, -34)
    return m
