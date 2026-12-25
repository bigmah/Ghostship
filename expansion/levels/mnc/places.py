"""Corners of the park without a machine: the caravans' backlot, the grove, the scrapyard, teacups; coins, signs and secrets."""
import math
import random

from sm64kit import *          # noqa: F401,F403

import layout as l
import props as p
import rides
from rides import rail_, rail, strut

WARM, FIRE_, BLUE = (1.0, 0.62, 0.3), (1.0, 0.45, 0.16), (0.45, 0.62, 1.0)


def facing(x, z, tx, tz):
    return math.degrees(math.atan2(tx - x, tz - z))


def sheet(w, h, mat):
    """Cloth hanging from a line."""
    m = Mesh().face((-w / 2, -h, 6), (0, -h * 1.05, -10), (0, 0, 0), (-w / 2, 0, 0), mat=mat) + Mesh().face((0, -h * 1.05, -10), (w / 2, -h, 8), (w / 2, 0, 0), (0, 0, 0), mat=mat)
    return m.two_sided()


def fir(k, x, z, s=1.0, climb=False):
    h = 900 * s
    # one to climb is flat, or Mario would sit inside it; the others have a body
    k.put("tree", p.crossed(500 * s, h, turn=(x * 7 + z) % 90) if climb else p.spruce(s, (x * 7 + z) % 90), x, z,
          solid=None if climb else p.post(0, 0, 44, -20, h * 0.85, None), col=False)
    if not climb:                                    # only the camera feels the branches, so that it doesn't hang in them
        k.a.collision("fir_view", p.post(0, 0, 190 * s, 90 * s, 620 * s, None, 5).move(x, k.ground(x, z), z), "SURFACE_CAMERA_BOUNDARY")
    if climb:
        k.a.obj("MODEL_NONE", "bhvPoleGrabbing", (x, k.ground(x, z), z), param=f"{round(h * 0.86) // 10} << 16", note="fir")


