"""The big top: the tent on the hill (area 1) and the ring inside it (area 2)."""
import math

from sm64kit import *          # noqa: F401,F403

import layout as l
import props as p
from park import halo
from rides import strut

WARM = (1.0, 0.62, 0.3)


def exterior(k):
    a = k.a
    x, z = l.TENT
    y, r = l.HILL, l.TENT_R
    n = 20
    a.add("tent_wall", lathe([(r, y - 10), (r, y + 440)], n, "tent_cloth", x, z, smooth=False), max_edge=900)
    prof = [(r + 80, y + 420), (r - 60, y + 560), (820, y + 800), (490, y + 1140), (270, y + 1480), (190, y + 1800)]
    a.add("tent_roof", lathe(prof, n, "tent_cloth", x, z, smooth=False), max_edge=900)
    m = lathe([(r, y + 424), (r + 80, y + 420)], n, "dark_wood", x, z, smooth=False)
    eave = circle(x, z, r + 82, n)
    for q, w in zip(eave, eave[1:] + eave[:1]):
        m.face((q[0], y + 290, q[1]), (w[0], y + 290, w[1]), (w[0], y + 424, w[1]), (q[0], y + 424, q[1]), mat="red_edge", uv=[(0, 5), (400, 5), (400, 150), (0, 150)])
    m += p.band(x, z, 498, y + 1090, y + 1170, n)
    # crow's nest: where the human cannonball lands
    top = y + 1800
    a.add("nest", cylinder(x, top - 40, z, 300, 40, 12, {"top": "planks", "side": "gold", "bottom": "dark_wood"}, smooth=False))
    m += p.band(x, z, 306, top - 40, top + 14, 12) + p.post(x, z, 20, top, top + 560, "gold", 5) + p.flag(top + 420, 260, "red_paint").move(x + 14, 0, z) + p.globe(x, top + 580, z, 40, 6, 4, "lamp")
    a.collision("nest_rim", lathe([(302, top - 40), (302, top + 70)], 12, None, x, z) + lathe([(284, top), (284, top + 70)], 12, None, x, z).flip() + lathe([(302, top + 70), (284, top + 70)], 12, None, x, z))
    m += lathe([(302, top + 14), (302, top + 70), (284, top + 70), (284, top)], 12, ["red_panel", "gold", "red_panel"], x, z, smooth=False)
    a.obj("MODEL_NONE", "bhvPoleGrabbing", (x, top, z), param="56 << 16", note="mast in the nest")          # no wall: a flying Mario grabs it
    k.glow(x, top + 580, z, "glow_big", WARM, 1300, 0.8)
    # strings of bulbs from the nest down to poles on the hill
    for i in range(8):
        ang = math.radians(22.5 + 45 * i)
        px, pz = x + (r + 260) * math.sin(ang), z + (r + 260) * math.cos(ang)
        ex, ez = x + (r + 90) * math.sin(ang), z + (r + 90) * math.cos(ang)
        a.add("tent_string", p.string((x + 300 * math.sin(ang), top - 20, z + 300 * math.cos(ang)), (ex, y + 560, ez), 130, 5), col=False, ao=False)
        if k.land.zone(px, pz).name == "hill" and i not in (1, 2):
            m += strut((px, y - 20, pz), (ex, y + 600, ez), 18, "white_wood") + sphere(ex, y + 615, ez, 26, 6, 4, "gold")
    a.add("tent_parts", m, col=False)
    # the way in, looking east
    fx = x + r + 90
    place = lambda q: q.rot_y(90).move(fx, y, z)
    gate = arch(760, 560, 300, 330, 380, {"side": "red_panel", "inner": "gold", "top": "gold"}, n=8)
    a.collision("tent_gate_solid", place(arch(760, 560, 300, 330, 380, None, n=4) + box(-300, 560, -60, 300, 860, 40, skip=("bottom",))))
    gate += p.slab([(-380, 560), (380, 560), (380, 640), (230, 850), (0, 930), (-230, 850), (-380, 640)], -30, 40, "star_cloth", "gold", "red_panel")
    gate += p.letters("BIG TOP", 560, 34).move(0, 610, 52)
    rim_ = [(-165, 0), (-165, 215)] + [(-165 * math.cos(math.pi * i / 6), 215 + 165 * math.sin(math.pi * i / 6)) for i in range(1, 6)] + [(165, 215), (165, 0)]
    gate += p.ribbon(rim_, 60, 154)
    gate += Mesh().face((-165, 0, -70), (165, 0, -70), (165, 390, -70), (-165, 390, -70), mat="black")
    for s in (-1, 1):
        gate += picture(s * 285, 250, 154, 130, 260, "poster_boo" if s < 0 else "poster_star")
        gate += Mesh().face((s * 165, 0, 60), (s * 60, 0, 40), (s * 110, 220, 50), (s * 165, 390, 60), mat="gold_cloth") if s < 0 else \
            Mesh().face((60, 0, 40), (165, 0, 60), (165, 390, 60), (110, 220, 50), mat="gold_cloth")
        gate += p.post(s * 340, 220, 18, 0, 430, "gold") + p.globe(s * 340, 455, 220, 34, 6, 4, "lamp")
        k.glow(fx + 220, y + 455, z - s * 340, "glow", WARM, 1100, 1.1)
    a.add("tent_gate", place(gate), col=False)
    k.pool(fx + 380, z, 520)
    # artists' entrance at the back, over the alley
    back = Mesh().face((-120, 0, 0), (120, 0, 0), (80, 300, -10), (-80, 300, -10), mat="black")
    for s in (-1, 1):
        q = [(s * 190, 0, 10), (s * 96, 0, 26), (s * 60, 300, 6), (s * 110, 320, 4)]
        back.face(*(q if s < 0 else q[::-1]), mat="gold_cloth")
    back += p.sign_board("sign_artists", 300, 110, 14).move(0, 345, 104)
    a.add("artists_door", back.rot_y(-90).move(x - r - 8, y, z), col=False)
    k.glow(x - r - 130, y + 300, z, "glow", WARM, 900, 1.2)
    a.add("artists_lamp", p.post(x - r - 130, z, 10, y, y + 290, "iron", 4).move(0, 0, 210) + p.globe(x - r - 130, y + 300, z + 210, 24, 6, 4, "lamp"), col=False)
    a.obj("MODEL_NONE", "bhvWarp", (fx - 60, y, z), 90, "0x0C0B0000", note="into the big top")


