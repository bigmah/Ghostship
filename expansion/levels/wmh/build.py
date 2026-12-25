"""Course 17, Windmill Hollow. blender -b --python expansion/levels/wmh/build.py

plan.py: all places. art.py: textures and sky. land.py: triangulated ground. props.py: things standing on it. inside.py: area 2.
"""
import collections
import math
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "kit"), str(HERE)]
from sm64kit import *  # noqa: E402,F403
import art  # noqa: E402
import texgen as tg  # noqa: E402
import props as H  # noqa: E402
import plan as P  # noqa: E402
from land import GRASS_EDGE, Land, Path, Shadows, contour, inside  # noqa: E402

L = Level("wmh")
L.sun(P.SUN, color=(0.98, 0.70, 0.36), ambient=(0.58, 0.51, 0.70), ground=(0.42, 0.31, 0.36), ao=0.5, ao_dist=700, shadow=0.0, max_edge=1500)
L.fog((0.95, 0.66, 0.45), 989, 1000)
L.skybox("sky", art.sky())

# -- materials ----------------------------------------------------------------------------------------------------
M = L.material
T = {k: L.texture(k, f()) for k, f in art.ALL.items()}
GRASS = dict(surface="SURFACE_NOISE_DEFAULT")
LOOK = dict(collide=False)
CUT = dict(layer="alpha", collide=False)
THIN = dict(surface="SURFACE_NO_CAM_COLLISION")
M("meadow", "meadow", 900, **GRASS)
M("litter", "litter", 900, **GRASS)
M("meadow_close", "meadow", 900, surface="SURFACE_CLOSE_CAMERA")
M("road", "road", (1, 620))
M("dirt", "dirt", 480)
M("soil", "soil", 420, **GRASS)
M("stubble", "stubble", 420, **GRASS)
RIM_REP = {"stubble": 420, "dirt": 210}  # length of one picture along the rim
for k_ in ("dirt", "stubble"):  # the ragged rim of a painted place, see Land.rim()
    M(k_ + "_rim", L.texture(k_ + "_rim", art.rim(k_)), (1, RIM_REP[k_]), clamp=False, layer="transparent_decal", **LOOK)
M("shore", "pebbles", 420, surface="SURFACE_NOT_SLIPPERY")
M("straw", "straw", 420, surface="SURFACE_CLOSE_CAMERA")
for k in range(16):  # the river bed carries Mario along, gently
    M(f"bed{k}", "pebbles", 420, surface="SURFACE_FLOWING_WATER", force=f"0x03{k * 16:02X}", tint=(.62, .66, .72))
