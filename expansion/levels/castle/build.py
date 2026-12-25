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
import textures as tx  # noqa: E402
import cellar  # noqa: E402
import conservatory  # noqa: E402
import gallery  # noqa: E402
import kitchen  # noqa: E402
import nursery  # noqa: E402
import observatory  # noqa: E402
from shell import *  # noqa: E402,F403

L = Level("wing", folder="castle_inside", source="castle")
L.paintings, L.nodes, L.exits = [], {}, []
L.sun((0.3, 1, 0.2), color=(0, 0, 0), ambient=(0.56, 0.56, 0.58), ground=(0.40, 0.39, 0.42), ao=0.5, ao_dist=420, max_edge=300)
for part in (gallery, nursery, conservatory, kitchen, observatory, cellar):
    part.materials(L)
    part.models(L)

# area 4 ------------------------------------------------------------------------------------------------------------
a = L.area(4)
walls = gallery.build(L, a)
THRESHOLDS = {20: (1, 2), 21: (1, 3), 22: (1, 4)}  # floors below the doors: both rooms are drawn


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
    a.room(THRESHOLDS[room][1], sees=(room,))  # the jambs around the closed door
a.room(1, sees=tuple(THRESHOLDS))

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
observatory.build(L, b)
cellar.build(L, c)
for area, z in ((b, 1400), (c, 1500)):
    area.add("back", slab([-230, 230], [z, z + 420], 0, "hexstone") + Wall(0, z + 420, 180, 460).mesh([(-30, 420, "brick")]), room=1)

# doors
a.obj("MODEL_CASTLE_DOOR_0_STARS", "bhvDoorWarp", (0, 0, gallery.SOUTH + 40), 180, "0x00000000", note="to the lobby")
a.obj("MODEL_CASTLE_DOOR_0_STARS", "bhvDoor", (gallery.X + 51, 0, gallery.NURSERY_Z), 90, "0x00000000", note="nursery")
a.obj("MODEL_WING_DOOR_5_STARS", "bhvDoor", (0, 0, gallery.NORTH - 51), 180, "0x05000000", note="conservatory")
a.obj("MODEL_WING_DOOR_10_STARS", "bhvDoor", (gallery.X + 51, 0, gallery.KITCHEN_Z), 90, "0x0A000000", note="kitchen")
b.obj("MODEL_CASTLE_DOOR_0_STARS", "bhvDoorWarp", (0, 0, 1440), 180, "0x00000000", note="to the second floor")
c.obj("MODEL_CASTLE_DOOR_0_STARS", "bhvDoorWarp", (0, 0, 1540), 180, "0x00000000", note="to the basement")

# There's no floor outside the rooms, on purpose: as in the original castle that is what holds Mario when he slips into a wall.
box_ = lambda x0, x1, z0, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
OUTLINES = [(a, 1, box_(-gallery.X, gallery.X, gallery.NORTH, gallery.SOUTH)), (a, 2, box_(nursery.X0, nursery.X1, nursery.Z0, nursery.Z1)),
            (a, 3, box_(-conservatory.X, conservatory.X, conservatory.N, conservatory.S)), (a, 4, box_(kitchen.X0, kitchen.X1, kitchen.Z0, kitchen.Z1)),
            (b, 1, observatory.OUTLINE), (c, 1, box_(-cellar.X, cellar.X, -cellar.Z, cellar.Z)),
            (a, 2, box_(nursery.BACK_X0, nursery.BACK_X1, nursery.Z0, nursery.Z1)), (c, 1, box_(cellar.DEN[1], cellar.DEN[0], *cellar.DEN[2:]))]  # the two dens
for area, room, outline in OUTLINES:
    trim(area, room, outline)
for area in (a, b, c):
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

for n in (5, 10, 15, 35):  # the emblem on a door, in the door model's own space (a quarter of the size)
    L.material(f"sign_{n}", tex=tx.star_sign(str(n)), fit=True, layer="alpha", collide=False)
    m = L.model(f"door_sign_{n}", lit=True)
    q = [(141, 550, 64), (441, 550, 64), (441, 850, 64), (141, 850, 64)]
    m.add("front", Mesh().face(*q, mat=f"sign_{n}", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]))
    m.add("back", Mesh().face(*[(p[0], p[1], -64) for p in (q[1], q[0], q[3], q[2])], mat=f"sign_{n}", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]))

