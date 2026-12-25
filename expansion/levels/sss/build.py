"""18 Sweet, Sweet Summit. blender -b --python expansion/levels/sss/build.py

candy.py paints the textures and the sky, boss.py has the burnt bully, shapes.py has the shapes, world.py builds area 1, slide.py area 2, machines.py the
models that move. NOTES.md has the map."""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "kit")]
from sm64kit import *  # noqa: E402
import candy  # noqa: E402

L = Level("sss")
FAST = "fast" in sys.argv          # no .blend, coarser light: for quick looks

# -- light and air ------------------------------------------------------------------------------------------------
L.sun((-0.42, 0.86, 0.50), color=(0.42, 0.36, 0.27), ambient=(0.76, 0.70, 0.72), ground=(0.70, 0.58, 0.60), ao=0.50, ao_dist=800, shadow=0.55,
      max_edge=760)
L.fog((1.0, 0.80, 0.84), 992, 1000)
L.skybox("sky", candy.sky())

# -- materials ----------------------------------------------------------------------------------------------------
T = {k: f() for k, f in candy.TEXTURES.items()}
for k, im in T.items():
    L.texture(k, im)

GRASS, STONE, SLIP = "SURFACE_NOISE_DEFAULT", "SURFACE_NOT_SLIPPERY", "SURFACE_NOISE_SLIPPERY"


def mat(name, tex=None, tile=420, surface="SURFACE_DEFAULT", **kw):
    return L.material(name, tex=tex or name, tile=tile, surface=surface, **kw)


mat("mint", tile=560, surface=GRASS)
mat("mint_deep", tile=560, surface=GRASS)
mat("crumbs", tile=420, surface=STONE)
mat("cocoa", tile=520, surface=GRASS)
mat("icing_sugar", tile=520, surface=GRASS)
for f in ("vanilla_ice", "strawberry_ice", "mint_ice", "choc_ice"):
    mat(f, tile=460, surface=GRASS)
for f in ("pink", "mint", "choc", "white"):
    mat("ic_" + f, tile=420, surface=GRASS)
    mat("ic_" + f + "_s", tile=460, surface=GRASS)
    mat("drip_" + f, tile=(260, 1), tint=(1.22, 1.18, 1.2), collide=False)
for f in ("sp_vanilla", "sp_choc", "sp_pink"):
    mat(f, tile=430)
mat("cream", tile=380, tint=(1.15, 1.12, 1.12), surface=GRASS)
mat("jam", tile=300)
mat("piping", tile=(112, 1), tint=(1.25, 1.2, 1.2), collide=False)
mat("piping_pink", tile=(112, 1), collide=False)
mat("wafer", tile=360, surface=STONE)
mat("wafer_edge", tile=(300, 240), surface=STONE)
mat("waffle", tile=(300, 300), surface=STONE)
mat("biscuit", tile=430, surface=STONE)
mat("cookie", fit=True, surface=STONE)
mat("biscuit_side", tex="burnt_edge", tile=260, tint=(1.0, 1.0, 1.0), surface=STONE)
L.material("dough", tex="ginger", tile=420, tint=(1.0, .98, .85), surface=STONE)
mat("burnt", tile=520, surface=STONE)
mat("burnt_edge", tile=240, surface=STONE)
mat("ginger", tile=420, surface=STONE)
mat("choc", tile=440, surface=STONE)
mat("strawberry", tile=(150, 150), tint=(1.12, 1.05, 1.05))
L.material("leaf", tint=(.24, .66, .22), two_sided=True, collide=False)
L.material("stem", tint=(.42, .30, .12), collide=False)
L.material("stick", tint=(1.3, 1.26, 1.2), collide=False)
L.material("white", tint=(1, .97, .93))
L.material("dark", tint=(.13, .05, .04), shade=False)
L.material("pinkflat", tint=(1, .42, .62))
mat("cane", tile=(240, 240), tint=(1.25, 1.2, 1.2), collide=False)
mat("cane_solid", tex="cane", tile=(240, 240), tint=(1.25, 1.2, 1.2))
mat("cane_green", tile=(240, 240), tint=(1.25, 1.2, 1.2), collide=False)
for k, c in (("lolly_a", (1, .30, .55)), ("lolly_b", (.2, .68, .92)), ("lolly_c", (.55, .3, .85))):
    mat(k, fit=True, collide=False)
    L.material("rim_" + k[-1], tint=c, collide=False)