M("cliff", "cliff", 1000)
M("drystone", "drystone", 560)
M("fringe", "fringe", (640, 95), **CUT)
M("earthbank", "earthbank", (640, 340))
M("fringe_red", "fringe_red", (620, 200), **CUT)
M("palisade", "palisade", (500, 340))
M("logtips", "logtips", (500, 80), two_sided=True, **CUT)
M("whitestone", "whitestone", (600, 320))
M("fringe_ivy", "fringe_ivy", (560, 170), **CUT)
M("water", "water", 760, layer="transparent", alpha=.80, scroll=(.05, .03), two_sided=True, tint=(1.0, .95, .92), shade=False, **LOOK)
M("shadow", L.texture("shade_edge", art.shade_edge()), fit=True, clamp=True, tint=(.20, .11, .30), layer="transparent_decal", alpha=.44, shade=False, **LOOK)
# stone, wood, metal
M("stone", L.texture("slab", art.slabstone()), 380)
M("cobble", L.texture("cobble", tg.cobble(32, 32, "#a89a94", "#5f5560", 18, 3)), 330)
M("planks", "planks", 330)
M("deck", "planks", 330, surface="SURFACE_NOT_SLIPPERY")
M("deck_close", "planks", 330, surface="SURFACE_CLOSE_CAMERA")
M("gangway", "planks", 330, rot=90, surface="SURFACE_NOT_SLIPPERY")
M("flume_floor", "planks", 330, rot=90, surface="SURFACE_NOT_SLIPPERY", tint=(.7, .72, .8))
M("beam", "gear_wood", 300, tint=(.86, .74, .70))
M("wood", "gear_wood", 260, **THIN)
M("darkwood", "darkwood", 300, tint=(1, .92, .92), **THIN)
M("bark", L.texture("bark", tg.bark(32, 32, "#7c5236", 4)), 240, **THIN)
M("moss", "meadow", 420, tint=(.62, .78, .40), **LOOK)
M("endgrain", "endgrain", fit=True)
M("endgrain_plain", tint=(.86, .66, .46))
M("crate", "crate", fit=True)
M("barrel", "barrel", (1, 1))
M("cartwheel", "cartwheel", fit=True, **CUT)
M("ladder", "ladder", (1, 1), **CUT)
M("redboards", "redboards", 520)
M("silo", "greyboards", 620, tint=(1, .97, .95))
M("boat", "planks", 260, tint=(.62, .82, .95))
M("white", tint=(1.0, .93, .82), **THIN)
M("black", tint=(.07, .04, .09))
M("dark", tint=(.34, .24, .30))
M("iron", tint=(.40, .37, .42), **THIN)
M("brass", L.texture("brass", tg.metal(32, 32, "#d89c30")), 200, tint=(1, .95, .8), shade=False, **LOOK)
M("red", tint=(.86, .22, .16))
M("lamp", "lampface", fit=True, shade=False)
M("embers", L.texture("embers", art.embers()), fit=True, shade=False, **LOOK)
M("round_door", "round_door", fit=True, **LOOK)
M("round_window", "round_window", fit=True, shade=False, **LOOK)
M("apple_gold", tint=(1.0, .78, .22))
M("bread", tint=(.86, .54, .24))
M("bread_dark", tint=(.66, .36, .15))
M("rope", tint=(.84, .66, .42), **LOOK)
M("purple", tint=(.62, .30, .82))
M("leaf", "leaf", fit=True, shade=False, **CUT)
# buildings
M("plaster", "plaster", 520)
M("halftimber", "halftimber", (1, 1))
M("halftimber2", "halftimber", (420, 560))
M("roof_red", "roof_red", 420, surface="SURFACE_NOT_SLIPPERY")
M("roof_barn", "roof_blue", 420, surface="SURFACE_NOT_SLIPPERY", tint=(1, .94, 1))
M("roof_blue", "roof_blue", 420, surface="SURFACE_NOT_SLIPPERY")
M("roof_cap", "roof_red", 420)
M("window", "window", fit=True, shade=False, **LOOK)
M("door", "door", fit=True, **LOOK)
M("barn_door", "barn_door", fit=True, **LOOK)
M("sign", "sign", fit=True, **LOOK)
M("lattice", "lattice", 170, **CUT)
M("fence", "fence", (1, 1), **CUT)
M("ropes", "ropes", (1, 1), **CUT)
M("sailcloth", "sailcloth", (1, 500), **LOOK)
# harvest
M("hay_side", "hay_side", 260)
M("hay_top", "stubble", 300)
M("hay_end", "hay_end", fit=True)
M("sack", "sack", 150)
M("pumpkin", "pumpkin", fit=True)
M("pumpkin_dark", tint=(.72, .34, .10))
M("stem", tint=(.50, .50, .22), **LOOK)
M("straw_plain", "stubble", 160, **LOOK)
M("straw_dark", tint=(.55, .38, .20), **LOOK)
M("patchwork", "patchwork", 210, **LOOK)
M("scareface", "scareface", fit=True, layer="alpha", shade=False, collide=False)
M("corn", "corn", 420)
M("corn_top", "corn", 300, tint=(.9, .8, .6), **LOOK)
M("tassels", "tassels", (330, 112), two_sided=True, foliage=True, **CUT)
# plants
FOL = dict(fit=True, two_sided=True, foliage=True, **CUT)
for k in ("tuft", "reeds", "bush_red", "bush_gold"):
    M(k, k, **FOL)
