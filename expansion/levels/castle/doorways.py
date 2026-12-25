#!/usr/bin/env python3
"""Cuts 154 x 256 doorways into three blank walls of the original castle: python3 expansion/levels/castle/doorways.py
Writes levels/castle_inside/wing_doorways.inc.c, which is included by wing.c.

Every wall here is a rectangle of two triangles in one display list. The game drops those two triangles when the castle
loads and draws the same wall with a hole instead, with the original's texture, texture coordinates and light, so
nothing changes around the door. What is seen behind the open door (the "stub") is a kit model from build.py.
The original wall collision stays: Mario is stopped 50 in front of it, close enough to touch the door 40 behind it.
"""
import math
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[3] / "levels" / "castle_inside" / "wing_doorways.inc.c"
WIDTH, HEIGHT = 154, 256
DOOR_DEPTH = 40       # door plane behind the wall's face
WALL = 80             # thickness of the wall: length of the reveal
FLOOR = (160, -10, 260)  # extra floor: half width, from, to (behind the face)

# corners: (x, y, z, s, t) of the wall's rectangle; normals at its ends; tris: the two triangle commands in the child list;
# end: the index of the parent list's G_ENDDL; centre: of the door on the wall's face
WALLS = {
    "lobby": dict(area=1, room=1, node=0x40, dest=(4, 0x00), stars=0, light="MOONLIGHT", centre=(-2072, 999), floor=0, top=512, tex="inside_09000000",
                  size=(64, 32), a=(-1535, 1536, -2076, (32, 0, -122), (41, 0, -119)), b=(-3071, 0, 2012, (89, 0, -89), (117, 0, -48)),
                  t=(990, 0), child="0702A548", tris=(21, 22), parent="0702A650", end=21),
    "upstairs": dict(area=2, room=2, node=0x40, dest=(5, 0x00), stars=35, light="STARLIGHT", centre=(-2432, 938), floor=1203, top=2022, tex="inside_0900B800",
                     size=(64, 32), a=(-2644, 1305, 11720, (109, 0, 63), (109, 0, 63)), b=(-2226, 581, 10912, (109, 0, 63), (109, 0, 63)),
                     t=(990, 0), child="07042DC8", tris=(36, 37), parent="07043028", end=34),
    "basement": dict(area=3, room=1, node=0x40, dest=(6, 0x00), stars=15, light="EMBERLIGHT", centre=(-814, 2816), floor=-1279, top=-357, tex="inside_09003000",
                     size=(32, 32), a=(-50, 2816, -5140, (0, 0, -127), (0, 0, -127)), b=(-1177, 2816, 6100, (0, 0, -127), (0, 0, -127)),
                     t=(5076, -4120), child="0705D550", tris=(26, 38), parent="0705E088", end=29),
}