mat("mintdisc", fit=True, surface=STONE)
mat("mintdisc_g", fit=True, surface=STONE)
L.material("mint_decal", tex="mintdisc", fit=True, layer="decal", collide=False)
mat("porcelain", tile=700, surface="SURFACE_DEFAULT")
mat("plate_band", tile=(620, 1))
mat("sugar_white", tile=200, tint=(1.4, 1.36, 1.38), surface=STONE)
for c in "rgypo":
    mat("gum_" + c, tile=150, tint=(1.12, 1.1, 1.1))
L.material("cherry", tex=candy.gloss("#e0102c"), envmap=True)
L.material("crown", tex=candy.gloss("#ffb818", "#fffbe0", "#c86a08"), envmap=True, collide=False)
L.material("pearl", tex=candy.gloss("#fff2ee", "#ffffff", "#e0b8cc"), envmap=True, collide=False)
L.material("silver", tint=(.92, .95, 1.05), surface=STONE)
L.material("steel", tex=candy.steel(), fit=True, tint=(1.25, 1.25, 1.25), surface=STONE)
L.material("fudge", tex="fudge", tile=(620, 900), surface="SURFACE_BURNING", scroll=(0, -0.16), fog=True, tint=(1.15, 1.1, 1.05))
L.material("fudge_still", tex="fudge", tile=(700, 700), surface="SURFACE_BURNING", scroll=(0.012, 0.02), tint=(1.15, 1.1, 1.05))
L.material("fudge_fall", tex="fudge", tile=(620, 1100), surface="SURFACE_BURNING", scroll=(0, -0.55), collide=False, two_sided=True)
L.material("milk", tex="milk", tile=520, layer="transparent", alpha=.86, scroll=(.02, .03), collide=False, two_sided=True)
L.material("milk_in", tint=(.97, .74, .81))
L.material("cloud", tex="cloud", layer="transparent", fit=True, shade=False, collide=False, fog=False, two_sided=True)
L.material("gingerman", tex="gingerman", layer="alpha", fit=True, collide=False, two_sided=False)
for f in ("flower", "flower_b"):
    L.material(f, tex=f, layer="alpha", fit=True, collide=False, two_sided=False, foliage=True)
L.material("window", tex=candy.window(), fit=True, collide=False, shade=False)
L.material("door", tex=candy.door(), fit=True, collide=False)
L.material("ovenglow", tex=candy.oven(), fit=True, shade=False, collide=False)
L.material("arrow", tex=candy.arrow(), fit=True, layer="alpha", collide=False, two_sided=True)

import boss  # noqa: E402
import machines  # noqa: E402
import world  # noqa: E402
import slide  # noqa: E402

machines.build(L)
boss.build(L)
world.build(L)
slide.build(L)
L.export(blend=not FAST)

if "stats" in sys.argv:            # triangles per part, to see where the budget goes
    import collections
    import exporter
    for area in L.areas.values():
        before, after = collections.Counter(), collections.Counter()
        tris = exporter.triangles(L, area)
        for t in tris:
            before[t.part.name] += 1
        for t in exporter.subdivide(tris, L.max_edge):
            after[t.part.name] += 1
        solid = {p.name: sum(len(f.pts) - 2 for f in p.mesh.faces) for p in area.parts if p.col}
        print(area.name, sum(before.values()), "->", sum(after.values()))
        for name in sorted(set(after) | set(solid), key=lambda k: -after[k] - 2 * solid.get(k, 0))[:70]:
            print(f"  {name:18} {before[name]:6} -> {after[name]:6}   collision {solid.get(name, 0)}")
