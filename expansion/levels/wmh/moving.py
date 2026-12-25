"""What moves in Windmill Hollow: machines, animals, things that burst. Every function returns (picture, collision) around the point the object
turns or hangs on. props.py has the things that stand still and the gears."""
import math
import random

from props import *  # noqa: F401,F403
from props import Mesh, TAU, lerp, beam, lathe, box, cbox, cylinder, cone, disc, sphere, circle, cylinder, bevel_box

SAIL_R = 1240
OUTER, INNER = 1060, 500      # where the boards hang: on two arms far out, on the other two near the hub
DROP = 240                    # a board's top lies this far below its pin


def sails():
    """Hub at the origin, arms in the x/y plane, facing +z; arm k points to 90 + 90 k degrees. Every arm carries canvas on one half only: the
    other half is furled, there hangs a board. Without collision: Mario jumps between the arms."""
    m = Mesh()
    r = SAIL_R
    for k in range(4):
        far = k % 2 == 0                  # arms 0 and 2 carry their board far out
        y0, y1 = (240, 770) if far else (790, r - 20)
        arm = box(-26, 60, -22, 26, r, 22, "beam")
        tilt = lambda x: -14 - (x - 26) * .20
        cloth = Mesh()
        for i in range(2):
            a, b = lerp(y0, y1, i / 2), lerp(y0, y1, (i + 1) / 2)
            cloth.face((26, a, tilt(26)), (330, a, tilt(330)), (330, b, tilt(330)), (26, b, tilt(26)), mat="sailcloth", uv=[(0, a), (1, a), (1, b), (0, b)])
        arm += cloth.two_sided()
        ya, yb = y0 - 10, y1 + 10
        for y in (ya, yb):
            arm += beam((-150, y, 0), (330, y, -20), 20, "beam", caps=True)
        arm += beam((-150, ya, 0), (-150, yb, 0), 20, "beam")
        arm += Mesh().face((-150, ya, 0), (-26, ya, 0), (-26, yb, 0), (-150, yb, 0), mat="lattice").two_sided()
        # the furled canvas, tied to the bare half of the arm, and rungs
        f0, f1 = (810, r - 40) if far else (170, 760)
        roll = lathe([(16, f0), (44, f0 + 30), (36, (f0 + f1) / 2 - 60), (46, (f0 + f1) / 2), (36, (f0 + f1) / 2 + 60), (44, f1 - 30), (16, f1)], 6, "canvas", smooth=True)
        arm += roll.move(58, 0, -26)
        for i in range(4):
            y = lerp(f0 + 30, f1 - 30, i / 3)
            arm += beam((-84, y, 0), (104, y, -10), 16, "darkwood", caps=True)
        m += arm.rot_z(90 * k)
    m += cylinder(0, 0, 0, 120, 90, 12, {"top": "red", "side": "beam"}).rot_x(90).move(0, 0, -40)
    m += cone(0, 0, 0, 86, 110, 12, "red").rot_x(90).move(0, 0, 48)
    return m, Mesh()


def sail_board(w=500, d=280, drop=DROP):
    """Hangs level from a pin on a sail arm: the pin is the origin. A little yoke over the pin holds the bell."""
    m = box(-w / 2, -drop - 34, -d / 2, w / 2, -drop, d / 2, {"top": "deck", "side": "beam", "bottom": "dark"})
    for s in (-1, 1):
        for z in (-d / 2 + 16, d / 2 - 16):
            m += beam((s * (w / 2 - 20), -drop, z), (s * 14, -4, z * .55), 17, "darkwood")
        m += beam((s * 62, -14, 0), (s * 62, 118, 0), 20, "beam")
    m += beam((-86, 124, 0), (86, 124, 0), 26, "red", caps=True)
    m += beam((-86, -6, 0), (86, -6, 0), 26, "beam", caps=True)
    m += cylinder(0, 0, 0, 24, 300, 8, "iron").rot_x(90).move(0, 0, -178)
    return m, box(-w / 2, -drop - 34, -d / 2, w / 2, -drop, d / 2, "deck")


