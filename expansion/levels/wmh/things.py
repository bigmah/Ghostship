# Second half of build.py (runs in its namespace): what stands on the land of area 1.
import numpy as np  # noqa: E402
from mathutils import Vector as Vec  # noqa: E402
from mathutils.bvhtree import BVHTree as Tree  # noqa: E402

_pts, _tris = [], []
for f in floors.faces:
    _tris.append((len(_pts), len(_pts) + 1, len(_pts) + 2))
    _pts += f.pts
_ground = Tree.FromPolygons(_pts, _tris)


def G(x, z):
    """Height of the land's own triangles."""
    hit = _ground.ray_cast(Vec((x, 6000, z)), Vec((0, -1, 0)))
    return hit[0].y if hit[0] is not None else 0


def at(mesh, x, z, yaw=0, dy=0, y=None):
    return mesh.rot_y(yaw).move(x, (G(x, z) if y is None else y) + dy, z)


shade = Shadows(P.SUN)
glows = []


def total(*parts):
    """Adds up props that come as (solid, picture, collision)."""
    return tuple(sum((p[i] for p in parts), Mesh()) for i in range(3))


def lamp(x, z, yaw=0, h=330, y=None, power=1.0, radius=900):
    y = G(x, z) if y is None else y
    p = H.lamp_pos(x, y, z, h, yaw)
    a.light(*p, (1.0, .62, .25), radius, .75 * power)
    glows.append(p)
    put(H.lantern(x, y, z, h, yaw))


solid, look, unseen = Mesh(), Mesh(), Mesh()   # with collision, without, collision only
bulky = Mesh()  # collision of things big enough to hide Mario: lookout.c looks round them (surface 77), everything else in "unseen" is thin or low


def put(result, x=0, y=0, z=0, yaw=0, name=None, big=False, **kw):
    """Adds (solid, decoration[, invisible collision]) at a place. big: the camera has to look round it."""
    parts = result if isinstance(result, tuple) else (result,)
    parts = [p.rot_y(yaw).move(x, y, z) for p in parts]
    if len(parts) > 3:  # collision that keeps the kinds of its surfaces
        a.add(name + "_hard", parts[3], vis=False)
    if name:
        if parts[0].faces:
            a.add(name, parts[0], **kw)
        if len(parts) > 1 and parts[1].faces:
            a.add(name + "_deco", parts[1], col=False, **kw)
        if len(parts) > 2 and parts[2].faces:
            a.collision(name + "_col", parts[2], "SURFACE_NO_CAM_COLLISION_77" if big else "SURFACE_NO_CAM_COLLISION")
    else:
        global solid, look, unseen, bulky
        solid += parts[0]
        if len(parts) > 1:
            look += parts[1]
        if len(parts) > 2:
            if big:
                bulky += parts[2]
            else:
                unseen += parts[2]
    return parts


# == the windmill
mx0, mz0 = P.MILL
tower = put(H.windmill(), mx0, P.TOP, mz0, name="windmill")
shade.hull(lathe([(700, 0), (500, 1120), (440, 1480)], 12).move(mx0, P.TOP, mz0))
shade.hull(lathe([(850, 1115), (850, 1180)], 12).move(mx0, P.TOP, mz0))
shade.hull(lathe([(560, 1486), (548, 1640), (400, 1900), (262, 1978), (276, 2030)], 12).move(mx0, P.TOP, mz0))
put(total(H.barrel(0, 0, 0), H.barrel(150, 0, -30), H.barrel(70, 0, 150, lying=35)), mx0 + 620, P.TOP, mz0 + 520)
put(total(*(H.sack(x, 0, z, 1.25, x) for x, z in ((0, 0), (130, 40), (40, 130)))), mx0 - 640, P.TOP, mz0 + 520)
put(H.cart(0, 0, 0, load="hay"), mx0 - 1000, P.TOP, mz0 - 420, yaw=60, big=True)
lamp(mx0 - 330, mz0 + 800, 0, y=P.TOP); lamp(mx0 + 330, mz0 + 800, 180, y=P.TOP)

# == the covered bridge and the other bridges
bx, bz0, bz1, by, bw = P.BRIDGE
put(H.covered_bridge(bx, bz0, bz1, by, bw), name="covered_bridge")
shade.hull(box(bx - 400, by - 60, bz0 - 60, bx + 400, by + 430, bz1 + 60)).hull(prism([(bx - 1, bz0 - 60), (bx - 1, bz1 + 60), (bx + 1, bz1 + 60), (bx + 1, bz0 - 60)], by + 400, by + 640))
for z in (lerp(bz0, bz1, .28), lerp(bz0, bz1, .72)):
    a.light(bx, by + 290, z, (1.0, .62, .25), 700, .9)
    glows.append((bx, by + 328, z))
px0, px1, pz, py = P.PLANK_BRIDGE
put(H.plank_bridge(px0, px1, pz, py), name="plank_bridge")
shade.hull(box(px0, py - 40, pz - 150, px1, py + 40, pz + 150))
wx, wz0, wz1, wy = P.WEST_BRIDGE
put(H.stone_bridge(wx, wz0, wz1, wy), name="stone_bridge")
shade.hull(box(wx - 165, 0, wz0, wx + 165, wy + 60, wz1))

# == the watermill, its deck, the flume and the hanging bridge
x0, z0, x1, z1 = P.WATERMILL
put(H.watermill(x0, z0, x1, z1, 215, P.LOFT_Y, P.WHEEL), name="watermill")
shade.hull(box(x0, 100, z0, x1, P.LOFT_Y, z1)).hull(box(x0 + 270, P.LOFT_Y, z0, x1, P.LOFT_Y + 560, z1)).hull(prism([(x0 + 170, z0), (x0 + 170, z1), (x1 + 80, z1), (x1 + 80, z0)], P.LOFT_Y + 500, lambda x, z: P.LOFT_Y + 520))
hx0, hz0, hx1, hz1, hy = P.HEAD
put(H.head_deck(*P.HEAD), name="head_deck")
put(H.stairs(0, 0, 0, 200, 2, (hy - P.LOFT_Y) / 2, 60, {"top": "deck", "side": "beam"}, 180), 4910, P.LOFT_Y, z0 + 90)
put(box(4800, P.LOFT_Y - 40, hz1, 5000, P.LOFT_Y + 50, z0 - 26, {"top": "deck", "side": "beam", "bottom": "dark"}))
shade.hull(box(hx0, hy - 50, hz0, hx1, hy, hz1))
put(H.flume(P.FLUME, G), name="flume")
for p, q in zip(P.FLUME, P.FLUME[1:]):
    shade.hull(Mesh().face((p[0] - 130, p[2] - 30, p[1]), (p[0] + 130, p[2] + 30, p[1]), (q[0] + 130, q[2] + 30, q[1]), (q[0] - 130, q[2] - 30, q[1])))
hb = H.hanging_bridge(*P.HANGING)
put(hb[:2], name="hanging_bridge")
for p, q in zip(hb[2], hb[2][1:]):
    shade.hull(Mesh().face((p[0], p[1], p[2] - 130), (p[0], p[1], p[2] + 130), (q[0], q[1], q[2] + 130), (q[0], q[1], q[2] - 130)))
put(total(*(H.barrel(x, 0, z) for x, z in ((0, 0), (155, 20), (70, -140))), H.barrel(80, 0, 190, lying=80)), x1 - 330, 215, z1 + 160)
put(total(*(H.sack(x, 0, z, 1.2, x) for x, z in ((0, 0), (140, -30), (50, 110)))), x0 + 330, 215, z1 + 150)
put(total(*(H.sack(x, 0, z, 1.1, x) for x, z in ((0, 0), (30, 130))), H.crate(-10, 0, -170, 140, 12)), x0 + 185, P.LOFT_Y, z1 - 85, yaw=90)  # in the corner, not where the camera looks through the house at him
lamp(5030, -330, 0)  # on the mill's side: the camera of the plank bridge stands in the south