def backlot(k):
    """Dark and lived-in: the red coins hide here."""
    fx, fz = l.FIRE
    y = k.ground(fx, fz)
    m = Mesh()
    for i in range(10):
        a = TAU * i / 10
        m += sphere(0, 8, 0, 46, 6, 3, "kerb", ry=34).move(168 * math.sin(a), 0, 168 * math.cos(a))
    for i in range(6):                               # logs in a star, their inner ends on top of each other
        a = TAU * i / 6 + 0.3
        m += strut((150 * math.sin(a), 14, 150 * math.cos(a)), (14 * math.sin(a), 58, 14 * math.cos(a)), 23, "dark_wood", 18, 6)
    m += disc(0, 6, 0, 130, 10, "embers")
    k.put("campfire", m, fx, fz, col=False, ao=False)
    k.a.obj("MODEL_NONE", "bhvFlame", (fx, y + 40, fz), note="camp fire: burns")
    k.a.obj("MODEL_MNC_FLAMES", "bhvMncCampfire", (fx, y + 14, fz), note="camp fire: the flames")
    for n_ in (0, 1):
        f = k.L.model(f"flames_{n_}", cull=500)
        for q in range(3):
            f.add("flame", picture(0, 150, 0, 210, 300, f"flame_{n_}", 60 * q + 20), col=False, ao=False)
    k.a.light(fx, y + 190, fz, FIRE_, 1900, 2.3, shadow=False)
    k.glow(fx, y + 170, fz, "glow_fire")
    k.pool(fx, fz, 1000)
    for a, r in ((40, 380), (140, 400), (265, 390)):
        q = math.radians(a)
        k.put("log", cylinder(0, -190, 0, 52, 380, 7, {"side": "dark_wood", "top": "crate", "bottom": "crate"}).rot_z(90).move(0, 46, 0), fx + r * math.sin(q), fz + r * math.cos(q), a,
              solid=cbox(0, 0, 0, 380, 90, 90, skip=("bottom",)))
    for i, (x, z, yaw) in enumerate(l.CARAVANS):
        k.put("caravan", p.caravan(("green_panel", "purple_panel", "blue_panel", "red_panel")[i], roof=("red_paint", "gold_paint", "red_paint", "blue_paint")[i], lit=i != 2), x, z, yaw, solid=p.caravan_solid())
        s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        if i != 2:
            k.a.light(x + 260 * s, k.ground(x, z) + 280, z + 260 * c, WARM, 520, 0.9, shadow=False)
    # fortune teller
    x, z = l.FORTUNE
    yaw = facing(x, z, fx, fz)
    k.put("fortune", p.small_tent(300, 250, 620, "purple_cloth", "blue_edge"), x, z, yaw, solid=p.small_tent_solid(300, 250, 620))
    s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    k.put("fortune_sign", p.sign_board("sign_fortune", 260, 110, 16).move(0, 240, 0) + p.post(-110, -8, 8, 0, 250, "gold", 3) + p.post(110, -8, 8, 0, 250, "gold", 3), x + 430 * s - 260 * c, z + 430 * c + 260 * s, yaw, col=False)
    k.glow(x + 330 * s, k.ground(x, z) + 210, z + 330 * c, "glow_blue", (0.6, 0.5, 1.0), 800, 1.2)
    # cage wagon, high enough to crawl under
    x, z, yaw = l.CAGE
    m = box(-300, 190, -150, 300, 230, 150, {"side": "gold", "top": "planks", "bottom": "dark_wood"}) + box(-320, 520, -170, 320, 560, 170, {"side": "red_panel", "top": "red_paint", "bottom": "dark_wood"})
    m += box(-300, 230, -150, -40, 520, 150, {"side": "red_panel"}, skip=("top", "bottom"))
    for i in range(6):
        for q in (-1, 1):
            m += p.post(-20 + 62 * i, q * 142, 9, 230, 520, "iron", 3)
    for s in (-1, 1):
        for q in (-200, 200):
            m += p.wagon_wheel(110).move(q, 110, s * 172)
    m += p.sign_board("poster_moon", 110, 220, 10).move(-170, 270, 166)
    k.put("cage", m, x, z, yaw, solid=box(-320, 190, -170, 320, 560, 170) + box(-300, 0, 150, -110, 200, 190) + box(110, 0, 150, 300, 200, 190) + box(-300, 0, -190, -110, 200, -150) + box(110, 0, -190, 300, 200, -150))
    # washing line
    (xa, za), (xb, zb) = l.WASHING
    ya, yb = k.ground(xa, za), k.ground(xb, zb)
    m = p.post(xa, za, 15, ya - 10, ya + 560, "white_wood", 5) + p.post(xb, zb, 15, yb - 10, yb + 560, "white_wood", 5)
    m += sphere(xa, ya + 570, za, 24, 5, 4, "gold") + sphere(xb, yb + 570, zb, 24, 5, 4, "gold")
    line = p.tie(((xa, ya + 500, za), (xb, yb + 500, zb)), 60, 4)
    for q, w in zip(line, line[1:]):
        m += strut(q, w, 5, "cream_paint", n=3)
    yaw = facing(xa, za, xb, zb) - 90
    for t, w, h, mat in ((0.2, 150, 190, "swan"), (0.42, 120, 150, "red_cloth"), (0.62, 170, 210, "blue_cloth"), (0.82, 110, 170, "swan")):
        q = lerp(line[0], line[-1], t)
        m += sheet(w, h, mat).rot_y(yaw).move(q[0], q[1] - 60 * 4 * t * (1 - t), q[2])
    k.a.add("washing", m, col=False)
    for (x, z) in l.WASHING:
        k.a.obj("MODEL_NONE", "bhvPoleGrabbing", (x, k.ground(x, z), z), param="55 << 16", note="washing pole")
    for x, z, s, t, up in ((-3340, 4270, 180, 12, 0), (-3190, 4330, 150, 50, 0), (-3330, 4260, 140, 30, 180), (-4560, 4200, 170, 20, 0), (-2560, 3010, 160, 35, 0), (-5120, 3300, 150, 70, 0)):
        k.put("crate", p.crate(s), x, z, t, y=k.ground(x, z) + up)
    for x, z in ((-4420, 4180), (-2700, 3020), (-3520, 4390)):
        k.put("barrel", p.barrel(), x, z, solid=cylinder(0, 0, 0, 60, 170, 6, None, bottom=False))
    k.lamp(-1560, 4020, 400)
    k.lamp(-2450, 2880, 400, blue=True, pool=0)


