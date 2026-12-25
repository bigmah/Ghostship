"""Ways of the things that move: the cookie rafts on the river and the jawbreaker round the cake. Written as tables for levels/sss/objects.c."""
import math

import world as W
from shapes import lerp, smoothstep
from world import C

STEP = 8                                # frames between two points of the rafts' table
APART = 64                              # frames between two rafts
FALL = 60                               # frames a raft falls over the edge of the plate
LEDGE = W.roll_point(-525, 0, 1290)     # here the rafts are slowest, beside the ledge with star 3
BRIDGE = (-4500, 520)


def distance_of(x, z):
    """How far down the river its point nearest to (x, z) is."""
    return min(range(0, int(W.RIVER_LENGTH), 20), key=lambda d: math.hypot(W.river_at(d)[0][0] - x, W.river_at(d)[0][2] - z))


D_BRIDGE, D_LEDGE, D_ROLL = distance_of(*BRIDGE), distance_of(LEDGE[0], LEDGE[2]), distance_of(*W.ROLL_A)


def speed(d):
    """Units a frame: a gentle start, rapids behind the bridge, slow past the star so that there's time to jump, then over the edge."""
    s = smoothstep
    v = 6 + 3.6 * s(0, 700, d)
    v += 2.4 * s(D_BRIDGE - 100, D_BRIDGE + 700, d) * (1 - s(D_ROLL - 500, D_LEDGE - 700, d))
    v -= 1.6 * s(D_ROLL - 300, D_LEDGE - 700, d) * (1 - s(D_LEDGE + 350, D_LEDGE + 700, d))
    return v + 6 * s(D_LEDGE + 500, W.RIVER_LENGTH, d)


def sway(d):
    """Units to the side of the middle, positive: right bank."""
    s = smoothstep
    k = s(300, 1300, d) * (1 - s(D_ROLL - 700, D_ROLL, d))
    return k * 150 * math.sin(d / 620) + 60 * s(D_ROLL, D_LEDGE - 500, d) * (1 - s(D_LEDGE + 300, D_LEDGE + 700, d))


def rafts():
    """-> [(x, y, z)] every STEP frames, y is the surface of the fudge"""
    out, d, t = [], 420.0, 0
    while d < W.RIVER_LENGTH - 30:
        if t % STEP == 0:
            (x, y, z), yaw = W.river_at(d)
            a, b = math.radians(W.river_at(max(0, d - 150))[1]), math.radians(W.river_at(min(W.RIVER_LENGTH - 30, d + 150))[1])
            sx, sz = -(math.cos(a) + math.cos(b)) / 2, (math.sin(a) + math.sin(b)) / 2      # to the right
            o = sway(d)
            out.append((x + sx * o, y, z + sz * o))
        d += speed(d)
        t += 1
    for _ in range(2):                  # rounds the corners of the line
        out = [out[0]] + [tuple((p[k] + 2 * q[k] + r[k]) / 4 for k in range(3)) for p, q, r in zip(out, out[1:], out[2:])] + [out[-1]]
    return out


JAW_R = 170
JAW_SPACE = 120                         # units between two points of its table


def jawbreaker():
    """From its hole in the second tier along the first, down the wafer ramp, out into the meadow."""
    line = [C(1960, 187, W.Y1), C(2330, 184, W.Y1), C(2520, 172, W.Y1)]
    line += [C(2540, t, W.Y1) for t in range(162, 118, -10)]
    line += [C(lerp(2540, 2925, smoothstep(118, 98, t)), t, W.Y1) for t in (116, 110, 104, 98, 92)]
    for t in (90, 82, 74, 66, 63.75, 60, 56.25, 50, 42, 34, 30):
        y = next(lerp(ya, yb, (t - ta) / (tb - ta)) for (ta, ya), (tb, yb) in zip(W.RAMP1, W.RAMP1[1:]) if ta <= t <= tb)
        line.append(C(2925, t, y))
    for r, t in ((2940, 26), (3010, 20), (3130, 13), (3280, 7)):
        x, _, z = C(r, t)
        line.append((x, W.height(x, z), z))
    pts, left = [line[0]], JAW_SPACE
    for p, q in zip(line, line[1:]):
        l = math.dist((p[0], p[2]), (q[0], q[2]))
        at = 0.0
        while at + left <= l:
            at += left
            left = JAW_SPACE
            pts.append(lerp(p, q, at / l))
        left -= l - at
    return pts


def table(name, pts):
    rows = ",\n".join("    " + ", ".join("{ %.1ff, %.1ff, %.1ff }" % tuple(p) for p in pts[i:i + 4]) for i in range(0, len(pts), 4))
    return f"const Vec3f {name}[] = {{\n{rows},\n}};\nconst s32 {name}_count = {len(pts)};\n"


def build(L):
    r, j = rafts(), jawbreaker()
    n = math.ceil((len(r) * STEP + FALL) / APART)
    L.c(table("sss_raft_path", r) + f"const s32 sss_raft_loop = {n * APART}; // frames until a raft starts again\n" + table("sss_jaw_path", j))
    lt = next(i for i, p in enumerate(r) if math.hypot(p[0] - LEDGE[0], p[2] - LEDGE[2]) < 600) * STEP
    print(f"rafts: {n}, {len(r) * STEP} frames down the river, bridge at d {D_BRIDGE}, star at d {D_LEDGE} = frame {lt}, of {W.RIVER_LENGTH:.0f}; jawbreaker {len(j)} points")
    return n
