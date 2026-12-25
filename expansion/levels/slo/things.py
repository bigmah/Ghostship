# Coins, signs, trees and other objects of area 1, and the models of the machines. Runs inside build.py.

face = lambda p, t: math.degrees(math.atan2(t[0] - p[0], t[2] - p[2]))

# -- halo of the sun: a billboard that always stays behind it (bhvSloSun) --------------------------------------------
L.model("halo", cull=4200).add("halo", picture(0, 0, 0, 6500, 6500, "halo"), col=False, ao=False, max_edge=9000)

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
    # steps up to the hub, an hour apart: chime boxes with the phases of the moon, in the order in which one climbs them
    s = machine("gear_steps", cull=3000)
    r0, r1 = 1560, 2110
    for i, top in enumerate((330, 500, 660)):
        M(f"phase_{i}", tex=art.moon_phase(i), tile=1)
        b, low, tall = Mesh(), GEAR_Y + 34, top - 44 - (GEAR_Y + 34)
        d0, d1 = -30 + 20 * i + 0.8, -10 + 20 * i - 0.8
        many = lambda w: max(1, round(w / tall))
        n1, n0, ns = many(677), many(500), many(550)
        arc = lambda pr, ms: spin(pr, 2, ms, start=d0, arc=d1 - d0, smooth=False)
        b += arc([(r1 + 22, GEAR_Y - 4), (r1 + 22, low), (r1, low), (r1, top - 44), (r1 + 16, top - 40), (r1 + 16, top), (r1 - 34, top), (r0 + 34, top), (r0 - 16, top), (r0 - 16, top - 40), (r0, top - 44)],
                 ["plate", "plate", (f"phase_{i}", n1 / 2, 0, 1), "gold", "gold", "plate", ("dial", 0.5, 0, 1), "plate", "gold", "gold"])
        b += arc([(r0, top - 44), (r0, low), (r0 - 22, low), (r0 - 22, GEAR_Y - 4)], [(f"phase_{i}", n0 / 2, 1, 0), "plate", "plate"])
        for d, fl in ((d0, False), (d1, True)):
            for (ra, ya), (rb, yb), m, u in (((r0 - 22, GEAR_Y - 4), (r1 + 22, low), "plate", 0), ((r0, low), (r1, top - 44), f"phase_{i}", ns), ((r0 - 16, top - 44), (r1 + 16, top), "gold", 0)):
                q = [P(d, ra, ya), P(d, rb, ya), P(d, rb, yb), P(d, ra, yb)]
                uv = [(0, 0), (u, 0), (u, 1), (0, 1)] if u else None
                b.face(*(q[::-1] if fl else q), mat=m, uv=(uv[::-1] if fl and uv else uv))
        s.add(f"step_{i}", b, col=False, max_edge=1200)
        hull = arc([(r1, GEAR_Y - 4), (r1, top), (r0, top), (r0, GEAR_Y - 4)], "enamel")
        for d, fl in ((d0, False), (d1, True)):
            q = [P(d, r0, GEAR_Y - 4), P(d, r1, GEAR_Y - 4), P(d, r1, top), P(d, r0, top)]
            hull.face(*(q[::-1] if fl else q), mat="enamel")
        s.collision(f"step_{i}_hull", hull)


