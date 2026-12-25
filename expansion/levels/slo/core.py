# Area 2: the clockwork inside the sun. A round room; ledges wind up along its wall to the heart that hangs in the
# middle. Angles as in area 1. Runs inside build.py.
b = L.area(2)
b.fog = False
CORE_R, CORE_H, POOL_R = 1900, 3000, 640
M("core_wall", tex=art.core_wall(), tile=1)
M("core_floor", tex="walnut", tile=520, tint=(1.0, 0.78, 0.62))
M("core_brass", tex="brass", tile=320)
M("lava", tex=art.molten(), tile=420, shade=False, scroll=(0.03, 0.05), surface="SURFACE_BURNING")
M("face_gear", tex=art.gear_face(), fit=True, layer="alpha", collide=False, two_sided=True)
M("ember", tex="molten", tile=260, shade=False, scroll=(0.02, 0.06))
M("glass", tex="molten", tile=500, shade=False, tint=(1.0, 0.86, 0.6))

b.light(0, 2050, 0, (1.0, 0.62, 0.26), 4200, 1.15)              # the heart
b.light(0, 200, 0, (1.0, 0.42, 0.14), 2000, 0.8, shadow=False)  # the pool
for d in (45, 165, 285):
    b.light(*P(d, 1300, 2700), (0.75, 0.55, 0.45), 2600, 0.55, shadow=False)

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


