"""Course 16, Toybox Tumble. blender -b --python expansion/levels/tbt/build.py"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "kit"), str(HERE)]
from sm64kit import *  # noqa: E402,F401,F403
import art  # noqa: E402
import house  # noqa: E402
import machines  # noqa: E402
import room  # noqa: E402
import things  # noqa: E402

L = Level("tbt")
art.materials(L)
L.sun((-0.27, 0.5, -0.82), color=(0.22, 0.30, 0.52), ambient=(0.60, 0.56, 0.66), ground=(0.46, 0.38, 0.42), ao=0.6, ao_dist=1000, shadow=1.0, max_edge=700)
L.fog((0.15, 0.13, 0.30), 991, 1014)
L.skybox("sky", art.night_sky())
room.build(L)
machines.build(L)
things.build(L)
house.build(L)
machines.write_ids(HERE.parents[2] / "levels" / "tbt" / "tbt_models.h")
L.export()
if "--stats" in sys.argv:  # which parts cost how many triangles
    import collections
    import exporter
    for i, area in L.areas.items():
        raw = collections.Counter(t.part.name for t in exporter.triangles(L, area))
        cut = collections.Counter(t.part.name for t in exporter.subdivide(exporter.triangles(L, area), L.max_edge))
        print(f"area {i}: " + ", ".join(f"{n} {raw[n]}>{c}" for n, c in cut.most_common()))