def grove(k):
    """Firs, a boathouse and the pier in the north-west."""
    for x, z, s, c in ((-3000, -3500, 1.0, True), (-3700, -3700, 1.15, False), (-4600, -3500, 0.95, True), (-5000, -3950, 1.1, False), (-2550, -4100, 0.9, False), (-4150, -4350, 1.0, True),
                       (-2150, -3050, 0.85, False), (-5250, -3100, 1.05, False)):
        fir(k, x, z, s, c)
    x, z = l.BOATHOUSE
    y = k.ground(x, z)
    m = box(-300, 0, -220, 300, 330, 220, {"side": "planks_up"}, skip=("bottom", "top"))
    m += Mesh().face((-340, 310, 270), (340, 310, 270), (340, 570, 0), (-340, 570, 0), mat="red_paint") + Mesh().face((340, 310, -270), (-340, 310, -270), (-340, 570, 0), (340, 570, 0), mat="red_paint")
    m += Mesh().face((300, 330, 220), (300, 330, -220), (300, 540, 0), mat="planks_up") + Mesh().face((-300, 330, -220), (-300, 330, 220), (-300, 540, 0), mat="planks_up")
    m += Mesh().face((-340, 310, 270), (-340, 310, -270), (340, 310, -270), (340, 310, 270), mat="dark_wood")
    k.put("boathouse", m, x, z, 0)
    k.put("boathouse_front", picture(0, 150, 223, 260, 290, "door") + picture(-210, 190, 223, 110, 110, "window") + picture(210, 190, 223, 110, 110, "window")
          + picture(-303, 190, 0, 130, 130, "window", -90) + picture(303, 190, 0, 130, 130, "window", 90)
          + p.sign_board("sign_boats", 340, 130, 16).move(0, 330, 290), x, z, 0, col=False)
    k.a.light(x, y + 280, z + 420, WARM, 900, 1.2)
    k.glow(x, y + 470, z + 330, "glow")
    k.pool(x, z + 420, 460)
    # pier
    px, z0, z1, h = l.PIER
    k.a.add("pier", box(px - 130, h - 34, z1, px + 130, h, z0, {"top": "planks", "side": "white_wood", "bottom": "dark_wood"}), max_edge=700)
    k.a.add("pier_end", box(px - 330, h - 34, z1 - 420, px + 330, h, z1, {"top": "planks", "side": "white_wood", "bottom": "dark_wood"}), max_edge=700)
    m = Mesh()
    for i in range(4):
        for s in (-1, 1):
            m += p.post(px + s * 120, z0 - 160 - 240 * i, 20, -520, h + (90 if i % 2 else 20), "dark_wood", 4)
    for s in (-1, 1):
        for q in (0, 1):
            m += p.post(px + s * 312, z1 - 20 - 380 * q, 22, -620, h + 110, "dark_wood", 4) + p.globe(px + s * 312, h + 128, z1 - 20 - 380 * q, 28, 5, 4, "lamp")
        k.glow(px + s * 312, h + 128, z1 - 400, "glow", WARM, 700, 1.0)
    # boat landing: a low stage for climbing out of the water, one step below the pier
    k.a.add("landing", box(px - 440, -40, z0 - 420, px - 130, 16, z0 - 180, {"top": "planks", "side": "white_wood", "bottom": "dark_wood"}), max_edge=700)
    for x, z in ((px - 428, z0 - 408), (px - 428, z0 - 192), (px - 290, z0 - 408), (px - 290, z0 - 192)):
        m += p.post(x, z, 18, -520, 70, "dark_wood", 4)
    m += p.globe(px - 428, 92, z0 - 408, 24, 5, 4, "lamp")
    k.glow(px - 428, 92, z0 - 408, "glow", WARM, 600, 0.9)
    k.a.add("pier_posts", m, col=False)
    k.a.add("pier_mast", p.post(px, z1 - 210, 16, h, h + 760, "white_wood", 5) + sphere(px, h + 775, z1 - 210, 30, 6, 4, "gold"), col=False)
    k.a.obj("MODEL_NONE", "bhvPoleGrabbing", (px, h, z1 - 210), param="75 << 16", note="mast on the pier")
    for x, z, t in ((px + 330, z0 - 330, 100), (px - 370, z0 - 560, -80), (px + 420, z1 + 130, 60)):
        k.a.add("swan", p.swan_boat().scale(1.15).rot_y(t).move(x, l.WATER + 6, z), col=False)
        k.a.collision("swan_solid", cbox(0, -20, 0, 190, 84, 300, skip=("bottom",)).rot_y(t).move(x, l.WATER + 6, z))