def lerp(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k


def build(name, w):
    """a is the left end as seen from the room."""
    (ax, az, as_, an0, an1), (bx, bz, bs, bn0, bn1) = w["a"], w["b"]
    length = math.hypot(bx - ax, bz - az)
    t = ((bx - ax) / length, (bz - az) / length)          # to the right, seen from the room
    n = (-t[1], t[0])                                     # out of the wall into the room
    y0, y1 = w["floor"], w["top"]
    uc = (w["centre"][0] - ax) * t[0] + (w["centre"][1] - az) * t[1]
    per_unit = abs(bs - as_) / length, abs(w["t"][1] - w["t"][0]) / (y1 - y0)
    quads = []

    def face(u, y):
        k, v = u / length, (y - y0) / (y1 - y0)
        return (ax + t[0] * u, y, az + t[1] * u, lerp(as_, bs, k), lerp(w["t"][0], w["t"][1], v), lerp(lerp(an0, bn0, k), lerp(an1, bn1, k), v))

    def strip(u0, u1, lo, hi):
        quads.append([face(u0, lo), face(u1, lo), face(u1, hi), face(u0, hi)])

    def inner(u, y, d):
        return ax + t[0] * u - n[0] * d, y, az + t[1] * u - n[1] * d

    l, r, top = uc - WIDTH / 2, uc + WIDTH / 2, y0 + HEIGHT
    strip(0, l, y0, y1)
    strip(r, length, y0, y1)
    strip(l, r, top, y1)
    su, sv = per_unit
    towards_r, towards_l = (t[0] * 127, 0, t[1] * 127), (-t[0] * 127, 0, -t[1] * 127)
    quads.append([inner(l, y0, 0) + (0, 990, towards_r), inner(l, y0, WALL) + (WALL * su, 990, towards_r),
                  inner(l, top, WALL) + (WALL * su, 990 - HEIGHT * sv, towards_r), inner(l, top, 0) + (0, 990 - HEIGHT * sv, towards_r)][::-1])
    quads.append([inner(r, y0, 0) + (0, 990, towards_l), inner(r, y0, WALL) + (WALL * su, 990, towards_l),
                  inner(r, top, WALL) + (WALL * su, 990 - HEIGHT * sv, towards_l), inner(r, top, 0) + (0, 990 - HEIGHT * sv, towards_l)])
    down = (0, -127, 0)
    quads.append([inner(l, top, 0) + (0, 0, down), inner(r, top, 0) + (WIDTH * su, 0, down),
                  inner(r, top, WALL) + (WIDTH * su, WALL * sv, down), inner(l, top, WALL) + (0, WALL * sv, down)][::-1])
    out = []
    for q in quads:  # keep the texture coordinates small, and check the winding against the normals
        for k in (3, 4):
            step = (w["size"][k - 3]) * 32 * 2
            base = min(v[k] for v in q) // step * step
            q[:] = [v[:k] + (v[k] - base,) + v[k + 1:] for v in q]
        a, b, c = (q[i][:3] for i in (0, 1, 2))
        e, f = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        cross = (e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0])
        if sum(cross[i] * q[0][5][i] for i in range(3)) < 0:
            q.reverse()
        out += [f"    {{{{{{ {v[0]:.1f}f, {v[1]:.0f}, {v[2]:.1f}f }}, 0, {{ {round(v[3])}, {round(v[4])} }}, "
                f"{{ {', '.join(str(round(x) & 0xFF) for x in v[5])}, 255 }}}}}}," for v in q]
    door = inner(uc, y0, DOOR_DEPTH)
    half, d0, d1 = FLOOR
    floor = [inner(uc - half, y0, d0), inner(uc - half, y0, d1), inner(uc + half, y0, d1), inner(uc + half, y0, d0)]
    if (floor[1][2] - floor[0][2]) * (floor[2][0] - floor[1][0]) - (floor[1][0] - floor[0][0]) * (floor[2][2] - floor[1][2]) < 0:
        floor.reverse()
    return out, len(quads), door, math.degrees(math.atan2(-n[0], -n[1])), floor