M("stalks", "stalks", **FOL)
M("lily", "lily", fit=True, **CUT)
M("vine", "vine", 210, two_sided=True, **CUT)
M("treeline", "treeline", (900, 900), two_sided=True, foliage=True, **CUT)
for k in ("tree_orange", "tree_crimson", "tree_gold", "poplar"):
    M(k, k, fit=True, clamp=True, shade=False, layer="alpha", collide=False, tint=(1, .96, .94))
    for x_, alpha_ in (("a", .62), ("b", .26)):  # for lookout.c, when they stand in front of Mario
        M(f"{k}_{x_}", k, fit=True, clamp=True, shade=False, layer="transparent", alpha=alpha_, collide=False, tint=(1, .96, .94))
M("apple_tree", "apple_tree", fit=True, clamp=True, shade=False, layer="alpha", collide=False, tint=(1, .97, .92))
for x_, alpha_ in (("a", .62), ("b", .26)):
    M("apple_tree_" + x_, "apple_tree", fit=True, clamp=True, shade=False, layer="transparent", alpha=alpha_, collide=False, tint=(1, .97, .92))
M("mush_red", "mushcap", (1, 1), **LOOK)
M("mush_gold", "mushcap", (1, 1), tint=(1, .95, .35), **LOOK)
M("mush_stem", tint=(1, .92, .80), **LOOK)
# water
M("falls", "falls", (520, 1000), layer="transparent_late", alpha=.80, scroll=(0, -1.1), two_sided=True, shade=False, tint=(1, .95, .95), **LOOK)
M("strand", "strand", (1, 760), layer="transparent_late", alpha=.95, scroll=(0, -1.7), two_sided=True, shade=False, tint=(1, .97, .95), **LOOK)
M("foam_ring", "foam_ring", fit=True, clamp=True, layer="transparent", alpha=.62, shade=False, tint=(1, .95, .92), **LOOK)
M("puff", "puff", fit=True, clamp=True, layer="transparent", alpha=.55, shade=False, tint=(1, .96, .94), **LOOK)
M("puff_thin", "puff", fit=True, clamp=True, layer="transparent", alpha=.26, shade=False, tint=(1, .96, .94), **LOOK)
M("rill", "water", 200, layer="transparent", alpha=.80, scroll=(0, .75), shade=False, tint=(1, 1, 1), **LOOK)
M("rill_fall", "falls", (200, 420), layer="transparent", alpha=.84, scroll=(0, -1.6), two_sided=True, shade=False, tint=(1, .97, .96), **LOOK)
M("foam", L.texture("foam", art.foam()), fit=True, layer="transparent", alpha=.9, shade=False, two_sided=True, **LOOK)
M("flume_water", "water", 320, layer="transparent", alpha=.85, scroll=(0, .5), shade=False, tint=(1, 1, 1), **LOOK)
M("well_water", "water", 200, tint=(.6, .7, .8), shade=False, **LOOK)
M("pool", L.texture("glow", tg.glow(32, 32, "#ffae48", 1.5)), fit=True, clamp=True, layer="transparent_decal", alpha=.42, shade=False, **LOOK)
M("glow", "glow", fit=True, clamp=True, layer="transparent", alpha=.80, shade=False, two_sided=True, fog=False, **LOOK)
# the balloon
M("wicker", "wicker", 160)
M("balloon", "balloon", (1, 1))
M("balloon_band", tint=(1.0, .74, .26))
M("hat", tint=(.17, .13, .27), **LOOK)
M("burner", L.texture("burner", art.burner()), fit=True, clamp=True, layer="transparent", alpha=.9, shade=False, two_sided=True, fog=False, **LOOK)
# machines and animals
M("canvas", "sack", 240, tint=(1.0, .95, .86), **LOOK)
M("brass_bell", "brass", 120, tint=(1.0, .92, .66), **LOOK)
M("lodge_dark", tint=(.16, .07, .08), shade=False, **LOOK)
M("eye", tint=(1.0, .90, .42), shade=False, **LOOK)
M("lock", "lock", fit=True)
M("pumpkin_flesh", tint=(1.0, .68, .24), **LOOK)
M("crow", tint=(.17, .15, .27), **LOOK)
M("crow_wing", tint=(.11, .10, .20), **LOOK)
M("beak", tint=(1.0, .62, .14), **LOOK)
M("dark_floor", tint=(.34, .24, .30))