# == the barn
cx, cz, w, d = P.BARN
put(H.barn(w, d), cx, 235, cz, name="barn")
shade.hull(box(cx - w / 2, 235, cz - d / 2, cx + w / 2, 880, cz + d / 2)).hull(box(cx - 430, 800, cz - d / 2 - 80, cx + 430, 1245, cz + d / 2 + 80)).hull(box(cx - 4, 1240, cz - d / 2 - 80, cx + 4, 1470, cz + d / 2 + 80))
# lean-to on the west side: the way up to the roof
sx0, sx1, sz0, sz1 = cx - w / 2 - 480, cx - w / 2 + 6, cz - 560, cz + 560
shed = box(sx0 + 40, 195, sz0 + 30, sx1, 700, sz1 - 30, "silo", skip=("top", "bottom", "right"))
shed += H.slab([(sx0, 650, sz1), (sx1, 835, sz1), (sx1, 835, sz0), (sx0, 650, sz0)], 34, "roof_barn", "white")
for z in (sz0 + 30, sz1 - 30):
    t = [(sx0 + 40, 600, z), (sx1, 600, z), (sx1, 802, z), (sx0 + 40, 636, z)]
    shed.face(*(t if z > cz else t[::-1]), mat="silo")
put((shed, H.opening(420, 380, "barn_door", 26).rot_y(-90).move(sx0 + 40, 420, cz)), name="shed")
shade.hull(box(sx0, 195, sz0, sx1, 660, sz1))
put(total(H.cube_bale(sx0 - 150, 0, 0, 280, 200, 280, 4), H.cube_bale(sx0 - 150, 0, 300, 280, 200, 280, -5), H.cube_bale(sx0 - 150, 200, -8, 280, 200, 280, -6)), 0, 235, cz + 330, big=True)
put(total(H.cube_bale(sx1 - 140, 755, cz - 60, 250, 185, 300, 3), H.cube_bale(sx1 - 145, 755, cz + 250, 250, 185, 280, -6)))
# landing stage of the balloon on the ridge
deck = box(cx - 260, 1450, cz - d / 2 - 380, cx + 260, 1476, cz - d / 2 + 260, {"top": "deck", "side": "beam", "bottom": "dark"})
for x in (cx - 230, cx + 230):
    deck += box(x - 24, 195, cz - d / 2 - 350, x + 24, 1450, cz - d / 2 - 302, "bark", skip=("top", "bottom"))
    deck += box(x - 20, 1180, cz - d / 2 + 180, x + 20, 1450, cz - d / 2 + 220, "bark", skip=("top", "bottom"))
deco = Mesh()
for y in (380, 800):
    deco += H.beam((cx - 230, y, cz - d / 2 - 326), (cx + 230, y + 330, cz - d / 2 - 326), 32, "darkwood") + H.beam((cx + 230, y, cz - d / 2 - 326), (cx - 230, y + 330, cz - d / 2 - 326), 32, "darkwood")
put((deck, deco), name="landing_stage")
for s_ in (-1, 1):  # railings; the bar in front of the basket is an object
    v, c = H.rail([(cx + s_ * 248, 1476, cz - d / 2 - 372), (cx + s_ * 248, 1476, cz - d / 2 - 40)], h=112, t=30)
    v2_, c2_ = H.rail([(cx + s_ * 258, 1476, cz - d / 2 - 372), (cx + s_ * 206, 1476, cz - d / 2 - 372)], h=112, t=30)
    put((Mesh(), v + v2_, c + c2_), name="stage_rail" + "ab"[s_ > 0])
put(H.silo(), P.SILO[0], 235, P.SILO[1], yaw=P.SILO_LADDER + 90, big=True)
shade.hull(lathe([(340, 0), (370, 1440), (200, 1690)], 10).move(P.SILO[0], 235, P.SILO[1]))
put(H.cart(0, 0, 0), 4380, G(4380, 4150), 4150, yaw=-35, big=True)
lamp(5000, 3990, 0, y=235); lamp(5700, 1960, 180, y=235)

# == the Old Stone
stone, fr = H.old_stone(P.STONE[2], P.STONE[3] - 330)
a.add("old_stone", stone.move(P.STONE[0], 330, P.STONE[1]))
a.add("old_stone_fringe", fr.move(P.STONE[0], 330, P.STONE[1]), col=False, ao=False)
shade.hull(lathe([(600, 0), (430, 1000), (400, 2020)], 10).move(P.STONE[0], 330, P.STONE[1]))

# a jetty reaches out to where the balloon stops, so that nobody falls through the gap
jetty = box(-95, 2326, 0, 95, 2356, 272, {"top": "deck", "side": "beam", "bottom": "dark"})
for s_ in (-1, 1):
    jetty += box(s_ * 84 - 17, 2356, 236, s_ * 84 + 17, 2470, 270, "bark", skip=("bottom",))
jetty_look = Mesh()
for s_ in (-1, 1):
    jetty_look += H.beam((s_ * 70, 2120, 60), (s_ * 70, 2330, 235), 34, "darkwood") + sphere(s_ * 84, 2486, 253, 24, 6, 4, "brass")
put((jetty, jetty_look), P.STONE[0] + 89, 0, P.STONE[1] + 120, yaw=37, name="jetty")

# == the waterfall: a sheet that gets wider on its way down, four strands in front of it, foam and spray at its foot
fx = P.FALLS_X
falls = Mesh()
curve = [(-7230, SPRING_Y + 46), (-7050, SPRING_Y + 40), (-6890, SPRING_Y - 60), (-6720, SPRING_Y - 360), (-6590, 1400), (-6530, 1050), (-6500, 700), (-6480, 340), (-6470, -30)]
def falls_half(y):
    return lerp(255, 380, max(0, min(1, (SPRING_Y - 60 - y) / (SPRING_Y - 60))) ** 1.3)


def sheet(mat, x0, x1, dz, n_, u, from_=0):
    """x0, x1: -1..1 across the fall. dz: how far in front. u: what one width of it takes of the picture."""
    m, run_ = Mesh(), 0
    for (za, ya), (zb, yb) in zip(curve, curve[1:]):
        l = math.hypot(zb - za, yb - ya)
        if ya <= from_ or from_ == 0:
            for k in range(n_):
                p = lambda t, y_, z_: (fx + t * falls_half(y_), y_, z_ + 60 * (1 - t * t) + dz * smoothstep(SPRING_Y + 50, SPRING_Y - 700, y_))
                ta, tb = lerp(x0, x1, k / n_), lerp(x0, x1, (k + 1) / n_)
                ua, ub = u * k / n_, u * (k + 1) / n_
                m.face(p(ta, ya, za), p(ta, yb, zb), p(tb, yb, zb), p(tb, ya, za), mat=mat, uv=[(ua, -run_), (ua, -run_ - l), (ub, -run_ - l), (ub, -run_)], smooth=True)
        run_ += l
    return m


falls += sheet("falls", -1, 1, 0, 4, 560)
falls += quad((fx - 290, SPRING_Y + 46, -7230), (fx + 290, SPRING_Y + 46, -7230), (fx + 290, SPRING_Y + 46, -8090), (fx - 290, SPRING_Y + 46, -8090), "falls")
a.add("falls", falls, col=False, ao=False)
strands = Mesh()
for x0_, x1_, dz_ in ((-1.10, -.42, 30), (-.60, .16, 62), (-.05, .66, 44), (.44, 1.12, 26)):
    strands += sheet("strand", x0_, x1_, dz_, 1, 1)
a.add("falls_strands", strands, col=False, ao=False)
lips = Mesh()
for s_, h_ in ((-1, 150), (1, 110)):  # two rocks hold the water together at the lip
    rk = lathe([(150, -260), (128, h_ * .5), (70, h_)], 7, "cliff", smooth=False) + disc(0, h_, 0, 70, 7, "cliff")
    lips += rk.rot_y(40 * s_).move(fx + s_ * 330, SPRING_Y + 20, -6960)
