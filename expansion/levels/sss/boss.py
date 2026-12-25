"""The burnt bully: a sandwich biscuit that was in the oven for too long. Three bodies, one for each bath in the hot fudge, and a foot.

They stand at (0, 0, 0) and look along +z. How he moves is in levels/sss/objects.c; the feet are objects of their own, so that they can walk."""
import math

import candy
from shapes import *

MID = 152                               # height of his middle
R = 120                                 # radius of the biscuits
N = 28                                  # scallops of the rim, in and out


def biscuit_body():
    """Two biscuits with jam and cream between them, axis along z."""
    def at(k, r, z):
        r *= 1 if r < 108 or k % 2 else .945                                  # scalloped
        t = TAU * k / N
        return r * math.sin(t), r * math.cos(t), z
    m = Mesh()
    prof = [(110, 26), (121, 36), (121, 56), (102, 70)]
    for s in (1, -1):
        v = 0.0
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            l = math.hypot(r1 - r0, z1 - z0) / 150
            for k in range(N):
                t = TAU * (k + .5) / N
                m += facing([at(k, r0, z0 * s), at(k + 1, r0, z0 * s), at(k + 1, r1, z1 * s), at(k, r1, z1 * s)],
                            (math.sin(t) * (z1 - z0), math.cos(t) * (z1 - z0), s * (r0 - r1)), mat="ember", smooth=True,
                            uv=[(k * 5 / N, v), ((k + 1) * 5 / N, v), ((k + 1) * 5 / N, v + l), (k * 5 / N, v + l)])
            v += l
        for k in range(N):
            q = [at(k, 102, 70 * s), at(k + 1, 102, 70 * s), (0, 0, 73 * s)]
            m += facing(q, (0, 0, s), mat="boss_face", smooth=True, uv=[(.5 + s * p[0] / 212, .5 + p[1] / 212) for p in q])
    for r, z0, z1, mt in ((106, -27, -8, "cream"), (108, -8, 8, "jam"), (106, 8, 27, "cream")):
        for k in range(N):
            t = TAU * (k + .5) / N
            m += facing([at(k, r, z0), at(k + 1, r, z0), at(k + 1, r, z1), at(k, r, z1)], (math.sin(t), math.cos(t), 0), mat=mt, smooth=True)
    return m


def horn(side, bitten):
    """Tip of a wafer cone; somebody has already tried one of them."""
    h = 74 if bitten else 118
    r = lambda y: 34 * (1 - y / 124)
    m = spun([(r(0), 0), (r(h * .5), h * .5), (r(h), h)], 8, "waffle", 105)
    for f in m.faces:
        f.uv = [(u * 2.8, v * 2.8) for u, v in f.uv]                           # small waffles for a small cone
    if bitten:
        m = m.warp(lambda p: (p[0], p[1] - (12 if p[0] * side < 0 and p[1] > h - 1 else 0), p[2]))
        m += disc(0, h - 6, 0, r(h) - 1, 8, "crumb_in")
    return m.rot_z(-side * 34).move(side * 74, 88, 0)


