"""Where everything in Midnight Carnival is: zones, heights and the coaster. Plain Python, used by build.py and plan.py.
North is -z. Mario starts in the south and looks north at the giant wheel."""
import math

from mesh import circle, length, norm, smoothstep, spline

PLAZA, WATER, HILL, TERRACE = 150, -60, 700, 450   # floor heights
START = (0, 6500)                                  # on a lookout above the gate
GATE = 4250                                        # z of the entrance arch
WHEEL = (0, 2080, -4250)                           # hub; the pins turn on WHEEL_R, a gondola's floor hangs HANG below its pin
WHEEL_R = 1420
HANG = 380
CAROUSEL = (-1180, 100)                            # deck radius 820
STRIKER = (1500, -350)
HELTER = (2700, -4150)
TENT = (-4050, -1250)
TENT_R = 1120
RING_R = 2400                                      # area 2: radius of the tent inside
STATION = (4700, 300)                              # middle of the coaster's platform
FIRE = (-3900, 3350)                               # the caravans' camp fire
POND = (120, -550)

# foot of the cliffs round the park and the lake
CLIFF = [(-900, 7480), (900, 7480), (1650, 7050), (1900, 6000), (2150, 4800), (3000, 4950), (4600, 5050), (5800, 4500), (6350, 3400),
         (6500, 1800), (6400, 0), (6500, -1900), (6300, -3600), (6400, -5300), (5900, -6900), (4200, -7500), (2200, -7300), (0, -7550),
         (-2300, -7350), (-4300, -7500), (-5900, -6900), (-6500, -5400), (-6350, -3700), (-6500, -1700), (-6400, 300), (-6500, 2100),
         (-6250, 3900), (-5200, 4950), (-3700, 5150), (-2600, 4850), (-2150, 4800), (-1900, 6000), (-1650, 7050)]
LAKE = [(-6900, -4900), (-5200, -4800), (-4100, -5150), (-3000, -5150), (-2300, -5150), (3500, -5150), (4600, -5000), (6900, -4700),
        (6900, -7900), (-6900, -7900)]
BEACHES = [([(-6900, -4500), (-4400, -4500), (-4500, -5950), (-6900, -5950)], -4500, -5950),
           ([(4000, -4600), (6900, -4600), (6900, -6050), (4100, -6050)], -4600, -6050)]
JETTY = [(-2300, -5000), (3500, -5000), (3500, -5400), (-2300, -5400)]
HILL_POLY = [(-2280, -1700), (-2160, -800), (-2320, 100), (-2700, 480), (-3400, 640), (-4500, 660), (-5200, 250), (-5420, -700),
             (-5420, -1700), (-5150, -2500), (-4300, -2980), (-3200, -2900), (-2600, -2400)]
TERRACE_POLY = [(2880, -1300), (2880, 1850), (3700, 2150), (6900, 2100), (6900, -2100), (3900, -2100)]
# ramps: (middle of the low end, middle of the high end, width, low, high)
HILL_RAMP = ((-930, -2250), (-2430, -1850), 560, PLAZA, HILL)
BACK_RAMP = ((-3900, 2300), (-3900, 480), 520, None, HILL)
TERRACE_RAMP = ((1700, 700), (3000, 700), 620, PLAZA, TERRACE)

MOUNDS = [(-5700, 1300, 700, 130), (-1750, 3600, 420, 60), (1750, 2050, 500, 90), (-1700, -3900, 600, 110), (5400, -3300, 900, 190),
          (-3300, -3900, 600, 90), (2400, -2700, 500, 80), (1450, 3900, 420, 70), (-5300, 4200, 500, 90)]


def base(x, z):
    """The park's ground before terraces: down from the lookout to the gate, gently up to the plaza, a few mounds in the grass."""
    y = PLAZA * smoothstep(4200, 1900, z) + 640 * max(0.0, min(1.0, (z - 4500) / 1800))
    for cx, cz, r, h in MOUNDS:
        d = math.hypot(x - cx, z - cz) / r
        if d < 1:
            y += h * (1 - d * d) ** 2
    return y