def main():
    c = ["// Generated by expansion/levels/castle/doorways.py. Don't edit: change that file and run it again.\n",
         "static const Lights1 wing_doorway_light = gdSPDefLights1(0x5F, 0x5F, 0x5F, 0xFF, 0xFF, 0xFF, 0x28, 0x28, 0x28);\n"]
    patches, scripts, floors, dls = [], [], [], []
    for name, w in WALLS.items():
        verts, n, door, yaw, floor = build(name, w)
        (tw, th), sym = w["size"], f"wing_doorway_{name}"
        c.append(f"static const Vtx {sym}_vtx[] = {{\n" + "\n".join(verts) + "\n};\n")
        c.append(f"static const Gfx {sym}[] = {{\n    gsDPPipeSync(),\n    gsDPSetCombineMode(G_CC_MODULATERGB, G_CC_MODULATERGB),\n"
                 f"    gsSPLight(&wing_doorway_light.l, 1),\n    gsSPLight(&wing_doorway_light.a, 2),\n"
                 f"    gsSPTexture(0xFFFF, 0xFFFF, 0, G_TX_RENDERTILE, G_ON),\n"
                 f"    gsDPLoadTextureBlock({w['tex']}, G_IM_FMT_RGBA, G_IM_SIZ_16b, {tw}, {th}, 0, G_TX_WRAP, G_TX_WRAP, "
                 f"{int(math.log2(tw))}, {int(math.log2(th))}, G_TX_NOLOD, G_TX_NOLOD),\n    gsSPVertex({sym}_vtx, {len(verts)}, 0),\n"
                 + "".join(f"    gsSP2Triangles({i}, {i + 1}, {i + 2}, 0, {i}, {i + 2}, {i + 3}, 0),\n" for i in range(0, n * 4, 4)) +
                 f"    gsSPTexture(0xFFFF, 0xFFFF, 0, G_TX_RENDERTILE, G_OFF),\n    gsDPPipeSync(),\n"
                 f"    gsDPSetCombineMode(G_CC_SHADE, G_CC_SHADE),\n    gsSPDisplayList(wing_stub_{name}_opaque),\n    gsSPEndDisplayList(),\n}};\n")
        i, j = w["tris"]
        patches.append(f"""    {{
        GfxPatch triangles[] = {{ {{ {i}, nop }}, {{ {j}, nop }} }};
        Gfx tail = gsSPBranchList({sym});
        GfxPatch end[] = {{ {{ {w['end']}, tail }} }};
        ResourceMgr_PatchGfxByName(inside_castle_seg7_dl_{w['child']}, "wing_{name}_wall", triangles, ARRAY_COUNT(triangles));
        ResourceMgr_PatchGfxByName(inside_castle_seg7_dl_{w['parent']}, "wing_{name}_doorway", end, ARRAY_COUNT(end));
    }}""")
        x, y, z = (round(v) for v in door)
        area, node = w["dest"]
        sign = f"MODEL_WING_DOOR_{w['stars']}_STARS" if w["stars"] else "MODEL_CASTLE_DOOR_0_STARS"
        scripts.append(f"const LevelScript castle_wing_doors_{w['area']}[] = {{\n"
                       f"    OBJECT(/*model*/ {sign}, /*pos*/ {x}, {y}, {z}, /*angle*/ 0, {round(yaw)}, 0, /*behParam*/ 0x{w['stars']:02X}{w['node']:02X}0000, /*beh*/ bhvDoorWarp),\n"
                       f"    OBJECT(/*model*/ MODEL_WING_{w['light']}, /*pos*/ {x}, {y}, {z}, /*angle*/ 0, {round(yaw) + 180}, 0, /*behParam*/ 0, /*beh*/ bhvWingDoorLight),\n"
                       f"    WARP_NODE(/*id*/ 0x{w['node']:02X}, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x{area:02X}, /*destNode*/ 0x{node:02X}, /*flags*/ WARP_NO_CHECKPOINT),\n"
                       f"    RETURN(),\n}};\n")
        floors.append((w["area"], w["room"], [tuple(round(v) for v in p) for p in floor]))
        print(f"{name}: door at {x}, {y}, {z}, yaw {yaw:.1f}; {n} quads")
    c.append("s32 castle_doorways_init(UNUSED s16 arg, UNUSED s32 unused) {\n    Gfx nop = gsSPNoOp();\n\n" + "\n".join(patches) + "\n    return 0;\n}\n")
    c += scripts
    cases = ""
    for area, room, pts in floors:
        c.append(f"static Collision wing_doorway_floor_{area}[] = {{\n    COL_INIT(),\n    COL_VERTEX_INIT(4),\n    " +
                 " ".join(f"COL_VERTEX({x}, {y}, {z})," for x, y, z in pts) +
                 "\n    COL_TRI_INIT(SURFACE_DEFAULT, 2),\n    COL_TRI(0, 1, 2), COL_TRI(0, 2, 3),\n    COL_TRI_STOP(),\n    COL_END(),\n};\n"
                 f"static s8 wing_doorway_rooms_{area}[] = {{ {room}, {room} }};\n")
        cases += f"        case {area}:\n            *rooms = wing_doorway_rooms_{area};\n            return wing_doorway_floor_{area};\n"
    c.append("s16 *castle_doorways_get_terrain(s16 area, s8 **rooms) {\n    if (gCurrLevelNum != LEVEL_CASTLE) {\n        return NULL;\n    }\n"
             f"    switch (area) {{\n{cases}        default:\n            return NULL;\n    }}\n}}\n")
    OUT.write_text("\n".join(c))


main()