def scrapyard(k):
    """What the fair has worn out, under the lift hill."""
    for x, z, s in ((5650, -2650, 1.1), (5900, -4050, 1.0), (3750, -2850, 0.9), (5150, -4350, 0.95), (6050, -3300, 1.2)):
        fir(k, x, z, s)
    x, z = 5450, -3250
    k.a.obj("MODEL_MNC_GONDOLA_BLUE", "bhvMncScenery", (x, k.ground(x, z) + 462, z), 30, "MODEL_MNC_GONDOLA_BLUE << 16", roll=8, note="worn-out gondola")
    k.a.obj("MODEL_MNC_HORSE_DARK", "bhvMncScenery", (4950, k.ground(4950, -3650) + 40, -3650), 210, "MODEL_MNC_HORSE_DARK << 16", pitch=-14, roll=12, note="worn-out horse")
    k.put("old_sign", p.sign_board("star_cloth", 420, 300, 30).rot_x(-22) + p.letters("CARN", 330, 24, "cream_paint").rot_x(-22).move(0, 80, 20), 5200, -2550, 200, col=False)
    for x, z, s, t in ((4950, -2650, 180, 10), (5120, -2760, 150, 44), (4300, -3050, 170, 70), (5800, -3650, 170, 25)):
        k.put("crate", p.crate(s), x, z, t)
    k.put("wheel_old", p.wagon_wheel(150).rot_x(-68).move(0, 74, 0), 4650, -4000, 30, col=False)
    k.lamp(4250, -2550, 400, blue=True)


def teacups(k):
    x, z = l.TEACUPS
    y = k.ground(x, z)
    dish = k.L.model("teacups", cull=900)
    pot = lathe([(70, 50), (84, 62), (126, 108), (140, 168), (118, 232), (70, 262)], 14, ["gold", "china", "china", "cup_3", "china"])
    pot += lathe([(80, 258), (84, 268), (52, 300), (14, 314)], 12, ["gold", "china", "china"]) + sphere(0, 326, 0, 18, 8, 5, "gold")
    pot += tube([(0, 122, 118), (0, 140, 178), (0, 196, 206), (0, 254, 236)], 26, 8, "china", scales=[1.35, 1.05, 0.78, 0.66], caps=False) + torus(0, 0, 0, 18, 5, 8, 4, "gold").rot_x(62).move(0, 256, 237)
    pot += tube([(0, 226, -112), (0, 262, -168), (0, 232, -216), (0, 158, -204), (0, 114, -126)], 14, 7, "china", caps=False)
    dish.add("dish", cylinder(0, -60, 0, 560, 110, 20, {"top": "planks", "side": "blue_panel"}, bottom=False, smooth=False) + p.band(0, 0, 566, -10, 52, 20, "bulbs_blue") + p.band(0, 0, 160, 50, 74, 12, "bulbs")
             + ring(0, 53, 0, 500, 545, 20, "gold") + pot + p.star_solid(70, 24).move(0, 410, 0), col=False, max_edge=420)
    dish.collision("dish_solid", cylinder(0, -60, 0, 560, 110, 12, None, bottom=False) + cylinder(0, 50, 0, 122, 250, 8, None, bottom=False))
    dish.light(0, 560, 0, WARM, 1200, 1.1, shadow=False)
    for i in range(5):                               # the dish turns, each cup turns by itself on it
        c = k.L.model(f"cup_{i}", cull=300)
        out = lathe([(62, 66), (104, 84)], 16, "china") + lathe([(104, 84), (138, 132), (150, 196)], 16, f"cup_{i}")
        for q in out.faces:                          # the band runs once round, its picture from the foot to the rim
            if q.mat == f"cup_{i}":
                w = [math.atan2(v[0], v[2]) / TAU % 1 for v in q.pts]
                w = [t + 1 if max(w) - t > 0.5 else t for t in w]
                q.uv = [(t * 3, (v[1] - 84) / 112) for t, v in zip(w, q.pts)]
        c.add("cup", lathe([(150, 50), (170, 62), (166, 68), (62, 66)], 16, ["gold", "gold", "china"]) + out + lathe([(150, 196), (142, 202), (134, 192)], 16, "gold")
              + lathe([(134, 192), (112, 112)], 16, "china") + disc(0, 108, 0, 113, 16, "tea")
              + tube([(142, 176, 0), (192, 180, 0), (206, 146, 0), (184, 112, 0), (126, 108, 0)], 13, 7, "china", caps=False), col=False)
        c.light(0, 400, 120, WARM, 800, 1.2, shadow=False)
        c.collision("cup_solid", cylinder(0, 50, 0, 150, 16, 8, None, bottom=False) + lathe([(140, 66), (146, 196), (112, 104), (0, 104)], 8, None, smooth=False))
    k.a.obj("MODEL_MNC_TEACUPS", "bhvMncTeacups", (x, y, z), 0, note="teacups, makes its cups")
    k.a.light(x, y + 500, z, WARM, 1100, 1.0, shadow=False)
    k.glow(x, y + 410, z + 40, "glow")
    k.put("cups_sign", p.sign_board("sign_teacups", 380, 150, 18).move(0, 260, 0) + p.post(-160, -10, 12, 0, 270, "gold", 4) + p.post(160, -10, 12, 0, 270, "gold", 4), x - 420, z + 620, -40, col=False)