a = L.area(1)

# == the land =====================================================================================================
river = Path(P.RIVER, 260)
roads = {k: Path(v, 230) for k, v in P.ROADS.items()}


def shore(x, z):
    """Distance from the water's edge, negative in the water."""
    d = river.near(x, z)[0] - P.SHORE - 30 * math.sin(x / 260 + z / 310) - 26 * math.sin(z / 170 - x / 420)
    for cx, cz, rx, rz in (P.POND, P.POOL):
        q = math.hypot((x - cx) / rx, (z - cz) / rz)
        e = (q - 1) * min(rx, rz) * (1.15 if q > 1 else 1)
        k = max(0.0, 1 - abs(d - e) / 300)
        d = min(d, e) - k * k * 75  # rounded where the river runs in
    return d


def meadow_height(x, z):
    h = 225 + 38 * math.sin(x / 880 + 1.3) * math.cos(z / 1050 + .4) + 26 * math.sin((x + z) / 610 + .7) + 14 * math.cos((x - z) / 370)
    r = max(abs(x) - 6000, abs(z) - 5900, math.hypot(x, z) - 7600)
    h += 170 * smoothstep(0, 1200, r)
    for x0, z0, x1, z1, y, soft in P.PADS:
        d = math.hypot(max(x0 - x, 0, x - x1), max(z0 - z, 0, z - z1))
        h = lerp(y, h, smoothstep(0, soft, d))
    d = math.hypot(x - P.MILL[0], z - P.MILL[1])
    h = lerp(P.BASE_Y, h, smoothstep(3050, 3500, d))
    for k, p in roads.items():
        d, y, _, _ = p.near(x, z)
        h = lerp(y, h, smoothstep(P.ROAD_W[k] / 2 + 30, P.ROAD_W[k] / 2 + 420, d))
    return h


def ground_height(x, z):
    """The cannon stands on a platform of masonry in the river bank; the land comes down to it from the road."""
    h = valley_height(x, z)
    if z > P.CANNON[1]:
        d = math.hypot(max(abs(x - P.CANNON[0] - 80) - 340, 0), max(z - P.CANNON[1] - 240, 0))
        h = lerp(h, P.CANNON[2] - 4, (1 - smoothstep(0, 230, d)) * smoothstep(P.CANNON[1], P.CANNON[1] + 200, z))
    return h


def valley_height(x, z):
    s = shore(x, z)
    if s < 640:
        h = meadow_height(x, z) if s > 0 else 225
        bank = [(-900, -560), (-480, -400), (-190, -190), (0, 4), (130, 70), (270, 118)]
        if s >= 270:
            h = lerp(118, h, smoothstep(270, 640, s)) if h > 118 else h
        else:
            for (s0, y0), (s1, y1) in zip(bank, bank[1:]):
                if s <= s1:
                    h = lerp(y0, y1, max(0, (s - s0) / (s1 - s0)))
                    break
        # the island in the millpond
        for k, p in roads.items():  # roads run up to the bridges on a bank of their own
            d, y, _, _ = p.near(x, z)
            h = lerp(h, y, (1 - smoothstep(P.ROAD_W[k] / 2 + 30, P.ROAD_W[k] / 2 + 260, d)) * smoothstep(50, 150, s))
        r = math.hypot(x - P.POND[0], (z - P.POND[1]) * 1.15)
        return max(h, 130 - .42 * r if r < 260 else 130 - .42 * 260 - .9 * (r - 260))
    return meadow_height(x, z)


land = Land((-8100, -8100, 8100, 8100), ground_height, "meadow", spacing=700, seed=3)

