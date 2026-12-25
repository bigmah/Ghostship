"""The paths of the train and of the marbles, and the wooden track that lies under the train."""
import math

from mesh import *  # noqa: F401,F403
from mesh import Mesh, lerp

WIDTH = 460          # of the wooden track
TOP = 24             # height of the rails above the floor
DECK = 900           # height of the viaduct (rails at DECK + TOP)
START = (1600, 3500)  # south-east end of the southern straight; the train runs clockwise seen from above
R = 1500
SEGMENTS = [("line", 4700), ("arc", 90), ("line", 5000), ("arc", 90), ("line", 3400), ("arc", 45), ("line", 1838.48),
            ("arc", 45), ("line", 3700), ("arc", 90)]
CLIMB, SLOPE, EASE = 12200, math.tan(math.radians(17)), 300   # where it leaves the floor; steepness; length of the bends
RAMP = DECK / SLOPE + EASE
FALL = 17650                                                 # where it starts to go down again


def total():
    return sum(l if k == "line" else R * math.radians(l) for k, l in SEGMENTS)


def _rise(d):
    """Height after d units of ramp: bend, straight slope, bend."""
    if d <= 0:
        return 0.0
    if d >= RAMP:
        return DECK
    if d < EASE:
        return SLOPE * d * d / (2 * EASE)
    if d > RAMP - EASE:
        r = RAMP - d
        return DECK - SLOPE * r * r / (2 * EASE)
    return SLOPE * (d - EASE / 2)


def height(s):
    return TOP + (_rise(s - CLIMB) if s < (CLIMB + FALL) / 2 else DECK - _rise(s - FALL))


def at(s):
    """Point on the rails and heading (dx, dz) after s units from START."""
    s %= total()
    y, (x, z), a = height(s), START, math.pi          # a: angle of the heading in the (x, z) plane
    for kind, l in SEGMENTS:
        dx, dz = math.cos(a), math.sin(a)
        n = l if kind == "line" else R * math.radians(l)
        d = min(s, n)
        if kind == "line":
            x, z = x + dx * d, z + dz * d
        else:
            cx, cz, b = x - dz * R, z + dx * R, d / R  # the centre is on the right-hand side
            x, z = cx + dz * R * math.cos(b) + dx * R * math.sin(b), cz - dx * R * math.cos(b) + dz * R * math.sin(b)
            a += b
        s -= d
        if s <= 1e-6:
            break
    return (x, y, z), (math.cos(a), math.sin(a))


def samples(s0, s1, step):
    n = max(1, math.ceil((s1 - s0) / step))
    return [s0 + (s1 - s0) * i / n for i in range(n + 1)]


def stations():
    """Distances at which the track mesh has a cross-section: close together in bends."""
    out, s = [], 0.0
    for kind, l in SEGMENTS:
        n = l if kind == "line" else R * math.radians(l)
        out += samples(s, s + n, 520 if kind == "line" else 270)[:-1]
        s += n
    for a, b in ((CLIMB, CLIMB + RAMP), (FALL, FALL + RAMP)):
        out = [o for o in out if not a - 60 < o < b + 60] + samples(a, a + EASE, 100) + samples(a + EASE, b - EASE, 270)[1:-1] + samples(b - EASE, b, 100)
    return sorted(out)


def build():
    """Wooden strip with sides; the slopes are too slippery to walk up."""
    st = stations()
    out, h = Mesh(), WIDTH / 2
    ring_ = []
    for s in st:
        (x, y, z), (dx, dz) = at(s)
        thick = TOP + 40 if height(s) > TOP + 1 else TOP
        rx, rz = -dz, dx  # right
        ring_.append([(x - rx * h, y, z - rz * h), (x + rx * h, y, z + rz * h), (x + rx * h, max(0, y - thick), z + rz * h),
                      (x - rx * h, max(0, y - thick), z - rz * h)])
    for i in range(len(st)):
        a, b = ring_[i], ring_[(i + 1) % len(st)]
        s0, s1 = st[i], st[(i + 1) % len(st)] if i + 1 < len(st) else total()
        steep = abs(height(s1) - height(s0)) > 0.12 * (s1 - s0)
        out.face(a[0], a[1], b[1], b[0], mat="track_ramp" if steep else "track", uv=[(0, s0), (WIDTH, s0), (WIDTH, s1), (0, s1)])
        out.face(a[1], a[2], b[2], b[1], mat="track_side")
        out.face(a[3], a[0], b[0], b[3], mat="track_side")
        if height(s0) > TOP + 1 or height(s1) > TOP + 1:
            out.face(a[2], a[3], b[3], b[2], mat="track_side")
    return out


def c_path(name, points):
    rows = " ".join(f"{{ {x:.1f}f, {y:.1f}f, {z:.1f}f }}," for x, y, z in points)
    return f"const Vec3f {name}[] = {{ {rows} }};\nconst s32 {name}_count = {len(points)};\n"


# -- marble run --------------------------------------------------------------------------------------------------
M_CX, M_CZ, M_R = 5450, 3500, 680                    # axis and radius of the spiral
M_SLOPE = math.tan(math.radians(12))
M_TOP = (6130, 3500, 2160)                           # upper end, at the edge of the bookshelf's top
M_TURNS = 3.25
M_HALF, M_WALL = 210, 90                             # half the width of the chute, height of its sides


def marble_path(step=18):
    """Points down the middle of the chute: straight, 3 1/4 turns, straight. step: degrees."""
    x, y, z = M_TOP
    pts = [(x, y, lerp(z, M_CZ, i / 4)) for i in range(4)]
    pts = [(px, y - (pz - z) * M_SLOPE, pz) for px, _, pz in pts]
    y1 = y - (M_CZ - z) * M_SLOPE
    n = round(M_TURNS * 360 / step)
    for i in range(n + 1):
        a = math.radians(90 - i * step)
        pts.append((M_CX + M_R * math.sin(a), y1 - i * math.radians(step) * M_R * M_SLOPE, M_CZ + M_R * math.cos(a)))
    x, y, z = pts[-1]
    run = (y - 24) / M_SLOPE
    pts += [(x - run * i / 4, y - run * i / 4 * M_SLOPE, z) for i in range(1, 5)]
    return pts


# -- paper plane ------------------------------------------------------------------------------------------------
P_STEP = 60       # between two points; PLANE_STEP in machines.c
P_LIFT = 32       # the plane's origin above what it lies on


def plane_path(ground):
    """From the top of the bookshelf past the window to the bed. ground(x, z): height of the quilt. It keeps to the north, far
    from the castle's tower and from the moon, where stars lie."""
    c = [(5980, 3500 + P_LIFT, -1700), (5300, 3500 + P_LIFT, -1700), (4200, 3440, -1950), (2800, 3180, -3000), (1200, 3230, -3950), (-600, 3340, -4350),
         (-2300, 3150, -3950), (-3500, 2830, -2900), (-4000, 2400, -1700), (-4080, 2060, -700)]
    c += [(-4080, ground(-4080, z) + P_LIFT + 12, z) for z in (200, 600, 900)]
    p = spline(c, 40)
    d = [0.0]
    for a, b in zip(p, p[1:]):
        d.append(d[-1] + math.dist(a, b))
    out, k = [], 0
    for i in range(int(d[-1] // P_STEP) + 1):
        while k < len(p) - 2 and d[k + 1] < i * P_STEP:
            k += 1
        out.append(lerp(p[k], p[k + 1], (i * P_STEP - d[k]) / (d[k + 1] - d[k])))
    return out
