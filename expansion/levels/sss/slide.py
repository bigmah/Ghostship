"""Area 2: the icing slide inside the cake."""
from shapes import *


def build(L):
    a = L.area(2)
    a.add("floor", box(-1000, -100, -1000, 1000, 0, 1000, "sp_choc"))
    a.camera("CAMERA_MODE_SLIDE_HOOT")
