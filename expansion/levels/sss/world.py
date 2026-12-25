"""Area 1: the plate, the cake and everything around it. Coordinates are the game's: x east, z south, y up."""
import math
import random

import texgen as tg
from shapes import *

# -- the map ------------------------------------------------------------------------------------------------------
CX, CZ = 0, -2300                                  # axis of the cake, also the centre of the radial camera
PLATE = 7650
Y1, Y2, Y3, Y4 = 820, 1540, 2220, 2820              # tops of the four tiers
TIERS = [(2700, 0, Y1), (2050, Y1, Y2), (1450, Y2, Y3), (900, Y3, Y4)]   # radius, foot, top
LIP = 40                                           # the icing stands out this far; collision walls stand there
CUT = 22.5                                         # half the angle of the missing slice
LAKE, LAKE_R, LAKE_Y = (-4150, -4550), 1450, 60
RIVER = [(-5000, -3900), (-5700, -3100), (-5900, -1900), (-5200, -700), (-4500, 500), (-4700, 1700), (-5400, 2800), (-5200, 3900),
         (-4850, 4900), (-4300, 6700), (-4170, 7120)]
RIVER_W = [560, 560, 620, 560, 600, 620, 700, 620, 735, 735, 735]
RIVER_Y = [40, 20, -10, -70, -110, -150, -220, -260, -320, -320, -320]
ROLL_A, ROLL_YAW, ROLL_L = (-4880, 4800), 17.0, 1990
SCOOP = (5350, 700)
CONES = [(6490, 2107, 440, 440), (6743, -275, 470, 440), (3900, 2350, -40, 440)]      # x, z, top of the wafer, radius of the scoop; the last one fell down
LOST_CONE = (2420, 72, 2790)          # its tip; the open end points to the fallen scoop, with room to walk between them
HOUSE, HOUSE_YAW = (4000, -4100), 114.0
CUP = (900, -6450)
SLICE, SLICE_T, SLICE_R, SLICE_H = (1700, 3700), (62, 107), 1750, 700
DOUGH, DOUGH_YAW = (-1450, 3650), -13.7
CANNON = (2850, 5450)
BLUFFS = [(-6150, 1000, 900, 760, 240, -8), (-6750, 250, 900, 900, 500, 6), (-6850, -700, 820, 900, 780, -4)]   # x, z, w, d, height, yaw
BLUFF_BIT = (-6900, 930, 560, 560, 130, 3)          # broken piece in the corner between the first two, so that nobody falls into it
WARP_A = (-650, 1500)                              # the fading warp in the meadow; its other end is on the third tier
WARP_B = (1060, 205)                               # radius, angle: close to the wall, behind the coins

JELLY3 = (-5850, 4380)                              # on the far bank
PIERS = [(2950, 395, -25, 95, 250), (11945, 285, -25, -205, 370)]    # wafer piers on the near bank: how far down the river, end (from its middle), start (from the bank), height of the end, width
BELLS = [3700, 4560, 6050, 7400, 8560]              # five sugar bells: how far down the river each arch stands
BELL_Y = 640                                        # height above the fudge at which they hang
JAW_HOLE = (2086, 187)                             # radius, angle: where the jawbreakers come out of the second tier

# paths of crumbs: points and width (or one width per point)
PATHS = [([(0, 6150), (80, 5200), (-120, 4200), (100, 3100), (250, 2000), (190, 1150), (60, 560), (0, 120)], [470, 470, 470, 470, 470, 540, 1150, 2050]),
         ([(60, 3350), (1100, 2700), (2300, 1700), (3420, 960), (3470, 330), (3700, -500), (3600, -1500), (4500, -2400), (5250, -3150), (5400, -4150), (4950, -5100), (3900, -5800),
           (2600, -5850), (1500, -5450), (0, -5450), (-1300, -5600), (-2200, -5250), (-2650, -4900)], 420),
         ([(-20, 3750), (-900, 2700), (-2200, 1900), (-3200, 1150), (-3850, 620)], 420),
         ([(-2900, 1350), (-3300, -200), (-3200, -1500), (-3050, -2900), (-2650, -4100), (-2560, -4850)], 380),
         ([(-60, 4500), (-1000, 4750), (-2200, 4500), (-2780, 4330), (-3080, 4240)], [380, 380, 370, 260, 90]),
         ([(-5200, 420), (-5700, 650), (-6100, 1000)], 420)]
PIER_PATH = ([(-3230, -900), (-3800, -1180), (-4450, -1500), (-5060, -1735)], [300, 320, 330, 300])       # to the cookies; laid when everything else was in place, see props()
COCOA = [(-4700, 1900), (-3900, 700), (-3500, -700), (-3050, -2000), (-2900, -3600), (-2250, -4600), (-1500, -5500), (-1500, -7900), (-5200, -8000),
         (-8100, -4500), (-8100, 2100), (-6800, 2500), (-5500, 2300)]
SUGAR = [(-1900, -5300), (-600, -5080), (600, -5080), (1900, -4600), (2700, -3700), (3000, -2600), (3900, -1900), (5200, -1650), (6500, -1700),
         (8100, -1500), (8100, -8100), (-1900, -8100)]
PUDDLE = blob(*SCOOP, 1880, 22, .10, 3)
PUDDLE2 = blob(*SCOOP, 1420, 18, .13, 8)
FOREST = blob(-2650, 4500, 1700, 18, .10, 5)


def C(r, th, y=0.0):
    """Point on the cake: distance from its axis, angle, height."""
    return pol(CX, CZ, r, th, y)


