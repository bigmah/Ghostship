# Coins, signs, trees and other objects of area 1, and the models of the machines. Runs inside build.py.

# -- halo of the sun: a billboard that belongs to the scenery ------------------------------------------------------
halo = L.model("halo")
halo.add("halo", picture(0, 0, 0, 5600, 5600, "halo"), col=False, ao=False, max_edge=9000)
a.node("GEO_TRANSLATE_NODE(LAYER_TRANSPARENT, 0, %d, 0)," % SUN_Y, "GEO_OPEN_NODE(),", "    GEO_BILLBOARD(),", "    GEO_OPEN_NODE(),",
       "        GEO_DISPLAY_LIST(LAYER_TRANSPARENT, slo_halo_transparent),", "    GEO_CLOSE_NODE(),", "GEO_CLOSE_NODE(),")

# -- models of the machines. They stand still until somebody writes their behavior ----------------------------------
FIXTURES = {}


def machine(name, **kw):
    m = L.model(name, **kw)
    m.light(0, SUN_Y, 0, (1.0, 0.74, 0.42), 12500, 0.85, shadow=False)
    return m


def gear_ring():
    m, n = machine("gear_ring", cull=3000), 24
    m.add("ring", spin([(GEAR_R0, 2), (GEAR_R0, GEAR_Y)], n, "brass", start=7.5).flip()
          + spin([(GEAR_R1, 2), (GEAR_R1, GEAR_Y), (GEAR_R0, GEAR_Y)], n, [("mould", 3, 0, 1), ("gear", 1, 0, 1)], start=7.5), max_edge=1200)
    t = Mesh()
    r = GEAR_R1 * math.cos(math.pi / n)
    for i in range(n):
        t += prism([(-150, r - 6), (-95, GEAR_TEETH), (95, GEAR_TEETH), (150, r - 6)], 2, GEAR_Y, {"top": "plate", "side": "mould_units", "bottom": "brass"}, bottom=False).rot_y(15 * i)
    m.add("teeth", t)
    # steps up to the hub, an hour apart
    s = machine("gear_steps", cull=3000)
    for i, top in enumerate((330, 500, 660)):
        b = Mesh()
        d0, d1 = -30 + 20 * i, -10 + 20 * i
        arc = lambda pr, ms: spin(pr, 2, ms, start=d0 + 0.8, arc=18.4)
        b += arc([(2110, GEAR_Y - 4), (2110, top - 40), (2110, top), (1560, top), (1560, GEAR_Y - 4)],
                 ["enamel", ("mould", 1.5, 0, 1), ("dial", 0.5, 0, 1), "enamel"])
        for d, fl in ((d0 + 0.8, False), (d1 - 0.8, True)):
            q = [P(d, 1560, GEAR_Y - 4), P(d, 2110, GEAR_Y - 4), P(d, 2110, top), P(d, 1560, top)]
            b.face(*(q[::-1] if fl else q), mat="enamel")
        s.add(f"step_{i}", b)


def mobile():
    """Origin: the ball on top of the crown's arches."""
    m = L.model("mobile", cull=4600)
    m.light(0, SUN_Y - MAST_Y, 0, (1.0, 0.74, 0.42), 12500, 0.85, shadow=False)
    q = MOBILE
    drop = q["y"] - MAST_Y
    looks = (("violet", "moss_under"), ("gas", "gas"), ("cheese", "sand_under"))
    for i, (top, under) in enumerate(looks):
        arm = tube([(0, 0, 100), (0, 60, 1200), (0, 40, 2500), (0, 0, q["r"])], 40, 5, "brass", caps=False)
        arm += ball(0, 0, q["r"], 74, "brass", 7) + tube([(0, -20, q["r"]), (0, drop + 40, q["r"])], 13, 4, "brass", caps=False)
        m.add(f"arm_{i}", arm.rot_y(120 * i), col=False, max_edge=2500)
        R = q["R"]
        w = spin([(0, -300), (150, -280), (270, -190), (R - 14, -50)], 14, [(under, 0.5, 0, 0.3), (under, 0.5, 0.3, 0.65), (under, 0.5, 0.65, 0.95)])
        w += spin([(R - 14, -50), (R, -46), (R, 0), (R - 34, 0)], 14, ["brass", ("mould", 2, 0, 1), "brass"])
        g = {"gas": "ring_flat"}.get(top, top)
        w += spin([(R - 34, 0), (150, 34), (0, 42)], 14, g)
        m.add(f"world_{i}", w.move(0, drop, q["r"]).rot_y(120 * i))