def yard(k):
    """East of the station: the shed where the spare carts sleep, sidings, a heap of coal."""
    a, y = k.a, l.TERRACE
    x, z = 5960, 0
    # the shed, front to the west; built looking along +z
    w, d, h = 470, 260, 380
    m = box(-w, 0, -d, w, h, -d + 30, {"side": "planks_up"}, skip=("bottom", "top")) + box(-w, 0, -d, -w + 30, h, d, {"side": "planks_up"}, skip=("bottom", "top")) + box(w - 30, 0, -d, w, h, d, {"side": "planks_up"}, skip=("bottom", "top"))
    m += box(-24, 0, d - 48, 24, h, d, "white_wood", skip=("bottom", "top")) + box(-w, h - 70, d - 34, w, h + 6, d + 4, {"side": "purple_panel", "top": "gold", "bottom": "dark_wood"})
    m += p.awning(2 * w, 2 * d, h, h + 170, "purple_cloth", "blue_edge", 40)
    m += p.sign_board("sign_shed", 420, 170).move(0, h + 20, d + 46) + p.ribbon([(-w, 0), (w, 0)], 60, d + 6).move(0, h - 68, 0)
    for s in (-1, 1):
        m += rides.cart_mesh().rot_y(180 if s > 0 else 0).move(s * 236, 0, -30)
        m += p.globe(s * 236, h - 40, 60, 26, 6, 4, "lamp") + p.post(s * 236, 60, 5, h - 20, h + 10, "iron", 3)
    solid = box(-w, 0, -d, w, h, -d + 60, skip=("bottom", "top")) + box(-w, 0, -d, -w + 60, h, d, skip=("bottom", "top")) + box(w - 60, 0, -d, w, h, d, skip=("bottom", "top"))
    solid += box(-w + 50, 0, -d + 50, -128, 170, 125, skip=("bottom",)) + box(128, 0, -d + 50, w - 50, 170, 125, skip=("bottom",)) + box(-30, 0, d - 54, 30, h, d + 6, skip=("bottom", "top"))
    solid += Mesh(p.awning(2 * w, 2 * d, h, h + 170, None, None, 40).faces[:5])
    k.put("shed", m, x, z, -90, solid=solid)
    a.light(x - 120, y + 300, z - 236, WARM, 700, 1.2, shadow=False)
    a.light(x - 120, y + 300, z + 236, WARM, 700, 1.2, shadow=False)
    a.light(x - 700, y + 380, z, WARM, 1000, 0.9, shadow=False)
    k.pool(x - 520, z, 480)
    # sidings, laid flat on the cobbles
    for pts in ([(5870, 236), (5560, 236), (5290, 90), (5120, -330), (4990, -1000)], [(5870, -236), (5600, -236), (5380, -380), (5200, -760), (5040, -1290)]):
        path = [(q[0], y + 7, q[2]) for q in spline([(px, 0, pz) for px, pz in pts], 4)]
        a.add("siding", Mesh([f for f in road(path, 210, {"top": "track", "side": "white_wood", "bottom": 0}, thick=12).faces if f.mat]), col=False, ao=False)
    # coal heap: the way up to the roof, where somebody forgot a 1-up
    heap = lathe([(235, -8), (200, 92), (134, 184), (62, 256), (0, 272)], 10, "coal", smooth=False).warp(lambda q: (q[0] * 1.1, q[1], q[2] * 0.9 + 14 * math.sin(q[0] * 0.05)))
    k.put("coal", heap, 5940, 730, 15, solid=cylinder(0, 0, 0, 205, 92, 9, None, bottom=False) + cylinder(0, 92, 0, 140, 92, 9, None, bottom=False) + cylinder(0, 184, 0, 70, 78, 9, None, bottom=False))
    k.put("shovel", strut((0, 0, 0), (60, 260, -40), 9, "dark_wood") + cbox(0, -10, 0, 70, 90, 10, "iron").rot_z(-12), 5700, 640, 20, col=False)
    a.obj("MODEL_1UP", "bhv1Up", (x, y + 380 + 170 + 30, z - 180), note="1-up on the shed's roof")
    # rails and sleepers waiting to mend the gap over the lake
    stack = Mesh()
    for r_ in range(3):
        for c in range(4 - r_):
            stack += cbox(-90 + 60 * c + 30 * r_, 44 * r_, 0, 50, 40, 620, "dark_wood")
    k.put("sleepers", stack, 5700, -820, 62, solid=box(-120, 0, -310, 120, 50, 310, skip=("bottom",)) + box(-60, 50, -310, 60, 130, 310, skip=("bottom",)))
    # firs in round beds
    for bx, bz in ((5960, 1330), (6010, -1240)):
        k.put("bed", lathe([(220, -10), (220, 40), (186, 46), (180, 30)], 14, ["kerb", "kerb", "kerb"], smooth=False) + disc(0, 30, 0, 184, 14, "grass"), bx, bz, y=y)
    for cx, cz in ((5700, 236), (5450, 190), (5250, 0), (5130, -330), (5060, -640), (5680, -270), (5400, -400), (5250, -700)):
        a.coins([(cx, y + 40, cz)])