# river as a smooth line of (x, y, z) with half widths
_n = 6
RIV = spline([(x, y, z) for (x, z), y in zip(RIVER, RIVER_Y)], _n)
RIV_W = [lerp(RIVER_W[min(i // _n, len(RIVER_W) - 1)], RIVER_W[min(i // _n + 1, len(RIVER_W) - 1)], (i % _n) / _n) for i in range(len(RIV))]
_l, _r = offset_path(RIV, RIV_W)
RIVER_POLY = _l + _r[::-1]
LAKE_POLY = circle(*LAKE, LAKE_R, 30)
PLATE_POLY = circle(0, 0, PLATE, 72)
PATH_POLY = [ribbon(p, w) for p, w in PATHS + [PIER_PATH]]


def cdist(x, z):
    return math.hypot(x - CX, z - CZ)


def height(x, z):
    """The ground: gentle dunes, high where Mario starts, round the lake and under the ice cream."""
    S = smoothstep
    d_start, rc, rp = math.hypot(x, z - 6700), cdist(x, z), math.hypot(x, z)
    y = 460 * S(2500, 650, d_start) if x or z else 0
    calm = S(3300, 4300, rc) * S(7600, 6400, rp) * (1 - S(2700, 900, d_start))
    y += calm * (46 * math.sin(x / 640 + 1) * math.cos(z / 760) + 34 * math.sin((x + z) / 980))
    y += 240 * S(1700, -2600, z) * S(-2700, -3500, x) if x < -2700 else 0
    y += 150 * S(2300, 1300, math.hypot(x - 4400, z + 4300))
    y = lerp(y, 150, S(1600, 1000, math.hypot(x - HOUSE[0], z - HOUSE[1])))
    d = math.hypot(x - SCOOP[0], z - SCOOP[1])
    y = lerp(y, 190, S(2500, 1650, d))
    d = math.hypot(x - LAKE[0], z - LAKE[1])
    y += (max(y, 165) - y) * S(LAKE_R + 1000, LAKE_R + 150, d)
    y = lerp(y, 40, S(1500, 1000, math.hypot(x - CUP[0], z - CUP[1])))
    y += 60 * S(1900, 900, math.hypot(x + 2650, z - 4500))
    y = lerp(y, 150, S(1000, 420, math.hypot(x - 1430, z - 5520)))
    y = lerp(y, 14, S(520, 230, math.hypot(x - WARP_A[0], z - WARP_A[1])))
    return y


def classify(x, z):
    if cdist(x, z) < 2590 or math.hypot(x - CANNON[0], z - CANNON[1]) < 350:
        return ""
    if math.hypot(x - LAKE[0], z - LAKE[1]) < LAKE_R * .996 or inside(RIVER_POLY, x, z):
        return None
    if any(inside(p, x, z) for p in PATH_POLY):
        return "crumbs"
    if inside(PUDDLE2, x, z):
        return "vanilla_ice"
    if inside(PUDDLE, x, z):
        return "strawberry_ice"
    if inside(COCOA_POLY, x, z):
        return "cocoa"
    if inside(SUGAR_POLY, x, z):
        return "icing_sugar"
    if inside(FOREST, x, z):
        return "mint_deep"
    return "mint"


def _smooth(poly, per=3):
    return [(p[0], p[2]) for p in spline([(x, 0, z) for x, z in poly], per, closed=True)]


COCOA_POLY, SUGAR_POLY = _smooth(COCOA), _smooth(SUGAR)


def river_y(x, z):
    if math.hypot(x - LAKE[0], z - LAKE[1]) < LAKE_R + 60:
        return LAKE_Y
    return min(RIV, key=lambda p: (p[0] - x) ** 2 + (p[2] - z) ** 2)[1]


def river_at(d):
    """Point and direction (yaw) on the river, d units from its spring."""
    for a, b in zip(RIV, RIV[1:]):
        l = math.dist(a, b)
        if d <= l:
            return lerp(a, b, d / l), math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
        d -= l
    return RIV[-1], ROLL_YAW


def river_side(d, off):
    """Point beside the river: d units from its spring, off units from its middle, positive towards the cake."""
    (x, y, z), yaw = river_at(d)
    return x + math.cos(rad(yaw)) * off, y, z - math.sin(rad(yaw)) * off


def river_half(d):
    """Half its width there."""
    p = river_at(d)[0]
    return RIV_W[min(range(len(RIV)), key=lambda i: math.dist(RIV[i], p))]


RIVER_LENGTH = sum(math.dist(a, b) for a, b in zip(RIV, RIV[1:]))


# -- ground, rim, river -------------------------------------------------------------------------------------------
def ground(a):
    tris, banks = flat_map(PLATE_POLY, [circle(CX, CZ, 2590, 40), LAKE_POLY, RIVER_POLY, circle(*CANNON, 350, 10), *PATH_POLY, PUDDLE, PUDDLE2,
                                        COCOA_POLY, SUGAR_POLY, FOREST], classify, spacing=560, step=460, clear=210, seed=4)
    n1 = tg.fbm(64, 64, 5, 3, 12)

    def tone(p):
        k = n1[int((p[2] + 8192) / 256) % 64, int((p[0] + 8192) / 256) % 64]
        return (.86 + .18 * k, .88 + .15 * k, .86 + .16 * (1 - k))

    def tuck(x, z):
        """The lawn beside the river ends exactly at the wall of the Swiss roll; there it goes a bit into the dough."""
        side, along = roll_side(x, z), (x - ROLL_A[0]) * math.sin(rad(ROLL_YAW)) + (z - ROLL_A[1]) * math.cos(rad(ROLL_YAW))
        if 20 < along < ROLL_L - 20 and 660 < abs(side) < 800:
            q = roll_point(math.copysign(830, side), 0, along)
            return q[0], q[2]
        return x, z

    m = Mesh()
    for t, mat in tris:
        m.face(*[(p[0], height(x, z), p[1]) for x, z in t for p in (tuck(x, z),)], mat=mat, smooth=True)
    a.add("ground", m.paint(col=tone), col=False)
    a.collision("ground_solid", m, surface=None, room=1)
    ragged_edges(a, tris, tone)
    # banks of the river and the lake: a band of cream, then chocolate
    b, g = Mesh(), Mesh()
    lip = Mesh()
    kept = []
    for (xa, za), (xb, zb) in banks:
        if inside_roll(xa, za, 640) and inside_roll(xb, zb, 640):
            continue
        k = 50 / math.hypot(xb - xa, zb - za)                                              # no slit beside the mouths of the Swiss roll
        if inside_roll(xa, za, 640, 60):
            xa, za = lerp(xa, xb, -k), lerp(za, zb, -k)
        elif inside_roll(xb, zb, 640, 60):
            xb, zb = lerp(xb, xa, -k), lerp(zb, za, -k)
        ya, yb, low = height(xa, za), height(xb, zb), min(river_y(xa, za), river_y(xb, zb)) - 70
        dx, dz = xb - xa, zb - za
        l = math.hypot(dx, dz)
        want = (-dz / l, 0, dx / l)       # land lies to the left of a -> b
        u = (xa + za) % 4000
        b += facing([(xa, low, za), (xb, low, zb), (xb, yb, zb), (xa, ya, za)], want, mat="bank", uv=[(u, low), (u + l, low), (u + l, yb), (u, ya)])
        off = lambda x, z, d: (x + want[0] * d, z + want[2] * d)                  # heat: a band of light where the fudge touches the bank
        (xc, zc), (xd, zd), yf, yg = off(xa, za, 5), off(xb, zb, 5), river_y(xa, za) - 6, river_y(xb, zb) - 6
        g += facing([(xc, yf, zc), (xd, yg, zd), (xd, yg + 105, zd), (xc, yf + 105, zc)], want, mat="heat", uv=[(u, 0), (u + l, 0), (u + l, 1), (u, 1)])
        kept.append(((xa, za), (xb, zb)))
    for n, line in enumerate(chain(kept)):
        path, lens = [], [0.0]
        for i, (x, z) in enumerate(line):
            (x0, z0), (x1, z1) = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
            l = math.hypot(x1 - x0, z1 - z0) or 1
            path.append((x, z, -(z1 - z0) / l, (x1 - x0) / l))
            if i:
                lens.append(lens[-1] + math.hypot(x - line[i - 1][0], z - line[i - 1][1]))

        def edge(f, line=line, lens=lens):
            d = f * lens[-1]
            for i in range(len(lens) - 1):
                if d <= lens[i + 1]:
                    return lerp(height(*line[i]), height(*line[i + 1]), (d - lens[i]) / (lens[i + 1] - lens[i])) + 14
            return height(*line[-1]) + 14
        lip += drips(path, edge, "drip_cream", pitch=480, short=34, long=(70, 150), thick=30, seed=n + 40, lite=True, sunk=True)
    a.add("banks", b)
    a.add("bank_heat", g, col=False, ao=False)
    a.add("bank_icing", lip, col=False, ao=False)


def ragged_edges(a, tris, tone):
    """Crumbs, cocoa and sugar are strewn over the border to the next ground, so that it isn't as sharp as cut paper."""
    grid = {}
    for t, _ in tris:
        for gx in range(int(min(p[0] for p in t) // 400), int(max(p[0] for p in t) // 400) + 1):
            for gz in range(int(min(p[1] for p in t) // 400), int(max(p[1] for p in t) // 400) + 1):
                grid.setdefault((gx, gz), []).append(t)

    def ground_at(x, z):
        """Height of the ground as it is drawn, in flat triangles."""
        for t in grid.get((int(x // 400), int(z // 400)), ()):
            (xa, za), (xb, zb), (xc, zc) = t
            d = (zb - zc) * (xa - xc) + (xc - xb) * (za - zc)
            u, v = ((zb - zc) * (x - xc) + (xc - xb) * (z - zc)) / d, ((zc - za) * (x - xc) + (xa - xc) * (z - zc)) / d
            if u > -.002 and v > -.002 and u + v < 1.002:
                return u * height(xa, za) + v * height(xb, zb) + (1 - u - v) * height(xc, zc)
        return None
    # The borders are taken from the finished map, not from the outlines: where two paths meet they go on round the corner.
    owner = {(p, q): (mat, r) for t, mat in tris for p, q, r in ((t[0], t[1], t[2]), (t[1], t[2], t[0]), (t[2], t[0], t[1]))}
    kinds = [("crumbs", "edge_crumbs"), ("cocoa", "edge_cocoa"), ("icing_sugar", "edge_sugar"), ("strawberry_ice", "edge_berry")]
    m, above = Mesh(), set()
    for inner, mt in kinds:
        above.add(inner)
        border = [(p, q) for (p, q), (mat, _) in owner.items() if mat == inner and owner.get((q, p), (None,))[0] not in (None, "vanilla_ice", *above)]
        for line in chain(border):
            closed = line[0] == line[-1]
            pts, normals = [], []
            for p, q in zip(line, line[1:]):
                r, l = owner[(p, q)][1], math.dist(p, q)
                n = ((q[1] - p[1]) / l, -(q[0] - p[0]) / l)
                if (r[0] - p[0]) * n[0] + (r[1] - p[1]) * n[1] > 0:                       # away from the third corner: outwards
                    n = (-n[0], -n[1])
                k = max(1, math.ceil(l / 180))
                pts += [lerp(p, q, i / k) for i in range(k)]
                normals += [n] * k
            pts.append(line[-1])
            normals.append(normals[0] if closed else normals[-1])
            prev, run = None, 0.0
            for i, (x, z) in enumerate(pts):
                n0, n1 = normals[i - 1] if i or closed else normals[0], normals[i]
                if i == 0 and closed:
                    n0 = normals[-2]
                k = 1 + n0[0] * n1[0] + n0[1] * n1[1]
                f = min(1 / k if k > .1 else 9, 1.6 / math.hypot(n0[0] + n1[0], n0[1] + n1[1] + 1e-9)) if k > .02 else 0       # mitred, but no long spikes
                nx, nz = (n0[0] + n1[0]) * f, (n0[1] + n1[1]) * f
                if i:
                    run += math.dist((x, z), pts[i - 1])
                row = [(x + nx * d, ground_at(x + nx * d, z + nz * d), z + nz * d) for d in (-14, 78)]
                if row[0][1] is None or row[1][1] is None:
                    prev = None
                    continue
                if prev:
                    p, q, ru = prev
                    m += facing([(c[0], c[1] + 3, c[2]) for c in (p, q, row[1], row[0])], (0, 1, 0), mat=mt, uv=[(ru, 0), (ru, 1), (run, 1), (run, 0)], smooth=True)
                prev = (*row, run)
    a.add("edges", m.paint(col=tone), col=False, ao=False)


def inside_roll(x, z, r, more=0):
    s, c = math.sin(rad(ROLL_YAW)), math.cos(rad(ROLL_YAW))
    dx, dz = x - ROLL_A[0], z - ROLL_A[1]
    return 40 - more < dx * s + dz * c < ROLL_L + more and abs(dx * c - dz * s) < r + 200


RIM_ENDS = (838, -905)                               # the rim stops at these distances from the axis of the Swiss roll: beside the fudge fall, and in its dough


def roll_side(x, z):
    """How far (x, z) lies to the side of the axis of the Swiss roll."""
    return (x - ROLL_A[0]) * math.cos(rad(ROLL_YAW)) - (z - ROLL_A[1]) * math.sin(rad(ROLL_YAW))


def rim(a):
    m, out, guard = Mesh(), Mesh(), Mesh()
    n = len(PLATE_POLY)
    prof = [(PLATE, 0, None), (7780, 50, "porcelain"), (7970, 116, "plate_band"), (8060, 134, "gold"), (8100, 100, "porcelain"), (8010, -30, "porcelain"),
            (7600, -330, "porcelain"), (6200, -620, "porcelain")]
    reps = round(TAU * PLATE / 620)

    def at(u, r=PLATE):
        """Point u corners round the plate, on the straight line between two of them."""
        p, q, f = PLATE_POLY[int(u) % n], PLATE_POLY[(int(u) + 1) % n], u % 1
        return lerp(p[0], q[0], f) * r / PLATE, lerp(p[1], q[1], f) * r / PLATE

    def ground_(u):
        return lerp(height(*PLATE_POLY[int(u) % n]), height(*PLATE_POLY[(int(u) + 1) % n]), u % 1)

    def ends(r, target, lo, hi):
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if roll_side(*at(mid, r)) < target else (lo, mid)
        return lo
    chips = (0, 46, -30, 34, 0, 52, -10, 0)                                     # the plate is broken here
    first = {r: ends(r, RIM_ENDS[0] + k, 64, 70) for (r, _, _), k in zip(prof, chips)}
    last = {r: ends(r, RIM_ENDS[1], 60, 65) + n for r, _, _ in prof}
    f = lambda u, r, y: (at(u, r)[0], y + ground_(u) * (1 if y > -100 else .4), at(u, r)[1])
    for i in range(64, 64 + n):
        run = 0
        for (r0, y0, _), (r1, y1, mt) in zip(prof, prof[1:]):
            (ua, ub), (va, vb) = [tuple(min(max(u, first[r]), last[r]) for u in (i, i + 1)) for r in (r0, r1)]
            pts = [f(ua, r0, y0), f(ub, r0, y0), f(vb, r1, y1), f(va, r1, y1)]
            l = math.hypot(r1 - r0, y1 - y0)
            v = (0, .97) if mt == "plate_band" else (run, run + l)
            uv = [(ua, v[0]), (ub, v[0]), (vb, v[1]), (va, v[1])]
            run += l
            keep = [k for k in range(4) if math.dist(pts[k], pts[k - 1]) > 1]
            if len(keep) > 2:
                (m if y1 > 0 and y0 >= 0 else out).face(*[pts[k] for k in keep][::-1], mat=mt, smooth=True, uv=[(uv[k][0] * reps / n * 620, uv[k][1]) for k in keep][::-1])
        # the rim is low so that it never hides Mario; a wall nobody sees makes sure that only a jump leads over it
        ua, ub = (min(max(u, first[7780]), last[7780]) for u in (i, i + 1))
        if ub - ua > .01:
            guard += facing([f(ua, 7810, 10), f(ub, 7810, 10), f(ub, 7810, 250), f(ua, 7810, 250)], (-at(ua)[0] - at(ub)[0], 0, -at(ua)[1] - at(ub)[1]))
    a.add("rim", m, max_edge=900)
    a.collision("rim_guard", guard, "SURFACE_NO_CAM_COLLISION")
    # The lawn, the rim and the dough of the Swiss roll don't quite meet. What lies a little below them is only felt by someone who finds the crack.
    skirt = Mesh()
    for i in range(64, 64 + n):
        ua, ub = (min(max(u, first[7780]), last[7780]) for u in (i, i + 1))
        if ub - ua > .01:
            skirt += facing([f(ua, 7615, 0), f(ub, 7615, 0), f(ub, 7665, 0), f(ua, 7665, 0)], (0, 1, 0))
    a.collision("rim_skirt", skirt.move(0, -8, 0), GRASS)
    for n_, (x, _, z), w in ((0, roll_point(-900, 0, -20), 190), (1, (-3335, 0, 6880), 40)):
        a.collision(f"rim_corner{n_}", facing([(x + dx * w, height(x, z) - 14, z + dz * w) for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 1, 0)), GRASS)
    a.add("rim_out", out, col=False, max_edge=2000, ao=False)
    # the broken end: raw china, and the shard that broke off lies on the grass
    face = [f(first[r], r, y) for r, y, _ in prof[:-1]]
    c = tuple(sum(p[k] for p in face) / len(face) for k in range(3))
    chip = Mesh()
    for p, q in zip(face, face[1:] + face[:1]):
        chip += facing([p, q, c], (-math.cos(rad(ROLL_YAW)), 0, math.sin(rad(ROLL_YAW))), mat="chip")
    a.add("rim_chip", chip, col=False, ao=False)
    shape = [(-205, 0), (-60, 46), (130, 112), (218, 132), (258, 98), (150, -24), (-120, -40)]
    m = Mesh()
    for z0, z1, k0, k1 in ((-150, 60, .72, 1), (60, 190, 1, .55)):
        A, B = [[(px * k, py * (.6 + .4 * k), z + (18 if j % 2 else -14)) for j, (px, py) in enumerate(shape)] for z, k in ((z0, k0), (z1, k1))]
        for j in range(len(shape)):
            k = (j + 1) % len(shape)
            mt = ("porcelain", "plate_band", "gold", "porcelain", "porcelain", "porcelain", "porcelain")[j]
            o = (-(shape[k][1] - shape[j][1]), shape[k][0] - shape[j][0], 0)
            m += facing([A[j], A[k], B[k], B[j]], o, mat=mt, uv=[(z0, 0), (z0, .97), (z1, .97), (z1, 0)] if mt == "plate_band" else None)
        for E_, s in ((A, -1), (B, 1)):
            if (s < 0) == (z0 < 0):
                m += facing(E_, (0, 0, s), mat="chip")
    x, _, z = roll_point(1500, 0, 2230)
    a.add("shard", m.rot_x(-7).rot_z(9).rot_y(70).move(x, height(x, z) + 14, z), col=False)
    a.collision("shard_solid", box(-150, -20, -185, 200, 92, 205, None).rot_y(70).move(x, height(x, z), z))


def river(a):
    prof = [(-1.0, 0), (-.34, 0), (.34, 0), (1.0, 0)]
    m = Mesh()
    run = 0.0
    cols = []
    for i, p in enumerate(RIV):
        q0, q1 = RIV[max(0, i - 1)], RIV[min(len(RIV) - 1, i + 1)]
        dx, dz = q1[0] - q0[0], q1[2] - q0[2]
        l = math.hypot(dx, dz)
        if i:
            run += math.dist(p, RIV[i - 1])
        w = RIV_W[i] + 45
        cols.append([((p[0] - dz / l * k * w, p[1], p[2] + dx / l * k * w), (k * w, run)) for k, _ in prof])
    for A, B in zip(cols, cols[1:]):
        for k in range(3):
            q = [A[k], A[k + 1], B[k + 1], B[k]]
            m += facing([v[0] for v in q], (0, 1, 0), mat="fudge", uv=[v[1] for v in q], smooth=True)
    a.add("river", m, ao=False, max_edge=1400)
    lx, lz = LAKE
    a.add("lake", ring_floor(lx, lz, [700, 1080, LAKE_R + 40], LAKE_Y, 0, 360, "fudge_still", 18), ao=False, max_edge=1400)
    # where the river leaves the plate
    end, before = RIV[-1], RIV[-2]
    d = norm((end[0] - before[0], 0, end[2] - before[2]))
    side = (-d[2], 0, d[0])
    fall = [(end[0] + d[0] * f, end[1] - g, end[2] + d[2] * f) for f, g in ((-20, 0), (150, 40), (290, 220), (380, 560), (440, 1200), (480, 2200), (500, 3400))]
    m, run = Mesh(), 0.0
    w = RIV_W[-1] + 45                                                                  # as wide as the river, narrower below
    wide = [w, w - 10, w - 40, w - 80, w - 110, w - 130, w - 140]
    for (p, wp), (q, wq) in zip(zip(fall, wide), zip(fall[1:], wide[1:])):
        l = math.dist(p, q)
        for u0, u1 in ((-1, 0), (0, 1)):
            pts = [(p[0] + side[0] * u * wp, p[1], p[2] + side[2] * u * wp) for u in (u0, u1)] + [(q[0] + side[0] * u * wq, q[1], q[2] + side[2] * u * wq) for u in (u1, u0)]
            m += facing(pts, (d[0], .3, d[2]), mat="fudge_fall", uv=[(u0 * 600, run), (u1 * 600, run), (u1 * 600, run + l), (u0 * 600, run + l)])
        run += l
    a.add("fall", m, col=False, ao=False, max_edge=1600)


# -- the cake -----------------------------------------------------------------------------------------------------
STRATA = [lambda y0, y1: [(y0, y0 + 300, "sp_choc"), (y0 + 300, y0 + 390, "cream", 16), (y0 + 390, y1 - 170, "sp_choc"), (y1 - 170, y1 - 4, "ic_pink")],
          lambda y0, y1: [(y0, y0 + 260, "sp_vanilla"), (y0 + 260, y0 + 330, "jam", 12), (y0 + 330, y1 - 160, "sp_vanilla"), (y1 - 160, y1 - 4, "ic_mint")],
          lambda y0, y1: [(y0, y0 + 230, "sp_pink"), (y0 + 230, y0 + 310, "cream", 14), (y0 + 310, y1 - 150, "sp_pink"), (y1 - 150, y1 - 4, "ic_choc")],
          lambda y0, y1: [(y0, y0 + 220, "sp_vanilla"), (y0 + 220, y0 + 290, "jam", 12), (y0 + 290, y1 - 150, "sp_vanilla"), (y1 - 150, y1 - 4, "ic_white")]]
ICING = ["pink", "mint", "choc", "white"]
DOOR_T = 0.0                                          # angle of the way into the slide, in the wall of the top tier


def cake(a):
    for i, (r, y0, y1) in enumerate(TIERS):
        t0, t1 = (CUT, 360 - CUT) if i < 2 else (0, 360)
        strata = STRATA[i](y0, y1)
        foot = [(-60, *strata[0][1:])] if i == 0 else [strata[0]]
        a.add(f"tier{i + 1}", arc_wall(CX, CZ, r, t0, t1, foot + strata[1:], 7.5 if i < 3 else 15), col=False)
        inner = TIERS[i + 1][0] if i < 3 else 0
        radii = [inner, (inner + r) / 2, r + 10] if i < 3 else [0, 330, 480, 740, r + 10]
        a.add(f"top{i + 1}", ring_floor(CX, CZ, radii, y1, t0, t1, f"ic_{ICING[i]}_s", 7.5 if i < 3 else 15), col=False)
        a.add(f"icing{i + 1}", drips(arc_path(CX, CZ, r, t0, t1), y1, f"drip_{ICING[i]}", pitch=(700, 640, 560, 470)[i],
                                     short=(105, 95, 90, 80)[i], long=((230, 470), (210, 400), (190, 360), (170, 320))[i], thick=LIP, seed=i + 2, closed=i > 1), col=False)
        if i:
            a.add(f"piping{i + 1}", shell_border(CX, CZ, r, y0, t0, t1, "piping", size=(0, 74, 66, 58)[i], step=7.5 if i < 3 else 15), col=False)
    for t in (CUT + 1.2, 360 - CUT - 1.2):                       # the piping begins and ends with a rosette
        x, y, z = C(TIERS[1][0] + 42, t, TIERS[1][1] - 6)
        a.add("piping_ends", dollop(x, y, z, 78, 118, "cream", 8), col=False)
    # collision: walls on the line of the lip, floors split where the ramps begin
    R = [r + LIP for r, _, _ in TIERS]
    s = Mesh()
    s += arc_wall(CX, CZ, R[0], CUT, 360 - CUT, [(-100, Y1, None)])
    s += arc_wall(CX, CZ, R[1], CUT, 360 - CUT, [(Y1 - 40, Y2, None)])
    s += arc_wall(CX, CZ, R[2], 0, 360, [(Y2 - 40, Y3, None)])
    s += arc_wall(CX, CZ, R[3], 0, 360, [(Y3 - 40, Y4, None)])
    for side, th in ((-1, CUT), (1, 360 - CUT)):
        s += radial_wall(CX, CZ, th, R[2], R[0], [(-100, Y1, None)], side, 1) + radial_wall(CX, CZ, th, R[2], R[1], [(Y1, Y2, None)], side, 1)
    s += arc_wall(CX, CZ, R[2], -CUT, CUT, [(-100, Y2, None)])
    a.collision("cake_walls", s)
    f = ring_floor(CX, CZ, [R[1], 2490, R[0]], Y1, CUT, 195, None) + ring_floor(CX, CZ, [2490, R[0]], Y1, 195, 285, None) + \
        ring_floor(CX, CZ, [R[1], 2490, R[0]], Y1, 285, 360 - CUT, None)
    f += ring_floor(CX, CZ, [R[2], 1850, R[1]], Y2, CUT, 60, None) + ring_floor(CX, CZ, [1850, R[1]], Y2, 60, 157.5, None) + \
        ring_floor(CX, CZ, [R[2], 1850, R[1]], Y2, 157.5, 360 - CUT, None)
    f += ring_floor(CX, CZ, [R[3], R[2]], Y3, 0, 360, None) + ring_floor(CX, CZ, [0, R[3]], Y4, 0, 360, None)
    a.collision("cake_floors", f, GRASS)
    f = ring_floor(CX, CZ, [0, R[0] - 20], Y1 - 40, CUT, 360 - CUT, None, 25) + ring_floor(CX, CZ, [0, R[1] - 20], Y2 - 40, CUT, 360 - CUT, None, 25) + ring_floor(CX, CZ, [0, R[2] - 20], Y3 - 40, 0, 360, None, 30)
    a.collision("cake_under", f, GRASS)                                                  # the cake is hollow: this lies under the seams of its floors
    cut(a, R)
    ramps(a, R)
    top(a, R)


GRASS = "SURFACE_NOISE_DEFAULT"
# stairs of cake in the missing slice, each of another flavour: angles, top, outer radius, sponge, filling, top, icing over the edge
STEPS = [(7.5, 22.5, 275, 2230, "sp_pink", "cream", "ic_white_s", "drip_white"), (-7.5, 7.5, 548, 2370, "sp_vanilla", "jam", "ic_jam", "drip_jam"),
         (-22.5, -7.5, Y1, 2490, "sp_mint", "cream", "ic_pink_s", "drip_pink")]
SLICE_ANGLES = [-27, -18, -9, 0, 9, 18, 27]              # corners of the hole in the ground


def cut(a, R):
    inner = TIERS[2][0]
    m = Mesh()
    for side, th in ((-1, CUT), (1, 360 - CUT)):
        s1 = [(-60, *STRATA[0](0, Y1)[0][1:3]), *[b[:3] for b in STRATA[0](0, Y1)[1:3]], (Y1 - 170, Y1 - 64, "sp_choc"), (Y1 - 64, Y1, "ic_pink")]
        s2 = [*[b[:3] for b in STRATA[1](Y1, Y2)[:3]], (Y2 - 160, Y2 - 58, "sp_vanilla"), (Y2 - 58, Y2, "ic_mint")]
        m += radial_wall(CX, CZ, th, inner, TIERS[0][0], s1, side, 3) + radial_wall(CX, CZ, th, inner, TIERS[1][0], s2, side, 2)
        for r, y0, y1 in ((TIERS[0][0], -40, Y1 - 6), (TIERS[1][0], Y1 - 10, Y2 - 6)):       # a line of cream down each corner of the slice
            x, _, z = C(r - 6, th)
            m += cylinder(x, y0, z, 27, y1 - y0, 7, "cream", top=False, bottom=False)
    m += arc_wall(CX, CZ, inner, -CUT, CUT, [(-60, 300, "sp_choc"), (300, 390, "cream"), (390, Y1 - 60, "sp_choc"), (Y1 - 60, Y1, "cream"),
                                             (Y1, Y1 + 260, "sp_vanilla"), (Y1 + 260, Y1 + 330, "jam"), (Y1 + 330, Y2, "sp_vanilla")])
    a.add("cut", m.paint(col=(1.1, 1.08, 1.06)), col=False)
    # the crumbs of the missing slice cover the plate, and the way leads right into the gap
    m = Mesh()
    for t0, t1 in zip(SLICE_ANGLES, SLICE_ANGLES[1:]):
        for r0, r1 in ((R[2] - 20, 2100), (2100, 2590)):
            m += facing([C(r1, t0), C(r1, t1), C(r0, t1), C(r0, t0)], (0, 1, 0), mat="crumbs")
    a.add("slice_floor", m)
    m, s, lip = Mesh(), Mesh(), Mesh()
    for t0, t1, y, r, sponge, fill, topping, drip in STEPS:
        lo, hi = y - 175, y - 105
        bands = [(-60, lo, sponge), (lo, hi, fill), (hi, y, sponge)]
        side = y > 300                                                    # one side looks at the step below: the icing runs down there too
        # the top reaches a little further than the cake, over the beginning of the icing: no gap between them
        m += arc_wall(CX, CZ, r, t0, t1, bands) + ring_floor(CX, CZ, [inner, 1900, r + 9], y, t0, t1 + (.24 if side else 0), topping)
        path = arc_path(CX, CZ, r, t0, t1)
        if side:                                                          # round the corner in one piece
            p, q = C(r, t1), C(inner, t1)
            n = (math.cos(rad(t1)), -math.sin(rad(t1)))
            path = path[:-1] + [(p[0], p[2], math.sin(rad(t1 + k)), math.cos(rad(t1 + k))) for k in (0, 30, 60, 90)] + \
                [(lerp(p[0], q[0], f), lerp(p[2], q[2], f), *n) for f in (.5, 1)]
        lip += drips(path, y, drip, pitch=300, short=44, long=(80, 150), thick=26, seed=int(y), corners=side)
        s += arc_wall(CX, CZ, r + 12, t0, t1, [(-100, y, None)]) + ring_floor(CX, CZ, [R[2], 2090, r] if y == Y1 else [R[2], r + 12], y, t0, t1, None)
        if side:
            m += radial_wall(CX, CZ, t1, inner, r, bands, 1, 3)
            s += radial_wall(CX, CZ, t1, R[2], r + 12, [(-100, y, None)], 1, 1)
    a.add("steps", m.paint(col=(1.08, 1.06, 1.05)), col=False)
    a.add("steps_icing", lip, col=False)
    a.collision("steps_solid", s, GRASS)
    # crumbs that fell out
    rng = random.Random(7)
    m, s = Mesh(), Mesh()
    for i, (th, r) in enumerate(((-20.5, 2790), (-17, 2660), (-21.5, 3010), (20, 2720), (22.5, 2960), (17.5, 2520), (-12.5, 2620), (24.5, 3230), (-25, 3300))):
        x, _, z = C(r, th)
        s_ = (92, 64, 58, 100, 60, 70, 48, 66, 74)[i]
        m += modify_crumb(x, z, s_, rng.random() * 90, ("sp_pink", "sp_vanilla", "sp_mint")[i % 3])
        s += cylinder(x, -20, z, s_ * .9, s_ * 1.25 + 8, 6, None)
    a.add("crumbs3d", m, col=False)
    a.collision("crumbs_solid", s)
    # the way out of the slide: a hole above the first step with a tongue of icing hanging out of it
    p = C(R[2] - 6, 15.5, 275)
    arch_mouth(a, (p[0], p[1] + 84, p[2]), 15, "ic_pink", w=230, h=270)
    prof = [(-10, 92), (50, 84), (110, 60), (165, 26), (215, 4), (240, 0)]
    m, s = Mesh(), Mesh()
    for (z0, y0), (z1, y1) in zip(prof, prof[1:]):
        m += facing([(-92, y0, z0), (92, y0, z0), (92, y1, z1), (-92, y1, z1)], (0, 1, .3), mat="ic_pink_s", smooth=True)
        for k in (-1, 1):
            m += facing([(92 * k, -4, z0), (92 * k, y0, z0), (92 * k, y1, z1), (92 * k, -4, z1)], (k, 0, 0), mat="ic_pink")
    m += tube([(-92, y + 6, z) for z, y in prof], 15, 5, "ic_white") + tube([(92, y + 6, z) for z, y in prof], 15, 5, "ic_white")
    a.add("tongue", m.rot_y(15.5).move(*p), col=False)
    s = facing([(-100, 92, -10), (100, 92, -10), (100, 0, 236), (-100, 0, 236)], (0, 1, 0))
    s += facing([(100, -10, -10), (100, 92, -10), (100, 0, 236)], (1, 0, 0)) + facing([(-100, -10, -10), (-100, 92, -10), (-100, 0, 236)], (-1, 0, 0))
    a.collision("tongue_solid", s.rot_y(15.5).move(*p), "SURFACE_NOT_SLIPPERY")


def modify_crumb(x, z, s, yaw, mt):
    return bevel_box(0, 0, 0, s * 2, s * 1.3, s * 1.7, s * .4, mt, yaw).rot_x(8).move(x, -10, z)


def arch_mouth(a, p, yaw, mt, bars=False, w=300, h=420):
    """A dark tunnel mouth on a wall with a piped frame."""
    r = w / 2
    pts = [(-r, 0)] + [(-r * math.cos(math.pi * i / 8), h - r + r * math.sin(math.pi * i / 8)) for i in range(9)] + [(r, 0)]
    m = facing([(x, y, 5) for x, y in pts], (0, 0, 1), mat="tunnel", uv=[(x / w + .5, y / h) for x, y in pts])
    path = [(x * 1.13, y if y == 0 else y + (y - (h - r)) / r * 18 + 6, 12) for x, y in pts]
    m += tube(path, 34, 6, mt)
    if bars:
        for x in (-.5, 0, .5):
            m += cylinder(x * r * 1.1, 0, 14, 15, h - r + r * math.sqrt(1 - (x * 1.1) ** 2), 5, "cane", top=False, bottom=False)
    a.add("mouth" + mt, m.rot_y(yaw).move(*p), col=False, ao=False)


RAMP1 = [(30, 0), (56.25, 410), (63.75, 410), (90, Y1), (105, Y1)]
RAMP2 = [(195, Y1), (270, Y2), (285, Y2)]
RAMP3 = [(60, Y2), (142.5, Y3), (157.5, Y3)]
BALCONY = (3240 + 170, 60, 330)                      # radius, angle, size of the biscuit beside the first ramp


def ramps(a, R):
    for k, (r0, r1, st, yb) in enumerate(((R[0], 3240, RAMP1, -80), (R[1], 2490, RAMP2, Y1 - 10), (R[2], 1850, RAMP3, Y2 - 10))):
        step = 3.75 if k == 0 else 7.5
        y0, y1 = TIERS[k][1:]                                                             # wafers lie on the same layers as the tier beside them
        layers = [(lo if n else -100, hi if n < 2 else 1e5, m) for n, (lo, hi, m) in enumerate(b[:3] for b in STRATA[k](y0, y1)[:3])]
        a.add(f"ramp{k + 1}", arc_ramp(CX, CZ, r0, r1, st, yb, "wafer", layers, step=step), col=False)
        a.collision(f"ramp_solid{k + 1}", arc_ramp(CX, CZ, r0 - 9, r1, st, yb, "wafer", [(-1e5, 1e5, "wafer")], step=step, wafer=("wafer", 0)), "SURFACE_NOT_SLIPPERY")
        # sweets along the outer edge, a kerb that can be jumped over
        m, n = Mesh(), 0
        ts = arc_steps(st[0][0] + 6, st[-1][0] - 3, 8.5 if k == 0 else (11 if k == 1 else 15))
        for t in ts:
            y = next(lerp(ya, yb_, (t - ta) / (tb - ta)) for (ta, ya), (tb, yb_) in zip(st, st[1:]) if ta <= t <= tb)
            if k == 0 and 54 < t < 66:
                continue
            m += gumdrop(*C(r1 - 46, t, y), 46, "gum_" + "rygpo"[n % 5], 7)
            n += 1
        a.add(f"kerb{k + 1}", m, col=False)
    # the end of the second wafer: mint icing that ran over it, piping at its foot, and a cane for those who don't like walking round
    t, yt = RAMP2[-1]
    p, q = C(R[1] - 30, t), C(2490, t)
    n = (math.cos(rad(t)), -math.sin(rad(t)))
    a.add("ramp_end", drips([(p[0], p[2], *n), (lerp(p[0], q[0], .5), lerp(p[2], q[2], .5), *n), (q[0], q[2], *n)], yt + 3, "drip_mint", pitch=170, short=120, long=(200, 400), thick=34, seed=5), col=False)
    m = Mesh()
    for i in range(5):
        x, y, z = lerp(p, q, (i + .5) / 5)
        m += dollop(x + n[0] * 34, Y1 - 4, z + n[1] * 34, 58, 74, "cream", 7, 20 * i)
    a.add("ramp_end_piping", m, col=False)
    x, y, z = C(2290, t + 3.4)
    a.add("ramp_cane", candy_cane(x, Y1, z, 860, 200, 34, 90), col=False)
    a.obj("MODEL_NONE", "bhvPoleGrabbing", (x, Y1, z), 0, "86 << 16", note="cane at the end of the second ramp")
    # a biscuit halfway up the first ramp: room to step aside; somebody has had a bite of it
    r, th, size = BALCONY
    x, _, z = C(r, th)
    out = []
    for i in range(18):
        t = 360 * i / 18 + 10
        k = abs((t + 180) % 360 - 180)
        out.append((size - 120 + 34 * (i % 2) if k < 31 else size, t + th))
    m = [(x + k * math.sin(rad(t)), z + k * math.cos(rad(t))) for k, t in out]
    a.add("balcony", prism(m, 352, 418, {"top": "biscuit", "side": "biscuit_side", "bottom": "biscuit_side"}))
    a.add("balcony_leg", cylinder(x, -60, z, 90, 460, 8, "cane_solid", top=False, bottom=False))


CANDLES = [(610, 36 + 72 * i) for i in range(5)]


HUB = Y4 + 105                                       # the cushion in the middle of the candles
CROWN_Y = Y4 + 800                                   # lower edge of the topper: a jump off a candle passes below it


def top(a, R):
    m = cylinder(CX, Y4 - 10, CZ, 238, 115, 18, {"side": "ic_pink", "top": "ic_pink_s"}, bottom=False)
    m += shell_border(CX, CZ, 236, Y4, 0, 360, "piping", size=92, step=15) + shell_border(CX, CZ, 224, HUB - 14, 0, 360, "piping_pink", size=30, step=18)
    a.add("rosette", m, col=False)
    a.collision("rosette_solid", prism(circle(CX, CZ, 244, 10), Y4 - 40, HUB, None), GRASS)
    m = Mesh()
    for i in range(5):
        x, y, z = C(790, 72 * i, Y4 - 4)
        m += berry(x, y, z, 76, 72 * i + 20, crown=True)
        a.collision(f"berry_top{i}", cylinder(x, Y4 - 20, z, 74, 140, 6, None))
    a.add("top_berries", m, col=False)
    topper(a)
    # sugar cubes up to the top tier, and big fruit on the ledges
    m = Mesh()
    for t, h, yaw in ((296, 200, 14), (314, 404, -8)):
        x, _, z = C(R[3] + 165, t)
        n = 1 if h < 300 else 2
        for k in range(n):
            m += bevel_box(x, Y3 - 4 + k * 204, z, 330 - 26 * k, 207, 330 - 26 * k, 22, "sugar_white", t + yaw * (1 - 2 * k))
    a.add("sugar_steps", m)
    x, y, z = C(R[3] + 285, 305, Y3 - 6)                               # icing between the two, no crack to slip into
    a.add("sugar_mortar", dollop(x, y, z, 84, 205, "cream", 7), col=False)
    a.collision("sugar_mortar_solid", prism([C(r_, t)[::2] for r_, t in ((R[3] - 20, 299), (R[3] + 292, 301.5), (R[3] + 292, 308.5), (R[3] - 20, 311))], Y3 - 20, Y3 + 188, None))
    arch_mouth(a, C(R[3] - 4, DOOR_T, Y3), DOOR_T, "ic_white", w=330, h=440)
    arch_mouth(a, C(JAW_HOLE[0], JAW_HOLE[1], Y1 - 6), JAW_HOLE[1], "red", w=430, h=440)
    fruit = [(0, 2190, 336, 104), (0, 2200, 303, 112), (0, 2590, 316, 118), (1, 1950, 180, 96), (1, 1940, 232, 104), (1, 1930, 316, 92), (2, 1370, 30, 90), (2, 1370, 205, 86), (2, 1360, 262, 90),
             (0, 2590, 50, 120)]
    m = Mesh()
    for i, (tier, r, t, s) in enumerate(fruit):
        x, y, z = C(r, t, TIERS[tier][2] - 4)
        if i % 3 == 1:
            m += cherry(x, y, z, s * .9, yaw=t)
            h = s * 1.3
        else:
            m += berry(x, y, z, s, t, 6)
            h = s * 1.45
        a.collision(f"fruit{i}", cylinder(x, y - 20, z, s * .92, h + 20, 7, None))
    a.add("fruit", m, col=False)


def topper(a):
    """Whose birthday it is: a crown of gilded marzipan on two sticks over the cushion. It can be seen from the whole plate."""
    y, z, t = CROWN_Y, CZ + 90, 34                                   # t: half its thickness
    w, h = 330, 250
    # outline from the left foot round: five points, the middle one highest
    tips = [(-w - 40, h * .92), (-w * .55, h * 1.02), (0, h * 1.28), (w * .55, h * 1.02), (w + 40, h * .92)]
    dips = [(-w * .74, h * .46), (-w * .27, h * .44), (w * .27, h * .44), (w * .74, h * .46)]
    top_ = [p for pair in zip(tips, dips + [None]) for p in pair if p]
    out = [(w * .92, 0), *top_[::-1], (-w * .92, 0)]
    mid = lambda k: [(CX + px * k, y + h * .42 + (py - h * .42) * k) for px, py in out]
    m = Mesh()
    outer, inner = mid(1), mid(.90)
    for s in (1, -1):
        m += facing([(px, py, z + s * t) for px, py in inner], (0, 0, s), mat="crown")
        for i in range(len(out)):
            j = (i + 1) % len(out)
            m += facing([(*outer[i], z + s * (t - 22)), (*outer[j], z + s * (t - 22)), (*inner[j], z + s * t), (*inner[i], z + s * t)],
                        ((outer[i][0] + outer[j][0]) / 2 - CX, (outer[i][1] + outer[j][1]) / 2 - y - h * .4, s * 200), mat="crown")
        m += box(CX - w * .95, y - 8, z, CX + w * .95, y + 64, z + s * (t + 14), "crown")
        for i, c in enumerate("rpgpr"):                              # jewels
            m += gumdrop(0, 0, 0, 27 if i % 2 else 34, "gum_" + c, 6).rot_x(90 * s).move(CX + w * .36 * (i - 2), y + 28, z + s * (t + 14))
        m += spun([(62, -8), (58, 16), (36, 38), (0, 46)], 10, "jam", 150).rot_x(90 * s).move(CX, y + 150, z + s * t)
    for i in range(len(out)):
        j = (i + 1) % len(out)
        (px, py), (qx, qy) = outer[i], outer[j]
        d = ((px + qx) / 2 - CX, (py + qy) / 2 - y - h * .4, 0)
        n = (qy - py, px - qx, 0)
        m += facing([(px, py, z - t + 22), (qx, qy, z - t + 22), (qx, qy, z + t - 22), (px, py, z + t - 22)], n if dot(n, d) > 0 else (-n[0], -n[1], 0), mat="crown")
    for i, (px, py) in enumerate(tips):
        m += sphere(CX + px, y + py + 22, z, 46 if i == 2 else 36, 10, 6, ("pearl", "crown_blue", "crown_pink", "crown_blue", "pearl")[i])
    for k in (-1, 1):
        x, _, sz = C(292, 72 * k)
        m += tube([(x, Y4 - 30, sz), (x, y + 40, sz)], 24, 8, "cane", caps=False) + dollop(x, Y4 - 4, sz, 66, 62, "cream", 7)
        a.collision(f"topper_stick{k}", cylinder(x, Y4 - 30, sz, 30, y - Y4 + 40, 6, None), "SURFACE_NO_CAM_COLLISION")
    a.add("topper", m, col=False, ao=False)
    a.collision("topper_solid", box(CX - w, y, z - t - 10, CX + w, y + h * .62, z + t + 10), "SURFACE_NO_CAM_COLLISION")


# -- around the cake ----------------------------------------------------------------------------------------------
def arena(a):
    lx, lz = LAKE
    n = 28
    pts = []
    for i in range(n * 2):
        r = 1000 if i % 2 == 0 else 940
        pts.append((lx + r * math.sin(TAU * i / (n * 2)), lz + r * math.cos(TAU * i / (n * 2))))
    # golden in the middle, charred towards the edge, with a ring where the baking tin was
    def baked(p):
        d = math.hypot(p[0] - lx, p[2] - lz)
        k = 1 - .74 * smoothstep(640, 900, d) - (.34 if abs(d - 560) < 5 else 0)
        return (k * 1.0, k * .97, k * .95)
    m = Mesh()
    m += Mesh().face(*[(x, 236, z) for x, z in circle(lx, lz, 300, n)], mat="biscuit_top")
    m += ring_floor(lx, lz, [300, 535, 560, 585, 720, 860], 236, 0, 360, "biscuit_top", 360 / n)
    a.add("arena_top", m.paint(col=baked), col=False)
    rim_, wall, heat = Mesh(), Mesh(), Mesh()
    corner = circle(lx, lz, 860, n)
    ring = [corner[i // 2] if i % 2 == 0 else tuple((s + t) / 2 for s, t in zip(corner[i // 2], corner[(i // 2 + 1) % n])) for i in range(n * 2)]
    for i in range(n * 2):
        p, q = pts[i], pts[(i + 1) % (n * 2)]
        pi, qi = ring[i], ring[(i + 1) % (n * 2)]
        rim_ += facing([(pi[0], 236, pi[1]), (qi[0], 236, qi[1]), (q[0], 240, q[1]), (p[0], 240, p[1])], (0, 1, 0), mat="burnt_edge")
        k = 1.006
        (hx, hz), (jx, jz) = (lx + (p[0] - lx) * k, lz + (p[1] - lz) * k), (lx + (q[0] - lx) * k, lz + (q[1] - lz) * k)
        heat += facing([(hx, LAKE_Y - 6, hz), (jx, LAKE_Y - 6, jz), (jx, LAKE_Y + 88, jz), (hx, LAKE_Y + 88, hz)], (hx - lx, 0, hz - lz), mat="heat", uv=[(i * 100, 0), (i * 100 + 100, 0), (i * 100 + 100, 1), (i * 100, 1)])
        o = norm((p[0] + q[0] - 2 * lx, 0, p[1] + q[1] - 2 * lz))
        wall += facing([(p[0], -40, p[1]), (q[0], -40, q[1]), (q[0], 240, q[1]), (p[0], 240, p[1])], o, mat="burnt_edge", uv=[(i * 100, -40), (i * 100 + 100, -40), (i * 100 + 100, 240), (i * 100, 240)])
    a.add("arena_rim", rim_ + wall, col=False)
    a.add("arena_heat", heat, col=False, ao=False)
    a.collision("arena_solid", prism(circle(lx, lz, 975, 28), -40, 238, None), "SURFACE_NOT_SLIPPERY")
    # two wafers lead across
    p0, p1 = (-2640, -4880), (-3262, -4747)                                             # its end lies on the biscuit
    L_ = math.dist(p0, p1)
    yaw = math.degrees(math.atan2(p1[0] - p0[0], p1[1] - p0[1]))
    y0 = height(*p0)
    m = road([(p0[0], y0 + 6, p0[1]), (lerp(p0[0], p1[0], .8), 246, lerp(p0[1], p1[1], .8)), (p1[0], 246, p1[1])], 330, {"top": "wafer", "side": "wafer_edge", "bottom": "wafer_edge"}, 46)
    a.add("arena_bridge", m)
    s, c = math.sin(rad(yaw)), math.cos(rad(yaw))
    posts, solid = Mesh(), Mesh()
    for side in (-1, 1):
        x, z = lerp(p0[0], p1[0], .05) + c * side * 210, lerp(p0[1], p1[1], .05) - s * side * 210      # none at the biscuit: they'd stand before the camera
        posts += cylinder(x, -30, z, 34, 390, 7, "cane_solid", top=False, bottom=False) + gumdrop(x, 356, z, 62, "gum_r", 7)
        solid += cylinder(x, -30, z, 40, 430, 6, None)
    a.collision("arena_posts_solid", solid)
    a.add("arena_posts", posts, col=False)
    # what became of the other biscuits: burnt halves that stick in the shore like fins. The wafer leads over at 102 degrees: none within 45 of it
    rng = random.Random(3)
    m, solid = Mesh(), Mesh()
    for t, r in ((20, 235), (262, 250), (152, 260), (180, 225), (207, 270), (332, 240)):
        x, y, z = pol(lx, lz, LAKE_R + 205, t)
        y, lean, yaw = height(x, z), rng.uniform(10, 24), t + 90 + rng.uniform(-30, 30)
        m += broken_biscuit(r, 62, rng).rot_x(lean).rot_y(yaw).move(x, y - 34, z)
        solid += box(-r * .84, -40, -44, r * .84, r * .72, 60, None).rot_y(yaw).move(x, y, z)
    a.add("crusts", m, col=False)
    a.collision("crusts_solid", solid)


def broken_biscuit(r, thick, rng):
    """The upper half of a round biscuit with a wavy rim, standing on its broken edge, 0 at the foot."""
    rim_ = []
    for i in range(17):
        t = -86 + 172 * i / 16
        rr = r * (1 if i % 2 else .93)
        rim_.append((rr * math.sin(rad(t)), rr * math.cos(rad(t))))
    foot = [(rim_[-1][0], -60), (rim_[0][0], -60)]
    out = rim_ + foot
    m = Mesh()
    for s in (1, -1):
        m += facing([(x, y, s * thick / 2) for x, y in out], (0, 0, s), mat="burnt")
    for i, (p, q) in enumerate(zip(out, out[1:] + out[:1])):
        n = (p[0] + q[0], p[1] + q[1], 0)
        m += facing([(*p, -thick / 2), (*q, -thick / 2), (*q, thick / 2), (*p, thick / 2)], n, mat="burnt_edge")
    return m.paint(col=lambda p: (1 - .45 * smoothstep(r * .6, r, math.hypot(p[0], p[1])),) * 3)


BRIDGE_RISE = 235


def bridge(a):
    """The wafer bridge over the fudge river."""
    p0, p1, n = (-3760, 640), (-5230, 400), 8
    y0, y1 = height(*p0) + 4, height(*p1) + 4
    path = [(lerp(p0[0], p1[0], i / n), lerp(y0, y1, i / n) + BRIDGE_RISE * math.sin(math.pi * i / n), lerp(p0[1], p1[1], i / n)) for i in range(n + 1)]
    a.add("bridge", road(path, 380, {"top": "wafer", "side": "wafer_edge", "bottom": "wafer_edge"}, 64))
    m = Mesh()
    d = norm((p1[0] - p0[0], 0, p1[1] - p0[1]))
    s = (-d[2], d[0])
    for side in (-1, 1):
        rail = [(p[0] + s[0] * side * 176, p[1] + 150, p[2] + s[1] * side * 176) for p in path]
        m += tube(rail, 17, 5, "cane")
        for i in range(0, n + 1, 1):
            x, y, z = path[i]
            x, z = x + s[0] * side * 176, z + s[1] * side * 176
            big = i in (0, n)
            m += cylinder(x, y - 10, z, 30 if big else 13, 250 if big else 165, 6, "cane" if big else "stick", top=False, bottom=False)
            if big:
                m += gumdrop(x, y + 236, z, 56, "gum_p", 7)
    a.add("bridge_rail", m, col=False)
    rail = Mesh()
    for side in (-1, 1):
        for p, q in zip(path, path[1:]):
            o = (s[0] * side, 0, s[1] * side)
            for k, off in ((-1, 160), (1, 196)):
                pts = [(p[0] + s[0] * side * off, p[1] - 40, p[2] + s[1] * side * off), (q[0] + s[0] * side * off, q[1] - 40, q[2] + s[1] * side * off),
                       (q[0] + s[0] * side * off, q[1] + 110, q[2] + s[1] * side * off), (p[0] + s[0] * side * off, p[1] + 110, p[2] + s[1] * side * off)]
                rail += facing(pts, (o[0] * k, 0, o[2] * k))
            top_ = [(p[0] + s[0] * side * 160, p[1] + 110, p[2] + s[1] * side * 160), (q[0] + s[0] * side * 160, q[1] + 110, q[2] + s[1] * side * 160),
                    (q[0] + s[0] * side * 196, q[1] + 110, q[2] + s[1] * side * 196), (p[0] + s[0] * side * 196, p[1] + 110, p[2] + s[1] * side * 196)]
            rail += facing(top_, (0, 1, 0))
    a.collision("bridge_rail_solid", rail, "SURFACE_NO_CAM_COLLISION")


def bell_arches(a):
    """Five arches of candy cane over the river. The bells that hang in them are objects."""
    canes, trim, solid = Mesh(), Mesh(), Mesh()
    for n, d in enumerate(BELLS):
        mid, yaw = river_at(d)
        w = river_half(d) + 78
        feet = [river_side(d, s * w) for s in (-1, 1)]
        ground_ = [height(p[0], p[2]) for p in feet]
        top_ = mid[1] + BELL_Y + 60
        path = []
        for i in range(17):
            t = math.pi * i / 16
            k = -math.cos(t)                                               # -1 one foot, 1 the other
            low = lerp(ground_[0], ground_[1], (k + 1) / 2) + 250
            x, _, z = river_side(d, k * w)
            path.append((x, low + (top_ - low) * math.sin(t) ** .8, z))
        path = [(feet[0][0], ground_[0] - 60, feet[0][2])] + path + [(feet[1][0], ground_[1] - 60, feet[1][2])]
        canes += tube(path, 44, 7, "cane" if n % 2 == 0 else "cane_green")
        for p, g in zip(feet, ground_):
            trim += dollop(p[0], g - 8, p[2], 104, 96, "cream", 8, n * 20)
            solid += cylinder(p[0], g - 60, p[2], 62, 360, 6, None)
        # a bow of icing where the bell hangs
        bow = dollop(0, 34, 0, 62, 70, "cream", 7)
        for s in (-1, 1):
            bow += sphere(0, 0, 0, 58, 8, 5, "ic_pink").scale(1.5, .85, .55).rot_z(-24 * s).move(80 * s, 14, 0)
            bow += facing([(16 * s, 0, 22), (64 * s, -128, 30), (112 * s, -112, 30), (48 * s, 8, 22)], (0, 0, 1), mat="ic_pink") + facing([(16 * s, 0, -22), (64 * s, -128, -30), (112 * s, -112, -30), (48 * s, 8, -22)], (0, 0, -1), mat="ic_pink")
        trim += bow.rot_y(yaw).move(mid[0], top_, mid[2])
    a.add("bell_arches", canes, col=False)
    a.add("bell_trim", trim, col=False)
    a.collision("bell_posts", solid, "SURFACE_NO_CAM_COLLISION")


def piers(a):
    """Wafers on sticks that lead down to the cookies: one to get on above the first bell, one to get off behind the Swiss roll."""
    for d, end, back, y1, wide in PIERS:
        yaw = river_at(d)[1]
        start_ = river_half(d) + back
        p0, p1 = river_side(d, start_ + 160), river_side(d, end)
        q = river_side(d, start_)
        y0 = height(p0[0], p0[2]) + 22                                                  # over the icing of the bank
        path = [(p0[0], y0, p0[2]), (q[0], y0, q[2]), (p1[0], y1, p1[2])]
        a.add(f"pier{d}", road(path, wide, {"top": "wafer", "side": "wafer_edge", "bottom": "wafer_edge"}, 44))
        m = Mesh()
        for s in (-1, 1):
            for f, up_ in ((.96, 0), (.45, 0)):
                c = lerp(start_, end, f)
                x, _, z = river_side(d + s * (wide / 2 - 29), c)
                m += cylinder(x, -380, z, 22, lerp(y0, y1, f) + 350, 6, "stick", top=False, bottom=False)
            x, _, z = river_side(d + s * (wide / 2 + 43), start_ + 95)                  # gumdrops mark the way
            m += gumdrop(x, height(x, z), z, 60, "gum_" + ("p" if d < 9000 else "g"))
        if d > 9000:                                                                    # behind it the fudge falls off the plate: a railing on that side
            at = lambda f, off, up_: (lambda p: (p[0], lerp(y0, y1, f) + up_, p[2]))(river_side(d + off, lerp(start_, end, f)))
            e = wide / 2 - 14
            m += tube([at(.08, e, 128), at(.52, e, 128), at(1, e, 128)], 17, 5, "cane")
            for f in (.08, .52, 1):
                p = at(f, e, -10)
                m += cylinder(*p, 26 if f != .52 else 13, 190 if f != .52 else 145, 6, "cane" if f != .52 else "stick", top=False, bottom=False)
                if f != .52:
                    m += gumdrop(p[0], p[1] + 178, p[2], 46, "gum_g", 7)
            up = river_side(d - 1, 0), river_side(d + 1, 0)
            o = norm((up[1][0] - up[0][0], 0, up[1][2] - up[0][2]))
            wall = Mesh()
            for k, off in ((-1, e - 16), (1, e + 16)):
                wall += facing([at(0, off, -50), at(1.03, off, -50), at(1.03, off, 170), at(0, off, 170)], (o[0] * k, 0, o[2] * k))
            wall += facing([at(0, e - 16, 170), at(1.03, e - 16, 170), at(1.03, e + 16, 170), at(0, e + 16, 170)], (0, 1, 0))
            a.collision(f"pier_rail{d}", wall, "SURFACE_NO_CAM_COLLISION")
        a.add(f"pier_trim{d}", m, col=False)


def cap(fn, us, limits, rows, mat, thick, side=None, closed=False):
    """Thick icing on a round surface, with a dripping edge that bends back onto it. fn(u, v, lift) -> point, v from 0 to its limit."""
    m = Mesh()
    pairs = list(zip(range(len(us)), list(range(1, len(us))) + ([0] if closed else [])))
    middle = fn(us[0], 0, -400)
    for i, j in pairs:
        for k in range(rows + 1):
            if k < rows:
                f0, f1 = k / rows, (k + 1) / rows
                l0, l1 = thick, thick * (1 if k < rows - 1 else .82)
            else:
                f0 = f1 = 1
                l0, l1 = thick * .82, -10
            q = [fn(us[i], f0 * limits[i], l0), fn(us[i], f1 * limits[i], l1), fn(us[j], f1 * limits[j], l1), fn(us[j], f0 * limits[j], l0)]
            q = [p for x, p in enumerate(q) if all(math.dist(p, o) > 1 for o in q[:x])]
            if len(q) < 3 or (len(q) == 3 and min(math.dist(a_, b_) for a_, b_ in zip(q, q[1:] + q[:1])) < 9):
                continue
            c = tuple(sum(p[n] for p in q) / len(q) for n in range(3))
            if k < rows:
                o, i_ = fn(us[i], (f0 + f1) / 2 * limits[i], 100), fn(us[i], (f0 + f1) / 2 * limits[i], 0)
                want = tuple(a_ - b_ for a_, b_ in zip(o, i_))
            else:
                o, i_ = fn(us[i], limits[i] + .05, 0), fn(us[i], limits[i], 0)
                want = tuple(a_ - b_ for a_, b_ in zip(o, i_))
            m += facing(q, want, mat=mat if k < rows else (side or mat), smooth=True)
    return m


ROLL_R, ROLL_IN, ROLL_Y = 1050, 770, -200             # outside, inside, height of its axis
LEDGES = [(-545, 1370, 390, 720), (545, 600, 390, 720)]      # in the tunnel: x, z, width, length. The first one has the star
STAR3 = (-606, 1470)                                 # on it, against the wall, under a glass dome
PANE_Y = 215                                         # lower edge of the panes of sugar glass: fanlights, high above whoever comes in


def roll(a):
    """Swiss roll lying over the end of the river; the raft goes through."""
    R, r, cy, n = ROLL_R, ROLL_IN, ROLL_Y, 20
    rot = lambda m: m.rot_y(ROLL_YAW).move(ROLL_A[0], cy, ROLL_A[1])
    P_ = lambda rr, i, z: (rr * math.sin(TAU * i / n), rr * math.cos(TAU * i / n), z)
    body, ends, inner = Mesh(), Mesh(), Mesh()
    for i in range(n):
        for z0, z1 in ((0, 660), (660, 1320), (1320, ROLL_L)):
            u = i * TAU * R / n
            body += facing([P_(R, i, z0), P_(R, i + 1, z0), P_(R, i + 1, z1), P_(R, i, z1)], P_(1, i + .5, 0), mat="sp_pink", smooth=True, uv=[(u, z0), (u + 330, z0), (u + 330, z1), (u, z1)])
            u = i * TAU * r / n
            inner += facing([P_(r, i, z0), P_(r, i + 1, z0), P_(r, i + 1, z1), P_(r, i, z1)], P_(-1, i + .5, 0), mat="cream", smooth=True, uv=[(u, z0), (u + 242, z0), (u + 242, z1), (u, z1)])
        for z, s in ((0, -1), (ROLL_L, 1)):
            ends += facing([P_(r, i, z), P_(r, i + 1, z), P_(R, i + 1, z), P_(R, i, z)], (0, 0, s), mat="sp_pink")
    spiral = Mesh()
    N = 44
    for z, s in ((0, -1), (ROLL_L, 1)):
        for i in range(N):
            t0, t1 = i / N, (i + 1) / N
            q = []
            for t, w in ((t0, 0), (t1, 0), (t1, 1), (t0, 1)):
                rr = lerp(1006, r + 14, t) - w * 54
                q.append((max(rr, r) * math.sin(TAU * 1.72 * t), max(rr, r) * math.cos(TAU * 1.72 * t), z))
            spiral += facing(q, (0, 0, s), mat="cream_decal")
    a.add("roll", rot(body), col=False)
    a.add("roll_in", rot(inner.paint(col=(1.12, 1.08, 1.05))), col=False)
    a.add("roll_ends", rot(ends))
    a.add("roll_spiral", rot(spiral), col=False, ao=False)
    # What is solid: upright walls where Mario walks (round ones would let him in, they count as floors), round above his head.
    up = lambda x, k: math.sqrt(k * k - x * x)
    xo, xi = 962, 742
    solid = Mesh()
    arc = [xo] + [R * math.sin(rad(t)) for t in (54, 36, 18, 0)]
    roof = [(xi, 430), (560, 545), (300, 700), (0, r - 6)]             # higher at the sides than it looks: whoever bounces off the fudge there shall not bump his head
    z0, z1 = 0, ROLL_L
    for s in (1, -1):
        solid += facing([(s * xo, 40, z0), (s * xo, 40, z1), (s * xo, up(xo, R), z1), (s * xo, up(xo, R), z0)], (s, 0, 0))
        solid += facing([(s * xi, -260, z0), (s * xi, -260, z1), (s * xi, roof[0][1], z1), (s * xi, roof[0][1], z0)], (-s, 0, 0))
        for p, q in zip(arc, arc[1:]):
            solid += facing([(s * p, up(p, R), z0), (s * p, up(p, R), z1), (s * q, up(q, R), z1), (s * q, up(q, R), z0)], (0, 1, 0))
        for p, q in zip(roof, roof[1:]):
            solid += facing([(s * p[0], p[1], z0), (s * p[0], p[1], z1), (s * q[0], q[1], z1), (s * q[0], q[1], z0)], (0, -1, 0))
    a.collision("roll_solid", rot(solid))
    # icing poured over the back
    rng = random.Random(5)
    us, lim_l, lim_r = [], [], []
    for i in range(7):
        L1, L2 = rng.uniform(.85, 1.25), rng.uniform(.85, 1.25)
        for u, k in zip(DRIP_U, DRIP_L):
            us.append(-18 + (i + u) * (ROLL_L + 36) / 7)
            lim_l.append(.62 + (L1 - .62) * k)
            lim_r.append(.62 + (L2 - .62) * k)
    us.append(ROLL_L + 18); lim_l.append(.62); lim_r.append(.62)
    fn = lambda s: lambda u, v, d: ((R + d) * math.sin(v * s), (R + d) * math.cos(v * s), u)
    g = cap(fn(1), us, lim_r, 4, "ic_white_s", 34, side="ic_white") + cap(fn(-1), us, lim_l, 4, "ic_white_s", 34, side="ic_white")
    a.add("roll_icing", rot(g), col=False)
    m = Mesh()
    for i, z in enumerate((260, 700, 1140, 1580)):
        m += dollop(0, R + 24, z, 120, 150, "cream", 8) + berry(0, R + 138, z, 66, i * 70)
    a.add("roll_dollops", rot(m), col=False)
    for z in (260, 700, 1140, 1580):
        a.collision(f"roll_dollop{z}", rot(cylinder(0, R - 30, z, 105, 170, 6, None)))
    # ledges: the star on the first, a rest and some coins on the second. They go through the wall of the tunnel, no gap to slide into
    m, s = Mesh(), Mesh()
    for x, z, w, d in LEDGES:
        m += bevel_box(x * 1.06, -190, z, w + 60, 230, d, 30, {"top": "ic_choc_s", "side": "sp_vanilla", "edge": "ic_choc"})
        m += drips([(x - math.copysign(w / 2 - 6, x), z - d / 2 + 34, -math.copysign(1, x), 0), (x - math.copysign(w / 2 - 6, x), z + d / 2 - 34, -math.copysign(1, x), 0)], 26, "drip_choc", pitch=190, short=36, long=(60, 120), thick=22, seed=int(z), lite=True)
        s += box(x - w / 2, -190, z - d / 2, x + w / 2, 40, z + d / 2, None)
    a.add("roll_ledge", rot(m), col=False)
    a.collision("roll_ledge_solid", rot(s))
    # both mouths have a fanlight of sugar glass
    y = PANE_Y - cy
    x = math.sqrt((r - 4) ** 2 - y * y)
    m, f, s = Mesh(), Mesh(), Mesh()
    a0 = math.degrees(math.atan2(x, y))
    x0, z0 = STAR3                                                    # a cake stand below the star; the dome is an object
    b = lathe([(120, 25), (134, 38), (134, 50), (122, 54)], 14, ["porcelain", "gold", "porcelain"], x0, z0) + disc(x0, 54, z0, 122, 14, "porcelain")
    a.add("star_stand", rot(b), col=False)
    rim_ = [((r - 4) * math.sin(rad(t)), (r - 4) * math.cos(rad(t))) for t in arc_steps(a0, -a0, 14)]
    for z, k in ((70, -1), (ROLL_L - 70, 1)):
        m += facing([(px, py, z) for px, py in rim_], (0, 0, k), mat="sugarglass", uv=[(px, py) for px, py in rim_])
        f += tube([(-x, y, z), (-x / 2, y + 6, z), (0, y + 8, z), (x / 2, y + 6, z), (x, y, z)], 30, 6, "ic_white")
        for j in (-1, 1):
            f += drips([(-x, z + 20 * j, 0, j), (0, z + 20 * j, 0, j), (x, z + 20 * j, 0, j)], y + 8, "drip_white", pitch=250, short=28, long=(40, 72), thick=16, seed=3 + j, lite=True)
        for j in range(-2, 3):                                        # leading, like a church window made of sugar
            bx = j * x / 2.6
            f += tube([(bx, y, z), (bx * .72, up(bx * .72, r - 20), z)], 13, 5, "ic_white", caps=False)
        for zz, d in ((z - 50, -1), (z + 50, 1)):
            s += facing([(-x, y - 6, zz), (x, y - 6, zz), (x * .7, up(x * .7, r), zz), (0, r, zz), (-x * .7, up(x * .7, r), zz)], (0, 0, d))
        s += facing([(-x, y - 6, z - 50), (x, y - 6, z - 50), (x, y - 6, z + 50), (-x, y - 6, z + 50)], (0, -1, 0))
    a.add("roll_panes", rot(m), col=False, ao=False)
    a.add("roll_frames", rot(f), col=False, ao=False)
    a.collision("roll_panes_solid", rot(s), "SURFACE_NO_CAM_COLLISION")


def pol_out(p, d):
    """d units further from the cake than p."""
    r = cdist(*p)
    return CX + (p[0] - CX) * (r + d) / r, CZ + (p[1] - CZ) * (r + d) / r


def roll_point(x, y, z):
    s, c = math.sin(rad(ROLL_YAW)), math.cos(rad(ROLL_YAW))
    return ROLL_A[0] + x * c + z * s, y, ROLL_A[1] - x * s + z * c


def bluffs(a):
    """Three bars of chocolate, one of each kind; the highest still has half its gold foil on."""
    for i, ((x, z, w, d, h, yaw), mt) in enumerate(zip(BLUFFS, ("choc_milk", "choc_white", "choc"))):
        a.add(f"bluff{i}", bevel_box(x, height(x, z) - 60, z, w, h + 60, d, 34, mt, yaw), max_edge=900)
    x, z, w, d, h, yaw = BLUFFS[2]
    y0, rng = height(x, z), random.Random(12)
    ring = [(w / 2 - 34, d / 2), (-w / 2 + 34, d / 2), (-w / 2, d / 2 - 34), (-w / 2, -d / 2 + 34), (-w / 2 + 34, -d / 2), (w / 2 - 34, -d / 2), (w / 2, -d / 2 + 34), (w / 2, d / 2 - 34)]
    pts = []
    for p, q in zip(ring, ring[1:] + ring[:1]):
        k = max(1, round(math.dist(p, q) / 92))
        pts += [lerp(p, q, i / k) for i in range(k)]
    m = Mesh()
    grow = lambda p, d_: (p[0] * (1 + d_ / (w / 2)), p[1] * (1 + d_ / (d / 2)))
    tops = [330 + 120 * math.sin(i * .55) + rng.uniform(-55, 55) for i in range(len(pts))]
    outs = [rng.uniform(5, 15) for _ in pts]
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        p, q = pts[i], pts[j]
        rows = [(0, -60, -60), (.35, None, None), (.7, None, None), (1, None, None)]
        for (f0, *_), (f1, *_) in zip(rows, rows[1:]):
            g = lambda k, f: (*grow(pts[k], outs[k] + (9 if (k + int(f * 10)) % 2 else 0) + (16 if f == 1 else 0)), lerp(-60, tops[k], f))
            A, B, C_, D = g(i, f0), g(j, f0), g(j, f1), g(i, f1)
            m += facing([(e[0], e[2], e[1]) for e in (A, B, C_, D)], (p[0] + q[0], 0, p[1] + q[1]), mat="foil")
        A, B = (*grow(pts[i], outs[i] + 20), tops[i]), (*grow(pts[j], outs[j] + 20), tops[j])
        m += facing([(e[0], e[2], e[1]) for e in ((*grow(pts[i], 0), tops[i] - 16), (*grow(pts[j], 0), tops[j] - 16), B, A)], (0, 1, 0), mat="foil")
    a.add("foil", m.rot_y(yaw).move(x, y0, z), col=False)
    # a broken piece in the corner between the first two, and one that has been snapped off and leans on the ground
    x, z, w, d, h, yaw = BLUFF_BIT
    a.add("bluff_bit", bevel_box(x, height(x, z) - 60, z, w, h + 60, d, 26, "choc_milk", yaw))
    y = height(-6300, 1750)
    lean = lambda m: m.rot_x(-13).rot_y(24).move(-6350, y - 30, 1950)
    a.add("bar", lean(bevel_box(0, 0, 0, 460, 120, 900, 26, "choc_white")), col=False)
    a.collision("bar_solid", lean(box(-222, 0, -442, 222, 120, 442, None)), "SURFACE_NOT_SLIPPERY")
    m = Mesh()
    for i, (x, z, s) in enumerate(((-5700, -150, 90), (-6300, 1650, 74), (-7250, 1180, 100), (-6050, -300, 60), (-7300, -1500, 95))):
        m += gumdrop(x, height(x, z), z, s, "gum_" + "opyrg"[i])
    a.add("bluff_gums", m)


LOLLIES = [(-1560, 5450, 640, 215, "a"), (-2320, 5250, 800, 235, "b"), (-2900, 5000, 700, 225, "c"), (-2480, 5980, 900, 250, "a"), (-3240, 5700, 760, 230, "b"),
           (-2330, 3180, 620, 215, "c"), (-3420, 4700, 860, 240, "a"), (-2700, 3700, 700, 225, "b"), (-3520, 3650, 900, 245, "c"), (-3150, 3050, 640, 215, "a"),
           (-1500, 6250, 760, 230, "c")]
CANES = [(-2420, 4930, 560, 60), (-2500, 4150, 620, 150), (-3260, 3800, 600, -20), (-2850, 5500, 640, 200), (-930, 4500, 520, 100), (-3000, 6200, 600, -60)]
MACARONS = [(-2060, 5720, 900, "ic_mint"), (-3130, 5270, 1080, "ic_pink"), (-3060, 4120, 960, "ic_white")]


def forest(a):
    m = Mesh()
    for x, z, h, R, c in LOLLIES:
        out = math.degrees(math.atan2(x - CX, z - CZ))
        m += lollipop(x, height(x, z), z, h, R, "lolly_" + c, "rim_" + c, out)
    a.add("lollies", m, col=False)
    m = Mesh()
    for i, (x, z, h, yaw) in enumerate(CANES):
        m += candy_cane(x, height(x, z), z, h, yaw, mat="cane" if i % 2 == 0 else "cane_green")
    a.add("canes", m, col=False)
    m, s = Mesh(), Mesh()
    for x, z, y, mt in MACARONS:
        m += macaron(x, y - 170, z, 270, mt) + cylinder(x, height(x, z) - 30, z, 46, y - 130 - height(x, z), 7, "cane_solid", top=False, bottom=False)
        s += prism(circle(x, z, 262, 12), y - 150, y, None)
    a.add("macarons", m, col=False)
    a.collision("macarons_solid", s, GRASS)
    a.collision("macaron_stems", sum((cylinder(x, height(x, z) - 30, z, 46, y - 130 - height(x, z), 6, None, top=False, bottom=False) for x, z, y, _ in MACARONS), Mesh()))


def macaron(x, y, z, r, mt):
    """Two shells with cream between, 170 high; the top is flat enough to stand on."""
    prof = [(r * .75, 0), (r * .97, 26), (r, 62), (r * .9, 70), (r * .9, 100), (r, 108), (r * .97, 144), (r * .78, 168), (0, 172)]
    return lathe(prof, 12, [mt, mt, mt, "cream", mt, mt, mt, mt], x, z).move(0, y, 0) + disc(x, y, z, r * .75, 12, mt).flip()


def slice_(a):
    """The missing piece of cake, with a fork leaning on it."""
    (x, z), (t0, t1), R, H = SLICE, SLICE_T, SLICE_R, SLICE_H
    y = min(height(*pol(x, z, r, t)[::2]) for r in (0, 900, R) for t in (t0, 84, t1)) - 30
    b = lambda top: [(y, y + 230, "sp_choc"), (y + 230, y + 310, "cream"), (y + 310, top - 70, "sp_choc"), (top - 70, top, "ic_pink")]
    top_ = y + H + 30
    m = radial_wall(x, z, t0, 0, R, b(top_), -1, 5) + radial_wall(x, z, t1, 0, R, b(top_), 1, 5) + arc_wall(x, z, R, t0, t1, [(p, q, k) for p, q, k in b(top_)], 9)
    a.add("slice", m)
    a.add("slice_top", ring_floor(x, z, [0, 600, 1200, R + 8], top_, t0, t1, "ic_pink_s", 9))
    a.add("slice_drip", drips(arc_path(x, z, R, t0, t1, 5), top_, "drip_pink", pitch=520, short=90, long=(190, 380), thick=34, seed=9), col=False)
    bx, _, bz = pol(x, z, 1380, 84)
    a.add("slice_berry", dollop(bx, top_ - 4, bz, 210, 110, "cream", 9) + berry(bx, top_ + 74, bz, 150, 30), col=False)
    a.collision("slice_berry_solid", cylinder(bx, top_ - 20, bz, 170, 110, 8, None) + cylinder(bx, top_ + 60, bz, 120, 230, 8, None))
    # fork: handle on the grass, prongs in the icing
    g, s = (1430, 5560), pol(x, z, 780, 80)
    p0, p1 = (g[0], height(*g) + 4, g[1]), (s[0], top_ + 34, s[2])
    d = norm((p1[0] - p0[0], 0, p1[2] - p0[2]))
    side = (-d[2], 0, d[0])
    at = lambda f, w, dy=0: (lerp(p0[0], p1[0], f) + side[0] * w, lerp(p0[1], p1[1], f) + dy, lerp(p0[2], p1[2], f) + side[2] * w)
    widths = [(0, 190), (.06, 205), (.16, 165), (.45, 96), (.62, 84), (.70, 175), (.80, 190)]
    m = Mesh()
    for (f0, w0), (f1, w1) in zip(widths, widths[1:]):
        for lo, hi, nn in ((0, 0, 1), (-46, -46, -1)):
            m += facing([at(f0, -w0, lo), at(f0, w0, lo), at(f1, w1, lo), at(f1, -w1, lo)], (0, nn, 0), mat="steel", smooth=True, uv=[(.5 - w0 / 420, f0), (.5 + w0 / 420, f0), (.5 + w1 / 420, f1), (.5 - w1 / 420, f1)])
        for k in (-1, 1):
            m += facing([at(f0, w0 * k, -46), at(f1, w1 * k, -46), at(f1, w1 * k, 0), at(f0, w0 * k, 0)], (side[0] * k, 0, side[2] * k), mat="silver")
    for i in range(4):
        w = -152 + 101 * i
        q0, q1 = .80, 1.12
        for lo, nn in ((0, 1), (-46, -1)):
            m += facing([at(q0, w - 36, lo), at(q0, w + 36, lo), at(q1, w + 16, lo - 70), at(q1, w - 16, lo - 70)], (0, nn, 0), mat="silver")
        for k in (-1, 1):
            m += facing([at(q0, w + 36 * k, -46), at(q0, w + 36 * k, 0), at(q1, w + 16 * k, -70), at(q1, w + 16 * k, -116)], (side[0] * k, 0, side[2] * k), mat="silver")
    m += facing([at(0, -190, -46), at(0, 190, -46), at(0, 190, 0), at(0, -190, 0)], (-d[0], 0, -d[2]), mat="silver")
    a.add("fork", m, col=False)
    solid = Mesh()
    fs = [0, .06, .16, .45, .62, .70, .80, 1.0]
    ws = [190, 205, 165, 105, 100, 175, 190, 190]
    for (f0, w0), (f1, w1) in zip(zip(fs, ws), zip(fs[1:], ws[1:])):
        for lo, nn in ((0, 1), (-60, -1)):
            solid += facing([at(f0, -w0, lo), at(f0, w0, lo), at(f1, w1, lo), at(f1, -w1, lo)], (0, nn, 0))
        for k in (-1, 1):
            solid += facing([at(f0, w0 * k, -60), at(f1, w1 * k, -60), at(f1, w1 * k, 0), at(f0, w0 * k, 0)], (side[0] * k, 0, side[2] * k))
    a.collision("fork_solid", solid, "SURFACE_NOT_SLIPPERY")
    return p0, p1, top_


def doughnut(a):
    R, r = 660, 265
    m = torus(0, 0, 0, R, r, 20, 8, "dough_ring").rot_x(90)

    def iced(n, c):
        ang = math.atan2(c[0], c[1])
        return c[2] > 40 + 42 * math.sin(ang * 5) + 26 * math.sin(ang * 8 + 1)
    m = m.paint(mat="ic_pink_s", where=iced)
    m = Mesh([f for f in m.faces])
    y = height(*DOUGH) + 640
    put = lambda q: q.rot_y(DOUGH_YAW).move(DOUGH[0], y, DOUGH[1])
    a.add("doughnut", put(m), max_edge=900)
    # its foot in cream; upright walls below, because the round flank would let Mario in and hold him
    def slice_(y_, xs):
        """Prism up to y_ that nowhere sticks out of the ring."""
        half = lambda x: math.sqrt(max(0, r * r - (math.hypot(x, y_) - R) ** 2)) - 2
        return prism([(x, half(x)) for x in xs] + [(x, -half(x)) for x in xs[::-1]], -690, y_, None)
    f, s = Mesh(), Mesh()
    for y_ in (-545, -490, -440):
        end = math.sqrt((R + r) ** 2 - y_ * y_) - 1
        s += slice_(y_, [end * k for k in (-1, -.97, -.9, -.75, -.5, 0, .5, .75, .9, .97, 1)])
    for k in (-1, 1):
        for x_, z_, r_, h_ in ((760, 0, 118, 150), (690, 175, 96, 112), (690, -175, 96, 112), (560, 245, 74, 84), (560, -245, 74, 84), (400, 262, 58, 66), (400, -262, 58, 66)):
            f += dollop(k * x_, -654, z_, r_, h_, "cream", 8, x_)
    # a biscuit on both sides, to get up to the hole
    st = Mesh()
    for k in (-1, 1):
        st += prism(circle(0, k * 372, 150, 12), -720, -520, {"top": "biscuit", "side": "biscuit_side", "bottom": "biscuit_side"})
    a.add("dough_steps", put(st))
    a.add("dough_cream", put(f), col=False)
    a.collision("dough_foot", put(s), "SURFACE_NOT_SLIPPERY")
    return y


def round_solid(x, z, prof, ground, n, above=205):
    """Collision for a round body whose flank is steep but not upright: a real wall up to `above` over the ground, the round shape on top of
    it. prof: (radius, y) from bottom to top. Without the wall Mario walks into the body, because steep floors don't stop him."""
    y = ground + above
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        if y0 <= y <= y1:
            r = lerp(r0, r1, (y - y0) / (y1 - y0))
            return lathe([(r, ground - 80), (r, y)] + [p for p in prof if p[1] > y + 4], n, None, x, z)
    raise ValueError("no point at that height")


def scoop_sauce(kx, kz, base, r, h, rng, n, lo, hi, mat, side, first=.46):
    """Sauce over an ice cream ball (half ellipsoid r x h over `base`), running down to different depths. Angles from its top, in radians."""
    us, lim = [], []
    for k in range(n):
        L_ = rng.uniform(lo, hi)
        for u, w in zip(DRIP_U, DRIP_L):
            us.append((k + u) * 360 / n)
            lim.append(first + (L_ - first) * w)
    return cap(lambda u, v, d: pol(kx, kz, (r + d) * math.sin(v), u, base + (h + d) * math.cos(v)), us, lim, 5, mat, 34, side, closed=True)


def ice_cream(a):
    x, z = SCOOP
    g = 190                                            # the ground here is level
    Rd, Hd = 1080, 1000
    scoop = [(Rd * math.cos(t), g + Hd * math.sin(t)) for t in [math.radians(k) for k in (-4, 10, 24, 38, 52, 68)]]
    a.add("scoop", spun(scoop, 26, "mint_ice", 460, x, z, start=180), max_edge=520, col=False)
    # the solid ball ends where the cone comes out of it: with two floors above each other Mario takes the lower one, into the cone
    a.collision("scoop_solid", round_solid(x, z, scoop[:5] + [(532, 1060)], g, 22), GRASS)
    cone_r = lambda y: 640 - 490 * (y - 860) / 1040
    n = 18
    a.add("cone", spun([(cone_r(860), 860), (cone_r(1380), 1380), (cone_r(1900), 1900)], n, "waffle", 300, x, z, start=180) + disc(x, 1900, z, cone_r(1900), n, "ic_choc"), max_edge=600)
    # chocolate dipped tip
    us, lim, rng = [], [], random.Random(2)
    for i in range(5):
        L_ = rng.uniform(260, 430)
        for u, k in zip(DRIP_U, DRIP_L):
            us.append((i + u) * 72)
            lim.append(130 + (L_ - 130) * k)
    a.add("cone_tip", cap(lambda u, v, d: pol(x, z, cone_r(1900 - v) + d, u, 1904 - v + d * .2), us, lim, 4, "ic_choc", 24, closed=True), col=False)
    a.add("cone_top", lathe([(cone_r(1900) + 26, 1900), (cone_r(1900) - 6, 1912), (0, 1913)], 18, "ic_choc", x, z), col=False)
    # Road of chocolate sauce round the scoop, then a level ledge, then wafers stuck in the cone. The ice cream bulges out below the road and
    # carries it down to the ground, so that there is no space under it.
    dome_r = lambda y: Rd * math.sqrt(max(0.0, 1 - ((y - g) / Hd) ** 2))
    st = []
    for i in range(27):
        t = 300 + 170 * i / 26
        y = 188 + 672 * min(1, (t - 300) / 142)
        st.append((t, y))
    pts = [pol(x, z, dome_r(max(y, g)) + 128, t, y) for t, y in st]
    a.add("sauce", road(pts, 400, {"top": "ic_choc", "side": "drip_side", "bottom": "drip_side"}, 100), max_edge=520, col=False)
    ledge = [(dome_r(max(y, g)) + 326, t, y) for t, y in st]
    wall_r = lerp(*[p[0] for p in scoop[1:3]], (g + 205 - scoop[1][1]) / (scoop[2][1] - scoop[1][1]))
    solid = [(wall_r, 0), (wall_r, g + 205), *scoop[2:]]

    def solid_r(y):
        """Inner edge of the road: just inside the solid ball. Any deeper and Mario walks along the road into the ice cream."""
        r_ = next(lerp(p[0], q[0], (y - p[1]) / (q[1] - p[1])) for p, q in zip(solid, solid[1:]) if p[1] <= y <= q[1])
        return r_ * math.cos(math.pi / 22) - 6
    run, m, s = 0.0, Mesh(), Mesh()
    for (ra, ta, ya), (rb, tb, yb) in zip(ledge, ledge[1:]):
        l = rad(tb - ta) * (ra + rb) / 2
        o = pol(0, 0, 1, (ta + tb) / 2)
        ia, ib = solid_r(ya), solid_r(yb)
        s += facing([pol(x, z, ra, ta, ya), pol(x, z, rb, tb, yb), pol(x, z, ib, tb, yb), pol(x, z, ia, ta, ya)], (0, 1, 0), mat="ic_choc")
        s += facing([pol(x, z, ra, ta, g - 60), pol(x, z, rb, tb, g - 60), pol(x, z, rb, tb, yb), pol(x, z, ra, ta, ya)], o, mat="mint_ice")
        rows = [(-6, 60), (.35, 34), (.7, 34), (1, 46)]              # height between ground and road, distance from its edge
        for (fa, da), (fb, db) in zip(rows, rows[1:]):
            h = lambda f, y: lerp(g - 20, y - 60, max(f, 0))
            if yb - 60 < g - 20:
                continue
            q = [pol(x, z, ra - da, ta, h(fa, ya)), pol(x, z, rb - da, tb, h(fa, yb)), pol(x, z, rb - db, tb, h(fb, yb)), pol(x, z, ra - db, ta, h(fb, ya))]
            m += facing(q, o, mat="mint_ice", smooth=True, uv=[(run, h(fa, ya)), (run + l, h(fa, yb)), (run + l, h(fb, yb)), (run, h(fb, ya))])
        run += l
    for (r_, t, y), k in ((ledge[0], -1), (ledge[-1], 1)):            # both ends
        i_, d = dome_r(max(y, g)) - 60, (k * math.cos(rad(t)), 0, -k * math.sin(rad(t)))
        s += facing([pol(x, z, i_, t, g - 60), pol(x, z, r_, t, g - 60), pol(x, z, r_, t, y), pol(x, z, i_, t, y)], d, mat="mint_ice")
        if k > 0:
            m += facing([pol(x, z, i_, t, g - 20), pol(x, z, r_ - 60, t, g - 20), pol(x, z, r_ - 34, t, lerp(g, y, .5)), pol(x, z, r_ - 46, t, y - 60), pol(x, z, i_, t, y - 60)], d, mat="mint_ice", smooth=True)
    a.add("sauce_foot", m, col=False, max_edge=520)
    a.collision("sauce_solid", s, None)
    edge = [(p[0], p[2]) for p in [pol(x, z, r_, t, y) for r_, t, y in ledge]]
    path = [(p[0], p[1], math.sin(rad(t)), math.cos(rad(t))) for p, (t, _) in zip(edge, st)]
    lens = [0]
    for p, q in zip(edge, edge[1:]):
        lens.append(lens[-1] + math.dist(p, q))

    def edge_y(f):
        d = f * lens[-1]
        for i in range(len(lens) - 1):
            if d <= lens[i + 1]:
                return lerp(st[i][1], st[i + 1][1], (d - lens[i]) / (lens[i + 1] - lens[i]))
        return st[-1][1]
    a.add("sauce_drips", drips(path[2:], lambda f: edge_y((f * (lens[-1] - lens[2]) + lens[2]) / lens[-1]) + 3, "drip_choc", pitch=420, short=110, long=(170, 330), thick=30, seed=6, lite=True), col=False)
    plats = []
    m = Mesh()
    for i in range(4):
        y, t = 1060 + 200 * i, 130 - 45 * i
        r = cone_r(y) + 118
        px, _, pz = pol(x, z, r, t)
        m += bevel_box(px, y - 58, pz, 300, 58, 330, 8, {"top": "wafer", "side": "wafer_edge"}, t)
        plats.append((px, y, pz))
    a.add("cone_wafers", m)
    tops = []
    for i, (kx, kz, top_, r) in enumerate(CONES):
        gy = height(kx, kz)
        flav = ("strawberry_ice", "vanilla_ice", "choc_ice")[i]
        lying = top_ < gy                                # this one fell down, its cone lies beside it
        c, s = Mesh(), Mesh()
        if lying:
            top_ = gy - 60
            lost_cone(a, *LOST_CONE, r - 90)
        else:
            c += spun([(90, gy - 60), (r - 50, top_)], 14, "waffle", 300, kx, kz) + spun([(r - 50, top_ - 40), (r + 6, top_ - 30), (r + 6, top_ + 40), (r - 30, top_ + 62)], 14, "waffle", 300, kx, kz)
            s += lathe([(90, gy - 60), (r - 50, top_ - 38), (r + 6, top_ - 30), (r + 6, top_ + 52)], 12, None, kx, kz)
        ball = [(r * math.cos(rad(k)), top_ + 40 + (r - 30) * math.sin(rad(k))) for k in (0, 18, 36, 54, 72, 90)]
        c += spun(ball, 20, flav, 460, kx, kz)
        a.add(f"cone{i}", c, max_edge=520, col=False)
        # solid: 20 higher at the top, so that Mario stands on the sauce and not in it; closed at the top, or he falls through into the cone
        thick = [(q[0] + 14, q[1] + 24 * (k / 5)) for k, q in enumerate(ball[:-1])] + [(0, ball[-1][1] + 24)]
        s += round_solid(kx, kz, thick, gy, 12) if lying else lathe(thick, 12, None, kx, kz)
        a.collision(f"cone_solid{i}", s, GRASS)
        a.add(f"cone_sauce{i}", scoop_sauce(kx, kz, top_ + 40, r, r - 30, rng, 5, .80, 1.22, ("ic_choc_s", "ic_pink_s", "ic_white_s")[i], ("ic_choc", "ic_pink", "ic_white")[i]), col=False)
        tops.append((kx, top_ + 40 + r - 6, kz))
    return st, plats, tops, pts


def lost_cone(a, x, y, z, r):
    """An empty cone lying on the lawn. Solid like a tent: upright walls below its widest line, slopes above."""
    put = lambda m: m.rot_x(-101).rot_y(-70).move(x, y, z)
    a.add("lost_cone", put(spun([(20, 0), (r, 760)], 13, "waffle", 300) + disc(0, 760, 0, r, 13, "choc_ice")), col=False, max_edge=520)
    line = [put(Mesh().face(*[(k * w, h, 0) for k in (-1, 0, 1)], (0, h, w), (0, h, -w))).faces[0].pts for h, w in ((0, 20), (760, r))]
    (l0, _, r0, *e0), (l1, _, r1, *e1) = line                                    # left and right flank, upper and lower line
    up0, up1 = max(e0, key=lambda p: p[1]), max(e1, key=lambda p: p[1])
    # The slopes have to end above the lawn: the game takes the floor whose first corner is highest, so where they dip into
    # the ground the lawn wins and one walks through the cone.
    clear = lambda p, up: next(q for q in (lerp(p, up, k / 40) for k in range(41)) if q[1] >= height(q[0], q[2]) + 8)
    l0, r0, l1, r1 = clear(l0, up0), clear(r0, up0), clear(l1, up1), clear(r1, up1)
    up1 = ((l1[0] + r1[0]) / 2, up1[1], (l1[2] + r1[2]) / 2)                       # the open end upright, or it would be a ceiling
    low = min(height(x, z), height(l1[0], l1[2]), height(r1[0], r1[2])) - 60
    s = Mesh()
    mid = ((l1[0] + r1[0]) / 2, 0, (l1[2] + r1[2]) / 2)
    out = lambda p, q: (lambda d, c: d if dot(d, c) > 0 else (-d[0], 0, -d[2]))((q[2] - p[2], 0, p[0] - q[0]), ((p[0] + q[0]) / 2 - (mid[0] + x) / 2, 0, (p[2] + q[2]) / 2 - (mid[2] + z) / 2))
    for p, q in ((l0, l1), (l1, r1), (r1, r0), (r0, l0)):
        s += facing([(p[0], low, p[2]), (q[0], low, q[2]), q, p], out(p, q))
    s += facing([l0, l1, up1, up0], (0, 1, 0)) + facing([r0, r1, up1, up0], (0, 1, 0)) + facing([l1, r1, up1], out(l1, r1)) + facing([l0, r0, up0], (0, 1, 0))
    a.collision("lost_cone_solid", s)


def house(a):
    """Gingerbread house. Its door looks away from the cake, so that the camera sees it."""
    W, D, H, T, rise = 1320, 1040, 620, 90, 560
    x, z = HOUSE
    y = height(x, z)
    put = lambda m: m.rot_y(HOUSE_YAW).move(x, y, z)
    w, d = W / 2, D / 2
    front = arch(W, H, T, 270, 380, {"side": "ginger", "inner": "ic_white", "top": "ginger"}, 6).move(0, 0, d - T / 2)
    front += facing([(-w, -80, d), (w, -80, d), (w, 0, d), (-w, 0, d)], (0, 0, 1), mat="ginger")
    front += facing([(-w, H, d), (w, H, d), (0, H + rise, d)], (0, 0, 1), mat="ginger")
    a.add("house_front_wall", put(front), max_edge=420, room=1, surface="SURFACE_NO_CAM_COLLISION")
    m = box(-w, -80, -d, w, H, -d + T, "ginger") + box(-w, -80, -d + T, -w + T, H, d - T, "ginger") + box(w - T, -80, -d + T, w, H, d - T, "ginger")
    m += facing([(-w, H, -d), (w, H, -d), (0, H + rise, -d)], (0, 0, -1), mat="ginger")
    a.add("house_walls", put(m), max_edge=420)
    a.add("house_ceiling", put(box(-w + 20, H - 6, -d + 20, w - 20, H + 24, d - 20, "ginger")), max_edge=420)
    # floor: a biscuit that looks out of the door as a step
    f = box(-w + 40, -30, -d + 40, w - 40, 14, d - 60, {"top": "biscuit", "side": "biscuit_side"})
    a.add("house_floor", put(f), max_edge=420, room=2)
    a.add("house_floor_seen", put(f), col=False, max_edge=420, room=1)
    f = box(-w + 40, -30, d - 60, w - 40, 14, d - 6, {"top": "biscuit", "side": "biscuit_side"}) + prism([(-260, d - 6), (260, d - 6), (200, d + 210), (-200, d + 210)], -40, 14, {"top": "biscuit", "side": "biscuit_side"})
    a.add("house_step", put(f), max_edge=420)
    # roof: two slabs of icing with an overhang
    o, th = 150, 46
    k = rise / w
    r_ = Mesh()
    for s in (1, -1):
        e, e2 = w + o, H - o * k
        A, B = (0, H + rise + th), (s * e, e2 + th)
        r_ += facing([(A[0], A[1], -d - o), (A[0], A[1], d + o), (B[0], B[1], d + o), (B[0], B[1], -d - o)], (s, 1, 0), mat="roof")
        r_ += facing([(A[0], A[1] - th, -d - o), (A[0], A[1] - th, d + o), (B[0], B[1] - th, d + o), (B[0], B[1] - th, -d - o)], (-s, -1, 0), mat="ic_white")
        r_ += facing([(B[0], B[1] - th, -d - o), (B[0], B[1] - th, d + o), (B[0], B[1], d + o), (B[0], B[1], -d - o)], (s, 0, 0), mat="ic_white")
        for g in (1, -1):
            r_ += facing([(A[0], A[1] - th, g * (d + o)), (B[0], B[1] - th, g * (d + o)), (B[0], B[1], g * (d + o)), (A[0], A[1], g * (d + o))], (0, 0, g), mat="ic_white")
    a.add("house_roof", put(r_), max_edge=520, surface="SURFACE_NOT_SLIPPERY")
    dr = Mesh()
    for s in (1, -1):
        e = s * (w + o)
        dr += drips([(e, -d - o, s, 0), (e, d + o, s, 0)], H - o * k + th + 4, "drip_white", pitch=330, short=66, long=(110, 210), thick=26, seed=3 + s, lite=True)
        for g in (1, -1):
            dr += drips([(0, g * (d + o), 0, g), (e, g * (d + o), 0, g)], lambda t: lerp(H + rise + th, H - o * k + th, t) + 4, "drip_white", pitch=290, short=62, long=(95, 170), thick=26, seed=7 + s, lite=True)
    a.add("house_drips", put(dr), col=False)
    # sweets on it
    c = Mesh()
    for s in (1, -1):
        for g in (-1, 0, 1):
            for q in (.32, .78):
                px, py = s * (w + o) * q, lerp(H + rise, H - o * k, q) + th
                c += gumdrop(0, 0, 0, 74, "gum_" + "rgypo"[(g + int(q * 10) + s) % 5]).rot_z(-s * 36).move(px, py - 6, g * 400 + (90 if q > .5 else -70))
    for i in range(5):
        c += cherry(0, H + rise + th - 14, -d - 60 + i * (2 * d + 120) / 4, 58, stem=False)
    a.add("house_sweets", put(c), col=False)
    fr, bk = Mesh(), Mesh()
    for s in (-1, 1):
        bk += picture(s * (w + 3), 330, 0, 250, 250, "window", s * 90)
        bk += picture(s * (w - T - 3), 330, 0, 250, 250, "window", -s * 90)
        fr += picture(s * 415, 330, d + 3, 230, 230, "window")
        fr += box(s * 415 - 135, 196, d, s * 415 + 135, 222, d + 40, "ic_white") + candy_cane(s * 262, 0, d + 60, 330, 0 if s < 0 else 180, 26, 70)
        fr += picture(s * 415, 90, d + 60, 90, 180, "gingerman")
    fr += picture(0, H + 210, d + 3, 210, 210, "mintdisc")
    bk += picture(0, 330, -d - 3, 250, 250, "window", 180)
    a.add("house_front", put(fr), col=False, room=1)
    a.add("house_windows", put(bk), col=False)
    ch = bevel_box(215, H + 130, -270, 230, 510, 230, 16, {"top": "dark", "side": "ginger"}) + bevel_box(215, H + 620, -270, 290, 90, 290, 24, "ic_white")
    a.add("chimney", put(ch))
    # inside: stove, table, shelf
    ins = box(-230, 14, -d + T, 230, 330, -d + T + 190, {"side": "choc", "top": "burnt"}) + picture(0, 170, -d + T + 193, 330, 165, "ovenglow")
    ins += box(-90, 330, -d + T, 90, H, -d + T + 130, "choc")
    ins += cylinder(-390, 14, 60, 120, 130, 9, {"top": "biscuit", "side": "biscuit_side"})
    ins += box(w - T - 110, 200, -260, w - T, 226, 260, "wafer_edge")
    a.add("house_inside", put(ins))
    deco = Mesh()
    for i, c_ in enumerate("rgyp"):
        deco += gumdrop(w - T - 55, 226, -190 + 125 * i, 40, "gum_" + c_, 6)
    deco += dollop(-390, 144, 60, 62, 50, "cream", 6) + berry(-390, 178, 60, 26)
    deco += picture(0, 0, 0, 480, 480, "mint_decal").rot_x(-90).move(110, 14, 130)
    a.add("house_deco", put(deco), col=False)
    lx, _, lz = in_house(0, 0, -d + T + 330)
    a.light(lx, y + 200, lz, (1.0, .55, .22), 900, .9)
    lx, _, lz = in_house(0, 0, 100)
    a.light(lx, y + 520, lz, (.8, .55, .32), 1000, .8)
    lx, _, lz = in_house(0, 0, d + 260)
    a.light(lx, y + 230, lz, (.35, .22, .08), 600, .8, shadow=False)
    # garden fence of candy sticks
    fp = [(-1150, 560), (-1190, 110), (-1090, -360), (-770, -740)]
    fence_, solid = Mesh(), Mesh()
    for side in (1, -1):
        pts = []
        for px, pz in fp:
            p = in_house(px * side, 0, pz)
            pts.append((p[0], height(p[0], p[2]), p[2]))
        for i, p in enumerate(pts):
            fence_ += cylinder(p[0], p[1] - 30, p[2], 26, 210, 6, "cane", top=False, bottom=False) + gumdrop(p[0], p[1] + 180, p[2], 44, "gum_" + "rgypo"[i], 6)
        for p, q in zip(pts, pts[1:]):
            for hh in (80, 150):
                fence_ += tube([(p[0], p[1] + hh, p[2]), (q[0], q[1] + hh, q[2])], 13, 4, "stick", caps=False)
    a.add("garden_fence", fence_, col=False)
    for side in (1, -1):
        pts = [in_house(px * side, 0, pz) for px, pz in fp]
        L_, R_ = offset_path(pts, 28)
        solid += prism(L_ + R_[::-1], -40, lambda px, pz: height(px, pz) + 180, None)
    a.collision("garden_fence_solid", solid)
    return y


def in_house(x, y, z):
    s, c = math.sin(rad(HOUSE_YAW)), math.cos(rad(HOUSE_YAW))
    return HOUSE[0] + x * c + z * s, y, HOUSE[1] - x * s + z * c


_c = in_house(985, 0, 130)
CANES.append((round(_c[0]), round(_c[2]), 900, HOUSE_YAW - 90))      # the way up to the roof and the chimney


MILK_Y = 640


def teacup(a):
    x, z = CUP
    g = height(x, z)
    # Wide at the foot: water boxes have no floor, so nobody must be able to stand below the milk outside the cup.
    out = [(430, g + 14), (455, g + 52), (560, g + 74), (700, g + 150), (768, g + 270), (777, g + 316), (783, g + 350), (800, g + 440), (815, g + 640), (822, g + 690)]
    inn = [(822, g + 690), (778, g + 696), (754, g + 676), (754, g + 460), (640, g + 300), (440, g + 230), (0, g + 214)]
    n = 26
    mats = ["gold"] + ["porcelain"] * 4 + ["cup_line", "porcelain", "cup_band", "gold"]
    prof_uv = lathe(out, n, mats, x, z)
    for f in prof_uv.faces:
        if f.mat == "cup_band":
            ys = [p[1] for p in f.pts]
            lo, hi = min(ys), max(ys)
            f.uv = [(u * (620 * round(TAU * 822 / 620)) / (TAU * 822), .97 if p[1] > lo + 10 else 0.02) for (u, _), p in zip(f.uv, f.pts)]
    a.add("cup", prof_uv.paint(col=lambda p: (lerp(1.75, 1.12, min(1, max(0, (p[1] - g - 40) / 520))),) * 3), max_edge=520)      # china is white all the way down
    a.add("cup_in", lathe(inn, n, ["gold"] + ["porcelain"] * 2 + ["milk_in"] * 3, x, z), max_edge=520)
    a.collision("cup_foot", cylinder(x, g - 20, z, 800, 460, 26, None, top=False, bottom=False))
    a.add("saucer", lathe([(1020, g - 60), (1034, g + 20), (980, g + 26), (470, g + 2), (0, g + 2)], n, ["porcelain", "gold", "porcelain", "porcelain"], x, z), max_edge=520)
    h = tube([(760, g + 560, 0), (950, g + 640, 0), (1080, g + 560, 0), (1090, g + 420, 0), (970, g + 290, 0), (740, g + 250, 0)], 58, 8, "porcelain", caps=False).rot_y(215)
    a.add("cup_handle", h.move(x, 0, z), col=False)
    a.collision("cup_handle_solid", box(770, g + 210, -58, 1130, g + 660, 58, None).rot_y(215).move(x, 0, z))        # nobody gets caught in the hole
    a.collision("cup_core", ring_floor(x, z, [742, 812], g + 650, 0, 360, None, 360 / n))                             # nor between the two sides of the china
    a.add("milk", disc(x, MILK_Y, z, 757, 26, "milk"), col=False, ao=False)
    R, k = 748, 20
    for i in range(1, k - 1):                # water boxes are straight: slabs inside the round wall. The game has room for 20 boxes, no more
        t0, t1 = rad(-90 + 180 * i / k), rad(-90 + 180 * (i + 1) / k)
        hz = R * min(math.cos(t0), math.cos(t1))
        a.water(x + R * math.sin(t0), z - hz, x + R * math.sin(t1), z + hz, MILK_Y)
    # sugar cubes to climb in, a spoon, a dunked biscuit
    m, corners = Mesh(), []
    for t, r, hgt, yaw in ((118, 945, 1, 10), (137, 930, 2, -8), (156, 930, 3, 6)):
        px, _, pz = pol(x, z, r, t)
        corners.append([pol(x, z, 1062, t + k) for k in (-7.1, 7.1)])
        for j in range(hgt):
            m += bevel_box(px, g + 4 + j * 176, pz, 262, 178, 262, 18, "sugar_white", t + yaw * (1 if j % 2 else -1))
    for j in range(3):                       # solid as one flight of stairs that grows out of the cup: no cracks between the cubes to slip into
        out_ = [(p[0], p[2]) for c in corners[j:] for p in c]
        in_ = [pol(x, z, 775, t) for t in (164, (109, 128, 147)[j])]
        a.collision(f"cube_steps{j}", prism(out_ + [(p[0], p[2]) for p in in_], g - 20 if j == 0 else g + j * 176 - 6, g + 6 + (j + 1) * 176, None))
    a.add("sugar_cubes", m, col=False)
    px, _, pz = pol(x, z, 1330, 142, 0)
    a.add("sugar_cube", bevel_box(px, g - 8, pz, 230, 176, 230, 18, "sugar_white", 33))
    a.add("spoon", spoon().rot_y(-35).move(x, 0, z), col=False)
    b = prism(circle(0, 0, 240, 14), 0, 60, {"top": "biscuit", "side": "biscuit_side", "bottom": "biscuit_side"}).rot_x(4).move(x - 250, MILK_Y - 22, z - 250)
    a.add("dunked", b)
    return g


def spoon():
    """Teaspoon leaning on the rim, +z: its bowl rests on the edge of the cup, the end of the handle stands in the milk."""
    line = [(0, 420, -240), (0, 540, 60), (0, 660, 420), (0, 728, 660), (0, 772, 840), (0, 806, 950), (0, 826, 1070), (0, 824, 1190), (0, 796, 1290)]
    wide = [52, 34, 26, 26, 34, 82, 122, 104, 26]
    m = Mesh()
    for i, (p, q) in enumerate(zip(line, line[1:])):
        wa, wb = wide[i], wide[i + 1]
        sag = lambda k: 46 * max(0, min(1, (wide[k] - 34) / 80)) if k > 4 else 0          # the bowl is hollow
        P_ = lambda c, w, k, u: (u * w, c[1] - sag(k) * (1 - u * u), c[2])
        for u0, u1 in ((-1, -.5), (-.5, 0), (0, .5), (.5, 1)):
            for lift, ny in ((9, 1), (-9, -1)):
                pts = [P_(p, wa, i, u0), P_(p, wa, i, u1), P_(q, wb, i + 1, u1), P_(q, wb, i + 1, u0)]
                m += facing([(c[0], c[1] + lift, c[2]) for c in pts], (0, ny, 0), mat="spoon", smooth=True)
        for k in (-1, 1):
            m += facing([(k * wa, p[1] - 9, p[2]), (k * wb, q[1] - 9, q[2]), (k * wb, q[1] + 9, q[2]), (k * wa, p[1] + 9, p[2])], (k, 0, 0), mat="spoon")
    return m


def props(a):
    """Small things that make the place edible."""
    rng = random.Random(21)
    m, bad = Mesh(), 0
    spots = []
    solids = Mesh()

    def free(x, z, r):
        if math.hypot(x, z) > 7450 or cdist(x, z) < 3500 or river_near(x, z) < r + 90:
            return False
        if any(math.hypot(x - p[0], z - p[1]) < p[2] + r for p in spots):
            return False
        for (p, w) in PATHS:
            w = w[0] if isinstance(w, (list, tuple)) else w
            if any(seg_dist(x, z, s, e) < w / 2 + r + 30 for s, e in zip(p, p[1:])):
                return False
        blocks = [(SCOOP, 1500), (HOUSE, 1500), (CUP, 1350), (LAKE, 1750), ((2600, 3900), 1150), (CANNON, 560), (DOUGH, 1000), ((0, 6500), 650), ((1450, 5550), 380), (WARP_A, 330), ((-7150, -2250), 330), ((-3240, 7300), 380), (BLUFF_BIT[:2], 420), ((1200, 1400), 330), ((2790, 2670), 480), ((3850, 1450), 480), ((3830, 3000), 380)] + \
            [((c[0], c[1]), 480) for c in CONES] + [((b[0], b[1]), 760) for b in BLUFFS] + [((l[0], l[1]), 130) for l in LOLLIES + CANES + MACARONS] + [((-3600, 4180), 130)]
        return all(math.hypot(x - q[0], z - q[1]) > d + r for q, d in blocks) and not inside_roll(x, z, 1000)

    def scatter(n, r0, r1, make, tries=60, near=None):
        out = Mesh()
        for _ in range(n):
            for _ in range(tries):
                if near:
                    x, z = near[0] + rng.uniform(-1, 1) * near[2], near[1] + rng.uniform(-1, 1) * near[2]
                else:
                    x, z = rng.uniform(-7400, 7400), rng.uniform(-7400, 7400)
                r = rng.uniform(r0, r1)
                if free(x, z, r):
                    spots.append((x, z, r))
                    out += make(x, height(x, z), z, r)
                    break
        return out

    gum = lambda x, y, z, r: gumdrop(x, y - 6, z, r, "gum_" + rng.choice("rgypo"))
    a.add("gumdrops", scatter(20, 60, 125, gum), col=False)
    a.collision("gumdrops_solid", sum((cylinder(x, height(x, z) - 20, z, r * .9, r * 1.05, 6, None, r2=r * .55) for x, z, r in spots), Mesh()))

    def flowers(x, y, z, r):
        o = Mesh()
        for _ in range(3):
            q, t = rng.uniform(0, 120), rng.uniform(0, 360)
            px, pz = x + q * math.sin(rad(t)), z + q * math.cos(rad(t))
            h = rng.uniform(130, 190)
            o += cross_planes(px, height(px, pz) - 4, pz, h * .5, h, rng.choice(("flower", "flower_b")), 2)
        return o
    f = scatter(7, 210, 220, flowers, near=(300, 4300, 1900)) + scatter(5, 210, 220, flowers, near=(2200, 700, 1500)) + scatter(3, 210, 220, flowers, near=(-2300, 1200, 1300))
    a.add("flowers", f, col=False, ao=False)

    # marshmallows: single ones, some that fell over, and stacks of three to climb
    soft = Mesh()

    def marshmallow(r, h, mt):
        return lathe([(r * .80, 0), (r * .96, h * .10), (r * 1.0, h * .5), (r * .96, h * .90), (r * .80, h), (0, h * 1.03)], 12, mt)

    def marsh(x, y, z, r):
        nonlocal soft
        c = rng.sample(("marsh_w", "marsh_p"), 2)
        k = rng.random()
        if k < .3:                                               # lies on its side
            yaw = rng.uniform(0, 180)
            soft += box(-r * .62, -20, -r * .9, r * .62, r * 1.8, r * .9, None).rot_y(yaw).move(x, y, z)
            return marshmallow(r, r * 1.35, c[0]).move(0, -r * .67, 0).rot_z(90).rot_y(yaw).move(x, y + r * .93, z)
        soft += prism(circle(x, z, r * .94, 8), y - 20, y + r * 1.25 - 8, None)
        o = marshmallow(r, r * 1.25, c[0]).move(x, y - 8, z)
        if k > .65:
            soft += prism(circle(x + r * .18, z, r * .72, 8), y + r * 1.1, y + r * 2.2 - 8, None)
            o += marshmallow(r * .78, r * .98, c[1]).move(x + r * .18, y + r * 1.25 - 10, z)
        return o

    def stack(x, z, steps):
        nonlocal soft
        o = Mesh()
        for i, (dx, dz, k) in enumerate(steps):
            for j in range(k):
                y = height(x, z) - 8 + 92 * j
                o += marshmallow(112, 94, ("marsh_w", "marsh_p")[(i + j) % 2]).move(x + dx, y, z + dz)
            soft += prism(circle(x + dx, z + dz, 108, 10), height(x, z) - 40, height(x, z) - 8 + 92 * k, None)
        return o
    heap = stack(1060, 1370, ((0, 0, 1), (205, -60, 2), (240, 160, 3)))
    a.add("marshmallows", heap + scatter(6, 80, 120, marsh, near=(3800, -6000, 1500)) + scatter(4, 80, 115, marsh, near=(2700, 2000, 1500)), col=False)
    a.collision("marsh_solid", soft, "SURFACE_NOT_SLIPPERY")

    def crystal(x, y, z, r):
        o = Mesh()
        for i in range(3):
            h, w = r * rng.uniform(1.3, 2.6), r * rng.uniform(.28, .42)
            c = lathe([(w * .8, 0), (w, h * .7), (0, h)], 5, "crystal", smooth=False).rot_x(rng.uniform(-22, 22)).rot_y(rng.uniform(0, 360))
            t = rng.uniform(0, 360)
            o += c.move(x + r * .45 * math.sin(rad(t + 120 * i)), y - 12, z + r * .45 * math.cos(rad(t + 120 * i)))
        return o
    a.add("crystals", scatter(4, 90, 130, crystal, near=(-1500, -6600, 1400)) + scatter(5, 90, 130, crystal, near=(5800, -5000, 1700)) + scatter(3, 90, 120, crystal, near=(4300, -1300, 900)), col=False)
    late = [(river_side(d, s * (river_half(d) + 78))[::2], 110) for d in BELLS for s in (-1, 1)] + [(CANES[2][:2], 90)] + \
           [(river_side(d, river_half(d) + 60)[::2], 260) for d, *_ in PIERS]
    # broken chocolate and biscuits stuck in the cocoa
    blocks = []

    def stuck(x, y, z, r):
        put = lambda m, tilt=rng.uniform(-16, 16), yaw=rng.uniform(0, 180): m.rot_x(tilt).rot_y(yaw).move(x, y - r * .4, z)
        blocks.append(put(box(-r * 1.1, 0, -r * .25, r * 1.1, r * 1.9, r * .25, None)))
        return put(bevel_box(0, 0, 0, r * 2.2, r * 1.9, r * .5, 12, rng.choice(("choc_milk", "wafer_block", "choc_white"))))
    a.add("stuck", scatter(6, 90, 150, stuck, near=(-3300, -6300, 1700)) + scatter(4, 80, 130, stuck, near=(-3300, -1200, 1300)) + scatter(3, 80, 120, stuck, near=(-6700, -2600, 900)), col=False)
    a.collision("stuck_solid", sum(blocks, Mesh()))
    for x, z, r in spots:                    # what was built after the sweets were strewn: it must not stand in one of them
        if any(math.hypot(x - q[0], z - q[1]) < d + r for q, d in late) or any(seg_dist(x, z, p, q) < 165 + r for p, q in zip(PIER_PATH[0], PIER_PATH[0][1:])):
            print(f"props: something at ({x:.0f}, {z:.0f}), radius {r:.0f}, is in the way")


def river_near(x, z):
    d = min(math.hypot(p[0] - x, p[2] - z) - w for p, w in zip(RIV, RIV_W))
    return min(d, math.hypot(x - LAKE[0], z - LAKE[1]) - LAKE_R)


def start(a):
    """A cookie to land on, the cannon, clouds outside the plate."""
    y = height(0, 6550)
    a.add("start_cookie", fit_cookie(0, 6550, y - 30, 420, 62) )
    x, z = CANNON
    g = height(x, z)
    top_ = g + 96
    hole = [(x - 112, z - 112), (x - 112, z + 112), (x + 112, z + 112), (x + 112, z - 112)]
    outline = circle(x, z, 430, 16)
    tris, _ = flat_map(outline, [hole], lambda px, pz: "" if inside(hole, px, pz) else "ic_pink_s", spacing=900, step=430, clear=60)
    m = Mesh()
    for t, mt in tris:
        m.face(*[(p[0], top_, p[1]) for p in t], mat=mt)
    m += arc_wall(x, z, 430, 0, 360, [(g - 90, top_, "sp_vanilla")], 22.5)
    for p, q in zip(hole, hole[1:] + hole[:1]):
        mid = (x - (p[0] + q[0]) / 2, 0, z - (p[1] + q[1]) / 2)
        m += facing([(p[0], top_ - 512, p[1]), (q[0], top_ - 512, q[1]), (q[0], top_, q[1]), (p[0], top_, p[1])], mid, mat="sp_choc")
    m += facing([(p[0], top_ - 512, p[1]) for p in hole], (0, 1, 0), mat="dark")
    a.add("cannon_cake", m)
    a.add("cannon_drips", drips(arc_path(x, z, 424, 0, 360, 22.5), top_ + 2, "drip_pink", pitch=300, short=40, long=(70, 100), thick=24, seed=1, closed=True, lite=True), col=False)
    m, rng = Mesh(), random.Random(9)
    for i in range(16):
        t = 360 * i / 16 + rng.uniform(-6, 6)
        r, w = rng.uniform(9400, 12500), rng.uniform(2600, 4600)
        px, _, pz = pol(0, 0, r, t)
        m += picture(px, rng.uniform(-1900, -500), pz, w, w * .62, "cloud", t + 180)
    a.add("clouds", m, col=False, ao=False, max_edge=9000)
    return y + 32, top_


def fit_cookie(x, z, y, r, h):
    from machines import fit_disc
    return (fit_disc(r - 24, h, "cookie", 16) + lathe([(r - 50, -60), (r, h * .4), (r - 24, h)], 16, "biscuit_side")).move(x, y, z)


def build(L):
    import candy
    a = L.area(1)
    a.light(0, 6500, -15000, (1.0, .92, .86), 42000, .20, shadow=False)          # the back of the cake would look stale without some light from the north
    M = lambda name, tex=None, tile=420, **kw: L.material(name, tex=tex, tile=tile, **kw)
    STONE = "SURFACE_NOT_SLIPPERY"
    M("bank", candy.toffee())
    M("gold", tint=(.93, .70, .28))
    M("tunnel", candy.tunnel(), fit=True, shade=False, collide=False)
    M("cream_decal", "cream", 380, layer="decal", collide=False)
    M("dough_ring", candy.dough(), surface=STONE)
    M("drip_side", "ic_choc", tint=(.82, .8, .8))
    M("roof", candy.roof(), 430, surface=STONE)
    M("cup_band", "plate_band", (620, 1), tint=(1.1, 1.08, 1.08))
    M("cup_line", tint=(1.0, .50, .66))
    M("crystal", candy.gloss("#a8e4ff", "#ffffff", "#5a9ce0"), envmap=True, collide=False)
    M("wafer_block", "wafer", 300, surface=STONE)
    # borders between two kinds of ground, and the glow of the hot fudge
    for k, tex in (("crumbs", candy.crumbs()), ("cocoa", candy.cocoa()), ("sugar", candy.sugar("#f6dfe6", 64, 64, 3)), ("berry", candy.scoop("#ff9dba", seed=2))):
        M("edge_" + k, candy.ragged(tex, {"crumbs": 3, "cocoa": 5, "sugar": 7, "berry": 9}[k], fine=k in ("sugar", "cocoa")), (250, 1), layer="decal", collide=False)
    M("heat", candy.heat(), (400, 1), layer="transparent", alpha=1.0, shade=False, collide=False)
    # cake
    M("sp_mint", candy.sponge("#9fd98c", seed=5), 430)
    M("ic_jam", candy.icing("#e0284e", 8, amount=.22), surface=GRASS, tint=(1.1, 1.05, 1.05))
    M("drip_jam", candy.drip("#d81e48", seed=6), (260, 1), tint=(1.2, 1.15, 1.15), collide=False)
    M("drip_cream", candy.drip("#ffe9c4", seed=7), (260, 1), tint=(1.2, 1.16, 1.1), collide=False)
    M("crown_blue", candy.gloss("#2f8cf0"), envmap=True, collide=False)
    M("crown_pink", candy.gloss("#ff4f94"), envmap=True, collide=False)
    # the west
    M("biscuit_top", candy.biscuit(color="#e0a75c", seed=5), 430, surface=STONE, tint=(1.05, 1.02, 1.0))
    M("choc_milk", candy.choc_bar(color="#b06c3c"), 440, surface=STONE, tint=(1.1, 1.08, 1.06))
    M("choc_white", candy.choc_bar(color="#e6cda0"), 440, surface=STONE, tint=(1.08, 1.05, 1.02))
    M("foil", candy.foil(), envmap=True, collide=False)
    M("sugarglass", candy.sugarglass(), 420, layer="transparent", alpha=.62, collide=False, two_sided=True, shade=False)
    # china
    M("chip", tint=(1.0, .93, .84), collide=False)
    M("spoon", candy.gloss("#c4ccda", "#ffffff", "#5c6880"), envmap=True, collide=False)
    M("marsh_w", candy.icing("#fff4f0", 4, amount=.05), 300, tint=(1.15, 1.1, 1.1), collide=False)
    M("marsh_p", candy.icing("#ffb4cc", 4, amount=.06), 300, tint=(1.12, 1.08, 1.08), collide=False)
    ground(a)
    rim(a)
    river(a)
    cake(a)
    arena(a)
    bridge(a)
    bell_arches(a)
    piers(a)
    roll(a)
    bluffs(a)
    forest(a)
    info = dict(fork=slice_(a), dough=doughnut(a), ice=ice_cream(a), house=house(a), cup=teacup(a), start=start(a))
    props(a)
    a.collision("death", quad((-8191, -3400, 8191), (8191, -3400, 8191), (8191, -3400, -8191), (-8191, -3400, -8191)), "SURFACE_DEATH_PLANE")
    a.camera("CAMERA_MODE_RADIAL", focus=(CX, 0, CZ), far=22000).sky("sky").envfx("ENVFX_MODE_NONE")
    import objects
    import paths
    info["rafts"] = paths.build(L)
    objects.place(L, a, info)