def comet():
    """Flies towards +z. The tail is the deck: y = 0, from z = 260 back to z = -760."""
    m = L.model("comet", cull=1800)
    m.light(0, 700, 300, (0.7, 0.85, 1.0), 2500, 0.9, shadow=False)
    M("comet", tex="crystal", tile=300, tint=(1.0, 1.0, 1.0), shade=False)
    M("comet_deck", tex=art.star_field(64, 64), tile=360, tint=(1.5, 1.6, 1.4), shade=False, surface=NOT_SLIPPERY)
    M("comet_tail", tex=art.crystal(), tile=(300, 700), layer="transparent", alpha=0.5, shade=False, collide=False, two_sided=True, scroll=(0, -0.8))
    head = sphere(0, -20, 470, 270, 9, 6, "comet", 230, smooth=False)
    m.add("head", head, ao=False)
    plan_ = [(-250, 300), (-230, -60), (-150, -460), (0, -760), (150, -460), (230, -60), (250, 300)]
    m.add("deck", prism([(x, z) for x, z in plan_], -56, 0, {"top": "comet_deck", "side": "comet", "bottom": "comet"}), ao=False)
    tail = Mesh()
    for s, l, w in ((0, 1700, 260), (-1, 1350, 170), (1, 1350, 170)):
        tail += strip([(s * 200, -40, 420), (s * 260, -30, -300), (s * 300, 30, -l * 0.6), (s * 420, 120, -l)], [w, w * 1.1, w * 0.6, 10], "comet_tail")
    m.add("tail", tail, col=False, ao=False)


def star_plan(r, inner=0.5):
    return [((r if i % 2 == 0 else r * inner) * math.sin(math.pi * i / 5), (r if i % 2 == 0 else r * inner) * math.cos(math.pi * i / 5)) for i in range(10)]


def small_machines():
    M("star_off", tint=(0.30, 0.38, 0.86))
    M("star_on", tint=(1.0, 0.92, 0.40), shade=False)
    M("line", tint=(1.0, 0.95, 0.62), shade=False, layer="transparent", alpha=0.85, collide=False)
    for name, mat, h in (("star_switch", "star_off", 34), ("star_switch_on", "star_on", 12)):
        m = L.model(name, cull=400)
        m.add("star", bevel_star(150, h, mat))
    m = L.model("light_line", cull=3000)                        # one unit = 100 long along +z: scale z by length / 100
    m.add("line", box(-13, 0, 0, 13, 12, 100, "line"), col=False, ao=False)
    m = L.model("meteor", lit=True, cull=500)
    m.add("rock", boulder(110, 190, 31, "rock").move(0, 95, 0), col=False)


def bevel_star(r, h, mat):
    out, p, q = Mesh(), star_plan(r), star_plan(r * 0.72)
    n = len(p)
    for i in range(n):
        j = (i + 1) % n
        out.face((p[i][0], 0, p[i][1]), (p[j][0], 0, p[j][1]), (q[j][0], h, q[j][1]), (q[i][0], h, q[i][1]), mat=mat, col=(0.72, 0.72, 0.8))
        out.face((0, h, 0), (q[i][0], h, q[i][1]), (q[j][0], h, q[j][1]), mat=mat)
    return out