def disc_fit(y, r, n, mat):
    """Round plate with the whole picture on it."""
    pts = circle(0, 0, r, n)
    return Mesh().face(*[(x, y, z) for x, z in pts], mat=mat, uv=[(0.5 + x / r / 2, 0.5 - z / r / 2) for x, z in pts])


def models(L):
    for colour in ("red", "blue", "gold", "green", "purple"):
        b, mat = L.model(f"balloon_{colour}", cull=500), f"balloon_{colour}"
        b.add("balloon", lathe([(12, -112), (40, -88), (88, -20), (98, 34), (72, 88), (30, 112), (0, 116)], 10, mat) + cone(0, -132, 0, 22, 26, 6, mat, bottom=False)
              + tube([(0, -128, 0), (8, -180, 0), (-6, -230, 0), (4, -290, 0)], 3, 3, "cream_paint", caps=False)
              + picture(0, 22, 97, 80, 80, "balloon_star") + picture(0, 22, -97, 80, 80, "balloon_star", 180), col=False)
        b.light(-160, 200, 160, (1.0, 0.85, 0.7), 700, 1.2, shadow=False)
        b.light(160, 60, -160, (0.6, 0.6, 1.0), 700, 0.9, shadow=False)
    for colour in ("red", "gold", "blue"):
        L.model(f"confetti_{colour}", cull=60).add("paper", quad((-11, -7, 0), (11, -7, 0), (11, 7, 0), (-11, 7, 0), f"confetti_{colour}"), col=False, ao=False)
    L.model("spot_pool", cull=700).add("pool", picture(0, 0, 0, 700, 700, "spot_pool", 0, -90), col=False, ao=False)
    h = L.model("hoop", cull=300)                    # origin in the middle of the hole; looks along x
    h.add("hoop", (torus(0, 0, 0, 190, 20, 16, 5, "red_paint").rot_x(90) + p.band(0, 0, 212, -14, 14, 16, "bulbs").rot_x(90)).rot_y(90), col=False)
    h.light(0, 0, 0, WARM, 500, 1.4, shadow=False)
    r = L.model("brass_ring", cull=200)
    r.add("ring", torus(0, 0, 0, 58, 11, 12, 5, "bell").rot_x(90) + p.star_solid(26, 10).move(0, 58, 0), col=False)
    r.light(0, 0, 160, WARM, 500, 1.3, shadow=False)
    r.light(0, 0, -160, WARM, 500, 1.3, shadow=False)
    t = L.model("trapeze", cull=1200)
    m = Mesh()
    for s in (-1, 1):
        m += strut((s * 130, 0, 0), (s * 130, 900, 0), 7, "cream_paint", n=3)
    t.add("trapeze", m + box(-150, -16, -78, 150, 6, 78, {"side": "gold", "top": "red_paint"}), col=False)
    t.collision("bar", box(-150, -16, -82, 150, 6, 82))
    b = L.model("searchlight", cull=9000)
    b.add("beam", p.beam_planes(110, 620, 5200), col=False, ao=False)
    s = L.model("spotlight", cull=3000)
    s.add("beam", p.beam_planes(56, 400, 2300, "beam", 4, 4, 0.5).rot_x(180), col=False, ao=False)