def mobile():
    """The arms (origin: the ball on top of the crown's arches) and the three worlds that hang from them (origin: middle
    of the deck, away from the mast is +z). The worlds are objects of their own, they dip under Mario."""
    m = L.model("mobile", cull=4600)
    m.light(0, SUN_Y - MAST_Y, 0, (1.0, 0.74, 0.42), 12500, 0.85, shadow=False)
    q = MOBILE
    drop = MAST_Y - q["y"]
    for i in range(3):
        arm = tube([(0, 0, 100), (0, 60, 1200), (0, 40, 2500), (0, 0, q["r"])], 40, 5, "brass", caps=False)
        arm += ball(0, 0, q["r"], 74, "brass", 7)
        m.add(f"arm_{i}", arm.rot_y(120 * i), col=False, max_edge=2500)
    R = q["R"]
    for i, (top, under) in enumerate((("violet", "moss_under"), ("ring_flat", "gas"), ("cheese", "sand_under"))):
        m = L.model(f"world_{i}", cull=2400)
        m.light(0, SUN_Y - q["y"], -q["r"], (1.0, 0.74, 0.42), 12500, 0.95, shadow=False)
        m.light(0, 2600, 6000, (0.32, 0.36, 0.60), 15500, 0.9, shadow=False)
        m.add("cord", tube([(0, drop - 20, 0), (0, 40, 0)], 13, 4, "brass", caps=False) + torus(0, 52, 0, 34, 12, 8, 4, "brass").rot_x(90, 52, 0), col=False, max_edge=3000)
        w = spin([(0, -300), (150, -280), (270, -190), (R - 14, -50)], 14, [(under, 0.5, 0, 0.3), (under, 0.5, 0.3, 0.65), (under, 0.5, 0.65, 0.95)])
        w += spin([(R - 14, -50), (R, -46), (R, 0), (R - 34, 0)], 14, ["brass", ("mould", 2, 0, 1), "brass"])
        w += spin([(R - 34, 0), (150, 34), (0, 42)], 14, top)
        props = Mesh()                                          # each world has something of its own
        if i == 0:
            for d, s in ((40, 60), (160, 44), (250, 52)):
                x, _, z = P(d, 215)
                props += spin([(s * 0.3, 0), (s * 0.24, s)], 6, "cream").move(x, 14, z) + spin([(s * 0.2, s * 0.9), (s, s), (s * 0.7, s * 1.45), (0, s * 1.6)], 8, "mushroom").move(x, 14, z)
        elif i == 1:
            props += torus(0, -40, 0, R + 90, 20, 24, 4, "ring_side").warp(lambda p: (p[0], -40 + (p[1] + 40) * 0.5, p[2])).rot_x(12, -40, 0)
        else:
            wedge = prism([(0, 0), (0, 150), (110, 130)], 0, 74, {"top": "cheese", "side": "cheese", "bottom": "cheese"}, bottom=False)   # a slice was cut
            props += wedge.rot_y(30).move(-150, 24, -170)
        m.add("world", w.remove(lambda n, c: False))
        m.add("props", props, col=False)


def comet():
    """Flies towards +z. The tail is the deck: y = 0, from z = 260 back to z = -760."""
    m = L.model("comet", cull=1800)
    m.light(0, 700, 300, (0.7, 0.85, 1.0), 2500, 0.9, shadow=False)
    M("comet", tex="crystal", tile=300, tint=(1.0, 1.0, 1.0), shade=False)
    M("comet_deck", tex=art.star_field(64, 64), tile=360, tint=(1.5, 1.6, 1.4), shade=False, surface=NOT_SLIPPERY)
    M("comet_tail", tex=art.crystal(), tile=(300, 700), layer="transparent", alpha=0.5, shade=False, collide=False, two_sided=True, scroll=(0, -0.8))
    head = sphere(0, -20, 470, 270, 9, 6, "comet", 230, smooth=False)
    m.add("head", head, ao=False)
    plan_ = [(-310, 300), (-300, -60), (-210, -460), (0, -760), (210, -460), (300, -60), (310, 300)]
    m.add("deck", prism([(x, z) for x, z in plan_], -56, 0, {"top": "comet_deck", "side": "comet", "bottom": "comet"}), ao=False)
    # crystal railing; open on the left, towards the dock and the violet world
    rail = Mesh()
    line = [(-300, 250), (-290, -60), (-200, -460), (0, -735), (200, -460), (262, -210)]
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        n = max(2, round(math.dist((x0, z0), (x1, z1)) / 85))
        for i in range(n):
            h = 118 if i % 2 == 0 else 84
            x, z = lerp(x0, x1, (i + 0.5) / n), lerp(z0, z1, (i + 0.5) / n)
            rail += spin([(26, -10), (32, h * 0.6), (0, h)], 4, "comet").rot_y(math.degrees(math.atan2(x1 - x0, z1 - z0))).move(x, 0, z)
        m.collision("rail", quad((x0, 0, z0), (x1, 0, z1), (x1, 110, z1), (x0, 110, z0)).two_sided())
    m.add("rail", rail, col=False, ao=False)
    tail = Mesh()
    for s, l, w in ((0, 1700, 260), (-1, 1350, 170), (1, 1350, 170)):
        tail += strip([(s * 230, -60, 420), (s * 310, -60, -300), (s * 300, 30, -l * 0.6), (s * 420, 120, -l)], [w, w * 1.1, w * 0.6, 10], "comet_tail")
    m.add("tail", tail, col=False, ao=False)


