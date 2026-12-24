"""Where the triangles go: blender -b --python expansion/levels/mnc/count.py"""
import collections
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "kit"), str(HERE)]
import exporter  # noqa: E402
import sm64kit  # noqa: E402

sm64kit.Level.export = lambda self, blend=True: None
exec(compile((HERE / "build.py").read_text().replace("__file__", repr(str(HERE / "build.py"))), "build.py", "exec"))
for a in L.areas.values():                    # noqa: F821
    vis, col = collections.Counter(), collections.Counter()
    for t in exporter.subdivide(exporter.triangles(L, a), L.max_edge):      # noqa: F821
        vis[re.sub(r"_\d+$", "", t.part.name)] += 1
    for q in a.parts:
        if q.col:
            col[re.sub(r"_\d+$", "", q.name)] += sum(len(f.pts) - 2 for f in q.mesh.faces if f.mat is None or L.materials.get(f.mat, {}).get("collide", True))   # noqa: F821
    print(a.name, sum(vis.values()), "visible:", ", ".join(f"{n} {c}" for n, c in vis.most_common(110)))
    print(a.name, sum(col.values()), "collision:", ", ".join(f"{n} {c}" for n, c in col.most_common(60)))