def bell(r=46):
    """Cow bell, hanging from the origin."""
    m = lathe([(r * 1.02, -r * 1.9), (r * 1.1, -r * 1.75), (r * .86, -r * 1.3), (r * .66, -r * .55), (r * .34, -r * .22), (0, -r * .18)], 10, "brass_bell", smooth=True)
    m += disc(0, -r * 1.86, 0, r * 1.0, 10, "dark").flip() + sphere(0, -r * 1.92, 0, r * .28, 6, 4, "iron") + cbox(0, -r * .24, 0, 12, r * .3, 12, "iron")
    return m, Mesh()


# -- the water wheel: a rim with paddles, and eight boards on brackets outside of it, which stay level
RIM, PINS, HANG = 640, 740, 70


def water_wheel(w=250):
    """Axis along x, centre at the origin."""
    m = Mesh()
    r = RIM
    for s in (-1, 1):
        x = s * (w / 2 - 16)
        m += lathe([(r * .84, -15), (r, -15), (r, 15), (r * .84, 15), (r * .84, -15)], 24, "beam", smooth=False).rot_z(-90).move(x, 0, 0)
        for k in range(8):
            m += beam((0, 0, 0), (0, r * .86, 0), 40, "darkwood", 26, (0, 0, 1)).rot_x(45 * k).move(x, 0, 0)
            m += beam((0, r * .9, 0), (0, PINS + 14, 0), 34, "beam", 24, (0, 0, 1), caps=True).rot_x(45 * k).move(x, 0, 0)
            m += cylinder(0, 0, 0, 22, 60, 6, "iron").rot_z(-90).rot_x(0).move(x + (6 if s > 0 else -66), PINS, 0).rot_x(45 * k)
    for k in range(16):
        m += box(-w / 2 + 30, r * .60, -11, w / 2 - 30, r * .97, 11, "planks").rot_x(22.5 * k + 11.25)
    m += cylinder(0, 0, 0, 64, 570, 10, {"top": "endgrain", "side": "bark"}).rot_z(-90).move(-250, 0, 0)
    return m, Mesh()


def wheel_board(w=360, d=230):
    """One of the boards: its pin is the origin, the top lies HANG below. Only its top is solid, so that it lifts what swims over it and never
    presses anything against the river bed."""
    m = box(-w / 2, -HANG - 28, -d / 2, w / 2, -HANG, d / 2, {"top": "deck", "side": "beam", "bottom": "dark"})
    for s in (-1, 1):
        x = s * (w / 2 - 12)
        for z in (-d / 2 + 14, d / 2 - 14):
            m += beam((x, -HANG, z), (x, 6, 0), 18, "darkwood")
        m += beam((x, -HANG + 6, -d / 2 + 8), (x, -HANG + 6, d / 2 - 8), 14, "darkwood")
    col = Mesh().face((-w / 2, -HANG, d / 2), (w / 2, -HANG, d / 2), (w / 2, -HANG, -d / 2), (-w / 2, -HANG, -d / 2), mat="deck")
    return m, col


# -- the balloon
def balloon_door(b=190, h=84, t=20):
    """The fourth wall of the basket: slides up when it starts."""
    m = box(-b + t, 0, -t, b - t, h - 12, 0, "wicker") + beam((-b + t, h - 6, -t / 2), (b - t, h - 6, -t / 2), 24, "red", caps=True)
    return m, Mesh()


def balloon_shut(b=190, h=120, t=20):
    """Collision of the basket while it flies: closed all round, a little higher than it looks."""
    H_ = h + 50
    return (box(-b, -26, -b, b, 0, b, "wood") + box(-b, 0, -b, b, H_, -b + t, "wicker") + box(-b, 0, b - t, b, H_, b, "wicker")
            + box(-b, 0, -b + t, -b + t, H_, b - t, "wicker") + box(b - t, 0, -b + t, b, H_, b - t, "wicker"))


def pilot():
    """He is, in fact, an old hat: a top hat on a peg."""
    m = lathe([(78, 0), (82, 6), (78, 12), (46, 14)], 12, "hat", smooth=False) + lathe([(46, 12), (45, 34)], 12, "red", smooth=True)
    m += lathe([(45, 34), (42, 70), (50, 104), (0, 104)], 12, "hat", smooth=False) + disc(0, 1, 0, 78, 12, "hat").flip()
    return m, Mesh()


def flame():
    q = Mesh()
    for a in (0, 60, 120):
        q += Mesh().face((-46, 0, 0), (46, 0, 0), (46, 190, 0), (-46, 190, 0), mat="burner", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]).rot_y(a)
    return q, Mesh()