def wall_gear():
    """Upright cog, radius 400, that faces +z: round the foot of the dial and on the wall inside the sun."""
    m = L.model("wall_gear", cull=700)
    m.light(0, 300, 1500, (1.0, 0.80, 0.50), 4000, 0.9, shadow=False)
    n, R = 14, 400
    up = lambda g: g.rot_x(90)                                  # lying flat (axis y, top up) -> facing +z
    g = spin([(R - 14, 0), (R - 14, 44), (R - 90, 44), (R - 90, 0)], n, ["gold", ("band", 2, 0, 1), "gold"])
    for i in range(n):
        w = math.pi * R / n * 0.52
        g += prism([(-w, R - 26), (-w * 0.55, R + 58), (w * 0.55, R + 58), (w, R - 26)], 4, 40, {"top": "plate", "side": "gold", "bottom": "gold"}, bottom=False).remove(lambda nn, c: nn[2] < -0.5).rot_y(360 / n * i)
    for i in range(5):
        g += prism([(-42, 70), (-26, R - 84), (26, R - 84), (42, 70)], 8, 36, {"top": "gear_units", "side": "gold", "bottom": "gold"}, bottom=False).rot_y(72 * i)
    g += spin([(104, 0), (104, 52), (64, 70), (0, 84)], 10, ["gold", "gold", "ember_rock"])
    m.add("gear", up(g), col=False)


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
    m.add("line", box(-11, 4, 0, 11, 13, 100, "line"), col=False, ao=False)
    M("line_glow", tex=art.beam(), fit=True, layer="transparent", alpha=0.75, shade=False, fog=False, collide=False)
    q = quad((-62, 1, 0), (-62, 1, 100), (62, 1, 100), (62, 1, 0), "line_glow")
    q.faces[0].uv = [(0, 0), (0, 1), (1, 1), (1, 0)]
    m.add("glow", q, col=False, ao=False)
    m = L.model("meteor", lit=True, cull=500)
    M("ember_rock", tex="molten", tile=170, shade=False)
    m.add("rock", boulder(110, 190, 31, "rock").move(0, 95, 0), col=False)
    m.add("heat", sphere(0, 0, 0, 84, 7, 4, "ember_rock", smooth=False).move(0, 20, 0), col=False, ao=False)
    M("mark", tex=art.target_mark(), fit=True, layer="transparent", alpha=0.8, shade=False, collide=False, fog=False)
    m = L.model("meteor_mark", cull=400)
    q = quad((-190, 0, 190), (190, 0, 190), (190, 0, -190), (-190, 0, -190), "mark")
    q.faces[0].uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    m.add("mark", q, col=False, ao=False)
    M("spark", tex=art.spark(), fit=True, layer="transparent", alpha=0.9, shade=False, fog=False, collide=False)
    m = L.model("glow", billboard=True, cull=400)
    m.add("glow", picture(0, 0, 0, 150, 150, "spark"), col=False, ao=False)
    # the hand of the great clock: from the toothed ring out over the hours
    m = machine("clock_hand", cull=3400)
    path = [(-46, 2330), (-46, 2560), (-88, 2600), (-46, 2640), (-34, 2800), (-120, 2830), (0, 2985), (120, 2830), (34, 2800), (46, 2640), (88, 2600), (46, 2560), (46, 2330)]
    M("hand", tint=(0.30, 0.38, 0.80))
    m.add("hand", prism(path[::-1], 6, 74, {"top": "hand", "side": "brass", "bottom": "brass"}))
    inlay = [(x * 0.62, 2655 + (z - 2655) * 0.93) for x, z in path]
    f = Mesh()
    for tri in triangulate(inlay[::-1]):
        pts = [(inlay[::-1][k][0], 76, inlay[::-1][k][1]) for k in tri]
        f.face(*(pts if polygon_normal(pts)[1] > 0 else pts[::-1]), mat="brass")
    m.add("inlay", f + spin([(46, 74), (40, 96), (0, 100)], 8, "brass").move(0, 0, 2600), col=False)
    # little moons on the way to the golden one
    m = L.model("moonlet", cull=700)
    m.light(0, 1500, -5000, (1.0, 0.74, 0.42), 12500, 0.9, shadow=False)
    m.light(0, 2600, 6000, (0.32, 0.36, 0.60), 15500, 0.9, shadow=False)
    R = 262
    moonlet = boulder(R, R * 1.1, 4, "moon_rock", "moon")
    m.collision("hull", moonlet.remove(lambda n, c: n[1] < -0.45))    # the crater's rim is too low to stumble over
    moonlet += spin([(R * 0.62, -4), (R * 0.46, 15), (R * 0.36, 15), (R * 0.2, 3)], 8, "moon") + disc(0, 3, 0, R * 0.2, 8, "crater_flat")
    m.add("look", moonlet, col=False)
    # astronaut helmets for the Goombas on the moon (they are drawn at 1.5 times this size)
    M("visor", tint=(0.75, 0.92, 1.0), layer="transparent", alpha=0.38, collide=False)
    M("shine", tint=(1, 1, 1), layer="transparent", alpha=0.75, shade=False, collide=False)
    m = L.model("helmet", lit=False, cull=300)
    m.add("glass", sphere(0, 46, 0, 62, 12, 7, "visor", 58), col=False, ao=False)
    m.add("collar", torus(0, 8, 0, 48, 8, 12, 4, "brass") + tube([(40, 80, -20), (58, 118, -30)], 3, 4, "brass", caps=False) + ball(58, 122, -30, 9, "paint_red", 5), col=False, ao=False)
    m.add("shine", Mesh().face((-34, 62, 49), (-20, 60, 56), (-14, 84, 45), (-28, 82, 42), mat="shine"), col=False, ao=False)
    m = L.model("helmet_shard", cull=200)
    m.add("shard", Mesh().face((-18, -14, 0), (20, -10, 0), (2, 22, 0), mat="shine").two_sided(), col=False, ao=False)