def core_room():
    n = 24
    prof = [(CORE_R, 0), (CORE_R, 780), (CORE_R, 1560), (CORE_R, 2340)]
    wall = spin(prof, n, [("core_wall", 1, 0, 1)] * 3, start=7.5).flip()
    b.add("wall", wall, max_edge=900)
    M("core_glass", tex=art.core_glass(), fit=True, layer="alpha", shade=False, collide=False)
    glass = Mesh()
    for i in range(n):
        for k in range(3):
            q = [P(7.5 + 15 * j, CORE_R - 5, y) for j, y in ((i, 780 * k), (i + 1, 780 * k), (i + 1, 780 * k + 780), (i, 780 * k + 780))]
            glass.face(*q[::-1], mat="core_glass", uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    b.add("windows", glass, col=False, ao=False, max_edge=3000)
    dome_ = spin([(CORE_R, 2340), (1880, 2380), (1500, 2820), (900, 3120), (430, 3220)], n, ["core_brass", ("core_wall", 1, 0, 1), ("glass", 1, 0, 1), "core_brass"], start=7.5).flip()
    b.add("dome", dome_, max_edge=900)
    b.add("shaft", spin([(430, 3220), (430, 3900)], n, "ember", start=7.5).flip() + disc(0, 3900, 0, 430, n, "ember").flip(), col=False, ao=False)
    b.collision("shaft_wall", spin([(430, 3220), (430, 3900)], 12, None, start=7.5).flip())
    ribs = Mesh()
    for i in range(12):
        ribs += (box(-46, 0, CORE_R - 64, 46, 2340, CORE_R + 10, "core_brass", skip=("bottom", "top", "front"))
                 + sweep([(-40, 34), (40, 34), (40, -34), (-40, -34)], [(0, 2340, CORE_R - 34), (0, 2820, 1476), (0, 3120, 884), (0, 3215, 430)], "core_brass", caps=False)).rot_y(30 * i + 15)
    b.add("ribs", ribs, col=False)
    b.add("cornice", spin([(CORE_R - 120, 2300), (CORE_R - 120, 2360), (CORE_R, 2420)], n, ["core_brass", "core_brass"], start=7.5).flip()
          + spin([(CORE_R, 2240), (CORE_R - 120, 2300)], n, "core_brass", start=7.5).flip(), col=False)
    b.add("floor", spin([(CORE_R, 0), (1440, 0)], n, [("gear", 1, 0, 1)], start=7.5) + spin([(1440, 0), (1010, 0)], n, "core_floor", start=7.5, smooth=False)
          + spin([(1010, 0), (POOL_R + 90, 0)], n, [("dial", 1, 0, 1)], start=7.5))
    b.add("pool_rim", spin([(POOL_R + 90, 0), (POOL_R + 55, 22), (POOL_R, 14), (POOL_R, -70)], n, ["core_brass", ("plate", 1, 0, 0.5), "core_brass"], start=7.5))   # low, so that Bullies fall in
    b.add("pool", spin([(POOL_R, -56), (150, -56)], 16, "lava", smooth=False), ao=False)
    base = spin([(330, -80), (300, 40), (210, 110), (150, 180), (120, 420), (120, 1200), (190, 1260), (190, 1330), (120, 1380), (120, 1740), (300, 1890)], 12,
                ["core_brass", "core_brass", "core_brass", "enamel", "core_brass", "enamel", "plate", "enamel", "core_brass", "core_brass"])
    b.add("column", base, col=False)
    b.collision("column_hull", spin([(330, -80), (160, 170), (130, 1200)], 8, None))


def core_ledges():
    for i, (d0, d1, y, r0) in enumerate(LEDGES):
        k = max(2, round((d1 - d0) / 9))
        arc = lambda pr, ms: spin(pr, k, ms, start=d0, arc=d1 - d0)
        m = arc([(r0 + 200, y - 130), (r0, y - 60), (r0, y), (r0 + 70, y), (CORE_R + 6, y)], ["core_brass", ("mould", 2, 0, 1), ("plate", 2, 0, 0.5), "core_floor"])
        m += arc([(CORE_R + 6, y - 300), (r0 + 200, y - 130)], "core_brass")
        if y < 300:                                             # nobody fits under the lowest one: closed down to the floor
            m += arc([(r0 + 40, -10), (r0 + 40, y - 60)], "core_brass").flip()
        m = m.flip()
        for d, fl in ((d0, True), (d1, False)):
            q = [P(d, r0, y - 60), P(d, r0 + 200, y - 130), P(d, CORE_R, y - 300), P(d, CORE_R, y), P(d, r0, y)]
            m.face(*(q[::-1] if fl else q), mat="core_brass")
        b.add(f"ledge_{i}", m)
    # steps from the floor to the first ledge
    for j, d in enumerate((136, 143)):
        h = 80 * (j + 1)
        b.add("core_step", box(-105, 0, 1470, 105, h, CORE_R + 4, {"top": "plate", "side": "core_brass", "bottom": "core_brass"}, skip=("bottom",)).rot_y(d))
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
    # bridge from the last ledge to the wheel that turns round the deck
    r1 = CORE_WHEEL[1] + 14
    b.add("heart_bridge", road([P(227, lerp(1380, r1, i / 2), lerp(1690, CORE_WHEEL[2] - 8, i / 2)) for i in range(3)], 340, {"top": "arm", "side": "core_brass", "bottom": "core_brass", "wall": "core_brass"}, thick=60, walls=74, wall_thick=34))
    b.add("heart_deck", spin([(300, y - 90), (690, y - 60), (730, y - 50), (730, y), (650, y), (250, y)], 24,
                             ["core_brass", "core_brass", ("mould", 1, 0, 1), ("plate", 1, 0, 0.5), ("dial", 1, 0, 1)]))
    h = sphere(0, HEART_Y, 0, 300, 14, 8, "ember")
    for f in h.faces:
        f.uv = None
    b.add("heart", h, ao=False)
    cage = Mesh()
    for i in range(4):
        cage += torus(0, 0, 0, 330, 15, 20, 4, "core_brass").rot_x(90).rot_y(45 * i).move(0, HEART_Y, 0)
    cage += torus(0, HEART_Y, 0, 334, 20, 20, 4, "core_brass")
    cage += spin([(330, y), (330, y + 40), (270, y + 80)], 14, "core_brass")
    b.add("cage", cage, col=False)
    top = HEART_Y + 330
    b.add("heart_cap", spin([(60, top - 50), (230, top - 30), (230, top + 10), (0, top + 10)], 14, ["core_brass", "core_brass", "core_brass"]))
    q = quad((-200, top + 12, 200), (200, top + 12, 200), (200, top + 12, -200), (-200, top + 12, -200), "rose")
    q.faces[0].uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    b.add("cap_rose", q, col=False, ao=False)
    # collars on the column that carry the cogs
    for yy, _, _ in CORE_COGS:
        b.add("collar", torus(0, yy - 30, 0, 318, 24, 16, 5, "enamel"), col=False)


def clockwork():
    """Things that only look good: big gears on the wall."""
    g = Mesh()
    for d, y, r in ((60, 2000, 560), (84, 1690, 330), (180, 2120, 480), (205, 2330, 300), (290, 1700, 620), (318, 2230, 360), (345, 1760, 300), (135, 700, 420), (10, 520, 470), (335, 330, 300), (262, 1150, 300), (30, 180, 240)):
        z = CORE_R * math.cos(math.radians(7.5)) - 84
        g += at(picture(0, y, 0, 2 * r, 2 * r, "face_gear", yaw=180), d, z)
        g += at(cylinder(0, 0, 0, r * 0.16, 90, 8, "core_brass").rot_x(-90).move(0, y, 20), d, z)
    b.add("wall_gears", g, col=False, ao=False)


def core_models():
    # flat gear to stand on; turns round its own axis
    lamp_ = lambda m: (m.light(0, 700, 0, (1.0, 0.66, 0.34), 3000, 0.9, shadow=False), m)[1]
    m = lamp_(L.model("core_gear", cull=900))
    r, n = 370, 14
    g = spin([(150, -110), (r - 30, -70), (r, -60), (r, 0), (r - 70, 0), (110, 0), (110, 26), (0, 26)], n,
             ["core_brass", "core_brass", ("mould", 1, 0, 1), ("plate", 1, 0, 0.5), "gear_units", "core_brass", "core_brass"])
    for i in range(n):
        w = math.pi * r / n * 0.5
        g += prism([(-w, r * 0.965), (-w * 0.6, r + 62), (w * 0.6, r + 62), (w, r * 0.965)], -60, 0, {"top": "plate", "side": "core_brass", "bottom": "core_brass"}).rot_y(360 / n * i)
    m.add("gear", g)
    m = lamp_(L.model("core_piston", cull=1200))
    m.add("piston", spin([(96, -1150), (96, -150), (150, -120), (176, -100), (176, 0), (0, 0)], 12, ["core_brass", "core_brass", "core_brass", ("mould", 1, 0, 1), ("plate", 1, 0, 1)]))
    # the pendulum: a rod (origin: hook) and a weight with a flat top (origin: middle of the top) that stays level
    m = lamp_(L.model("pendulum_rod", cull=1500))
    n = PENDULUM_LENGTH
    m.add("rod", tube([(0, 0, 118), (0, -n + 10, 118)], 17, 5, "core_brass", caps=False) + tube([(0, 0, 118), (0, 0, -20)], 26, 6, "core_brass")
          + torus(0, -n * 0.55, 118, 40, 14, 10, 4, "enamel"), col=False)
    m = lamp_(L.model("core_pendulum", cull=600))
    m.add("weight", spin([(60, -190), (150, -150), (196, -60), (196, 0), (150, 0), (0, 0)], 14, ["core_brass", "enamel", ("mould", 1, 0, 1), ("plate", 1, 0, 0.5), "gear_units"]))
    m.add("eye", torus(0, 10, 118, 34, 12, 8, 4, "core_brass") + spin([(60, -190), (30, -240), (0, -250)], 8, "core_brass"), col=False)
    # the ring of the clock that turns round the deck
    r0, r1, _ = CORE_WHEEL
    m = lamp_(L.model("core_wheel", cull=1400))
    m.add("wheel", spin([(r0, -50), (r1, -50), (r1, 0), (r0, 0), (r0, -50)], 24, ["core_brass", ("mould", 1, 0, 1), ("gear", 1, 0, 1), "core_brass"], skip=lambda i, k: i % 8 == 7))
    ends = Mesh()
    for i in range(3):                                          # close the ends beside the gaps
        for d, fl in ((120 * i + 105, True), (120 * i + 120, False)):
            q = [P(d, r0, -50), P(d, r1, -50), P(d, r1, 0), P(d, r0, 0)]
            ends.face(*(q if fl else q[::-1]), mat="core_brass")
    m.add("ends", ends)
    # pairs of cogs on long arms (origin: the axis; the cogs stand at +z and -z)
    for i, (r, R) in enumerate(((560, 182), (530, 172))):
        m = lamp_(L.model("core_cog" + (f"_{i}" if i else ""), cull=900))
        cog = spin([(70, -52), (R, -50), (R, 0), (0, 0)], 10, ["core_brass", ("mould", 1, 0, 1), "plate"]).move(0, 0, r)
        teeth = Mesh()
        for k in range(10):
            teeth += prism([(-30, R * 0.93), (-18, R + 34), (18, R + 34), (30, R * 0.93)], -46, -4, "core_brass").rot_y(36 * k + 18)
        teeth = teeth.move(0, 0, r) + tube([(0, -28, 318), (0, -28, r - R + 20)], 22, 6, "core_brass", caps=False)
        m.add("cogs", cog + cog.rot_y(180))
        m.add("teeth", teeth + teeth.rot_y(180), col=False)


core_room(); core_ledges(); heart(); clockwork(); core_models()
for i, (d, r, y) in enumerate(CORE_GEARS):
    b.obj("MODEL_SLO_CORE_GEAR", "bhvSloCoreGear", P(d, r, y), param=BB(i), note="gear")
for i, (d, r, y) in enumerate(CORE_PISTONS):
    b.obj("MODEL_SLO_CORE_PISTON", "bhvSloCorePiston", P(d, r, y), yaw=d, param=BB(i), note="piston")
b.obj("MODEL_SLO_CORE_PENDULUM", "bhvSloCorePendulum", P(*PENDULUM), yaw=PENDULUM[0], note="pendulum")
b.obj("MODEL_SLO_CORE_WHEEL", "bhvSloCoreWheel", (0, CORE_WHEEL[2], 0), note="wheel")
for y, d, i in CORE_COGS:
    b.obj("MODEL_SLO_CORE_COG" + (f"_{i}" if i else ""), "bhvSloCoreCog", (0, y, 0), yaw=d, param=BB(i), note="cog")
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