# -- the patch: a pumpkin with a lodger
DOOR = -46          # degrees: the lodger's door looks to the middle of the patch


def big_pumpkin(r=400):
    """The lodger has made himself at home: a gnawed door, two windows, a stovepipe."""
    m = pumpkin(0, -20, 0, r, 20)
    h = Mesh()
    n, y0, z0, z1 = 14, 106, r * .62, r * 1.02
    gnaw = [1 + .10 * math.sin(i * 2.4) + .06 * math.sin(i * 5.1) for i in range(n)]
    ring_ = lambda rad, z, k=1: [(rad * (1 + (gnaw[i] - 1) * k) * math.sin(TAU * i / n), max(4, y0 + rad * (1 + (gnaw[i] - 1) * k) * math.cos(TAU * i / n)), z) for i in range(n)]
    rows = [(ring_(126, z0), "pumpkin_dark"), (ring_(116, z1 - 10), "pumpkin_flesh"), (ring_(94, z1), "pumpkin_flesh"), (ring_(84, z1 - 9), None)]
    for (p, mat), (q, _) in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            h.face(p[i], q[i], q[j], p[j], mat=mat)
    h.face(*rows[-1][0][::-1], mat="lodge_dark")
    if polygon_normal(h.faces[-1].pts)[2] < 0:
        h = h.flip()
    for s in (-1, 1):
        h += round_pane("round_window", 0, 262, 46, r * .985, 14, 15, "pumpkin_dark", r * .90).rot_y(s * 40)
    h += tube([(70, r * .98, -90), (70, r * 1.42, -90), (104, r * 1.52, -90), (104, r * 1.78, -90)], 27, 8, "iron") + cone(104, r * 1.80, -90, 50, 36, 8, "iron")
    m += h.rot_y(DOOR)
    m += pumpkin(150, r * 1.235, 60, 26, 0, ribs=6, rows=3, stem=False)  # a stolen one, on the roof
    return m, pumpkin_hull(0, -20, 0, r)


def shell(r=400, squash=.76, n=16):
    """What is left of it: the lower half with a ragged edge, dark inside."""
    ry = r * squash
    m = Mesh()
    rows = [-72, -40, -8]
    rag = [.0, .34, .10, .42, .16, .30, .02, .38, .12, .26, .44, .08, .34, .0, .30, .18]
    P = [[(r * math.cos(math.radians(a)) * (1 if i % 2 else .88) * math.sin(TAU * i / n), ry * math.sin(math.radians(a)), r * math.cos(math.radians(a)) * (1 if i % 2 else .88) * math.cos(TAU * i / n)) for i in range(n)] for a in rows]
    P.append([(p[0] * (1.02 - rag[i] * .3), ry * rag[i] + 8, p[2] * (1.02 - rag[i] * .3)) for i, p in enumerate(P[-1])])
    inner = [[(p[0] * .86, p[1] + (18 if j == 0 else 0), p[2] * .86) for p in row] for j, row in enumerate(P)]
    for j in range(len(P) - 1):
        for i in range(n):
            q = (i + 1) % n
            u0, u1 = (0, .5) if i % 2 == 0 else (.5, 1)
            v0, v1 = j / 4, (j + 1) / 4
            m.face(P[j][i], P[j][q], P[j + 1][q], P[j + 1][i], mat="pumpkin", uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)], smooth=True)
            m.face(inner[j][q], inner[j][i], inner[j + 1][i], inner[j + 1][q], mat="pumpkin_flesh", smooth=True)
    for i in range(n):
        q = (i + 1) % n
        m.face(P[-1][i], P[-1][q], inner[-1][q], inner[-1][i], mat="pumpkin_flesh")
    m.face(*inner[0], mat="pumpkin_flesh")
    lift = ry * .9 - 20
    col = lathe([(r * .95, -40), (r * .95, 120), (r * .62, 120), (r * .55, 20)], 8, "wood", smooth=False) + disc(0, 20, 0, r * .55, 8, "wood")
    return m.move(0, lift, 0), col


