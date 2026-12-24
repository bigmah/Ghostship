"""The Forgotten Wing: areas 4, 5 and 6 of the castle, and what's seen behind the doors that lead there.

    blender -b --python expansion/levels/castle/build.py            # writes levels/castle_inside/wing_assets.inc.c
    python3 expansion/levels/castle/doorways.py                     # the holes in the original walls
    blender -b --python expansion/levels/castle/paintings.py        # the five pictures
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "kit")]
from sm64kit import *  # noqa: E402,F403
import texgen as tg  # noqa: E402
import conservatory  # noqa: E402
import gallery  # noqa: E402
import kitchen  # noqa: E402
import nursery  # noqa: E402
from shell import *  # noqa: E402,F403

L = Level("wing", folder="castle_inside", source="castle")
L.paintings, L.nodes, L.exits = [], {}, []
L.sun((0.3, 1, 0.2), color=(0, 0, 0), ambient=(0.56, 0.56, 0.58), ground=(0.40, 0.39, 0.42), ao=0.5, ao_dist=420, max_edge=300)
for part in (gallery, nursery, conservatory, kitchen):
    part.materials(L)
    part.models(L)

# area 4 ------------------------------------------------------------------------------------------------------------
a = L.area(4)
walls = gallery.build(L, a)
THRESHOLDS = {20: (1, 2), 21: (1, 3), 22: (1, 4)}  # floors below the doors: both rooms are drawn


def placeholder(area, index, name, wall_bands, x0, z0, x1, z1, h, door, pic, *painting):
    """An empty room, until it has its own module."""
    r = Room(L, area, index)
    sides = {"south": Wall((x0 + x1) / 2, z1, 180, x1 - x0), "north": Wall((x0 + x1) / 2, z0, 0, x1 - x0),
             "west": Wall(x0, (z0 + z1) / 2, 90, z1 - z0), "east": Wall(x1, (z0 + z1) / 2, 270, z1 - z0)}
    sides[door].door()
    sides[pic].painting()
    for n, w in sides.items():
        r.add(n, w.mesh(wall_bands + [(512, h, "clouds")], ys=(256,)))
    w = sides[pic]
    c = [w.at(u, 0, o) for u in (-307, 307) for o in (0, 102)]
    fx, fz = [p[0] for p in c], [p[2] for p in c]
    inside = lambda x, z: min(fx) < x < max(fx) and min(fz) < z < max(fz)
    r.add("floor", slab([x0, x1, *fx], [z0, z1, *fz], 0, "checker", skip=inside))
    r.add("ceiling", slab([x0, x1], [z0, z1], h, "wood", up=False))
    r.painting(w, *painting, floor_mat="checker")
    return sides


ROOMS4 = [
    (20, walls["east"], gallery.NURSERY_Z - (gallery.SOUTH + gallery.NORTH) / 2,
     nursery.build(L, a)["door"], "beadboard"),
    (22, walls["east"], gallery.KITCHEN_Z - (gallery.SOUTH + gallery.NORTH) / 2,
     kitchen.build(L, a)["door"], "delft"),
    (21, walls["north"], 0,
     conservatory.build(L, a)["door"], "garden_stone"),
]
for room, wall, u, inner, mat in ROOMS4:
    a.add(f"doorway_{room}", doorway(wall, u, mat, "checker"), room=room)
    a.room(room, sees=THRESHOLDS[room])

# the vestibule behind the door to the lobby: Mario walks in here on the way out
s = walls["south"]
vest = Room(L, a, 1, (1, 1, 1))
vest.add("lobby_reveal", doorway(s, 0, "hills", "carpet"))
for n, w in (("l", Wall(-230, gallery.SOUTH + 102 + 210, 90, 420)), ("r", Wall(230, gallery.SOUTH + 102 + 210, 270, 420)), ("b", Wall(0, gallery.SOUTH + 522, 180, 460))):
    vest.add("lobby_" + n, w.mesh([(-30, 420, "hills")]))
vest.add("lobby_floor", slab([-230, 230], [gallery.SOUTH + 102, gallery.SOUTH + 522], 0, "carpet"))
vest.add("lobby_ceiling", slab([-230, 230], [gallery.SOUTH + 102, gallery.SOUTH + 522], 420, "clouds", up=False))

# areas 5 and 6 -----------------------------------------------------------------------------------------------------
b, c = L.area(5), L.area(6)
placeholder(b, 1, "observatory", [(-30, 512, "cloud_brick")], -1400, -1400, 1400, 1400, 1200, "south", "north", 3, 0x32, 0x64, 0x1F, "LEVEL_SLO")
placeholder(c, 1, "cellar", [(-30, 512, "brick")], -1100, -1500, 1100, 1500, 900, "south", "north", 4, 0x32, 0x64, 0x1F, "LEVEL_MNC")
for area, z in ((b, 1400), (c, 1500)):
    area.add("back", slab([-230, 230], [z, z + 420], 0, "hexstone") + Wall(0, z + 420, 180, 460).mesh([(-30, 420, "brick")]), room=1)

# doors
a.obj("MODEL_CASTLE_DOOR_0_STARS", "bhvDoorWarp", (0, 0, gallery.SOUTH + 40), 180, "0x00000000", note="to the lobby")
a.obj("MODEL_CASTLE_DOOR_0_STARS", "bhvDoor", (gallery.X + 51, 0, gallery.NURSERY_Z), 90, "0x00000000", note="nursery")
a.obj("MODEL_WING_DOOR_5_STARS", "bhvDoor", (0, 0, gallery.NORTH - 51), 180, "0x05000000", note="conservatory")
a.obj("MODEL_WING_DOOR_10_STARS", "bhvDoor", (gallery.X + 51, 0, gallery.KITCHEN_Z), 90, "0x0A000000", note="kitchen")
b.obj("MODEL_CASTLE_DOOR_0_STARS", "bhvDoorWarp", (0, 0, 1440), 180, "0x00000000", note="to the second floor")
c.obj("MODEL_CASTLE_DOOR_0_STARS", "bhvDoorWarp", (0, 0, 1540), 180, "0x00000000", note="to the basement")

for area in (a, b, c):
    area.collision("void", quad((-8191, -3000, 8191), (8191, -3000, 8191), (8191, -3000, -8191), (-8191, -3000, -8191)), "SURFACE_DEATH_PLANE")
    area.camera("CAMERA_MODE_CLOSE", near=50, far=9000, fov=64).sky((0, 0, 0))

# what's seen through the doors of the original rooms ----------------------------------------------------------------
def stub(name, at, yaw, floor_y, wall_mat, floor_mat, ceiling_mat, mood):
    m, z0, z1 = L.model("stub_" + name), -80, -400
    w = Mesh() + Wall(-230, (z0 + z1) / 2, 90, z0 - z1).mesh([(0, 400, wall_mat)], bottom=0) + Wall(230, (z0 + z1) / 2, 270, z0 - z1).mesh([(0, 400, wall_mat)], bottom=0) \
        + Wall(0, z1, 0, 460).mesh([(0, 400, wall_mat)], bottom=0) + slab([-230, -77, 77, 230], [z1, z0], 0, floor_mat) + slab([-77, 77], [z0, 0], 0, floor_mat) \
        + slab([-230, 230], [z1, z0], 400, ceiling_mat, up=False)
    m.add("stub", tint(w, mood).rot_y(yaw).move(at[0], floor_y, at[1]))
    return m


stub("lobby", (-2072, 999), 135, 0, "hills", "carpet", "vault", (0.55, 0.66, 0.95))
stub("upstairs", (-2432, 938), 60, 1203, "wood", "carpet", "wood", (0.7, 0.75, 1.0))
stub("basement", (-814, 2816), 180, -1279, "brick", "hexstone", "brick", (0.8, 0.62, 0.45))

L.material("sign_5", tex=__import__("textures").star_sign("5"), fit=True, layer="alpha", collide=False)
L.material("sign_10", tex=__import__("textures").star_sign("10"), fit=True, layer="alpha", collide=False)
for n in (5, 10):  # the emblem on a door, in the door model's own space (a quarter of the size)
    m = L.model(f"door_sign_{n}", lit=True)
    q = [(141, 550, 64), (441, 550, 64), (441, 850, 64), (141, 850, 64)]
    m.add("front", Mesh().face(*q, mat=f"sign_{n}", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]))
    m.add("back", Mesh().face(*[(p[0], p[1], -64) for p in (q[1], q[0], q[3], q[2])], mat=f"sign_{n}", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]))

# models of the objects: name -> MODEL_WING_<NAME>, ids in wing_objects.h
OWN = [n for n in L.models if not n.startswith(("stub_", "door_sign_"))]
L.c("static const LevelScript wing_object_models[] = {\n" + "\n".join(f"    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_WING_{n.upper()}, /*geo*/ wing_{n}_geo)," for n in OWN) + "\n    RETURN(),\n};\n")

# level script fragments and tables ----------------------------------------------------------------------------------
for i, lines in L.nodes.items():
    L.c(f"static const LevelScript wing_area_{i}_nodes[] = {{\n    " + "\n    ".join(lines) + "\n    RETURN(),\n};\n")
L.c("#define WING_PAINTINGS(X) \\\n" + " \\\n".join(f"    X({p}, {y:.0f}.0f, {px:.1f}f, {py:.1f}f, {pz:.1f}f, {s:.0f}.0f)" for p, y, px, py, pz, s in sorted(L.paintings)) + "\n")
L.c("static const struct { s16 level, area, node; } sWingExits[] = {\n" + "\n".join(f"    {{ {l}, {ar}, 0x{n:02X} }}," for l, ar, n in L.exits) + "\n};\n")
L.export()
