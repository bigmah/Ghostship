"""Area 1: the playroom. x, z within +-6600, floor at 0, ceiling at 6200; -z is the wall with the window, +z the wall with the door."""
import math
import random

from mesh import *  # noqa: F401,F403
from mesh import Mesh, TAU, lerp, smoothstep, polygon_normal
import art
import toys
import track

W, H = 6600, 6200
WIN = (-3400, -400, 1700, 4900)      # window: x0, x1, y0, y1
DOOR = (-3650, -1750, 3750)          # door: x0, x1, height
CASTLE = (0, -300)                   # axis of the block castle, middle of the rug
RUG_R = 2500
SKIRTING = ((0, [(-W, W)]), (90, [(-W, W)]), (270, [(-W, W)]), (180, [(-W, -DOOR[1] - 260), (-DOOR[0] + 260, W)]))   # turn of the wall, spans


# -- the room itself ----------------------------------------------------------------------------------------------
def shell(L, a):
    a.add("floor", terrain(-W, -W, W, W, 24, 24, lambda x, z: 0, "floor", smooth=False), col=False, max_edge=900)
    a.collision("floor_col", terrain(-7000, -7000, 7000, 7000, 7, 7, lambda x, z: 0, None))

    rows = [(0, 1200, "dado", 0), (1200, 1475, "frieze", 1200), (1475, 3125, "clouds", 1475), (3125, 4900, "stars", 3125), (4900, H, "stars", 3125)]
    dim = lambda p: (lerp(1.0, 0.62, smoothstep(2600, H, p[1])),) * 3

    def wall(edges, hole=None):
        """Facing +z at z = -W; edges: x of the columns. hole: x0, x1, y0, y1."""
        out = Mesh()
        for y0, y1, mat, base in rows:
            cuts = sorted({y0, y1} | ({y for y in hole[2:] if y0 < y < y1} if hole else set()))
            for ya, yb in zip(cuts, cuts[1:]):
                for xa, xb in zip(edges, edges[1:]):
                    if hole and xa >= hole[0] and xb <= hole[1] and ya >= hole[2] and yb <= hole[3]:
                        continue
                    out.face((xa, ya, -W), (xb, ya, -W), (xb, yb, -W), (xa, yb, -W), mat=mat, uv=[(u, v - base) for u, v in ((xa, ya), (xb, ya), (xb, yb), (xa, yb))])
        return out.paint(col=dim)

    even = [-W + 825 * i for i in range(17)]
    win = sorted(set([x for x in even if not (-3400 < x < -400)] + [-3400, -2650, -1900, -1150, -400]))
    # seen from inside, the south wall runs the other way round
    door = sorted(set([x for x in even if not (-DOOR[1] - 200 < x < -DOOR[0] + 200)] + [-DOOR[1], -DOOR[0]]))
    walls = wall(win, WIN) + wall(even).rot_y(90) + wall(even).rot_y(270)
    walls += wall(door, (-DOOR[1], -DOOR[0], -1, DOOR[2])).rot_y(180)
    a.add("walls", walls, col=False, max_edge=1700, ao=False)
    ceil = terrain(-W, -W, W, W, 6, 6, lambda x, z: 0, "ceiling", smooth=False).flip().move(0, H, 0)
    a.add("ceiling", ceil, max_edge=2300, ao=False)

    trim = Mesh()
    for turn, spans in SKIRTING:
        for x0, x1 in spans:
            n = max(1, round((x1 - x0) / 1650))
            for i in range(n):
                xa, xb = lerp(x0, x1, i / n), lerp(x0, x1, (i + 1) / n)
                p = [(0, 60), (230, 60), (270, 30), (300, 0)]
                for (ya, da), (yb, db) in zip(p, p[1:]):
                    trim += quad((xa, ya, -W + da), (xb, ya, -W + da), (xb, yb, -W + db), (xa, yb, -W + db), "trim").rot_y(turn)
    a.add("skirting", trim, col=False, max_edge=1700)
    mould = Mesh()
    for turn in (0, 90, 180, 270):
        for i in range(4):
            xa, xb = -W + 3300 * i, -W + 3300 * (i + 1)
            p = [(H - 260, 0), (H - 220, 60), (H - 90, 110), (H, 240)]
            for (ya, da), (yb, db) in zip(p, p[1:]):
                mould += quad((xa, ya, -W + da), (xb, ya, -W + da), (xb, yb, -W + db), (xa, yb, -W + db), "trim").rot_y(turn)
    a.add("moulding", mould, col=False, max_edge=3400, ao=False)

    # collision: flat walls behind the skirting board, a niche for the window
    def flat(x0, x1, y0, y1, z=-W):
        return quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
    x0, x1, y0, y1 = WIN
    low = -100
    col = flat(-7000, x0, low, H) + flat(x1, 7000, low, H) + flat(x0, x1, low, y0) + flat(x0, x1, y1, H)
    col += flat(x0, x1, y0 - 60, y1 + 60, -W - 260)
    col += quad((x0, y0, -W), (x1, y0, -W), (x1, y0, -W - 260), (x0, y0, -W - 260)) + quad((x0, y1, -W - 260), (x1, y1, -W - 260), (x1, y1, -W), (x0, y1, -W))
    col += quad((x0, y0, -W), (x0, y0, -W - 260), (x0, y1, -W - 260), (x0, y1, -W)) + quad((x1, y0, -W - 260), (x1, y0, -W), (x1, y1, -W), (x1, y1, -W - 260))
    col += flat(-7000, 7000, low, H).rot_y(90) + flat(-7000, 7000, low, H).rot_y(180) + flat(-7000, 7000, low, H).rot_y(270)
    a.collision("walls_col", col)
    # the skirting board stands out by 60: solid too, with a slope on top that nobody can stand on
    c = Mesh()
    for turn, spans in SKIRTING:
        for x0, x1 in spans:
            e = [(x0, -W + 62), (x1, -W + 62)]
            c += quad((e[0][0], low, e[0][1]), (e[1][0], low, e[1][1]), (e[1][0], 235, e[1][1]), (e[0][0], 235, e[0][1])).rot_y(turn)
            c += quad((x0, 235, -W + 62), (x1, 235, -W + 62), (x1, 335, -W - 5), (x0, 335, -W - 5)).rot_y(turn)
    a.collision("skirting_col", c, "SURFACE_VERY_SLIPPERY")


def window(L, a):
    x0, x1, y0, y1 = WIN
    cx = (x0 + x1) / 2
    t, out = "trim", Mesh()
    deep = -W - 260
    # reveal
    out += quad((x0, y0, -W + 70), (x1, y0, -W + 70), (x1, y0, deep), (x0, y0, deep), t)
    out += quad((x0, y1, deep), (x1, y1, deep), (x1, y1, -W), (x0, y1, -W), t)
    out += quad((x0, y0, -W), (x0, y0, deep), (x0, y1, deep), (x0, y1, -W), t) + quad((x1, y0, deep), (x1, y0, -W), (x1, y1, -W), (x1, y1, deep), t)
    # casing, sill, bars
    for bx0, bx1, by0, by1 in ((x0 - 210, x0, y0, y1 + 210), (x1, x1 + 210, y0, y1 + 210), (x0, x1, y1, y1 + 210)):
        out += box(bx0, by0, -W, bx1, by1, -W + 60, t, skip=("back",))
    out += box(x0 - 280, y0 - 110, -W, x1 + 280, y0, -W + 180, t, skip=("back",))
    for bx in (x0 + 45, cx, x1 - 45):
        out += box(bx - 45, y0, deep + 70, bx + 45, y1, deep + 130, t, skip=("top", "bottom"))
    for by in (y0 + 45, (y0 + y1) / 2 + 200, y1 - 45):
        out += box(x0, by - 45, deep + 70, x1, by + 45, deep + 130, t, skip=("left", "right"))
    a.add("window", out, col=False, max_edge=1700)
    a.collision("sill_col", box(x0 - 280, y0 - 110, -W, x1 + 280, y0, -W + 180, skip=("back",)))

    # curtains: pleats, tied back at a third of their height
    def drape(xa, xb, tie, seed):
        n, ys = 14, [5420, 4500, 3600, 2700, 2300, 1900, 1250, 620]
        pull = [0, 0.06, 0.2, 0.5, 0.62, 0.52, 0.4, 0.36]
        pts = []
        for y, p in zip(ys, pull):
            row = []
            for i in range(n + 1):
                x = lerp(xa, xb, i / n)
                x = lerp(x, tie, p)
                row.append((x, y, -W + 90 + (85 if i % 2 else 0) * (1 - 0.35 * p) + 40 * p))
            pts.append(row)
        m = Mesh()
        for r in range(len(ys) - 1):
            for i in range(n):
                p = pts[r + 1][i], pts[r + 1][i + 1], pts[r][i + 1], pts[r][i]
                run = 150
                m.face(*p, mat="curtain", uv=[(i * run, p[0][1]), ((i + 1) * run, p[1][1]), ((i + 1) * run, p[2][1]), (i * run, p[3][1])])
        return m
    out = drape(-4350, -3150, -4300, 1) + drape(-650, 550, 500, 2)
    for tx in (-4050, 250):
        out += box(tx - 260, 2220, -W + 60, tx + 260, 2360, -W + 250, "cloth_yellow", skip=("back",))
    out += box(-4500, 5380, -W, 700, 5760, -W + 330, "cloth_red", skip=("back",))
    out += box(-4500, 5340, -W, 700, 5390, -W + 336, "cloth_yellow", skip=("back",))
    a.add("curtains", out, col=False, max_edge=2600)
    a.collision("pelmet_col", box(-4500, 5340, -W, 700, 5760, -W + 330, skip=("back",)))


