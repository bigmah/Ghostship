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
L.ceiling_inset = 4                                         # nobody bumps his head against thin air beside a ledge
NOT_SLIPPERY, CLOSE, EIGHT = "SURFACE_NOT_SLIPPERY", "SURFACE_CLOSE_CAMERA", "SURFACE_CAMERA_8_DIR"

# -- materials ---------------------------------------------------------------------------------------------------
M = L.material
M("brass", tex=art.brass(), tile=320)
M("brass_dark", tex="brass", tile=320, tint=(0.66, 0.54, 0.56))
M("gold", tex=art.shine_map(), envmap=True)                 # mirrors the sky: for the pieces that catch the eye
M("knob", tex=art.knob(), fit=True)
M("ruby", tex=art.jewel("#7a0420", "#e0183c", "#ff8a90"), fit=True, shade=False)     # jewels on the crown
M("sapphire", tex=art.jewel("#0c1c78", "#2660e8", "#90c4ff"), fit=True, shade=False)
M("hoop_rod", tex=art.sheet_rod(), tile=(320, 110))         # v goes round a thin ring
M("plate", tex=art.brass_plate(), tile=260)
M("band", tex="plate", tile=1)                             # the same as a strip: v 0..1 is its width
M("mould", tex=art.moulding(), tile=1)                      # v 0..1 is the whole height
M("gear", tex=art.gear_plate(), tile=1)
M("gear_units", tex="gear", tile=560)
SECTORS = [("balcony", 330, (0.62, 0.66, 1.0)), ("moss", 30, (0.62, 0.95, 0.58)), ("ringed", 90, (1.0, 0.72, 0.62)), ("ice", 150, (0.72, 0.94, 1.0)),
           ("moon", 210, (0.86, 0.84, 0.92)), ("desert", 270, (1.0, 0.62, 0.42))]   # the great wheel wears the colours of the planets above it
for name_, _, tint_ in SECTORS:
    M("gear_" + name_, tex="gear", tile=1, tint=tint_)
M("chevron", tex=art.chevron(), fit=True, layer="alpha", collide=False)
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
M("stem", tex=art.stem_skin(), tile=(160, 190))
M("sand", tex=art.sand(), tile=560, surface=NOT_SLIPPERY)
M("strata", tex=art.strata(), tile=(640, 420))
M("sand_under", tex=art.bands(["#f0a860", "#d0683a", "#a8402a", "#e08848", "#8a3428", "#54202a"], seed=5), tile=1)
M("cactus", tex=art.cactus_skin(), tile=(120, 150))
M("snow", tex=art.snow(), tile=560, surface=NOT_SLIPPERY)
M("lake", tex=art.ice(), tile=620, surface="SURFACE_ICE")
M("ice_under", tex=art.bands(["#e8f8ff", "#8cc8f4", "#4f8fe0", "#a8dcff", "#3a68c4", "#263c88"], seed=8), tile=1)
M("crystal", tex=art.crystal(), tile=1, tint=(1, 1, 1))
for name_, tint_ in (("ice_light", (1.35, 1.35, 1.3)), ("ice_mid", (0.92, 1.12, 1.25)), ("ice_dark", (0.50, 0.72, 1.02))):   # three facets of a crystal
    M(name_, tex="facet" if "facet" in L.textures else L.texture("facet", art.crystal_facet()), tile=1, tint=tint_)
M("moon", tex=art.moondust(), tile=640)
M("moon_rock", tex=art.moon_rock(), tile=420)
M("moon_under", tex=art.bands(["#c8c8d0", "#9494a8", "#6c6c88", "#a0a0b4", "#54546e", "#363654"], seed=11), tile=1)
M("crater", tex=art.crater_floor(), fit=True)
M("gas", tex=art.gas(), tile=1)
M("ring_a", tex=art.ring_top("#7a4a78", "#d088a0", "#f8d0c0", seed=2), tile=1)
M("ring_b", tex=art.ring_top("#7a5238", "#d8a468", "#fbe8bc", seed=7), tile=1)
M("ring_side", tint=(0.86, 0.62, 0.36))
M("rock", tex=art.rock(), tile=430)
M("cheese", tex=art.cheese(), tile=430)
M("leaf", tint=(0.25, 0.62, 0.28))
M("paint_red", tint=(0.88, 0.16, 0.16))
M("hull", tex=art.rocket_hull(), tile=1)
M("fin", tex=art.fin(), tile=(200, 260))
M("violet", tex=art.moondust(), tile=520, tint=(0.80, 0.62, 1.0))
# light
MOODS = ("awake", "blink", "laugh", "gasp")
for mood_ in MOODS:
    for k, q in enumerate(art.quarters(art.sun_face(mood=mood_))):
        M(f"{mood_}_{k}", tex=q, fit=True, clamp=True, shade=False, fog=False)
for k, q in enumerate(art.quarters(art.sun_back())):
    M(f"back_{k}", tex=q, fit=True, clamp=True, shade=False, fog=False)
M("sun", tex=art.sun_gold(), tile=1100, shade=False, fog=False)
M("ray", tex="sun", tile=420, shade=False, fog=False, surface=NOT_SLIPPERY)
M("crown", tex="sun", tile=420, shade=False, fog=False, surface=EIGHT)
M("halo", tex=art.halo(), fit=True, layer="transparent", alpha=0.8, shade=False, fog=False, collide=False)
M("molten", tex=art.molten(), tile=300, shade=False, fog=False, scroll=(0.05, 0.12))
M("bulb", tint=(1.0, 0.92, 0.62), shade=False)
M("glass_ball", tex=art.bulb(), fit=True, shade=False)
M("glow", tex=art.lamp(), fit=True, layer="transparent", alpha=0.75, shade=False, collide=False, two_sided=True)
for k, q in enumerate(art.quarters(art.chart())):
    M(f"chart_{k}", tex=q, fit=True, clamp=True, surface=NOT_SLIPPERY)
# water
M("pond", tex=tg.water(32, 32, "#1a78b0", "#b8f4ff", 3), tile=420, layer="transparent", alpha=0.72, scroll=(0.04, 0.03), collide=False)
M("stream", tex=tg.water(32, 32, "#58b8e0", "#f4ffff", 5), tile=(170, 300), layer="transparent", alpha=0.8, scroll=(0, -0.7), collide=False, two_sided=True)
M("tea", tex=tg.water(32, 32, "#a85a1c", "#e8a850", 4), tile=300, scroll=(0.03, 0.02))
M("mist", tex="stream", tile=(170, 300), layer="transparent", alpha=0.35, scroll=(0, -0.9), collide=False, two_sided=True)