def bevel_star(r, h, mat):
    out, p, q = Mesh(), star_plan(r), star_plan(r * 0.72)
    n = len(p)
    for i in range(n):
        j = (i + 1) % n
        out.face((p[i][0], 0, p[i][1]), (p[j][0], 0, p[j][1]), (q[j][0], h, q[j][1]), (q[i][0], h, q[i][1]), mat=mat, col=(0.72, 0.72, 0.8))
        out.face((0, h, 0), (q[i][0], h, q[i][1]), (q[j][0], h, q[j][1]), mat=mat)
    return out


def launch_star():
    """A plate in the great wheel with a star that floats over it."""
    M("launch", tex=art.launch_star(), fit=True, layer="alpha", collide=False, shade=False)
    M("star_gold", tint=(1.0, 0.86, 0.30), shade=False)
    m = L.model("launch_star", cull=500)
    m.light(0, 260, 0, (1.0, 0.85, 0.5), 700, 0.9, shadow=False)
    m.add("rim", spin([(196, 0), (190, 20), (168, 22), (164, 6)], 14, "gold"), col=False)
    q = quad((-172, 8, 172), (172, 8, 172), (172, 8, -172), (-172, 8, -172), "launch")
    q.faces[0].uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    m.add("plate", q, col=False, ao=False)
    m = L.model("launch_top", cull=300)
    s = Mesh()
    pts = [(x, y) for x, y in star_plan(92, 0.5)]
    for i in range(10):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % 10]
        lit = (1.0, 1.0, 1.0) if i % 2 else (0.80, 0.66, 0.42)
        s.face((0, 0, 30), (x1, y1, 0), (x0, y0, 0), mat="star_gold", col=lit).face((0, 0, -30), (x0, y0, 0), (x1, y1, 0), mat="star_gold", col=lit)
    m.add("star", s, col=False, ao=False)


