"""19 Midnight Carnival. blender -b --python expansion/levels/mnc/build.py
layout.py has the map, tex.py the textures, land.py the terrain; park.py, places.py, rides.py and bigtop.py build what stands on it, cast.py says who is there."""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "kit"), str(HERE)]
from sm64kit import *          # noqa: F401,F403,E402

import bigtop  # noqa: E402
import cast  # noqa: E402
import materials  # noqa: E402
import park  # noqa: E402
import places  # noqa: E402
import rides  # noqa: E402

L = Level("mnc")
materials.add(L)
k = park.build(L)
rides.build(k)
places.build(k)
bigtop.build(k)
cast.build(k)
cast.big_top(L)
park.halos(L)
L.export()
