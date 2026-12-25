# Area 2: the clockwork inside the sun. A round room; ledges wind up along its wall to the heart that hangs in the
# middle. Angles as in area 1. Runs inside build.py.
b = L.area(2)
b.fog = False
CORE_R, CORE_H, POOL_R = 1900, 3000, 640
M("core_wall", tex=art.core_wall(), tile=1)
M("core_window", tex=art.core_wall(window=True), tile=1)
M("core_dome", tex=art.core_dome(), tile=1, shade=False)
M("core_floor", tex="walnut", tile=520, tint=(1.0, 0.84, 0.86))
M("core_brass", tex="brass", tile=320)
M("core_under", tex=art.core_under(), tile=1)
M("piston", tex=art.piston(), tile=1)
M("core_plate", tex="plate", tile=230, tint=(1.12, 1.08, 1.0))
M("gear_hot", tex=art.gear_plate(hot=True), tile=1)
M("gear_hot_units", tex="gear_hot", tile=560)
M("lava", tex=art.molten(), tile=420, shade=False, scroll=(0.03, 0.05), surface="SURFACE_BURNING")
M("girder", tex=art.girder(), tile=(160, 160))                  # u runs round a pilaster 80 wide and 40 deep
M("pipe", tex="brass", tile=(276, 320))                         # brass once round a pipe of radius 44
M("ember", tex="molten", tile=260, shade=False, scroll=(0.02, 0.06))

b.light(0, 2050, 0, (1.0, 0.62, 0.26), 4200, 1.15)              # the heart
b.light(0, 200, 0, (1.0, 0.42, 0.14), 2000, 0.8, shadow=False)  # the pool
for d in (45, 165, 285):
    b.light(*P(d, 1300, 2700), (0.60, 0.52, 0.72), 2800, 0.62, shadow=False)

# (from, to, height, inner radius): places that never move
LEDGES = [(150, 196, 230, 1420), (212, 246, 440, 1420), (300, 334, 800, 1420), (32, 72, 1130, 1420), (116, 150, 1330, 1420), (208, 246, 1690, 1360)]
# rest positions of the machines: (angle, r, height of the top)
CORE_GEARS = [(273, 1500, 620), (179, 1490, 1510)]
CORE_PISTONS = [(347, 1640, 900), (359, 1640, 1000), (13, 1640, 1060)]
PENDULUM = (94, 1655, 2392)                                     # the hook; the weight swings 20 degrees each way and bridges the gap 72-116
PENDULUM_LENGTH = 1180                                          # down to the top of the weight (as in slo_objects.c)
CORE_NET = (27, 128, 770)                                       # from, to, height: under the pendulum, ends beside the last piston
HEART_Y, DECK_Y = 2270, 1980
CORE_WHEEL = (820, 1085, 1822)                                  # r0, r1, height
CORE_COGS = [(DECK_Y + 216, 40, 0), (DECK_Y + 432, 150, 1)]     # height, angle at the start, which; Mario fits between them


CORE_LAMPS = [(d1 - 3 if i != 5 else 241, 1838, y) for i, (_, d1, y, _) in enumerate(LEDGES)]   # where one jumps off


M("mould_base", tex="mould", tile=(180, 96))


def rib(path, wide=40, deep=40):
    """A flat bar along a path in the plane x = 0: its front, towards the middle of the room, and both sides."""
    out, run = Mesh(), 0.0
    for a, c in zip(path, path[1:]):
        d = norm((0, c[1] - a[1], c[2] - a[2]))
        n = (0, d[2], -d[1]) if d[1] > 0 else (0, -d[2], d[1])      # across the bar, towards the middle
        l = length((0, c[1] - a[1], c[2] - a[2]))
        q = lambda p, x, k: (x, p[1] + n[1] * k, p[2] + n[2] * k)
        for (x0, k0, u0), (x1, k1, u1) in (((-wide, -deep, 0), (-wide, 0, deep)), ((-wide, 0, deep), (wide, 0, deep + 2 * wide)), ((wide, 0, deep + 2 * wide), (wide, -deep, 2 * deep + 2 * wide))):
            f = [q(a, x0, k0), q(a, x1, k1), q(c, x1, k1), q(c, x0, k0)]
            uv = [(u0, -run), (u1, -run), (u1, -run - l), (u0, -run - l)]
            m = [sum(p[i] for p in f) / 4 for i in range(3)]
            mid = [sum(v) / 4 for v in zip(q(a, 0, -deep), q(c, 0, -deep), q(a, 0, 0), q(c, 0, 0))]
            nn = polygon_normal(f)
            if sum(nn[i] * (m[i] - mid[i]) for i in range(3)) < 0:
                f, uv = f[::-1], uv[::-1]
            out.face(*f, mat="girder", uv=uv)
        run += l
    return out