box4 = lambda x0, z0, x1, z1: [(x0, z0), (x0, z1), (x1, z1), (x1, z0)]
rim = Path(P.RIM, 520, closed=True)
side = 1 if inside([tuple(p) for p in rim.p], *(rim.p[0] + rim.right[0] * 50)) else -1
RIM_IN = [tuple(p) for p in rim.p]
RIM_OUT = [tuple(p - n * side * P.crest_offset(math.atan2(*p))) for p, n in zip(rim.p, rim.right)]
WORLD = box4(-8100, -8100, 8100, 8100)


# -- regions, later ones on top
import land as land_module  # noqa: E402
_inside = land_module.inside
land_module.inside = lambda poly, x, z: ~_inside(poly.pts, x, z) if isinstance(poly, Outside) else _inside(poly, x, z)


class Outside(list):
    """The outline of a region that lies outside of it."""
    def __init__(self, pts):
        super().__init__(pts)
        self.pts = pts


def outside(name, pts, height, mat, wall, fringe=True):
    pts = land_module.densify(pts, 640)
    land.regions.append(land_module.Region(name, Outside(pts), height, mat, wall, fringe))


outside("rim", RIM_IN, P.rim_height, "litter", "cliff")
outside("crest", RIM_OUT, P.crest_height, "litter", "cliff")
land.region("shelf", P.SHELF, P.SHELF_Y, "meadow_close", "cliff")
SPRING_Y = P.crest_height(P.FALLS_X, -7200) - 110
land.region("spring", box4(P.FALLS_X - 290, -8100, P.FALLS_X + 290, -7050), SPRING_Y, "shore", "cliff")
# every terrace has a face of its own: field stones, a cut bank of red earth, a palisade, whitewash
RING_FACES = [("drystone", GRASS_EDGE), ("earthbank", (("fringe_red", -196, 3, 4, 196, 7),)), ("palisade", (("logtips", -5, 76, 1, 78, 3),)), ("whitestone", (("fringe_ivy", -166, 3, 4, 166, 7),))]
for i, (r, y) in enumerate(P.TERRACES):
    land.region(f"terrace{i}", P.terrace(i), y, "meadow", *RING_FACES[i], longest=420, foot=P.ramp_low(i))
for i, (_, a0, a1, a2) in enumerate(P.RAMPS):
    land.region(f"ramp{i}", P.ramp_poly(i, a0, a2), P.ramp_height(i), "dirt", *RING_FACES[i], longest=420, foot=P.ramp_low(i))
for k, (i, deg, w, d) in P.NOOKS.items():
    land.region("nook_" + k, P.nook(i, deg, w, d), P.ramp_low(i), "cobble", "drystone", bare=True)
# exactly level, or the bob-omb slides off it into the river
land.region("bastion", box4(P.CANNON[0] - 260, P.CANNON[1] - 230, P.CANNON[0] + 420, P.CANNON[1] + 240), P.CANNON[2], "meadow_close", "drystone")
land.region("cannon", box4(P.CANNON[0] - 100, P.CANNON[1] - 100, P.CANNON[0] + 100, P.CANNON[1] + 100), P.CANNON[2] - 345, "dark_floor", "drystone", False)
land.region("race", box4(*P.RACE), -430, "shore", "drystone", False)
land.line([(P.RACE[0], P.RACE_STILL), (P.RACE[2], P.RACE_STILL)])
x0, z0, x1, z1 = P.WATERMILL
land.region("millyard", box4(x0, z0 - 60, x1 + 60, z1 + 60), 215, "dirt", "drystone", False)

# -- paint
SHORE_LINES = {}
for d in (130, -190):
    SHORE_LINES[d] = contour(lambda x, z: shore(x, z) - d, -7600, -7300, 7600, 7300, 110, 26, 520)
    for pts, closed in SHORE_LINES[d]:
        land.line(pts, closed)
for x, z, r in ((P.POND[0], P.POND[1], 250),):
    land.line(circle(x, z, r, 10, r / 1.15), True)

blob = lambda cx, cz, rx, rz, n=14, k=1.0: [(cx + rx * (1 + .13 * math.sin(3 * t + k) + .07 * math.sin(5 * t + 2 * k)) * math.sin(t),
                                             cz + rz * (1 + .13 * math.sin(3 * t + k) + .07 * math.sin(5 * t + 2 * k)) * math.cos(t)) for t in (TAU * i / n for i in range(n))]