gear_ring(); mobile(); comet(); small_machines()
FIXTURE = lambda k, sub=0: f"0x{(k << 16) | sub:08X}"
a.obj("MODEL_SLO_GEAR_RING", "bhvSloFixture", (0, 0, 0), param=FIXTURE(0), note="ring")
a.obj("MODEL_SLO_GEAR_STEPS", "bhvSloFixture", (0, 0, 0), param=FIXTURE(1), acts="ACT_2 | ACT_3 | ACT_4 | ACT_5 | ACT_6", note="ring")
a.obj("MODEL_SLO_MOBILE", "bhvSloFixture", (0, MAST_Y, 0), yaw=210, param=FIXTURE(2), note="mobile")
a.obj("MODEL_SLO_COMET", "bhvSloFixture", (*[DOCK_COMET[0], DOCK_COMET[1], DOCK_COMET[2]],), yaw=DOCK_YAW, param=FIXTURE(3), acts="ACT_3", note="comet")
c5 = centre(CHART)
for i, k in enumerate((0, 2, 4, 1, 3)):                         # drawn as a five-pointed star; BB = order
    a.obj("MODEL_SLO_STAR_SWITCH", "bhvSloFixture", (c5[0] + PADS[k][0], c5[1] + 1, c5[2] + PADS[k][2]), yaw=330, param=FIXTURE(4, i), note="star switch")

# -- low gravity: 60 % over the planets and the stones between them -----------------------------------------------
def zone(c, r, top=4600, percent=60):
    y = int(c[1])
    a.obj("MODEL_NONE", "bhvCcGravityZone", (c[0], y, c[2]), param=f"0x{percent:02X}{int(round(r / 50)):02X}00{min(127, int((top - y) / 200)) * 2:02X}", note="zone")


low = lambda q, dy=1100: (centre(q)[0], min(centre(q)[1], centre(q)[1]) - dy, centre(q)[2])
for q, r in ((MOSS, 1300), (RINGED, 2450), (ICE, 1150), (MOON, 1400), (DESERT, 1150), (CRESCENT, 700), (DOCK, 560), (LOOKOUT, 500), (B612, 900), (FAR, 1200)):
    zone(low(q, 60 if q in (MOSS, ICE, DESERT, MOON) else 500), r)
for ts in ROCKS.values():
    for d, r, y, R in ts:
        zone(P(d, r, y - 400), R + 420)

# -- warps --------------------------------------------------------------------------------------------------------
a.obj("MODEL_NONE", "bhvWarp", (0, CROWN_Y - 270, 0), param="0x140C0000", note="warp into the sun")
eye = (BALCONY["c"][0] - 757, 800, 6250)
crater_warp = on(MOON, -330, -250, 1138)
a.obj("MODEL_NONE", "bhvFadingWarp", eye, yaw=173, param="0x0A200000", note="eyepiece")
a.obj("MODEL_NONE", "bhvFadingWarp", crater_warp, yaw=60, param="0x0A210000", note="big crater")

# -- signs --------------------------------------------------------------------------------------------------------
def sign(dialog, pos, yaw):
    a.obj("MODEL_WOODEN_SIGNPOST", "bhvMessagePanel", pos, yaw=yaw, param=f"DIALOG_{dialog} << 16", note="sign")


face = lambda p, t: math.degrees(math.atan2(t[0] - p[0], t[2] - p[2]))
sign(228, (330, 800, 5270), 0)
p = on(MOSS, 330, -880, 150); sign(229, p, face(p, on(MOSS, 0, -930, 0)))
p = (lambda c: (c[0] + P(166, 840)[0], c[1], c[2] + P(166, 840)[2]))(centre(CHART)); sign(230, p, face(p, centre(CHART)))
p = (lambda c: (c[0] - 170, c[1], c[2] - 95))(centre(DOCK)); sign(231, p, 61)
p = on(RINGED, -190, -800, 700); sign(232, p, 300)
p = P(13, 2560); sign(233, p, face(p, P(4, 3300)))
p = on(MOON, 250, -1120, 1000); sign(234, p, face(p, P(238, 3700)))
p = P(80.5, WHEEL_R0 + 190, WHEEL_Y); sign(235, p, face(p, P(70, 5200)))
p = on(ICE, 330, -880, 300); sign(237, p, face(p, on(ICE, 0, -930, 0)))

# -- coins --------------------------------------------------------------------------------------------------------
def arc_coins(d0, d1, r, y, n):
    a.coins([P(lerp(d0, d1, i / (n - 1)), r, y) for i in range(n)])