# Light under the doors in the original rooms, in front of a door that faces +z; the object stands in its middle, 40 behind the wall
for name, near, far, reach in (("moonlight", (0.86, 0.95, 1.0), (0.45, 0.60, 1.0), 270), ("starlight", (1.0, 0.92, 0.62), (0.80, 0.62, 1.0), 220), ("emberlight", (1.0, 0.72, 0.34), (1.0, 0.42, 0.16), 230)):
    L.material(f"spill_{name}", tex=tx.door_spill(near, far), fit=True, layer="transparent", shade=False, collide=False)
    m = Mesh()
    rows = [(8, 72, 0.0), (44, 76, 0.13), (150, 104, 0.5), (reach + 40, 140, 1.0)]  # distance from the door, half width, place in the picture
    for (z0, w0, v0), (z1, w1, v1) in zip(rows, rows[1:]):
        m.face((-w1, 5, z1), (w1, 5, z1), (w0, 5, z0), (-w0, 5, z0), mat=f"spill_{name}", uv=[(0, v1), (1, v1), (1, v0), (0, v0)])
    L.model(name, cull=600).add("spill", m, col=False, ao=False)
L.material("steps", tex=tx.shadow_blot(), fit=True, layer="transparent", shade=False, collide=False)
L.material("ring", tex=tx.water_ring(), fit=True, layer="transparent", shade=False, collide=False)
L.model("water_ring", cull=200).add("ring", Mesh().face((-50, 0, 50), (50, 0, 50), (50, 0, -50), (-50, 0, -50), mat="ring", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]), col=False, ao=False)
L.model("stove_glow", cull=400).add("glow", Mesh().face((-190, 0, 230), (190, 0, 230), (190, 0, -40), (-190, 0, -40), mat="fire_glow", uv=[(0, 0.1), (1, 0.1), (1, 0.62), (0, 0.62)]), col=False, ao=False)
L.model("spark", cull=100, billboard=True).add("spark", Mesh().face((-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0), mat="fire_glow", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]), col=False, ao=False)
L.model("footsteps", cull=300).add("shadow", Mesh().face((-34, 7, 150), (34, 7, 150), (22, 7, 8), (-22, 7, 8), mat="steps", uv=[(0, 1), (1, 1), (1, 0), (0, 0)]), col=False, ao=False)

# models of the objects: name -> MODEL_WING_<NAME>, ids in wing_objects.h
OWN = [n for n in L.models if not n.startswith(("stub_", "door_sign_"))]
L.c("static const LevelScript wing_object_models[] = {\n" + "\n".join(f"    LOAD_MODEL_FROM_GEO(/*model*/ MODEL_WING_{n.upper()}, /*geo*/ wing_{n}_geo)," for n in OWN) + "\n    RETURN(),\n};\n")

# A file that has just been loaded is in act 0: only the mask 0x1F means "always" (ALL_ACTS is 0x3F and places nothing then).
for area in (a, b, c):
    for o in area.objects:
        o["acts"] = "ALL_ACTS_MACRO"

# level script fragments and tables ----------------------------------------------------------------------------------
for i, lines in L.nodes.items():
    L.c(f"static const LevelScript wing_area_{i}_nodes[] = {{\n    " + "\n    ".join(lines) + "\n    RETURN(),\n};\n")
L.c("#define WING_PAINTINGS(X) \\\n" + " \\\n".join(f"    X({p}, {y:.0f}.0f, {px:.1f}f, {py:.1f}f, {pz:.1f}f, {s:.0f}.0f)" for p, y, px, py, pz, s in sorted(L.paintings)) + "\n")
L.c("static const struct { s16 level, area, node; } sWingExits[] = {\n" + "\n".join(f"    {{ {l}, {ar}, 0x{n:02X} }}," for l, ar, n in L.exits) + "\n};\n")
L.export()