def face(stage):
    m = Mesh()
    for s in (-1, 1):
        m += sphere(0, 0, 0, 27, 10, 6, "boss_eye").scale(1, 1.22, .55).move(s * 33, 24, 72)
        m += sphere(0, 0, 0, 11.5, 8, 5, "dark").scale(1, 1.25, .6).move(s * 27, 21, 85)
        m += sphere(0, 0, 0, 3.6, 6, 4, "boss_glint").move(s * 27 + 4, 28, 91.5)
        brow = tube([(-34, 6, 0), (-12, 1, 5), (14, -3, 5), (33, -2, 0)], 9.5, 6, "boss_icing", scales=[.75, 1.1, 1.15, .7])       # piped on, and cross
        m += (brow if s > 0 else brow.warp(lambda p: (-p[0], p[1], p[2])).flip()).rot_z(s * 27).move(s * 35, 58, 80)
    # a grin full of sugar teeth
    top_ = [(-52, -22), (-26, -30), (0, -33), (26, -30), (52, -22)]
    low = [(40, -46), (16, -58), (-16, -58), (-40, -46)]
    m += facing([(x, y, 74.5) for x, y in top_ + low], (0, 0, 1), mat="dark")
    for x, y, h, d in ((-36, -26.5, 17, 1), (-12, -31.5, 15, 1), (12, -31.5, 15, 1), (36, -26.5, 17, 1), (-24, -54, 14, -1), (0, -58.5, 13, -1), (24, -54, 14, -1)):
        if stage and (x, d) == (12, 1):
            continue                                                           # one falls out with the first bath
        tip = (x, y - h * d, 78)
        a, b = (x - 10.5, y, 75), (x + 10.5, y, 75)
        m += facing([a, b, tip], (0, 0, 1), mat="boss_icing") + facing([a, (x, y, 80), tip], (-1, 0, .8), mat="boss_icing") + facing([b, (x, y, 80), tip], (1, 0, .8), mat="boss_icing")
    return m


def fudge_coat(half, front, back, seed):
    """What is left of a bath: fudge over his head, dripping down in front and behind. half: how far round (degrees)."""
    import random
    from world import cap
    rng = random.Random(seed)
    m = Mesh()
    for s, (lo, hi) in ((1, front), (-1, back)):
        us, lim = [], []
        n = max(4, round(half / 13))
        for i in range(n):
            L = rng.uniform(lo, hi)
            for k, f in ((0, .45), (.3, .9), (.5, 1), (.7, .9)):
                us.append(-half + (i + k) * 2 * half / n)
                lim.append(70 + (L - 0) * f)
        us.append(half)
        lim.append(76)

        def fn(u, v, d):
            t = math.radians(u)
            rr, z = (R + 1 + d * .5, v) if v < 62 else (R - 4 - (v - 62) + d * .2, 66 + min(8, (v - 62) * .5) + d * .5)
            return rr * math.sin(t), rr * math.cos(t), z * s
        m += cap(fn, us if s > 0 else [-u for u in us], lim, 5, "boss_fudge", 15)
    return m


def build(L):
    L.material("ember", tex=candy.ember(), tile=1, collide=False, tint=(1.35, 1.25, 1.2))
    L.material("boss_face", tex=candy.boss_face(), tile=1, collide=False, tint=(1.12, 1.08, 1.05))
    L.material("boss_eye", tint=(1.0, .97, .90), collide=False)
    L.material("boss_glint", tint=(1, 1, 1), shade=False, collide=False)
    L.material("boss_icing", tint=(1.0, .94, .93), collide=False)
    L.material("boss_foot", tex=candy.gloss("#6a3416", "#ffe0b8", "#3a180a"), envmap=True, collide=False)
    L.material("boss_fudge", tex=candy.gloss("#7a3410", "#ffd890", "#3a1406"), envmap=True, collide=False)
    for i in range(3):
        b = L.model("boss" + str(i), cull=900, shadow=(1, 170, 240))
        up = lambda m: m.move(0, MID, 0)
        b.add("biscuit", up(biscuit_body()), col=False)
        b.add("face", up(face(i)), col=False)
        b.add("horns", up(horn(-1, True) + horn(1, i == 2)), col=False)
        if i:
            b.add("fudge", up(fudge_coat((58, 104)[i - 1], ((6, 26), (10, 42))[i - 1], ((14, 60), (40, 110))[i - 1], 4 + i)), col=False)
    foot = L.model("boss_foot", cull=300, shadow=(1, 120, 90))
    foot.add("button", lathe([(43, 0), (49, 10), (44, 30), (27, 44), (0, 49)], 10, "boss_foot").scale(1, 1, 1.28).move(0, 0, 8), col=False)