gear_ring(); mobile(); comet(); small_machines(); wall_gear(); launch_star()
a.obj("MODEL_NONE", "bhvSloWorld", (0, 0, 0), note="camera, pond, net")
# in the air: steam over the teacup, two small volcanoes, snow, the waterfall of the moss planet, falling stars
AIR = lambda kind, first=0: f"0x{first:02X}{('steam', 'volcano', 'snow', 'waterfall', 'star', 'pool').index(kind):02X}0000"
a.obj("MODEL_NONE", "bhvSloAir", P(33, 5325, WHEEL_Y + 215), param=AIR("steam"), note="air")
for i, (vx, vz, h, _) in enumerate(VOLCANOES):
    a.obj("MODEL_NONE", "bhvSloAir", (B612["c"][0] + vx, B612["c"][1] + h, B612["c"][2] + vz), param=AIR("volcano", i), note="air")
a.obj("MODEL_NONE", "bhvSloAir", (centre(ICE)[0], ICE["y"], centre(ICE)[2]), param=AIR("snow"), note="air")
a.obj("MODEL_NONE", "bhvSloAir", on(MOSS, 0, 1125, 70), param=AIR("waterfall"), note="air")
a.obj("MODEL_NONE", "bhvSloAir", (0, 5000, 0), param=AIR("star"), note="air")
a.obj("MODEL_SLO_SUN", "bhvSloSun", (0, SUN_Y, 0), note="the sun's head")
LATER = "ACT_2 | ACT_3 | ACT_4 | ACT_5 | ACT_6"
BB = lambda v, aa=0, dd=0: f"0x{aa:02X}{v:02X}00{dd:02X}"
TURN = lambda speed, axis=0, size=0: f"0x{size:02X}{axis + (2 if speed < 0 else 0):02X}00{abs(speed) // 4:02X}"   # size / 10 of the model, axis 0 yaw 1 roll, angle per frame
a.obj("MODEL_SLO_GEAR_RING", "bhvSloGearRing", (0, 0, 0), note="ring")
a.obj("MODEL_SLO_GEAR_STEPS", "bhvSloGearSteps", (0, 0, 0), acts=LATER, note="ring")
a.obj("MODEL_SLO_CLOCK_HAND", "bhvSloClockHand", (0, 0, 0), yaw=20, note="clock hand")
a.obj("MODEL_SLO_MOBILE", "bhvSloMobile", (0, MAST_Y, 0), yaw=200, note="mobile")
for i in range(3):
    p = P(200 + 120 * i, MOBILE["r"], MOBILE["y"])
    a.obj(f"MODEL_SLO_WORLD_{i}", "bhvSloMobileWorld", p, yaw=200 + 120 * i, param=BB(i), note="mobile")
for i, (d, r, y, R) in enumerate(ROCKS["moon-crescent"]):
    a.obj("MODEL_SLO_MOONLET", "bhvSloMoonlet", P(d, r, y), yaw=d, param=BB(i), note="moonlet")