# variants of the ones above
M("mould_units", tex="mould", tile=(180, 180))
M("ring_flat", tex="gas", tile=600)
M("arch_rod", tex="brass", tile=(150, 320))                 # once round
M("bead_gas", tex="gas", tile=(380, 230))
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


def plumb(mesh):
    """Sides of a hull that lean a little (up to 12 degrees) made upright: the game takes them for steep floors, and Mario walks into them."""
    for f in mesh.faces:
        if len(f.pts) == 4 and 0.004 < abs(polygon_normal(f.pts)[1]) < 0.2:
            p = [tuple(v) for v in f.pts]
            up = lambda i, j: abs(p[i][1] - p[j][1]) / (length([a_ - b_ for a_, b_ in zip(p[i], p[j])]) or 1)
            for i, j in (((0, 1), (2, 3)) if up(0, 1) + up(2, 3) > up(1, 2) + up(3, 0) else ((1, 2), (3, 0))):
                lo, hi = (i, j) if p[i][1] < p[j][1] else (j, i)
                p[lo] = (p[hi][0], p[lo][1], p[hi][2])
            f.pts = p
    return mesh


RAIL = 96                                                      # what one sees of a railing; the invisible wall is higher


def barrier(path, height=RAIL):
    """The balustrade's picture, one layer seen from both sides."""
    f = fence(path, height, "rail").faces
    return Mesh(f[:len(f) // 2])


def gate(deg, half, r):
    """Opening of a round railing: `half` units to both sides of the angle."""
    w = math.degrees(math.asin(half / r))
    return ((deg - w) % 360, (deg + w) % 360)


def rails(name, r, y, openings, mid=(0, 0), step=6, height=140):
    """Balustrade round `mid`, Mario walks inside. openings: gates; where a walkway starts, its own railing starts at the
    same post."""
    look, wall = Mesh(), Mesh()
    cuts = sorted(openings)
    for i, (_, d0) in enumerate(cuts):
        arc = (cuts[(i + 1) % len(cuts)][0] - d0) % 360 or 360
        n = max(1, round(arc / step))
        path = [(mid[0] + p[0], y, mid[1] + p[2]) for p in (P(d0 + arc * k / n, r) for k in range(n + 1))]
        look += barrier(path)
        wall += inward(path, height, toward=mid)
        look += post(*path[0], RAIL + 14, "brass") + post(*path[-1], RAIL + 14, "brass")
    a.add(name, look, col=False, ao=False)
    a.collision(name + "_wall", wall, "SURFACE_NO_CAM_COLLISION")


def side_rails(name, path, half, height=140, ends=(True, True)):
    """Balustrades on both sides of a walkway. ends: with posts at the start and at the end."""
    look, wall = Mesh(), Mesh()
    for s in (-1, 1):
        edge_ = offset_path(path, s * half)
        look += barrier(edge_)
        c = lambda p, q, s=s: tuple((offset_path([p, q], -s * 100)[0][0], offset_path([p, q], -s * 100)[0][2]))
        wall += inward(edge_, height, toward=c)
        for e, want in ((edge_[0], ends[0]), (edge_[-1], ends[1])):
            if want:
                look += post(*e, RAIL + 14, "brass")
    a.add(name + "_rails", look, col=False, ao=False)
    a.collision(name + "_rail_walls", wall, "SURFACE_NO_CAM_COLLISION")


def walkway(name, path, mat="arm", width=380, thick=70, rail=True, truss=True, ends=(False, True)):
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


def lamp_ball(x, y, z, r):
    """Glowing glass: white where one looks straight at it, amber round the edge."""
    g = sphere(0, 0, 0, r, 7, 5, "glass_ball")
    for f in g.faces:
        f.uv = [(0.5 + 0.32 * p[0] / r, 0.5 + 0.46 * p[1] / r) for p in f.pts]
    return g.move(x, y, z)


def lamp(x, y, z, h=360, light=950):
    solid("lamp", spin([(50, y), (15, y + 64), (12, y + h - 24), (32, y + h - 6)], 6, "brass").move(x, 0, z),
          spin([(42, y), (42, y + h), (0, y + h + 30)], 4, "brass").move(x, 0, z), max_edge=2000)
    a.add("lamp_bulb", lamp_ball(x, y + h + 40, z, 52), col=False, ao=False)
    a.add("lamp_glow", (picture(0, 0, 0, 420, 420, "glow") + picture(0, 0, 0, 420, 420, "glow", yaw=90)).move(x, y + h + 46, z), col=False, ao=False)
    a.light(x, y + h + 30, z, (1.0, 0.70, 0.34), light, 0.75)


# == the middle: dial, gear, hub, sun ==========================================================================
def dial():
    a.add("dial", spin([(DIAL_R1, 0), (DIAL_R1 - 80, 0), (DIAL_R0 + 90, 0), (DIAL_R0, 0)], 36,
                       [("band", 4, 0, 1), ("dial", 1, 0, 1), ("band", 3, 0, 1)], start=5))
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
    r = DIAL_R1 - 16
    rails("dial_rail", r, 0, [gate(0, 304, r), gate(60, 176, r), gate(120, 780, r), gate(155, 240, r), gate(180, 176, r), gate(165, 170, r), gate(205, 240, r),
                              gate(300, 176, r), gate(330, 176, r)])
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
    a.add("neck", spin([(330, HUB_Y), (330, HUB_Y + 50), (212, HUB_Y + 90), (212, 1150), (300, 1260)], 10, ["plate", "brass", "brass", "brass"]), ao=False)


def hub():
    n = 24
    y = HUB_Y
    a.add("hub", spin([(HUB_R, y), (HUB_R - 90, y), (720, y), (420, y), (300, y)], n,
                      [("band", 3, 0, 1), ("dial", 1, 0, 1), "walnut", "brass"], start=7.5))
    solid("hub_side", spin([(560, y - 150), (1100, y - 150), (1420, y - 130), (1500, y - 100), (1500, y)], n,
                           ["enamel", "enamel", "brass", ("mould", 3, 0, 1)], start=7.5), spin([(1300, y - 135), (1500, y - 100), (1500, y)], n, "brass", start=7.5))
    ribs = Mesh()
    for i in range(6):                                          # consoles under the hub
        p = prism([(480, 0), (480, -430), (560, -430), (760, -250), (1240, -40), (1240, 0)], -40, 40, "brass", bottom=True)
        ribs += p.rot_x(90).warp(lambda q: (q[0], -q[1], q[2])).flip().move(0, y - 148, 0).rot_y(30 + 60 * i)
    a.add("hub_ribs", ribs, col=False)


def sun_ball(mood):
    """The sun's head, around (0, 0, 0), looking at +z. Two pictures laid on flat from the front and from behind."""
    out = Mesh()
    for f in sphere(0, 0, 0, SUN_R, 24, 12, "sun").faces:
        c = [sum(p[i] for p in f.pts) / len(f.pts) for i in range(3)]
        front, right, low = c[2] > 0, (c[0] > 0) == (c[2] > 0), c[1] < 0
        side = 1 if front else -1
        g = f.copy()
        g.mat = f"{mood if front else 'back'}_{int(right) + 2 * int(low)}"
        g.uv = [(art.quv(p[0] / SUN_R * side + (0 if right else 1)), art.quv(p[1] / SUN_R + (1 if low else 0))) for p in f.pts]
        out.faces.append(g)
    return out


def sun():
    a.collision("sun_hull", sphere(0, SUN_Y, 0, SUN_R - 4, 14, 7).remove(lambda n, c: c[1] > SUN_Y + SUN_R * 0.88))
    for mood in MOODS:                                          # an object: it turns to Mario
        L.model("sun_" + mood, cull=SUN_R + 100).add("ball", sun_ball(mood), col=False, ao=False)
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
        spikes += (q + knob(0, (330 if tall else 200) + 14, 0, 31, "ruby" if tall else "sapphire")).rot_x(14).move(0, c - 10, 655).rot_y(18 + 36 * i)
        t = 330 if tall else 200
        thorns += spin([(50, 0), (50, t * 0.62), (0, t)], 4, "ray").move(0, c - 10, 655 + t * 0.12).rot_y(18 + 36 * i)      # upright: leaning sides count as floors
    a.add("crown_spikes", spikes, col=False, ao=False)
    a.collision("crown_thorns", thorns, "SURFACE_NO_CAM_COLLISION")
    arches = Mesh()
    for d in (45, 135):
        path = [(math.cos(math.pi * i / 12) * 640, c - 30 + math.sin(math.pi * i / 12) ** 0.8 * (MAST_Y - c + 10), 0) for i in range(13)]
        arches += tube(path, 24, 5, "arch_rod", caps=False).rot_y(d)
    a.add("crown_arches", arches + sphere(0, MAST_Y, 0, 120, 8, 5, "enamel") + torus(0, MAST_Y, 0, 118, 18, 10, 3, "gold"), col=False, ao=False)
    for i, (r, t, bead) in enumerate(((2650, 34, "moon_rock"), (2800, 27, "bead_gas"))):   # two hoops that swing round the sun, each with its moon
        m = L.model(f"hoop_{i}", cull=r + 200)
        m.add("hoop", torus(0, 0, 0, r, t, 36, 4, "gold"), col=False, ao=False)
        m.light(0, 0, 0, (1.0, 0.74, 0.42), 9000, 1.0, shadow=False)
        m.add("bead", sphere(0, 0, r, 118 - 24 * i, 10, 6, bead) + torus(0, 0, r, 128 - 24 * i, 12, 12, 4, "gold").rot_x(90, 0, r), col=False, ao=False, max_edge=3000)


# == the great wheel ============================================================================================
def wheel():
    n, y, step = WHEEL_N, WHEEL_Y, 360 / WHEEL_N
    top = Mesh()
    for name, d0, _ in SECTORS:
        top += spin([(WHEEL_R1, y), (WHEEL_R0 + 90, y)], n // 6, [("gear_" + name, 1, 0, 1)], start=d0, arc=60)
    a.add("wheel", top + spin([(WHEEL_R0 + 90, y), (WHEEL_R0 + 90, y + 50), (WHEEL_R0, y + 50)], n, [("mould", 3, 0, 1), ("band", 3, 0, 1)]), max_edge=1200)
    solid("wheel_side", spin([(WHEEL_R0, y + 50), (WHEEL_R0, y - 200), (WHEEL_R0 + 120, y - 260), (WHEEL_R1 - 100, y - 260), (WHEEL_R1, y - 180), (WHEEL_R1, y)], n,
                             [("panel", 1, 1, 0), "brass_dark", "brass_dark", "brass_dark", ("mould", 4, 0, 1)]),
          spin([(WHEEL_R0, y + 50), (WHEEL_R0, y - 200)], n, "brass"), max_edge=1200)
    teeth, tops = Mesh(), Mesh()
    for i in range(n):
        r0, r1, w0, w1 = WHEEL_R1 - 24, WHEEL_TEETH, 255, 175
        t = prism([(-w0, r0), (-w1, r1), (w1, r1), (w0, r0)], y - 180, y, {"top": "plate", "side": "mould_units", "bottom": "brass_dark"})
        teeth += t.remove(lambda n, c: n[2] < -0.5).rot_y((i + 0.5) * step)
        tops += t.remove(lambda n, c: n[1] < -0.5 or n[2] < -0.5).rot_y((i + 0.5) * step)
    solid("wheel_teeth", teeth, tops, max_edge=1200)
    for name, q in PLANETS.items():
        planet_gear(name, q, GEARS[name])
    for d in range(0, 360, 60):                                 # catwalks to the middle
        path = [P(d, 510 + (WHEEL_R0 + 10 - 510) * i / 3, y) for i in range(4)]
        a.add(f"spoke_{d}", road(path, 260, {"top": "spoke", "side": "brass", "bottom": "brass_dark"}, thick=60))
        a.add(f"spoke_{d}_tube", tube([(p[0], y - 100, p[2]) for p in path], 48, 4, "brass_dark", caps=False), col=False)
    a.add("spoke_ring", spin([(0, y - 60), (820, y - 60), (820, y), (400, y), (330, y), (0, y)], 16, ["brass_dark", ("mould", 1, 0, 1), ("dial", 1, 0, 1), ("band", 1, 0, 1), ("gear", 0.5, 0, 1)]))
    arrows()
    lost_things()


def wheel_floor(x, z):
    """Height of the great wheel's floor: the planets' gears lie on it."""
    return WHEEL_Y + 56 if any(math.hypot(x - centre(q)[0], z - centre(q)[2]) < GEARS[k] * 0.985 for k, q in PLANETS.items()) else WHEEL_Y


def arrows():
    """Golden arrows in the floor point the shorter way to a ramp or a launch star."""
    m = Mesh()
    for d in range(0, 360, 9):
        turn = lambda w: (w - d + 180) % 360 - 180              # to a way up: positive = the angle grows
        near = min((turn(w) for w in WAYS_UP), key=abs)
        if abs(near) < 7:
            continue
        x, _, z = P(d, 4800)
        hs = {wheel_floor(*(P(d + k / 84, 4800 + j)[::2])) for k in (-150, 0, 150) for j in (-130, 130)}
        if len(hs) > 1:
            continue                                            # across the edge of a gear
        s, k = (1 if near > 0 else -1), 135
        y = hs.pop() + 3
        q = [(-k, y, k), (k, y, k), (k, y, -k), (-k, y, -k)]
        f = Mesh().face(*q, mat="chevron", uv=[((s * pz + k) / 2 / k, (s * px + k) / 2 / k) for px, _, pz in q])
        m += at(f, d, 4800)
    a.add("arrows", m, col=False, ao=False)


def lost_things():
    """What fell off the planets before Mario did: a teacup and a top hat."""
    x, _, z = P(33, 5325)
    y = WHEEL_Y
    M("china", tint=(0.98, 0.96, 0.92))
    M("china_blue", tex=tg.stripes(16, 16, "#f4f0ea", "#5078c8", angle=0), tile=1)
    M("felt", tint=(0.22, 0.16, 0.34))
    M("ribbon", tint=(0.86, 0.18, 0.30))
    cup = spin([(120, 0), (280, 26), (300, 44), (290, 40), (110, 18)], 16, ["china", ("china_blue", 1, 0, 1), "china", "china"])
    cup += spin([(80, 18), (92, 40), (150, 90), (186, 180), (196, 262)], 14, ["china", "china", ("china_blue", 1, 0, 1), "china"])
    cup += spin([(196, 262), (184, 262), (172, 190)], 14, "china") + disc(0, 196, 0, 174, 14, "tea")
    cup += tube([(180, 220, 0), (262, 214, 0), (276, 150, 0), (222, 104, 0), (160, 104, 0)], 17, 5, "china", caps=False)
    solid("teacup", cup.rot_y(50).rot_z(0).move(x, y, z), (spin([(300, 0), (290, 40), (150, 40)], 10, "china") + spin([(186, 36), (186, 262), (172, 262)], 10, "china") + disc(0, 200, 0, 176, 10, "china")).move(x, y, z), max_edge=2000)
    x, _, z = P(198, 5150)
    hat = spin([(300, 6), (320, 20), (300, 34), (172, 26), (160, 60), (158, 96), (170, 330), (150, 344), (0, 344)], 14,
               ["felt", "felt", "felt", "ribbon", "ribbon", "felt", "felt", "felt"])
    solid("top_hat", hat.move(x, y, z), spin([(308, 0), (308, 32), (166, 32), (166, 344), (0, 344)], 10, "felt").move(x, y, z), max_edge=2000)


NET = [(3120, -985), (3420, -1070), (4000, -1084), (WHEEL_R0 + 40, WHEEL_Y + 52)]


def netting(name, mesh, max_edge):
    """A net has no underside: where two nets overlap, the lower face of the upper one would stop Mario like a wall."""
    a.add(name, mesh, col=False, max_edge=max_edge, ao=False)
    a.collision(name + "_floor", mesh)


def net():
    """Circus net between the dial and the wheel: under the arms without rails and under the mobile."""
    n = 36
    netting("net", spin(NET[::-1], n, "net", start=5), 1200)
    ropes = Mesh()
    for i in range(18):
        ropes += tube([(3105, -200, 0), (3120, -960, 0)], 11, 4, "cream", caps=False).rot_y(20 * i + 5)
    netting("inner_net", spin([(NET[0][0] + 45, NET[0][1] - 16), (2880, WHEEL_Y - 4), (2700, WHEEL_Y - 70), (1000, WHEEL_Y - 70), (788, WHEEL_Y - 17)], n, "net", start=5), 2400)   # between the catwalks; both ends lie under their neighbour, so that there is no slit. The second ring starts just below the catwalks: the game takes the first floor in its list
    # and one round the outside, for those who fall off the planets, the little moons and the rings
    m = WHEEL_N
    netting("outer_net", spin([(WHEEL_R1 - 30, WHEEL_Y - 30), (6500, WHEEL_Y - 60), (6818, WHEEL_Y - 5), (7166, WHEEL_Y + 55), (OUTER_NET_R, WHEEL_Y + 130)][::-1], m, "net"), 1500)   # rings end at the heights of the gears
    outer = torus(0, WHEEL_Y + 130, 0, OUTER_NET_R, 26, m, 4, "brass")
    for i in range(18):
        outer += tube([(0, WHEEL_Y - 150, WHEEL_R1 - 60), (0, WHEEL_Y - 74, 6500), (0, WHEEL_Y + 130, OUTER_NET_R)], 17, 4, "brass_dark", caps=False).rot_y(20 * i)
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


def stand(name, x, z, look, top, r=120, foot=300):
    """A post on the wheel: detailed to look at, a plain cylinder to run into."""
    y = WHEEL_Y
    hull = spin([(foot, 0), (foot, 60), (r + 30, 130), (r + 30, top - y)], 8, "brass").move(0, y, 0)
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
        s = -1 if a1 > a0 else 1                                # a red carpet rolls out, between two lamps
        rug = strip([P(a0 + s * 6.5 * (1 - i / 3), r0, WHEEL_Y + 3) for i in range(4)] + [lerp(path[0], path[1], t) for t in (0.5, 1)] + path[2:5], 250, "carpet", lift=3)
        for f in rug.faces:
            f.uv = [(u / 250, v / 330) for u, v in f.uv]
        a.add(f"ramp_{'EW'[k]}_carpet", rug, col=False)
        for side_ in (-1, 1):
            q = offset_path(path[:2], side_ * 330)[0]
            lamp(q[0], WHEEL_Y, q[2], h=330, light=1300)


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
    p = [(290, 56), (280, 96), (190, 130), (140, 190), (120, h - 120), (bottom_r + 40, h - 30), (bottom_r + 40, h + 30)]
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
    for mx, mz, mh, r in MUSHROOMS:
        g = h(*(lambda k: (mx * k, mz * k))(1.0)) - 20
        caps += spin([(74, g), (52, g + 50), (42, g + mh * 0.5), (44, g + mh - 70)], 10, "stem").move(mx, 0, mz)
        caps += spin([(44, g + mh - 158), (84, g + mh - 176), (48, g + mh - 130)], 10, "stem").move(mx, 0, mz)   # skirt
        caps += spin([(38, g + mh - 74), (r * 0.8, g + mh - 96), (r, g + mh - 56), (r * 0.72, g + mh - 4), (0, g + mh + 8)], 12,
                     ["stem", "mushroom", "mushroom", "mushroom"]).move(mx, 0, mz)
        MUSHROOM_TOPS[(mx, mz)] = g + mh + 8
        hull += spin([(48, g), (48, g + mh - 80), (r * 0.9, g + mh - 90), (r, g + mh - 56), (r * 0.72, g + mh - 4), (0, g + mh + 8)], 8, "mushroom").move(mx, 0, mz)
    solid("moss_mushrooms", at(caps, q["a"], q["r"]), at(hull, q["a"], q["r"]))
    stones = Mesh()
    for bx, bz, s in ((300, 780, 90), (-150, 880, 60), (-60, 900, 60), (560, 760, 80)):
        stones += sphere(0, 0, 0, s, 6, 3, "moon_rock", s * 0.8, smooth=False, lo=-30).rot_y(bx).move(bx, h(bx, bz) + 10, bz)
    a.add("moss_stones", at(stones, q["a"], q["r"]))
    for d, r in ((68, 930), (90, 900), (138, 930)):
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
    solid("rings", lay(rings), plumb(lay(rings.remove(lambda n, c: n[1] < -0.9))))


def ring_point(phi, r, lift=0):
    """World position on the rings of the ringed planet; phi 180 is the side near the axis."""
    p = Mesh().face(P(phi, r), (0, 0, 0), (1, 1, 1)).rot_x(-RINGED["tilt"])
    w = at(p, RINGED["a"], RINGED["r"], RINGED["ring_y"]).faces[0].pts[0]
    return (w[0], w[1] + lift, w[2])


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
    c, hull = Mesh(), Mesh()
    rng = random.Random(7)
    mats = ("ice_light", "ice_mid", "ice_dark", "ice_mid", "ice_light", "ice_dark")

    def shard(x, z, r, t, lean, yaw):
        """Six flat facets, each with its own brightness; the tip is off the middle."""
        y, out = h(x, z) - 12, Mesh()
        tip = (r * 0.22, t, r * 0.1)
        for i in range(6):
            p = [(r * k * math.sin(TAU * (i + j) / 6), v, r * k * math.cos(TAU * (i + j) / 6)) for k, v, j in ((0.72, -40, 0), (0.72, -40, 1), (1.0, t * 0.62, 1), (1.0, t * 0.62, 0))]
            out.face(*p, mat=mats[i], uv=[(0, 0), (1, 0), (1, 0.62), (0, 0.62)])
            out.face(p[3], p[2], tip, mat=mats[(i + 1) % 6], uv=[(0, 0.62), (1, 0.62), (0.5, 1)])
        return out.rot_y(yaw).rot_x(lean).move(0, y, 0)

    for d, r, s, t in CRYSTALS:
        x, _, z = P(d, r)
        c += shard(x, z, s, t, 5, 20).rot_y(d).move(x, 0, z)
        for k in range(4):                                      # splinters round its foot, too low to matter
            e = P(d + 80 * k + rng.uniform(-20, 20), s * rng.uniform(1.15, 1.45))
            c += shard(x + e[0], z + e[2], rng.uniform(20, 32), rng.uniform(60, 110), 18, 0).rot_y(math.degrees(math.atan2(e[0], e[2]))).move(x + e[0], 0, z + e[2])
        y = h(x, z)                                             # to run into: a plain pillar with a flat top
        hull += spin([(s + 6, y - 60), (s + 6, y + t * 0.86), (0, y + t * 0.86)], 8, "snow").move(x, 0, z)
    solid("ice_crystals", at(c, q["a"], q["r"]), at(hull, q["a"], q["r"]))
    for d, r in ((112, 960), (-128, 950), (152, 950), (-92, 980)):
        p = P(d, r)
        a.obj("MODEL_CCM_SNOW_TREE", "bhvTree", on(q, p[0], p[2], y0 - 4), note="snow tree")
    # the chute from the lake down to the dial
    s, e = on(q, -245, -462, 502), P(165, 3110, 12)
    pts = [on(q, -170, -320, 507), s, on(q, -410, -750, 452), lerp(on(q, -640, -1080, 390), P(164, 4100, 300), 0.5), P(162.5, 3850, 235), P(163.5, 3480, 110), e]
    path = CHUTE[:] = spline(pts, 3)
    a.add("chute", road(path, 330, {"top": "chute", "side": "ice_rock", "bottom": "ice_rock", "wall": "snow"}, thick=70, walls=70, wall_thick=46))
    # a foot of rock under its first part: between the chute and the planet Mario would only fit lying down
    cx, _, cz = centre(q)
    foot = [p for p in (lerp(u, v, k / 6) for u, v in zip(path, path[1:]) for k in range(6)) if math.hypot(p[0] - cx, p[2] - cz) < q["R"] + 45]
    foot = foot[::4] + ([foot[-1]] if (len(foot) - 1) % 4 else [])
    a.add("chute_foot", road([(x, y - 60, z) for x, y, z in foot], 326, "ice_rock", thick=130), max_edge=1200)


def crater(x, z, r, y, hgt):
    n = 14 if r > 150 else 9
    hgt = min(hgt, 0.21 * r)                                    # Mario runs over the rim
    out = spin([(r * 1.6, y - 40), (r * 1.5, y), (r * 1.06, y + hgt), (r * 0.9, y + hgt), (r * 0.6, y + 8)], n, "moon").move(x, 0, z)
    f = Mesh().face(*[(x + p[0], y + 8, z + p[1]) for p in circle(0, 0, r * 0.6, n, start=0)], mat="crater",
                    uv=[(0.5 + p[0] / r / 1.2, 0.5 + p[1] / r / 1.2) for p in circle(0, 0, r * 0.6, n, start=0)])
    return out + f


ROCKET = (650, 1106, -580)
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
    prof = [(70, 70), (105, 170), (120, 300), (105, 430), (62, 560), (24, 640), (0, 660)]
    run = [0.0]
    for p0, p1 in zip(prof, prof[1:]):
        run.append(run[-1] + math.dist(p0, p1))
    r = spin(prof, 12, [("hull", 2 / 12, run[i] / run[-1], run[i + 1] / run[-1]) for i in range(6)])
    r += spin([(95, 30), (60, 80), (70, 110)], 12, "gold") + spin([(112, 176), (124, 184), (112, 196)], 12, "gold")
    for i in range(3):
        fin = prism([(60, 90), (230, -10), (235, 60), (110, 300)], -14, 14, "fin").rot_x(90).warp(lambda p: (p[0], -p[1], p[2])).flip()
        r += fin.rot_y(120 * i + 30)
    r += picture(0, 360, 123, 100, 100, "socket")
    hull = spin([(128, 0), (128, 610), (0, 610)], 8, "ivory_step")   # to run into: a plain pillar; one can stand on the tip
    solid("rocket", at(r.move(*ROCKET), q["a"], q["r"]), at(hull.move(*ROCKET), q["a"], q["r"]))
    # a flag with a star, planted in the middle
    f = spin([(26, 1130), (14, 1160), (12, 1600), (22, 1612), (0, 1630)], 6, "brass")
    f += Mesh().face((10, 1590, 0), (10, 1420, 0), (240, 1470, 30), (240, 1575, 30), mat="flag", uv=[(0, 1), (0, 0), (1, 0), (1, 1)]).two_sided()
    a.add("moon_flag", at(f.move(60, 0, 60), q["a"], q["r"]), col=False)
    a.obj("MODEL_NONE", "bhvPoleGrabbing", on(q, 60, 60, 1130), param="46 << 16", note="flag pole")




def cactus(x, y, z, h, yaw=0):
    c = spin([(42, 0), (50, h * 0.5), (44, h - 34), (24, h - 8), (0, h)], 8, "cactus")
    for s, k, up in ((1, 0.36, 0.34), (-1, 0.5, 0.3)):
        c += tube([(s * 30, h * k, 0), (s * 98, h * k + 6, 0), (s * 116, h * k + 34, 0), (s * 118, h * (k + up), 0), (s * 118, h * (k + up) + 14, 0)], 29, 6, "cactus", scales=[1, 1, 1, 0.95, 0.35])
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
    m, hull = Mesh(), Mesh()
    rng = random.Random(4)
    for mx, mz, r, top in MESAS:
        poly = [(mx + r * rng.uniform(0.94, 1.1) * math.sin(TAU * i / 8), mz + r * rng.uniform(0.94, 1.1) * math.cos(TAU * i / 8)) for i in range(8)]
        m += prism(poly, 440, top, {"top": "sand", "side": "strata", "bottom": "strata"}, bottom=False)
        hull += prism([(mx + r * math.sin(TAU * i / 8), mz + r * math.cos(TAU * i / 8)) for i in range(8)], 400, top, {"top": "sand", "side": "strata", "bottom": "strata"}, bottom=False)
        foot = [(mx + (p[0] - mx) * 1.22, mz + (p[1] - mz) * 1.22) for p in poly]
        for i in range(8):                                      # scree at the foot
            j = (i + 1) % 8
            m.face((foot[i][0], 455, foot[i][1]), (foot[j][0], 455, foot[j][1]), (poly[j][0], 560, poly[j][1]), (poly[i][0], 560, poly[i][1]), mat="strata", smooth=True)
    # natural arch over the way in; one foot grows out of the tall mesa
    path = [(math.cos(math.pi * i / 10) * 340, 430 + math.sin(math.pi * i / 10) * 470, -660) for i in range(11)]
    m += tube(path[::-1], 78, 7, "strata", caps=False, scales=[1.7, 1.35, 1.1, 1.0, 1.05, 1.15, 1.0, 0.95, 1.1, 1.4, 1.8])
    hull += spin([(112, 400), (112, 800), (0, 800)], 8, "strata").move(340, 0, -660)
    solid("mesas", at(m, q["a"], q["r"]), at(hull, q["a"], q["r"]))
    c, hull = Mesh(), Mesh()
    for cx, cy, cz, ch, yaw in ((690, 470, -420, 330, 20), (800, 460, 120, 240, -30), (-150, 455, 760, 170, 10), (470, 460, 690, 190, 60)):
        c += cactus(cx, cy, cz, ch, yaw)
        hull += spin([(62, 0), (62, ch), (0, ch)], 6, "cactus").move(cx, cy, cz)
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
    moon = lambda: at(body.move(0, -floor_y - 6, 0), q["a"], q["r"], q["y"])
    solid("crescent", moon(), plumb(moon()))
    a.light(x, y + 330, z, (1, 0.85, 0.5), 700, 0.6)


def towers():
    """The comet's dock and the lookout: brass discs on tall posts."""
    for name, q in (("dock", DOCK), ("lookout", LOOKOUT)):
        x, y, z = centre(q)
        R = q["R"]
        h = y - WHEEL_Y
        deck = (spin([(150, y - 160), (R - 40, y - 100), (R, y - 80), (R, y), (R - 60, y), (0, y)], 16,
                         ["brass", "brass", ("mould", 1, 0, 1), ("band", 2, 0, 1), ("dial", 1, 0, 0.001)]).paint(mat="walnut", where=lambda n, c: n[1] > 0.9 and math.hypot(c[0], c[2]) < R - 62)).move(x, 0, z)
        for f in deck.faces:
            if f.mat == "walnut":
                f.uv = None                                     # boards run straight
        solid(name, deck, deck.remove(lambda n, c: n[1] < -0.3))
        stand(name + "_post", x, z, spin([(300, 0), (300, 50), (190, 100), (90, 220), (80, h * 0.44), (110, h * 0.46), (110, h * 0.49), (76, h * 0.51), (70, h - 300), (150, h - 160)], 8,
                                         ["plate", "brass", "brass", "brass", "brass", "plate", "brass", "brass", "brass"]), y - 160, 90, 300)
        lamp(*(lambda p: (x + p[0], y, z + p[2]))(P(q["a"] - 100, R - 60)), h=300, light=700)
    for name, q, k in (("dock", DOCK, 250), ("lookout", LOOKOUT, 215)):
        x, y, z = centre(q)
        s = quad((-k, 2, k), (k, 2, k), (k, 2, -k), (-k, 2, -k), "rose")
        for f in s.faces:
            f.uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        a.add(name + "_rose", s.rot_y(q["a"]).move(x, y, z), col=False, ao=False)
    # somebody was sitting here: a deck chair, a small telescope, a cup
    x, y, z = centre(LOOKOUT)
    M("canvas", tex=tg.stripes(16, 16, "#f6ecd8", "#d8404c", angle=0), tile=(34, 200), two_sided=True)
    wood = Mesh()
    for s in (-1, 1):
        wood += tube([(s * 48, 0, 70), (s * 48, 150, -62)], 7, 4, "walnut") + tube([(s * 54, 0, -52), (s * 54, 92, 40)], 7, 4, "walnut")
    wood += tube([(-48, 148, -60), (48, 148, -60)], 7, 4, "walnut") + tube([(-54, 88, 36), (54, 88, 36)], 7, 4, "walnut")
    seat = [(0, 146, -60), (0, 96, -36), (0, 58, -8), (0, 54, 14), (0, 88, 38)]
    chair = wood + strip(seat, 88, "canvas")
    chair = chair.rot_y(200).move(-172, 0, 158)
    glass = Mesh()
    for i in range(3):
        glass += tube([P(120 * i + 20, 62, 0), (0, 128, 0)], 6, 4, "walnut", caps=False)
    glass += spin([(16, -90), (16, -20), (22, -20), (22, 40), (28, 40), (28, 100), (0, 96)], 8, ["gold", "gold", "enamel", "gold", "enamel", "gold"]).rot_x(72).move(0, 140, 0)
    glass = glass.rot_y(180).move(158, 0, 200)
    hulls = spin([(60, 0), (60, 90), (0, 90)], 6, "walnut").move(-172, 0, 158) + spin([(34, 0), (34, 100), (0, 190)], 6, "walnut").move(158, 0, 200)
    solid("lookout_things", at(chair + glass, LOOKOUT["a"], LOOKOUT["r"], y), at(hulls, LOOKOUT["a"], LOOKOUT["r"], y), max_edge=2000)


def b612():
    x, y, z = B612["c"]
    R = B612["R"]
    top = boulder(R * 0.93, 420, 9, "rock", "moss_tiny")
    solid("b612", top.move(x, y, z), top.move(x, y, z).remove(lambda n, c: n[1] < -0.45))
    p, hull = Mesh(), Mesh()
    for vx, vz, h, r in VOLCANOES:  # volcanoes the size of a stool
        p += spin([(r, 0), (r * 0.62, h * 0.55), (r * 0.42, h), (r * 0.3, h - 4), (r * 0.2, h - 24)], 10, "strata").move(vx, 0, vz) + disc(vx, h - 22, vz, r * 0.24, 10, "molten")
        hull += spin([(r * 0.9, 0), (r * 0.5, h), (0, h)], 6, "strata").move(vx, 0, vz)
    rx, rz = 130, -20                                           # the rose under its glass bell
    p += spin([(118, 0), (118, 16), (104, 22), (0, 22)], 14, ["gold", "gold", "ivory"]).move(rx, 0, rz) + ball(rx, 338, rz, 15, "gold", 6)
    hull += spin([(112, 0), (112, 300), (0, 300)], 8, "ivory_step").move(rx, 0, rz)
    solid("b612_garden", p.move(x, y, z), hull.move(x, y, z), max_edge=2000)
    M("bell", tint=(0.80, 0.95, 1.0), layer="transparent", alpha=0.22, collide=False)
    M("gleam", tint=(1, 1, 1), layer="transparent", alpha=0.6, shade=False, collide=False)
    bell = spin([(100, 22), (100, 210), (86, 270), (52, 312), (0, 328)], 14, "bell").move(rx, 0, rz)
    for d in (28, 40):
        w = 5 if d == 28 else 2
        bell.face(*[(rx + math.sin(math.radians(e)) * 102, v, rz + math.cos(math.radians(e)) * 102) for e, v in ((d - w, 60), (d + w, 60), (d + w, 215), (d - w, 215))], mat="gleam")
    a.add("b612_bell", bell.move(x, y, z), col=False, ao=False)
    M("rose_pic", tex=art.rose(), fit=True, layer="alpha", shade=False, collide=False)
    L.model("rose", cull=400).add("rose", picture(0, 122, 0, 128, 236, "rose_pic"), col=False, ao=False)
    a.node("GEO_TRANSLATE_NODE(LAYER_ALPHA, %d, %d, %d)," % (x + rx, y + 20, z + rz), "GEO_OPEN_NODE(),", "    GEO_BILLBOARD(),", "    GEO_OPEN_NODE(),",
           "        GEO_DISPLAY_LIST(LAYER_ALPHA, slo_rose_alpha),", "    GEO_CLOSE_NODE(),", "GEO_CLOSE_NODE(),")
    a.light(x + rx, y + 260, z + 60, (1, 0.8, 0.6), 500, 0.7)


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
    netting("far_net", spin([(R, 0), (R * 0.62, -70), (240, -98)], n, "net").move(x, y, z), 1200)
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
            f.uv = [(art.quv(p[0] / R + (0 if right else 1)), art.quv(-p[2] / R + (1 if low else 0))) for p in f.pts]
        top += s
    body = spin([(260, -330), (700, -230), (R, -110), (R + 90, -90), (R + 90, 0), (R, 0)], n, ["enamel", "enamel", "brass", ("mould", 1, 0, 1), ("band", 2, 0, 1)])
    solid("chart", at(top + body, q["a"], q["r"], y), at(top + body.remove(lambda n, c: n[1] < -0.1 or c[1] < -100), q["a"], q["r"], y))
    for px, _, pz in PADS:
        s = quad((-135, 2, 135), (135, 2, 135), (135, 2, -135), (-135, 2, -135), "socket")
        for f in s.faces:
            f.uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        a.add("socket", s.rot_y(330).move(x + px, y, z + pz), col=False, ao=False)
    h = y - 300 - WHEEL_Y
    stand("chart_post", x, z, spin([(300, 0), (300, 60), (220, 120), (150, 230), (120, h * 0.5), (170, h * 0.52), (170, h * 0.57), (120, h * 0.59), (120, h - 150), (300, h)], 12,
                                   ["plate", "brass", "brass", "brass", "enamel", "plate", "enamel", "brass", "brass"]), y - 320)
    b = BALCONY["c"]
    to_b = math.degrees(math.atan2(b[0] - x, b[2] - z))
    rails("chart_rail", R + 74, y, [gate(150, 176, R + 74), gate(to_b, 174, R + 74)], (x, z), 7.5)   # to the dial and to the balcony
    walkway("chart_bridge", [P(330, lerp(DIAL_R1 - 20, q["r"] - R - 60, i / 4), lerp(3, y + 3, i / 4)) for i in range(5)])
    # up to the balcony
    ux, uz = (b[0] - x) / math.hypot(b[0] - x, b[2] - z), (b[2] - z) / math.hypot(b[0] - x, b[2] - z)
    l = math.hypot(b[0] - x, b[2] - z)
    p1, p0 = (x + ux * (R + 70), y, z + uz * (R + 70)), (x + ux * (l - BALCONY["R"] + 30), b[1], z + uz * (l - BALCONY["R"] + 30))
    flight("chart_stairs", p0, p1, 380, 14)
    lamp(*(lambda p: (x + p[0], y, z + p[2]))(P(60, R - 60)), h=330)
    lamp(*(lambda p: (x + p[0], y, z + p[2]))(P(255, R - 60)), h=330)


def over_camera(name, hull, surface=None):
    """Hull of something that crosses the dial's edge. The camera, which circles out there, ignores the underside and climbs over it;
    otherwise that ceiling pushes it down and holds it below the stairs while Mario stands in front of them."""
    a.collision(name + "_hull", hull.remove(lambda n, c: n[1] < -0.7), surface)
    a.collision(name + "_under", hull.remove(lambda n, c: n[1] >= -0.7), "SURFACE_NO_CAM_COLLISION")


def flight(name, p0, p1, width, n, runner=False):
    a.add(name, stair_flight(p0, p1, width, n, "ivory_step", "ivory_step", "ivory", "carpet" if runner else None), col=False)
    drop = (p0[1] - p1[1]) / n / 2
    path = [(p0[0], p0[1], p0[2]), (p1[0], p1[1], p1[2])]
    over_camera(name, road(path, width, None, thick=110), NOT_SLIPPERY)
    side_rails(name, [lerp(p0, p1, i / 3) for i in range(4)], width / 2 - 16, ends=(False, False))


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
    a.add("eyepiece_spot", s.move(TELESCOPE[0] - 67, y, TELESCOPE[1] + 560), col=False, ao=False)
    c = centre(CHART)
    west = math.degrees(math.atan2(c[0] - x, c[2] - z)) % 360
    rails("terrace_rail", R - 20, y, [gate(180, 304, R - 20), gate(west, 174, R - 20)], (x, z))
    # the grand stairs down to the dial
    top, mid, foot = 4968, 4190, 3135
    flight("stairs_top", (0, y, top), (0, 440, mid), 640, 12, True)
    slab = lambda: box(-400, 330, mid - 300, 400, 440, mid + 4, {"top": "marble", "side": "panel_units", "bottom": "ivory"})
    a.add("landing", slab(), col=False)
    over_camera("landing", slab())
    side_rails("landing", [(0, 440, mid - 4), (0, 440, mid - 296)], 384)
    flight("stairs_low", (0, 440, mid - 296), (0, 2, foot), 640, 13, True)
    # telescope: walk up the barrel
    tx, tz = TELESCOPE
    a.add("telescope_foot", (cylinder(0, y, 0, 270, 24, 12, "ivory") + cylinder(0, y + 24, 0, 200, 24, 12, "ivory")   # low enough to run over: the chart's stairs end here
                             + spin([(130, y + 48), (124, y + 78), (61, y + 130), (61, y + 330), (90, y + 360), (0, y + 370)], 10, "brass")).move(tx, 0, tz))
    pitch, l0, l1 = 19, -520, 1000
    barrel = Mesh()
    seg = [(l0, 100), (l0 + 90, 100), (l0 + 90, 118), (-120, 118), (-120, 140), (420, 140), (420, 165), (l1 - 90, 165), (l1 - 90, 190), (l1, 190)]
    mats = ["brass", "brass", "enamel", "brass", "enamel", "brass", "enamel", "brass", "brass"]
    b8 = spin([(r, t) for t, r in seg], 8, mats, start=22.5, smooth=False)
    b8 += disc(0, l1 - 26, 0, 190, 8, "glass_ball").rot_y(22.5) + Mesh().face(*[(px, l0, pz) for px, pz in reversed(circle(0, 0, 100, 8, start=math.radians(22.5)))], mat="brass")
    barrel = b8.rot_x(-90 + pitch).move(tx, y + 420, tz)          # points at the sun
    barrel = barrel.rot_y(math.degrees(math.atan2(-tx, -tz)) - 180, tx, tz)
    a.add("telescope", barrel, surface=NOT_SLIPPERY)
    a.add("stool", bevel_box(tx - 268, y, tz + 408, 190, 70, 190, 18, {"top": "carpet_plain", "side": "walnut", "bottom": "walnut"}, yaw=7)
          + bevel_box(tx - 262, y + 70, tz + 400, 130, 70, 130, 16, {"top": "carpet_plain", "side": "walnut", "bottom": "walnut"}, yaw=7))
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
    for sx, sz in ((-1110, 6230), (1110, 6230)):                # at the flanks, where they are never between the camera and Mario
        c = spin([(70, y), (95, y + 110), (78, y + 116)], 8, "brass") + disc(0, y + 104, 0, 90, 8, "walnut")
        c += spin([(18, y + 100), (18, y + 160), (92, y + 175), (104, y + 260), (72, y + 400), (0, y + 560)], 7, ["walnut", "cypress", "cypress", "cypress", "cypress"])
        solid("cypress", c.move(x + sx, 0, sz), spin([(98, y), (98, y + 116), (0, y + 330)], 6, "ivory").move(x + sx, 0, sz))
    for sx, sz in ((-600, 7130), (600, 7130)):                  # and low box trees at the back
        c = spin([(62, y), (84, y + 80), (70, y + 84)], 8, "brass") + spin([(60, y + 78), (92, y + 110), (96, y + 150), (62, y + 194), (0, y + 208)], 9, "cypress")
        solid("cypress", c.move(x + sx, 0, sz), spin([(92, y), (92, y + 130), (0, y + 200)], 6, "ivory").move(x + sx, 0, sz))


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