def alley(k):
    """Behind the big top, under the coaster: posters, blue lamps, and the artists having a smoke."""
    a, g = k.a, k.ground
    for x, z in ((-5190, 330), (-5490, -1390), (-5490, -2700)):         # against the wall, out of the walking line
        k.lamp(x, z, 400, blue=True)
    for z, name in ((-860, "poster_show"), (-1250, "poster_star"), (-1600, "poster_boo")):
        a.add("alley_poster", picture(-5428, g(-5600, z) + 250, z, 170, 330, name, -90), col=False, ao=False)
    for z in (-250, -1250, -2100):
        a.light(-5650, 480, z, (0.62, 0.72, 1.0), 1200, 1.7, shadow=False)
    for i in range(10):
        z = 900 - 370 * i
        x = -5620 - 90 * math.sin(i * 1.1)
        a.coins([(x, g(x, z) + 40, z)])
    for x, z, s, t in ((-5438, -350, 170, 10), (-5470, -530, 140, 14), (-5410, -2050, 160, -12)):
        k.put("crate", p.crate(s), x, z, t)
    k.put("barrel", p.barrel(), -5335, -2230, solid=cylinder(0, 0, 0, 60, 170, 6, None, bottom=False))
    k.lamp(-4560, -3900, 400, blue=True)