a.add("falls_rocks", lips.paint(col=lambda p: (.55, .56, .68)), col=False)
for k in range(3):
    a.obj("MODEL_WMH_FOAM_RING", "bhvWmhFoam", (fx, 8, -6390), 70 * k, f"0x{k << 16:08X}", note="foam")
a.obj("MODEL_NONE", "bhvWmhSmoke", (fx, 20, -6420), param="0x00010000", note="spray of the waterfall")
# behind it: two lanterns, and mushrooms that show the way to the red coin
for x_ in (fx - 470, fx + 470):
    lamp(x_, -6985, 0 if x_ < fx else 180, y=P.SHELF_Y, h=300, power=1.4)
for k, (x_, z_, r_) in enumerate(((5060, -6990, 40), (5130, -7010, 27), (5230, -7000, 46), (5420, -7000, 44), (5490, -7012, 28), (5590, -6990, 42), (4990, -6720, 30), (5670, -6725, 32))):
    look += H.mushroom(x_, P.SHELF_Y, z_, r_, r_ * 1.5, "gold" if k % 2 else "red", k)
    glows.append((x_, P.SHELF_Y + r_ * 1.6, z_))
a.light(fx, P.SHELF_Y + 120, -6930, (.65, .80, .55), 620, .8)
# rocks in the pool and in the river: stepping stones
ROCKS = [(4810, -5830, 240, 150), (6080, -5700, 260, 210), (4760, -3560, 170, 90), (4430, -3050, 200, 130), (4060, 330, 180, 95), (3560, 960, 200, 120), (2860, 1880, 190, 100),
         (2330, 2360, 170, 80), (-420, 3010, 200, 110), (-1250, 3330, 180, 90)]
rocks = Mesh()
for i, (x, z, r, h) in enumerate(ROCKS):
    rk = lathe([(r * 1.3, -420), (r, h * .72), (r * .74, h)], 7, "cliff", smooth=False) + disc(0, h, 0, r * .74, 7, "cliff")
    rocks += rk.warp(lambda p, i=i: (p[0] * (1 + .12 * math.sin(i + p[1])), p[1], p[2] * (1.1 + .12 * math.cos(2 * i)))).rot_y(i * 47).move(x, 0, z)
a.add("rocks", rocks)

# == the culvert in the west where the river leaves
cu = Mesh()
wall_x = -6925
for k in range(9):
    t0, t1 = math.pi * k / 9, math.pi * (k + 1) / 9
    p = lambda r, t, x: (x, 20 + r * math.sin(t), 4050 + r * math.cos(t))
    for r0, r1, m0, xf in ((430, 560, "stone", wall_x + 90),):
        cu.face(p(r0, t0, xf), p(r1, t0, xf), p(r1, t1, xf), p(r0, t1, xf), mat="drystone")
        cu.face(p(r1, t0, xf), p(r1, t0, wall_x - 200), p(r1, t1, wall_x - 200), p(r1, t1, xf), mat="stone")
        cu.face(p(r0, t0, xf - 0), p(r0, t1, xf - 0), p(r0, t1, wall_x - 200), p(r0, t0, wall_x - 200), mat="dark")
    cu.face((wall_x + 20, 20, 4050), p(430, t0, wall_x + 20), p(430, t1, wall_x + 20), mat="black")
for s in (-1, 1):
    cu += box(wall_x - 200, -480, 4050 + s * 495 - 65, wall_x + 90, 20, 4050 + s * 495 + 65, "drystone", skip=("top", "bottom"))
cu += quad((wall_x + 20, -480, 4490), (wall_x + 20, -480, 3610), (wall_x + 20, 22, 3610), (wall_x + 20, 22, 4490), "black")
bars = Mesh()
for k in range(-3, 4):
    bars += box(wall_x + 40, -480, 4050 + k * 120 - 11, wall_x + 62, 20 + math.sqrt(max(0, 430 ** 2 - (k * 120) ** 2)), 4050 + k * 120 + 11, "iron", skip=("top", "bottom"))
a.add("culvert", cu)
a.add("culvert_bars", bars, col=False)

LOG = (-5560, 5930, 142)  # its hollow points at the mill, so that the camera sees through it
# == the corn maze
MX, MZ, CELL, N = P.MAZE
HV, TH = 380, 150
rnd = random.Random(1)


