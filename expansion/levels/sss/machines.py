"""The things that move: models with their collision, around (0, 0, 0). Their behaviors are in levels/sss/objects.c."""
import math

import candy
from shapes import *


def fit_disc(r, y, mat, n=12, start=0.0):
    pts = [(x, y, z) for x, z in circle(0, 0, r, n, start=start)]
    return facing(pts, (0, 1, 0), mat=mat, uv=[(.5 + p[0] / r / 2, .5 - p[2] / r / 2) for p in pts])


def solid_disc(r, y0, y1, mat, n=12):
    return prism(circle(0, 0, r, n), y0, y1, mat)


def raft_mesh(r=215, h=52, n=12, top="cookie"):
    return fit_disc(r - 14, h, top, n) + lathe([(r - 30, 0), (r, h * .45), (r - 14, h)], n, "biscuit_side") + \
        disc(0, 0, 0, r - 30, n, "biscuit_side").flip()


def raft_bit(r=215, h=52):
    """A quarter of the raft; its tip lies in the middle of the cookie."""
    rim = [(r * math.sin(math.radians(a)), r * math.cos(math.radians(a))) for a in range(0, 91, 15)]
    f = lambda p, k, y: (p[0] * k, y, p[1] * k)
    top = [(0, h, 0)] + [f(p, (r - 14) / r, h) for p in rim]
    m = facing(top, (0, 1, 0), mat="cookie_crack", uv=[(.5 + p[0] / r / 2, .5 - p[2] / r / 2) for p in top])
    m += facing([(0, 0, 0)] + [f(p, (r - 30) / r, 0) for p in rim], (0, -1, 0), mat="biscuit_side")
    for p, q in zip(rim, rim[1:]):
        out = (p[0] + q[0], 0, p[1] + q[1])
        m += facing([f(p, (r - 30) / r, 0), f(q, (r - 30) / r, 0), f(q, 1, h * .45), f(p, 1, h * .45)], out, mat="biscuit_side")
        m += facing([f(p, 1, h * .45), f(q, 1, h * .45), f(q, (r - 14) / r, h), f(p, (r - 14) / r, h)], out, mat="biscuit_side")
    for p, d in ((rim[0], (-1, 0, 0)), (rim[-1], (0, 0, -1))):
        m += facing([(0, 0, 0), f(p, (r - 30) / r, 0), f(p, 1, h * .45), f(p, (r - 14) / r, h), (0, h, 0)], d, mat="crumb_in")
    return m


def shard_mesh(s=70):
    """A splinter of the jawbreaker: a piece of its shell with all its colours."""
    m = Mesh()
    cone_ = [(s * .62 * math.sin(math.radians(a)), s * .55 * math.cos(math.radians(a))) for a in (10, 95, 170, 260, 320)]
    for k, (y0, y1) in enumerate(((0, .3), (.3, .55), (.55, 1))):
        for p, q in zip(cone_, cone_[1:] + cone_[:1]):
            f = lambda p, y: (p[0] * (1 - y * .92), y * s * 1.7, p[1] * (1 - y * .92))
            m += facing([f(p, y0), f(q, y0), f(q, y1), f(p, y1)], (p[0] + q[0], 0, p[1] + q[1]), mat=("jaw0", "jaw1", "jaw2")[k])
    return m + facing([(p[0], 0, p[1]) for p in cone_], (0, -1, 0), mat="jaw3")


def mint_mesh(r=235, h=64, n=12):
    m = fit_disc(r - 16, h, "mintdisc", n)
    for i in range(n):
        m += lathe([(r - 30, 0), (r, h * .3), (r, h * .7), (r - 16, h)], 1, "red" if i % 2 else "white", arc=360 / n, start=360 / n * i)
    return m + disc(0, 0, 0, r - 30, n, "white").flip()


def jelly_mesh(r=235, h=200):
    m, n = Mesh(), 10
    prof = [(1.0, 0), (.97, .22), (.84, .78), (.72, 1.0), (0, 1.0)]
    for i in range(n * 2):
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            q = []
            for rr, yy, k in ((r0, y0, i), (r0, y0, i + 1), (r1, y1, i + 1), (r1, y1, i)):
                rib = 1.0 if k % 2 == 0 or yy >= .99 else .86
                p = pol(0, 0, rr * r * rib, 180 * k / n, yy * h)
                if not q or length((p[0] - q[-1][0], p[1] - q[-1][1], p[2] - q[-1][2])) > .5:
                    q.append(p)
            if len(q) > 2:
                m.face(*q, mat="jelly_top" if y0 >= .99 else "jelly", smooth=True)
    return m