def corners(k):
    """Benches, lamps and firs that make the ways between the rides pleasant."""
    for x, z in ((-1150, -3300), (1150, -3250), (-1350, -4850), (1450, -4850), (2700, -3080), (620, -1950)):
        k.lamp(x, z)
    for x, z in ((3010, -480), (3230, 1380), (3700, -1980), (5330, 560), (2050, 330), (2050, 1080)):
        k.lamp(x, z)
    for x, z, t in ((-2380, -640, 0), (-2750, -2180, 0), (-1850, -2480, 0), (1980, 2900, 0), (2480, 2280, 0), (1750, 3750, 0)):
        k.lamp(x, z)
    for x, z, t in ((-2150, -4800, 180), (600, -4840, 180), (2300, -4820, 180), (3500, -350, 90), (3200, 1650, 90), (-2380, -300, 90), (1900, 3550, 200), (700, 6350, -90)):
        k.put("bench", p.bench(), x, z, t, solid=cbox(0, 0, -5, 240, 72, 84, skip=("bottom",)) + cbox(0, 60, -42, 240, 90, 14))
    for x, z, s, c in ((-1250, 5300, 1.0, False), (-1450, 6250, 1.15, False), (1200, 5250, 0.95, True), (1420, 6450, 1.1, False), (-1050, 6950, 0.9, False), (2550, 4500, 1.05, False), (1950, 1950, 0.8, False),
                       (-2100, 2100, 0.9, True), (-2850, 1500, 1.0, False), (-4950, 1500, 1.0, False), (-2500, 900, 0.8, False), (2700, 1650, 0.85, False), (2350, -1600, 0.9, False), (5960, 1330, 1.0, False), (6010, -1240, 1.05, False)):
        fir(k, x, z, s, c)
    # rail and lamps on the jetty
    for x in (-2150, -1250, -350, 550, 1450, 2350, 3350):
        k.a.add("jetty_post", p.post(x, -5380, 18, -500, 150, "dark_wood", 4) + p.globe(x, 168, -5380, 26, 5, 4, "lamp"), col=False)
        if x in (-1250, 550, 2350):
            k.glow(x, 168, -5380, "glow", WARM, 700, 1.0)
    for x0, x1 in ((-2300, -1450), (-1050, 350), (750, 2150), (2550, 3500)):       # beam along the edge, with gaps to jump in and climb out
        k.a.add("jetty_beam", box(x0, 30, -5398, x1, 84, -5362, {"top": "gold", "side": "white_wood"}, skip=("bottom",)))
    # finger post in the middle of the park
    x, z = 520, 1130
    m = p.post(0, 0, 16, 0, 520, "gold", 5) + p.globe(0, 535, 0, 26, 6, 4, "lamp")
    for i, (mat, dy, t) in enumerate((("sign_wheel", 400, 8), ("sign_bigtop", 290, -62), ("sign_coaster", 180, 68))):
        m += p.sign_board(mat, 210, 92, 12).move(70, dy, 24).rot_y(t * 0.45)
    k.put("fingerpost", m, x, z, solid=p.post(0, 0, 24, 0, 480, None), ao=False)
    # painted board to put one's head through
    x, z = 2150, 3950
    m = p.slab([(-190, 0), (190, 0), (190, 300), (120, 380), (-120, 380), (-190, 300)], -10, 8, "star_cloth", "gold", "planks_up") + picture(0, 215, 12, 230, 230, "ghost_head") + p.sign_board("sign_photo", 260, 80, 12).move(0, 12, 22)
    k.put("photo", m, x, z, 205, solid=box(-190, 0, -14, 190, 340, 14, skip=("bottom",)), ao=False)
    # yard in front of the big top
    k.put("booth", p.ticket_booth(), -2480, -880, 95, solid=p.booth_solid())
    for x, z, t in ((-2570, -340, 15), (-2470, -210, 50)):
        k.put("crate", p.crate(160), x, z, t)
    for x, z in ((2950, -900), (3300, 1700), (4000, -1850)):
        k.put("barrel", p.barrel(), x, z, solid=cylinder(0, 0, 0, 60, 170, 6, None, bottom=False))


def signs(k):
    for did, x, z, yaw, y in ((216, 330, 6150, 0, None), (217, -520, -3480, 0, None), (218, 880, -60, -60, None), (219, 3680, 640, -90, None), (220, -2520, -1500, 165, None), 
                              (222, -1800, 3950, 60, None), (223, 3240, -640, 0, None), (224, 2060, -3350, -30, None), (225, -300, 780, 30, None)):
        k.a.obj("MODEL_WOODEN_SIGNPOST", "bhvMessagePanel", (x, k.ground(x, z) if y is None else y, z), yaw, f"DIALOG_{did} << 16", note=f"sign {did}")


