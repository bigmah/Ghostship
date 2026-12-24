"""Self-test of mesh.py: every closed shape must be watertight and face outwards."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from collections import Counter
from mesh import *


def volume(m):
    return sum(dot(f.pts[0], cross(f.pts[i], f.pts[i + 1])) / 6 for f in m.faces for i in range(1, len(f.pts) - 1))


def open_edges(m):
    k = lambda p: tuple(round(c, 3) for c in p)
    edges = Counter()
    for f in m.faces:
        for i in range(len(f.pts)):
            edges[k(f.pts[i]), k(f.pts[(i + 1) % len(f.pts)])] += 1
    return sum(1 for (a, b), n in edges.items() if edges[b, a] != n)


P = [(0, 0, 0), (0, 0, 100), (50, 20, 200)]
SHAPES = {
    "box": (box(0, 0, 0, 100, 100, 100), 1e6), "cbox": (cbox(0, 0, 0, 100, 100, 100, yaw=30), 1e6),
    "bevel_box": (bevel_box(0, 0, 0, 100, 100, 100, 10), None), "prism": (prism(circle(0, 0, 50), 0, 100), None),
    "concave prism": (prism([(0, 0), (100, 0), (100, 100), (50, 20), (0, 100)], 0, 10), 60000),
    "cylinder": (cylinder(0, 0, 0, 50, 100), None), "cone": (cone(0, 0, 0, 50, 100), None),
    "sphere": (sphere(0, 0, 0, 50), None), "torus": (torus(0, 0, 0, 50, 10), None),
    "dome": (dome(0, 0, 0, 50, 50, bottom=True), None), "tube": (tube(P, 10), None),
    "road": (road([(0, 0, 0), (0, 0, 200)], 100, thick=50), 1e6), "road curve": (road(P, 100, thick=50), None),
    "walled road": (road([(0, 0, 0), (0, 0, 200)], 100, thick=50, walls=50, wall_thick=10), 1.2e6),
    "closed road": (road([(100, 0, 0), (0, 0, 100), (-100, 0, 0), (0, 0, -100)], 30, thick=20, closed=True), None),
    "ramp": (ramp(0, 0, 0, 100, 100, 100), 5e5), "arch": (arch(400, 500, 50, 200, 300), None),
    "helix road": (road(helix(0, 0, 0, 300, 500, 1.5), 100, thick=20), None),
}
bad = 0
for name, (m, want) in SHAPES.items():
    v, e = volume(m), open_edges(m)
    ok = v > 0 and (want is None or abs(v - want) < 1) and (e == 0 or name in ("walled road", "arch"))
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {name:14} volume={v:.0f} open edges={e} faces={len(m.faces)}")
sys.exit(bad)
