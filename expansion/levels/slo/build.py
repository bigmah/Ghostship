"""Course 20, Starlight Orrery: a brass model of the heavens, afloat in the night.

    blender -b --python expansion/levels/slo/build.py

plan.py has all positions, art.py the textures, shapes.py what the kit doesn't have. NOTES.md explains the rest."""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "kit"), str(HERE)]
from sm64kit import *  # noqa: F401,F403,E402
import art  # noqa: E402
import texgen as tg  # noqa: E402
from plan import *  # noqa: F401,F403,E402
from shapes import *  # noqa: F401,F403,E402

L = Level("slo")
NOT_SLIPPERY, CLOSE, EIGHT = "SURFACE_NOT_SLIPPERY", "SURFACE_CLOSE_CAMERA", "SURFACE_CAMERA_8_DIR"

# -- materials ---------------------------------------------------------------------------------------------------
M = L.material
M("brass", tex=art.brass(), tile=320)
M("brass_dark", tex="brass", tile=320, tint=(0.72, 0.62, 0.6))
M("plate", tex=art.brass_plate(), tile=260)
M("mould", tex=art.moulding(), tile=1)                      # v 0..1 is the whole height
M("gear", tex=art.gear_plate(), tile=1)
M("gear_units", tex="gear", tile=560)
M("walnut", tex=art.walnut(), tile=520)
M("panel", tex=art.panel_side(), tile=1)
M("dial", tex=art.dial(), tile=1)
M("dial_units", tex="dial", tile=620)
M("enamel", tex=art.star_field(), tile=760)
M("rail", tex=art.rail(), tile=150, layer="alpha", collide=False, foliage=True, two_sided=True)
M("truss", tex=art.truss(), tile=(300, 150), layer="alpha", two_sided=True, collide=False)
M("arm", tex=art.walkway(), tile=(380, 380), surface=NOT_SLIPPERY)
M("ramp", tex="arm", tile=(480, 480), surface=NOT_SLIPPERY)
M("carpet", tex=art.carpet(), tile=1, surface=NOT_SLIPPERY)
M("marble", tex=art.marble_checker(), tile=520)
M("ivory", tex=art.ivory(), tile=460)
M("window", tex=art.window(), fit=True)
M("copper", tex=art.copper(), tile=1)
M("clock", tex=art.clock(), fit=True, layer="alpha", collide=False)
M("rose", tex=art.rose_compass(), fit=True, layer="transparent_decal", collide=False)
M("socket", tex=art.socket(), fit=True, layer="transparent_decal", collide=False)
for h, name in enumerate(("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
    M(f"hour_{h}", tex=art.numeral(name), fit=True, layer="transparent_decal", collide=False)
M("net", tex=art.net(), tile=300, layer="alpha", two_sided=True, foliage=True)
# planets
M("moss", tex=art.moss(), tile=520, surface="SURFACE_NOISE_DEFAULT")
M("moss_rock", tex=art.moss_side(), tile=1, surface="SURFACE_NOISE_DEFAULT")
M("moss_under", tex=art.bands(["#8fe068", "#3f9a4c", "#206a50", "#4cae58", "#1c5648", "#123c3c"], seed=2), tile=1)
M("mushroom", tex=art.mushroom(), tile=330)
M("cream", tint=(0.98, 0.93, 0.80))
M("sand", tex=art.sand(), tile=560, surface=NOT_SLIPPERY)
M("strata", tex=art.strata(), tile=(640, 420))
M("sand_under", tex=art.bands(["#f0a860", "#d0683a", "#a8402a", "#e08848", "#8a3428", "#54202a"], seed=5), tile=1)
M("cactus", tex=tg.stripes(16, 16, "#2a7a48", "#46a858", angle=0), tile=70)
M("snow", tex=art.snow(), tile=560, surface=NOT_SLIPPERY)
M("lake", tex=art.ice(), tile=620, surface="SURFACE_ICE")
M("ice_under", tex=art.bands(["#e8f8ff", "#8cc8f4", "#4f8fe0", "#a8dcff", "#3a68c4", "#263c88"], seed=8), tile=1)
M("crystal", tex=art.crystal(), tile=1, tint=(1, 1, 1))
M("moon", tex=art.moondust(), tile=640)
M("moon_rock", tex=art.moon_rock(), tile=420)
M("moon_under", tex=art.bands(["#c8c8d0", "#9494a8", "#6c6c88", "#a0a0b4", "#54546e", "#363654"], seed=11), tile=1)
M("crater", tex=art.crater_floor(), fit=True)
M("gas", tex=art.gas(), tile=1)
M("ring_a", tex=art.ring_top("#7a4a78", "#d088a0", "#f8d0c0", seed=2), tile=1)
M("ring_b", tex=art.ring_top("#7a5238", "#d8a468", "#fbe8bc", seed=7), tile=1)
M("ring_side", tint=(0.86, 0.62, 0.36))
M("rock", tex=art.rock(), tile=430)
M("cheese", tex="brass", tile=420, tint=(1.0, 0.93, 0.62))
M("rose_red", tint=(0.95, 0.12, 0.22))
M("leaf", tint=(0.25, 0.62, 0.28))
M("paint_red", tint=(0.88, 0.16, 0.16))
M("violet", tex=art.moondust(), tile=520, tint=(0.80, 0.62, 1.0))
# light
for k, q in enumerate(art.quarters(art.sun_face())):
    M(f"face_{k}", tex=q, fit=True, clamp=True, shade=False, fog=False)
M("sun", tex=art.sun_gold(), tile=1100, shade=False, fog=False)
M("ray", tex="sun", tile=420, shade=False, fog=False, surface=NOT_SLIPPERY)
M("crown", tex="sun", tile=420, shade=False, fog=False, surface=EIGHT)
M("halo", tex=art.halo(), fit=True, layer="transparent", alpha=0.8, shade=False, fog=False, collide=False)
M("molten", tex=art.molten(), tile=300, shade=False, fog=False, scroll=(0.05, 0.12))
M("bulb", tint=(1.0, 0.92, 0.62), shade=False)
M("glow", tex=art.lamp(), fit=True, layer="transparent", alpha=0.75, shade=False, collide=False, two_sided=True)
for k, q in enumerate(art.quarters(art.chart())):
    M(f"chart_{k}", tex=q, fit=True, clamp=True, surface=NOT_SLIPPERY)
# water
M("pond", tex=tg.water(32, 32, "#1a78b0", "#b8f4ff", 3), tile=420, layer="transparent", alpha=0.72, scroll=(0.04, 0.03), collide=False)
M("stream", tex=tg.water(32, 32, "#58b8e0", "#f4ffff", 5), tile=(170, 300), layer="transparent", alpha=0.8, scroll=(0, -0.7), collide=False, two_sided=True)
M("mist", tex="stream", tile=(170, 300), layer="transparent", alpha=0.35, scroll=(0, -0.9), collide=False, two_sided=True)

# variants of the ones above
M("mould_units", tex="mould", tile=(180, 180))
M("ring_flat", tex="gas", tile=600)
M("ice_rock", tex=art.ice_side(), tile=(420, 420))
M("moss_tiny", tex="moss", tile=360, tint=(0.95, 0.9, 1.1), surface="SURFACE_NOISE_DEFAULT")
M("ivory_step", tex="ivory", tile=(460, 460), surface=NOT_SLIPPERY)
M("cypress", tex=tg.leaves(32, 32, "#1c5a3c", "#2c8450", "#4cac60", n=70, seed=3), tile=160)
M("panel_units", tex="panel", tile=(330, 110))
M("spoke", tex="arm", tile=(260, 260), surface=NOT_SLIPPERY)
M("chute", tex="lake", tile=330, surface="SURFACE_VERY_SLIPPERY")
M("crater_flat", tint=(0.42, 0.42, 0.52))
M("carpet_plain", tint=(0.72, 0.10, 0.20))
M("flag", tex=art.star_mask(32, 32, 0.5, 0.5, 0.4, 0.42, 5)[..., None] * (tg.rgb("#ffe070") - tg.rgb("#c02840")) + tg.rgb("#c02840"), fit=True, collide=False)

# -- light and air -----------------------------------------------------------------------------------------------
L.sun((0.25, 1.0, 0.45), color=(0.24, 0.25, 0.36), ambient=(0.58, 0.58, 0.80), ground=(0.36, 0.28, 0.48), ao=0.55, ao_dist=700, shadow=0.35)
L.fog((0.10, 0.075, 0.26), 988, 1000)
L.skybox("sky", art.sky())

a = L.area(1)
a.light(0, SUN_Y, 0, (1.0, 0.74, 0.42), 12500, 0.85)             # the brass sun lights everything
for i in range(6):                                             # moonlight on the sides that face the camera
    x, y, z = P(30 + 60 * i, 12500, 3600)
    a.light(x, y, z, (0.32, 0.36, 0.60), 15500, 0.9, shadow=False)


def solid(name, look, hull, **kw):
    """Look and collision apart: hull is simpler and keeps the surface types of its materials."""
    a.add(name, look, col=False, **kw)
    a.add(name + "_hull", hull, vis=False)


def barrier(path, height):
    """The balustrade's picture, one layer seen from both sides."""
    f = fence(path, height, "rail").faces
    return Mesh(f[:len(f) // 2])


def hole(deg, half):
    return (deg - half, deg + half)


def rails(name, r, y, openings, side_in=True, step=5, height=135):
    """Balustrade round the axis with openings (angle ranges); Mario walks inside (side_in) or outside of it."""
    look, wall = Mesh(), Mesh()
    closed = lambda d: not any(lo <= (d - lo) % 360 + lo <= hi for lo, hi in openings)
    runs, cur = [], []
    first = next(d for d in range(0, 360, step) if not closed(d + step / 2)) if openings else 0
    for d in range(first, first + 361, step):
        if d < first + 360 and closed(d + step / 2):
            cur = cur or [d]
            cur.append(d + step)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    for run in runs:
        path = [P(d, r, y) for d in run]
        look += barrier(path, height)
        wall += inward(path, height, toward=lambda p, q, s=(0 if side_in else 3): ((p[0]) * s, p[2] * s))
        if len(run) < 360 // step:
            for e in (path[0], path[-1]):
                look += post(*e, height + 10, "brass", ball_mat="bulb")
    a.add(name, look, col=False, ao=False)
    a.collision(name + "_wall", wall, "SURFACE_NO_CAM_COLLISION")


def side_rails(name, path, half, height=135, ends=True):
    """Balustrades on both sides of a walkway."""
    look, wall = Mesh(), Mesh()
    mid = path[len(path) // 2]
    for s in (-1, 1):
        edge_ = offset_path(path, s * half)
        look += barrier(edge_, height)
        c = lambda p, q, s=s: tuple((offset_path([p, q], -s * 100)[0][0], offset_path([p, q], -s * 100)[0][2]))
        wall += inward(edge_, height, toward=c)
        if ends:
            for e in (edge_[0], edge_[-1]):
                look += post(*e, height + 10, "brass", ball_mat="bulb")
    a.add(name + "_rails", look, col=False, ao=False)
    a.collision(name + "_rail_walls", wall, "SURFACE_NO_CAM_COLLISION")


def walkway(name, path, mat="arm", width=380, thick=70, rail=True, truss=True, ends=True):
    deck = road(path, width, {"top": mat, "side": "brass", "bottom": "brass_dark"}, thick=thick)
    a.add(name, deck)
    if truss:
        low = Mesh()
        for s in (-1, 1):
            q = [(x, y - thick - 140, z) for x, y, z in offset_path(path, s * (width / 2 - 45))]
            f = fence(q, 145, "truss")
            low += Mesh(f.faces[:len(f.faces) // 2])
        low += tube([(x, y - thick - 140, z) for x, y, z in path], 34, 5, "brass", caps=False)
        a.add(name + "_truss", low, col=False)
    if rail:
        side_rails(name, path, width / 2 - 14, ends=ends)


def lamp(x, y, z, h=360, light=950):
    solid("lamp", spin([(50, y), (15, y + 64), (12, y + h - 24), (32, y + h - 6)], 6, "brass").move(x, 0, z),
          spin([(42, y), (42, y + h), (0, y + h + 30)], 4, "brass").move(x, 0, z), max_edge=2000)
    a.add("lamp_bulb", ball(x, y + h + 40, z, 52, "bulb", 7), col=False, ao=False)
    a.add("lamp_glow", (picture(0, 0, 0, 420, 420, "glow") + picture(0, 0, 0, 420, 420, "glow", yaw=90)).move(x, y + h + 46, z), col=False, ao=False)
    a.light(x, y + h + 30, z, (1.0, 0.70, 0.34), light, 0.75)


# == the middle: dial, gear, hub, sun ==========================================================================
def dial():
    a.add("dial", spin([(DIAL_R1, 0), (DIAL_R1 - 80, 0), (DIAL_R0 + 90, 0), (DIAL_R0, 0)], 36,
                       [("plate", 4, 0, 0.6), ("dial", 1, 0, 1), ("plate", 3, 0, 0.6)], start=5))
    a.add("dial_floor", spin([(DIAL_R0, 0), (1750, 0), (1150, 0), (420, 0)], 36, "walnut", start=5, smooth=False))
    solid("dial_side", spin([(3040, -210), (3150, -150), (3150, 0)], 36, ["brass", ("panel", 1, 0, 1)], start=5), spin([(3150, -150), (3150, 0)], 36, "brass", start=5))
    solid("dial_under", spin([(0, -2350), (90, -2250), (150, -2080), (120, -1960), (330, -1820), (520, -1500), (520, -1340), (400, -1260),
                              (470, -1050), (900, -780), (1700, -480), (2600, -290), (3040, -210)], 18,
                             ["brass", "brass", "brass", "brass", "brass", "plate", "brass", "enamel", "enamel", "enamel", "enamel", "brass"], start=5), spin([(420, -1300), (470, -700)], 8, "brass"), max_edge=1500)
    for h in range(12):                                         # VI is where Mario comes from
        x, _, z = P(180 - 30 * h, 2750)
        q = quad((-235, 1, 235), (235, 1, 235), (235, 1, -235), (-235, 1, -235), f"hour_{h}")
        for f in q.faces:
            f.uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        a.add(f"hour_{h}", q.rot_y(180 - 30 * h).move(x, 0, z), col=False, ao=False)
    rails("dial_rail", DIAL_R1 - 16, 0, [hole(0, 7.5), hole(60, 5), hole(120, 15), hole(155, 5), hole(180, 5), hole(165, 5), hole(205, 5),
                                         hole(300, 5), hole(330, 5)])
    for d in (22.5, 105, 142.5, 217.5, 255, 345):
        lamp(*P(d, DIAL_R1 - 110))


def column():
    prof = [(520, 0), (520, 60), (430, 110), (400, 200), (400, 640), (440, 700), (560, 740), (560, 800)]
    solid("column", spin(prof, 16, ["plate", "brass", "brass", "enamel", "brass", "brass", "plate"], start=11.25),
          spin([(520, 0), (520, 60), (405, 160), (405, 700)], 10, "brass"))
    clocks = Mesh()
    for d in (0, 90, 180, 270):
        clocks += picture(0, 420, 412, 330, 330, "clock").rot_y(d)
    a.add("column_clocks", clocks, col=False)
    # the neck between the hub and the sun
    a.add("neck", spin([(330, HUB_Y), (330, HUB_Y + 50), (230, HUB_Y + 90), (200, 1150), (300, 1260)], 10, ["plate", "brass", "brass", "brass"]), ao=False)


def hub():
    n = 24
    y = HUB_Y
    a.add("hub", spin([(HUB_R, y), (HUB_R - 90, y), (720, y), (420, y), (300, y)], n,
                      [("plate", 3, 0, 0.6), ("dial", 1, 0, 1), "walnut", "brass"], start=7.5))
    solid("hub_side", spin([(560, y - 150), (1100, y - 150), (1420, y - 130), (1500, y - 100), (1500, y)], n,
                           ["enamel", "enamel", "brass", ("mould", 3, 0, 1)], start=7.5), spin([(1300, y - 135), (1500, y - 100), (1500, y)], n, "brass", start=7.5))
    ribs = Mesh()
    for i in range(6):                                          # consoles under the hub
        p = prism([(480, 0), (480, -430), (560, -430), (760, -250), (1240, -40), (1240, 0)], -40, 40, "brass", bottom=True)
        ribs += p.rot_x(90).warp(lambda q: (q[0], -q[1], q[2])).flip().move(0, y - 148, 0).rot_y(30 + 60 * i)
    a.add("hub_ribs", ribs, col=False)


def sun():
    s = sphere(0, SUN_Y, 0, SUN_R, 24, 10, "sun")
    out = Mesh()
    for f in s.faces:
        c = [sum(p[i] for p in f.pts) / len(f.pts) for i in range(3)]
        if c[1] > SUN_Y + SUN_R * math.sin(math.radians(73)):
            continue                                            # the crown covers it
        g = f.copy()
        if c[2] > 0:
            right, low = c[0] > 0, c[1] < SUN_Y
            g.mat = f"face_{int(right) + 2 * int(low)}"
            g.uv = [((p[0] / SUN_R) + (0 if right else 1), (p[1] - SUN_Y) / SUN_R + (1 if low else 0)) for p in f.pts]
            g.uv = [(min(1, max(0, u)), min(1, max(0, v))) for u, v in g.uv]
        else:
            g.uv = None
            g.col = [(1.0, 0.70 - 0.12 * abs(p[1] - SUN_Y) / SUN_R, 0.36) for p in f.pts]
        out.faces.append(g)
    solid("sun", out, sphere(0, SUN_Y, 0, SUN_R - 4, 14, 7, "sun").remove(lambda n, c: c[1] > SUN_Y + SUN_R * 0.88), ao=False, max_edge=3000)
    rays, treads = Mesh(), Mesh()
    top, side, under = (1.0, 1.0, 0.92), (0.98, 0.66, 0.30), (0.72, 0.36, 0.16)
    for i, (d, y) in enumerate(RAYS):
        plan_ = [(-130, 700), (-250, 960), (-215, 1310), (0, 1550), (215, 1310), (250, 960), (130, 700)]
        r = prism([(x, z) for x, z in plan_], y - 80, y, {"top": "ray", "side": "ray", "bottom": "ray"})
        r = r.paint(col=side, where=lambda n, c: abs(n[1]) < 0.5).paint(col=under, where=lambda n, c: n[1] < -0.5).paint(col=top, where=lambda n, c: n[1] > 0.5)
        treads += prism(plan_, y - 80, y, "ray", bottom=False).rot_y(d)
        inner = 0 if abs(y - SUN_Y) >= SUN_R else math.sqrt(SUN_R ** 2 - (y - 40 - SUN_Y) ** 2) if abs(y - 40 - SUN_Y) < SUN_R else 0
        if inner < 690:
            r += tube([(0, y - 42, max(150, inner - 60)), (0, y - 42, 730)], 44, 5, "brass", caps=False)
        rays += r.rot_y(d)
    solid("sun_rays", rays, treads, ao=False, max_edge=3000)
    c = CROWN_Y
    crown = spin([(470, c - 160), (700, c - 70), (700, c), (CROWN_HOLE, c), (CROWN_HOLE, c - 280)], 20, ["crown"] * 4, smooth=False)
    crown = crown.paint(col=side, where=lambda n, q: abs(n[1]) < 0.7).paint(col=under, where=lambda n, q: n[1] < -0.7)
    solid("crown", crown, spin([(700, c - 70), (700, c), (CROWN_HOLE, c), (CROWN_HOLE, c - 280)], 20, "crown", smooth=False), ao=False, max_edge=3000)
    a.add("crown_glow", disc(0, c - 280, 0, CROWN_HOLE, 20, "molten"), ao=False)
    spikes, thorns = Mesh(), Mesh()
    for i in range(10):
        tall = i % 2 == 0
        q = cone(0, 0, 0, 60, 330 if tall else 200, 4, "ray", smooth=False, bottom=False).paint(col=(1.0, 0.86, 0.5))
        spikes += (q + ball(0, (330 if tall else 200) + 14, 0, 28, "bulb", 5)).rot_x(14).move(0, c - 10, 655).rot_y(18 + 36 * i)
        thorns += q.rot_x(14).move(0, c - 10, 655).rot_y(18 + 36 * i)
    a.add("crown_spikes", spikes, col=False, ao=False)
    a.collision("crown_thorns", thorns, "SURFACE_NO_CAM_COLLISION")
    arches = Mesh()
    for d in (45, 135):
        path = [(math.cos(math.pi * i / 12) * 640, c - 30 + math.sin(math.pi * i / 12) ** 0.8 * (MAST_Y - c + 10), 0) for i in range(13)]
        arches += tube(path, 22, 4, "brass", caps=False).rot_y(d)
    a.add("crown_arches", arches + sphere(0, MAST_Y, 0, 120, 8, 5, "enamel") + torus(0, MAST_Y, 0, 118, 18, 10, 3, "brass"), col=False, ao=False)
    hoops = torus(0, 0, 0, 2650, 38, 36, 3, "brass").rot_x(22).rot_y(8) + torus(0, 0, 0, 2790, 30, 36, 3, "brass").rot_x(-17).rot_y(-24)
    a.add("hoops", hoops.move(0, SUN_Y, 0), col=False, ao=False)


# == the great wheel ============================================================================================
def wheel():
    n, y = WHEEL_N, WHEEL_Y
    a.add("wheel", spin([(WHEEL_R1, y), (WHEEL_R0 + 90, y), (WHEEL_R0 + 90, y + 50), (WHEEL_R0, y + 50)], n,
                        [("gear", 1, 0, 1), ("mould", 3, 0, 1), ("plate", 3, 0, 0.4)], start=-4.5), max_edge=1200)
    solid("wheel_side", spin([(WHEEL_R0, y + 50), (WHEEL_R0, y - 200), (WHEEL_R0 + 120, y - 260), (WHEEL_R1 - 100, y - 260), (WHEEL_R1, y - 180), (WHEEL_R1, y)], n,
                             [("panel", 1, 1, 0), "brass_dark", "brass_dark", "brass_dark", ("mould", 4, 0, 1)], start=-4.5),
          spin([(WHEEL_R0, y + 50), (WHEEL_R0, y - 200)], n, "brass", start=-4.5), max_edge=1200)
    teeth, tops = Mesh(), Mesh()
    for i in range(n):
        r0, r1, w0, w1 = WHEEL_R1 - 6, WHEEL_TEETH, 235, 165
        t = prism([(-w0, r0), (-w1, r1), (w1, r1), (w0, r0)], y - 180, y, {"top": "plate", "side": "mould_units", "bottom": "brass_dark"})
        teeth += t.remove(lambda n, c: n[2] < -0.5).rot_y(i * 9)
        tops += t.remove(lambda n, c: n[1] < -0.5 or n[2] < -0.5).rot_y(i * 9)
    solid("wheel_teeth", teeth, tops, max_edge=1200)
    for name, q in PLANETS.items():
        planet_gear(name, q, GEARS[name])
    for d in range(0, 360, 60):                                 # catwalks to the middle
        path = [P(d, 510 + (WHEEL_R0 + 10 - 510) * i / 3, y) for i in range(4)]
        a.add(f"spoke_{d}", road(path, 260, {"top": "spoke", "side": "brass", "bottom": "brass_dark"}, thick=60))
        a.add(f"spoke_{d}_tube", tube([(p[0], y - 100, p[2]) for p in path], 48, 4, "brass_dark", caps=False), col=False)
    a.add("spoke_ring", spin([(400, y - 60), (820, y - 60), (820, y), (400, y)], 16, ["brass_dark", ("mould", 1, 0, 1), ("dial", 1, 0, 1)]))


NET = [(3120, -985), (3420, -1070), (4000, -1084), (WHEEL_R0 + 40, WHEEL_Y + 52)]


def net():
    """Circus net between the dial and the wheel: under the arms without rails and under the mobile."""
    n = 36
    a.add("net", spin(NET[::-1], n, "net", start=5), max_edge=1200, ao=False)
    ropes = Mesh()
    for i in range(18):
        ropes += tube([(3105, -200, 0), (3120, -960, 0)], 11, 4, "cream", caps=False).rot_y(20 * i + 5)
    # and one round the outside, for those who fall off the planets, the little moons and the rings
    m = 40
    a.add("outer_net", spin([(WHEEL_R1 - 20, WHEEL_Y - 30), (6200, WHEEL_Y - 46), (OUTER_NET_R, WHEEL_Y + 40)][::-1], m, "net", start=-4.5), max_edge=1200, ao=False)
    outer = torus(0, WHEEL_Y + 40, 0, OUTER_NET_R, 24, m, 4, "brass").rot_y(-4.5)
    for i in range(20):
        outer += tube([(0, WHEEL_Y - 150, WHEEL_R1 - 60), (0, WHEEL_Y + 40, OUTER_NET_R)], 15, 4, "brass_dark", caps=False).rot_y(18 * i)
    a.add("outer_net_hoop", outer, col=False, max_edge=3000)
    a.add("net_ropes", ropes + torus(0, NET[0][1], 0, NET[0][0], 16, n, 4, "cream").rot_y(5), col=False, max_edge=3000)


def planet_gear(name, q, r):
    """Gear lying on the wheel under a planet; a low edge that Mario just walks over."""
    x, _, z = centre(q)
    y, n = WHEEL_Y + 56, 20 if r < 1300 else 28
    top = spin([(r, y), (380, y)], n, [("gear", 1, 0.02, 0.98)], start=-180 / n)
    side = spin([(r, y - 200), (r, y)], n, [("mould", 2, 0, 1)], start=-180 / n)
    teeth, tt = Mesh(), Mesh()
    w = math.pi * r / n * 0.52
    for i in range(n):
        t = prism([(-w, r * math.cos(math.pi / n) - 8), (-w * 0.66, r + 115), (w * 0.66, r + 115), (w, r * math.cos(math.pi / n) - 8)], y - 170, y,
                  {"top": "plate", "side": "mould_units", "bottom": "brass_dark"}, bottom=False)
        teeth += t.remove(lambda nn, c: nn[2] < -0.5).rot_y(360 / n * i)
        tt += t.remove(lambda nn, c: nn[1] < 0.5).rot_y(360 / n * i)
    solid(name + "_gear", (top + side + teeth).rot_y(q["a"]).move(x, 0, z), (top + tt).rot_y(q["a"]).move(x, 0, z), max_edge=1200)


def stand(name, x, z, look, top, r=120, foot=420):
    """A post on the wheel: detailed to look at, a plain cylinder to run into."""
    y = WHEEL_Y
    hull = spin([(foot, 60), (foot * 0.62, 125), (r, 260), (r, top - y)], 8, "brass").move(0, y, 0)
    solid(name, look.move(x, y, z), hull.move(x, 0, z), max_edge=1200)


def ramps():
    for k, (a0, r0, a1, r1) in enumerate(RAMPS):
        n = 18
        path = [P(lerp(a0, a1, i / n), lerp(r0, r1, i / n), lerp(WHEEL_Y + 4, 2, i / n)) for i in range(n + 1)]
        walkway(f"ramp_{'EW'[k]}", path, "ramp", 480, 80, truss=False)
        foot = Mesh()                                           # closed below the first stretch, where nobody could stand
        for s in (-1, 1):
            e = offset_path(path[:6], s * 232)
            for p, q in zip(e, e[1:]):
                f = [(p[0], WHEEL_Y, p[2]), (q[0], WHEEL_Y, q[2]), (q[0], q[1] - 70, q[2]), (p[0], p[1] - 70, p[2])]
                out = offset_path([p, q], s * 50)[0]
                n = polygon_normal(f)
                foot.face(*(f if n[0] * (out[0] - p[0]) + n[2] * (out[2] - p[2]) > 0 else f[::-1]), mat="panel_units", smooth=True)
        u, v = offset_path(path[:6], -232)[-1], offset_path(path[:6], 232)[-1]
        f = [(u[0], WHEEL_Y, u[2]), (v[0], WHEEL_Y, v[2]), (v[0], v[1] - 70, v[2]), (u[0], u[1] - 70, u[2])]
        n = polygon_normal(f)
        ahead = (path[6][0] - path[5][0], path[6][2] - path[5][2])
        foot.face(*(f if n[0] * ahead[0] + n[2] * ahead[1] > 0 else f[::-1]), mat="panel_units")
        a.add(f"ramp_{'EW'[k]}_foot", foot)
        low = tube([(x, y - 130, z) for x, y, z in path[5:]], 44, 5, "brass_dark", caps=False)
        a.add(f"ramp_{'EW'[k]}_beam", low, col=False)


def pole(q, side, top):
    """Climbing pole from the wheel up beside a planet."""
    p = on(q, side * (q["R"] + 150), 0, WHEEL_Y)
    h = top - WHEEL_Y
    prof = [(110, 0), (90, 40), (34, 70), (34, h - 30), (60, h - 20), (60, h), (0, h + 6)]
    a.add("pole", spin(prof, 6, ["plate", "brass", "brass", "brass", "brass", "brass"]).move(p[0], WHEEL_Y, p[2]), col=False, max_edge=4000)
    a.collision("pole_foot", spin([(100, 0), (60, 40), (0, 40)], 6, None).move(p[0], WHEEL_Y, p[2]))
    a.obj("MODEL_NONE", "bhvPoleGrabbing", (p[0], WHEEL_Y + 40, p[2]), param=f"{int((h - 40) / 10)} << 16", note="pole")
    return p


# == planets ====================================================================================================
def globe(name, q, under, ry, n, bottom_r=190, ureps=0.25):
    """Lower half of a planet with a brass equator, and the post it stands on."""
    R, y, prof = q["R"], q["y"], []
    rb = R - 60
    for i in range(1, 7):
        t = math.radians(-90 + 15 * i)
        prof.append((rb * math.cos(t), y - 70 + ry * math.sin(t)))
    prof[0] = (max(bottom_r, prof[0][0]), prof[0][1])
    ms = [(under, ureps, i / 5, (i + 1) / 5) for i in range(5)]
    x, _, z = centre(q)
    rim = [(rb, y - 70), (R, y - 70), (R, y), (R - 40, y)]
    solid(f"{name}_globe", (spin(prof, n, ms) + spin(rim, n, ["brass", ("mould", 2, 0, 1), "brass"])).rot_y(q["a"]).move(x, 0, z),
          spin(rim[1:], n, "brass").rot_y(q["a"]).move(x, 0, z))
    base, top = WHEEL_Y, prof[0][1]
    h = top - base
    p = [(420, 56), (400, 100), (250, 140), (150, 200), (120, h - 120), (bottom_r + 40, h - 30), (bottom_r + 40, h + 30)]
    stand(f"{name}_post", x, z, spin(p, 12, ["plate", "brass", "brass", "enamel", "brass", "brass"]), top)


MUSHROOM_TOPS = {}


def moss():
    q, x, z = MOSS, *(centre(MOSS)[i] for i in (0, 2))
    y0 = q["y"]
    prof = [(0, 40), (150, 60), (270, 190), (335, 300), (450, 330), (560, 318), (740, 232), (920, y0), (1020, y0)]
    chan = {335: 255, 450: 254, 560: 244, 740: 176, 920: y0 - 8}
    radii = [r for r, _ in prof]

    def h(px, pz):
        r = math.hypot(px, pz)
        k = min(range(len(radii)), key=lambda i: abs(radii[i] - r))
        if abs(px) < 1 and pz > 0 and radii[k] in chan:
            return chan[radii[k]]
        bump = 26 * math.sin(3 * math.atan2(px, pz)) if radii[k] in (560, 740) else 0
        return prof[k][1] + bump
    a.add("moss_ground", at(polar(radii, 24, h, "moss"), q["a"], q["r"]))
    globe("moss", q, "moss_under", 800, 24)
    a.water(x - 300, z - 300, x + 300, z + 300, 276)
    a.add("moss_pond", at(disc(0, 276, 0, 338, 24, "pond"), q["a"], q["r"]), col=False, ao=False)
    fall = [(0, 276, 300), (0, 270, 450), (0, 262, 560), (0, 200, 740), (0, 160, 920), (0, 157, 1050), (0, 110, 1100), (0, -150, 1128), (0, -480, 1140)]
    a.add("moss_stream", at(strip(fall, [120, 130, 130, 150, 170, 180, 180, 190, 200], "stream"), q["a"], q["r"]), col=False, ao=False)
    a.add("moss_mist", at(strip([(0, -480, 1140), (0, -900, 1150), (0, -1330, 1155)], [200, 230, 280], "mist"), q["a"], q["r"]), col=False, ao=False)
    caps, hull = Mesh(), Mesh()
    for mx, mz, mh, r in ((-720, -190, 310, 190), (-560, -520, 440, 180), (-250, -700, 640, 200), (720, -120, 300, 160)):
        g = h(*(lambda k: (mx * k, mz * k))(1.0)) - 20
        caps += spin([(62, g), (46, g + 60), (40, g + mh - 70)], 8, "cream").move(mx, 0, mz)
        caps += spin([(38, g + mh - 74), (r * 0.8, g + mh - 96), (r, g + mh - 56), (r * 0.72, g + mh - 4), (0, g + mh + 8)], 12,
                     ["cream", "mushroom", "mushroom", "mushroom"]).move(mx, 0, mz)
        MUSHROOM_TOPS[(mx, mz)] = g + mh + 8
        hull += spin([(54, g), (44, g + mh - 80), (r * 0.9, g + mh - 90), (r, g + mh - 56), (r * 0.72, g + mh - 4), (0, g + mh + 8)], 8, "mushroom").move(mx, 0, mz)
    solid("moss_mushrooms", at(caps, q["a"], q["r"]), at(hull, q["a"], q["r"]))
    stones = Mesh()
    for bx, bz, s in ((300, 780, 90), (-150, 880, 60), (-500, 740, 60), (-820, 330, 80)):
        stones += sphere(0, 0, 0, s, 6, 3, "moon_rock", s * 0.8, smooth=False, lo=-30).rot_y(bx).move(bx, h(bx, bz) + 10, bz)
    a.add("moss_stones", at(stones, q["a"], q["r"]))
    for d, r in ((112, 860), (132, 900), (150, 700)):
        p = P(d, r)
        a.obj("MODEL_BOB_BUBBLY_TREE", "bhvTree", on(q, p[0], p[2], h(p[0], p[2]) - 6), note="moss tree")


def band_stack(steps, n, mat, rep=0.25):
    """Terraces like stacked cushions: steps = [(radius, y of the top)], widest first."""
    out, v = Mesh(), 0.0
    for i, (r, y) in enumerate(steps):
        inner = steps[i + 1][0] if i + 1 < len(steps) else 0
        if i:
            y0 = steps[i - 1][1]
            out += spin([(r, y0), (r, y - 40), (r - 34, y)], n, [(mat, rep, v, v + 0.24), (mat, rep, v + 0.24, v + 0.32)])
            v += 0.32
            r -= 34
        out += spin([(r, y), (inner, y)], n, [(mat, rep, v, v + 0.30)], smooth=False)
        v += 0.30
    return out


def ring_piece(r0, r1, d0, d1, mat, thick=60):
    n = max(1, round((d1 - d0) / 11))
    arc = lambda pr, ms: spin(pr, n, ms, start=d0, arc=d1 - d0, smooth=False)
    out = arc([(r0, -thick), (r1, -thick), (r1, 0), (r0, 0), (r0, -thick)], ["ring_side", "ring_side", (mat, 0.5, 0, 1), "ring_side"])
    for d, flip in ((d0, False), (d1, True)):
        a_, b_, c_, e_ = P(d, r0, -thick), P(d, r1, -thick), P(d, r1, 0), P(d, r0, 0)
        out.face(*([a_, b_, c_, e_][::-1] if flip else [a_, b_, c_, e_]), mat="ring_side")
    return out


RING_B_ARCS = [(148, 215), (231, 286), (302, 351), (7, 55), (71, 132)]
RING_A_ARCS = [(0, 100), (125, 220), (245, 335)]


def ringed():
    q = RINGED
    x, y, z = centre(q)
    a.add("ringed_top", (spin([(870, y), (560, y)], 24, [("gas", 0.25, 0.02, 0.32)], smooth=False) + band_stack([(560, y), (560, 960), (270, 1220)], 24, "gas").remove(
        lambda n, c: n[1] > 0.9 and abs(c[1] - y) < 1)).rot_y(q["a"]).move(x, 0, z))
    globe("ringed", q, "gas", 720, 24, ureps=0.25)
    rings = Mesh()
    for (r0, r1), arcs, m in ((q["ring_a"], RING_A_ARCS, "ring_a"), (q["ring_b"], RING_B_ARCS, "ring_b")):
        for d0, d1 in arcs:
            rings += ring_piece(r0, r1, d0, d1, m)
    lay = lambda m: at(m.rot_x(-q["tilt"]), q["a"], q["r"], q["ring_y"])
    solid("rings", lay(rings), lay(rings.remove(lambda n, c: n[1] < -0.9)))


def ring_point(phi, r, lift=0):
    """World position on the rings of the ringed planet; phi 180 is the side near the axis."""
    p = Mesh().face(P(phi, r), (0, 0, 0), (1, 1, 1)).rot_x(-RINGED["tilt"])
    w = at(p, RINGED["a"], RINGED["r"], RINGED["ring_y"]).faces[0].pts[0]
    return (w[0], w[1] + lift, w[2])


def on(q, lx, lz, y):
    """Local position on a planet (+z away from the axis) -> world."""
    s, c = math.sin(math.radians(q["a"])), math.cos(math.radians(q["a"]))
    x, _, z = centre(q)
    return (x + lx * c + lz * s, y, z - lx * s + lz * c)


CHUTE = []


def ice():
    q = ICE
    y0 = q["y"]
    prof = [(0, 505), (210, 505), (400, 505), (450, 545), (530, 545), (720, 430), (920, y0), (1020, y0)]
    radii = [r for r, _ in prof]

    def h(px, pz):
        y = prof[min(range(len(radii)), key=lambda i: abs(radii[i] - math.hypot(px, pz)))][1]
        notch = 185 < math.degrees(math.atan2(px, pz)) % 360 < 235      # where the chute leaves the lake
        return 490 if notch and y == 545 else y
    a.add("ice_ground", at(polar(radii, 24, h, lambda x, y, z, n: "lake" if math.hypot(x, z) < 400 else "snow"), q["a"], q["r"]))
    globe("ice", q, "ice_under", 800, 24)
    c = Mesh()
    for d, r, s, t, lean in ((20, 640, 95, 620, 10), (36, 760, 70, 400, 18), (6, 780, 62, 330, 22), (78, 620, 80, 430, 12), (-50, 700, 85, 480, 14), (-66, 800, 60, 290, 20),
                       (-100, 640, 75, 390, 8), (-118, 790, 60, 300, 16), (62, 760, 55, 260, 14)):
        spike = spin([(s * 0.75, -60), (s, t * 0.62), (0, t)], 6, [("crystal", 0.5, 0, 0.6), ("crystal", 0.5, 0.6, 1)], smooth=False)
        c += spike.rot_x(lean).move(0, h(*P(d, r)[::2]) - 10, r).rot_y(d)
    a.add("ice_crystals", at(c, q["a"], q["r"]))
    for d, r in ((26, 940), (-28, 930), (150, 900), (-140, 900)):
        p = P(d, r)
        a.obj("MODEL_CCM_SNOW_TREE", "bhvTree", on(q, p[0], p[2], y0 - 4), note="snow tree")
    # the chute from the lake down to the dial
    s, e = on(q, -245, -462, 502), P(165, 3110, 12)
    pts = [on(q, -170, -320, 507), s, on(q, -410, -750, 452), lerp(on(q, -640, -1080, 390), P(164, 4100, 300), 0.5), P(162.5, 3850, 235), P(163.5, 3480, 110), e]
    path = CHUTE[:] = spline(pts, 3)
    a.add("chute", road(path, 330, {"top": "chute", "side": "ice_rock", "bottom": "ice_rock", "wall": "snow"}, thick=70, walls=70, wall_thick=46))


def crater(x, z, r, y, hgt):
    n = 14 if r > 150 else 9
    out = spin([(r * 1.5, y - 40), (r * 1.06, y + hgt), (r * 0.9, y + hgt), (r * 0.6, y + 8)], n, "moon").move(x, 0, z)
    f = Mesh().face(*[(x + p[0], y + 8, z + p[1]) for p in circle(0, 0, r * 0.6, n, start=0)], mat="crater",
                    uv=[(0.5 + p[0] / r / 1.2, 0.5 + p[1] / r / 1.2) for p in circle(0, 0, r * 0.6, n, start=0)])
    return out + f


CRATERS = [(-330, -250, 300, 1130, 95), (400, 130, 240, 1130, 80), (-170, 470, 170, 1130, 60), (300, -520, 130, 1130, 50), (1050, -420, 120, 1000, 45), (-1010, 480, 130, 1000, 45), (250, 1110, 110, 1000, 40)]


def moon():
    q = MOON
    y0 = q["y"]
    prof = [(0, 1130), (330, 1130), (600, 1130), (790, 1130), (1040, y0), (1220, y0)]
    radii = [r for r, _ in prof]
    h = lambda px, pz: prof[min(range(len(radii)), key=lambda i: abs(radii[i] - math.hypot(px, pz)))][1]
    a.add("moon_ground", at(polar(radii, 28, h, "moon"), q["a"], q["r"]))
    globe("moon", q, "moon_under", 900, 28)
    c = Mesh()
    for t in CRATERS:
        c += crater(*t)
    a.add("moon_craters", at(c, q["a"], q["r"]))
    # a toy rocket
    r = spin([(70, 70), (105, 170), (120, 300), (105, 430), (62, 560), (0, 660)], 10, ["paint_red", "cream", "cream", "paint_red", "paint_red"])
    r += spin([(95, 30), (60, 80), (70, 110)], 10, "brass")
    for i in range(3):
        fin = prism([(60, 90), (230, -10), (235, 60), (110, 300)], -14, 14, "paint_red").rot_x(90).warp(lambda p: (p[0], -p[1], p[2])).flip()
        r += fin.rot_y(120 * i + 30)
    r += picture(0, 360, 123, 100, 100, "socket")
    a.add("rocket", at(r.move(650, 1106, -580), q["a"], q["r"]))
    # a flag with a star, planted in the middle
    f = spin([(26, 1130), (14, 1160), (12, 1600), (22, 1612), (0, 1630)], 6, "brass")
    f += Mesh().face((10, 1590, 0), (10, 1420, 0), (240, 1470, 30), (240, 1575, 30), mat="flag", uv=[(0, 1), (0, 0), (1, 0), (1, 1)]).two_sided()
    a.add("moon_flag", at(f.move(60, 0, 60), q["a"], q["r"]), col=False)
    a.obj("MODEL_NONE", "bhvPoleGrabbing", on(q, 60, 60, 1130), param="46 << 16", note="flag pole")


MESAS = [(-430, 180, 215, 640), (-120, 520, 235, 830), (380, 420, 250, 1030)]


def cactus(x, y, z, h, yaw=0):
    c = spin([(40, 0), (46, h * 0.5), (40, h - 30), (0, h)], 7, "cactus")
    for s, k in ((1, 0.42), (-1, 0.58)):
        c += tube([(s * 30, h * k, 0), (s * 105, h * k + 8, 0), (s * 118, h * k + 40, 0), (s * 118, h * k + 120, 0)], 25, 4, "cactus")
    return c.rot_y(yaw).move(x, y, z)


def desert():
    q = DESERT
    y0 = q["y"]
    prof = [(0, 520), (220, 516), (440, 506), (680, 488), (900, y0), (1020, y0)]
    radii = [r for r, _ in prof]

    def h(px, pz):
        k = min(range(len(radii)), key=lambda i: abs(radii[i] - math.hypot(px, pz)))
        return prof[k][1] + (18 * math.sin(4 * math.atan2(px, pz) + radii[k] / 150) if radii[k] in (220, 440, 680) else 0)
    a.add("desert_ground", at(polar(radii, 24, h, "sand"), q["a"], q["r"]))
    globe("desert", q, "sand_under", 800, 24)
    m = Mesh()
    rng = random.Random(4)
    for mx, mz, r, top in MESAS:
        poly = [(mx + r * rng.uniform(0.88, 1.12) * math.sin(TAU * i / 8), mz + r * rng.uniform(0.88, 1.12) * math.cos(TAU * i / 8)) for i in range(8)]
        m += prism(poly, 440, top, {"top": "sand", "side": "strata", "bottom": "strata"}, bottom=False)
        foot = [(mx + (p[0] - mx) * 1.22, mz + (p[1] - mz) * 1.22) for p in poly]
        for i in range(8):                                      # scree at the foot
            j = (i + 1) % 8
            m.face((foot[i][0], 455, foot[i][1]), (foot[j][0], 455, foot[j][1]), (poly[j][0], 560, poly[j][1]), (poly[i][0], 560, poly[i][1]), mat="strata", smooth=True)
    a.add("mesas", at(m, q["a"], q["r"]))
    # natural arch over the way in
    path = [(math.cos(math.pi * i / 10) * 330, 430 + math.sin(math.pi * i / 10) * 470, -640) for i in range(11)]
    arch_ = tube(path[::-1], 78, 7, "strata", caps=False, scales=[1.7, 1.35, 1.1, 1.0, 1.05, 1.15, 1.0, 0.95, 1.1, 1.4, 1.8])
    a.add("desert_arch", at(arch_, q["a"], q["r"]))
    c = cactus(640, 470, -420, 330, 20) + cactus(-760, 455, -160, 260, 70) + cactus(690, 470, 40, 300, -30) + cactus(-520, 455, 700, 230, 10)
    hull = Mesh()
    for cx, cy, cz, ch in ((640, 470, -420, 330), (-760, 455, -160, 260), (690, 470, 40, 300), (-520, 455, 700, 230)):
        hull += spin([(62, 0), (62, ch - 20), (0, ch)], 5, "cactus").move(cx, cy, cz)
    solid("cacti", at(c, q["a"], q["r"]), at(hull, q["a"], q["r"]))


# == small worlds ===============================================================================================
def boulder(R, thick, seed, mat, top=None, squash=0.55):
    """Floating stone with a flat top at y = 0."""
    rng = random.Random(seed)
    n = 10
    rad = [R * rng.uniform(0.94, 1.06) for _ in range(n)]
    ring_ = lambda k, y, j=0.0: [(rad[i] * k * math.sin(TAU * i / n), y + rng.uniform(-j, j), rad[i] * k * math.cos(TAU * i / n)) for i in range(n)]
    layers = [ring_(1.0, 0), ring_(1.08, -thick * 0.28), ring_(0.82, -thick * 0.62, 20), ring_(0.36, -thick * 0.95, 26)]
    out = Mesh().face(*layers[0], mat=top or mat)
    for a_, b_ in zip(layers, layers[1:]):
        for i in range(n):
            j = (i + 1) % n
            out.face(b_[i], b_[j], a_[j], a_[i], mat=mat, smooth=True)
    out.face(*layers[-1][::-1], mat=mat)
    return out


def rocks():
    looks = {"moss-ringed": ("rock", "moss"), "ringed-dock": ("rock", "ring_flat"), "ice-moon": ("ice_rock", "snow"), "moon-mobile": ("moon_rock", "moon")}
    seed = 1
    for name, ts in ROCKS.items():
        if name == "moon-crescent":                             # these float: objects
            continue
        m = Mesh()
        for d, r, y, R in ts:
            seed += 1
            m += boulder(R, R * 1.1, seed, *looks[name]).rot_y(d).move(*P(d, r, y))
        solid("rocks_" + name, m, m.remove(lambda n, c: n[1] < -0.45))


def crescent():
    """A golden moon to stand in, with a sleepy smile."""
    q = CRESCENT
    x, y, z = centre(q)
    outer = [(0 + 430 * math.cos(t), 430 * math.sin(t)) for t in [math.radians(-215 + 250 * i / 14) for i in range(15)]]
    tips = (outer[0], outer[-1])
    inner_c, inner_r = (0, 130), math.hypot(tips[0][0], tips[0][1] - 130)
    t0, t1 = math.atan2(tips[1][1] - 130, tips[1][0]), math.atan2(tips[0][1] - 130, tips[0][0])
    t1 -= TAU if t1 > 0 else 0
    inner = [(inner_r * math.cos(lerp(t0, t1, i / 10)), 130 + inner_r * math.sin(lerp(t0, t1, i / 10))) for i in range(1, 10)]
    poly = outer + inner
    body = Mesh()
    for t in triangulate(poly):
        for zz, rev in ((85, False), (-85, True)):
            pts = [(poly[i][0], poly[i][1], zz) for i in t]
            nrm = polygon_normal(pts)
            if (nrm[2] > 0) == rev:
                pts.reverse()
            body.face(*pts, mat="cheese")
    k = len(poly)
    for i in range(k):
        p0, p1 = poly[i], poly[(i + 1) % k]
        f = Mesh().face((p0[0], p0[1], 85), (p0[0], p0[1], -85), (p1[0], p1[1], -85), (p1[0], p1[1], 85), mat="cheese")
        n = polygon_normal(f.faces[0].pts)
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        out_ = mid if i < 14 or i == k - 1 else (-(mid[0]), 130 - mid[1])
        body += f if n[0] * out_[0] + n[1] * out_[1] > 0 else f.flip()
    # the pad inside the bow is where the star waits
    floor_y = min(p[1] for p in inner)
    pad = boulder(q["R"], 260, 77, "moon_rock", "moon")
    pad = at(pad, q["a"], q["r"], q["y"])
    solid("crescent_pad", pad, pad.remove(lambda n, c: n[1] < -0.45))
    a.add("crescent", at(body.move(0, -floor_y - 6, 0), q["a"], q["r"], q["y"]))
    a.light(x, y + 330, z, (1, 0.85, 0.5), 700, 0.6)


def towers():
    """The comet's dock and the lookout: brass discs on tall posts."""
    for name, q in (("dock", DOCK), ("lookout", LOOKOUT)):
        x, y, z = centre(q)
        R = q["R"]
        h = y - WHEEL_Y
        deck = (spin([(150, y - 160), (R - 40, y - 100), (R, y - 80), (R, y), (R - 60, y), (0, y)], 16,
                         ["brass", "brass", ("mould", 1, 0, 1), ("plate", 1, 0, 0.4), ("dial", 1, 0, 0.001)]).paint(mat="walnut", where=lambda n, c: n[1] > 0.9 and math.hypot(c[0], c[2]) < R - 62).move(x, 0, z))
        solid(name, deck, deck.remove(lambda n, c: n[1] < -0.3))
        stand(name + "_post", x, z, spin([(300, 0), (300, 50), (190, 100), (90, 220), (80, h * 0.44), (110, h * 0.46), (110, h * 0.49), (76, h * 0.51), (70, h - 300), (150, h - 160)], 8,
                                         ["plate", "brass", "brass", "brass", "brass", "plate", "brass", "brass", "brass"]), y - 160, 90, 300)
        lamp(*(lambda p: (x + p[0], y, z + p[2]))(P(q["a"] - 100, R - 60)), h=300, light=700)
    x, y, z = centre(DOCK)
    s = quad((-250, 2, 250), (250, 2, 250), (250, 2, -250), (-250, 2, -250), "rose")
    for f in s.faces:
        f.uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    a.add("dock_rose", s.rot_y(DOCK["a"]).move(x, y, z), col=False, ao=False)


def b612():
    x, y, z = B612["c"]
    R = B612["R"]
    g = sphere(0, -250, 0, R, 14, 7, "moss_tiny", 250)
    top = boulder(R * 0.93, 420, 9, "rock", "moss_tiny")
    solid("b612", top.move(x, y, z), top.move(x, y, z).remove(lambda n, c: n[1] < -0.45))
    p = Mesh()
    for vx, vz, h, r in ((-190, -60, 120, 85), (-120, 150, 80, 60)):  # volcanoes the size of a stool
        p += spin([(r, 0), (r * 0.45, h), (r * 0.3, h), (r * 0.2, h - 24)], 8, "strata").move(vx, 0, vz) + disc(vx, h - 24, vz, r * 0.2, 8, "bulb")
    p += tube([(130, 0, 0), (134, 60, 4), (128, 130, 0)], 7, 5, "leaf")
    for i in range(3):                                          # the rose
        p += sphere(128, 142 + 10 * i, 0, 34 - 7 * i, 7, 3, "rose_red", 24, smooth=False)
    p.face((132, 60, 0), (190, 84, 14), (200, 96, 0), (184, 88, -16), mat="leaf").face((132, 60, 0), (184, 88, -16), (200, 96, 0), (190, 84, 14), mat="leaf")
    solid("b612_garden", p.move(x, y, z), (spin([(85, 0), (36, 110), (0, 110)], 6, "strata").move(-190, 0, -60) + spin([(60, 0), (26, 72), (0, 72)], 6, "strata").move(-120, 0, 150)).move(x, y, z), max_edge=2000)
    a.light(x + 128, y + 260, z + 60, (1, 0.8, 0.6), 500, 0.7)


def far():
    x, y, z = FAR["c"]
    R = FAR["R"]
    prof = [(R * math.cos(math.radians(t)) if t > -88 else 0, -60 + (R * 0.8) * math.sin(math.radians(t))) for t in (-90, -65, -40, -18, 0)]
    g = spin(prof, 18, "violet") + spin([(R, -60), (R, 0)], 18, [("mould", 1, 0, 1)])
    ground = polar([0, 170, 330, R], 18, lambda px, pz: {0: 70, 170: 66, 330: 40}.get(round(math.hypot(px, pz)), 0), "violet")
    hull = ground + spin([(R, -60), (R, 0)], 18, "brass")
    g += ground + tube([(math.cos(TAU * i / 24) * (R + 230), 0, math.sin(TAU * i / 24) * (R + 230)) for i in range(24)], 22, 3, "brass", closed=True, caps=False).rot_x(18).rot_z(9)
    solid("far", g.move(x, y, z), hull.move(x, y, z))
    a.light(x, y + 600, z + 300, (0.9, 0.7, 1.0), 1500, 0.6)


def far_net():
    """Hangs under the violet world; a glowing rose in its middle leads back to the comet's dock."""
    x, y, z = FAR_NET["c"]
    R, n = FAR_NET["R"], 20
    a.add("far_net", spin([(R, 0), (R * 0.62, -70), (240, -98)], n, "net").move(x, y, z), max_edge=1200, ao=False)
    a.add("far_net_middle", spin([(260, -110), (260, -96), (0, -96)], n, ["brass", "enamel"]).move(x, y, z), ao=False)
    s = quad((-210, -94, 210), (210, -94, 210), (210, -94, -210), (-210, -94, -210), "rose")
    s.faces[0].uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    a.add("far_net_rose", s.move(x, y, z), col=False, ao=False)
    ropes = torus(x, y, z, R, 26, n, 4, "brass")
    fx, fy, fz = FAR["c"]
    for i in range(8):
        px, _, pz = P(45 * i, R)
        qx, _, qz = P(45 * i, FAR["R"] - 60)
        ropes += tube([(x + px, y, z + pz), (fx + qx, fy - 70, fz + qz)], 11, 4, "cream", caps=False)
    a.add("far_net_ropes", ropes, col=False, max_edge=3000)
    a.collision("far_net_edge", inward([(x + p[0], y, z + p[2]) for p in (P(18 * i, R - 20) for i in range(20))], 150, closed=True, toward=(x, z)), "SURFACE_NO_CAM_COLLISION")


# == terraces ===================================================================================================
def chart_place():
    q = CHART
    x, y, z = centre(q)
    R = q["R"]
    top = Mesh()
    n = 24
    for r0, r1 in ((0, R / 2), (R / 2, R)):
        s = spin([(r1, 0), (r0, 0)], n, "chart_0", smooth=False)
        for f in s.faces:
            c = [sum(p[i] for p in f.pts) / len(f.pts) for i in range(3)]
            right, low = c[0] > 0, c[2] > 0
            f.mat = f"chart_{int(right) + 2 * int(low)}"
            f.uv = [(p[0] / R + (0 if right else 1), -p[2] / R + (1 if low else 0)) for p in f.pts]
        top += s
    body = spin([(260, -330), (700, -230), (R, -110), (R + 90, -90), (R + 90, 0), (R, 0)], n, ["enamel", "enamel", "brass", ("mould", 1, 0, 1), ("plate", 1, 0, 0.4)])
    solid("chart", at(top + body, q["a"], q["r"], y), at(top + body.remove(lambda n, c: n[1] < -0.1 or c[1] < -100), q["a"], q["r"], y))
    for px, _, pz in PADS:
        s = quad((-135, 2, 135), (135, 2, 135), (135, 2, -135), (-135, 2, -135), "socket")
        for f in s.faces:
            f.uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        a.add("socket", s.rot_y(330).move(x + px, y, z + pz), col=False, ao=False)
    h = y - 300 - WHEEL_Y
    stand("chart_post", x, z, spin([(420, 0), (420, 60), (280, 120), (150, 260), (120, h * 0.5), (170, h * 0.52), (170, h * 0.57), (120, h * 0.59), (120, h - 150), (300, h)], 12,
                                   ["plate", "brass", "brass", "brass", "enamel", "plate", "enamel", "brass", "brass"]), y - 320)
    rim, wall = Mesh(), Mesh()
    b = BALCONY["c"]
    to_b = math.degrees(math.atan2(b[0] - x, b[2] - z))
    gates = [150, to_b % 360]                                   # to the dial and to the balcony
    seg = [i * 7.5 for i in range(48)]
    shut = lambda d: all(abs((d + 3.75 - g + 180) % 360 - 180) > 13 for g in gates)
    first = next(i for i in range(48) if not shut(seg[i]))
    run = []
    for i in range(first, first + 49):
        d = i * 7.5
        if i < first + 48 and shut(d % 360):
            run = run or [P(d, R + 74)]
            run.append(P(d + 7.5, R + 74))
        elif run:
            rim += barrier(run, 135)
            wall += inward(run, 135, toward=(0, 0))
            for e in (run[0], run[-1]):
                rim += post(*e, 145, "brass", ball_mat="bulb")
            run = []
    a.add("chart_rail", rim.move(x, y, z), col=False, ao=False)
    a.collision("chart_rail_wall", wall.move(x, y, z), "SURFACE_NO_CAM_COLLISION")
    walkway("chart_bridge", [P(330, lerp(DIAL_R1 - 20, q["r"] - R - 60, i / 4), lerp(3, y + 3, i / 4)) for i in range(5)])
    # up to the balcony
    ux, uz = (b[0] - x) / math.hypot(b[0] - x, b[2] - z), (b[2] - z) / math.hypot(b[0] - x, b[2] - z)
    l = math.hypot(b[0] - x, b[2] - z)
    p1, p0 = (x + ux * (R + 70), y, z + uz * (R + 70)), (x + ux * (l - BALCONY["R"] + 30), b[1], z + uz * (l - BALCONY["R"] + 30))
    flight("chart_stairs", p0, p1, 380, 14)
    lamp(*(lambda p: (x + p[0], y, z + p[2]))(P(60, R - 60)), h=330)
    lamp(*(lambda p: (x + p[0], y, z + p[2]))(P(255, R - 60)), h=330)


def flight(name, p0, p1, width, n, runner=False):
    a.add(name, stair_flight(p0, p1, width, n, "ivory_step", "ivory_step", "ivory", "carpet" if runner else None), col=False)
    drop = (p0[1] - p1[1]) / n / 2
    path = [(p0[0], p0[1], p0[2]), (p1[0], p1[1], p1[2])]
    a.collision(name + "_ramp", road(path, width, None, thick=110), NOT_SLIPPERY)
    side_rails(name, [lerp(p0, p1, i / 3) for i in range(4)], width / 2 - 16, height=140)


TELESCOPE_TIP = []


def balcony():
    x, y, z = BALCONY["c"]
    R = BALCONY["R"]
    n = 24
    a.add("terrace", spin([(R, y), (R - 70, y), (R - 400, y), (430, y), (0, y)], n, ["ivory_step", "marble", "marble", "marble"], smooth=False).move(x, 0, z))
    for f in a.parts[-1].mesh.faces:
        f.uv = None                                             # checkers run straight, not round
    solid("terrace_side", (spin([(330, y - 600), (420, y - 480), (820, y - 320), (1160, y - 150)], n, ["ivory", "enamel", "enamel"])
                           + spin([(1160, y - 150), (R, y - 110), (R, y)], n, ["brass", ("panel", 1, 0, 1)])).move(x, 0, z), spin([(R, y - 110), (R, y)], n, "ivory").move(x, 0, z))
    h = y - 590 - WHEEL_Y
    stand("terrace_pillar", x, z, spin([(560, 0), (560, 80), (420, 150), (330, 300), (300, h - 200), (380, h - 60), (380, h + 40)], 12,
                                       ["plate", "brass", "brass", "ivory", "brass", "brass"]), y - 600, 315, 560)
    a.add("wheel_bay", spin([(700, WHEEL_Y - 200), (850, WHEEL_Y - 180), (850, WHEEL_Y - 4), (480, WHEEL_Y - 4)], 16, ["brass_dark", ("mould", 2, 0, 1), ("gear", 1, 0, 1)]).move(x, 0, 6330))
    s = quad((-430, 2, 430), (430, 2, 430), (430, 2, -430), (-430, 2, -430), "rose")
    for f in s.faces:
        f.uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    a.add("terrace_rose", s.move(x, y, z + 40), col=False, ao=False)
    s = quad((-110, 2, 110), (110, 2, 110), (110, 2, -110), (-110, 2, -110), "rose")   # stand here to look through the telescope
    s.faces[0].uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    a.add("eyepiece_spot", s.move(-757, y, 6250), col=False, ao=False)
    c = centre(CHART)
    west = math.degrees(math.atan2(c[0] - x, c[2] - z)) % 360
    gates = [(180, 17), (west, 11)]
    rim, wall, run = Mesh(), Mesh(), []
    shut = lambda d: all(abs((d + 3 - g + 180) % 360 - 180) > w for g, w in gates)
    for i in range(30, 91):
        d = i * 6
        if i < 90 and shut(d % 360):
            run = run or [P(d, R - 20)]
            run.append(P(d + 6, R - 20))
        elif run:
            rim += barrier(run, 140)
            wall += inward(run, 140, toward=(0, 0))
            for e in (run[0], run[-1]):
                rim += post(*e, 150, "brass", ball_mat="bulb")
            run = []
    a.add("terrace_rail", rim.move(x, y, z), col=False, ao=False)
    a.collision("terrace_rail_wall", wall.move(x, y, z), "SURFACE_NO_CAM_COLLISION")
    # the grand stairs down to the dial
    top, mid, foot = 4968, 4190, 3135
    flight("stairs_top", (0, y, top), (0, 440, mid), 640, 12, True)
    a.add("landing", box(-400, 330, mid - 300, 400, 440, mid + 4, {"top": "marble", "side": "panel_units", "bottom": "ivory"}))
    side_rails("landing", [(0, 440, mid - 4), (0, 440, mid - 296)], 384, height=140)
    flight("stairs_low", (0, 440, mid - 296), (0, 2, foot), 640, 13, True)
    # telescope: walk up the barrel
    tx, tz = -690, 5690
    a.add("telescope_foot", (cylinder(0, y, 0, 270, 24, 12, "ivory") + cylinder(0, y + 24, 0, 200, 24, 12, "ivory")   # low enough to run over: the chart's stairs end here
                             + spin([(130, y + 48), (124, y + 78), (68, y + 130), (55, y + 330), (90, y + 360), (0, y + 370)], 10, "brass")).move(tx, 0, tz))
    pitch, l0, l1 = 19, -520, 1000
    barrel = Mesh()
    seg = [(l0, 100), (l0 + 90, 100), (l0 + 90, 118), (-120, 118), (-120, 140), (420, 140), (420, 165), (l1 - 90, 165), (l1 - 90, 190), (l1, 190)]
    mats = ["brass", "brass", "enamel", "brass", "enamel", "brass", "enamel", "brass", "brass"]
    b8 = spin([(r, t) for t, r in seg], 8, mats, start=22.5, smooth=False)
    b8 += disc(0, l1 - 26, 0, 190, 8, "bulb").rot_y(22.5) + Mesh().face(*[(px, l0, pz) for px, pz in reversed(circle(0, 0, 100, 8, start=math.radians(22.5)))], mat="brass")
    barrel = b8.rot_x(-90 + pitch).move(tx, y + 420, tz)          # points at the sun
    barrel = barrel.rot_y(math.degrees(math.atan2(-tx, -tz)) - 180, tx, tz)
    a.add("telescope", barrel, surface=NOT_SLIPPERY)
    a.add("stool", bevel_box(-925, y, 6095, 190, 70, 190, 18, {"top": "carpet_plain", "side": "walnut", "bottom": "walnut"}, yaw=7)
          + bevel_box(-915, y + 70, 6085, 130, 70, 130, 16, {"top": "carpet_plain", "side": "walnut", "bottom": "walnut"}, yaw=7))
    s, c, d = math.sin(math.radians(pitch)), math.cos(math.radians(pitch)), math.atan2(-tx, -tz)
    TELESCOPE_TIP[:] = [tx + math.sin(d) * (l1 - 150) * c, y + 420 + (l1 - 150) * s + 178, tz + math.cos(d) * (l1 - 150) * c]
    # the pavilion with the copper dome
    px, pz, r = 760, 5620, 330
    pav = spin([(r + 40, y), (r + 40, y + 40), (r, y + 60), (r, y + 380), (r + 46, y + 400), (r + 46, y + 440), (r + 10, y + 450)], 16,
               ["ivory", "ivory", "ivory", "brass", ("mould", 1, 0, 1), "brass"], start=11.25)
    dome_ = Mesh()
    for i in range(5):
        t0, t1 = math.radians(18 * i), math.radians(18 * (i + 1))
        dome_ += spin([((r + 10) * math.cos(t0), y + 450 + 320 * math.sin(t0)), ((r + 10) * math.cos(t1) if i < 4 else 0, y + 450 + 320 * math.sin(t1))], 16,
                      [("copper", 0.5, i / 5, (i + 1) / 5)], start=11.25)
    pav += dome_ + spin([(34, y + 760), (20, y + 800), (14, y + 860), (0, y + 940)], 6, "brass") + ball(0, y + 850, 0, 34, "bulb")
    for d in (-60, 0, 60, 120, 180, 240):
        if d == 240:
            continue
        pav += picture(0, y + 215, r * math.cos(math.radians(11.25)) + 5, 118, 236, "window").rot_y(d + 22.5)
    solid("pavilion", pav.move(px, 0, pz), spin([(r + 40, y), (r + 40, y + 40), (r + 6, y + 60), (r + 6, y + 395), (r + 46, y + 400), (r + 46, y + 440), (r * 0.7, y + 670), (0, y + 770)], 12, "ivory", start=15).move(px, 0, pz))
    a.light(px - 420, y + 260, pz + 420, (1, 0.72, 0.36), 900, 0.6)
    for sx in (-430, 430):                                      # cypresses and lamps at the head of the stairs
        lamp(sx, y, 5110)
    for sx, sz in ((-1020, 6620), (1020, 6620), (-560, 7170), (560, 7170)):
        c = spin([(70, y), (95, y + 110), (78, y + 116)], 8, "brass") + disc(0, y + 104, 0, 90, 8, "walnut")
        c += spin([(18, y + 100), (18, y + 160), (92, y + 175), (104, y + 260), (72, y + 400), (0, y + 560)], 7, ["walnut", "cypress", "cypress", "cypress", "cypress"])
        solid("cypress", c.move(x + sx, 0, sz), spin([(98, y), (98, y + 116), (0, y + 330)], 6, "ivory").move(x + sx, 0, sz))


# == everything =================================================================================================

dial(); column(); hub(); sun(); wheel(); net(); ramps()
moss(); ringed(); ice(); moon(); desert()
rocks(); crescent(); towers(); b612(); far(); far_net()
chart_place(); balcony()

seg = lambda d, r0, y0, r1, y1, n: [P(d, lerp(r0, r1, i / n), lerp(y0, y1, i / n)) for i in range(n + 1)]
walkway("arm_moss", seg(60, DIAL_R1 - 20, 3, 5300 - 1000, 153, 4))
walkway("arm_ice", seg(180, DIAL_R1 - 20, 3, 5300 - 1000, 303, 4))
walkway("arm_desert", seg(300, DIAL_R1 - 20, 3, 5300 - 1000, 453, 4))
walkway("arm_ringed", seg(120, HUB_R - 60, 803, 5450 - 850, 703, 8), rail=False)
walkway("arm_moon", seg(240, HUB_R - 60, 803, 5300 - 1200, 1003, 8), rail=False)
POLES = [pole(MOSS, 1, 290), pole(ICE, -1, 440), pole(DESERT, 1, 590)]

a.collision("death", Mesh().face((-8191, DEATH_Y, 8191), (8191, DEATH_Y, 8191), (8191, DEATH_Y, -8191), (-8191, DEATH_Y, -8191)), "SURFACE_DEATH_PLANE")
a.camera("CAMERA_MODE_RADIAL", focus=(0, 0, 0), far=22000).sky("sky")

DOCK_YAW = DOCK["a"] + 90
exec((HERE / "things.py").read_text())
exec((HERE / "core.py").read_text())
(HERE.parents[2] / "levels/slo/slo_plan.h").write_text(header())
L.export()
