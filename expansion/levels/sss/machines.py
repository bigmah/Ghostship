"""The things that move: models with their collision, around (0, 0, 0). Their behaviors are in levels/sss/objects.c."""
from shapes import *


def fit_disc(r, y, mat, n=12, start=0.0):
    pts = [(x, y, z) for x, z in circle(0, 0, r, n, start=start)]
    return facing(pts, (0, 1, 0), mat=mat, uv=[(.5 + p[0] / r / 2, .5 - p[2] / r / 2) for p in pts])


def solid_disc(r, y0, y1, mat, n=12):
    return prism(circle(0, 0, r, n), y0, y1, mat)


def raft_mesh(r=215, h=52, n=12):
    return fit_disc(r - 14, h, "cookie", n) + lathe([(r - 30, 0), (r, h * .45), (r - 14, h)], n, "biscuit_side") + \
        disc(0, 0, 0, r - 30, n, "biscuit_side").flip()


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

    raft = L.model("raft", cull=600)
    raft.add("cookie", raft_mesh(), col=False)
    raft.collision("solid", solid_disc(210, 0, 52, None, 10), "SURFACE_NOT_SLIPPERY")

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

    jaw = L.model("jawbreaker", cull=500, lit=True)
    ball = Mesh()
    for i in range(8):
        a0, a1 = -90 + 22.5 * i, -90 + 22.5 * (i + 1)
        ball += sphere(0, 0, 0, 200, 12, 1, f"jaw{(0, 1, 2, 1, 3, 1, 4, 0)[i]}", lo=a0, hi=a1)
    jaw.add("ball", ball)

    bump = L.model("bumper", cull=500)
    bump.add("drop", gumdrop(0, 0, 0, 150, "gum_y", 9), col=False)
    bump.collision("solid", solid_disc(150, -20, 150, None, 8))