a.coin_line((0, 375, 3700), (0, 105, 3260), 3)
arc_coins(35, 52, 2750, 40, 5)
arc_coins(68, 82, 2750, 40, 4)
arc_coins(212, 228, 2750, 40, 5)
arc_coins(312, 325, 2750, 40, 4)
for mx, mz, top in ((-720, -190, 0), (-560, -520, 0), (-250, -700, 0), (720, -120, 0)):
    a.coins([on(MOSS, mx, mz, MUSHROOM_TOPS[(mx, mz)] + 60)])
a.coins([on(MOSS, 470 * math.sin(t), 470 * math.cos(t), 372) for t in [math.radians(d) for d in (70, 110, 150, 210, 250, 290)]])
a.coins([P(84.5, 5000, 300 + 110), P(79, 5080, 300 + 260), P(89, 4960, 300 + 280)])
a.coins([ring_point(d, 1425, 45) for d in (30, 60, 150, 190, 262, 312)])
arc = [on(RINGED, 420 * math.sin(math.radians(d)), 420 * math.cos(math.radians(d)), 1000) for d in range(0, 360, 72)]
a.coins(arc)
a.coin_line(P(120, 4100, 760), P(120, 2300, 820), 5)
arc_coins(170, 208, 1080, HUB_Y + 40, 4)
for d, y in RAYS[1::2]:
    a.coins([P(d, 1160, y + 50)])
a.coins([on(ICE, 230 * math.sin(t), 230 * math.cos(t), 548) for t in [TAU * i / 6 for i in range(6)]])
for (d, r, y, R) in ROCKS["ice-moon"]:
    a.coins([P(d - 1.4, r, y + 45), P(d + 1.4, r, y + 45)])
a.coins([on(MOON, 400 + 90 * math.sin(t), 130 + 90 * math.cos(t), 1180) for t in [TAU * i / 5 for i in range(5)]])
a.coin_line(P(240, 3700, 1015), P(240, 2300, 910), 5)
for (d, r, y, R) in ROCKS["moon-crescent"]:
    a.coins([P(d, r, y + 60)])
for mx, mz, mr, top in MESAS:
    a.coins([on(DESERT, mx - 70, mz, top + 45), on(DESERT, mx + 70, mz, top + 45)])
a.coins([on(DESERT, -150 + 75 * i, -640, 545 + 20) for i in (0, 1, 3, 4)])
for d0 in (18, 135, 160, 215, 345):
    arc_coins(d0 - 4, d0 + 4, 5060, WHEEL_Y + (105 if d0 == 135 else 45), 4)
a.coins([on(MOSS, 500 * s, 250, WHEEL_Y + 105) for s in (-1, 1)] + [on(DESERT, 500 * s, 250, WHEEL_Y + 105) for s in (-1, 1)])

REDS = [(14, 2050, 60), (40, 1425, 60), (82, 2050, 60), (124, 2050, 60), (182, 2050, 60), (258, 2050, 60), (290, 1425, 60), (344, 2050, 60)]
for phi, r, up in REDS:
    a.obj("MODEL_RED_COIN", "bhvRedCoin", ring_point(phi, r, up), note="red coin")

a.obj("MODEL_BLUE_COIN_SWITCH", "bhvBlueCoinSwitch", on(ICE, -40, -60, 505), note="blue switch")
for p in CHUTE[2:-2:2][:6]:
    a.obj("MODEL_BLUE_COIN", "bhvHiddenBlueCoin", (p[0], p[1] + 60, p[2]), note="blue coin")

# -- 1-ups --------------------------------------------------------------------------------------------------------
UPS = [(TELESCOPE_TIP[0], TELESCOPE_TIP[1] + 90, TELESCOPE_TIP[2]), (B612["c"][0] + 60, B612["c"][1] + 60, B612["c"][2] - 210),
       centre(LOOKOUT)[:1] + (LOOKOUT["y"] + 60,) + centre(LOOKOUT)[2:], P(180, 640, WHEEL_Y + 60)]
for p in UPS:
    a.obj("MODEL_1UP", "bhv1Up", p, note="1-up")