def doorway(L, a):
    x0, x1, h = DOOR
    out = Mesh()
    z = W
    for bx0, bx1, by0, by1 in ((x0 - 260, x0, 0, h + 260), (x1, x1 + 260, 0, h + 260), (x0, x1, h, h + 260)):
        out += box(bx0, by0, z - 80, bx1, by1, z, "trim", skip=("front", "bottom"))
    # the leaf stands ajar: hinge on the left, the warm light of the hall comes through the gap
    leaf = box(0, 20, -45, x1 - x0, h - 10, 45, {"side": "trim", "back": "door", "front": "door"})
    knob = sphere(0, 0, 0, 95, 10, 6, "brass").move(x1 - x0 - 170, h * 0.46, -140) + cylinder(0, 0, 0, 40, 100, 8, "brass").rot_x(90).move(x1 - x0 - 170, h * 0.46, -130)
    out += (leaf + knob).rot_y(17).move(x0 + 10, 0, z - 60)
    a.add("door", out, col=False, max_edge=1300)
    # the hall outside: lit from below, darker towards the ceiling; its light falls through the gap on the boards
    glow = lambda p: lerp((1.0, 0.92, 0.66), (0.72, 0.45, 0.16), min(1, p[1] / 3600) ** 0.7)
    hall = Mesh()
    for y0, y1 in ((0, 700), (700, 1900), (1900, 4400)):
        hall += quad((x1 + 900, y0, z + 700), (x0 - 900, y0, z + 700), (x0 - 900, y1, z + 700), (x1 + 900, y1, z + 700), "hall")
        hall += quad((x0, y0, z), (x0, y0, z + 700), (x0, y1, z + 700), (x0, y1, z), "hall").flip()
        hall += quad((x1, y0, z + 700), (x1, y0, z), (x1, y1, z), (x1, y1, z + 700), "hall").flip()
    hall = hall.paint(col=glow)
    hall += quad((x0 - 900, 0, z + 700), (x1 + 900, 0, z + 700), (x1 + 900, 0, z), (x0 - 900, 0, z), "hall_floor")
    hall += box(x0 - 900, 0, z + 660, x1 + 900, 230, z + 690, "trim", skip=("front", "bottom", "left", "right"))
    a.add("hall", hall, col=False, max_edge=9000, ao=False)
    ang = math.radians(17)
    ex, ez = x0 + 10 + (x1 - x0) * math.cos(ang), z - 60 - (x1 - x0) * math.sin(ang)
    fan = Mesh().face((ex + 5, 1.6, ez + 10), (x1 - 5, 1.6, z - 5), (x1 + 1750, 1.6, z - 560), (ex + 1500, 1.6, ez - 760), mat="light_fan", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    a.add("light_fan", fan, col=False, max_edge=9000, ao=False)
    # The leaf, and a wall from its free edge to the frame: nobody gets behind it, where the camera can't follow
    c = quad((ex, -30, ez), (x0, -30, z - 60), (x0, h, z - 60), (ex, h, ez))
    c += quad((ex + 10, -30, z), (ex + 10, -30, ez), (ex + 10, h, ez), (ex + 10, h, z))
    a.collision("door_col", c)


def rug(L, a):
    cx, cz = CASTLE
    out, y = Mesh(), 14
    rings = [(RUG_R, "rug_cream"), (RUG_R - 160, "rug_dark"), (RUG_R - 700, "rug_light"), (RUG_R - 880, "rug_dark"), (0, None)]
    n = 36
    out += lathe([(RUG_R + 40, 0), (RUG_R, y)], n, "rug_cream", cx, cz)
    for (r1, m), (r0, _) in zip(rings, rings[1:]):
        out += ring(cx, y, cz, r0, r1, n, m) if r0 else disc(cx, y, cz, r1, n, m)
    # fringe
    for i in range(n * 2):
        t = TAU * (i + 0.5) / (n * 2)
        s, c = math.sin(t), math.cos(t)
        d = 26
        p = lambda r, k, yy: (cx + r * s + k * c, yy, cz + r * c - k * s)
        out.face(p(RUG_R + 120, d, 3), p(RUG_R + 120, -d, 3), p(RUG_R + 20, -d, 9), p(RUG_R + 20, d, 9), mat="rug_cream")
    a.add("rug", out, col=False, max_edge=800)
    # no side: a wall 15 high keeps the foes from coming back up
    a.collision("rug_col", disc(cx, y, cz, RUG_R, 24, None), "SURFACE_NOISE_DEFAULT")


# -- train --------------------------------------------------------------------------------------------------------
def railway(L, a):
    a.add("track", track.build(), max_edge=900)
    # viaduct: three arches under the level part, trestles under the slopes
    out, col = Mesh(), Mesh()
    for i, (x, c) in enumerate(((-1760, "red"), (-960, "yellow"), (-160, "blue"))):
        m = f"paint_{c}"
        arch_ = arch(800, track.DECK - 40, 400, 560, 640, {"side": m, "inner": "paint_cream", "top": m}, n=6)
        out += arch_.move(x, 0, -4500)
        for s in (-1, 1):
            col += cbox(x + s * 340, 0, -4500, 120, track.DECK - 40, 400)
        out += bevel_box(x, track.DECK - 175, -4500 + 200, 150, 130, 60, 16, "paint_white").rot_y(0)
    colors = ["green", "orange", "purple", "red", "blue", "yellow"]
    marks = [track.CLIMB + d for d in (1050, 1500, 1950, 2400, 2850)] + [track.FALL + track.RAMP - d for d in (1050, 1500, 1950, 2400, 2850)]
    for i, s in enumerate(marks):
        (x, y, z), (dx, dz) = track.at(s)
        yaw, h, c = math.degrees(math.atan2(dx, dz)), y - 66, colors[i % 6]
        t = Mesh()
        for sd in (-1, 1):
            t += box(sd * 165 - 45, 0, -45, sd * 165 + 45, h, 45, f"paint_{c}", skip=("top", "bottom"))
        t += box(-225, h - 110, -58, 225, h, 58, "paint_cream", skip=("top",))
        out += t.rot_y(yaw).move(x, 0, z)
        for sd in (-1, 1):
            col += cbox(0, 0, 0, 110, h, 110).move(sd * 165, 0, 0).rot_y(yaw).move(x, 0, z)
        out += toys.shade(x, z, 700, 300, yaw, 2)
    a.add("viaduct", out, col=False)
    a.collision("viaduct_col", col)
    # station
    SX = STATION_X + 550
    st, y = Mesh(), 224
    st += box(-1250, 0, 2860, 150, y, 3298, {"side": "paint_cream", "top": "shelf"}, skip=("bottom",))
    st += box(-1250, y - 40, 3298, 150, y, 3308, "paint_red", skip=("back",))
    for x in (-1160, 60):
        st += box(x - 32, y, 2920, x + 32, y + 470, 2984, "paint_red", skip=("bottom", "top"))
    st += box(-1330, y + 470, 2780, 230, y + 520, 3230, {"side": "paint_yellow", "bottom": "under"})
    st += ramp(0, 0, 0, 1560, 225, 110, {"side": "paint_yellow", "top": "paint_green"}).move(-550, y + 520, 2780) + \
        ramp(0, 0, 0, 1560, 225, 110, {"side": "paint_yellow", "top": "paint_green"}, yaw=180).move(-550, y + 520, 3230)
    for i, ch in enumerate("TOYS"):
        st += box(-130, 0, -16, 130, 210, 16, {"side": "shelf", "front": art.letter(L, ch, art.CYCLE[i]), "back": art.letter(L, ch, art.CYCLE[i])}, skip=("bottom",)).move(-970 + i * 280, y + 640, 3000)
    a.add("station", st.move(SX), col=False)
    a.add("station_shadow", toys.shade(-550 + SX, 3040, 1900, 900, 0, 2, True), max_edge=2600)
    c = box(-1250, 0, 2860, 150, y, 3303, skip=("bottom",)) + box(-1160 - 40, y, 2912, -1160 + 40, y + 470, 2992) + box(20, y, 2912, 100, y + 470, 2992)
    c += box(-1330, y + 470, 2780, 230, y + 575, 3230)
    # steps up from the rug; Mario walks on a slope over them
    steps = Mesh()
    for i in range(3):
        steps += box(-1000, 0, 2590 + i * 90, -100, 56 * (i + 1), 2860, "shelf", skip=("bottom", "back"))
    c += ramp(-550, 0, 2500, 900, 360, y, yaw=0)
    a.add("station_steps", steps.move(SX), col=False)
    a.collision("station_col", c.move(SX))


STATION_X = 650      # middle of the platform; its edge is at z 3300, 20 from the wagons


# -- bed ----------------------------------------------------------------------------------------------------------
BED = (-W, -3300, -2900, 2300)   # x0, x1, z0, z1
BED_TOP = 1550
TEDDY = ((-5450, BED_TOP + 330, -2330), 28)     # place, yaw


def quilt_height(x, z):
    def bump(cx, cz, h, r):
        d = min(1.0, math.hypot(x - cx, z - cz) / r)
        return h * 0.5 * (1 + math.cos(math.pi * d))
    y = BED_TOP + bump(-5500, 1000, 800, 1900) + bump(-5650, -900, 620, 1500) + bump(-6500, 100, 380, 1500) + bump(-4100, -500, 230, 900)
    y += 34 * abs(math.sin(math.pi * (x + W) / 600)) * abs(math.sin(math.pi * (z + 1900) / 600))
    edge = smoothstep(-3650, -3300, x)
    return y - 60 * edge


def ramp_height(x, z):
    """The corner of the quilt that slid to the floor along the bed."""
    t = (2560 - z) / 2960
    if t <= 1:
        y = 1500 * max(0.0, t)
    else:
        y = 1500 * 0.5 * (1 + math.cos(math.pi * min(1.0, (t - 1) / 0.2)))
    u = (x + 3300) / 800
    y *= 1 - smoothstep(0.66, 1.0, u)
    if t > 0:
        y += 16 * math.sin(z / 95 + x / 160) * min(1, y / 200)
    return max(0.0, y)


def bed(L, a):
    x0, x1, z0, z1 = BED
    under, side = "under", "oak"
    f = Mesh()
    # frame and legs
    f += box(x0, 900, z0, x1 - 60, 1180, z1, {"side": side, "bottom": under}, skip=("top", "left", "back"))
    for z in (z0 + 90, z1 - 40):
        f += box(x1 - 240, 0, z - 90, x1 - 60, 900, z + 90, "oak_v", skip=("top", "bottom"))
        f += box(x0, 0, z - 90, x0 + 180, 900, z + 90, "oak_v", skip=("top", "bottom", "left"))
    # foot board with knobs
    f += box(x0, 900, z1, x1 - 40, 1790, z1 + 110, side, skip=("left",))
    # head board, with a rounded top
    prof = [(x0, 900), (x1 - 20, 900), (x1 - 20, 2150)] + [(lerp(x1 - 150, x0, i / 7), 2300 + 620 * math.sin(math.pi * (0.12 + 0.76 * i / 7)) ** 0.8) for i in range(8)]
    hb = Mesh()
    front, back = z0, z0 - 140
    for t in triangulate(prof):
        hb.face(*[(prof[i][0], prof[i][1], front) for i in t], mat=side)
        hb.face(*[(prof[i][0], prof[i][1], back) for i in reversed(t)], mat=side)
    for p, q in zip(prof, prof[1:]):
        hb.face((p[0], p[1], back), (q[0], q[1], back), (q[0], q[1], front), (p[0], p[1], front), mat="oak_dark")
    f += hb
    for x, z, top in ((x1 - 60, z1 + 55, 1790), (x1 - 60, z0 - 70, 2150)):
        f += cylinder(x, 0, z, 105, top + 90, 10, "oak_v", smooth=False, bottom=False)
        f += lathe([(130, top + 90), (130, top + 130), (60, top + 170), (150, top + 270), (150, top + 360), (0, top + 460)], 10, "paint_yellow", x, z)
    # mattress
    f += box(x0, 1180, z0, x1 - 40, BED_TOP, -1800, "sheet", skip=("left", "back", "bottom"))
    f += box(x0, 1180, -1800, x1 - 40, 1480, z1, "sheet", skip=("left", "back", "bottom", "top", "front"))
    a.add("bed", f, max_edge=1700)

    # quilt: patches of 600, each a little puffed up
    q, nx, nz = Mesh(), 11, 14
    pattern = [[(i * 3 + j * 5 + (i * j) % 3) % 8 for i in range(6)] for j in range(7)]
    xs, zs = [x0 + 300 * i for i in range(nx + 1)], [-1900 + 300 * j for j in range(nz + 1)]
    for j in range(nz):
        for i in range(nx):
            p = [(xs[i], zs[j + 1]), (xs[i + 1], zs[j + 1]), (xs[i + 1], zs[j]), (xs[i], zs[j])]
            pts = [(x, quilt_height(x, z), z) for x, z in p]
            n = polygon_normal(pts)
            q.face(*pts, mat=f"quilt_{'grip_' if n[1] < 0.88 else ''}{pattern[j // 2][i // 2]}", uv=[(x - x0, -z - 1900) for x, z in p], smooth=True)
    # hem at the pillow and at the foot board, and the side that hangs down
    hem, strip = Mesh(), Mesh()
    for i in range(nx):
        p = [(xs[i], zs[0]), (xs[i + 1], zs[0])]
        hem.face((p[1][0], quilt_height(*p[1]), zs[0]), (p[0][0], quilt_height(*p[0]), zs[0]), (p[0][0], BED_TOP - 10, zs[0] - 60), (p[1][0], BED_TOP - 10, zs[0] - 60), mat="quilt_hem", smooth=True)
        # solid, it reaches level to the pillow: no trench to get caught in
        ha, hb, ze = quilt_height(*p[0]), quilt_height(*p[1]), zs[0] - 120
        strip.face((p[0][0], ha, zs[0]), (p[1][0], hb, zs[0]), (p[1][0], hb, ze), (p[0][0], ha, ze))
        strip.face((p[1][0], BED_TOP - 10, ze), (p[0][0], BED_TOP - 10, ze), (p[0][0], ha, ze), (p[1][0], hb, ze))
        q.face((xs[i], 1480, z1 + 2), (xs[i + 1], 1480, z1 + 2), (xs[i + 1], quilt_height(xs[i + 1], z1), z1 - 1), (xs[i], quilt_height(xs[i], z1), z1 - 1), mat="quilt_hem", smooth=True)
    side_, m = Mesh(), 28
    zz = [-1960] + [-1900 + 150 * j for j in range(m + 1)]
    for z_a, z_b in zip(zz, zz[1:]):
        def col_(z):    # (length of cloth from the edge of the bed, point)
            wave = math.sin(z / 95.0)
            top = quilt_height(x1, max(z, -1900))
            hem = 760 + 55 * math.sin(z / 260.0)
            pts = [(x1, top, z), (x1 + 58 + 8 * wave, top - 130, z), (x1 + 60 + 18 * wave, top - 300, z), (x1 + 56 + 30 * wave, hem + 120, z), (x1 + 52 + 38 * wave, hem, z)]
            return [(d, p) for d, p in zip((0, 130, 300, top - hem - 120, top - hem), pts)]
        A, B = col_(z_a), col_(z_b)
        for k in range(4):
            row = max(0, int((z_a + 1900) // 600))
            kind = f"quilt_{pattern[row][5]}" if k < 2 else f"quilt_{(row * 3 + 6) % 8}" if k == 2 else "quilt_hem"
            side_.face(A[k + 1][1], B[k + 1][1], B[k][1], A[k][1], mat=kind, smooth=True,
                       uv=[(3300 + d, -z - 1900) for d, z in ((A[k + 1][0], z_a), (B[k + 1][0], z_b), (B[k][0], z_b), (A[k][0], z_a))])
    for f_ in side_.faces:  # counter-clockwise seen from +x
        f_.pts.reverse(); f_.uv.reverse()
    a.add("quilt", q, max_edge=900)
    a.add("quilt_side", side_, col=False, max_edge=900)
    # the folds are only for the eye: between two of them he slid on the spot for ever. What he touches is a rounded edge and a flat side
    c = Mesh()
    for z_a, z_b in zip(zz, zz[1:]):
        ta, tb = (quilt_height(x1, max(z, -1900)) for z in (z_a, z_b))
        c.face((x1, ta, z_a), (x1, tb, z_b), (x1 + 66, tb - 130, z_b), (x1 + 66, ta - 130, z_a))
        c.face((x1 + 66, ta - 130, z_a), (x1 + 66, tb - 130, z_b), (x1 + 66, 760, z_b), (x1 + 66, 760, z_a))
    if polygon_normal(c.faces[1].pts)[0] < 0:
        c = c.flip()
    a.collision("quilt_side_col", c, "SURFACE_NOISE_DEFAULT")
    a.add("quilt_end", hem, col=False, max_edge=900)
    a.collision("quilt_end_col", strip, "SURFACE_NOISE_DEFAULT")
    a.add("quilt_inside", side_.flip().paint(mat="cloth_red"), col=False, max_edge=900)

    # the way up: a corner of the quilt that slid down to the floor. The patches are measured along the cloth, not from above
    r = Mesh()
    rx = [-3300 + 25 * i for i in range(33)]
    rz = [2560 - 150 * i for i in range(25)]
    cloth = []       # per row: [(length of cloth, x, y)] at every 150 of length, up to the red hem, then the edge
    for z in rz:
        run, u = [(0.0, rx[0], ramp_height(rx[0], z))], 0.0
        for x in rx[1:]:
            y = ramp_height(x, z)
            u += math.hypot(x - run[-1][1], y - run[-1][2])
            run.append((u, x, y))

        def at(u, run=run):
            for p, q in zip(run, run[1:]):
                if u <= q[0]:
                    return (u, *lerp(p[1:], q[1:], (u - p[0]) / max(1e-6, q[0] - p[0])))
            return run[-1]
        end = u - 110
        cloth.append(([at(150.0 * k) for k in range(int((end - 40) // 150) + 1)] + [at(end)], run[-1]))
    kinds = [[0, 3, 6, 4], [5, 1, 2, 7], [2, 6, 4, 0], [7, 0, 1, 3], [4, 3, 5, 2], [1, 6, 0, 5], [3, 7, 2, 1]]
    for j, (za, zb) in enumerate(zip(rz, rz[1:])):
        (ra, ea), (rb, eb) = cloth[j], cloth[j + 1]
        if max(p[2] for p in ra + rb) < 1:
            continue
        va, vb = 2560 - za, 2560 - zb
        ia = ib = 0
        while ia < len(ra) - 1 or ib < len(rb) - 1:     # sew the two rows together
            step_a = ib == len(rb) - 1 or (ia < len(ra) - 1 and ra[ia + 1][0] <= rb[ib + 1][0])
            tri = [(ra[ia], za, va), (ra[ia + 1], za, va), (rb[ib], zb, vb)] if step_a else [(ra[ia], za, va), (rb[ib + 1], zb, vb), (rb[ib], zb, vb)]
            u = sum(t[0][0] for t in tri) / 3
            r.face(*[(p[1], p[2], z) for p, z, _ in tri], mat=f"quilt_grip_{kinds[j // 4 % 7][min(3, int(u // 600))]}", smooth=True, uv=[(p[0], v) for p, _, v in tri])
            ia, ib = (ia + 1, ib) if step_a else (ia, ib + 1)
        p, q = ra[-1], rb[-1]
        r.face((p[1], p[2], za), (ea[1], ea[2], za), (eb[1], eb[2], zb), (q[1], q[2], zb), mat="quilt_hem", smooth=True, uv=[(0, va), (110, va), (110, vb), (0, vb)])
    a.add("quilt_ramp", r, max_edge=900)
    inner = Mesh()
    for za, zb in zip(rz, rz[1:]):
        ya, yb = min(ramp_height(x1, za), 1180), min(ramp_height(x1, zb), 1180)
        if max(ya, yb) > 1:
            inner.face((x1 - 2, 0, zb), (x1 - 2, 0, za), (x1 - 2, ya, za), (x1 - 2, yb, zb), mat="cloth_blue")
    a.add("quilt_ramp_inside", inner.flip() if inner.faces and polygon_normal(inner.faces[3].pts)[0] > 0 else inner, max_edge=1200)

    # pillow and teddy bear
    p = Mesh()
    pcx, pcz, w, d, h = -4950, -2390, 1500, 420, 330
    pr = lambda u, v: (pcx + w * math.copysign(abs(math.cos(u)) ** 0.35, math.cos(u)) * math.cos(v) ** 0.7,
                       BED_TOP + 150 + h * math.copysign(abs(math.sin(v)) ** 0.9, math.sin(v)),
                       pcz + d * math.copysign(abs(math.sin(u)) ** 0.35, math.sin(u)) * math.cos(v) ** 0.7)
    nu, vs = 16, [-0.45, 0.0, 0.5, 0.95, 1.3]
    for i in range(nu):
        u0, u1 = TAU * i / nu, TAU * (i + 1) / nu
        for v0, v1 in zip(vs, vs[1:]):
            p.face(pr(u1, v0), pr(u0, v0), pr(u0, v1), pr(u1, v1), mat="pillow", smooth=True)
        p.face(pr(u1, vs[-1]), pr(u0, vs[-1]), (pcx, BED_TOP + 150 + h, pcz), mat="pillow", smooth=True)
    a.add("pillow", p, col=False, max_edge=1500)
    k = Mesh()
    for i in range(nu):    # solid: the same, but upright below its widest part
        u0, u1 = TAU * i / nu, TAU * (i + 1) / nu
        foot = lambda u: (pr(u, 0)[0], BED_TOP - 10, pr(u, 0)[2])
        k.face(foot(u1), foot(u0), pr(u0, 0), pr(u1, 0))
        for v0, v1 in zip(vs[1:], vs[2:]):
            k.face(pr(u1, v0), pr(u0, v0), pr(u0, v1), pr(u1, v1))
        k.face(pr(u1, vs[-1]), pr(u0, vs[-1]), (pcx, BED_TOP + 150 + h, pcz))
    a.collision("pillow_col", k, "SURFACE_NOISE_DEFAULT")
    bear = toys.teddy().rot_y(TEDDY[1]).move(*TEDDY[0])
    a.add("teddy", bear, col=False, max_edge=1500)
    a.collision("teddy_col", toys.teddy_col(345).rot_y(28).move(-5450, BED_TOP + 330, -2330) + box(-5950, BED_TOP - 10, z0 - 10, -5000, BED_TOP + 660, -2420, "fur", skip=("bottom",)))   # and nothing falls behind him
    # under the bed
    u = Mesh()
    for x, y, z, s in ((-6300, 330, 900, 260), (-6350, 420, -1500, 200), (-5900, 300, -2300, 150)):
        u += picture(x, y, z, s, s / 2, "eyes", yaw=70)
    a.add("eyes", u, ao=False)


def night_table(L, a):
    x, z, h = -5950, -4250, 1200
    out = box(x - 650, 120, z - 700, x + 650, h - 80, z + 700, {"side": "paint_teal"}, skip=("left", "bottom", "top"))
    out += box(x - 650, h - 80, z - 770, x + 720, h, z + 770, "shelf", skip=("left",))
    for sx in (-560, 560):
        for sz in (-610, 610):
            out += cbox(x + sx, 0, z + sz, 130, 120, 130, "shelf", skip=("top", "bottom"))
    for i, c in enumerate(("cream", "cream")):
        out += box(x + 650, 190 + i * 470, z - 600, x + 672, 600 + i * 470, z + 600, f"paint_{c}", skip=("left",))
        out += sphere(x + 720, 395 + i * 470, z, 70, 8, 5, "paint_yellow")
    out += lathe([(260, h), (270, h + 60), (120, h + 130), (170, h + 300), (110, h + 480), (45, h + 560), (45, h + 700)], 12, "paint_blue", x, z)
    # milk and cookies: one of them is bitten into
    px, pz = -5570, -3790
    out += lathe([(120, 0), (232, 26), (226, 34), (110, 12), (0, 12)], 16, ["paint_white", "paint_teal", "paint_white", "paint_white"], px, pz, False).move(0, h, 0)
    for i, (dx, dz, y, yaw) in enumerate(((-70, 40, 14, 20), (75, 50, 14, 80), (5, -75, 14, 140), (10, 20, 52, 200))):
        rim_ = [(96 * math.sin(TAU * k / 14), 96 * math.cos(TAU * k / 14)) for k in range(14)]
        if i == 3:
            rim_[4:7] = [(60, -5), (38, -28), (50, -52)]
        ck = prism(rim_, 0, 36, {"side": "cookie_side", "top": "cookie", "bottom": "cookie_side"})
        for k in range(6):
            t, r = k * 2.4, 22 + 11 * k
            if i != 3 or not (math.sin(t) > 0.3 and math.cos(t) < 0.4):
                ck += sphere(r * math.sin(t) * 0.95, 35, r * math.cos(t) * 0.95, 13, 5, 3, "oak_dark", 9)
        out += ck.rot_y(yaw).move(px + dx, h + y, pz + dz)
    mx, mz = -5480, -4700
    out += lathe([(92, 8), (112, 250), (0, 250)], 14, ["snow", "snow"], mx, mz).move(0, h, 0)
    a.add("milk_glass", lathe([(0, 0), (100, 0), (124, 350)], 14, "glass", mx, mz).move(0, h, 0), col=False, ao=False)
    a.collision("milk_col", cylinder(mx, h, mz, 118, 350, 8) + cylinder(px, h, pz, 200, 30, 10, None, 170) + cylinder(px, h + 30, pz, 110, 58, 8))
    a.add("milk_shadow", toys.shade(mx, mz, 330, y=h + 1.5) + toys.shade(px, pz, 600, y=h + 1.5) + toys.shade(x, z, 760, y=h + 1.5), max_edge=2600)
    a.add("night_table", out, col=False)
    shade_ = lathe([(560, h + 620), (330, h + 1420)], 14, "lampshade", x, z)
    shade_ += lathe([(330, h + 1420), (560, h + 620)], 14, "lampshade", x, z)
    a.add("lampshade", shade_, col=False, ao=False, max_edge=2000)
    c = box(x - 650, 0, z - 770, x + 720, h, z + 770, skip=("left", "bottom")) + cylinder(x, h, z, 170, 620, 8) + cylinder(x, h + 620, z, 520, 800, 8, None, 330)
    a.collision("night_table_col", c)
    a.add("night_table_shadow", toys.shade(x + 150, z, 1700, 1900, 0, 2, True), max_edge=2600)


# -- under the window ---------------------------------------------------------------------------------------------
def bench(L, a):
    """Low shelf under the window; only the train gets Mario up here."""
    x0, x1, z0, z1, h = -3200, -700, -W, -5200, 1000
    out = box(x0, h - 90, z0, x1, h, z1, "shelf", skip=("back", "bottom")) + box(x0, 0, z0, x1, 90, z1 - 30, "shelf", skip=("back", "bottom", "top"))
    out += box(x0, 90, z0, x0 + 90, h - 90, z1, "shelf_v", skip=("back", "top", "bottom")) + box(x1 - 90, 90, z0, x1, h - 90, z1, "shelf_v", skip=("back", "top", "bottom"))
    for i, c in enumerate(("red", "yellow", "blue")):
        xa, xb = x0 + 90 + i * 773, x0 + 90 + (i + 1) * 773
        if i:
            out += box(xa - 35, 90, z0, xa + 35, h - 90, z1, "shelf_v", skip=("back", "top", "bottom"))
        out += box(xa + 60, 90, z1 - 200, xb - 60, 760, z1 - 60, f"cloth_{c}", skip=("back", "bottom"))
        cx = (xa + xb) / 2
        out += box(cx - 130, 560, z1 - 64, cx + 130, 620, z1 - 50, "cloth_cream", skip=("back",))
    out += quad((x0, h - 90, z1), (x0, h - 90, z1 - 700), (x1, h - 90, z1 - 700), (x1, h - 90, z1), "under")
    a.add("bench", out, col=False, max_edge=900)
    a.collision("bench_col", box(x0, 0, z0, x1, h, z1, skip=("back", "bottom")))
    c, cc = Mesh(), Mesh()
    for x, z, y, w, d, t, m, yaw in ((-2850, -6130, h, 640, 600, 230, "red", 6), (-2300, -6200, h, 620, 640, 230, "blue", -8), (-2290, -6230, h + 230, 580, 540, 220, "yellow", 5)):
        c += bevel_box(x, y, z, w, t, d, 70, f"cloth_{m}", yaw) + toys.button(46, 6, "white").move(x, y + t, z)
        cc += cbox(x, y, z, w - 60, t, d - 60, yaw=yaw)
    a.add("cushions", c, col=False)
    a.collision("cushions_col", cc, "SURFACE_NOISE_DEFAULT")


TANK = (1400, 3400, -6500, -5300)
WATER_Y = 950


RUIN = ((2050, 190, -5980), -24)      # sunken castle in the tank: place, yaw


def ruin_mesh():
    """To swim through. An object: glass while it hides Mario."""
    out = arch(560, 420, 260, 250, 270, {"side": "paint_purple", "inner": "paint_pink", "top": "paint_purple"}, n=6)
    for s in (-1, 1):
        out += cylinder(s * 330, 0, 0, 120, 520, 10, "paint_purple", smooth=False, bottom=False) + cone(s * 330, 520, 0, 165, 200, 10, "paint_teal", smooth=False)
    return out


def rim_boxes():
    """Rim of the tank as boxes (x0, x1, y0, y1, z0, z1) round its middle on the floor; an object like the ruin."""
    w, d, t = (TANK[1] - TANK[0]) / 2, (TANK[3] - TANK[2]) / 2, 100
    return [(-w, w, 990, 1050, d - t, d), (-w, w, 990, 1050, -d, t - d), (-w, t - w, 990, 1050, t - d, d - t), (w - t, w, 990, 1050, t - d, d - t)]


def aquarium(L, a):
    x0, x1, z0, z1 = TANK
    base, rim, t = 150, 1050, 100
    out = box(x0 - 60, 0, z0, x1 + 60, base, z1 + 60, "paint_blue", skip=("back", "bottom"))      # rim and ruin are objects: rim_mesh(), ruin_mesh()
    for x in (x0, x1 - 50):
        for z in (z0, z1 - 50):
            out += box(x, base, z, x + 50, rim - 60, z + 50, "paint_blue", skip=("top", "bottom"))
    out += terrain(x0 + 20, z0 + 20, x1 - 20, z1 - 20, 6, 4, lambda x, z: base + 40 + 45 * math.sin(x / 190) * math.cos(z / 170) + 40, "gravel")
    for i in range(3):
        out += box(-60, 0, -70, 60, 120, 70, "paint_orange", skip=("bottom",)).rot_y(30 * i).move(3050 + 70 * i, base + 70, -5700 - 90 * i)
    out += box(x0, rim - 60, -W, x1, rim, z0, "paint_blue", skip=("back",))       # ledge to the wall: no gap to fall into
    out += box(x0 - 60, base, -W, x1 + 60, 360, z0, "paint_blue", skip=("back", "bottom"))
    a.add("aquarium", out, col=False)
    w = Mesh()
    for x, z, k in ((1620, -5600, 1.0), (1610, -6330, 1.0), (2620, -6330, 1.3), (3180, -6200, 1.1), (2800, -5560, 0.8), (1580, -6000, 0.9)):
        w += cross_planes(x, base + 60, z, 260 * k, 520 * k, "weed")
    a.add("weeds", w, max_edge=900, ao=False)
    i, top = 12, rim - 60        # the panes stand a bit inside the posts
    g = quad((x0 + 50, base, z1 - i), (x1 - 50, base, z1 - i), (x1 - 50, top, z1 - i), (x0 + 50, top, z1 - i), "glass")
    g += quad((x0 + i, base, z0 + 50), (x0 + i, base, z1 - 50), (x0 + i, top, z1 - 50), (x0 + i, top, z0 + 50), "glass")
    g += quad((x1 - i, base, z1 - 50), (x1 - i, base, z0 + 50), (x1 - i, top, z0 + 50), (x1 - i, top, z1 - 50), "glass")
    a.add("glass", g, ao=False, max_edge=1200)
    a.water(x0 + t, z0 + t, x1 - t, z1 - t, WATER_Y, "water")
    c = Mesh()
    walls = Mesh()
    for bx0, bx1, bz0, bz1 in ((x0, x1, z1 - t, z1), (x0, x0 + t, z0 + t, z1 - t), (x1 - t, x1, z0 + t, z1 - t)):
        walls += box(bx0, base - 40, bz0, bx1, rim, bz1, skip=("bottom",))
    a.collision("glass_col", walls, "SURFACE_NO_CAM_COLLISION")
    a.collision("tank_back_col", box(x0 - 60, 0, -W - 10, x1 + 60, 360, z0 + 4, skip=("bottom",)) + box(x0, base - 40, -W - 10, x1, rim, z0 + t, skip=("bottom",)))     # the camera doesn't squeeze in behind the tank
    c += box(x0 - 60, 0, z0 - 100, x1 + 60, base, z1 + 60, skip=("back", "bottom"))
    c += quad((x0 + t, base + 80, z1 - t), (x1 - t, base + 80, z1 - t), (x1 - t, base + 80, z0 + t), (x0 + t, base + 80, z0 + t))
    for s in (-1, 1):
        c += cylinder(s * 300, 0, 0, 150, 640, 6).rot_y(-24).move(2050, base + 60, -5980)
    c += cbox(0, 270, 0, 400, 150, 260).rot_y(-24).move(2050, base + 60, -5980)
    a.collision("aquarium_col", c)
    s = (toys.brick(4, 3, "yellow", 180) + toys.brick(4, 2, "red", 180).move(0, 180, -100) + toys.brick(2, 2, "green", 180).move(-200, 360, -100)).move(3000, 0, -4940)
    sc = (toys.brick_col(4, 3, 180) + toys.brick_col(4, 2, 180).move(0, 180, -100) + toys.brick_col(2, 2, 360).move(-200, 360, -100)).move(3000, 0, -4940)
    s += toys.brick(2, 2, "green", 180, studs=True).move(2800, 540, -5040)
    a.add("tank_steps", s, col=False)
    a.collision("tank_steps_col", sc)
    a.add("tank_shadow", toys.shade(2400, -5250, 2700, 700, 0, 2, True) + toys.shade(3000, -4930, 1250, 1000, 0, 2.5, True), max_edge=2600)


def dresser(L, a):
    x0, x1, h = 3700, 6100, 2200
    out, col = Mesh(), Mesh()
    out += box(x0, 0, -W, x1, h - 70, -5400, "paint_white", skip=("back", "bottom", "top", "front"))
    out += box(x0 - 60, h - 70, -W, x1 + 60, h, -5330, "paint_white", skip=("back",))
    out += box(x0, 0, -5460, x1, 120, -5400, "paint_white", skip=("back", "bottom"))
    for x in (x0, x1 - 60):
        out += box(x, 0, -5460, x + 60, h - 70, -5400, "paint_white", skip=("back", "bottom", "top"))
    col += box(x0 - 60, h - 70, -W, x1 + 60, h, -5330, skip=("back",)) + box(x0, 0, -W, x1, h - 70, -5400, skip=("back", "bottom", "top"))
    cols = ["red", "orange", "yellow", "green", "blue"]
    linen = ["cloth_white", "cloth_blue", "cloth_pink", "cloth_cream", "cloth_red"]
    for i, c in enumerate(cols):
        front, y = -3700 - 350 * i, 130 + 400 * i
        xa, xb, t, top = x0 + 70, x1 - 70, 70, y + 380
        m = f"paint_{c}"
        out += box(xa, y, front - t, xb, top, front, m, skip=("bottom",) if i == 0 else ())
        for x in (xa, xb - 50):
            out += box(x, y, -5400, x + 50, top, front - t, m, skip=("front", "back"))
        out += quad((xa, y, -5400), (xb, y, -5400), (xb, y, front), (xa, y, front), "under")
        # folded clothes fill it to the brim
        bump = lambda x, z, i=i: top - 18 + 13 * math.sin(x / 130 + i) * math.sin(z / 90)
        out += terrain(xa + 50, -5400 if i == 4 else front - 460, xb - 50, front - t, 6, 1, bump, linen[i])
        for kx in (x0 + 650, x1 - 650):
            out += lathe([(0, 0), (95, 0), (105, 40), (70, 80), (0, 92)], 10, "paint_white").rot_x(90).move(kx, y + 210, front)
        col += box(xa, y, -5400, xb, top, front, skip=("back",))
        if i < 4:  # rolled socks make a step half-way to the next drawer
            sx = (x1 - 420) if i % 2 == 0 else (x0 + 420)
            sock = sphere(0, 105, 0, 165, 10, 6, f"cloth_{('green', 'red', 'purple', 'yellow')[i]}", 118)
            sock += sphere(0, 105, 0, 172, 10, 1, "cloth_white", 118, lo=-14, hi=14)
            out += sock.move(sx, top - 14, front - 205)
            col += cbox(sx, top - 40, front - 205, 270, 240, 250)
    out += toys.brick(3, 2, "blue", 180).move(4350, 0, -3496) + toys.brick(2, 2, "yellow", 180).move(4250, 180, -3496)
    col += toys.brick_col(3, 2, 180).move(4350, 0, -3496) + toys.brick_col(2, 2, 180).move(4250, 180, -3496)
    for x, yaw, s_ in ((x0, -90, -1), (x1, 90, 1)):     # sides: a sunken panel in a teal frame; stickers, and a scribble as high as a child reaches
        d0, d1 = -(1200 - 30) / 2, (1200 - 30) / 2
        m = Mesh()
        for a0, a1, b0, b1 in ((d0, d1, 40, 210), (d0, d1, h - 250, h - 80), (d0, d0 + 150, 210, h - 250), (d1 - 150, d1, 210, h - 250)):
            m += box(a0, b0, 0, a1, b1, 26, "paint_teal", skip=("back",))
        m += quad((d0 + 150, 210, 4), (d1 - 150, 210, 4), (d1 - 150, h - 250, 4), (d0 + 150, h - 250, 4), "paint_cream")
        for k, (px, py, sz, tilt) in {"star": (-190, 1590, 340, 9), "rocket": (160, 1230, 370, -12), "dino": (-140, 830, 340, 6)}.items():
            m += picture(0, 0, 0, sz, sz, "sticker_" + k).rot_z(tilt).move(px * -s_, py, 9)
        m += picture(120 * -s_, 440, 8, 460, 420, "scribble")
        out += m.rot_y(yaw).move(x, 0, -6000 + 15)
    a.add("dresser", out, col=False, max_edge=2600)
    a.collision("dresser_col", col)
    a.add("dresser_shadow", toys.shade((x0 + x1) / 2, -4600, 2900, 2300, 0, 2, True) + toys.shade(4350, -3440, 850, 650, 0, 2.5, True), max_edge=2600)
    # on top: picture, clock
    t = Mesh()
    pic = box(-430, 0, -30, 430, 760, 30, {"side": "shelf"}, skip=("bottom",)) + picture(0, 380, 32, 700, 600, "draw_castle")
    t += pic.rot_x(-9).rot_y(-14).move(5350, h, -6150)
    clock = cylinder(0, 0, 0, 330, 180, 14, {"side": "paint_red", "top": "paint_cream"}, smooth=False).rot_x(90).move(0, 420, -90)
    for i in range(12):
        ang = TAU * i / 12
        clock += box(-10, 250, 0, 10, 292, 3, "black", skip=("back",)).rot_z(math.degrees(ang)).move(0, 420, 92)
    clock += box(-14, 0, 0, 14, 230, 6, "black", skip=("back",)).rot_z(-150).move(0, 420, 92) + box(-16, 0, 0, 16, 160, 8, "black", skip=("back",)).rot_z(-25).move(0, 420, 92)
    for s in (-1, 1):
        clock += sphere(s * 200, 790, 0, 110, 8, 5, "paint_yellow") + cylinder(s * 190, 0, 0, 30, 140, 6, "paint_yellow", 40)
    t += clock.rot_y(20).move(4250, h, -6050)
    a.add("dresser_top", t, col=False)
    a.collision("dresser_top_col", cbox(5350, h, -6150, 860, 760, 160, yaw=-14) + cbox(4250, h, -6050, 640, 860, 260, yaw=20))


# -- bookshelf ----------------------------------------------------------------------------------------------------
SH_Z = (-2900, 2100)
LEVELS = [(150, 4700), (950, 4900), (1750, 5150), (2550, 5400), (3500, 5500)]   # top of the board, x of its front edge
DIVIDERS = (-1200, 500)


def bookshelf(L, a):
    z0, z1 = SH_Z
    rng = random.Random(7)
    out, col, t = Mesh(), Mesh(), 130    # thinner than 120 and Mario slips between his two wall checks instead of grabbing the edge
    # sides, cut like a ladder; the northern one leaves the third board free for the ruler that comes from the dresser
    def panel(poly, z, d):
        p = prism([(x, y) for x, y in poly], 0, d, {"side": "shelf_v", "top": "shelf_v", "bottom": "shelf_v"})
        return p.warp(lambda q: (q[0], q[2], q[1] + z)).flip()
    south = [(4640, 0), (4640, 160), (5426, 3500), (W, 3500), (W, 0)]
    north = [(4640, 0), (4640, 160), (5205, 2560), (5800, 2560), (5800, 3250), (5900, 3560), (W, 3560), (W, 0)]
    out += panel(north, z0 - 60, 60) + panel(south, z1, 60)
    out += box(4760, 0, z0, W, 150 - t, z1, "shelf", skip=("right", "bottom", "top", "front", "back"))
    gap = (-780, -60)
    for i, (y, lip) in enumerate(LEVELS):
        spans = [(z0, z1)] if i != 2 else [(z0, gap[0]), (gap[1], z1)]
        for za, zb in spans:
            out += box(lip, y - t, za, W, y, zb, "shelf", skip=("right",) + (() if len(spans) > 1 else ("front", "back")))
            col += box(lip, y - t, za - (60 if za == z0 else 0), W, y, zb + (60 if zb == z1 else 0), skip=("right",))
    for d in DIVIDERS:
        for i, ((ya, lip), (yb, lip2)) in enumerate(zip(LEVELS, LEVELS[1:])):
            out += box(max(lip2 + 60, lip + 340), ya, d - 35, W, yb - t, d + 35, "shelf_v", skip=("right", "top", "bottom"))
            col += box(max(lip2 + 60, lip + 340), ya, d - 50, W, yb - t, d + 50, skip=("right",))
    # side panels: thicker than they look, or they'd pull Mario through
    # (the northern one goes straight up from the top board's underside: its slope would be a floor above the board, and he'd sink in)
    solid = north[:4] + [(5800, 3250), (5839, 3370), (5839, 3560)] + north[6:]
    for za, zb, front in ((z0 - 140, z0, solid), (z1, z1 + 100, south)):
        c = prism([(x, y) for x, y in front], 0, zb - za).warp(lambda q: (q[0], q[2], q[1] + za)).flip()
        col += c
    a.add("bookshelf", out, col=False, max_edge=2600)

    # books: rows at the back, spines a good step behind the edge
    spines = [5250, 5500, 5760, 5950]
    names = ["red", "blue", "green", "yellow", "purple", "orange", "teal", "cream", "pink"]
    rows, rcol = Mesh(), Mesh()
    bays = [(z0 + 10, DIVIDERS[0] - 40), (DIVIDERS[0] + 40, DIVIDERS[1] - 40), (DIVIDERS[1] + 40, z1 - 10)]
    leave = {(0, 0): (0.55, 1.0), (0, 2): (0.0, 0.3), (1, 1): (0.0, 0.2), (2, 2): (0.62, 1.0), (3, 0): (0.0, 0.35), (3, 1): (0.6, 1.0)}
    for lv in range(4):
        y, room_ = LEVELS[lv][0], LEVELS[lv + 1][0] - t - LEVELS[lv][0]
        for b, (za, zb) in enumerate(bays):
            f0, f1 = leave.get((lv, b), (None, None))
            z, last = za, None
            hmax = 0
            start = za
            while z < zb - 90:
                w = rng.choice((150, 190, 230, 280))
                w = min(w, zb - z)
                u = (z + w / 2 - za) / (zb - za)
                if f0 is not None and f0 <= u <= f1:
                    if hmax:
                        rcol += box(spines[lv], y, start, W, y + room_ + 5, z, skip=("right", "bottom", "top"))   # solid up to the next board: on top of them he'd be wedged
                        hmax = 0
                    z += w
                    start = z
                    continue
                h = rng.uniform(0.62, 0.9) * room_
                c = rng.choice([n for n in names if n != last]); last = c
                x = spines[lv] + rng.choice((0, 0, 30, 60))
                rows += box(x, y, z + 2, W, y + h, z + w - 2, {"side": f"cloth_{c}", "left": f"spine{rng.randrange(3)}_{c}", "top": "pages"}, skip=("right", "bottom"))
                hmax = max(hmax, h)
                z += w
            if hmax:
                rcol += box(spines[lv], y, start, W, y + room_ + 5, zb, skip=("right", "bottom", "top"))
    a.add("books", rows, col=False, max_edge=1300)
    a.collision("books_col", rcol + col)

    # the way up, book by book: piles at the ends of the ledges and one pulled out over the gap
    p, pc = Mesh(), Mesh()
    def pile(x, z, y, items, back=None):
        """back: x of the spines behind it. The books reach that far, or he'd drop behind the pile and through the row."""
        nonlocal p, pc
        for w, th, d, c, yaw in items:
            if back:
                x0 = x - w / 2
                w = back + 12 - x0
                p += toys.lying_book(w, th, d, c, "left").rot_y(yaw).move(x0 + w / 2, y, z)
                pc += cbox(x0 + w / 2, y, z, w, th, d, yaw=yaw) + box(x0 + w / 2, y, z - d / 2 - 20, back + 60, y + th, z + d / 2 + 20)
            else:
                p += toys.lying_book(w, th, d, c, "left").rot_y(yaw).move(x, y, z)
                pc += cbox(x, y, z, w, th, d, yaw=yaw)
            y += th
    y1, y2, y3 = LEVELS[1][0], LEVELS[2][0], LEVELS[3][0]
    pile(5190, -1700, y1, [(560, 140, 620, "red", 4), (520, 130, 560, "yellow", -5)], spines[1])                       # +270
    pile(5080, -2420, y1, [(560, 140, 700, "blue", -3), (560, 120, 640, "green", 4), (520, 120, 600, "orange", -6), (500, 110, 560, "purple", 2)], spines[1])  # +490: more would leave no headroom under the board
    pile(5080, 960, y1, [(620, 130, 420, "teal", 8), (560, 110, 380, "pink", -4)], spines[1])                           # something to climb in bay C
    pile(5440, 1000, y2, [(560, 140, 600, "green", 5), (520, 130, 540, "red", -4)], spines[2])
    pile(5330, 1720, y2, [(560, 140, 620, "purple", -4), (540, 120, 600, "yellow", 3), (520, 120, 560, "blue", -3), (500, 100, 520, "orange", 5)], spines[2])
    pc += box(4900, y1, -2080, spines[1] + 60, y1 + 140, -2000)    # nobody squeezes in between these two
    # one more on the outer half of both piles, where the board above isn't in the way: the last step is 210 to 220
    pile(4980, -2420, y1 + 490, [(280, 100, 460, "red", 3)])
    pile(5235, 1720, y2 + 480, [(280, 100, 440, "teal", -2)])
    pile(5930, -2350, y3, [(560, 110, 500, "yellow", 12), (500, 90, 440, "blue", -8)])
    a.add("piles", p, col=False)
    # the book over the gap: pulled out of the row
    a.add("gap_book", toys.lying_book(900, 150, 340, "red", "left").move(5400, y2 - 190, -420), col=False)
    pc += cbox(5400, y2 - 190, -420, 900, 150, 340)
    pc += cbox(6050, y2 - 750, -420, 500, 560, 300)
    a.add("gap_books", box(5800, y1, -570, W, y2 - 190, -270, {"side": "cloth_blue", "left": "spine1_blue"}, skip=("right", "bottom")), col=False)
    # a leaning book in the lowest bay is a ramp and hides something
    lean = toys.lying_book(760, 120, 560, "orange", "left").rot_z(33).move(5120, 150, -1900)
    a.collision("piles_col", pc)
    g = Mesh()
    # globe on the third board, snow globe and cup on the top
    globe = cylinder(0, 0, 0, 190, 50, 12, "paint_yellow", smooth=False, bottom=False) + cylinder(0, 50, 0, 40, 100, 8, "paint_yellow")
    globe += sphere(0, 330, 0, 205, 12, 8, "paint_blue")
    for f in globe.faces:
        if f.mat == "paint_blue":
            q = [sum(c[i] for c in f.pts) / len(f.pts) for i in range(3)]
            if math.sin(q[0] / 90) + math.sin(q[1] / 80 + 1) + math.cos(q[2] / 100) > 0.75:
                f.mat = "paint_green"
    g += globe.move(5960, y3, 1400)
    a.add("shelf_things", g, col=False)
    a.collision("shelf_things_col", cylinder(5960, y3, 1400, 200, 540, 8))
    a.add("shelf_shadow", toys.shade(4500, -400, 900, 5600, 0, 2, True), max_edge=2600)

    # ruler from the dresser to the third board
    ru = Mesh()
    A, B = (5560, 2202, -5420), (5560, 2594, -2850)
    w, th = 200, 26
    n = 4
    for i in range(n):
        p0, p1 = lerp(A, B, i / n), lerp(A, B, (i + 1) / n)
        ru.face((p0[0] - w / 2, p0[1], p0[2]), (p1[0] - w / 2, p1[1], p1[2]), (p1[0] + w / 2, p1[1], p1[2]), (p0[0] + w / 2, p0[1], p0[2]), mat="ruler",
                uv=[(0, i * 650), (0, i * 650 + 650), (400, i * 650 + 650), (400, i * 650)])
        ru.face((p0[0] + w / 2, p0[1] - th, p0[2]), (p1[0] + w / 2, p1[1] - th, p1[2]), (p1[0] - w / 2, p1[1] - th, p1[2]), (p0[0] - w / 2, p0[1] - th, p0[2]), mat="track_side")
        ru.face((p0[0] + w / 2, p0[1], p0[2]), (p1[0] + w / 2, p1[1], p1[2]), (p1[0] + w / 2, p1[1] - th, p1[2]), (p0[0] + w / 2, p0[1] - th, p0[2]), mat="track_side")
        ru.face((p0[0] - w / 2, p0[1] - th, p0[2]), (p1[0] - w / 2, p1[1] - th, p1[2]), (p1[0] - w / 2, p1[1], p1[2]), (p0[0] - w / 2, p0[1], p0[2]), mat="track_side")
    a.add("ruler", ru, surface="SURFACE_NOT_SLIPPERY")


def shelf_top(L, a):
    """What has been forgotten up there. The paper plane at the northern end is an object, see machines.py."""
    y = LEVELS[4][0]
    v, g, c = Mesh(), Mesh(), Mesh()
    # snow globe with a castle in it
    x, z, r = 6190, -2480, 290
    v += lathe([(250, 0), (262, 30), (225, 110), (205, 118), (0, 118)], 14, ["paint_red", "paint_red", "paint_yellow", "snow"], x, z, False).move(0, y, 0)
    v += sphere(x, y + 118, z, 200, 12, 4, "snow", 46, lo=0)
    m = cbox(0, 0, 0, 120, 110, 90, "paint_cream", skip=("bottom",)) + cone(0, 180, 0, 44, 90, 6, "paint_red") + cylinder(0, 100, 0, 36, 82, 6, "paint_cream", bottom=False)
    for sx in (-1, 1):
        m += cylinder(sx * 66, 0, 38, 26, 130, 6, "paint_cream", bottom=False) + cone(sx * 66, 130, 38, 36, 66, 6, "paint_red")
    m += picture(0, 40, 46, 40, 60, "house_dark") + picture(0, 128, 38, 34, 34, art.letter(L, "star", "yellow"))
    for tx, tz, h in ((-130, 20, 90), (125, -30, 110), (110, 90, 70)):
        m += cone(tx, 0, tz, h * 0.4, h, 6, "paint_green") + cone(tx, h * 0.45, tz, h * 0.3, h * 0.75, 6, "snow")
    v += m.rot_y(-60).move(x, y + 150, z)
    rnd = random.Random(4)
    for _ in range(16):
        t, u, q = rnd.uniform(0, TAU), rnd.uniform(0.15, 0.95), rnd.uniform(60, 240)
        v += sphere(x + q * math.sin(t), y + 190 + 270 * u, z + q * math.cos(t), 9, 4, 2, "snow")
    g += sphere(x, y + 118 + 235, z, r, 16, 10, "glass", lo=-54)
    c += cylinder(x, y, z, 262, 118, 10, None, 235) + cylinder(x, y + 118, z, 235, 235, 10, None, 290) + cylinder(x, y + 353, z, 290, 260, 10, None, 90)
    # a picture that leans on the wall, and the web behind it
    f = bevel_box(0, 0, 0, 640, 520, 44, 14, "oak") + picture(0, 260, 25, 540, 420, "draw_house")
    v += f.rot_x(-13).rot_y(-90).move(W - 150, y + 6, 420)
    c += cbox(W - 95, y, 420, 190, 500, 660)
    v += Mesh().face((W - 2, y + 500, 95), (W - 330, y + 500, 95), (W - 330, y, 95), (W - 2, y, 95), mat="cobweb", uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
    # one that fell over long ago
    f = bevel_box(0, 0, 0, 420, 520, 40, 12, "paint_teal") + picture(0, 260, 23, 330, 430, "draw_boat")
    v += f.rot_x(-90).rot_y(-65).move(5960, y + 22, 1010)
    c += cbox(0, -10, -260, 420, 52, 520).rot_y(-65).move(5960, y, 1010)
    # marbles that didn't roll, a domino of another set
    for mx, mz, q, k in ((6420, -950, 62, "blue"), (6330, -860, 48, "green"), (6450, -820, 40, "red")):
        v += sphere(mx, y + q, mz, q, 9, 6, "plastic_" + k)
        c += cylinder(mx, y, mz, q, q * 1.8, 6)
    a.add("shelf_top", v, col=False, max_edge=1400)
    a.add("snow_globe_glass", g, col=False, ao=False, max_edge=1400)
    a.collision("shelf_top_col", c)
    s = toys.shade(x, z, 620, y=y + 2) + toys.shade(W - 170, 420, 420, 760, 0, y + 2, True) + toys.shade(6390, -880, 260, y=y + 2)
    a.add("shelf_top_shadow", s, max_edge=2600)


# -- marble run ---------------------------------------------------------------------------------------------------
def marble_run(L, a):
    path = track.marble_path()
    cx, cz, hw, hh = track.M_CX, track.M_CZ, track.M_HALF, track.M_WALL
    out, col = Mesh(), Mesh()
    frames = []
    for i, p in enumerate(path):
        q0, q1 = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        dx, dz = q1[0] - q0[0], q1[2] - q0[2]
        l = math.hypot(dx, dz)
        frames.append((-dz / l, dx / l))   # to the right
    colors = ["red", "yellow", "blue", "green", "orange", "purple"]
    pt = lambda i, x, y: (path[i][0] + frames[i][0] * x, path[i][1] + y, path[i][2] + frames[i][1] * x)
    # Sides of clear plastic, so that Mario and the marbles can be seen through them; +x is towards the axis, where the camera is: lower there.
    clear, rim = Mesh(), hw + 26
    lo, hi = 48, hh
    dist = [0.0]
    for p, q in zip(path, path[1:]):
        dist.append(dist[-1] + math.dist(p, q))
    for i in range(len(path) - 1):
        c = colors[(i // 10) % 6]
        A, B, solid = i, i + 1, f"plastic_{c}"

        def strip(into, xa, ya, xb, yb, mat, uv=None):
            into.face(pt(A, xa, ya), pt(A, xb, yb), pt(B, xb, yb), pt(B, xa, ya), mat=mat, uv=uv, smooth=True)
        strip(out, -hw, 0, hw, 0, "chute", [(0, -dist[A]), (2 * hw, -dist[A]), (2 * hw, -dist[B]), (0, -dist[B])])
        strip(out, rim, -46, -rim, -46, solid)
        for top, s in ((hi, -1), (lo, 1)):
            def side(into, xa, ya, xb, yb, mat):       # given for the left side, mirrored for the right one
                if s < 0:
                    strip(into, xa, ya, xb, yb, mat)
                else:
                    strip(into, -xb, yb, -xa, ya, mat)
            side(out, -rim, -46, -rim, 6, solid)
            side(clear, -rim, 6, -rim, top - 16, f"clear_{c}")
            side(clear, -hw, top - 16, -hw, 0, f"clear_{c}")
            side(out, -rim - 4, top - 16, -rim - 4, top, solid)
            side(out, -rim - 4, top, -hw + 4, top, solid)
            side(out, -hw + 4, top, -hw + 4, top - 16, solid)
        if i % 10 == 0:  # a collar where two pieces plug together
            t = min(1.0, 34 / math.dist(path[A], path[B]))
            mid = lambda x, y: lerp(pt(A, x, y), pt(B, x, y), t)
            for x0_, x1_, y0_, y1_ in ((-rim - 14, -hw + 7, -60, hi + 12), (hw - 7, rim + 14, -60, lo + 12), (-hw, hw, -60, -44)):
                p = [(x0_, y0_), (x0_, y1_), (x1_, y1_), (x1_, y0_)]
                out.face(*[pt(A, *q) for q in reversed(p)], mat=solid)
                out.face(*[mid(*q) for q in p], mat=solid)
                for (xa, ya), (xb, yb) in zip(p, p[1:] + p[:1]):
                    out.face(pt(A, xa, ya), pt(A, xb, yb), mid(xb, yb), mid(xa, ya), mat=solid)
        # collision: floor, inner sides that push inwards, underside
        col.face(pt(A, -hw, 0), pt(A, hw, 0), pt(B, hw, 0), pt(B, -hw, 0))
        col.face(pt(A, -hw, hh), pt(A, -hw, -40), pt(B, -hw, -40), pt(B, -hw, hh))
        col.face(pt(A, hw, -40), pt(A, hw, hh), pt(B, hw, hh), pt(B, hw, -40))
        col.face(pt(A, hw, -46), pt(A, -hw, -46), pt(B, -hw, -46), pt(B, hw, -46))
        if min(path[A][1], path[B][1]) < 262:       # too low to walk under: closed down to the floor, or he gets wedged in
            foot = lambda i, x: (pt(i, x, 0)[0], 0, pt(i, x, 0)[2])
            for into, q, mat in ((out, rim, solid), (col, rim, None)):
                into.face(foot(B, -q), foot(A, -q), pt(A, -q, -46 if mat else hh), pt(B, -q, -46 if mat else hh), mat=mat)
                into.face(foot(A, q), foot(B, q), pt(B, q, -46 if mat else hh), pt(A, q, -46 if mat else hh), mat=mat)
                last = path[B][1] if path[B][1] > path[A][1] else path[A][1]
                if last >= 262:                     # and the end of it
                    k = B if last == path[B][1] else A
                    f = Mesh().face(foot(k, -q), foot(k, q), pt(k, q, -46), pt(k, -q, -46), mat=mat)
                    to = (path[k][0] - path[A if k == B else B][0], 0, path[k][2] - path[A if k == B else B][2])
                    into += f if dot(polygon_normal(f.faces[0].pts), to) > 0 else f.flip()
    a.add("marble_run_clear", clear, col=False, max_edge=900, ao=False)
    a.add("marble_run", out, col=False, max_edge=900)
    a.collision("marble_run_col", col)
    # tower
    t = cylinder(cx, 0, cz, 260, 60, 14, "paint_white", smooth=False, bottom=False)
    for i in range(11):
        t += cylinder(cx, 60 + i * 310, cz, 34, 310, 8, f"paint_{'red' if i % 2 else 'white'}", smooth=False, bottom=False, top=i == 10)   # thin: the camera is always near it
    t += sphere(cx, 60 + 11 * 310 + 90, cz, 130, 10, 6, "paint_yellow")
    tc = cylinder(cx, 0, cz, 50, 3560, 8, bottom=False)
    for i in range(6, len(path) - 6, 5):   # arms that carry the chute
        x, y, z = path[i]
        ang = math.degrees(math.atan2(x - cx, z - cz))
        t += box(-22, -104, 28, 22, -48, track.M_R + 200, "paint_white", skip=("back",)).rot_y(ang).move(cx, y, cz)
    a.add("marble_tower", t, col=False)
    a.collision("marble_tower_col", tc)
    # tray at the end
    ex, _, ez = path[-1]
    tr = ring(ex - 340, 6, ez, 0.1, 330, 14, "plastic_cream") + lathe([(400, 0), (390, 80), (345, 80), (330, 6)], 14, "plastic_blue", ex - 340, ez, True, 270, 135)
    a.add("marble_tray", tr, col=False)
    a.add("marble_shadow", toys.shade(cx, cz, 2300, 2300, 0, 2) + toys.shade(ex - 340, ez, 950, 950, 0, 2.5), max_edge=2600)
    # the hopper on the shelf, where the marbles come from
    x, y, z = track.M_TOP
    h = lathe([(420, 0), (430, 60), (640, 420), (660, 420), (660, 470), (600, 470), (400, 90)], 12, "plastic_red").move(x - 60, y + 360, z - 620)
    for i in range(4):
        ang = TAU * i / 4 + 0.785
        h += cylinder(x - 60 + 360 * math.sin(ang), y, z - 620 + 360 * math.cos(ang), 38, 420, 6, "paint_white", bottom=False, top=False)
    a.add("hopper", h, col=False)
    hc = Mesh()
    for i in range(4):
        ang = TAU * i / 4 + 0.785
        hc += cylinder(x - 60 + 360 * math.sin(ang), y, z - 620 + 360 * math.cos(ang), 50, 420, 6, bottom=False)
    hc += cylinder(x - 60, y + 380, z - 620, 430, 440, 10, None, 660)
    a.collision("hopper_col", hc)


# -- piano --------------------------------------------------------------------------------------------------------
PIANO = (3700, 4660, 330, 2030)   # x0, x1, z0, z1; ten white keys along z


def piano(L, a):
    """Only the case: the keys are objects (see machines.py). They fill x 3740..4260 between z0 + 90 and z1 - 90, tops at y 340."""
    x0, x1, z0, z1 = PIANO
    out = box(4270, 0, z0, x1, 650, z1, {"side": "paint_red", "top": "paint_red"}, skip=("bottom",))
    out += box(x0, 0, z0, 4270, 390, z0 + 90, "paint_red", skip=("bottom",)) + box(x0, 0, z1 - 90, 4270, 390, z1, "paint_red", skip=("bottom",))
    out += box(x0, 0, z0 + 90, 4270, 220, z1 - 90, "paint_red", skip=("bottom",))
    out += box(4262, 420, z0 + 120, 4272, 600, z1 - 120, "paint_cream", skip=("right",))
    for i in range(8):   # numbers over the white keys, for the songs on the sign
        out += picture(4260, 510, z0 + 185 + i * 190, 150, 150, art.letter(L, str(i + 1), art.CYCLE[i % 6]), yaw=-90)
    a.add("piano", out, col=False)
    c = box(4270, 0, z0, x1, 650, z1, skip=("bottom",)) + box(x0, 0, z0, 4270, 390, z0 + 90, skip=("bottom",)) + box(x0, 0, z1 - 90, 4270, 390, z1, skip=("bottom",))
    c += box(x0, 0, z0 + 90, 4270, 220, z1 - 90, skip=("bottom",))
    a.collision("piano_col", c)
    book = toys.lying_book(350, 150, 520, "blue", "left").rot_y(4).move(4470, 650, 1660)
    a.add("piano_book", book, col=False)
    a.collision("piano_book_col", cbox(4470, 650, 1660, 350, 150, 520, yaw=4))
    s = toys.brick(2, 3, "green", 170).move(3440, 0, 900)
    a.add("piano_step", s, col=False)
    a.collision("piano_step_col", toys.brick_col(2, 3, 170).move(3440, 0, 900))
    a.add("piano_shadow", toys.shade(4150, (z0 + z1) / 2, 1300, 2100, 0, 2, True) + toys.shade(3440, 900, 600, 800, 0, 2.5, True), max_edge=2600)


# -- toy chest ----------------------------------------------------------------------------------------------------
CHEST = (3300, 6300, 4900, 6500, 800)   # x0, x1, z0, z1, rim


def chest(L, a):
    x0, x1, z0, z1, rim = CHEST
    t = 110
    out = Mesh()
    for i in range(6):  # front in coloured boards
        xa, xb = lerp(x0, x1, i / 6), lerp(x0, x1, (i + 1) / 6)
        out += quad((xb, 0, z0), (xa, 0, z0), (xa, rim, z0), (xb, rim, z0), f"paint_{art.CYCLE[i]}")
        out += picture((xa + xb) / 2, 410, z0 - 3, 380, 380, art.letter(L, ("star", "moon", "ball")[i % 3], art.CYCLE[(i + 1) % 6]), yaw=180)
    out += box(x0, 0, z0, x1, rim, z1, "paint_white", skip=("top", "bottom", "back", "left", "right"))
    for sd in (-1, 1):      # the ends in boards too, with a letter on either side of a rope handle
        x, yaw = (x0, -90) if sd < 0 else (x1, 90)
        end = Mesh()
        w = z1 - z0
        for i in range(4):
            c_ = art.CYCLE[(i + (2 if sd < 0 else 4)) % 6]
            end += quad((lerp(-w / 2, w / 2, i / 4), 0, 0), (lerp(-w / 2, w / 2, (i + 1) / 4), 0, 0), (lerp(-w / 2, w / 2, (i + 1) / 4), rim, 0), (lerp(-w / 2, w / 2, i / 4), rim, 0), f"paint_{c_}")
        for k, ch in ((-1, "T"), (1, "Y")):
            end += picture(k * 560, 410, 3, 400, 400, art.letter(L, ch, "red" if k < 0 else "blue"))
        for k in (-1, 1):
            end += lathe([(52, 0), (52, 30), (30, 46), (0, 46)], 10, "brass").rot_x(90).move(k * 170, 540, 0)
        end += tube([(-170, 540, 40), (-150, 420, 92), (-80, 330, 110), (0, 305, 116), (80, 330, 110), (150, 420, 92), (170, 540, 40)], 24, 6, "cloth_cream")
        out += end.rot_y(yaw).move(x, 0, (z0 + z1) / 2)
    out += box(x0 + t, 60, z0 + t, x1 - t, rim, z1 - t, "oak_v", skip=("top", "bottom")).flip()
    out += quad((x0 + t, 60, z1 - t), (x1 - t, 60, z1 - t), (x1 - t, 60, z0 + t), (x0 + t, 60, z0 + t), "oak")
    for q in (box(x0, 0, z0, x1, rim, z0 + t), box(x0, 0, z1 - t, x1, rim, z1), box(x0, 0, z0 + t, x0 + t, rim, z1 - t), box(x1 - t, 0, z0 + t, x1, rim, z1 - t)):
        out += Mesh([q.faces[0]]).paint(mat="shelf")
    out += box(x0, rim - 60, z1, x1, rim, W, "shelf", skip=("front", "back"))    # ledge to the wall: no gap to fall into
    a.add("chest", out, col=False, max_edge=900)
    c = Mesh()
    for bx0, bx1, bz0, bz1 in ((x0, x1, z0, z0 + t), (x0, x1, z1 - t, z1), (x0, x0 + t, z0 + t, z1 - t), (x1 - t, x1, z0 + t, z1 - t)):
        c += box(bx0, 0, bz0, bx1, rim, bz1, skip=("bottom",))
    c += box(x0, 0, z1 - 4, x1, rim, W + 10, skip=("bottom",))
    c += quad((x0 + t, 60, z1 - t), (x1 - t, 60, z1 - t), (x1 - t, 60, z0 + t), (x0 + t, 60, z0 + t))
    # inside: soft toys and blocks, steps to get out again
    i_, ic = Mesh(), Mesh()
    for x, z, s, ch, col_, yaw, y in ((5950, 5250, 340, "ABC", ["red", "blue"], 8, 60), (5960, 5700, 300, "XYZ", ["green", "purple"], -12, 60), (5980, 5250, 270, "QRS", ["yellow", "red"], 30, 400)):
        i_ += toys.block(L, s, ch, col_, skip=("bottom",)).rot_y(yaw).move(x, y, z)
        ic += toys.solid_block(s).rot_y(yaw).move(x, y, z)
    for x, z, r, ca, cb in ((3800, 6100, 230, "red", "yellow"), (4300, 5200, 170, "blue", "green"), (5300, 6150, 200, "orange", "purple"), (3650, 5350, 140, "green", "green")):
        i_ += toys.ball(r, ca, cb, 10, 6).move(x, 60, z)
        ic += cylinder(x, 60, z, r * 0.8, r * 1.7, 8)
    a.add("chest_inside", i_, col=False)
    a.collision("chest_col", c + ic)
    a.add("chest_shadow", toys.shade((x0 + x1) / 2, z0 - 60, x1 - x0 + 700, 900, 0, 2, True), max_edge=2600)


# -- doll's house -------------------------------------------------------------------------------------------------
HOUSE = (-6500, -4700, 4300, 6500)
HOUSE_DOOR = (-4690, 60, 5400)
GUTTER = (-6440, 1868)       # inner edge and height of the rain gutter on the wall's side: the roof's slope ends on it, or he slides against the wall for ever
PIPE = (-6430, 4060)         # drainpipe up to it, a pole


def dolls_house(L, a):
    x0, x1, z0, z1 = HOUSE
    f, h = 60, 1750          # floor, eaves
    cz, w = (z0 + z1) / 2, z1 - z0
    out = box(x0 - 60, 0, z0 - 60, x1 + 420, f, z1 + 60, {"side": "paint_white", "top": "paint_green"}, skip=("bottom",))
    out += box(x0, f, z0, x1, 900, z1, "siding_pink", skip=("top", "bottom")) + box(x0, 960, z0, x1, h, z1, "siding_cream", skip=("top", "bottom"))
    out += box(x0 - 20, 900, z0 - 20, x1 + 20, 960, z1 + 20, "paint_white")
    for x in (x0, x1):
        for z in (z0, z1):
            out += box(x - 45, f, z - 45, x + 45, h, z + 45, "paint_white", skip=("top", "bottom"))
    # roof: ridge along z, gables north and south
    top, o = 2700, 150
    for s in (1, -1):
        e, r = ((x1 + o, h - 90), ((x0 + x1) / 2, top)) if s > 0 else ((x0 - o, h - 90), ((x0 + x1) / 2, top))
        za, zb = (z1 + o, z0 - o) if s > 0 else (z0 - o, z1 + o)
        out.face((e[0], e[1], za), (e[0], e[1], zb), (r[0], r[1], zb), (r[0], r[1], za), mat="house_roof")
        out.face((r[0], r[1] - 70, za), (r[0], r[1] - 70, zb), (e[0], e[1] - 70, zb), (e[0], e[1] - 70, za), mat="paint_white")
        out.face((e[0], e[1] - 70, za), (e[0], e[1] - 70, zb), (e[0], e[1], zb), (e[0], e[1], za), mat="paint_white")
    for z, n in ((z1, 1), (z0, -1)):
        g = Mesh().face((x0, h, z), (x1, h, z), ((x0 + x1) / 2, top - 60, z), mat="siding_cream")
        out += g if n > 0 else g.flip()
        for s in (1, -1):  # white edge of the roof
            ex, ez = (x1 + o) if s > 0 else (x0 - o), z + n * o
            mx = (x0 + x1) / 2
            q = quad((ex, h - 160, ez), (ex, h - 90, ez), (mx, top, ez), (mx, top - 70, ez), "paint_white")
            nn = polygon_normal(q.faces[0].pts)
            out += q if nn[2] * n > 0 else q.flip()
    out += box(-6050, 2150, 5850, -5750, 2950, 6150, "paint_red", skip=("bottom",)) + box(-6090, 2950, 5810, -5710, 3010, 6190, "paint_white")
    # front: door in the middle, windows, balcony
    dz = HOUSE_DOOR[2]
    out += box(x1, f, dz - 150, x1 + 30, f + 330, dz + 150, "paint_white", skip=("left", "bottom"))
    out += box(x1 + 20, f, dz - 95, x1 + 34, f + 262, dz + 95, "house_dark", skip=("left", "bottom"))
    # only a narrow hood: when Mario comes out, the camera looks down at him from just above it
    out += box(x1, f + 330, dz - 210, x1 + 80, f + 370, dz + 210, "paint_blue", skip=("left",))
    for z in (dz - 170, dz + 170):
        out += box(x1, f, z - 18, x1 + 40, f + 330, z + 18, "paint_white", skip=("top", "bottom"))
    out += box(x1, 900, dz - 430, x1 + 330, 960, dz + 430, "paint_white", skip=("left",))
    rail = Mesh()
    for z in range(-430, 431, 86):
        rail += box(x1 + 300, 960, dz + z - 10, x1 + 320, 1110, dz + z + 10, "paint_white", skip=("top", "bottom"))
    rail += box(x1 + 290, 1110, dz - 440, x1 + 330, 1140, dz + 440, "paint_white")
    for z in (dz - 430, dz + 410):
        rail += box(x1, 1110, z, x1 + 330, 1140, z + 20, "paint_white", skip=("left",))
    out += rail
    def win(y, z, ww, hh, box_=True):
        m = picture(x1 + 6, y, z, ww, hh, "house_window", yaw=90)
        for s in (-1, 1):
            m += box(x1, y - hh / 2, z + s * (ww / 2 + 65) - 60, x1 + 22, y + hh / 2, z + s * (ww / 2 + 65) + 60, "paint_blue", skip=("left",))
        if box_:
            m += box(x1, y - hh / 2 - 80, z - ww / 2 - 20, x1 + 110, y - hh / 2, z + ww / 2 + 20, "paint_red", skip=("left",))
            for k in range(4):
                m += sphere(x1 + 60, y - hh / 2 + 15, z - ww / 2 + 40 + k * (ww - 80) / 3, 40, 5, 2, f"paint_{('yellow', 'pink')[k % 2]}")
        return m
    for z in (4700, 6100):
        out += win(520, z, 330, 400) + win(1360, z, 330, 400)
    out += picture(x1 + 6, 1250, dz, 230, 420, "house_window", yaw=90) + box(x1, 1470, dz - 160, x1 + 26, 1510, dz + 160, "paint_white", skip=("left",))
    for z, n in ((z0 - 6, 180), (z1 + 6, 0)):
        out += picture((x0 + x1) / 2, 2150, z, 330, 330, "house_window", yaw=n)
        for x in (x0 + 480, x1 - 480):
            out += picture(x, 520, z, 330, 400, "house_window", yaw=n) + picture(x, 1360, z, 330, 400, "house_window", yaw=n)
    gx, gy = GUTTER
    out += box(-W, gy - 90, z0 - o, gx, gy, W, "paint_white", skip=("left", "back")) + box(-W, gy, z0 - o, gx - 6, gy + 2, W, "paint_teal", skip=("left", "back", "bottom"))
    px, pz = PIPE
    out += cylinder(px, 0, pz, 34, gy + 40, 10, "paint_teal", bottom=False) + cylinder(px, gy + 30, pz, 48, 24, 10, "paint_white")
    for y in (330, 900, 1470):
        out += cylinder(px, y, pz, 46, 40, 10, "paint_white")
    out += box(px - 30, gy - 80, pz, px + 30, gy - 20, z0 - o + 10, "paint_teal", skip=("front", "back"))
    a.add("dolls_house", out, col=False, max_edge=1300)
    c = box(x0 - 60, 0, z0 - 60, x1 + 420, f, z1 + 60, skip=("bottom",)) + box(-W - 10, 0, z0, x1, h, W + 10, skip=("bottom",))
    c += box(-W - 10, h - 100, z0 - o, gx, gy, W + 10, skip=("bottom",))      # the roof below ends here: of two floors the game takes the one with the higher corner
    c += prism([(gx, h - 160), (gx, gy), ((x0 + x1) / 2, top), (x1 + o, h - 90), (x1 + o, h - 160)], 0, w + 2 * o).warp(lambda q: (q[0], q[2], q[1] + z0 - o)).flip()
    c += box(x1, 900, dz - 430, x1 + 330, 960, dz + 430, skip=("left",)) + box(x1, f + 330, dz - 210, x1 + 80, f + 370, dz + 210, skip=("left",))
    c += box(-6050, 2150, 5850, -5750, 3010, 6150, skip=("bottom",))
    # doorstep, with a slope to walk on
    out = Mesh()
    for i in (1, 2):
        out += box(x1 + 420, 0, dz - 230, x1 + 420 + 70 * i, 60 - 20 * i, dz + 230, "paint_white", skip=("bottom", "left"))
    a.add("doorstep", out, col=False)
    c += ramp(x1 + 420 + 210, 0, dz, 460, 210, f, yaw=-90)
    a.collision("dolls_house_col", c)
    # picket fence and a path of buttons
    for i, z in enumerate((5400, 5400, 5400)):
        a.add(f"button_{i}", toys.button(150 - i * 14, 12, ("red", "yellow", "blue")[i]).move(x1 + 800 + i * 330, 0, z + (60, -70, 30)[i]))
    a.add("house_shadow", toys.shade(x1 + 380, cz, 700, w + 500, 0, 2, True) + toys.shade((x0 + x1) / 2, z0 - 60, 2400, 700, 0, 2, True), max_edge=2600)


# -- castle -------------------------------------------------------------------------------------------------------
FRONT = (1375, 250)      # south wall of the castle, only half as thick as a block: middle (from the castle's axis) and thickness


def gate_mesh(L):
    """The gate of the block castle, origin in the middle of its threshold. An object, because it turns to glass when it hides Mario."""
    g = arch(1000, 620, 230, 480, 460, {"side": "paint_blue", "inner": "paint_yellow", "top": "paint_blue"}, n=8)
    g += prism([(-560, 620), (560, 620), (0, 980)], -150, 150, {"side": "paint_red", "top": "paint_red", "bottom": "paint_red"}).warp(lambda p: (p[0], p[2], p[1])).flip()
    star = picture(0, 750, 153, 190, 190, art.letter(L, "star", "yellow"))
    return g + star + star.rot_y(180)


def front_mesh(L, side):
    """The blocks O (side -1) and Y (side 1) beside the gate, with their battlements. Objects for the same reason. Origin: middle of the block on the rug."""
    sides, color, bricks = ((["O", "moon", "E", "star"], ["blue", "red", "blue", "green"], ("yellow", "blue")),
                            (["Y", "moon", "F", "star"], ["green", "red", "purple", "green"], ("green", "red")))[side > 0]
    out = toys.block(L, 500, sides, color, top="shelf", skip=("bottom",), bevel=26).scale(1, 1, FRONT[1] / 500)
    for x, c in zip((200 * side, -130 * side), bricks):
        out += toys.brick(1, 1, c, 140).scale(0.85, 1, 0.5).move(x, 490, 60)
    return out


def castle(L, a):
    """Alphabet blocks of 500. Count your way up: 1 to 9 are painted on the blocks of the route."""
    cx, cz = CASTLE
    y0, U = 14, 500
    rng = random.Random(3)
    vis, col = Mesh(), Mesh()
    letters = iter("ABCDEFGHJKLNPQRUVWXZABCDEFGHJKLNPQRUVWXZABCDEFGHJKLNPQRUVWXZ")
    pics = ("star", "moon", "ball")

    def put(x, z, y, size=U, sides=None, color=None, skip=(), yaw=0, h=None, solid=True):
        nonlocal vis, col
        if sides is None:
            sides = [next(letters), rng.choice(pics), next(letters), rng.choice(pics)]
        if color is None:
            k = rng.randrange(6)
            color = [art.CYCLE[(k + i) % 6] for i in range(5)]
        vis += toys.block(L, size, sides, color, skip=skip, h=h, bevel=26).rot_y(yaw).move(cx + x, y0 + y, cz + z)
        if solid:
            col += toys.solid_block(size, (h or size) + (y0 if y == 0 else 0)).rot_y(yaw).move(cx + x, y0 + y - (y0 if y == 0 else 0), cz + z)

    E = 1250
    line = [-1250, -750, -250, 250, 750, 1250]
    base = ("bottom",)
    # south front: T O (gate) Y S
    put(-1250, E, 0, sides=["T", "star", "A", "ball", "star"], color=["red", "blue", "red", "green", "yellow"], skip=base + ("back",))
    put(1250, E, 0, sides=["S", "ball", "B", "star", "star"], color=["yellow", "purple", "blue", "green", "red"], skip=base + ("back",))
    # O and Y between them are objects, see front_mesh()
    front = Mesh()
    for s in (-1, 1):
        front += box(cx + s * 750 - 250, 0, cz + FRONT[0] - 125, cx + s * 750 + 250, y0 + U, cz + FRONT[0] + 125)
    # west and east walls; one block is missing in the west: the first jump
    for x, s in ((-E, 1), (E, -1)):
        for z in (750, 250, -250, -750):
            if x < 0 and z == 250:
                continue
            put(x, z, 0, skip=base + ("front", "back") if not (x < 0 and z in (750, -250)) else base)
    # north wall, two blocks high
    for x in line:
        put(x, -E, 0, skip=base + ("left", "right"))
        put(x, -E, U, skip=base + tuple(s for s, k in (("left", x > -E), ("right", x < E)) if k))
    # route
    put(-874, 760, 0, size=250, sides=["1", "1", "1", "1", "1"], color=["red"] * 5, skip=base)
    vis += picture_top(L, "2", "blue", cx - E, y0 + U + 2, cz + 750) + picture_top(L, "3", "green", cx - E, y0 + U + 2, cz - 250)
    put(-E, -874, U, size=250, sides=["4", "4", "4", "4", "4"], color=["purple"] * 5, skip=base)
    vis += picture_top(L, "5", "orange", cx - E, y0 + 2 * U + 2, cz - E)
    for i, (bx, bz) in enumerate(((125, -1000), (375, -1000), (125, -1250), (375, -1250))):
        put(bx, bz, 2 * U, size=250, sides=["6"] * 5, color=[("red", "yellow", "blue", "green")[i]] * 5, skip=base)
    # keep: 1000 wide, three blocks high, then a smaller tower
    face = {(-250, 0): "SM", (250, 0): "64"}
    kz = 0
    for lv in range(3):
        for x in (-250, 250):
            for z in (-250, 250):
                sk = ["bottom", "right" if x < 0 else "left", "back" if z > 0 else "front"]
                sd = None
                if z > 0 and lv >= 1:
                    ch = {(1, -250): "6", (1, 250): "4", (2, -250): "S", (2, 250): "M"}[(lv, x)]
                    sd = [ch, rng.choice(pics), "A", rng.choice(pics), "ball"]
                put(x, z + kz, lv * U, sides=sd, color=None if sd is None else [("red", "blue", "green", "yellow")[(lv - 1) * 2 + (x > 0)], "purple", "red", "orange", "blue"], skip=tuple(sk))
    vis += picture_top(L, "7", "blue", cx + 320, y0 + 3 * U + 2, cz - 345, 290)
    put(365, -60, 3 * U, size=250, sides=["8", "8", "8", "8", "8"], color=["green"] * 5, skip=base)
    # upper tower on the north-west part of the keep
    put(-170, -130, 3 * U, size=600, h=450, sides=["9", "9", "star", "moon", "9"], color=["purple", "red", "yellow", "blue", "purple"], skip=base)
    py = y0 + 3 * U + 450
    pil = Mesh()
    for sx in (-1, 1):
        for sz in (-1, 1):
            pil += cylinder(cx - 170 + sx * 240, py, cz - 130 + sz * 240, 42, 420, 8, "paint_white", smooth=False, bottom=False, top=False)
    pil += cbox(cx - 170, py + 420, cz - 130, 660, 60, 660, "paint_yellow")
    roof = Mesh()
    r, ry = 370, py + 480
    q = [(-r, r), (r, r), (r, -r), (-r, -r)]
    for i in range(4):
        (xa, za), (xb, zb) = q[i], q[(i + 1) % 4]
        roof.face((cx - 170 + xa, ry, cz - 130 + za), (cx - 170 + xb, ry, cz - 130 + zb), (cx - 170, ry + 470, cz - 130), mat="paint_red")
    roof.face(*[(cx - 170 + x, ry, cz - 130 + z) for x, z in reversed(q)], mat="paint_red")
    fx, fz, fy = cx - 170, cz - 130, ry + 430
    roof += cylinder(fx, fy, fz, 16, 420, 6, "paint_white", bottom=False)
    flag = Mesh().face((fx + 14, fy + 220, fz), (fx + 330, fy + 310, fz + 30), (fx + 14, fy + 410, fz), mat="cloth_yellow")
    roof += flag.two_sided()
    # gate and corner turrets
    g = Mesh()      # the gate itself is an object, see gate_mesh() and bhvTbtGate
    for s in (-1, 1):
        front += box(cx + s * 370 - 130, 0, cz + FRONT[0] - 115, cx + s * 370 + 130, y0 + 620, cz + FRONT[0] + 115)
    front += box(cx - 250, y0 + 460, cz + FRONT[0] - 115, cx + 250, y0 + 620, cz + FRONT[0] + 115)
    gp = prism([(-560, 620), (560, 620), (0, 980)], -150, 150).warp(lambda p: (p[0], p[2], p[1])).flip()
    front += gp.move(cx, y0, cz + FRONT[0])
    a.collision("castle_front_col", front, "SURFACE_NO_CAM_COLLISION")     # the camera looks through it, so it needn't dodge it
    for x, z, y, c1, c2 in ((-E, E, U, "white", "red"), (E, E, U, "white", "blue"), (E, -E, 2 * U, "cream", "red")):
        g += cylinder(cx + x, y0 + y, cz + z, 210, 420, 12, f"paint_{c1}", smooth=False, bottom=False, top=False)
        g += lathe([(212, y0 + y + 300), (222, y0 + y + 310), (222, y0 + y + 360), (212, y0 + y + 370)], 12, "paint_yellow", cx + x, cz + z, False)
        g += cone(cx + x, y0 + y + 420, cz + z, 300, 480, 12, f"paint_{c2}", smooth=False)
        g += sphere(cx + x, y0 + y + 910, cz + z, 48, 6, 4, "paint_yellow")
        col += cylinder(cx + x, y0 + y, cz + z, 215, 420, 8) + cylinder(cx + x, y0 + y + 420, cz + z, 290, 480, 8, None, 20)
    # what shows in the slits between the blocks
    core = cbox(cx, y0, cz, 940, 3 * U - 40, 940, "oak_dark", skip=("bottom",))
    for sx in (-1, 1):
        if sx > 0:
            core += box(cx + E - 215, y0, cz - 1460, cx + E + 215, y0 + U - 35, cz + 1460, "oak_dark", skip=("bottom",))
        core += box(cx + sx * 1250 - 210, y0, cz + E - 215, cx + sx * 1250 + 210, y0 + U - 35, cz + E + 215, "oak_dark", skip=("bottom",))
    core += box(cx - 1460, y0, cz - E - 215, cx + 1460, y0 + 2 * U - 35, cz - E + 215, "oak_dark", skip=("bottom",))
    core += box(cx - E - 215, y0, cz + 515, cx - E + 215, y0 + U - 35, cz + 1460, "oak_dark", skip=("bottom",)) + box(cx - E - 215, y0, cz - 1460, cx - E + 215, y0 + U - 35, cz - 15, "oak_dark", skip=("bottom",))
    a.add("castle_core", core, col=False, max_edge=2600)
    # battlements along the outside: little building bricks, sunk into the blocks a bit
    bt, btc, bts = Mesh(), Mesh(), Mesh()
    spots = [(-E - 185, z, U, 90) for z in (930, 570, -70, -430)] + [(E + 185, z, U, 90) for z in (930, 570, 210, -150, -510, -870)]
    spots += [(x, -E - 185, 2 * U, 0) for x in (-1050, -700, -350, 0, 600, 850)]
    for i, (x, z, y, yaw) in enumerate(spots):
        bt += toys.brick(1, 1, ("red", "yellow", "blue", "green")[i % 4], 140).scale(0.85, 1, 0.5).rot_y(yaw).move(cx + x, y0 + y - 10, cz + z)
        btc += cbox(cx + x, y0 + y, cz + z, 170, 130, 100, yaw=yaw)
        inward = (100 if x < -E else -100 if x > E else 0, 95 if z < -E else -95 if z > E else 0)
        bts += toys.shade(cx + x + inward[0] * 0.25, cz + z + inward[1] * 0.25, 260, 190, yaw, y0 + y + 1.5, True)
    a.add("castle", vis, col=False)
    a.add("castle_tower", pil + roof + g, col=False)
    a.add("battlements", bt, col=False)
    a.add("battlements_shadow", bts, col=False, max_edge=2600)
    a.collision("battlements_col", btc)
    c2 = Mesh()
    for sx in (-1, 1):
        for sz in (-1, 1):
            c2 += cbox(cx - 170 + sx * 240, py, cz - 130 + sz * 240, 80, 420, 80)
    c2 += cbox(cx - 170, py + 420, cz - 130, 660, 60, 660)
    c2 += Mesh([f.copy() for f in roof.faces[:4]])
    # the cannon's box in the yard: a block with a hole. The game keeps the cannon 340 below its hatch, so it stands on the floor inside.
    px, pz, o, i_ = cx + CANNON[0], cz + CANNON[1], 170, 118
    pit = Mesh()
    for q0, q1, r0, r1 in ((-o, o, i_, o), (-o, o, -o, -i_), (-o, -i_, -i_, i_), (i_, o, -i_, i_)):
        pit += box(px + q0, 0, pz + r0, px + q1, CANNON_TOP, pz + r1, {"side": "house_dark", "top": "shelf"}, skip=("bottom",))
    pit += quad((px - i_, 15, pz + i_), (px + i_, 15, pz + i_), (px + i_, 15, pz - i_), (px - i_, 15, pz - i_), "house_dark")
    a.add("cannon_box", pit)
    sides = Mesh()
    for k, (kind, color) in enumerate((("ball", "red"), ("star", "blue"), ("ball", "green"), ("star", "yellow"))):
        sides += picture(0, (CANNON_TOP + 14) / 2, o + 3, 2 * o, CANNON_TOP - 14, art.letter(L, kind, color)).rot_y(90 * k).move(px, 0, pz)
    a.add("cannon_box_sides", sides + toys.brick(1, 1, "yellow", CANNON_TOP / 2).move(px, y0, pz - o - 102) + Mesh(), col=False)
    col += cbox(px, 0, pz - o - 102, 200, y0 + CANNON_TOP / 2, 200)
    a.collision("castle_col", col + c2)
    # inside the walls the camera stays close, or it hangs over the gate and looks at roofs
    cam = Mesh()
    for q0, q1, r0, r1 in ((-1000, 1000, 500, 1250), (-1000, -500, -1000, 500), (500, 1000, -1000, 500), (-500, 500, -1000, -500)):
        cam += quad((cx + q0, y0 + 1, cz + r1), (cx + q1, y0 + 1, cz + r1), (cx + q1, y0 + 1, cz + r0), (cx + q0, y0 + 1, cz + r0), "yard_camera")
    a.collision("yard_camera", cam, "SURFACE_CLOSE_CAMERA")
    # guards
    s = toys.soldier("red").move(cx - 420, y0, cz + E + 560) + toys.soldier("red").move(cx + 420, y0, cz + E + 560)
    a.add("soldiers", s, col=False)
    a.collision("soldiers_col", cylinder(cx - 420, 0, cz + E + 560, 80, 430, 6) + cylinder(cx + 420, 0, cz + E + 560, 80, 430, 6))
    a.add("soldier_shadow", toys.shade(cx - 420, cz + E + 560, 330, y=y0 + 2) + toys.shade(cx + 420, cz + E + 560, 330, y=y0 + 2), max_edge=2600)


CANNON, CANNON_TOP = (750, 740), 354      # from the castle's axis; height of the hatch


def picture_top(L, ch, color, x, y, z, size=380):
    """A digit painted on top of a block, readable coming from the south."""
    s = size / 2
    return Mesh().face((-s, 0, s), (s, 0, s), (s, 0, -s), (-s, 0, -s), mat=art.letter(L, ch, color), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]).move(x, y, z)


# -- above --------------------------------------------------------------------------------------------------------
MOBILE = (-4750, 3900, 3500)    # middle of the mobile; the jack-in-the-box stands to the south-east of it
JACK = (-3880, 0, 4250)
LANTERN = (0, 4700, -300)


def above(L, a):
    x, y, z = LANTERN
    out = lathe([(120, -560), (420, -430), (600, -160), (640, 60), (560, 330), (330, 520), (150, 560)], 14, "lantern", x, z).move(0, y, 0)
    a.add("lantern", out, col=False, ao=False, max_edge=3000)
    cap = cylinder(x, y + 555, z, 170, 40, 12, "paint_red", smooth=False) + cylinder(x, y + 595, z, 14, H - y - 595, 6, "black", bottom=False, top=False)
    cap += cylinder(x, y - 600, z, 140, 40, 12, "paint_red", smooth=False) + cone(x, y - 860, z, 60, 260, 8, "cloth_red", smooth=False).scale(1, 1, 1)
    a.add("lantern_cap", cap, col=False, ao=False)
    c = cylinder(x, y - 560, z, 330, 560, 8, None, 600) + cylinder(x, y, z, 600, 595, 8, None, 260)
    a.collision("lantern_col", c)


# -- small things on the floor ------------------------------------------------------------------------------------
def clutter(L, a):
    v, c, s = Mesh(), Mesh(), Mesh()

    def add(mesh, col_, x, z, yaw=0, y=0, sh=None, square=False):
        nonlocal v, c, s
        v += mesh.rot_y(yaw).move(x, y, z)
        if col_ is not None:
            c += col_.rot_y(yaw).move(x, y, z)
        if sh:
            s += toys.shade(x, z, sh[0], sh[-1], yaw, 2.2, square)

    # crayons that rolled about: low steps, lying
    def lying(r, l, color, x, z, yaw, y=0):
        m = toys.crayon(r, l, color).rot_x(90).move(0, r, -l / 2)
        k = cbox(0, 0, -l * 0.07, r * 1.7, r * 1.85, l * 0.86)
        add(m, k, x, z, yaw, y, (r * 4.2, l * 1.15), True)
    lying(95, 1300, "red", 700, 4350, 68)
    lying(95, 1200, "blue", 4050, -1150, 12)
    lying(95, 1300, "green", -1040, -3230, 14)      # beside the tent, not through it
    lying(95, 1100, "orange", 2250, 3000, 150)
    lying(95, 1250, "purple", -6100, 3300, 60)
    # a cup of pencils by the shelf: the tall ones are poles
    cup = lathe([(300, 0), (330, 360), (290, 360), (270, 60)], 14, ["paint_teal", "paint_white", "paint_teal"]) + disc(0, 340, 0, 288, 14, "cloth_cream")
    cc = cylinder(0, 0, 0, 325, 345, 10)
    add(cup, cc, *PENCILS[0], 0, 0, (1000,))
    for (dx, dz), col_, h in (((0, 0), "yellow", PENCILS[1]), ((150, 90), "red", 760), ((-140, 110), "blue", 690), ((30, -170), "green", 720)):
        add(toys.crayon(58 if h > 1000 else 50, h, col_, 6), None, PENCILS[0][0] + dx, PENCILS[0][1] + dz)
    # building bricks
    for (nx, nz, col_, x, z, y, yaw) in ((4, 2, "red", 4200, -2150, 0, 25), (3, 2, "yellow", 4240, -2150, 170, 25), (2, 2, "blue", 4300, -2120, 340, 25),
                                         (4, 2, "green", -900, 4280, 0, -15), (2, 2, "yellow", -780, 4270, 170, -15),
                                         (2, 4, "blue", 700, -3560, 0, 40), (2, 2, "white", 1950, -3650, 0, 12),
                                         (4, 3, "orange", 5750, 4745, 0, 0), (2, 2, "purple", 5990, 4660, 170, 0),
                                         (2, 2, "yellow", -4259, 4591, 0, 42), (2, 2, "green", -4259, 4591, 170, 42), (2, 2, "red", -3978, 4903, 0, 42)):   # up to Jack's box
        add(toys.brick(nx, nz, col_), toys.brick_col(nx, nz), x, z, yaw, y, None if y else (nx * 270, nz * 270), True)
    # balls
    add(toys.ball(430, "red", "yellow", 14, 8), cylinder(0, 0, 0, 330, 330, 10, r2=420) + cylinder(0, 330, 0, 420, 430, 10, r2=200), 3700, -2690, 30, 0, (1150,))   # leaves the way behind the drawers open
    add(toys.ball(230, "blue", "blue"), cylinder(0, 0, 0, 190, 430, 8), 2300, 6150, 0, 0, (620,))
    # stacking rings: an object, glass while they hide Mario
    c += toys.stacking_rings_col().move(RINGS[0], 0, RINGS[1])
    s += toys.shade(*RINGS, 1550, 1550, 0, 2.2)
    # book standing like a tent
    t = toys.book_tent(900, 620, "blue")
    add(t, t, *TENT, 20, 0, (1250, 1250), True)
    # loose alphabet blocks
    for x, z, sz, sd, co, yaw, y in ((-5000, 3750, 420, ["P", "star", "L", "moon", "ball"], ["purple", "red", "green", "blue"], 24, 0),
                                     (2900, -4300 + 60, 380, ["Z", "ball", "Q", "star", "moon"], ["orange", "blue", "red", "green"], -18, 0),
                                     (4250, 2650, 420, ["C", "moon", "D", "ball", "star"], ["blue", "yellow", "red", "purple"], 14, 0),
                                     (3900, 2950, 300, ["K", "star", "W", "ball", "moon"], ["green", "red", "blue", "purple"], -20, 0),
                                     (-200, 6150, 420, ["B", "ball", "D", "star", "moon"], ["blue", "red", "yellow", "green"], 12, 0),
                                     (250, 6230, 340, ["G", "moon", "H", "ball", "star"], ["green", "purple", "red", "blue"], -22, 0),
                                     (20, 6190, 300, ["R", "star", "N", "ball", "moon"], ["red", "yellow", "blue", "purple"], 31, 420)):
        add(toys.block(L, sz, sd, co, skip=("bottom",)), toys.solid_block(sz), x, z, yaw, y, None if y else (sz * 1.5,), True)
    a.add("clutter", v, col=False)
    a.collision("clutter_col", c)
    a.add("clutter_shadow", s, max_edge=2600)
    # pictures on the walls
    p = Mesh()
    for x, y, z, yaw, k, w, tilt in ((W - 8, 4600, 4200, 270, "house", 1150, 3), (900, 3300, W - 8, 180, "boat", 1050, -4), (2300, 3650, W - 8, 180, "castle", 1150, 3), (-W + 8, 3650, 3400, 90, "boat", 1000, 4), (-W + 8, 3300, 5000, 90, "castle", 900, -3)):
        q = Mesh().face((-w / 2, -w / 2, 0), (w / 2, -w / 2, 0), (w / 2, w / 2, 0), (-w / 2, w / 2, 0), mat="draw_" + k, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        q += sphere(0, w / 2 - 50, 0, 34, 6, 4, "paint_red")
        p += q.rot_z(tilt).rot_y(yaw).move(x, y, z)
    a.add("pictures", p, col=False, max_edge=1400, ao=False)


PENCILS = ((4450, -500), 1900)      # cup, height of the tall pencil: a pole up to the second board
RINGS = (1050, -3250)
TENT = (-1900, -3450)
BASKET = (2500, 940, 1250)          # beside the spinning top, not above it: Mario would hit his head
TOP = (2200, 0, 2200)
BALLOON_2 = (1050, 2450, -3250)     # tied to the stacking rings: what the cannon is for


def balloon(L, a):
    """A balloon holds up a basket, where the spinning top can throw Mario."""
    x, y, z = BASKET
    out = sphere(x, y + 1250, z, 310, 12, 8, "plastic_red", 380) + cone(x, y + 780, z, 50, 60, 6, "plastic_red")
    for sx in (-1, 1):
        for sz in (-1, 1):
            out += tube([(x + sx * 170, y, z + sz * 170), (x, y + 790, z)], 7, 3, "cloth_cream", caps=False)
    b = box(x - 200, y - 150, z - 200, x + 200, y, z + 200, {"side": "shelf", "top": "shelf", "bottom": "under"})
    out += b
    a.add("balloon", out, col=False)
    a.collision("basket_col", box(x - 200, y - 150, z - 200, x + 200, y, z + 200))
    a.collision("balloon_col", cylinder(x, y + 830, z, 200, 420, 8, None, 340) + cylinder(x, y + 1250, z, 340, 420, 8, None, 60))
    # a second one, on the knob of the stacking rings
    x, y, z = BALLOON_2
    out = sphere(x, y, z, 300, 12, 8, "plastic_yellow", 370) + cone(x, y - 450, z, 48, 60, 6, "plastic_yellow")
    out += tube([(x, y - 440, z), (x - 60, y - 800, z + 40), (x + 30, y - 1100, z - 20), (x, 1040, z)], 8, 3, "cloth_cream", caps=False)
    a.add("balloon_2", out, col=False)
    a.collision("balloon_2_col", cylinder(x, y - 390, z, 190, 390, 8, None, 320) + cylinder(x, y, z, 320, 390, 8, None, 50))


def build(L):
    a = L.area(1)
    for part in (shell, window, doorway, rug, railway, bed, night_table, bench, aquarium, dresser, bookshelf, shelf_top, marble_run, piano, chest, dolls_house, castle, above, clutter, balloon):
        part(L, a)
    # lamps
    a.light(0, 4300, -300, (1.0, 0.80, 0.50), 12500, 0.95)
    a.light(-5950, 2150, -4250, (1.0, 0.72, 0.36), 4800, 0.95)
    a.light(-3900, 800, 5300, (1.0, 0.76, 0.45), 2300, 0.75, False)   # out of the windows of the doll's house
    a.light(-2100, 1700, 6350, (1.0, 0.82, 0.5), 3800, 0.85)
    a.light(-500, 520, 560, (1.0, 0.72, 0.42), 1500, 0.9, False)      # the yard: here the way up begins with the red 1
    a.camera("CAMERA_MODE_FREE_ROAM", focus=(0, 0, -300), far=20000)
    a.sky("sky")
    return a
