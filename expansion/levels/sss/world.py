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
RIVER_W = [560, 560, 620, 560, 600, 620, 700, 620, 690, 690, 690]
RIVER_Y = [40, 20, -10, -70, -110, -150, -220, -260, -320, -320, -320]
ROLL_A, ROLL_YAW, ROLL_L = (-4880, 4800), 17.0, 1990
SCOOP = (5350, 700)
CONES = [(6490, 2107, 440, 440), (6743, -275, 470, 440), (3900, 2350, -40, 440)]      # x, z, top of the wafer, radius of the scoop; the last one fell down
HOUSE, HOUSE_YAW = (4000, -4100), 114.0
CUP = (900, -6450)
SLICE, SLICE_T, SLICE_R, SLICE_H = (1700, 3700), (62, 107), 1750, 700
DOUGH, DOUGH_YAW = (-1450, 3650), -13.7
CANNON = (2850, 5450)
BLUFFS = [(-6150, 1000, 900, 760, 240, -8), (-6750, 250, 900, 900, 500, 6), (-6850, -700, 820, 900, 780, -4)]   # x, z, w, d, height, yaw

JELLY3 = (-5850, 4380)                              # on the far bank
JAW_HOLE = (2086, 187)                             # radius, angle: where the jawbreakers come out of the second tier

PATHS = [([(0, 6150), (80, 5200), (-120, 4200), (100, 3100), (250, 2000), (330, 850)], 470),
         ([(60, 3350), (1100, 2700), (2300, 1700), (3500, 900)], 420),
         ([(3700, -300), (3600, -1500), (4500, -2400), (5250, -3150), (5400, -4150), (4950, -5100), (3900, -5800), (2600, -5850), (1500, -5450),
           (0, -5450), (-1300, -5600), (-2200, -5250), (-2650, -4900)], 420),
         ([(-20, 3750), (-900, 2700), (-2200, 1900), (-3200, 1150), (-3850, 620)], 420),
         ([(-2900, 1350), (-3300, -200), (-3200, -1500), (-3050, -2900), (-2650, -4100), (-2560, -4850)], 380),
         ([(-60, 4500), (-1000, 4750), (-2200, 4500), (-3050, 4250)], 380),
         ([(-5200, 420), (-5700, 650), (-6100, 1000)], 420)]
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
PATH_POLY = [ribbon(p, w) for p, w in PATHS]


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
    d = math.hypot(x - SCOOP[0], z - SCOOP[1])
    y = lerp(y, 190, S(2500, 1650, d))
    d = math.hypot(x - LAKE[0], z - LAKE[1])
    y += (max(y, 165) - y) * S(LAKE_R + 1000, LAKE_R + 150, d)
    y = lerp(y, 40, S(1500, 1000, math.hypot(x - CUP[0], z - CUP[1])))
    y += 60 * S(1900, 900, math.hypot(x + 2650, z - 4500))
    y = lerp(y, 150, S(1000, 420, math.hypot(x - 1430, z - 5520)))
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


RIVER_LENGTH = sum(math.dist(a, b) for a, b in zip(RIV, RIV[1:]))


# -- ground, rim, river -------------------------------------------------------------------------------------------
def ground(a):
    tris, banks = flat_map(PLATE_POLY, [circle(CX, CZ, 2590, 40), LAKE_POLY, RIVER_POLY, circle(*CANNON, 350, 10), *PATH_POLY, PUDDLE, PUDDLE2,
                                        COCOA_POLY, SUGAR_POLY, FOREST], classify, spacing=560, step=460, clear=210, seed=4)
    n1 = tg.fbm(64, 64, 5, 3, 12)

    def tone(p):
        k = n1[int((p[2] + 8192) / 256) % 64, int((p[0] + 8192) / 256) % 64]
        return (.86 + .18 * k, .88 + .15 * k, .86 + .16 * (1 - k))

    m = Mesh()
    for t, mat in tris:
        m.face(*[(x, height(x, z), z) for x, z in t], mat=mat, smooth=True)
    a.add("ground", m.paint(col=tone), col=False)
    a.collision("ground_solid", m, surface=None, room=1)
    # banks of the river and the lake: a band of cream, then chocolate
    b = Mesh()
    lip = Mesh()
    kept = []
    for (xa, za), (xb, zb) in banks:
        if inside_roll(xa, za, 640) and inside_roll(xb, zb, 640):
            continue
        ya, yb, low = height(xa, za), height(xb, zb), min(river_y(xa, za), river_y(xb, zb)) - 70
        dx, dz = xb - xa, zb - za
        l = math.hypot(dx, dz)
        want = (-dz / l, 0, dx / l)       # land lies to the left of a -> b
        u = (xa + za) % 4000
        b += facing([(xa, low, za), (xb, low, zb), (xb, yb, zb), (xa, ya, za)], want, mat="bank", uv=[(u, low), (u + l, low), (u + l, yb), (u, ya)])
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
                    return lerp(height(*line[i]), height(*line[i + 1]), (d - lens[i]) / (lens[i + 1] - lens[i])) + 6
            return height(*line[-1]) + 6
        lip += drips(path, edge, "drip_choc", pitch=520, short=40, long=(90, 190), thick=30, seed=n + 40, lite=True)
    a.add("banks", b)
    a.add("bank_icing", lip, col=False, ao=False)