def make_maze(seed):
    """Passages between cells; the four cells in the middle are one open place with one way in."""
    r = random.Random(seed)
    mid = {(2, 2), (3, 2), (2, 3), (3, 3)}
    open_ = {frozenset(p) for p in (((2, 2), (3, 2)), ((2, 3), (3, 3)), ((2, 2), (2, 3)), ((3, 2), (3, 3)))}
    seen, stack = set(mid) | {(5, 5)}, [(5, 5)]
    while stack:
        c, q = stack[-1]
        n = [(c + dx, q + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= c + dx < N and 0 <= q + dz < N and (c + dx, q + dz) not in seen]
        if not n:
            stack.pop()
            continue
        k = r.choice(n)
        open_.add(frozenset(((c, q), k)))
        seen.add(k)
        stack.append(k)
    return open_


def dist(open_, start):
    d, todo = {start: 0}, [start]
    for c in todo:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = (c[0] + dx, c[1] + dz)
            if frozenset((c, k)) in open_ and k not in d:
                d[k] = d[c] + 1
                todo.append(k)
    return d


GATE = ((1, 2), (2, 2))       # the way into the middle, closed by the gate (machines: purple switch)
SWITCH = (0, 5)               # the switch stands in this corner
best = None
for seed in range(400):
    o = make_maze(seed)
    d = dist(o, (5, 5))
    score = min(d[GATE[0]], 14) + min(d[SWITCH], 12) - abs(d[(5, 0)] - 9) + 2 * (len([c for c in d if sum(c in e for e in o) == 1]) <= 6)
    if best is None or score > best[0]:
        best = (score, seed, o, d)
maze_open = best[2] | {frozenset(GATE)} | {frozenset(((4, 5), (4, 4))), frozenset(((1, 0), (1, 1)))}
ENTRY, EXIT = ((5, 5), (5, 6)), ((5, 0), (6, 0))
maze_open |= {frozenset(ENTRY), frozenset(EXIT)}
centre = lambda c, r: (MX + CELL * (c + .5), MZ + CELL * (r + .5))
runs = []
for r in range(N + 1):  # walls along x
    start = None
    for c in range(N + 1):
        wall = c < N and frozenset(((c, r - 1), (c, r))) not in maze_open
        if wall and start is None:
            start = c
        if not wall and start is not None:
            runs.append((MX + start * CELL - TH / 2, MZ + r * CELL - TH / 2, MX + c * CELL + TH / 2, MZ + r * CELL + TH / 2))
            start = None
for c in range(N + 1):  # and along z
    start = None
    for r in range(N + 1):
        wall = r < N and frozenset(((c - 1, r), (c, r))) not in maze_open
        if wall and start is None:
            start = r
        if not wall and start is not None:
            runs.append((MX + c * CELL - TH / 2, MZ + start * CELL - TH / 2 + 2, MX + c * CELL + TH / 2, MZ + r * CELL + TH / 2 - 2))
            start = None
corn, corn_top, corn_col, corn_cards = Mesh(), Mesh(), Mesh(), Mesh()
y = P.MAZE_Y
for xa, za, xb, zb in runs:
    corn += box(xa, y - 30, za, xb, y + HV, zb, {"side": "corn", "top": "corn_top"}, skip=("bottom",))
    top = [(xa + 4, za + 4), (xb - 4, za + 4), (xb - 4, zb - 4), (xa + 4, zb - 4)]
    u = 0
    for p, q in zip(top, top[1:] + top[:1]):
        l = math.dist(p, q)
        corn_top.face((p[0], y + HV - 12, p[1]), (q[0], y + HV - 12, q[1]), (q[0], y + HV + 96, q[1]), (p[0], y + HV + 96, p[1]), mat="tassels", uv=[(u, 3), (u + l, 3), (u + l, 109), (u, 109)])
        u += l
    # whole plants in front of the rows: they lean into the path and break the line
    for (px, pz), (qx, qz) in zip(top, top[1:] + top[:1]):
        l = math.dist((px, pz), (qx, qz))
        if l < 300:
            continue
        dx_, dz_ = (qx - px) / l, (qz - pz) / l
        nx_, nz_ = dz_, -dx_  # outwards
        for k in range(round((l - 120) / 178)):
            t = 90 + (l - 180) * (k + .5 + .5 * (rnd.random() - .5)) / round((l - 120) / 178)
            h_, w_, lean, yaw_ = 420 + 100 * (rnd.random() - .5), 190 + 50 * rnd.random(), 26 + 46 * rnd.random(), .22 * (rnd.random() - .5)
            cx_, cz_ = px + dx_ * t, pz + dz_ * t
            ex, ez = dx_ + nx_ * yaw_, dz_ + nz_ * yaw_
            f = lambda s_, o_, yy: (cx_ + ex * s_ * w_ / 2 + nx_ * o_, yy, cz_ + ez * s_ * w_ / 2 + nz_ * o_)
            corn_cards.face(f(-1, 22, y - 8), f(1, 22, y - 8), f(1, 22 + lean, y + h_), f(-1, 22 + lean, y + h_), mat="stalks", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    corn_col += box(xa, y - 30, za, xb, y + 760, zb, "corn", skip=("bottom", "top"))
heart0, heart1 = MX + 2 * CELL, MX + 4 * CELL
hz0, hz1 = MZ + 2 * CELL, MZ + 4 * CELL
for q_ in (box(heart0 - TH / 2, y + 640, hz0 - TH / 2, heart0 + TH / 2, y + 1500, hz1 + TH / 2, "corn", skip=("top",)), box(heart1 - TH / 2, y + 700, hz0 - TH / 2, heart1 + TH / 2, y + 1500, hz1 + TH / 2, "corn", skip=("top",)),
           box(heart0 - TH / 2, y + 700, hz0 - TH / 2, heart1 + TH / 2, y + 1500, hz0 + TH / 2, "corn", skip=("top",)), box(heart0 - TH / 2, y + 700, hz1 - TH / 2, heart1 + TH / 2, y + 1500, hz1 + TH / 2, "corn", skip=("top",))):
    corn_col += q_  # nobody kicks himself up between two rows and drops into the middle
a.add("maze", corn, col=False, max_edge=1300, ao=False)
a.add("maze_top", corn_top, col=False, ao=False, max_edge=1e9)
a.add("maze_stalks", corn_cards.paint(col=lambda p: lerp((.62, .52, .56), (1.0, .98, .92), min(1, (p[1] - y) / 260))), col=False, ao=False, max_edge=1e9)
a.collision("maze_walls", corn_col, "SURFACE_DEFAULT")
for xa, za, xb, zb in runs:
    shade.hull(box(xa, y, za, xb, y + 130, zb))  # lower than they are: a strip of shade along each row, not a dark maze
mc = centre(2.5, 2.5)
MID = (mc[0], mc[1])
a.add("maze_mound", lathe([(330, -20), (250, 44), (0, 62)], 10, "straw", smooth=True).move(MID[0], y, MID[1] - 120))
CROW_MAN = (MID[0] - 400, MID[1] - 400)  # in the corner behind the star, not between it and the camera
put((Mesh(), H.scarecrow(1.3, 45)), CROW_MAN[0], y + 6, CROW_MAN[1])
unseen += cylinder(CROW_MAN[0], y, CROW_MAN[1], 60, 700, 6, "wood")
# a landmark in every quarter, standing in the corn at a corner where rows meet
post_at = lambda c, r: (MX + CELL * c, MZ + CELL * r)
def pennant(x, z, h, mat, turn=0):
    return (cbox(x, y, z, 24, h, 24, "bark") + Mesh().face((x, y + h - 8, z), (x + 200 * math.cos(turn), y + h - 74, z + 200 * math.sin(turn)), (x, y + h - 140, z), mat=mat).two_sided()
            + sphere(x, y + h + 12, z, 17, 6, 4, "brass"))


look += pennant(*post_at(1, 1), 640, "red", .4) + pennant(*post_at(5, 1), 640, "boat", -.3)
sw = (post_at(1, 5)[0], post_at(1, 5)[1])
look += H.scarecrow(.62, 200).move(sw[0], y + 300, sw[1])  # his arm points to the switch
lx_, lz_ = post_at(4, 5)
put(H.lantern(lx_, y, lz_, 640, 0, 80))
glows.append(H.lamp_pos(lx_, y, lz_, 640, 0, 80))
a.light(*H.lamp_pos(lx_, y, lz_, 640, 0, 80), (1.0, .62, .25), 900, .8)
# dead ends: in each lies something that was lost or left there
ends = [c for c in ((c, r) for c in range(N) for r in range(N)) if sum(c in e for e in maze_open) == 1 and c != SWITCH and c not in ((5, 5), (5, 0))]
print("dead ends of the maze:", ends)


def boot():
    m = lathe([(46, 40), (40, 120), (52, 190)], 8, "red", smooth=True) + lathe([(52, 190), (40, 188), (34, 120)], 8, "dark", smooth=True)
    return m + sphere(0, 36, 46, 44, 8, 4, "red", 36, lo=-50).scale(1, 1, 1.25) + box(-44, 0, -46, 44, 12, 106, "dark")


def cob():
    m = tube([(-86, 26, 0), (-30, 28, 0), (40, 27, 0), (94, 24, 0)], 27, 8, "hay_top", scales=[.55, 1.0, .98, .45])
    for a_ in (.5, 2.4, 4.2):
        m += Mesh().face((60, 26, 0), (100, 26 + 22 * math.sin(a_), 24 * math.cos(a_)), (170, 26 + 40 * max(-.5, math.sin(a_)), 52 * math.cos(a_)), mat="stem").two_sided()
    return m


def lost_sign():
    m = cbox(0, -10, 0, 22, 190, 22, "bark") + box(-92, 104, 8, 92, 190, 22, "planks") + Mesh().face((92, 104, 15), (140, 147, 15), (92, 190, 15), mat="planks").two_sided()
    return m.rot_z(-17)


GIFTS = [lambda: boot(), lambda: V_crow(), lambda: cob(), lambda: lost_sign(), lambda: boot().rot_x(90).rot_y(30).move(0, 46, 0)]
import moving as _moving  # noqa: E402
V_crow = lambda: H.pumpkin(0, 0, 0, 58, 20, rows=3, ribs=7) + _moving.crow(False)[0].move(0, 92, 0)
for k, (c_, r_) in enumerate(ends):
    x, z = centre(c_, r_)
    ox, oz = next((-dx, -dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if frozenset(((c_, r_), (c_ + dx, r_ + dz))) in maze_open)
    x, z = x + ox * 120 + oz * 90, z + oz * 120 + ox * 90
    look += GIFTS[k % len(GIFTS)]().rot_y(math.degrees(math.atan2(-ox, -oz)) + 14 * (k % 3 - 1)).move(x, y - 2, z)
    unseen += cylinder(x, y, z, 52, 110, 6, "wood")
for c_, r_, sx_, sz_ in ((0, 0, -1, -1), (3, 5, 1, 1), (4, 2, 1, -1)):  # things to remember a corner by
    x, z = centre(c_, r_)
    x, z = x + sx_ * 135, z + sz_ * 135
    look += H.pumpkin(x, y - 6, z, 74, c_ * 40) + H.pumpkin(x - sx_ * 96, y - 6, z + 20 * sz_, 40, 20, rows=3, ribs=7)
    unseen += H.pumpkin_hull(x, y - 6, z, 74)

# == the pumpkin patch
cx, cz, rx, rz = P.PATCH
y = P.PATCH_Y
# the big ones on the side of the mill, as a backdrop; those in the south and west are lower than the camera, which stands there
GIANTS = [(-6420, -850, 190), (-5700, -880, 250), (-4960, -905, 230), (-3850, 60, 110), (-6480, -330, 135), (-6470, 330, 150), (-6500, 610, 110), (-6420, 1440, 190), (-6080, 1540, 130),
          (-4640, 1560, 150), (-4330, 1590, 115), (-3920, 1470, 180), (-3800, 780, 130)]
giants = Mesh()
for x, z, r in GIANTS:
    look += H.pumpkin(x, y - 20, z, r, x % 90)
    giants += H.pumpkin_hull(x, y - 20, z, r)
    shade.hull(sphere(x, y + r * .68, z, r * .95, 8, 4, ry=r * .72))
a.collision("giants", giants, "SURFACE_NO_CAM_COLLISION_77")
shade.hull(sphere(P.LODGE[0], y + P.LODGE[2] * .68, P.LODGE[1], P.LODGE[2] * .95, 8, 4, ry=P.LODGE[2] * .72))
r2 = random.Random(5)
for i in range(34):  # small ones along the edges, the middle stays free for the fight
    t = r2.random() * TAU
    k = .80 + .17 * r2.random()
    x, z = cx + rx * k * max(-1, min(1, 1.3 * math.sin(t))), cz + rz * k * max(-1, min(1, 1.3 * math.cos(t)))
    if math.hypot(x + 3700, z - 330) < 380 or math.hypot(x + 5300, z - 1700) < 380 or any(math.hypot(x - q[0], z - q[1]) < q[2] + 60 for q in GIANTS + [P.LODGE]):
        continue
    look += H.pumpkin(x, y - 6, z, 42 + 36 * r2.random(), i * 31, ribs=7, rows=3, stem=i % 3 == 0)
vines = Mesh()
for i in range(40):
    x, z = cx + rx * .95 * (2 * r2.random() - 1), cz + rz * .95 * (2 * r2.random() - 1)
    s, t = 170 + 160 * r2.random(), r2.random() * 90
    vines += Mesh().face((-s, 0, s * .4), (s, 0, s * .4), (s, 0, -s * .4), (-s, 0, -s * .4), mat="vine").rot_y(t).move(x, y + 7, z)
a.add("vines", vines, col=False, ao=False)
g = 26
E, W_, S_, N_ = cx + rx, cx - rx, cz + rz, cz - rz
for path in ([(E, y, 330 - 250), (E, y, N_), (W_, y, N_), (W_, y, S_), (-5300 - 230, y, S_)], [(-5300 + 230, y, S_), (E, y, S_), (E, y, 330 + 250)]):
    a.add(f"patch_wall{len(path)}", H.stone_wall(path, 130, 100))
put((Mesh(), H.scarecrow(1.0, 45)), -5330, y, -640)
unseen += cylinder(-5330, y, -640, 50, 560, 6, "wood")
# in front of the lodger's door: a mat, a letter box, pumpkins like flower pots
lx, lz, lr = P.LODGE
def by_door(r_, side):
    return lx + r_ * math.sin(math.radians(-46)) + side * math.cos(math.radians(-46)), lz + r_ * math.cos(math.radians(-46)) - side * math.sin(math.radians(-46))


x, z = by_door(lr * 1.02 + 62, 0)
look += box(-74, 0, -46, 74, 9, 46, "patchwork", skip=("bottom",)).rot_y(-46).move(x, y + 8, z)
x, z = by_door(lr + 150, 190)
put((Mesh(), cbox(0, -10, 0, 22, 116, 22, "bark") + cbox(0, 104, 0, 54, 42, 84, "red") + box(27, 128, -10, 31, 164, 16, "white") + box(-27, 104, 42, 27, 130, 46, "white"), cbox(0, -10, 0, 50, 158, 70, "wood")), x, y, z, yaw=-46)
for s_ in (-1, 1):
    x, z = by_door(lr + 34, s_ * 158)
    look += H.pumpkin(x, y - 4, z, 40, 30 * s_, ribs=7, rows=3) + cross_planes(x, y + 48, z, 96, 90, "tuft").rot_y(0)

# == the start
sx, sz = P.START
# where the road comes from: a tunnel in the cliff, boarded up
px, pz = 480, 7150
for i_, p_ in enumerate(RIM_IN):
    q_ = RIM_IN[(i_ + 1) % len(RIM_IN)]
    if (p_[0] - px) * (q_[0] - px) <= 0 and p_[1] > 5000:
        pz = lerp(p_[1], q_[1], (px - p_[0]) / (q_[0] - p_[0]))
portal = arch(860, 640, 260, 520, 470, {"side": "drystone", "inner": "dark", "top": "stone"}).move(px, P.START_Y - 20, pz - 20)
portal += box(px - 262, P.START_Y - 20, pz + 70, px + 262, P.START_Y + 470, pz + 90, "black")
a.add("tunnel", portal)
boards_ = Mesh()
for h_, l_, r_ in ((90, -6, 5), (215, 4, -3), (330, -3, 6)):
    boards_ += box(-275, h_ - 34, -14, 275, h_ + 34, 14, "planks").rot_z(l_ * .8).move(px, P.START_Y, pz - 165)
a.add("tunnel_boards", boards_, col=False)
a.collision("tunnel_shut", box(px - 262, P.START_Y - 30, pz - 180, px + 262, P.START_Y + 480, pz - 140, "planks"))
for s_ in (-1, 1):
    x_, z_ = (-440, 1010)[s_ > 0], 5190
    put(H.pillar(x_, G(x_, z_), z_), big=True)
    glows.append((x_, G(x_, z_) + 324, z_))
    a.light(x_, G(x_, z_) + 400, z_, (1.0, .62, .25), 900, .8)
    shade.hull(cbox(x_, G(x_, z_), z_, 130, 360, 130))
    path = [(x_ + s_ * 60, z_), (x_ + s_ * 300, z_ + 30), (x_ + s_ * 560, z_ + 160)]
    path = [(x, G(x, z), z) for x, z in path]
    a.add("start_wall" + "ab"[s_ > 0], H.stone_wall(path if s_ > 0 else path[::-1], 110, 90))
nb = (-165, P.START_Y - 60, 4880)
put(H.name_board(*nb, 14, deep=330), big=True)
shade.hull(box(-340, 180, -20, 340, 440, 20).rot_y(14).move(*nb))
put((Mesh(), H.pumpkin(0, 0, 0, 90) + H.pumpkin(150, 0, 60, 60, 20, rows=3, ribs=7) + H.pumpkin(-40, 0, 140, 46, 60, rows=3, ribs=7), H.pumpkin_hull(0, 0, 0, 90)), 1090, G(1090, 5420), 5420)

exec(compile((HERE / "nooks.py").read_text(), str(HERE / "nooks.py"), "exec"))

# == fences, walls, lamps, hay, crates along the way
def fence_run(pts, h=110):
    q = []
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        n_ = max(1, round(math.dist((xa, za), (xb, zb)) / 480))
        q += [(lerp(xa, xb, i / n_), lerp(za, zb, i / n_)) for i in range(n_)]
    q.append(pts[-1])
    v, c = H.rail([(x, G(x, z), z) for x, z in q], h=h, t=44)
    put((Mesh(), v, c))


for run_ in ([(1080, 4900), (1130, 4350), (1330, 4000)], [(230, 4950), (330, 4300), (180, 3950)], [(1700, 4420), (2350, 4640), (3130, 4330)], [(6300, 3000), (6330, 3900), (5800, 4300), (4900, 4330)],
             [(3640, -2700), (3700, -2000), (3660, -1300)], [(-3730, -1330), (-3700, -1900), (-3640, -2500)], [(-1500, 5560), (-2600, 5560), (-3500, 5620)], [(950, -4680), (2000, -4280)], [(-1900, -4400), (-1500, -4640)]):
    fence_run(run_)
for x, z, yaw in ((1010, 3960, 180), (330, 2010, 0), (-1900, 1080, 60), (-3080, -900, 180), (-3700, -2790, 0), (3080, -650, 0), (-5250, 4900, 160), (-2300, -3650, 0), (2330, -3930, 180), (3300, 380, 180)):
    lamp(x, z, yaw)
HAY = [(1900, 3560, 30), (2760, 3260, 75), (3050, 3620, 10), (2960, 2920, 50), (2050, 4020, 80)]
for x, z, yaw in HAY:
    put(H.bale(x, G(x, z) - 8, z, 165, 250, yaw), big=True)
    shade.hull(H.bale(x, G(x, z) - 8, z, 165, 250, yaw)[2])
put(total(H.cube_bale(0, 0, 0, yaw=10), H.cube_bale(290, 0, 20, yaw=-8), H.cube_bale(140, 200, 10, yaw=20)), 1700, G(1700, -5450), -5450, big=True)
put((Mesh(), H.well(0, 0, 0), cylinder(0, 0, 0, 125, 92, 8, "stone") + cylinder(0, 92, 0, 80, 200, 6, "stone")), 4720, G(4720, 1330), 1330, yaw=30, big=True)
put(H.log(0, 0, 0, 640, 235), LOG[0], G(*LOG[:2]) - 78, LOG[1], yaw=LOG[2], name="log")
dx, dz = -3000, 4800
put(H.dock(640), dx, 0, dz + 40, yaw=180, name="dock")
put((H.boat(), Mesh()), -2560, 0, 4180, yaw=35)
unseen += Mesh()
put(total(H.crate(0, 0, 0, 160, 10), H.crate(30, 160, 10, 120, 40), H.barrel(190, 0, 40)), -3520, G(-3520, 4850), 4850)
for x, z, s in ((-2350, -5650, 0), (-2100, -5900, 1), (2350, -5650, 2)):
    put(total(H.crate(x, G(x, z), z, 170, 20 * s), H.crate(x + 190, G(x, z), z + 30, 150, 50 + s)))
# low garden walls and rows of vines on the terraces
for i, (a0, a1, r_) in enumerate(((56, 80, 2640), (133, 165, 2640), (228, 262, 2640), (36, 54, 2090), (188, 222, 2100), (105, 150, 1575), (262, 300, 1590))):
    ty = [560, 560, 560, 900, 900, 1240, 1240][i]
    n_ = max(3, int((a1 - a0) / 5))
    for k in range(n_ + 1):
        t = lerp(a0, a1, k / n_)
        x, z = P.polar(t, P.wobble(t, r_))
        look += cbox(x, ty - 10, z, 16, 130, 16, "darkwood", t)
        if k < n_:
            t2 = lerp(a0, a1, (k + 1) / n_)
            x2, z2 = P.polar(t2, P.wobble(t2, r_))
            q = Mesh().face((x, ty + 22, z), (x2, ty + 22, z2), (x2, ty + 132, z2), (x, ty + 132, z), mat="vine")
            look += q.two_sided() if False else q
for deg, r_, ty in ((-60, 2470, 560), (4, 1960, 900), (-150, 1430, 1240), (160, 1130, 1560), (-100, 1150, 1560)):
    x, z = P.polar(deg, r_)
    put(total(H.crate(0, 0, 0, 130, deg), H.barrel(150, 0, 20)), x, ty, z)
for deg, r_, ty in ((-28, 2560, 560), (-128, 2020, 900), (118, 1500, 1240), (38, 1180, 1560)):
    x, z = P.polar(deg, r_)
    lamp(x, z, deg + 90, y=ty)

# == earth thrown up round the moles' holes (populate.py)
MOLE_HOLES = [(-5500, -250), (-4900, 150), (-5650, 500), (-5050, 850), (-4500, 450), (-5300, 200)]
for k, (x, z) in enumerate(MOLE_HOLES):
    look += lathe([(136, -6), (110, 19), (88, 23), (66, 4)], 11, "soil").rot_y(k * 40).warp(lambda p: (p[0], p[1] * (1 + .35 * math.sin(p[0] * .05 + k)) if p[1] > 5 else p[1], p[2])).move(x, P.PATCH_Y, z)

# == the orchard gone wild, on the hill's side of the north road
ORCHARD = [(-860, -4520), (-150, -4470), (560, -4440), (-1230, -4260), (260, -4760), (1010, -4640)]
for x, z in ORCHARD:
    shade.tree(x, G(x, z), z, 460, 460)
fallen = Mesh()
for k in range(26):  # windfalls
    x0_, z0_ = ORCHARD[k % 6]
    x, z = x0_ + 200 * math.sin(k * 2.4), z0_ + 170 * math.cos(k * 2.4)
    fallen += sphere(x, G(x, z) + 14, z, 18, 5, 3, ("red", "apple_gold")[k % 3 == 0])
look += fallen
for x, z, yaw in ((-560, -4400, 10), (720, -4560, 50)):  # baskets
    look += (lathe([(46, 0), (64, 74)], 8, "wicker") + disc(0, 58, 0, 56, 8, "dark") + sum((sphere(26 * math.sin(k * 1.3), 68, 26 * math.cos(k * 1.3), 17, 5, 3, "red") for k in range(5)), Mesh())).rot_y(yaw).move(x, G(x, z), z)
    unseen += cylinder(x, G(x, z), z, 62, 78, 6, "wood")
lx, lz = ORCHARD[1]
for s_ in (-1, 1):
    look += H.beam((lx + s_ * 34 - 30, G(lx, lz) - 4, lz - 150), (lx + s_ * 24 - 30, G(lx, lz) + 330, lz - 20), 13, "wood")
for k in range(6):
    t = .12 + .15 * k
    look += H.beam((lx - 60, lerp(G(lx, lz), G(lx, lz) + 330, t), lerp(lz - 150, lz - 20, t)), (lx, lerp(G(lx, lz), G(lx, lz) + 330, t), lerp(lz - 150, lz - 20, t)), 9, "wood")

# == plants
trees = []        # (kind, x, y, z, size)
def tree(kind, x, z, s=1.0, y=None):
    trees.append((kind, x, G(x, z) if y is None else y, z, s))


O, C, Y_, PO = "tree_orange", "tree_crimson", "tree_gold", "poplar"
for kind, x, z, s in ((C, -760, 6330, 1.15), (O, -2420, 4720, 1.0), (Y_, -2280, 6330, 1.1), (O, -3050, 6350, 1.2), (C, -3850, 6150, 1.0), (Y_, -4250, 6300, 1.15), (O, -4750, 6480, 1.05), (C, -6120, 5560, 1.1), (Y_, -6420, 5150, 1.0), (O, -4400, 5650, .95),
                      (O, 1230, 6420, 1.0), (Y_, 2120, 4780, 1.0), (C, 3350, 6000, 1.15), (O, 4150, 5600, 1.05), (Y_, 4950, 5250, 1.1), (C, 5700, 5100, 1.0), (O, 6250, 4400, 1.1),
                      (O, 1290, 2060, 1.0), (C, -650, 2420, 1.0), (Y_, -1500, 2620, 1.1), (O, -2650, 1750, 1.0), (C, -3750, 2450, 1.0), (Y_, -4500, 2350, 1.05), (O, -6600, 2250, 1.1), (C, -6640, 2830, 1.0),
                      (O, 900, -5700, 1.1), (Y_, 1500, -6300, 1.15), (C, 2150, -6150, 1.05), (O, 2900, -5900, 1.1), (Y_, 3200, -5100, 1.0), (C, -1450, -5750, 1.05), (O, -1900, -6400, 1.15), (Y_, -2500, -5250, 1.0), (O, 700, -6500, 1.0),
                      (C, 6640, 60, 1.0), (O, 6500, 1000, 1.05), (Y_, 6400, -3000, 1.1), (O, 6300, -3900, 1.0), (C, 5900, -4600, 1.0), (Y_, 3650, -4500, 1.0), (O, 6500, -5000, 1.05)):
    tree(kind, x, z, s)
for i in range(6):
    tree(PO, 6560, -2600 + i * 430 if i < 5 else -480, 1.0 + .06 * (i % 3))
for x, z in ((4600, 4700), (4000, 5000), (2560, 6180), (3560, 1700), (2760, 2130)):
    tree(PO, x, z, 1.05)
for deg, r_, ty, kind in ((52, 2650, 560, O), (112, 2660, 560, Y_), (-165, 2660, 560, C), (-40, 2110, 900, Y_), (62, 2100, 900, C), (103, 1570, 1240, O), (-165, 1610, 1240, Y_), (-70, 1600, 1240, C), (-140, 1120, 1560, O), (125, 1120, 1560, Y_)):
    tree(kind, *P.polar(deg, r_), .82, ty)
tree(C, P.STONE[0] - 170, P.STONE[1] - 120, 1.25, P.STONE[3])
tree(O, 4050, -6550, .95, P.SHELF_Y)
tree(Y_, 6480, -6600, .95, P.SHELF_Y)
SIZE = {O: (840, 840), C: (840, 840), Y_: (840, 840), PO: (520, 1080)}
for kind, x, ty, z, s in trees:
    w_, h_ = SIZE[kind]
    if kind == PO:
        shade.hull(lathe([(20, 0), (170, 300), (190, 600), (60, 1000)], 8).move(x, ty, z))
    else:
        shade.tree(x, ty, z, w_ * s, h_ * s)
    a.obj("MODEL_WMH_" + kind.upper(), "bhvTree", (x, ty, z), note="tree")

bushes = Mesh()
r3 = random.Random(9)
_road_spots = [(x_, z_) for p_ in roads.values() for x_, z_ in p_.p]


def before_the_lens(x, z, r=230):
    """Would it stand between a walker on a road and the valley's camera, which looks at him from 1000 further out?"""
    for rx_, rz_ in _road_spots:
        ox_, oz_ = rx_ - P.MILL[0], rz_ - P.MILL[1]
        l_ = math.hypot(ox_, oz_)
        t_ = ((x - rx_) * ox_ + (z - rz_) * oz_) / l_
        if 60 < t_ < 1120 and abs((x - rx_) * oz_ - (z - rz_) * ox_) / l_ < r:
            return True
    return False


def cluster(mat, x, z, n_, spread, w_, h_, y=None, planes=2):
    global bushes
    for _ in range(n_):
        px, pz_ = x + spread * (2 * r3.random() - 1), z + spread * (2 * r3.random() - 1)
        yy = G(px, pz_) if y is None else y
        if y is None and any(p_.near(px, pz_)[0] < P.ROAD_W[k_] / 2 + 60 for k_, p_ in roads.items()):
            continue
        if mat.startswith("bush") and before_the_lens(px, pz_):
            l_ = math.hypot(px - P.MILL[0], pz_ - P.MILL[1])  # further out, behind the camera
            px, pz_ = px + (px - P.MILL[0]) / l_ * 760, pz_ + (pz_ - P.MILL[1]) / l_ * 760
            yy = G(px, pz_)
            wet = shore(px, pz_) < 130 or yy < 60 or any(p_.near(px, pz_)[0] < P.ROAD_W[k_] / 2 + 60 for k_, p_ in roads.items())
            print("bush moved to", round(px), round(yy), round(pz_), "shore", round(shore(px, pz_)), "NOT" if wet else "")
            if wet or before_the_lens(px, pz_) or not inside(RIM_IN, px * 1.03, pz_ * 1.03):
                continue
        k = .8 + .4 * r3.random()
        q = cross_planes(0, -8, 0, w_ * k, h_ * k, mat, planes)
        q.faces = q.faces[::2]  # the material is two-sided
        bushes += q.rot_y(r3.random() * 90).move(px, yy, pz_)


for x, z in ((-900, 5650), (1500, 5750), (2950, 5550), (-2700, 6100), (-4700, 6050), (6350, 3500), (6050, -4250), (-6680, 3560), (1150, -6100), (2500, -5800), (-2150, -6150), (3500, -5400), (6650, -200), (-1000, 2250), (1350, 2250)):
    cluster("bush_red" if (x + z) % 100 else "bush_gold", x, z, 3, 260, 300, 270)
for x, z in ((250, 5200), (900, 4600), (1500, 4900), (-700, 5000), (-3900, 5000), (2350, 1100), (-2150, 1500), (-3050, 300), (-3100, -1900), (3050, -1500), (3000, -3000), (1500, -4650), (-1600, -4600), (5700, 500), (4900, 4500), (4200, 3900),
             (-5800, 2500), (-4700, 2150), (5550, -2700), (5900, -3500), (3900, -3700), (1900, 3300), (-6000, 5000)):
    cluster("tuft", x, z, 5, 330, 170, 150)
for i, (x, z) in enumerate(FIELD):  # and across the edge of the stubble field, so that it doesn't end like a carpet
    if i % 2 == 0:
        cluster("tuft", x, z, 2, 80, 115, 95)
for x, z in ((-4550, 3400), (-4350, 4350), (-2150, 4500), (-2050, 3050), (-3400, 2760), (2300, 3050), (4700, 650), (4400, -4300), (5300, -4400), (-5250, 3500), (-6250, 4500), (3300, 2150)):
    # reeds stand where the water is ankle deep
    for _ in range(7):
        px, pz_ = x + 300 * (2 * r3.random() - 1), z + 300 * (2 * r3.random() - 1)
        for _ in range(30):
            s_ = shore(px, pz_)
            if -70 < s_ < 50:
                break
            e = 20
            gx, gz = shore(px + e, pz_) - s_, shore(px, pz_ + e) - s_
            gl = max(1e-3, math.hypot(gx, gz))
            px, pz_ = px - gx / gl * (s_ + 10), pz_ - gz / gl * (s_ + 10)
        q = cross_planes(0, -30, 0, 150, 300, "reeds", 2)
        q.faces = q.faces[::2]
        bushes += q.rot_y(r3.random() * 90).move(px, G(px, pz_), pz_)
for deg, r_, ty in ((75, 2800, 560), (150, 2800, 560), (-95, 2780, 560), (20, 2260, 900), (-60, 2250, 900), (140, 1700, 1240), (-30, 1740, 1240), (60, 1230, 1560), (200, 1230, 1560), (-60, 1200, 1560)):
    x, z = P.polar(deg, r_)
    cluster("tuft", x, z, 4, 120, 160, 140, ty)
a.add("plants", bushes, col=False, ao=False)
pads = Mesh()
for x, z, s in ((-2500, 3250, 130), (-2280, 3420, 100), (-3900, 3250, 140), (-4150, 3480, 110), (-3750, 3480, 90), (-3950, 4250, 130), (-2650, 4400, 110), (-4480, 3820, 120), (-2900, 3050, 110)):
    pads += Mesh().face((-s, 6, s), (s, 6, s), (s, 6, -s), (-s, 6, -s), mat="lily", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]).rot_y(x % 360).move(x, 0, z)
a.add("lilies", pads, col=False, ao=False)
for x, z, r_, m_ in ((-2050, 6020, 74, "red"), (-1900, 6120, 50, "red"), (-3900, 6200, 66, "gold"), (-4050, 6120, 46, "gold"), (-5130, 5760, 80, "red"), (3700, 5850, 66, "red"), (3600, 5750, 44, "red"), (1850, -6350, 72, "gold"), (-2250, -6550, 78, "red"), (-2080, -6480, 50, "red")):
    look += H.mushroom(x, G(x, z), z, r_, r_ * 1.5, m_, x)
FAIRY, NORTH_RING = (-5200, 6300), (2450, -6250)   # rings of mushrooms: a pair of teleports
for cx_, cz_ in (FAIRY, NORTH_RING):
    for k in range(9):
        t = TAU * k / 9
        x, z = cx_ + 215 * math.sin(t), cz_ + 215 * math.cos(t)
        look += H.mushroom(x, G(x, z), z, 42 + 8 * (k % 3), 66 + 10 * (k % 2), "red" if k % 3 else "gold", k)

# == woods on the cliffs, all round
line = Mesh()
for poly, dist_, hh, off in ((RIM_IN, 150, 620, 0), (RIM_OUT, 170, 760, 300), (RIM_OUT, 520, 900, 90)):
    n_ = len(poly)
    c = [(sum(p[0] for p in poly) / n_, sum(p[1] for p in poly) / n_)][0]
    q = []
    for i, p in enumerate(poly):
        l = math.dist(p, c)
        q.append((p[0] + (p[0] - c[0]) / l * dist_, p[1] + (p[1] - c[1]) / l * dist_))
    u = off
    for i in range(n_):
        p, s = q[i], q[(i + 1) % n_]
        l = math.dist(p, s)
        near_falls = min(math.dist(p, (fx, -7050)), math.dist(s, (fx, -7050))) < 520 or max(abs(p[0]), abs(p[1]), abs(s[0]), abs(s[1])) > 8080
        shelf = inside(P.SHELF, *p) or inside(P.SHELF, *s)
        if not near_falls and not shelf:
            ya, yb = G(*p) - 60, G(*s) - 60
            if abs(ya - yb) < 500:
                w1, w2 = .85 + .25 * math.sin(i * 1.7), .85 + .25 * math.sin((i + 1) * 1.7)
                line.face((p[0], ya, p[1]), (s[0], yb, s[1]), (s[0], yb + hh * w2, s[1]), (p[0], ya + hh * w1, p[1]), mat="treeline", uv=[(u, 10), (u + l, 10), (u + l, 890), (u, 890)])
        u += l
# nobody leaves the valley: a wall for Mario only (the camera may pass) over the edge of the cliffs and round the shelf
def runs(poly, keep, step=36):
    for p, q in zip(poly, poly[1:] + poly[:1]):
        n_ = max(1, math.ceil(math.dist(p, q) / step))
        at = lambda k: (lerp(p[0], q[0], k / n_), lerp(p[1], q[1], k / n_))
        k0 = None
        for k in range(n_ + 1):
            ok = k < n_ and keep(*at(k + .5))
            if ok and k0 is None:
                k0 = k
            if not ok and k0 is not None:
                yield at(k0), at(k)
                k0 = None


edge = Mesh()
for p, q in [*runs(RIM_IN, lambda x, z: not inside(P.SHELF, x, z)), *runs(list(P.SHELF), lambda x, z: not inside(RIM_IN, x, z))]:
    mx, mz = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    nx, nz = -(q[1] - p[1]), q[0] - p[0]  # the normal of the face below
    l_ = math.hypot(nx, nz)
    if not (inside(RIM_IN, mx + nx / l_ * 20, mz + nz / l_ * 20) or inside(P.SHELF, mx + nx / l_ * 20, mz + nz / l_ * 20)):
        p, q = q, p
    low = min(G(*p), G(*q), G(mx, mz))
    edge.face((p[0], low, p[1]), (q[0], low, q[1]), (q[0], 5600, q[1]), (p[0], 5600, p[1]), mat="cliff")
print("edge of the world:", len(edge.faces), "walls")
a.collision("edge", edge, surface="SURFACE_NO_CAM_COLLISION")
a.add("woods", line, col=False, ao=False, max_edge=1e9)

if solid.faces:
    a.add("things", solid)
if look.faces:
    a.add("ornament", look, col=False)
if unseen.faces:
    a.collision("things_col", unseen, "SURFACE_NO_CAM_COLLISION")
a.collision("bulky_col", bulky, "SURFACE_NO_CAM_COLLISION_77")

# == evening shadows on the ground
a.add("shadows", shade.cast(floors, skip={f"bed{k}" for k in range(16)}), col=False, ao=False, max_edge=1e9)
on_walls = shade.cast(walls)
on_walls.faces = [f for f in on_walls.faces if not all(abs(p[0] - fx) < 760 and p[2] < -6300 for p in f.pts)]  # not on the waterfall
a.add("shadows_walls", on_walls, col=False, ao=False, max_edge=1e9)

# == and the light of the lamps on it
pools = Mesh()
for gx_, gy_, gz_ in glows:
    if gy_ - G(gx_, gz_) > 480 and not P.SHELF_Y < gy_ < P.SHELF_Y + 330:
        continue
    r_, n_ = 340, 6
    q_ = lambda i, k: (gx_ + r_ * (2 * i / n_ - 1), gz_ + r_ * (2 * k / n_ - 1))
    y0_ = G(gx_, gz_)
    for i in range(n_):
        for k in range(n_):
            c_ = [q_(i, k + 1), q_(i + 1, k + 1), q_(i + 1, k), q_(i, k)]
            h_ = [G(*p) for p in c_]
            if max(h_) - min(h_) < 90 and abs(h_[0] - y0_) < 170 and math.hypot(sum(p[0] for p in c_) / 4 - gx_, sum(p[1] for p in c_) / 4 - gz_) < r_:
                pools.face(*[(p[0], h, p[1]) for p, h in zip(c_, h_)], mat="pool", uv=[((p[0] - gx_) / r_ / 2 + .5, (p[1] - gz_) / r_ / 2 + .5) for p in c_])
a.add("pools", pools, col=False, ao=False, max_edge=1e9)

# == models of the trees; machines.py has the others, and what stands where
for kind, (w_, h_) in SIZE.items():
    for k_ in (kind, kind + "_a", kind + "_b"):
        L.model(k_, billboard=True, cull=1400).add("tree", picture(0, h_ / 2 - 12, 0, w_, h_, k_))
a.obj("MODEL_CASTLE_WOODEN_DOOR", "bhvDoorWarp", (mx0, P.TOP, mz0 + 668), 0, "0x00010000", note="into the windmill")
a.obj("MODEL_CASTLE_WOODEN_DOOR", "bhvDoorWarp", (mx0 + 462, P.TOP + 1180, mz0), 90, "0x00020000", note="from the gallery into the windmill")
print("maze: gate between", GATE, "way", {k: v for k, v in sorted(dist(maze_open, (5, 5)).items())})


def way(start, goal):
    """Cells from start to goal, for tests and notes."""
    from_, todo = {start: None}, [start]
    for c in todo:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = (c[0] + dx, c[1] + dz)
            if frozenset((c, k)) in maze_open and k not in from_:
                from_[k] = c
                todo.append(k)
    out = [goal]
    while from_[out[-1]]:
        out.append(from_[out[-1]])
    return out[::-1]


if "--maze" in sys.argv:
    print("WAY heart", way((5, 5), (2, 2)))
    print("WAY switch", way((5, 5), SWITCH))
    print("WAY exit", way((5, 5), (6, 0)))
    for r in range(N):
        print("MAZE", "+" + "+".join("  " if frozenset(((c, r - 1), (c, r))) in maze_open else "--" for c in range(N)) + "+")
        print("MAZE", "".join((" " if frozenset(((c - 1, r), (c, r))) in maze_open else "|") + ("S " if (c, r) == SWITCH else "  ") for c in range(N)) + (" " if frozenset(((N - 1, r), (N, r))) in maze_open else "|"))
    print("MAZE", "+" + "+".join("  " if frozenset(((c, N - 1), (c, N))) in maze_open else "--" for c in range(N)) + "+")