def ramp_poly(ramp):
    (ax, az), (bx, bz), w, _, _ = ramp
    l = math.hypot(bx - ax, bz - az)
    nx, nz = -(bz - az) / l * w / 2, (bx - ax) / l * w / 2
    return [(ax + nx, az + nz), (bx + nx, bz + nz), (bx - nx, bz - nz), (ax - nx, az - nz)]


def ramp_height(ramp):
    (ax, az), (bx, bz), _, y0, y1 = ramp
    y0 = base(ax, az) if y0 is None else y0
    d2 = (bx - ax) ** 2 + (bz - az) ** 2
    return lambda x, z: y0 + (y1 - y0) * max(0.0, min(1.0, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / d2))


# Boo Mountain: three painted plaster steps, the coaster runs through the lowest
STEP_1, STEP_2, STEP_3, TUNNEL = 980, 1420, 1840, 340
STEP_1_POLY = [(3240, 2340), (4000, 2260), (4850, 2360), (5180, 2710), (5720, 3290), (5900, 3750), (5500, 4450), (4600, 4820), (3500, 4700), (2820, 4250), (2760, 3560)]
STEP_2_POLY = [(3850, 3950), (4350, 3720), (4900, 3850), (5080, 4200), (4750, 4600), (4150, 4640), (3800, 4350)]
STEP_3_POLY = [(4300, 4000), (4640, 3980), (4760, 4240), (4520, 4440), (4240, 4330)]
MOUNTAIN_RAMP = ((3560, 1350), (3760, 2800), 440, TERRACE, STEP_1)
MOUNTAIN_RAMP_2 = ((3130, 3780), (3960, 4230), 360, STEP_1, STEP_2)

# -- the coaster: a closed loop, points are the top of the deck -----------------------------------------------------------
TRACK_POINTS = [
    (4750, 620, 1100), (4750, 620, 0), (4750, 660, -1200),                       # station, northwards
    (4700, 1180, -2600), (4400, 1850, -3900), (3700, 2350, -5200),               # lift hill
    (2500, 2330, -6150), (1350, 2120, -6350),                                    # top of the lake; the rails end at 1350
    (100, 2330, -6400),                                                          # flight over the gap
    (-1250, 1660, -6350), (-2500, 1480, -6250),                                  # rails again, star on the signal box
    (-3900, 1500, -6050), (-4900, 1560, -5550), (-5430, 1420, -5080),
    (-5660, 560, -4500), (-5850, 330, -3300),                                    # the plunge: 60 degrees and waxed, nobody runs up
    (-5870, 420, -1900), (-5880, 800, -500), (-5800, 1120, 900),                 # behind the big top
    (-5450, 1050, 2200), (-4500, 760, 2700), (-3200, 640, 2650), (-1900, 820, 2450),   # over the caravans
    (-600, 930, 2350), (700, 900, 2350),                                         # across the midway
    (1900, 700, 2500), (2900, 480, 2900), (3950, 400, 3400), (5050, 420, 3350),  # into the ghost's mouth
    (5750, 500, 2700), (5500, 590, 1900),
]
GAP = (1350, -1250)          # x of the broken ends


def resample(points, step, closed=True):
    """Evenly spaced points along a polyline."""
    pts = list(points) + ([points[0]] if closed else [])
    dist = [0.0]
    for a, b in zip(pts, pts[1:]):
        dist.append(dist[-1] + length(tuple(q - p for p, q in zip(a, b))))
    n = round(dist[-1] / step)
    out, k = [], 0
    for i in range(n if closed else n + 1):
        d = dist[-1] * i / n
        while k < len(dist) - 2 and dist[k + 1] < d:
            k += 1
        t = (d - dist[k]) / max(1e-6, dist[k + 1] - dist[k])
        out.append(tuple(p + (q - p) * t for p, q in zip(pts[k], pts[k + 1])))
    return out