def interior(L):
    a = L.area(2)
    R, wall, n = l.RING_R, 1250, 24
    flat = lambda r0, r1, mat, y=0: ring(0, y, 0, r0, r1, n, mat)
    a.add("sawdust", flat(520, 1130, "sawdust") + disc(0, 0, 0, 520, n, "sawdust"), max_edge=520)
    a.add("walk", flat(1130, 1700, "carpet"), max_edge=620)
    a.add("walk", flat(1640, 1780, "carpet", -3), ao=False)        # under the seam between the round carpet and the finer aisles and benches
    for q in a.parts:                                # lay the pattern flat instead of round the middle
        for f in q.mesh.faces:
            f.uv = None
    # kerb round the ring, open towards the four aisles
    for q in range(4):
        a.add("kerb", lathe([(1230, 0), (1230, 60), (1130, 60), (1130, 0)], 6, ["ring_kerb", "gold", "ring_kerb"], arc=56, start=90 * q + 17, smooth=False), max_edge=600)
        for e in (17, 73):
            c = math.radians(90 * q + e)
            a.add("kerb_post", cylinder(1180 * math.sin(c), 0, 1180 * math.cos(c), 64, 110, 8, {"side": "gold", "top": "red_paint"}, bottom=False))
            a.add("kerb_lamp", p.globe(1180 * math.sin(c), 135, 1180 * math.cos(c), 34, 6, 4, "lamp"), col=False)
    # benches in rising rows: west and east blocks, with aisles in the south and the north. Solid steps: Mario can sit with the audience
    rows, depth, rise = 5, 140, 95
    for start in (14, 194):
        for i in range(rows):
            r0 = 1700 + depth * i
            a.add("bleacher", lathe([(r0, rise * i), (r0, rise * (i + 1)), (r0 + depth, rise * (i + 1))], 14, ["row_front", "bleacher"], arc=152, start=start, smooth=False).flip(), max_edge=900)
            a.add("audience", lathe([(r0 + 88, rise * (i + 1) - 6), (r0 + 88, rise * (i + 1) + 148)], 14, "crowd", arc=147, start=start + 2 + (i % 2) * 1.4), col=False, ao=False, max_edge=1500)
        for e in (start, start + 152):               # sides of the blocks
            c = math.radians(e)
            m = Mesh()
            for i in range(rows):
                r0, r1, h = 1700 + depth * i, 1700 + depth * (i + 1), rise * (i + 1)
                q = [(r0 * math.sin(c), 0, r0 * math.cos(c)), (r1 * math.sin(c), 0, r1 * math.cos(c)), (r1 * math.sin(c), h, r1 * math.cos(c)), (r0 * math.sin(c), h, r0 * math.cos(c))]
                m.face(*(q if e == start else q[::-1]), mat="red_panel")
            a.add("bleacher_side", m)
    for q in range(7):                               # on the top row: coins in the east, a 1-up in the west
        c = math.radians(60 + 10 * q)
        a.coins([(2330 * math.sin(c), rise * rows + 40, 2330 * math.cos(c))])
    a.obj("MODEL_1UP", "bhv1Up", (-2330, rise * rows + 30, 0), note="1-up on the best seat")
    for mid in (0, 180):                             # aisles, out to the wall
        c = [math.radians(mid + e) for e in (-14, -7, 0, 7, 14)]
        for r0, r1 in ((1700, 2050), (2050, R)):
            m = Mesh()
            for u, w in zip(c, c[1:]):
                m.face((r0 * math.sin(u), 0, r0 * math.cos(u)), (r1 * math.sin(u), 0, r1 * math.cos(u)), (r1 * math.sin(w), 0, r1 * math.cos(w)), (r0 * math.sin(w), 0, r0 * math.cos(w)), mat="carpet")
            a.add("aisle", m)
    # canvas: striped walls, a painted night sky as roof
    a.add("canvas", lathe([(R, 0), (R, wall)], n, "tent_cloth", smooth=False).flip(), max_edge=1200)
    a.add("sky_canvas", lathe([(R, wall), (1500, 2150), (700, 2720), (0, 3050)], n, "star_cloth_big", smooth=False).flip(), max_edge=1500)
    a.add("canvas_edge", p.band(0, 0, R - 20, wall - 60, wall + 30, n).flip(), col=False, ao=False)
    for i in range(n):
        c0, c1 = TAU * i / n, TAU * (i + 1) / n
        f = [((R - 24) * math.sin(c), h, (R - 24) * math.cos(c)) for c, h in ((c1, wall - 190), (c0, wall - 190), (c0, wall - 50), (c1, wall - 50))]
        a.add("canvas_scallop", Mesh().face(*f, mat="gold_edge", uv=[(0, 5), (800, 5), (800, 150), (0, 150)]), col=False, ao=False)
    # four king poles with platforms and the high wire
    poles, deck, high = [], l.TRAPEZE_Y, 2300
    for i in range(4):
        c = math.radians(45 + 90 * i)
        x, z = 1440 * math.sin(c), 1440 * math.cos(c)
        poles.append((x, z))
        a.add("king_pole", cylinder(x, 0, z, 46, high, 8, "barber_small", r2=36, top=False, bottom=False) + cylinder(x, 0, z, 86, 60, 8, {"side": "gold", "top": "gold"}, bottom=False, smooth=False), max_edge=1200)
        ux, uz = -math.sin(c), -math.cos(c)
        a.add("king_deck", cylinder(x + ux * 110, deck - 34, z + uz * 110, 190, 34, 10, {"top": "planks", "side": "gold", "bottom": "dark_wood"}, smooth=False)
              + p.band(x + ux * 110, z + uz * 110, 194, deck - 34, deck + 4, 10))
        lx, lz = x + math.cos(c) * 380, z - math.sin(c) * 380           # climbing pole beside it, a handstand's jump away
        a.add("climb", strut((x, deck + 150, z), (lx, deck + 150, lz), 6, "gold", n=3), col=False)
        a.add("climb", cylinder(lx, 0, lz, 15, deck + 170, 6, "gold", bottom=False) + p.globe(lx, deck + 180, lz, 28, 6, 4, "lamp"), col=False)
        a.obj("MODEL_NONE", "bhvPoleGrabbing", (lx, 0, lz), param=f"{(deck + 160) // 10} << 16", note="king pole")
        a.light(x + ux * 160, deck + 300, z + uz * 160, WARM, 800, 0.9)
        halo(a, lx, deck + 180, lz)
    for (xa, za), (xb, zb) in ((poles[0], poles[1]), (poles[2], poles[3])):             # wires on the east and the west side
        d = math.dist((xa, za), (xb, zb))
        ux, uz = (xb - xa) / d, (zb - za) / d
        pa, pb = (xa + ux * 60, deck, za + uz * 60), (xb - ux * 60, deck, zb - uz * 60)
        ix, iz = -math.copysign(90, xa), 0
        q0, q1 = (pa[0] + ix, deck - 2, pa[2]), (pb[0] + ix, deck - 2, pb[2])
        a.add("wire", road([q0, q1], 60, {"top": "planks", "side": "gold", "bottom": "dark_wood"}, thick=16), col=False)          # a plank on two ropes
        for w in (-1, 1):
            a.add("wire", strut((q0[0] + w * 34, q0[1], q0[2]), (q1[0] + w * 34, q1[1], q1[2]), 7, "gold", n=3), col=False)
        a.collision("wire_solid", road([q0, q1], 110, None, thick=20), "SURFACE_NO_CAM_COLLISION")
    # fairground organ on a stage in the north aisle
    zb = -(R - 60)
    a.add("organ_stage", box(-460, 0, zb + 40, 460, 120, zb + 520, {"top": "planks", "side": "red_panel"}, skip=("bottom",)))
    a.add("organ_steps", ramp(0, 0, zb + 850, 420, 330, 120, {"top": "carpet", "side": "gold"}, 180))
    o = box(-400, 120, zb + 40, 400, 520, zb + 230, {"side": "purple_panel", "top": "gold"}, skip=("bottom", "back"))
    o += p.slab([(-400, 520), (400, 520), (400, 760), (250, 860), (110, 1010), (0, 1060), (-110, 1010), (-250, 860), (-400, 760)], zb + 40, zb + 110, "star_cloth", "gold", "gold")
    a.collision("organ_solid", box(-400, 120, zb + 40, 400, 1000, zb + 230, skip=("bottom",)))
    for i in range(9):
        h = (470, 400, 330, 270, 230, 270, 330, 400, 470)[i]
        o += cylinder(-320 + 80 * i, 520, zb + 170, 30, h * 0.8, 6, {"side": "gold", "top": "black"}, bottom=False)
    for s in (-1, 1):
        o += picture(s * 220, 330, zb + 233, 240, 300, "carousel_panel")
        o += p.band(s * 440, zb + 170, 46, 120, 200, 6) + p.post(s * 440, zb + 170, 26, 120, 760, "gold", 6) + p.globe(s * 440, 800, zb + 170, 46, 8, 5, "lamp")
        halo(a, s * 440, 800, zb + 210)
        a.light(s * 440, 760, zb + 420, WARM, 1100, 1.1)
    o += p.ribbon([(400, 525), (-400, 525)], -60, 0).flip().move(0, 0, zb + 234) + box(-70, 220, zb + 230, 70, 250, zb + 290, "cream_paint")
    a.add("organ", o, col=False)
    # the way out
    ze = R - 40
    door = arch(720, 640, 160, 340, 400, {"side": "red_panel", "inner": "gold", "top": "gold"}, n=8)
    a.collision("exit_solid", arch(720, 640, 160, 340, 400, None, n=4).rot_y(180).move(0, 0, ze - 60))
    rim_ = [(-170, 0), (-170, 230)] + [(-170 * math.cos(math.pi * i / 6), 230 + 170 * math.sin(math.pi * i / 6)) for i in range(1, 6)] + [(170, 230), (170, 0)]
    door += p.ribbon(rim_, 60, 84) + picture(0, 200, -60, 340, 410, "black") + p.sign_board("sign_exit", 300, 130, 20).move(0, 470, 104)
    a.add("exit", door.rot_y(180).move(0, 0, ze - 60), col=False)
    a.light(0, 420, ze - 420, WARM, 900, 1.0)
    # what the troupe left lying about
    tub = lambda r, h: lathe([(r, 0), (r * 0.8, h)], 12, "ring_kerb", smooth=False) + disc_fit(h, r * 0.8, 12, "pad_star")
    for x, z, r, h in ((-560, -420, 190, 130), (560, -420, 190, 130), (0, -760, 230, 190), (-1330, 520, 150, 110), (1390, -300, 150, 110)):
        a.add("tub", tub(r, h).move(x, 0, z), col=False)
        a.collision("tub_solid", cylinder(x, 0, z, r * 0.92, h, 10, None, bottom=False))
    for x, z, r, mat in ((-1450, -260, 110, "red_paint"), (1400, 430, 90, "blue_paint"), (1480, 560, 60, "gold_paint")):
        a.add("ball", sphere(x, r - 4, z, r, 10, 6, mat))
    for x, z, t in ((-1500, 260, 20), (1500, 60, -30), (420, 1960, 70), (-430, 1900, 15)):
        a.add("trunk", p.crate(170, 130).rot_y(t).move(x, 0, z))
    for x in (-700, 700):
        a.add("hoop_stand", lathe([(70, 0), (60, 26), (16, 40)], 8, "gold", x, 330) + p.post(x, 330, 14, 30, 130, "gold", 5), col=False)
        a.obj("MODEL_MNC_HOOP", "bhvMncHoop", (x, 330, 330), 0, note="hoop: jump through")
    # light: three beams on the ring
    for i, (x, z, c) in enumerate(((0, 0, (1.0, 0.85, 0.6)), (-700, 330, (1.0, 0.45, 0.4)), (700, 330, (0.5, 0.6, 1.0)))):
        a.light(x, 1500, z, c, 2300, 1.5, shadow=False)
    for i, (x, z) in enumerate(((0, 0), (-700, 330), (700, 330))):
        a.obj("MODEL_MNC_SPOTLIGHT", "bhvMncSpotlight", (x, 2290, z), param=f"{i} << 16", note="spotlight")
        a.add("lamp_can", cylinder(x, 2270, z, 62, 110, 8, "iron", r2=40, smooth=False) + p.post(x, z, 8, 2370, 2900, "iron", 3), col=False, ao=False)
    for i, x in enumerate((-420, 420)):
        a.obj("MODEL_MNC_TRAPEZE", "bhvMncTrapeze", (x, deck + 40, 0), 90, f"{i} << 16", note="trapeze")
        a.add("rig", strut((x, deck + 930, -160), (x, deck + 930, 160), 16, "iron") + strut((x, deck + 930, -130), (x, 2700, -130), 8, "iron", n=3) + strut((x, deck + 930, 130), (x, 2700, 130), 8, "iron", n=3), col=False)
    a.obj("MODEL_NONE", "bhvCcStarMarker", (0, 210, 300), param="0x01000000", note="star of Big Boo")
    a.obj("MODEL_WOODEN_SIGNPOST", "bhvMessagePanel", (330, 0, 1560), 0, "DIALOG_226 << 16", note="sign 226")
    a.obj("MODEL_NONE", "bhvWarp", (0, 0, ze - 60), 180, "0x0C0B0000", note="out of the big top")
    a.camera("CAMERA_MODE_FREE_ROAM").sky((0.03, 0.02, 0.08))
    a.fog = False
    return a


def build(k):
    models(k.L)
    exterior(k)
    interior(k.L)