def core_room():
    n = 24
    prof = [(CORE_R, 0), (CORE_R, 780), (CORE_R, 1560), (CORE_R, 2340)]
    pane = lambda i, k: k == 1 and i % 2 == 0                   # one row of windows, every second one
    b.add("wall", (spin(prof, n, [("core_wall", 1, 0, 1)] * 3, start=7.5, skip=pane)
                   + spin(prof, n, [("core_window", 1, 0, 1)] * 3, start=7.5, skip=lambda i, k: not pane(i, k))).flip(), max_edge=900)
    M("core_glass", tex=art.core_glass(), fit=True, layer="alpha", shade=False, collide=False)
    glass = Mesh()
    for i in range(0, n, 2):
        q = [P(7.5 + 15 * j, CORE_R - 5, y) for j, y in ((i, 780), (i + 1, 780), (i + 1, 1560), (i, 1560))]
        glass.face(*q[::-1], mat="core_glass", uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    b.add("windows", glass, col=False, ao=False, max_edge=3000)
    b.add("dome", spin([(CORE_R, 2340), (1880, 2380)], n, "gold", start=7.5).flip()
          + spin([(1880, 2380), (1720, 2620), (1500, 2820), (900, 3120), (430, 3220)], n, [("core_dome", 1, 0, 0.28), ("core_dome", 1, 0.28, 0.5), ("core_dome", 1, 0.5, 0.86), ("core_dome", 1, 0.86, 1)], start=7.5).flip(), ao=False, max_edge=1500)
    b.add("shaft", spin([(430, 3220), (430, 3900)], n, "ember", start=7.5).flip() + disc(0, 3900, 0, 430, n, "ember").flip(), col=False, ao=False)
    b.collision("shaft_wall", spin([(430, 3220), (430, 3900)], 12, None, start=7.5).flip())
    ribs = Mesh()
    capital = prism([(-64, CORE_R - 84), (-64, CORE_R + 10), (64, CORE_R + 10), (64, CORE_R - 84)], 0, 96, {"top": "core_plate", "side": "mould_base", "bottom": "core_plate"}, bottom=False)
    for i in range(12):
        ribs += (rib([(0, y, CORE_R - 50) for y in (0, 780, 1560, 2340)]) + capital
                 + rib([(0, 2340, CORE_R - 50), (0, 2590, 1696), (0, 2810, 1462), (0, 3112, 870), (0, 3212, 430)])).rot_y(30 * i + 15)
    b.add("ribs", ribs, col=False)
    b.add("cornice", spin([(CORE_R, 2240), (CORE_R - 120, 2300), (CORE_R - 120, 2360), (CORE_R, 2420)], n, ["gold", ("mould", 3, 0, 1), "gold"], start=7.5).flip(), col=False)
    b.add("skirting", spin([(CORE_R - 26, 0), (CORE_R - 26, 60), (CORE_R - 4, 84)], n, ["core_plate", "gold"], start=7.5).flip(), col=False)
    b.add("floor", spin([(CORE_R, 0), (1440, 0)], n, [("gear", 1, 0, 1)], start=7.5) + spin([(1440, 0), (1010, 0)], n, "core_floor", start=7.5, smooth=False)
          + spin([(1010, 0), (POOL_R + 90, 0)], n, [("dial", 1, 0, 1)], start=7.5))
    b.add("pool_rim", spin([(POOL_R + 90, 0), (POOL_R + 55, 22), (POOL_R, 14), (POOL_R, -70)], n, ["gold", ("band", 2, 0, 1), "core_brass"], start=7.5))   # low, so that Bullies fall in
    b.add("pool", spin([(POOL_R, -56), (320, -56), (0, -56)], 16, "lava", smooth=False), ao=False)
    for f in b.parts[-1].mesh.faces:
        f.uv = None                                             # flat, without a seam


def slab(section, d0, d1, k, mats, cap):
    """An arc along the wall with a closed cross-section [(r, y)] and both ends shut. mats: one per side of the section."""
    m = spin(section + section[:1], k, mats, start=d0, arc=d1 - d0)
    mid = P((d0 + d1) / 2, sum(r for r, _ in section) / len(section))
    top = max(m.faces, key=lambda f: sum(p[1] for p in f.pts) / len(f.pts))
    if polygon_normal(top.pts)[1] < 0:
        m = m.flip()
    for d in (d0, d1):
        q = [P(d, r, y) for r, y in section]
        n = polygon_normal(q)
        if n[0] * (q[0][0] - mid[0]) + n[2] * (q[0][2] - mid[2]) < 0:
            q.reverse()
        m.face(*q, mat=cap)
    return m


def core_ledges():
    trim = Mesh()
    for i, (d0, d1, y, r0) in enumerate(LEDGES):
        k = max(2, round((d1 - d0) / 9))
        if y < 300:                                             # nobody fits under the lowest one: closed down to the floor
            sec = [(r0, y), (r0 + 70, y), (CORE_R + 6, y), (CORE_R + 6, -4), (r0 + 40, -4), (r0 + 40, y - 60), (r0, y - 60)]
            ms = [("band", 3, 0, 1), "core_floor", "core_brass", "core_brass", ("core_wall", 1, 0, 1), "core_brass", ("mould", 2, 0, 1)]
        else:
            sec = [(r0, y), (r0 + 70, y), (CORE_R + 6, y), (CORE_R + 6, y - 300), (r0 + 200, y - 130), (r0, y - 60)]
            ms = [("band", 3, 0, 1), "core_floor", "core_brass", ("core_under", 1, 0, 1), ("mould", 1, 0, 1), ("mould", 2, 0, 1)]
        b.add(f"ledge_{i}", slab(sec, d0, d1, k, ms, "core_plate"))
        for d, s in ((d0, -1), (d1, 1)):                        # a gold strip frames the sawn-off ends
            e = P(d + 90, 5 * s)
            q = [P(d, r0 - 3, y - 60), P(d, CORE_R, y - 60), P(d, CORE_R, y), P(d, r0 - 3, y)]
            q = [(p[0] + e[0], p[1], p[2] + e[2]) for p in q]
            trim.face(*(q if s > 0 else q[::-1]), mat="mould", uv=(lambda u: u if s > 0 else u[::-1])([(0, 0), (3, 0), (3, 1), (0, 1)]))
    b.add("ledge_trim", trim, col=False)
    # steps from the floor to the first ledge, without a gap in which Mario could disappear
    r0 = LEDGES[0][3] + 50
    for d0, d1, y in ((133, 141.5, 80), (141.5, 150, 160)):
        b.add("core_step", slab([(r0, y), (CORE_R + 6, y), (CORE_R + 6, -4), (r0, -4)], d0, d1, 2, ["core_plate", "core_brass", "core_brass", "core_brass"], "core_plate"))
    lamps = Mesh()
    for d, r, y in CORE_LAMPS:                                  # a lamp wherever one jumps off
        x, _, z = P(d, r)
        lamps += spin([(34, y), (12, y + 40), (10, y + 190), (26, y + 204)], 6, "gold").move(x, 0, z) + lamp_ball(x, y + 240, z, 42)
        b.light(x, y + 240, z, (1.0, 0.74, 0.36), 760, 0.8, shadow=False)
    b.add("core_lamps", lamps, col=False, ao=False)
    # a net under the pendulum. Who falls in climbs back over the last piston
    d0, d1, y = CORE_NET
    k = 10
    m = spin([(CORE_R + 4, y + 30), (1660, y - 24), (1400, y)], k, "net", start=d0, arc=d1 - d0)
    b.add("core_net", m, max_edge=900, ao=False)
    ropes = tube([P(lerp(d0, d1, i / k), 1400, y) for i in range(k + 1)], 14, 4, "cream")
    for d in (d0, d1):
        ropes += tube([P(d, 1400, y), P(d, 1660, y - 24), P(d, CORE_R + 4, y + 30)], 14, 4, "cream")
    for i in range(k + 1):
        ropes += tube([P(lerp(d0, d1, i / k), 1400, y), P(lerp(d0, d1, i / k), CORE_R - 20, y + 420)], 8, 3, "cream", caps=False)
    b.add("core_net_ropes", ropes, col=False)
    # what the pendulum hangs from
    d, r, y = PENDULUM
    beam = tube([(0, y + 60, CORE_R + 10), (0, y + 24, r)], 40, 6, "core_brass") + tube([(0, y - 200, CORE_R + 4), (0, y, r + 60)], 22, 5, "core_brass")
    beam += cylinder(0, 0, 0, 62, 60, 10, "enamel").rot_x(90).move(0, y, r - 30) + ball(0, y, r + 40, 46, "core_brass", 7)
    b.add("pendulum_beam", at(beam, d, 0), col=False)


def heart():
    y = DECK_Y
    # three arms hold the deck, so that nothing stands in the middle of the room between the camera and Mario
    arms = Mesh()
    for d in (60, 280, 340):
        path = [(0, 1540, CORE_R + 6), (0, 1610, 1500), (0, 1690, 1120), (0, 1716, 810), (0, 1800, 650), (0, y - 78, 560)]
        arms += tube(path, 44, 6, "pipe", caps=False).rot_y(d)
        arms += tube([(0, 1330, CORE_R + 4), (0, 1620, 1450)], 24, 5, "pipe", caps=False).rot_y(d) + torus(0, 0, 0, 58, 18, 10, 4, "gold").rot_x(80).move(0, 1690, 1120).rot_y(d)
        arms += cylinder(0, 0, 0, 96, 30, 10, "enamel").rot_x(-90).move(0, 1540, CORE_R - 8).rot_y(d)
    b.add("heart_arms", arms, col=False, max_edge=1500)
    # bridge from the last ledge to the wheel that turns round the deck
    r1 = CORE_WHEEL[1] + 14
    b.add("heart_bridge", road([P(227, lerp(1380, r1, i / 2), lerp(1690, CORE_WHEEL[2] - 8, i / 2)) for i in range(3)], 340, {"top": "arm", "side": "core_brass", "bottom": "core_brass", "wall": "core_brass"}, thick=60, walls=74, wall_thick=34))
    b.add("heart_deck", spin([(300, y - 90), (690, y - 60), (730, y - 50), (730, y), (650, y), (250, y)], 24,
                             [("core_under", 0.5, 0, 1), "gold", ("mould", 1, 0, 1), ("band", 2, 0, 1), ("dial", 1, 0, 1)]))
    b.add("heart_spout", spin([(52, y - 330), (76, y - 318), (70, y - 270), (110, y - 200), (240, y - 130), (300, y - 90)], 14, ["gold", "gold", "enamel", "enamel", ("core_under", 0.5, 0, 0.2)])
          + spin([(0, y - 322), (56, y - 322)], 14, "ember"), ao=False)   # molten gold drips from here into the pool
    h = sphere(0, HEART_Y, 0, 300, 14, 8, "ember")
    for f in h.faces:
        f.uv = None
    b.add("heart", h, col=False, ao=False)
    cage = Mesh()
    for i in range(4):
        cage += torus(0, 0, 0, 330, 17, 20, 5, "hoop_rod").rot_x(90).rot_y(45 * i).move(0, HEART_Y, 0)
    cage += torus(0, HEART_Y, 0, 334, 22, 20, 5, "hoop_rod")
    cage += spin([(330, y), (330, y + 40), (270, y + 80)], 14, [("mould", 1, 0, 1), ("band", 1, 0, 1)])
    b.add("cage", cage, col=False)
    top = HEART_Y + 330
    b.add("heart_cap", spin([(60, top - 50), (230, top - 30), (230, top + 10), (0, top + 10)], 14, ["core_brass", "gold", "core_plate"]), col=False)
    # to run into: upright from the deck to the middle of the cage, so that Mario never stands inside its foot
    b.collision("heart_hull", spin([(322, y - 5), (322, HEART_Y + 10), (284, HEART_Y + 130), (232, HEART_Y + 210), (232, top + 10), (0, top + 10)], 14, "core_plate"))
    q = quad((-200, top + 12, 200), (200, top + 12, 200), (200, top + 12, -200), (-200, top + 12, -200), "rose")
    q.faces[0].uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    b.add("cap_rose", q, col=False, ao=False)
    # collars on the column that carry the cogs
    for yy, _, _ in CORE_COGS:
        b.add("collar", torus(0, yy - 30, 0, 318, 24, 16, 5, "enamel"), col=False)


WALL_GEARS = [(68, 2010, 480), (99, 1800, 320), (186, 2060, 420), (290, 1920, 440), (318, 2130, 300), (262, 1240, 280), (120, 640, 380), (352, 500, 400), (22, 700, 240), (270, 330, 240)]


def core_models():
    # flat gear to stand on; turns round its own axis
    lamp_ = lambda m: (m.light(0, 700, 0, (1.0, 0.66, 0.34), 3000, 0.9, shadow=False), m)[1]
    m = lamp_(L.model("core_gear", cull=900))
    r, n = 370, 14
    g = spin([(150, -110), (r - 30, -70), (r, -60), (r, 0), (r - 70, 0), (110, 0), (110, 26), (0, 26)], n,
             ["core_plate", "gold", ("mould", 1, 0, 1), ("band", 2, 0, 1), "gear_hot_units", "gold", "core_plate"])
    for i in range(n):
        w = math.pi * r / n * 0.5
        g += prism([(-w, r * 0.965), (-w * 0.6, r + 62), (w * 0.6, r + 62), (w, r * 0.965)], -60, 0, {"top": "plate", "side": "gold", "bottom": "core_brass"}).rot_y(360 / n * i)
    m.add("gear", g)
    m = lamp_(L.model("core_piston", cull=1200))
    m.add("piston", spin([(96, -1150), (96, -150), (150, -120), (176, -100), (176, 0), (118, 0), (96, 6), (0, 6)], 12, [("piston", 0.25, 0, 5), "gold", "gold", ("mould", 1, 0, 1), "core_plate", "gold", "ember_plate"]))
    # the pendulum: a rod (origin: hook) and a weight with a flat top (origin: middle of the top) that stays level
    m = lamp_(L.model("pendulum_rod", cull=1500))
    n = PENDULUM_LENGTH
    m.add("rod", tube([(0, 0, 118), (0, -n + 10, 118)], 17, 5, "core_brass", caps=False) + tube([(0, 0, 118), (0, 0, -20)], 26, 6, "core_brass")
          + torus(0, -n * 0.55, 118, 40, 14, 10, 4, "enamel"), col=False)
    m = lamp_(L.model("core_pendulum", cull=600))
    m.add("weight", spin([(60, -190), (150, -150), (196, -60), (196, 0), (150, 0), (0, 0)], 14, ["gold", "enamel", ("mould", 1, 0, 1), ("band", 2, 0, 1), "gear_hot_units"]))
    m.add("eye", torus(0, 10, 118, 34, 12, 8, 4, "core_brass") + spin([(60, -190), (30, -240), (0, -250)], 8, "core_brass"), col=False)
    # the ring of the clock that turns round the deck
    r0, r1, _ = CORE_WHEEL
    m = lamp_(L.model("core_wheel", cull=1400))
    m.add("wheel", spin([(r0, -50), (r1, -50), (r1, 0), (r0, 0), (r0, -50)], 24, [("core_under", 0.5, 0, 1), ("mould", 1, 0, 1), ("gear_hot", 1, 0, 1), "core_brass"], skip=lambda i, k: i % 8 == 7))
    ends = Mesh()
    for i in range(3):                                          # close the ends beside the gaps
        for d, fl in ((120 * i + 105, True), (120 * i + 120, False)):
            q = [P(d, r0, -50), P(d, r1, -50), P(d, r1, 0), P(d, r0, 0)]
            ends.face(*(q if fl else q[::-1]), mat="core_brass")
    m.add("ends", ends)
    # pairs of cogs on long arms (origin: the axis; the cogs stand at +z and -z)
    for i, (r, R) in enumerate(((560, 182), (530, 172))):
        m = lamp_(L.model("core_cog" + (f"_{i}" if i else ""), cull=900))
        cog = spin([(70, -52), (R, -50), (R, 0), (0, 0)], 10, [("core_under", 1, 0, 1), ("mould", 1, 0, 1), "plate"]).move(0, 0, r)
        teeth = Mesh()
        for k in range(10):
            teeth += prism([(-30, R * 0.93), (-18, R + 34), (18, R + 34), (30, R * 0.93)], -46, -4, {"top": "plate", "side": "gold", "bottom": "core_brass"}).rot_y(36 * k + 18)
        teeth = teeth.move(0, 0, r) + tube([(0, -28, 318), (0, -28, r - R + 20)], 22, 6, "core_brass", caps=False)
        m.add("cogs", cog + cog.rot_y(180))
        m.add("teeth", teeth + teeth.rot_y(180), col=False)


M("ember_plate", tex="molten", tile=150, shade=False, surface=NOT_SLIPPERY)
core_room(); core_ledges(); heart(); core_models()
m = L.model("drop", cull=300)                                   # molten gold that falls from the heart
m.add("drop", spin([(0, -60), (40, -44), (56, -8), (44, 34), (18, 84), (0, 130)], 9, "ember_rock"), col=False, ao=False)
b.obj("MODEL_SLO_DROP", "bhvSloHeartDrop", (0, DECK_Y - 350, 0), note="drop")
for i, (d, y, r) in enumerate(WALL_GEARS):
    b.obj("MODEL_SLO_WALL_GEAR", "bhvSloTurner", P(d, CORE_R * math.cos(math.radians(7.5)) - 78, y), yaw=d + 180, param=TURN((1 if i % 2 else -1) * int(0x90 * 400 / r), 1, r // 40), note="wall gear")
for i, (d, r, y) in enumerate(CORE_GEARS):
    b.obj("MODEL_SLO_CORE_GEAR", "bhvSloCoreGear", P(d, r, y), param=BB(i), note="gear")
for i, (d, r, y) in enumerate(CORE_PISTONS):
    b.obj("MODEL_SLO_CORE_PISTON", "bhvSloCorePiston", P(d, r, y), yaw=d, param=BB(i), note="piston")
b.obj("MODEL_SLO_CORE_PENDULUM", "bhvSloCorePendulum", P(*PENDULUM), yaw=PENDULUM[0], note="pendulum")
b.obj("MODEL_SLO_CORE_WHEEL", "bhvSloCoreWheel", (0, CORE_WHEEL[2], 0), note="wheel")
for y, d, i in CORE_COGS:
    b.obj("MODEL_SLO_CORE_COG" + (f"_{i}" if i else ""), "bhvSloCoreCog", (0, y, 0), yaw=d, param=BB(i), note="cog")
b.obj("MODEL_NONE", "bhvSloAir", (0, 0, 0), param="0x00050000", note="sparks over the pool")
b.obj("MODEL_SLO_GLOW", "bhvSloHeartGlow", (0, HEART_Y, 0), note="heart")
b.obj("MODEL_STAR", "bhvStar", (0, HEART_Y + 330 + 250, 0), param="0x05000000", note="star 6")
for d in (75, 255, 315):
    b.obj("MODEL_SLO_BULLY", "bhvSmallBully", P(d, 1150, 20), yaw=d + 90, note="bully")
b.obj("MODEL_AMP", "bhvCirclingAmp", P(52, 1500, 1200), param=BB(0), note="ledge")
b.obj("MODEL_HEART", "bhvRecoveryHeart", P(240, 1700, 440 + 90), note="heart")

# the way out: a brass funnel at the foot of the wall
wx, _, wz = P(0, 1500)
b.add("exit", spin([(250, 0), (190, 42), (165, 46), (140, 34), (110, 6)], 16, ["core_brass", "plate", "core_brass", "ember"]).move(wx, 0, wz) + disc(wx, 6, wz, 110, 16, "ember"))
b.obj("MODEL_NONE", "bhvWarp", (wx, 6, wz), param="0x0B0D0000", note="warp out of the sun")

p = P(168, 1240, 0)
b.obj("MODEL_WOODEN_SIGNPOST", "bhvMessagePanel", p, yaw=face(p, P(176, 700)), param="DIALOG_236 << 16", note="sign")
b.coins([P(d, 1230, 45) for d in (30, 60, 90, 120, 240, 270, 300, 330)])
for (d0, d1, y, r0) in LEDGES[1:]:
    b.coins([P(lerp(d0, d1, t), 1660, y + 45) for t in (0.3, 0.7)])
b.coins([P(d, 1500, y + 60) for d, _, y in CORE_GEARS])
b.obj("MODEL_1UP", "bhv1Up", P(20, 1780, 60), note="1-up")
b.camera("CAMERA_MODE_OUTWARD_RADIAL", focus=(0, 0, 0), far=12000).sky((0.16, 0.05, 0.03))