def inside_roll(x, z, r):
    s, c = math.sin(rad(ROLL_YAW)), math.cos(rad(ROLL_YAW))
    dx, dz = x - ROLL_A[0], z - ROLL_A[1]
    return 40 < dx * s + dz * c < ROLL_L and abs(dx * c - dz * s) < r + 200


def rim(a):
    m, out, guard = Mesh(), Mesh(), Mesh()
    n = len(PLATE_POLY)
    prof = [(PLATE, 0, None), (7780, 50, "porcelain"), (7970, 116, "plate_band"), (8060, 134, "gold"), (8100, 100, "porcelain"), (8010, -30, "porcelain"),
            (7600, -330, "porcelain"), (6200, -620, "porcelain")]
    circ = TAU * PLATE
    reps = round(circ / 620)
    for i in range(n):
        p, q = PLATE_POLY[i], PLATE_POLY[(i + 1) % n]
        if inside_roll((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 640):
            continue
        ha, hb = height(*p), height(*q)
        ua, ub = i * reps / n * 620, (i + 1) * reps / n * 620
        run = 0
        for (r0, y0, _), (r1, y1, mt) in zip(prof, prof[1:]):
            f = lambda k, r, y, h: (k[0] * r / PLATE, y + h * (1 if y > -100 else .4), k[1] * r / PLATE)
            pts = [f(p, r0, y0, ha), f(q, r0, y0, hb), f(q, r1, y1, hb), f(p, r1, y1, ha)]
            l = math.hypot(r1 - r0, y1 - y0)
            v = (0, .97) if mt == "plate_band" else (run, run + l)
            m_ = m if y1 > 0 and y0 >= 0 else out
            m_.face(*pts[::-1], mat=mt, smooth=True, uv=[(ua, v[1]), (ub, v[1]), (ub, v[0]), (ua, v[0])])
            run += l
        # the rim is low so that it never hides Mario; a wall nobody sees makes sure that only a jump leads over it
        f = lambda k, y: (k[0] * 7810 / PLATE, y, k[1] * 7810 / PLATE)
        guard += facing([f(p, ha + 10), f(q, hb + 10), f(q, hb + 250), f(p, ha + 250)], (-p[0] - q[0], 0, -p[1] - q[1]))
    a.add("rim", m, max_edge=900)
    a.collision("rim_guard", guard, "SURFACE_NO_CAM_COLLISION")
    a.add("rim_out", out, col=False, max_edge=2000, ao=False)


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
        radii = [inner, (inner + r) / 2, r + 10] if i < 3 else [0, 300, 610, r + 10]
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
    cut(a, R)
    ramps(a, R)
    top(a, R)


GRASS = "SURFACE_NOISE_DEFAULT"
STEPS = [(7.5, 22.5, 275, "cream", 2650), (-7.5, 7.5, 548, "sp_vanilla", 2690), (-22.5, -7.5, Y1, "ic_pink_s", 2720)]   # stairs of cake in the missing slice


def cut(a, R):
    inner = TIERS[2][0]
    m = Mesh()
    for side, th in ((-1, CUT), (1, 360 - CUT)):
        s1 = [(-60, *STRATA[0](0, Y1)[0][1:3]), *[b[:3] for b in STRATA[0](0, Y1)[1:3]], (Y1 - 170, Y1 - 64, "sp_choc"), (Y1 - 64, Y1, "ic_pink")]
        s2 = [*[b[:3] for b in STRATA[1](Y1, Y2)[:3]], (Y2 - 160, Y2 - 58, "sp_vanilla"), (Y2 - 58, Y2, "ic_mint")]
        m += radial_wall(CX, CZ, th, inner, TIERS[0][0] + 6, s1, side, 3) + radial_wall(CX, CZ, th, inner, TIERS[1][0] + 6, s2, side, 2)
    m += arc_wall(CX, CZ, inner, -CUT, CUT, [(-60, 300, "sp_choc"), (300, 390, "cream"), (390, Y1 - 60, "sp_choc"), (Y1 - 60, Y1, "cream"),
                                             (Y1, Y1 + 260, "sp_vanilla"), (Y1 + 260, Y1 + 330, "jam"), (Y1 + 330, Y2, "sp_vanilla")])
    a.add("cut", m, col=False)
    m, s = Mesh(), Mesh()
    for t0, t1, y, mt, r in STEPS:
        bands = [(-60, min(y, 300), "sp_choc")] + ([(300, 390, "cream"), (390, y, "sp_choc")] if y > 390 else [])
        if y == Y1:
            bands[-1] = (390, Y1 - 64, "sp_choc")
            bands.append((Y1 - 64, Y1, "ic_pink"))
        m += arc_wall(CX, CZ, r, t0, t1, bands) + ring_floor(CX, CZ, [inner, 2090, r], y, t0, t1, mt)
        m += radial_wall(CX, CZ, t1, inner, r, bands, 1, 3) if y > 300 else Mesh()
        s += arc_wall(CX, CZ, r if y < Y1 else R[0], t0, t1, [(-100, y, None)])
        s += ring_floor(CX, CZ, [R[2], 2090, 2490, r if y < Y1 else R[0]], y, t0, t1, None)
        s += radial_wall(CX, CZ, t1, R[2], r if y < Y1 else R[0], [(y - 340, y, None)], 1, 1) if y > 300 else Mesh()
    a.add("steps", m, col=False)
    a.collision("steps_solid", s, GRASS)
    # crumbs and blobs of cream that fell out
    rng = random.Random(7)
    m = Mesh()
    for i in range(9):
        th, r = rng.uniform(-24, 24), rng.uniform(2850, 3350)
        x, _, z = C(r, th)
        s_ = rng.uniform(45, 105)
        m += modify_crumb(x, z, s_, rng.random() * 90, rng.choice(("sp_choc", "sp_vanilla", "sp_pink")))
    a.add("crumbs3d", m, col=False)
    # the way out of the slide: an arch above the first step
    arch_mouth(a, C(R[2] - 6, 15, 275), 15, "ic_pink", bars=True, w=280, h=380)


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


def ramps(a, R):
    side = [(0, "wafer_edge"), (120, "choc_side")]
    for k, (r0, r1, st, yb) in enumerate(((R[0], 3240, RAMP1, -80), (R[1], 2490, RAMP2, Y1 - 10), (R[2], 1850, RAMP3, Y2 - 10))):
        step = 3.75 if k == 0 else 7.5
        ramp_ = arc_ramp(CX, CZ, r0, r1, st, yb, "wafer", side, step=step if k == 0 else 7.5)
        a.add(f"ramp{k + 1}", ramp_)
        # sweets along the outer edge, a kerb that can be jumped over
        m, n = Mesh(), 0
        ts = arc_steps(st[0][0] + 6, st[-1][0] - 3, 8.5 if k == 0 else (11 if k == 1 else 15))
        for t in ts:
            y = next(lerp(ya, yb_, (t - ta) / (tb - ta)) for (ta, ya), (tb, yb_) in zip(st, st[1:]) if ta <= t <= tb)
            if k == 0 and 54 < t < 66:
                continue
            m += gumdrop(*C(r1 - 46, t, y), 46, "gum_" + "rygpo"[n % 5], 6)
            n += 1
        a.add(f"kerb{k + 1}", m, col=False)
    # a biscuit halfway up the first ramp: room to step aside
    x, _, z = C(3240 + 170, 60)
    a.add("balcony", prism(circle(x, z, 330, 14), 352, 410, {"top": "biscuit", "side": "biscuit_side", "bottom": "biscuit_side"}))
    a.add("balcony_leg", cylinder(x, -60, z, 90, 460, 8, "cane_solid", top=False, bottom=False))


CANDLES = [(610, 36 + 72 * i) for i in range(5)]


def top(a, R):
    a.add("rosette", dollop(CX, Y4 - 4, CZ, 335, 96, "cream", 12) + cylinder(CX, Y4 - 10, CZ, 236, 115, 14, "ic_pink_s"), col=False)
    a.collision("rosette_solid", prism(circle(CX, CZ, 244, 10), Y4 - 40, Y4 + 105, None), GRASS)
    m = Mesh()
    for i in range(5):
        x, y, z = C(790, 72 * i, Y4 - 4)
        m += berry(x, y, z, 74, 72 * i + 20)
        a.collision(f"berry_top{i}", cylinder(x, Y4 - 20, z, 74, 120, 6, None))
    a.add("top_berries", m, col=False)
    # sugar cubes up to the top tier, and big fruit on the ledges
    m = Mesh()
    for t, h, yaw in ((296, 200, 14), (314, 404, -8)):
        x, _, z = C(R[3] + 165, t)
        n = 1 if h < 300 else 2
        for k in range(n):
            m += bevel_box(x, Y3 - 4 + k * 204, z, 330 - 26 * k, 207, 330 - 26 * k, 22, "sugar_white", t + yaw * (1 - 2 * k))
    a.add("sugar_steps", m)
    arch_mouth(a, C(R[3] - 4, DOOR_T, Y3), DOOR_T, "ic_white", w=330, h=440)
    arch_mouth(a, C(JAW_HOLE[0], JAW_HOLE[1], Y1 - 6), JAW_HOLE[1], "red", w=430, h=440)
    fruit = [(0, 2190, 336, 104), (0, 2600, 289, 112), (0, 2590, 316, 118), (1, 1950, 180, 96), (1, 1940, 232, 104), (1, 1930, 316, 92), (2, 1370, 30, 90), (2, 1370, 205, 86), (2, 1360, 262, 90),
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


# -- around the cake ----------------------------------------------------------------------------------------------
def arena(a):
    lx, lz = LAKE
    n = 28
    pts = []
    for i in range(n * 2):
        r = 1000 if i % 2 == 0 else 940
        pts.append((lx + r * math.sin(TAU * i / (n * 2)), lz + r * math.cos(TAU * i / (n * 2))))
    m = Mesh()
    m += Mesh().face(*[(x, 236, z) for x, z in circle(lx, lz, 430, n)], mat="burnt")
    m += ring_floor(lx, lz, [430, 860], 236, 0, 360, "burnt", 360 / n)
    a.add("arena_top", m, col=False)
    rim_, wall = Mesh(), Mesh()
    corner = circle(lx, lz, 860, n)
    ring = [corner[i // 2] if i % 2 == 0 else tuple((s + t) / 2 for s, t in zip(corner[i // 2], corner[(i // 2 + 1) % n])) for i in range(n * 2)]
    for i in range(n * 2):
        p, q = pts[i], pts[(i + 1) % (n * 2)]
        pi, qi = ring[i], ring[(i + 1) % (n * 2)]
        rim_ += facing([(pi[0], 236, pi[1]), (qi[0], 236, qi[1]), (q[0], 240, q[1]), (p[0], 240, p[1])], (0, 1, 0), mat="burnt_edge")
        o = norm((p[0] + q[0] - 2 * lx, 0, p[1] + q[1] - 2 * lz))
        wall += facing([(p[0], -40, p[1]), (q[0], -40, q[1]), (q[0], 240, q[1]), (p[0], 240, p[1])], o, mat="burnt_edge", uv=[(i * 100, -40), (i * 100 + 100, -40), (i * 100 + 100, 240), (i * 100, 240)])
    a.add("arena_rim", rim_ + wall, col=False)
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
    # burnt crusts round the shore
    rng = random.Random(3)
    m, solid = Mesh(), Mesh()
    for t in (20, 48, 152, 178, 205, 330):
        x, y, z = pol(lx, lz, LAKE_R + 190, t)
        h = rng.uniform(150, 330)
        w, d, yaw = rng.uniform(230, 380), rng.uniform(110, 160), t + rng.uniform(-14, 14)
        m += bevel_box(x, height(x, z) - 40, z, w, h, d, 30, {"top": "burnt", "side": "burnt_edge"}, yaw)
        solid += box(-w / 2, -40, -d / 2, w / 2, h - 40, d / 2, None).rot_y(yaw).move(x, height(x, z), z)
    a.add("crusts", m, col=False)
    a.collision("crusts_solid", solid)


def bridge(a):
    """The wafer bridge over the fudge river."""
    p0, p1, n = (-3760, 640), (-5230, 400), 8
    y0, y1 = height(*p0) + 4, height(*p1) + 4
    path = [(lerp(p0[0], p1[0], i / n), lerp(y0, y1, i / n) + 150 * math.sin(math.pi * i / n), lerp(p0[1], p1[1], i / n)) for i in range(n + 1)]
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


def cap(fn, us, limits, rows, mat, closed=False):
    """A sheet lying on a curved surface with a dripping edge. fn(u, v 0..1 of its limit) -> point."""
    m = Mesh()
    pairs = list(zip(range(len(us)), list(range(1, len(us))) + ([0] if closed else [])))
    for i, j in pairs:
        for k in range(rows):
            v0, v1 = k / rows, (k + 1) / rows
            q = [fn(us[i], v0 * limits[i]), fn(us[i], v1 * limits[i]), fn(us[j], v1 * limits[j]), fn(us[j], v0 * limits[j])]
            q = [p for x, p in enumerate(q) if all(math.dist(p, o) > 1 for o in q[:x])]
            if len(q) > 2:
                m.face(*q, mat=mat, smooth=True)
    return m


def roll(a):
    """Swiss roll lying over the end of the river; the raft goes through."""
    R, r, cy, n = 1050, 700, -200, 20
    rot = lambda m: m.rot_y(ROLL_YAW).move(ROLL_A[0], cy, ROLL_A[1])
    P_ = lambda rr, i, z: (rr * math.sin(TAU * i / n), rr * math.cos(TAU * i / n), z)
    body, ends, inner = Mesh(), Mesh(), Mesh()
    for i in range(n):
        for z0, z1 in ((0, 660), (660, 1320), (1320, ROLL_L)):
            u = i * TAU * R / n
            body += facing([P_(R, i, z0), P_(R, i + 1, z0), P_(R, i + 1, z1), P_(R, i, z1)], P_(1, i + .5, 0), mat="sp_pink", smooth=True, uv=[(u, z0), (u + 330, z0), (u + 330, z1), (u, z1)])
            u = i * TAU * r / n
            inner += facing([P_(r, i, z0), P_(r, i + 1, z0), P_(r, i + 1, z1), P_(r, i, z1)], P_(-1, i + .5, 0), mat="cream", smooth=True, uv=[(u, z0), (u + 220, z0), (u + 220, z1), (u, z1)])
        for z, s in ((0, -1), (ROLL_L, 1)):
            ends += facing([P_(r, i, z), P_(r, i + 1, z), P_(R, i + 1, z), P_(R, i, z)], (0, 0, s), mat="sp_pink")
    spiral = Mesh()
    N = 44
    for z, s in ((0, -1), (ROLL_L, 1)):
        for i in range(N):
            t0, t1 = i / N, (i + 1) / N
            q = []
            for t, w in ((t0, 0), (t1, 0), (t1, 1), (t0, 1)):
                rr = lerp(1000, 716, t) - w * 62
                q.append((max(rr, r) * math.sin(TAU * 1.72 * t), max(rr, r) * math.cos(TAU * 1.72 * t), z))
            spiral += facing(q, (0, 0, s), mat="cream_decal")
    a.add("roll", rot(body), ao=True)
    a.add("roll_in", rot(inner))
    a.add("roll_ends", rot(ends))
    a.add("roll_spiral", rot(spiral), col=False, ao=False)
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
    fn = lambda s: lambda u, v: ((R + 34) * math.sin(v * s), (R + 34) * math.cos(v * s), u)
    g = cap(fn(1), us, lim_r, 3, "ic_white_s") + cap(fn(-1), us, lim_l, 3, "ic_white_s")
    g = Mesh([f if polygon_normal(f.pts)[1] > 0 else Mesh([f]).flip().faces[0] for f in g.faces])
    a.add("roll_icing", rot(g), col=False)
    m = Mesh()
    for i, z in enumerate((260, 700, 1140, 1580)):
        m += dollop(0, R + 24, z, 120, 150, "cream", 8) + berry(0, R + 138, z, 62, i * 70)
    a.add("roll_dollops", rot(m), col=False)
    for z in (260, 700, 1140, 1580):
        a.collision(f"roll_dollop{z}", rot(cylinder(0, R - 30, z, 105, 170, 6, None)))
    # ledge for the star
    m = bevel_box(0, 0, 0, 340, 230, 420, 36, {"top": "ic_choc_s", "side": "sp_choc"}).move(-520, -190, 1290)
    a.add("roll_ledge", rot(m))


def pol_out(p, d):
    """d units further from the cake than p."""
    r = cdist(*p)
    return CX + (p[0] - CX) * (r + d) / r, CZ + (p[1] - CZ) * (r + d) / r


def roll_point(x, y, z):
    s, c = math.sin(rad(ROLL_YAW)), math.cos(rad(ROLL_YAW))
    return ROLL_A[0] + x * c + z * s, y, ROLL_A[1] - x * s + z * c


def bluffs(a):
    m = Mesh()
    for x, z, w, d, h, yaw in BLUFFS:
        m += bevel_box(x, height(x, z) - 60, z, w, h + 60, d, 34, "choc", yaw)
    # a bar that has been snapped off and leans on the rest
    a.add("bluffs", m, max_edge=900)
    x, z = -5950, -1050 + 1500
    y = height(-6300, 1750)
    a.add("bar", bevel_box(0, 0, 0, 460, 120, 900, 26, "choc").rot_x(-13).rot_y(24).move(-6350, y - 30, 1950))
    m = Mesh()
    for i, (x, z, s) in enumerate(((-5700, -150, 90), (-6300, 1650, 74), (-7250, 1000, 110), (-6050, -300, 60), (-7300, -1500, 95))):
        m += gumdrop(x, height(x, z), z, s, "gum_" + "opyrg"[i])
    a.add("bluff_gums", m)


LOLLIES = [(-1560, 5450, 640, 215, "a"), (-2320, 5250, 800, 235, "b"), (-2900, 5000, 700, 225, "c"), (-2480, 5980, 900, 250, "a"), (-3240, 5700, 760, 230, "b"),
           (-1900, 3900, 620, 215, "c"), (-3420, 4700, 860, 240, "a"), (-2700, 3700, 700, 225, "b"), (-3520, 3650, 900, 245, "c"), (-3150, 3050, 640, 215, "a"),
           (-1500, 6250, 760, 230, "c")]
CANES = [(-2050, 4900, 560, 60), (-2500, 4150, 620, 150), (-3600, 4180, 600, -20), (-2850, 5500, 640, 200), (-930, 4500, 520, 100), (-3000, 6200, 600, -60)]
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
    a.add("doughnut", m.rot_y(DOUGH_YAW).move(DOUGH[0], y, DOUGH[1]), max_edge=900)
    return y


def ice_cream(a):
    x, z = SCOOP
    g = 190                                            # the ground here is level
    Rd, Hd = 1080, 1000
    a.add("scoop", lathe([(Rd * math.cos(t), g + Hd * math.sin(t)) for t in [math.radians(k) for k in (-4, 10, 24, 38, 52, 68)]], 22, "mint_ice", x, z), max_edge=520)
    cone_r = lambda y: 640 - 490 * (y - 860) / 1040
    n = 16
    a.add("cone", lathe([(cone_r(860), 860), (cone_r(1380), 1380), (cone_r(1900), 1900)], n, "waffle", x, z) + disc(x, 1900, z, cone_r(1900), n, "ic_choc"), max_edge=600)
    # chocolate dipped tip
    us, lim, rng = [], [], random.Random(2)
    for i in range(5):
        L_ = rng.uniform(260, 430)
        for u, k in zip(DRIP_U, DRIP_L):
            us.append((i + u) * 72)
            lim.append(130 + (L_ - 130) * k)
    fn = lambda u, v: pol(x, z, cone_r(1900 - v) + 14, u, 1904 - v)
    tip = cap(fn, us, lim, 2, "ic_choc", closed=True)
    a.add("cone_tip", Mesh([f if dot(polygon_normal(f.pts), (sum(p[0] for p in f.pts) / len(f.pts) - x, 0, sum(p[2] for p in f.pts) / len(f.pts) - z)) > 0 else
                            Mesh([f]).flip().faces[0] for f in tip.faces]), col=False)
    # road of chocolate sauce round the scoop, then a level ledge, then wafers stuck in the cone
    dome_r = lambda y: Rd * math.sqrt(max(0.0, 1 - ((y - g) / Hd) ** 2))
    st = []
    for i in range(27):
        t = 300 + 170 * i / 26
        y = 188 + 672 * min(1, (t - 300) / 142)
        st.append((t, y))
    pts = [pol(x, z, dome_r(max(y, g)) + 128, t, y) for t, y in st]
    m = road(pts, 400, {"top": "ic_choc", "side": "drip_side", "bottom": "drip_side"}, 100)
    a.add("sauce", m, max_edge=520)
    edge = [(p[0], p[2]) for p in [pol(x, z, dome_r(max(y, g)) + 326, t, y) for t, y in st]]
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
        if top_ < gy:                    # this one lies on the ground, its cone beside it
            top_ = gy - 60
            cone_ = lathe([(20, 0), (r - 90, 760)], 11, "waffle") + disc(0, 760, 0, r - 90, 11, "choc_ice")
            a.add("lost_cone", cone_.rot_x(-101).rot_y(-70).move(kx - 1120, gy + 40, kz + 330), max_edge=520)
        c = Mesh() if top_ < gy else lathe([(90, gy - 60), (r - 50, top_)], 12, "waffle", kx, kz) + lathe([(r - 50, top_ - 40), (r + 6, top_ - 30), (r + 6, top_ + 40), (r - 30, top_ + 62)], 12, "waffle", kx, kz)
        c += lathe([(r * math.cos(rad(k)), top_ + 40 + (r - 30) * math.sin(rad(k))) for k in (0, 28, 52, 74, 90)], 14, flav, kx, kz)
        a.add(f"cone{i}", c, max_edge=520)
        us, lim = [], []
        for k in range(5):
            L_ = rng.uniform(.75, 1.15)
            for u, w in zip(DRIP_U, DRIP_L):
                us.append((k + u) * 72)
                lim.append(.46 + (L_ - .46) * w)
        fn = lambda u, v: pol(kx, kz, (r + 12) * math.sin(v), u, top_ + 40 + (r - 18) * math.cos(v))
        sauce = cap(fn, us, lim, 3, ("ic_choc_s", "ic_pink_s", "ic_white_s")[i], closed=True)
        a.add(f"cone_sauce{i}", Mesh([f if polygon_normal(f.pts)[1] > 0 else Mesh([f]).flip().faces[0] for f in sauce.faces]), col=False)
        tops.append((kx, top_ + 40 + r - 30, kz))
    return st, plats, tops, pts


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
    out = [(300, g + 20), (330, g + 70), (300, g + 90), (610, g + 260), (770, g + 470), (815, g + 650), (822, g + 690)]
    inn = [(822, g + 690), (775, g + 696), (752, g + 640), (700, g + 480), (550, g + 300), (0, g + 262)]
    n = 24
    mats = ["porcelain"] * 4 + ["cup_band", "gold"]
    prof_uv = lathe(out, n, mats, x, z)
    for f in prof_uv.faces:
        if f.mat == "cup_band":
            ys = [p[1] for p in f.pts]
            lo, hi = min(ys), max(ys)
            f.uv = [(u * (620 * round(TAU * 822 / 620)) / (TAU * 822), .97 if p[1] > lo + 10 else 0.02) for (u, _), p in zip(f.uv, f.pts)]
    a.add("cup", prof_uv, max_edge=520)
    a.add("cup_in", lathe(inn, n, ["gold"] + ["porcelain"] * 2 + ["milk_in"] * 2, x, z), max_edge=520)
    a.add("saucer", lathe([(1020, g - 60), (1034, g + 20), (980, g + 26), (420, g + 2), (0, g + 2)], n, ["porcelain", "gold", "porcelain", "porcelain"], x, z), max_edge=520)
    hx = lambda p: p
    h = tube([(700, g + 560, 0), (940, g + 640, 0), (1080, g + 560, 0), (1090, g + 420, 0), (960, g + 300, 0), (690, g + 270, 0)], 58, 7, "porcelain", caps=False).rot_y(215)
    a.add("cup_handle", h.move(x, 0, z))
    a.add("milk", disc(x, MILK_Y, z, 758, 24, "milk"), col=False, ao=False)
    R, k = 752, 9
    for i in range(k):                       # water boxes are straight: slabs that follow the round wall
        x0, x1 = -R + 2 * R * i / k, -R + 2 * R * (i + 1) / k
        m = min(abs(x0), abs(x1)) if x0 * x1 > 0 else 0
        hz = math.sqrt(max(0, R * R - ((abs(x0) + abs(x1)) / 2 if x0 * x1 > 0 else 0) ** 2))
        a.water(x + x0, z - hz, x + x1, z + hz, MILK_Y)
    # sugar cubes to climb in, a spoon, a dunked biscuit
    m = Mesh()
    for t, r, hgt, yaw in ((118, 1005, 1, 10), (137, 985, 2, -8), (156, 985, 3, 6)):
        px, _, pz = pol(x, z, r, t)
        for j in range(hgt):
            m += bevel_box(px, g + 4 + j * 176, pz, 262, 178, 262, 18, "sugar_white", t + yaw * (1 if j % 2 else -1))
    m += bevel_box(*pol(x, z, 1330, 142, 0)[:1], g - 8, pol(x, z, 1330, 142, 0)[2], 230, 176, 230, 18, "sugar_white", 33)
    a.add("sugar_cubes", m)
    s = Mesh() + box(-24, 0, -14, 24, 1050, 14, "silver") + bevel_box(0, 1040, 0, 120, 190, 34, 14, "silver")
    a.add("spoon", s.rot_x(-34).move(0, g + 330, 330).rot_y(-35).move(x, 0, z), col=False)
    b = prism(circle(0, 0, 240, 14), 0, 60, {"top": "biscuit", "side": "biscuit_side", "bottom": "biscuit_side"}).rot_x(4).move(x - 250, MILK_Y - 22, z - 250)
    a.add("dunked", b)
    return g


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
            if any(seg_dist(x, z, s, e) < w / 2 + r + 30 for s, e in zip(p, p[1:])):
                return False
        blocks = [(SCOOP, 1500), (HOUSE, 1500), (CUP, 1350), (LAKE, 1750), ((2600, 3900), 1150), (CANNON, 560), (DOUGH, 1000), ((0, 6500), 650), ((1450, 5550), 380), ((-450, 1500), 260), ((-7150, -2250), 330)] + \
            [((c[0], c[1]), 480) for c in CONES] + [((b[0], b[1]), 760) for b in BLUFFS] + [((l[0], l[1]), 130) for l in LOLLIES + CANES + MACARONS]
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

    def marsh(x, y, z, r):
        return cylinder(x, y - 10, z, r, r * 1.25, 8, {"top": "ic_white", "side": rng.choice(("ic_white", "piping_flat"))})
    a.add("marshmallows", scatter(5, 70, 110, marsh, near=(3800, -6000, 1500)) + scatter(4, 70, 110, marsh, near=(2700, 2000, 1500)))

    def crystal(x, y, z, r):
        o = Mesh()
        for i in range(3):
            h, w = r * rng.uniform(1.3, 2.6), r * rng.uniform(.28, .42)
            c = lathe([(w * .8, 0), (w, h * .7), (0, h)], 5, "crystal", smooth=False).rot_x(rng.uniform(-22, 22)).rot_y(rng.uniform(0, 360))
            t = rng.uniform(0, 360)
            o += c.move(x + r * .45 * math.sin(rad(t + 120 * i)), y - 12, z + r * .45 * math.cos(rad(t + 120 * i)))
        return o
    a.add("crystals", scatter(4, 90, 130, crystal, near=(-1500, -6600, 1400)) + scatter(5, 90, 130, crystal, near=(5800, -5000, 1700)) + scatter(3, 90, 120, crystal, near=(4300, -1300, 900)), col=False)
    # broken chocolate and biscuits stuck in the cocoa
    blocks = []

    def stuck(x, y, z, r):
        put = lambda m, tilt=rng.uniform(-16, 16), yaw=rng.uniform(0, 180): m.rot_x(tilt).rot_y(yaw).move(x, y - r * .4, z)
        blocks.append(put(box(-r * 1.1, 0, -r * .25, r * 1.1, r * 1.9, r * .25, None)))
        return put(bevel_box(0, 0, 0, r * 2.2, r * 1.9, r * .5, 12, rng.choice(("choc", "wafer_block"))))
    a.add("stuck", scatter(6, 90, 150, stuck, near=(-3300, -6300, 1700)) + scatter(4, 80, 130, stuck, near=(-3300, -1200, 1300)) + scatter(3, 80, 120, stuck, near=(-6700, -2600, 900)), col=False)
    a.collision("stuck_solid", sum(blocks, Mesh()))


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
    L.material("bank", tex="ic_choc", tile=420)
    L.material("gold", tint=(.93, .70, .28))
    L.material("choc_side", tex="sp_choc", tile=430)
    L.material("tunnel", tex=candy.tunnel(), fit=True, shade=False, collide=False)
    L.material("cream_decal", tex="cream", tile=380, layer="decal", collide=False)
    L.material("dough_ring", tex=candy.dough(), tile=420, surface="SURFACE_NOT_SLIPPERY")
    L.material("drip_side", tex="ic_choc", tile=420, tint=(.82, .8, .8))
    L.material("roof", tex=candy.roof(), tile=430, surface="SURFACE_NOT_SLIPPERY")
    L.material("cup_band", tex="plate_band", tile=(620, 1))
    L.material("piping_flat", tex="ic_pink", tile=420)
    L.material("crystal", tex=candy.gloss("#a8e4ff", "#ffffff", "#5a9ce0"), envmap=True, collide=False)
    L.material("mint_mark", tex="mintdisc", fit=True, collide=False)
    L.material("wafer_block", tex="wafer", tile=300, surface="SURFACE_NOT_SLIPPERY")
    ground(a)
    rim(a)
    river(a)
    cake(a)
    arena(a)
    bridge(a)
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