GROVES = [blob(-4300, 6050, 1900, 620, 18, 1), blob(1600, -5900, 1500, 600, 16, 2), blob(-1900, -5700, 700, 900, 12, 3), blob(3300, 5700, 1100, 520, 14, 1.6),
          blob(6100, 5000, 560, 700, 12, .5), blob(-6450, 2450, 420, 560, 10, 2.2), blob(6250, 700, 560, 760, 12, 4)]
for g in GROVES:
    land.paint(g, "litter", over=("base",))
def wavy(poly, k, step=170):
    """Closed outline with its corners rounded and swinging in and out by k."""
    p_ = Path(poly, step, closed=True)
    return [tuple(q + r * k * (math.sin(s / 190) + .6 * math.sin(s / 83 + 2))) for q, r, s in zip(p_.p, p_.right, p_.s)]


FIELD = wavy([(1750, 3650), (2500, 3100), (3020, 2740), (3220, 3300), (3240, 4000), (2400, 4480), (1750, 4300)], 26)
RIMS = [(FIELD, "stubble")]
land.paint(FIELD, "stubble", over=("base",))
land.paint(box4(P.PATCH[0] - P.PATCH[2], P.PATCH[1] - P.PATCH[3], P.PATCH[0] + P.PATCH[2], P.PATCH[1] + P.PATCH[3]), "soil", over=("base",), longest=700)
mx, mz, cell, n = P.MAZE
land.paint(box4(mx, mz, mx + n * cell, mz + n * cell), "straw", over=("base",), longest=700)
YARD = blob(5250, 1700, 900, 420, 28)
land.paint(YARD, "dirt", over=("base",))
RIMS.append((YARD, "dirt"))


def road_uv(p, w):
    def uv(pts):
        q = [p.near(x, z) for x, _, z in pts]
        return [(min(.985, max(.015, .5 + o / w)), s) for _, _, s, o in q]
    return uv


for k, p in roads.items():
    land.paint(p.strip(P.ROAD_W[k]), "road", road_uv(p, P.ROAD_W[k]), over=("base",))
# where roads meet, their grassy edges would run across each other: a trodden round place covers that
for x_, z_, r_ in ((490, 5745, 390), (590, 1900, 300), (-3385, -2130, 270), (-3345, 40, 270), (3370, -120, 280)):
    RIMS.append(([(x_ + r_ * math.sin(TAU * i / 18), z_ + r_ * math.cos(TAU * i / 18)) for i in range(18)], "dirt"))
    land.paint(RIMS[-1][0], "dirt", over=("base",))

land.build()
floors = land.floors()
walls, fringe = land.walls()


def nearest_dir(x, z):
    i = int(((river.p - (x, z)) ** 2).sum(1).argmin())
    d = river.p[min(i + 1, len(river.p) - 1)] - river.p[max(i - 1, 0)]
    return round(math.atan2(d[0], d[1]) / TAU * 16) % 16


for f in floors.faces:  # what lies under water or at its edge
    c = [sum(p[i] for p in f.pts) / 3 for i in range(3)]
    s = shore(c[0], c[2]) if c[1] < 300 else 999
    if f.mat in ("meadow", "litter") and s < 130 and c[1] < 200 or f.mat == "shore":
        f.mat = "shore" if s > -200 or c[1] < -500 or math.hypot((c[0] - P.POND[0]) / P.POND[2], (c[2] - P.POND[1]) / P.POND[3]) < 1.05 else f"bed{nearest_dir(c[0], c[2])}"
        if P.RACE[0] < c[0] < P.RACE[2] and P.RACE_STILL < c[2] < P.RACE[3]:
            f.mat = "shore"
        f.uv = None