def treasure(k):
    a, g = k.a, k.ground
    n = [0]

    def coin(x, z, y=None):
        a.coins([(x, (g(x, z) if y is None else y) + 40, z)])
        n[0] += 1

    def line(xa, za, xb, zb, c):
        for i in range(c):
            coin(xa + (xb - xa) * i / (c - 1), za + (zb - za) * i / (c - 1))

    def circle_(cx, cz, r, c, y=None):
        for x, z in circle(cx, cz, r, c, start=0.4):
            coin(x, z, y)

    line(0, 5900, 0, 4900, 5)                                   # through the gate
    line(-300, 3400, -300, 2500, 5)
    line(300, 3300, 300, 1900, 5)
    circle_(*l.POND, 520, 8)
    circle_(*l.CAROUSEL, 540, 8, 209)                           # among the horses
    line(-2100, -5200, 1500, -5200, 8)                          # jetty
    line(-1150, -2190, -2250, -1900, 5)                         # up to the big top
    line(-3900, 2050, -3900, 800, 5)                            # the back ramp
    line(1950, 700, 2950, 700, 5)
    for z in (-250, 10, 280, 550, 820):                         # station platform
        coin(4340, z, 605)
    circle_(l.FIRE[0], l.FIRE[1], 620, 6)
    line(3590, 1550, 3730, 2600, 4)
    line(3250, 3845, 3850, 4170, 4)
    circle_(4500, 4210, 150, 5)                                 # the peak
    for i in range(300, 319, 3):                                # on the coaster over the midway
        coin(l.TRACK_FINE[i][0], l.TRACK_FINE[i][2], l.TRACK_FINE[i][1])
    for i in range(36, 81, 6):                                  # and on its lift hill
        coin(l.TRACK_FINE[i][0], l.TRACK_FINE[i][2], l.TRACK_FINE[i][1])
    px, z0, z1, h = l.PIER
    for i in range(4):
        coin(px, z0 - 190 - 215 * i, h)
    arch_y = k.ground(0, l.GATE) - 10 + 770
    for x in (-400, -200, 0, 200, 400):                         # behind the glowing letters
        coin(x, l.GATE - 60, arch_y)
    for i in range(4, 34, 4):                                   # down the slide
        x, y, z = k.slide[i]
        coin(x, z, y)
    # eight red coins, all in the backlot
    for x, y, z in l.RED_COINS:
        a.obj("MODEL_RED_COIN", "bhvRedCoin", (x, (g(x, z) if y is None else y) + 40, z))
    # blue coin switch at the foot of the helter-skelter, the coins run round it
    hx, hz = l.HELTER
    a.obj("MODEL_BLUE_COIN_SWITCH", "bhvBlueCoinSwitch", (hx - 950, g(hx - 950, hz + 700), hz + 700), note="blue coin switch")
    for i in range(6):
        t = math.radians(-10 + 32 * i)
        x, z = hx + 1080 * math.sin(t) * 0.75, hz + 1050 * math.cos(t)
        z = max(z, -4900)
        a.obj("MODEL_BLUE_COIN", "bhvHiddenBlueCoin", (x, g(x, z) + 40, z))
    # 1-ups
    a.obj("MODEL_1UP", "bhv1Up", (4500, g(4500, 2190) + 30, 2190), note="1-up in the alley behind the mountain")
    e = l.TRACK_FINE[rail(4)[-1]]
    a.obj("MODEL_1UP", "bhv1Up", (e[0] + 60, e[1] + 30, e[2]), note="1-up at the broken end of the rails")
    a.obj("MODEL_1UP", "bhvHidden1upInPoleSpawner", (-620, g(-620, 4020), 4020), note="1-up in the pole behind the arch")
    a.obj("MODEL_1UP", "bhv1Up", (5450, g(5450, -3250) + 110, -3250), note="1-up in the worn-out gondola")
    # a heart by the camp fire, one by the station
    for x, z in ((-3450, 3700), (3300, 200)):
        a.obj("MODEL_HEART", "bhvRecoveryHeart", (x, g(x, z) + 100, z))
    # two fairy rings: stand in one, come out of the other
    for node, (x, z) in ((0x10, l.RING_1), (0x11, l.RING_2)):
        y = g(x, z)
        m = Mesh()
        for i in range(8):
            t = TAU * i / 8
            m += (cone(0, 26, 0, 38, 30, 5, "lamp_blue", bottom=False) + p.post(0, 0, 11, -10, 34, "cream_paint", 3)).scale(0.8 + 0.25 * (i % 3)).move(170 * math.sin(t), 0, 170 * math.cos(t))
        k.put("fairy_ring", m, x, z, col=False)
        k.glow(x, y + 60, z, "glow_blue", BLUE, 700, 1.0)
        a.obj("MODEL_NONE", "bhvFadingWarp", (x, y, z), 0, f"0x{node:02X} << 16", note="fairy ring")
    print("yellow coins:", n[0])


def build(k):
    backlot(k)
    grove(k)
    scrapyard(k)
    teacups(k)
    yard(k)
    alley(k)
    corners(k)
    signs(k)
    treasure(k)