TRACK_FINE = resample(spline(TRACK_POINTS, 24, True), 100)      # what the cart follows


def in_gap(p):
    return p[2] < -5800 and GAP[1] < p[0] < GAP[0]


def tangent(i):
    n = len(TRACK_FINE)
    a, b = TRACK_FINE[(i - 1) % n], TRACK_FINE[(i + 1) % n]
    return norm(tuple(q - p for p, q in zip(a, b)))


def inside(x, z, poly):
    c, n = False, len(poly)
    for i in range(n):
        (xa, za), (xb, zb) = poly[i], poly[(i + 1) % n]
        if (za > z) != (zb > z) and x < (xb - xa) * (z - za) / (zb - za) + xa:
            c = not c
    return c


def tunnel():
    """Indices of the track points inside the mountain."""
    return [i for i, p in enumerate(TRACK_FINE) if inside(p[0], p[2], STEP_1_POLY)]


def strip(points, half, extend=0):
    """Outline of a band round a polyline of (x, z) points."""
    left, right, n = [], [], len(points)
    for i, q in enumerate(points):
        a, b = points[max(0, i - 1)], points[min(n - 1, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        tx, tz = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        e = extend * ((i == n - 1) - (i == 0))
        left.append((q[0] + tx * e - tz * half, q[1] + tz * e + tx * half))
        right.append((q[0] + tx * e + tz * half, q[1] + tz * e - tx * half))
    return left + right[::-1]


TRENCH = [(round(x), round(z)) for x, z in strip([(TRACK_FINE[i][0], TRACK_FINE[i][2]) for i in tunnel()[::3] + tunnel()[-1:]], 250, 420)]

# more fixed points of the rides
BOARDING = WHEEL[1] - WHEEL_R - HANG - 14           # top of the boarding stage, a step below a gondola's floor
HELTER_TOP = 2700                                  # balcony of the helter-skelter
SLIDE_FROM = 90                                    # degrees, 0 = south, 90 = east: where its slide begins
HELTER_DOOR = -28                                  # the way the nailed-up door looks
PLANK_X = 1430                                     # end of the balcony's plank; the gondolas' parasols pass 15 units from it. Also in rides.c
STRIKER_YAW = -78
SIGNAL = (-2560, 1440, -5830)                      # signal box: where the coaster's star waits
CANNON = (3480, -1190)
FACE = (2965, 2930, -110)                          # the ghost's face at the mouth of the tunnel: x, z, yaw
TRAPEZE_Y = 900                                    # area 2: platforms of the king poles

# the caravans' backlot; caravans: x, z, yaw of the door side
CARAVANS = [(-2830, 3560, -100), (-3950, 4480, 180), (-5020, 3790, 112), (-3330, 3090, 8)]
FORTUNE = (-4830, 3010)
CAGE = (-2130, 3420, 65)
WASHING = ((-3010, 4180), (-2280, 4150))
# red coins: x, y (None = on the ground), z
RED_COINS = [(-2830, 640, 3560),                    # roof of the green caravan
             (-3330, 340, 4260),                    # on the crates
             (-2130, None, 3420),                   # under the cage wagon
             (-5260, None, 2860),                   # behind the fortune teller
             (-2280, 640, 4150),                    # on the washing pole
             (-3960, 690, 2723),                    # on the coaster, from the caravan's roof
             (-3950, None, 4830),                   # between a caravan and the cliff
             (-5450, None, 3500)]                   # behind the dark caravan
BOATHOUSE = (-4300, -4780)
PIER = (-3330, -5080, -5900, 140)                   # x, z of both ends, height
TEACUPS = (2450, -2150)
RING_1, RING_2 = (1500, 5150), (-5150, -4380)