def tint(p):
    """Large soft patches, so that the meadow isn't one colour; darker and bluer under water."""
    x, y, z = p
    n = .5 + .28 * math.sin(x / 430 + 1.7 * math.sin(z / 610)) + .22 * math.sin(z / 390 + 1.3 * math.sin(x / 520 + 2))
    r, g, b = lerp((.90, .80, .78), (1.0, 1.0, .92), n)
    if y < 0:
        k = min(1, -y / 330)
        return (r * lerp(.95, .45, k), g * lerp(.95, .62, k), b * lerp(1, .78, k))
    return (r, g, b)


floors = floors.paint(col=tint)
a.add("land", floors)
rims = Mesh()
for pts, m_ in RIMS:
    rims += land_module.rim(floors, pts, 190, m_ + "_rim", {"meadow", "litter", "dirt", "stubble", "road"}, RIM_REP[m_])
a.add("rims", rims.paint(col=tint), col=False, ao=False, max_edge=1e9)
def wet(p):
    """The rock behind the waterfall is dark and wet."""
    k = max(0, 1 - abs(p[0] - P.FALLS_X) / 620) * smoothstep(-6300, -6480, p[2]) * (1 - smoothstep(SPRING_Y - 60, SPRING_Y + 200, p[1]))
    return lerp((1.0, 1.0, 1.0), (.50, .56, .72), min(1, 1.6 * k))


a.add("walls", walls.paint(col=wet))
a.add("fringe", fringe, col=False, ao=False)

# -- water: one sheet at y = 0, laid out wherever ground nearby dips below it
lid = Mesh()
low = [p for f in floors.faces for p in f.pts if p[1] < 0]
S = 900
cells = {(math.floor((x + dx) / S), math.floor((z + dz) / S)) for x, _, z in low for dx in (-60, 60) for dz in (-60, 60)}
for i, k in cells:
    lid += quad((i * S, 0, k * S + S), (i * S + S, 0, k * S + S), (i * S + S, 0, k * S), (i * S, 0, k * S), "water")
a.add("water", lid, col=False, ao=False, max_edge=1e9)
a.water(-8100, -8100, 8100, 8100, 0)
a.water_boxes[0] = (0, -8100, -8100, 8100, 8100, 0)

exec(compile((HERE / "things.py").read_text(), str(HERE / "things.py"), "exec"))
exec(compile((HERE / "inside.py").read_text(), str(HERE / "inside.py"), "exec"))
exec(compile((HERE / "machines.py").read_text(), str(HERE / "machines.py"), "exec"))
exec(compile((HERE / "populate.py").read_text(), str(HERE / "populate.py"), "exec"))

import exporter  # noqa: E402
_bake = exporter.bake


def bake(level, group, tris):
    """Inside the windmill there is no sun, only what comes through the windows and from the lamps."""
    if group is not b:
        return _bake(level, group, tris)
    keep = dict(vars(level))
    level.sun((0, 1, 0), color=(0, 0, 0), ambient=(.50, .40, .42), ground=(.40, .31, .33), ao=.55, ao_dist=600)
    _bake(level, group, tris)
    vars(level).update(keep)


exporter.bake = bake


def census(area):
    """How many triangles each part costs (seen / after cutting for the light / solid)."""
    raw = exporter.triangles(L, area)
    n0, n1, n2 = (collections.Counter() for _ in range(3))
    for t in raw:
        n0[t.part.name] += 1
    for t in exporter.subdivide(raw, L.max_edge):
        n1[t.part.name] += 1
    for p in area.parts:
        if p.col:
            n2[p.name] = sum(len(f.pts) - 2 for f in p.mesh.faces if p.surface or L.materials[f.mat]["collide"])
    for k, v in sorted(n1.items(), key=lambda q: -q[1]) + [(k, 0) for k in n2 if k not in n1]:
        print(f"  {k:22}{n0[k]:7}{v:7}{n2[k]:7}")
    print(f"  {'':22}{sum(n0.values()):7}{sum(n1.values()):7}{sum(n2.values()):7}")


if "--census" in sys.argv:
    census(a)
    census(b)
a.camera("CAMERA_MODE_RADIAL", focus=(P.MILL[0], 0, P.MILL[1]), far=25000).sky("sky")
L.export()