a.obj("MODEL_SLO_COMET", "bhvSloComet", comet_point(0), yaw=DOCK_YAW, param=BB(0), acts="ACT_3 | ACT_4 | ACT_5 | ACT_6", note="comet")
a.obj("MODEL_SLO_COMET", "bhvSloComet", comet_point(0), yaw=DOCK_YAW, param=BB(1), acts="ACT_1 | ACT_2", note="comet")
c5 = centre(CHART)
a.obj("MODEL_NONE", "bhvSloConstellation", c5, param="0x04000000", note="star 5")
for i, p in enumerate(PADS):
    a.obj("MODEL_SLO_STAR_SWITCH", "bhvSloStarSwitch", (c5[0] + p[0], c5[1] + 1, c5[2] + p[2]), yaw=330 + 72 * i, param=BB(i), note="star switch")
a.obj("MODEL_NONE", "bhvSloMeteorShower", (0, 0, 0), param=BB(int(3100 / 50), dd=66), acts="ACT_3 | ACT_4 | ACT_5 | ACT_6", note="meteors on the dial")
a.obj("MODEL_NONE", "bhvSloMeteorShower", c5, param=BB(int(1000 / 50), aa=1, dd=56), acts="ACT_5 | ACT_6", note="meteors on the chart")

for i, (pitch, speed) in enumerate(((20, 0x1C), (-15, -0x14))):
    a.obj(f"MODEL_SLO_HOOP_{i}", "bhvSloTurner", (0, SUN_Y, 0), yaw=40 + 150 * i, pitch=pitch, param=TURN(speed), note="hoop")
for i in range(18):                                             # clockwork under the dial; every second one turns the other way
    a.obj("MODEL_SLO_WALL_GEAR", "bhvSloTurner", P(10 + 20 * i, 2480, -640), yaw=10 + 20 * i, roll=13 * (i % 2), param=TURN(0xC0 if i % 2 else -0xC0, 1), note="clockwork")
for i, (d, r, _, _) in enumerate(LAUNCH):
    a.obj("MODEL_SLO_LAUNCH_STAR", "bhvSloLaunchStar", P(d, r, WHEEL_Y), yaw=d, param=BB(i), note="launch star")

# -- the stars ----------------------------------------------------------------------------------------------------
a.obj("MODEL_STAR", "bhvStar", (0, CROWN_Y + 240, -410), param="0x00000000", note="star 1")
a.obj("MODEL_STAR", "bhvStar", (centre(CRESCENT)[0], CRESCENT["y"] + 230, centre(CRESCENT)[2]), param="0x01000000", note="star 2")
a.obj("MODEL_STAR", "bhvStar", (FAR["c"][0], FAR["c"][1] + 300, FAR["c"][2]), param="0x02000000", note="star 3")
a.obj("MODEL_NONE", "bhvHiddenRedCoinStar", (*centre(RINGED)[:1], 1220 + 240, centre(RINGED)[2]), param="0x03000000", note="star 4")

# -- enemies ------------------------------------------------------------------------------------------------------
for lx, lz, y in ((-420, 560, 270), (560, 420, 260), (-520, -430, 260)):
    a.obj("MODEL_GOOMBA", "bhvGoomba", on(MOSS, lx, lz, y + 20), yaw=60, note="moss")
a.obj("MODEL_PIRANHA_PLANT", "bhvPiranhaPlant", on(MOSS, 640, -560, 185), yaw=240, note="moss")
for lx, lz in ((-520, 480), (620, 500), (-500, -500)):
    a.obj("MODEL_SLO_HELMET", "bhvSloMoonGoomba", on(MOON, lx, lz, 1150), yaw=60, note="moon")
for lx, lz in ((-880, 180), (560, 780)):
    a.obj("MODEL_SLO_SPINDRIFT", "bhvSpindrift", on(ICE, lx, lz, 420), yaw=0, note="ice")
a.obj("MODEL_NONE", "bhvPokey", on(DESERT, 330, 40, 520), yaw=0, note="desert")
a.obj("MODEL_NONE", "bhvPokey", on(DESERT, 60, 520, 505), yaw=0, note="desert")
for d in (105, 255):
    a.obj("MODEL_BLACK_BOBOMB", "bhvBobomb", P(d, 2850, 10), yaw=d, note="dial")