def build(L):
    L.material("red", tint=(.92, .12, .22))
    L.material("jelly", tex="jelly", tile=240, layer="transparent", alpha=.80)
    L.material("jelly_top", tex="jelly", tile=240, layer="transparent", alpha=.92)
    L.material("wax", tex="cane", tile=(200, 260), tint=(1.5, 1.36, 1.42))
    L.material("flame", shade=False, collide=False)
    for i, c in enumerate(((1, .32, .50), (1, .96, .90), (.25, .72, .95), (1, .84, .25), (.55, .85, .35))):
        L.material(f"jaw{i}", tint=c)

    L.material("cookie_crack", tex=candy.cracked(candy.cookie()), fit=True, surface="SURFACE_NOT_SLIPPERY")
    L.material("glass", tex=candy.glass(), tile=(377, 252), layer="transparent", alpha=.42, two_sided=True, shade=False, collide=False)
    L.material("crumb_in", tint=(.80, .55, .30), collide=False)
    L.material("bubble", tex=candy.gloss("#5a2a12", "#ffe2c0", "#30120a"), envmap=True, collide=False)

    raft = L.model("raft", cull=600)
    raft.add("cookie", raft_mesh(), col=False)
    raft.collision("solid", solid_disc(210, 0, 52, None, 10), "SURFACE_NOT_SLIPPERY")

    L.model("raft_cracked", cull=600).add("cookie", raft_mesh(top="cookie_crack"), col=False)
    L.model("raft_bit", cull=400).add("bit", raft_bit(), col=False)
    L.model("shard", cull=300, lit=True).add("shard", shard_mesh(), col=False)
    L.model("bubble", cull=300, lit=True).add("bubble", lathe([(100, 0), (96, 34), (78, 66), (44, 90), (0, 100)], 9, "bubble"), col=False)

    mint = L.model("mint", cull=600)
    mint.add("disc", mint_mesh(), col=False)
    mint.collision("solid", solid_disc(228, 0, 64, None, 10), "SURFACE_NOT_SLIPPERY")

    candle = L.model("candle", cull=800)
    body = lathe([(124, -10), (124, 262), (108, 280)], 12, "wax") + ring(0, 280, 0, 60, 108, 12, "cream") + \
        lathe([(60, 280), (0, 268)], 12, "cream") + cylinder(0, 262, 0, 11, 62, 5, "dark", bottom=False)
    body += drips(arc_path(0, 0, 108, 0, 360, 30), 282, "drip_white", pitch=130, short=26, long=(60, 130), thick=26, seed=3, closed=True)
    body += shell_border(0, 0, 112, 0, 0, 360, "piping_pink", size=44, step=30)
    candle.add("wax", body, col=False)
    candle.collision("solid", solid_disc(128, -10, 280, None, 10))

    flame = L.model("flame", cull=500)
    tear = lathe([(0, 0), (40, 44), (50, 88), (30, 158), (0, 232)], 7, "flame")
    cols = [(0, (.35, .45, 1.0)), (44, (1.0, .45, .10)), (88, (1.0, .66, .12)), (158, (1.0, .90, .30)), (232, (1.0, 1.0, .80))]
    flame.add("tear", tear.paint(col=lambda p: min(cols, key=lambda c: abs(c[0] - p[1]))[1]), col=False)

    jelly = L.model("jelly", cull=700)
    jelly.add("mould", jelly_mesh(), col=False)
    jelly.collision("solid", solid_disc(212, 0, 200, None, 10))

    jaw = L.model("jawbreaker", cull=500, lit=True, shadow=(1, 150, 300))
    ball = Mesh()
    for i in range(8):
        a0, a1 = -90 + 22.5 * i, -90 + 22.5 * (i + 1)
        ball += sphere(0, 0, 0, 170, 12, 1, f"jaw{(0, 1, 2, 1, 3, 1, 4, 0)[i]}", lo=a0, hi=a1)
    jaw.add("ball", ball, col=False)

    # sugar bell, hanging from (0, 0, 0): white until it has been rung, then gold
    for name, mt, clap in (("bell", "pearl", "red"), ("bell_gold", "crown", "red")):
        b = lathe([(96, -206), (104, -196), (90, -172), (70, -122), (60, -76), (44, -48), (0, -38)], 12, [mt] * 6)
        b += lathe([(0, -90), (84, -198), (96, -206)], 12, "dark") + sphere(0, -204, 0, 25, 8, 5, clap)
        b += torus(0, -26, 0, 17, 6, 8, 4, "crown").rot_x(90).move(0, -26, -26) + lathe([(74, -132), (79, -128), (76, -118)], 12, "ic_pink")
        L.model(name, cull=400).add("bell", b, col=False)
    # glass dome over the star in the Swiss roll
    dome = L.model("dome", cull=400)
    dome.add("glass", lathe([(120, 0), (120, 132), (110, 186), (82, 226), (42, 246), (0, 252)], 14, "glass"), col=False)
    dome.add("foot", lathe([(126, 0), (128, 9), (119, 14)], 14, "crown") + sphere(0, 268, 0, 24, 8, 6, "cherry"), col=False)
    dome.collision("solid", solid_disc(128, 0, 250, None, 10), "SURFACE_NO_CAM_COLLISION")

    bump = L.model("bumper", cull=500)
    bump.add("drop", gumdrop(0, 0, 0, 150, "gum_y", 9), col=False)
