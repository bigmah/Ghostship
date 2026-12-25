"""Can the player see Mario? Needs no picture: the game writes down where Mario and the camera are, Blender looks along the line between them.

    blender -b --python expansion/levels/wmh/tests/sight.py -- grid out.txt [spacing]      a harness script that puts Mario on every standing place of area 1
    tools/harness/run.py out.txt --timeout 900 > out.log
    blender -b --python expansion/levels/wmh/tests/sight.py -- look out.log [area]         lists the places (or frames of a `trace`) in which he is hidden

"look" reads STATE and TRACE lines, so any script with `trace 3` will do. It knows what build.py has built and saved in wmh.blend, without the
things that move and without trees (they fade). near: share of the picture that something close to the camera covers.
"""
import collections
import math
import pathlib
import re
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = pathlib.Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(HERE.parent / "wmh.blend"))
arg = sys.argv[sys.argv.index("--") + 1:]
AIR = {"shadow", "pool", "glow", "water", "falls", "strand", "rill", "rill_fall", "flume_water", "foam", "foam_ring", "sunbeam", "tuft", "reeds", "lily", "vine", "ropes", "fence", "ladder", "lattice",
       "leaf", "fringe", "fringe_red", "fringe_ivy", "logtips", "tassels", "stalks", "cartwheel", "rope", "scareface", "iron"}
TWO_SIDED = {"bush_red", "bush_gold", "treeline"}


def tree(area):
    pts, tris, info = [], [], []
    for ob in bpy.data.collections[f"area_{area}"].objects:
        if ob.type != "MESH":
            continue
        me, w = ob.data, ob.matrix_world
        me.calc_loop_triangles()
        base = len(pts)
        pts += [w @ v.co for v in me.vertices]
        names = [m.name.split(".")[0] if m else "" for m in me.materials]
        for t in me.loop_triangles:
            k = names[me.polygons[t.polygon_index].material_index] if names else ""
            if k not in AIR:
                tris.append([base + i for i in t.vertices])
                info.append((ob.name, k))
    return BVHTree.FromPolygons(pts, tris), info


B = lambda x, y, z: Vector((x / 100, -z / 100, y / 100))


def hit(t, info, a, b):
    """First thing between two points that is seen from a; its share of the way."""
    d = b - a
    l, d, s = d.length, d.normalized(), 0.0
    while s < l:
        p, n, i, q = t.ray_cast(a + d * s, d, l - s)
        if p is None:
            return None
        if n.dot(d) < 0 or info[i][1] in TWO_SIDED:
            return info[i], (s + q) / l
        s += q + 1e-3
    return None


def look(path, area):
    t, info = tree(area)
    n, bad, why, near = 0, [], collections.Counter(), []
    for line in open(path):
        m = re.search(r"^(STATE|TRACE)\s+frame=(\d+) .*? area=(\d) .*?pos=\((-?\d+),(-?\d+),(-?\d+)\).*?cam=\((-?\d+),(-?\d+),(-?\d+)\)", line)
        if not m or int(m[3]) != area:
            continue
        n += 1
        x, y, z, cx, cy, cz = (float(v) for v in m.groups()[3:])
        eye = B(cx, cy, cz)
        side = Vector((cz - z, 0, x - cx)) / (math.hypot(cz - z, x - cx) + 1e-6) * 38
        rays = [hit(t, info, eye, B(x + s * side[0], y + h, z + s * side[2])) for s, h in ((0, 150), (0, 80), (0, 20), (-1, 90), (1, 90))]
        seen = sum(r is None for r in rays)
        f = B(x, y + 130, z) - eye
        l, f = f.length, f.normalized()
        r = f.cross(Vector((0, 0, 1))).normalized()
        u = r.cross(f)
        k = 0
        for i in range(8):
            for j in range(6):
                d = (f + r * .55 * (i / 3.5 - 1) + u * .41 * (j / 2.5 - 1)).normalized()
                q = hit(t, info, eye, eye + d * l * .5)
                k += q is not None
        share = k / 48
        if seen <= 1 or share > .33:
            what = collections.Counter(q[0][0] for q in rays if q).most_common(1)
            what = what[0][0] if what else "-"
            bad.append((seen, share, m[1], int(m[2]), (int(x), int(y), int(z)), (int(cx), int(cy), int(cz)), what))
            if seen <= 1:
                why[what] += 1
    for b_ in bad:
        print("HIDDEN" if b_[0] <= 1 else "CLOSE ", f"seen {b_[0]}/5 near {b_[1]:.2f}", *b_[2:])
    print(f"SIGHT {n} places, hidden {sum(b_[0] <= 1 for b_ in bad)}, half hidden or a wall in the picture {sum(b_[0] > 1 for b_ in bad)};", dict(why))


def grid(out, step):
    t, info = tree(1)
    lines, n = ["boot wmh 1", "wait 20", "god on", "fast on"], 0
    stars = [(-690, -1300), (0, -1300), (-4860, -4760), (-3250, 3700), (-380, -5980)]
    rings = [(-5200, 6300), (2450, -6250)]
    for i in range(int(14000 / step) + 1):
        for j in range(int(14000 / step) + 1):
            x, z = -7000 + i * step, -7000 + (j if i % 2 == 0 else int(14000 / step) - j) * step
            if any(math.hypot(x - q[0], z - q[1]) < 330 for q in stars + rings) or math.hypot(x, z) > 7500:
                continue
            y = 4200
            while True:
                p, nn, k, q = t.ray_cast(B(x, y, z), Vector((0, 0, -1)))
                if p is None:
                    break
                h = p.z * 100
                y = h - 1
                if nn.z < .78 or h < -40 or info[k][0] in ("plants", "woods", "maze", "ornament", "things") or (max(abs(x), abs(z)) > 6300 and h > 900 and not (z < -6300 and x > 3700)) or h > 3700:
                    continue
                up = t.ray_cast(B(x, h + 2, z), Vector((0, 0, 1)), 1.9)
                if up[0] is not None:
                    continue
                lines += [f"tp {x:.0f} {h + 12:.0f} {z:.0f} 0", "wait 70", "state"]
                n += 1
    open(out, "w").write("\n".join(lines) + "\n")
    print("SIGHT", n, "places")


if arg[0] == "grid":
    grid(arg[1], float(arg[2]) if len(arg) > 2 else 420)
else:
    look(arg[1], int(arg[2]) if len(arg) > 2 else 1)