def chunk(s=70):
    """A piece of pumpkin that flies."""
    m = Mesh()
    a, b, c, d = (-s, 0, -s * .7), (s * .9, 0, -s * .5), (s * .5, s * .2, s * .9), (-s * .6, s * .25, s * .7)
    lift = lambda p: (p[0] * .8, p[1] + s * .55, p[2] * .8)
    m.face(d, c, b, a, mat="pumpkin_flesh")
    m.face(*[lift(p) for p in (d, c, b, a)][::1], mat="pumpkin_dark")
    q = [a, b, c, d]
    for i in range(4):
        p0, p1 = q[i], q[(i + 1) % 4]
        m.face(p0, p1, lift(p1), lift(p0), mat="pumpkin_dark")
    return m, Mesh()


# -- animals
def crow(up):
    """A crow, looking to +z, wings up or down. Lands with its feet on y = 0."""
    m = Mesh()
    body = sphere(0, 0, 0, 1, 8, 5, "crow").scale(26, 25, 44).rot_x(-18).move(0, 38, 0)
    m += body + sphere(0, 66, 36, 21, 8, 5, "crow")
    m += cone(0, 0, 0, 9, 34, 4, "beak", smooth=False).rot_x(90).move(0, 63, 52)
    for s in (-1, 1):
        m += cbox(s * 9, 70, 50, 7, 8, 7, "white")
        m += beam((s * 9, 22, 0), (s * 10, 0, 6), 5, "beak")
        root, back = (s * 18, 50, 20), (s * 18, 46, -22)
        tip = [(s * 118, 96, 6), (s * 104, 88, -34)] if up else [(s * 104, 14, 2), (s * 92, 8, -36)]
        w = Mesh().face(root, tip[0], tip[1], back, mat="crow_wing")
        m += w.two_sided()
    m += Mesh().face((-16, 40, -34), (16, 40, -34), (24, 34, -84), (-24, 34, -84), mat="crow_wing").two_sided()
    return m, Mesh()


def straw_tuft(s=40):
    return Mesh().face((-s, 0, s * .4), (s, 0, s * .4), (s * .8, 0, -s * .4), (-s * .8, 0, -s * .4), mat="straw_plain").two_sided(), Mesh()


# -- inside the mill
def lift(w=250):
    """The miller's lift: a red pallet; its rope is a model of its own, 1000 long, that gets shorter."""
    m = cbox(0, -34, 0, w, 34, w, {"top": "deck", "side": "red", "bottom": "dark"})
    a = w / 2 - 12
    for x in (-a, a):
        for z in (-a, a):
            m += beam((x, 0, z), (0, 330, 0), 9, "rope")
    m += cbox(0, 306, 0, 44, 44, 44, "iron")
    return m, cbox(0, -34, 0, w, 34, w, "deck")


def lift_rope():
    return beam((0, 0, 0), (0, 1000, 0), 14, "rope"), Mesh()


# -- small life (garden.c)
def eyes():
    """Two of them, in the dark. Facing +z."""
    m = Mesh()
    for s in (-1, 1):
        for r, z, mat in ((21, 0, "eye"), (9, 2, "black")):
            m.face(*[(s * 27 + r * math.sin(-TAU * i / 8) * .82 + (3 if mat == "black" else 0), r * math.cos(TAU * i / 8), z) for i in range(8)][::-1], mat=mat)
    if polygon_normal(m.faces[0].pts)[2] < 0:
        m = m.flip()
    return m, Mesh()


def apple(r=24):
    m = lathe([(r * .30, 2), (r * .86, r * .55), (r, r * 1.15), (r * .72, r * 1.75), (r * .16, r * 1.62)], 7, "red", smooth=True)
    m += beam((0, r * 1.55, 0), (5, r * 2.25, 3), 5, "bark") + Mesh().face((2, r * 1.9, 0), (22, r * 2.2, 8), (30, r * 2.0, -4), (12, r * 1.8, -8), mat="stem").two_sided()
    return m, Mesh()


def stage_gate(w=404, h=112):
    """A bar with a warning: the edge of the landing stage while the balloon is away."""
    m = Mesh()
    for y in (34, 86):
        m += beam((-w / 2, y, 0), (w / 2, y, 0), 20, "red", caps=True)
    for k in range(5):
        x = -w / 2 + 30 + k * (w - 60) / 4
        m += box(x - 11, 0, -7, x + 11, h, 7, "white", skip=("bottom",))
    return m, box(-w / 2, -20, -12, w / 2, h + 60, 12, "wood", skip=("bottom",))