for phi, r in ((30, 1425), (270, 2050)):
    p = ring_point(phi, r, 230)
    a.obj("MODEL_SNUFIT", "bhvSnufit", p, yaw=face(p, (0, 0, 0)), note="rings")
for k in (4, 8):                                                # circle the tips of two sun rays
    d, y = RAYS[k]
    a.obj("MODEL_AMP", "bhvCirclingAmp", P(d + 2, 1330, y + 70), param=BB(0), note="sun rays")
for d in (24, 98, 262):
    a.obj("MODEL_SCUTTLEBUG", "bhvScuttlebug", P(d, 4950, WHEEL_Y + 20), yaw=d + 180, note="wheel")
a.obj("MODEL_NONE", "bhvMrI", P(188, 4950, WHEEL_Y + 56), yaw=0, note="wheel")
a.obj("MODEL_NONE", "bhvGoombaTripletSpawner", P(330, 5050, WHEEL_Y + 10), note="wheel")
a.obj("MODEL_HEART", "bhvRecoveryHeart", P(90, 4950, WHEEL_Y + 90), note="heart")
a.obj("MODEL_HEART", "bhvRecoveryHeart", P(225, 2750, 90), note="heart")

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
zone((FAR_NET["c"][0], FAR_NET["c"][1] - 40, FAR_NET["c"][2]), FAR_NET["R"])

# -- warps --------------------------------------------------------------------------------------------------------
a.obj("MODEL_NONE", "bhvWarp", (0, CROWN_Y - 270, 0), param="0x140C0000", note="warp into the sun")
eye = (TELESCOPE[0] - 67, 800, TELESCOPE[1] + 560)
crater_warp = on(MOON, -330, -250, 1138)
a.obj("MODEL_NONE", "bhvFadingWarp", eye, yaw=173, param="0x0A200000", note="eyepiece")
a.obj("MODEL_NONE", "bhvFadingWarp", crater_warp, yaw=60, param="0x0A210000", note="big crater")

p = (FAR_NET["c"][0], FAR_NET["c"][1] - 96, FAR_NET["c"][2])      # out of the far net: back to the dock
a.obj("MODEL_NONE", "bhvFadingWarp", p, param="0x10220000", note="far net")

# -- signs --------------------------------------------------------------------------------------------------------
def sign(dialog, pos, yaw, **kw):
    a.obj("MODEL_WOODEN_SIGNPOST", "bhvMessagePanel", pos, yaw=yaw, param=f"DIALOG_{dialog} << 16", note="sign", **kw)


sign(228, (330, 800, 5270), 0)
p = on(MOSS, 330, -880, 150); sign(229, p, face(p, on(MOSS, 0, -930, 0)))
p = (lambda c: (c[0] + P(166, 840)[0], c[1], c[2] + P(166, 840)[2]))(centre(CHART)); sign(230, p, face(p, centre(CHART)))
p = (lambda c: (c[0] - 170, c[1], c[2] - 95))(centre(DOCK)); sign(231, p, 61, acts="ACT_3 | ACT_4 | ACT_5 | ACT_6"); sign(239, p, 61, acts="ACT_1 | ACT_2")
p = P(236, 4460, 1000)
sign(238, (p[0], 1004, p[2]), 60)
p = on(RINGED, -190, -800, 700); sign(232, p, 300)
p = P(13, 2560); sign(233, p, face(p, P(4, 3300)))
p = on(MOON, 250, -1120, 1000); sign(234, p, face(p, P(238, 3700)))
for d_, look_ in ((81, 70), (206, 216), (346, 336)):
    p = P(d_, WHEEL_R0 + 190, WHEEL_Y); sign(235, p, face(p, P(look_, 5200)))
p = on(ICE, 330, -880, 300); sign(237, p, face(p, on(ICE, 0, -930, 0)))

# -- coins --------------------------------------------------------------------------------------------------------
def arc_coins(d0, d1, r, y, n):
    a.coins([P(lerp(d0, d1, i / (n - 1)), r, y) for i in range(n)])


