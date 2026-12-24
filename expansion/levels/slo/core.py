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
PENDULUM = (94, 1650, 2460)                                     # the hook; the bob swings across the catwalk, 28 degrees each way
CATWALK = (94, 72, 116)
HEART_Y, DECK_Y = 2270, 1980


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
    b.add("pool_rim", spin([(POOL_R + 90, 0), (POOL_R + 70, 90), (POOL_R, 90), (POOL_R, -70)], n, ["core_brass", ("plate", 1, 0, 0.5), "core_brass"], start=7.5))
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
    # catwalk behind the pendulum: narrow, on brackets
    _, c0, c1 = CATWALK
    m = Mesh()
    path = [P(lerp(c0 - 1, c1 + 1, i / 6), 1690, lerp(1130, 1330, i / 6)) for i in range(7)]
    m += road(path, 250, {"top": "arm", "side": "core_brass", "bottom": "core_brass"}, thick=50)
    b.add("catwalk", m)


def heart():
    y = DECK_Y
    # bridge from the last ledge to the deck round the heart
    b.add("heart_bridge", road([P(227, lerp(1380, 695, i / 4), lerp(1690, y, i / 4)) for i in range(5)], 300, {"top": "arm", "side": "core_brass", "bottom": "core_brass"}, thick=60))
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
    # stairs of three cogs from the deck to the cap: the star hangs over it
    for d, r, yy in ((40, 575, y + 170), (100, 575, y + 330), (160, 560, y + 480)):
        x, _, z = P(d, r)
        b.add("cog", spin([(70, yy - 60), (175, yy - 60), (175, yy), (0, yy)], 10, ["core_brass", ("mould", 1, 0, 1), "plate"]).move(x, 0, z)
              + tube([(x, yy - 30, z), P(d, 330, yy - 30)], 22, 5, "core_brass", caps=False))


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
    m = lamp_(L.model("core_pendulum", cull=1900))
    m.add("rod", tube([(0, 0, 0), (0, -1030, 0)], 20, 5, "core_brass", caps=False), col=False)
    m.add("bob", sphere(0, -1130, 0, 150, 12, 7, "core_brass") + torus(0, -1130, 0, 152, 20, 14, 4, "enamel"))
    # the ring of the clock that turns round the deck
    m = lamp_(L.model("core_wheel", cull=1400))
    m.add("wheel", spin([(830, -50), (1070, -50), (1070, 0), (830, 0), (830, -50)], 24, ["core_brass", ("mould", 1, 0, 1), ("gear", 1, 0, 1), "core_brass"], skip=lambda i, k: i % 8 == 7))


core_room(); core_ledges(); heart(); clockwork(); core_models()
for d, r, y in CORE_GEARS:
    b.obj("MODEL_SLO_CORE_GEAR", "bhvSloFixture", P(d, r, y), param=FIXTURE(5), note="gear")
for d, r, y in CORE_PISTONS:
    b.obj("MODEL_SLO_CORE_PISTON", "bhvSloFixture", P(d, r, y), yaw=d, param=FIXTURE(6), note="piston")
b.obj("MODEL_SLO_CORE_PENDULUM", "bhvSloFixture", P(*PENDULUM), yaw=PENDULUM[0], roll=-28, param=FIXTURE(7), note="pendulum")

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
