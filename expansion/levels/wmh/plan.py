"""The plan of Windmill Hollow: where everything is. x east, z south, y up; the water of the whole valley stands at y = 0.

No Blender here. build.py builds from it, and `python3 plan.py out.png` draws it as a map.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "kit"))
from mesh import smoothstep, lerp  # noqa: E402

SUN = (-0.80, 0.50, 0.36)   # towards the sun: west, a little south, 30 degrees high

# -- the hill in the middle: four terraces, ramps winding up counter-clockwise from the south
MILL = (0, -1300)           # axis of the windmill, centre of the radial camera
BASE_Y = 240
TERRACES = [(2900, 560), (2360, 900), (1830, 1240), (1320, 1560)]  # radius, height
TOP = 1560
HUB = (0, 3210, -370)       # centre of the sails, 930 in front of the axis
SAIL_R = 1300


def polar(deg, r, c=MILL):
    """0 is south (+z), 90 is east (+x)."""
    a = math.radians(deg)
    return (c[0] + r * math.sin(a), c[1] + r * math.cos(a))


def wobble(deg, r):
    """Hand-made circles: terrace edges swing in and out by about 60 units."""
    a = math.radians(deg)
    return r + 46 * math.sin(3 * a + .6) + 26 * math.sin(5 * a + 2.1)


def terrace(i, n=44):
    return [polar(360 * k / n, wobble(360 * k / n, TERRACES[i][0])) for k in range(n)]


# ramps: outside the wall of terrace i, from angle a0 (low) to a1 (high), then a landing up to a2. Going round clockwise seen from above
# is a falling angle: south, west, north, east.
RAMP_W = 430
RAMPS = [(0, 11, -17, -18), (1, -78, -112, -122), (2, -178, -224, -236), (3, -285, -348, -362)]


def ramp_low(i):
    return BASE_Y if i == 0 else TERRACES[i - 1][1]


def ramp_poly(i, a0, a1, width=RAMP_W, inner=0):
    """The first ramp is cut into its terrace, with a level mouth; the others lie on the terrace below."""
    r = TERRACES[i][0]
    if i == 0:
        inner, width, a0 = -RAMP_W, 4, a0 + 9
    n = max(2, round(abs(a1 - a0) / 7))
    ang = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
    return [polar(a, wobble(a, r) + inner) for a in ang] + [polar(a, wobble(a, r) + width) for a in ang[::-1]]


def ramp_height(i):
    (k, a0, a1, a2), lo, hi = RAMPS[i], ramp_low(i), TERRACES[i][1]
    def h(x, z):
        a = math.degrees(math.atan2(x - MILL[0], z - MILL[1]))
        while a > a0 + 60:
            a -= 360
        while a < a0 - 300:
            a += 360
        return lerp(lo, hi, min(1, max(0, (a0 - a) / (a0 - a1))))
    return h


# what breaks the walls (nooks.py). Alcoves: ring, degrees, width, depth
NOOKS = {"cellar": (0, -50, 340, 290), "cider": (0, 119, 340, 280), "logs": (2, -62, 330, 230), "oven": (3, -38, 330, 230)}
HILL_HOUSE = (1, 33)        # ring, degrees: the round door in the earth bank, seen from the start
SPRING = 88                 # degrees: a little stream runs down over all terraces here


def nook(ring, deg, w, d):
    """Its hole: the four corners, from a little in front of the wall."""
    a, r = math.radians(deg), wobble(deg, TERRACES[ring][0])
    s, c = math.sin(a), math.cos(a)
    return [(MILL[0] + x * c + z * s, MILL[1] - x * s + z * c) for x, z in ((-w / 2, r + 46), (w / 2, r + 46), (w / 2, r - d), (-w / 2, r - d))]


# -- water
RIVER = [(5330, -6500), (5330, -5700), (5150, -4600), (4750, -3300), (4430, -2300), (4350, -1300), (4250, -400), (3850, 550), (3100, 1550), (2050, 2450),
         (700, 2950), (-900, 3150), (-2300, 3500), (-3400, 3700), (-4700, 3900), (-5700, 3980), (-7000, 4050)]
POND = (-3250, 3700, 1480, 1020)        # centre and half axes of the water's edge
POOL = (5330, -5850, 900, 760)
SHORE = 480                             # half width of the river at the water's edge
FALLS_X = 5330                          # the waterfall comes down here, in front of a shelf in the cliff
SHELF_Y = 1290                          # rock shelf behind the waterfall and the bastions on both sides of it
SHELF = [(3820, -6900), (3780, -6350), (4050, -6000), (4420, -5960), (4650, -6200), (4760, -6600), (5000, -6660), (5700, -6660), (5930, -6580), (6120, -6250), (6500, -6300), (6750, -6800), (6300, -7040), (4300, -7060)]
HEAD = (4100, -2760, 5000, -2360, 1200) # wooden deck where the flume, the hanging bridge and the mill's terrace meet
FLUME = [(4560, -2740, 1200), (4640, -3500, 1215), (4600, -4500, 1240), (4380, -5400, 1265), (4260, -6100, 1290)]
HANGING = ((4110, 1200, -2560), (1720, 1240, -1880))  # the hanging bridge from the deck to the third terrace
WHEEL = (4565, 510, -1400, 740, 340)    # centre, radius of the pins its boards hang on, width (along x) of the water wheel
RACE = (4365, -2330, 4790, -470)        # deep channel under the wheel (x0, z0, x1, z1)
RACE_STILL = -760                       # south of this the river stands still in it: whoever drifts stops where the boards come up

# -- houses and yards: centre x, z, half sizes, height, softness of the slope around
WATERMILL = (4790, -2150, 6150, -650)   # footprint; the first 270 units are only one storey: a terrace at LOFT_Y
LOFT_Y = 1150
BARN = (5250, 2950, 1300, 1700)         # centre and size; ridge along z
BARN_RIDGE = 1470
BALLOON = (5250, 1476, 1520)            # its landing stage, on the north end of the ridge
SILO = (6300, 2250, 330)
SILO_LADDER = 60                        # its ladder is on this side: the camera has to see it
START = (480, 5560)
START_Y = 920
PATCH = (-5150, 330, 1480, 1380)        # pumpkin field, half sizes
PATCH_Y = 210
MAZE = (-6600, -6500, 580, 6)           # corner, size of a cell, cells
MAZE_Y = 190
CANNON = (-1700, 4720, 440)             # x, z, ground
LODGE = (-4210, -590, 400)              # x, z, radius of the pumpkin in which the Wiggler lives
STONE = (-380, -5980, 400, 2350)        # the Old Stone: x, z, radius, height
BRIDGE = (700, 2160, 3740, 270, 560)    # covered bridge: x, z from, z to, deck height, width
PLANK_BRIDGE = (3420, 5080, -120, 235)  # x from, x to, z, deck height
WEST_BRIDGE = (-5650, 3310, 4640, 215)  # x, z from, z to, deck height

PADS = [  # x0, z0, x1, z1, y, falloff
    (4800, -2300, 6300, -300, 215, 500), (4400, 1750, 6500, 4000, 235, 700), (PATCH[0] - PATCH[2], PATCH[1] - PATCH[3], PATCH[0] + PATCH[2], PATCH[1] + PATCH[3], PATCH_Y, 330),
    (-6700, -6600, -3060, -2960, MAZE_Y, 330), (-250, 5420, 1210, 6600, START_Y, 1250), (-1300, -6900, 700, -5100, 330, 900), (-3300, -3300, 3300, 700, BASE_Y, 400)]

ROADS = {  # x, z, y
    "start": [(480, 7350, START_Y), (480, 6500, START_Y), (480, 5760, START_Y), (470, 5340, START_Y), (330, 4960, 800), (470, 4560, 600), (660, 4200, 410), (700, 3900, 290), (700, 3640, 268)],
    "foot": [(700, 2250, 268), (690, 1980, 250), (560, 1790, 242)],
    "west": [(700, 1960, 250), (-300, 1960, 245), (-1500, 1700, 240), (-2700, 850, 235), (-3330, -150, 220), (-3420, -1300, 220), (-3370, -2250, 205), (-3410, -2980, 191)],
    "north": [(-3390, -2100, 208), (-3010, -2640, 205), (-2750, -3080, 205), (-2480, -3600, 212), (-2130, -4280, 225), (-1400, -4960, 300), (-200, -5080, 330), (1200, -4950, 300), (2500, -4250, 260), (3250, -3200, 235), (3380, -1900, 235),
              (3300, -800, 235), (3380, -120, 235)],
    "east": [(620, 1880, 246), (1500, 1560, 235), (2500, 700, 230), (3050, 80, 232), (3480, -120, 235)],
    "yard": [(5000, -120, 235), (5480, 60, 228), (5560, 900, 228), (5300, 1620, 235), (4500, 1940, 235), (3800, 2350, 232), (3560, 2950, 232), (3640, 3700, 240), (3450, 4400, 300), (2700, 5000, 470), (1600, 5520, 760), (620, 5760, START_Y)],
    "south": [(400, 5760, START_Y), (-800, 5480, 740), (-2300, 5300, 440), (-4000, 5300, 260), (-5250, 5150, 240), (-5650, 4700, 215)],
    "patch": [(-5650, 3280, 215), (-5500, 2700, 210), (-5300, 2150, 210), (-5300, 1650, 210)],
    "patch_e": [(-3330, 150, 222), (-3560, 330, 214), (-3900, 330, 210)],
}
ROAD_W = {"start": 520, "foot": 520, "west": 440, "north": 420, "east": 440, "yard": 440, "south": 400, "patch": 400, "patch_e": 420}

# -- the cliffs around it
RIM = [(300, 7150), (2300, 6950), (4300, 6650), (5900, 5900), (6700, 4600), (6950, 3000), (7000, 1200), (6900, -700), (6820, -2500), (6720, -4000), (6560, -5200), (6330, -6150),
       (5950, -6720), (5330, -6800), (4700, -6720), (4150, -6400), (3000, -6650), (1500, -7000), (-300, -7100), (-2200, -7050), (-4300, -7080), (-6100, -7050), (-6930, -6700),
       (-7080, -5300), (-6960, -3500), (-7050, -1700), (-7060, 200), (-6960, 2000), (-6930, 3400), (-6880, 4700), (-6500, 5900), (-5200, 6700), (-3300, 7000), (-1500, 7100)]


def rim_height(x, z):
    a = math.atan2(x, z)
    y = 1120 + 210 * math.sin(2 * a + .5) + 150 * math.sin(3 * a + 1.2) + 130 * math.sin(7 * a) + 70 * math.sin(13 * a + 1)
    y = max(y, 1200 - .25 * (1200 - y))  # not lower than the camera, which flies through the cliff behind Mario
    falls = 1 - smoothstep(math.radians(15), math.radians(34), abs(a - math.atan2(FALLS_X, -6700)))
    return y + (SHELF_Y + 480 - y) * falls  # a wall behind the shelf as well


def crest_offset(a):
    """How far the upper step stands back."""
    return 430 + 190 * math.sin(3 * a + .9) + 130 * math.sin(8 * a + 2)


def crest_height(x, z):
    a = math.atan2(x, z)
    north = max(0, math.cos(a - math.pi))
    y = 1900 + 380 * north + 170 * math.sin(2 * a + 1.4) + 130 * math.sin(5 * a + .3) + 70 * math.sin(11 * a)
    return y + 300 * smoothstep(7100, 8100, max(abs(x), abs(z)))


STARS = {1: ("gallery, west side", (-690, 2990, -1300)), 2: ("weathercock nest on the cap", (0, 3950, -1300)), 3: ("maze, heart", (-4860, 450, -4760)),
         4: ("Millpond island", (-3250, 330, 3700)), 5: ("pumpkin patch", (-5150, 520, 330)), 6: ("the Old Stone", (-380, 2620, -5980))}


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    n = 1000
    im = Image.new("RGB", (n, n), (172, 158, 74))
    d = ImageDraw.Draw(im)
    t = lambda p: ((p[0] + 8200) / 16400 * n, (p[1] + 8200) / 16400 * n)
    d.polygon([(0, 0), (n, 0), (n, n), (0, n), (0, 0)] + [t(p) for p in RIM + RIM[:1]] + [(0, 0)], fill=(120, 84, 70))
    d.line([t(p) for p in RIVER], fill=(60, 130, 190), width=int(2 * SHORE / 16.4))
    for cx, cz, rx, rz in (POND, POOL):
        d.ellipse([*t((cx - rx, cz - rz)), *t((cx + rx, cz + rz))], fill=(60, 130, 190))
    for i, c in enumerate(((160, 146, 92), (176, 160, 100), (194, 178, 112), (214, 198, 128))):
        d.polygon([t(p) for p in terrace(i)], fill=c, outline=(90, 70, 80))
    for i, (k, a0, a1, a2) in enumerate(RAMPS):
        d.polygon([t(p) for p in ramp_poly(i, a0, a2)], fill=(196, 140, 90), outline=(90, 70, 80))
    for k, r in ROADS.items():
        d.line([t(p[:2]) for p in r], fill=(190, 135, 90), width=int(ROAD_W[k] / 16.4), joint="curve")
    box = lambda x0, z0, x1, z1, c: d.rectangle([*t((x0, z0)), *t((x1, z1))], fill=c, outline=(40, 30, 40))
    box(PATCH[0] - PATCH[2], PATCH[1] - PATCH[3], PATCH[0] + PATCH[2], PATCH[1] + PATCH[3], (120, 74, 44))
    box(MAZE[0], MAZE[1], MAZE[0] + MAZE[2] * MAZE[3], MAZE[1] + MAZE[2] * MAZE[3], (216, 170, 60))
    box(*WATERMILL, (150, 150, 170)); box(WHEEL[0] - 170, WHEEL[2] - 790, WHEEL[0] + 170, WHEEL[2] + 790, (110, 66, 40))
    box(BARN[0] - BARN[2] / 2, BARN[1] - BARN[3] / 2, BARN[0] + BARN[2] / 2, BARN[1] + BARN[3] / 2, (180, 50, 40))
    box(BRIDGE[0] - 280, BRIDGE[1], BRIDGE[0] + 280, BRIDGE[2], (170, 60, 50)); box(PLANK_BRIDGE[0], -230, PLANK_BRIDGE[1], -10, (140, 90, 60))
    box(WEST_BRIDGE[0] - 150, WEST_BRIDGE[1], WEST_BRIDGE[0] + 150, WEST_BRIDGE[2], (150, 140, 140))
    d.ellipse([*t((STONE[0] - 400, STONE[1] - 400)), *t((STONE[0] + 400, STONE[1] + 400))], fill=(110, 84, 80))
    for i, (name, p) in STARS.items():
        x, y = t((p[0], p[2]))
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 230, 60), outline=(0, 0, 0))
        d.text((x - 3, y - 6), str(i), fill=(0, 0, 0))
    x, y = t(START)
    d.text((x - 14, y - 6), "START", fill=(255, 255, 255))
    im.save(sys.argv[1])