a.coin_line((0, 375, 3700), (0, 105, 3260), 3)
arc_coins(35, 52, 2750, 40, 5)
arc_coins(68, 82, 2750, 40, 4)
arc_coins(212, 228, 2750, 40, 5)
arc_coins(312, 325, 2750, 40, 4)
for mx, mz, _, _ in MUSHROOMS:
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
for mx, mz, mr, top in MESAS[:2]:
    a.coins([on(DESERT, mx - 70, mz, top + 45), on(DESERT, mx + 70, mz, top + 45)])
a.coins([on(DESERT, -140 + 75 * i, -660, 545 + 20) for i in (0, 1, 3, 4)])
for d0 in (24, 135, 160, 224, 345):
    arc_coins(d0 - 4, d0 + 4, 5060, WHEEL_Y + (105 if d0 in (135, 224) else 45), 4)
a.coins([on(MOSS, 500 * s, 250, WHEEL_Y + 105) for s in (-1, 1)] + [on(DESERT, 500 * s, 250, WHEEL_Y + 105) for s in (-1, 1)])

for s0, side in ((4200, -130), (7000, 130), (17500, -130), (22000, 130), (27500, 0), (33000, -130), (38500, 130)):
    a.coins([comet_point(s0 + 320 * i, side, 40) for i in range(5)], acts="ACT_3 | ACT_4 | ACT_5 | ACT_6")

REDS = [(14, 2050, 60), (40, 1425, 60), (82, 2050, 60), (124, 2050, 60), (182, 2050, 60), (258, 2050, 60), (290, 1425, 60), (344, 2050, 60)]
for phi, r, up in REDS:
    a.obj("MODEL_RED_COIN", "bhvRedCoin", ring_point(phi, r, up), note="red coin")

a.obj("MODEL_BLUE_COIN_SWITCH", "bhvBlueCoinSwitch", on(ICE, -40, -60, 505), note="blue switch")
for p in CHUTE[2:-2:2][:6]:
    a.obj("MODEL_BLUE_COIN", "bhvHiddenBlueCoin", (p[0], p[1] + 60, p[2]), note="blue coin")

# -- the prize on the mesas: ten coins and a launch star that throws Mario over to the chart. In acts 5 and 6, when most
#    stars are found, there are wings at the foot of the mesas: up with them and off the star, round the sun along coins
WINGS = "ACT_5 | ACT_6"
wx_, wz_, _, wtop = MESAS[1]
a.obj("MODEL_EXCLAMATION_BOX", "bhvExclamationBox", on(DESERT, wx_, wz_, wtop + 290), param="0x00060000", note="ten coins")
a.obj("MODEL_EXCLAMATION_BOX", "bhvExclamationBox", on(DESERT, -120, 300, 800), param="0x01000000", acts=WINGS, note="wing cap")
a.obj("MODEL_SLO_LAUNCH_STAR", "bhvSloLaunchStar", on(DESERT, MESAS[2][0], MESAS[2][1], MESAS[2][3]), yaw=0, param=BB(len(LAUNCH)), note="launch star")
a.obj("MODEL_SLO_LAUNCH_STAR", "bhvSloLaunchStar", P(*LAUNCH_HUB[0], HUB_Y), yaw=LAUNCH_HUB[0][0], param=BB(len(LAUNCH) + 1), note="launch star on the hub, for those who have star 1")
a.coins([P(294 + 15 * i, 2350, 1750 - 50 * i) for i in range(10)], acts=WINGS)

# -- 1-ups --------------------------------------------------------------------------------------------------------
UPS = [(TELESCOPE_TIP[0], TELESCOPE_TIP[1] + 90, TELESCOPE_TIP[2]), (B612["c"][0] + 60, B612["c"][1] + 60, B612["c"][2] - 210),
       centre(LOOKOUT)[:1] + (LOOKOUT["y"] + 60,) + centre(LOOKOUT)[2:], P(180, 640, WHEEL_Y + 60)]
for p in UPS:
    a.obj("MODEL_1UP", "bhv1Up", p, note="1-up")
