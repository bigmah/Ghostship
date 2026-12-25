"""Models of the things that move, and where they stand. levels/tbt/machines.c and foes.c bring them to life.

All of them face +z. Models are lit for the middle of the room."""
import math

from mesh import *  # noqa: F401,F403
from mesh import Mesh, TAU, lerp, norm, smoothstep
import art
import toys
import track
from room import BED_TOP, CASTLE, CHEST, HOUSE, PIANO, JACK, MOBILE, TEDDY, TOP, FRONT, RINGS, RUIN, TANK, front_mesh, gate_mesh, quilt_height, rim_boxes, ruin_mesh

SPACING = 640            # from the middle of one wagon to the next
WAGON_TOP = 200          # floor of a wagon above the rails
TRAIN_START = 26000      # distance on the track where the engine is when Mario comes in: on its way to the station

# -- dominoes -----------------------------------------------------------------------------------------------------
DOMINOES = 15
D_FIRST, D_LAST = 240, 1700        # heights
D_WIDTH, D_THICK, D_PITCH = 0.5, 0.15, 0.44   # as parts of the height; pitch: from one pivot to the next
D_END = (1840, 5700)              # the last one comes to rest on the rim of the toy chest: less than 30 degrees steep, or he could not jump there


def domino_chain():
    """[(x, z, yaw in degrees, height)]: pivots (middle of the lower front edge); each falls towards its yaw."""
    r = (D_LAST / D_FIRST) ** (1 / (DOMINOES - 1))
    h = [D_FIRST * r ** i for i in range(DOMINOES)]
    dist = [0.0]
    for i in range(DOMINOES - 1):
        dist.append(dist[-1] + D_PITCH * h[i])

    def curve(span, amp, n=400):
        return [(D_END[0] - span + span * i / n, D_END[1] - amp * (1 - math.cos(TAU * i / n))) for i in range(n + 1)]
    lo, hi = 0.0, 1500.0
    for _ in range(40):  # how far it swings so that the length comes out right
        amp = (lo + hi) / 2
        p = curve(3600, amp)
        l = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
        lo, hi = (amp, hi) if l < dist[-1] else (lo, amp)
    out, run, k = [], 0.0, 0
    for i, d in enumerate(dist):
        while k < len(p) - 2 and run + math.dist(p[k], p[k + 1]) < d:
            run += math.dist(p[k], p[k + 1])
            k += 1
        t = (d - run) / math.dist(p[k], p[k + 1])
        x, z = lerp(p[k], p[k + 1], min(1, t))
        yaw = math.degrees(math.atan2(p[k + 1][0] - p[k][0], p[k + 1][1] - p[k][1]))
        out.append((x, z, yaw, h[i]))
    return out


YOYOS = [(8000, -85), (9300, 85), (10600, 0)]   # under the bed: distance on the track, how far to the right of its middle

# -- models -------------------------------------------------------------------------------------------------------
def lamp(m, k=0.75):
    """The lantern's light, from above."""
    m.light(400, 3000, 900, (1.0, 0.80, 0.52), 9000, k)
    return m


def shell(x, y, z, w, h, d):
    """Collision of a box that rolls over Mario now and then: without an underside, so that it can't squash him."""
    return box(x - w / 2, y, z - d / 2, x + w / 2, y + h, z + d / 2, skip=("bottom",))


def wheels(y, xs, zs, r, color="red"):
    out = Mesh()
    for x in xs:
        for z in zs:
            w = cylinder(0, -20, 0, r, 40, 10, {"top": f"paint_{color}", "bottom": f"paint_{color}", "side": "paint_yellow"}, smooth=False).rot_z(90).move(x, y, z)
            out += w
    return out


def wagon(color, trim):
    out = bevel_box(0, 70, 0, 360, WAGON_TOP - 70, 560, 16, {"side": f"paint_{color}", "top": "shelf", "edge": f"paint_{trim}"})
    out += box(-150, 40, -230, 150, 72, 230, "oak_dark", skip=("top",))
    out += wheels(62, (-140, 140), (-170, 170), 62, trim)
    out += box(-26, 84, 280, 26, 116, 345, "black", skip=("back",)) + box(-26, 84, -345, 26, 116, -280, "black", skip=("front",))
    out += box(-85, 180, 270, 85, WAGON_TOP - 1, 325, "shelf", skip=("back",)) + box(-85, 180, -325, 85, WAGON_TOP - 1, -270, "shelf", skip=("front",))   # planks to the next one
    return out


def train(L):
    e = lamp(L.model("engine", cull=900))
    out = bevel_box(0, 70, 0, 350, 110, 620, 16, {"side": "paint_blue", "top": "paint_blue", "edge": "paint_yellow"})
    boiler = cylinder(0, -190, 0, 125, 400, 12, {"side": "paint_red", "top": "paint_yellow", "bottom": "paint_red"}).rot_x(90)
    out += boiler.move(0, 300, 110)
    for z in (-20, 130):
        out += lathe([(127, -14), (134, -10), (134, 10), (127, 14)], 12, "paint_yellow").rot_x(90).move(0, 300, z)
    out += sphere(0, 0, 0, 84, 8, 4, "paint_white", 40).rot_x(90).move(0, 300, 318)
    out += lathe([(44, 400), (52, 470), (92, 545), (92, 575), (60, 575)], 10, ["black", "black", "paint_yellow", "paint_yellow"], 0, 200)
    out += lathe([(34, 418), (52, 440), (40, 480), (0, 495)], 8, "brass", 0, 60)
    out += box(-165, 180, -300, 165, 300, -70, "paint_blue", skip=("bottom",))
    for x in (-150, 150):
        for z in (-285, -90):
            out += box(x - 15, 300, z - 15, x + 15, 490, z + 15, "paint_blue", skip=("top", "bottom"))
    out += bevel_box(0, 490, -190, 390, 46, 300, 18, "paint_green")
    out += box(-120, 180, -64, 120, 470, -58, "paint_blue", skip=())
    out += prism([(-170, 0), (170, 0), (0, 95)], 45, 165, "paint_yellow").move(0, 0, 310)
    out += wheels(62, (-140, 140), (170, 20), 62, "red") + wheels(84, (-150, 150), (-190,), 84, "red")
    out += box(-26, 84, -375, 26, 116, -310, "black", skip=("front",))
    e.add("engine", out, col=False)
    e.collision("col", shell(0, 0, -10, 350, 180, 640) + shell(0, 180, 110, 240, 245, 400) + shell(0, 180, -185, 330, 356, 240))
    for name, color, trim in (("wagon_a", "red", "yellow"), ("wagon_b", "yellow", "blue"), ("caboose", "green", "red")):
        m = lamp(L.model(name, cull=900))
        body = wagon(color, trim)
        col = shell(0, 0, 0, 360, WAGON_TOP, 640)   # the gaps between the wagons are closed: he would get stuck in them
        if name == "wagon_b":   # carries blocks: a step for higher jumps
            for z, y, ch, c in ((-130, 0, "GO", ["red", "green"]), (110, 0, "ABC", ["blue", "purple"]), (-120, 180, "star moon".split(), ["orange", "blue"])):
                body += toys.block(L, 180, ch, c, skip=("bottom",)).rot_y(z / 9).move(0, WAGON_TOP + y, z)
            col += shell(0, WAGON_TOP, -10, 190, 180, 430) + shell(0, WAGON_TOP + 180, -120, 180, 180, 180)
        if name == "caboose":
            body += box(-160, WAGON_TOP, -200, 160, 420, 200, {"side": "paint_green", "front": "paint_green"}, skip=("top", "bottom"))
            for x, yaw in ((-161, -90), (161, 90)):
                for z in (-95, 95):
                    body += picture(x, 325, z, 110, 110, "house_window", yaw=yaw)
            body += bevel_box(0, 420, 0, 390, 46, 470, 18, "paint_red") + cylinder(-90, 466, 110, 34, 70, 8, "black")
            col += shell(0, WAGON_TOP, 0, 320, 220, 400) + shell(0, 420, 0, 390, 46, 470)
        m.add("body", body, col=False)
        m.collision("col", col)


PIPS = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)],
        5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 6: [(-1, 1.1), (1, 1.1), (-1, 0), (1, 0), (-1, -1.1), (1, -1.1)]}
D_EDGES = ("red", "yellow", "green", "blue")      # one colour of edge per stone: so many steps can be told apart when they lie


def dominoes(L):
    """1000 high, pivot at the origin (lower front edge), standing at z -150..0: scale it by height / 1000."""
    d, w, h, b = 150, 250, 1000, 24
    faces = ((6, 1), (2, 5), (3, 4), (5, 2), (1, 6), (4, 3), (2, 2), (6, 5))      # upper and lower half, front and back in turn
    for k, edge in enumerate(D_EDGES):
        m = lamp(L.model(f"domino_{'abcd'[k]}", cull=1300))
        out = Mesh()
        for sd, halves in ((1, faces[k * 2]), (-1, faces[k * 2 + 1])):
            f = quad((-w + b, b, 0), (w - b, b, 0), (w - b, h - b, 0), (-w + b, h - b, 0), "domino")
            f += box(-w + 62, h / 2 - 8, 0, w - 62, h / 2 + 8, 4, "domino_groove", skip=("back",))
            for cy, n in zip((h * 0.745, h * 0.255), halves):
                for px, py in PIPS[n]:   # raised discs
                    f += lathe([(47, 0), (40, 7), (0, 7)], 10, f"paint_{art.CYCLE[(n - 1) % 6]}", smooth=False).rot_x(90).move(px * 118, cy + py * 118, 0)
            out += f if sd > 0 else f.rot_y(180).move(0, 0, -d)
        ring_ = [(-w, 0), (w, 0), (w, h), (-w, h)]
        inner = [(-w + b, b), (w - b, b), (w - b, h - b), (-w + b, h - b)]
        for i in range(4):
            j = (i + 1) % 4
            (xa, ya), (xb, yb), (ia, ja), (ib, jb) = ring_[i], ring_[j], inner[i], inner[j]
            out.face((xa, ya, -b), (xb, yb, -b), (ib, jb, 0), (ia, ja, 0), mat=f"paint_{edge}")
            out.face((xb, yb, -d + b), (xa, ya, -d + b), (ia, ja, -d), (ib, jb, -d), mat=f"paint_{edge}")
            out.face((xa, ya, -d + b), (xb, yb, -d + b), (xb, yb, -b), (xa, ya, -b), mat=f"paint_{edge}")
        m.add("tile", out, col=False)
        g = L.model(f"domino_{'abcd'[k]}_clear", cull=1300)     # shown instead when it stands between the camera and Mario
        g = lamp(g)
        g.add("tile", as_glass(out), col=False)
        if k == 0:    # standing
            m.collision("col", box(-w, 0, -d, w, h, 0))
        elif k < 3:  # falling or lying: no front, which would come down on Mario as a ceiling, no upper end, where he would slip. The back is the way up;
            #    b is only the upper half, because the lower one lies under the one before: of two floors the game would choose the wrong one
            m.collision("col", box(-w, 490 if k == 1 else 0, -d, w, h, 0, "domino_way", skip=("front", "top") if k == 2 else ("front", "top", "bottom")))


def jack(L):
    """The box is 600 wide and 540 high; lid at 540, hinge at the back; the clown sits inside, 700 high when it's out."""
    s, h = 300, 540
    m = lamp(L.model("jack_box", cull=900))
    out = Mesh()
    for i, c in enumerate(("red", "blue", "yellow", "green")):
        side = quad((-s, 0, s), (s, 0, s), (s, h, s), (-s, h, s), f"paint_{c}")
        side += quad((-s + 70, 70, s + 4), (s - 70, 70, s + 4), (s - 70, h - 60, s + 4), (-s + 70, h - 60, s + 4), art.letter(L, ("star", "J", "moon", "ball")[i], ("yellow", "red", "blue", "orange")[i]))
        side += quad((s - 40, h, s - 40), (-s + 40, h, s - 40), (-s + 40, 40, s - 40), (s - 40, 40, s - 40), "oak_dark").flip()
        side += quad((-s, h, s), (s, h, s), (s - 40, h, s - 40), (-s + 40, h, s - 40), "paint_white")
        out += side.rot_y(90 * i)
    out += quad((-s + 40, 40, s - 40), (s - 40, 40, s - 40), (s - 40, 40, -s + 40), (-s + 40, 40, -s + 40), "oak_dark")
    m.add("box", out, col=False)
    m.collision("col", box(-s, 0, -s, s, h, s, skip=("bottom",)))
    m = lamp(L.model("jack_lid", cull=900))   # origin: hinge, at (0, 540, -300) of the box
    m.add("lid", bevel_box(0, 0, s, 2 * s + 40, 50, 2 * s + 40, 18, {"side": "paint_white", "top": "paint_red", "edge": "paint_white"}) +
          picture_flat(art.letter(L, "star", "yellow"), 0, 52, s, 420) +
          quad((-s + 20, -1, 30), (s - 20, -1, 30), (s - 20, -1, 2 * s - 20), (-s + 20, -1, 2 * s - 20), "paint_red") + star_flat("plastic_yellow", 0, -5, s, 210).rot_z(180, 0, -5), col=False)
    m.collision("col", cbox(0, 0, s, 2 * s + 40, 50, 2 * s + 40))
    m = lamp(L.model("jack_crank", cull=400))   # turns about its x axis; at (320, 300, 0) of the box
    m.add("crank", cylinder(0, 0, 0, 22, 70, 8, "brass", smooth=False).rot_z(-90) + box(50, -14, -14, 74, 170, 14, "brass") + cylinder(0, 0, 0, 26, 110, 8, "paint_red", smooth=False).rot_z(-90).move(66, 158, 0), col=False)
    m = lamp(L.model("jack_clown", cull=900))
    c = Mesh()
    n = 5
    for i in range(n):   # bellows instead of a spring
        c += lathe([(110, i * 70), (165, i * 70 + 35), (110, i * 70 + 70)], 10, "cloth_yellow" if i % 2 else "cloth_blue", smooth=False)
    c += cone(0, 350, 0, 230, 90, 10, "cloth_white", smooth=False)
    c += sphere(0, 520, 0, 150, 10, 7, "paint_cream") + sphere(0, 510, 150, 42, 8, 5, "plastic_red")
    for sd in (-1, 1):
        c += sphere(sd * 58, 565, 122, 26, 6, 4, "black") + sphere(sd * 160, 540, -10, 70, 7, 4, "cloth_orange")
        c += sphere(sd * 82, 480, 112, 30, 6, 3, "plastic_pink")
    c += box(-60, 448, 118, 60, 462, 138, "plastic_red", skip=("back",))
    c += cone(0, 625, -10, 130, 260, 10, "cloth_purple", smooth=False) + sphere(0, 890, -10, 44, 7, 5, "cloth_yellow")
    m.add("clown", c, col=False)


def picture_flat(mat, x, y, z, size, yaw=0):
    s = size / 2
    return Mesh().face((-s, 0, s), (s, 0, s), (s, 0, -s), (-s, 0, -s), mat=mat, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]).rot_y(yaw).move(x, y, z)


def star_flat(mat, x, y, z, r, inner=0.5):
    """Five-pointed star lying flat, facing up."""
    out = Mesh()
    p = [(r * (1 if i % 2 == 0 else inner) * math.sin(TAU * i / 10), r * (1 if i % 2 == 0 else inner) * math.cos(TAU * i / 10)) for i in range(10)]
    for i in range(10):
        a, b = p[i], p[(i + 1) % 10]
        out.face((0, 6, 0), (a[0], 0, a[1]), (b[0], 0, b[1]), mat=mat)
    return out.move(x, y, z)


def spinning_top(L):
    """Tip at the origin, rim 380 wide at y 330: Mario stands round the knob."""
    m = lamp(L.model("top", cull=700, shadow=(1, 150, 420)))
    prof = [(0, 0), (60, 60), (240, 170), (400, 260), (420, 300), (400, 330)]
    out = lathe(prof, 16, ["brass", "plastic_blue", "plastic_red", "plastic_yellow", "plastic_white"])
    for i in range(16):
        a, b = TAU * i / 16, TAU * (i + 1) / 16
        p = lambda r, t: (r * math.sin(t), 330, r * math.cos(t))
        out.face(p(400, a), p(400, b), p(90, b), p(90, a), mat=f"plastic_{('red', 'yellow', 'blue', 'white')[i % 4]}")
    out += lathe([(90, 330), (60, 350), (40, 440), (75, 465), (75, 500), (0, 520)], 8, "paint_yellow")
    m.add("top", out, col=False)
    # Only what one can stand on, and the knob: the underside of the cone would come down on Mario. Instead an upright wall goes round with it.
    m.collision("col", disc(0, 330, 0, 400, 10) + cylinder(0, 330, 0, 70, 180, 6, bottom=False))
    L.model("top_wall", cull=1).collision("col", cylinder(0, 0, 0, 392, 285, 12, top=False, bottom=False))


def keys(L):
    """One octave. White: 186 x 520, top at y 120 of the model; it goes at y 220 and may sink by 50. Black keys lie on top."""
    m = lamp(L.model("key_white", cull=500))
    m.add("key", bevel_box(0, 0, 0, 518, 120, 186, 12, "ivory"), col=False)
    m.collision("col", box(-259, 0, -97, 259, 120, 97, None, skip=("front", "back", "bottom")))   # no walls and no gap to the keys beside it: he walks over sunken ones
    m = lamp(L.model("key_black", cull=400))
    m.add("key", bevel_box(0, 0, 0, 300, 175, 96, 16, "black"), col=False)
    m.collision("col", cbox(0, 0, 0, 300, 175, 96))


def key_places():
    """[(x, y, z, black)] from the lowest note to the highest: C C# D D# E F F# G G# A A# B C. The player stands in the west
    and looks east, so the low notes are on his left, in the north."""
    x0, _, z0, z1 = PIANO
    lo, n = z0 + 90, 8
    w = (z1 - z0 - 180) / n
    white = [(x0 + 300, 220, lo + w * (i + 0.5), 0) for i in range(n)]
    black = {0: 1, 1: 1, 3: 1, 4: 1, 5: 1}
    out = []
    for i, k in enumerate(white):
        out.append(k)
        if black.get(i):
            out.append((x0 + 410, 220, lo + w * (i + 1), 1))
    return out


def small(L):
    m = lamp(L.model("marble", cull=300, shadow=(0, 150, 200)))
    out = sphere(0, 0, 0, 125, 12, 8, "plastic_white")
    for f in out.faces:   # stripes round a tilted axis, like glass threads
        c = [sum(p[i] for p in f.pts) / len(f.pts) for i in range(3)]
        f.mat = ("plastic_teal", "plastic_teal", "plastic_yellow", "plastic_white")[int((math.atan2(c[0], c[2]) / TAU + 1) * 12) % 4]
    m.add("ball", out.rot_z(35), col=False)
    # lid of the toy chest; origin on the hinge at the back
    x0, x1, z0, z1, rim = CHEST
    m = lamp(L.model("chest_lid", cull=2600))
    w, d = (x1 - x0) / 2 + 30, z1 - z0 + 30
    lid = Mesh()
    for i in range(6):
        xa, xb, c = lerp(-w, w, i / 6), lerp(-w, w, (i + 1) / 6), art.CYCLE[(i + 3) % 6]
        lid += box(xa, 0, -d, xb, 90, 0, {"side": f"paint_{c}", "bottom": "oak"}, skip=("left", "right"))
    lid += quad((w, 0, 0), (w, 0, -d), (w, 90, -d), (w, 90, 0), "paint_white") + quad((-w, 0, -d), (-w, 0, 0), (-w, 90, 0), (-w, 90, -d), "paint_white")
    for i, ch in enumerate("TOYS"):
        lid += picture_flat(art.letter(L, ch, art.CYCLE[i]), 820 - i * 547, 93, -d / 2, 460, 180)
    lid += box(-150, -130, -d - 40, 150, 60, -d, "brass", skip=("front",))
    m.add("lid", lid, col=False)
    m.collision("col", box(-w, 0, -d, w, 90, 0))


def mobile(L):
    """Hangs from the ceiling: hoop at y 0, moon, star, cloud and planet below it. Meant to turn slowly."""
    m = lamp(L.model("mobile", cull=2800), 0.9)
    R, col = 800, Mesh()
    out = torus(0, 0, 0, R, 26, 20, 5, "paint_white")
    for a in (0, 90):
        out += box(-R, -16, -16, R, 16, 16, "paint_white", skip=("left", "right")).rot_y(a)
    out += cylinder(0, 0, 0, 9, 6200 - MOBILE[1], 5, "cloth_cream", bottom=False, top=False) + sphere(0, 0, 0, 70, 8, 5, "paint_red")
    def strings(x, z, dx, y):
        return tube([(x - dx, y, z), (x, 0, z)], 6, 3, "cloth_cream", caps=False) + tube([(x + dx, y, z), (x, 0, z)], 6, 3, "cloth_cream", caps=False)
    # the moon lies on its back like a boat: Mario stands in it
    n, r0, r1, off, half = 14, 470, 430, 150, 170
    outer, inner = [], []
    for i in range(n + 1):
        t = lerp(-1.95, 1.95, i / n)
        outer.append((r0 * math.sin(t), -r0 * math.cos(t)))
    a_end = math.atan2(outer[-1][0], -(outer[-1][1] - off))
    r1 = math.hypot(outer[-1][0], outer[-1][1] - off)
    for i in range(n + 1):
        t = lerp(-a_end, a_end, i / n)
        inner.append((r1 * math.sin(t), off - r1 * math.cos(t)))
    moon, mc = Mesh(), Mesh()
    for i in range(n):
        o0, o1, i0, i1 = outer[i], outer[i + 1], inner[i], inner[i + 1]
        for z, s in ((half, 1), (-half, -1)):
            p = [(o0[0], o0[1], z), (o1[0], o1[1], z), (i1[0], i1[1], z), (i0[0], i0[1], z)]
            moon.face(*(p if s > 0 else p[::-1]), mat="plastic_yellow")
        moon.face((i0[0], i0[1], half), (i1[0], i1[1], half), (i1[0], i1[1], -half), (i0[0], i0[1], -half), mat="cloth_yellow", smooth=True)
        moon.face((o1[0], o1[1], half), (o0[0], o0[1], half), (o0[0], o0[1], -half), (o1[0], o1[1], -half), mat="plastic_yellow", smooth=True)
        if i % 2 == 0:
            o1, i1 = outer[i + 2], inner[i + 2]
            for z, s in ((half, 1), (-half, -1)):
                p = [(o0[0], o0[1], z), (o1[0], o1[1], z), (i1[0], i1[1], z), (i0[0], i0[1], z)]
                mc.face(*(p if s > 0 else p[::-1]))
            mc.face((i0[0], i0[1], half), (i1[0], i1[1], half), (i1[0], i1[1], -half), (i0[0], i0[1], -half))
            mc.face((o1[0], o1[1], half), (o0[0], o0[1], half), (o0[0], o0[1], -half), (o1[0], o1[1], -half))
    face = Mesh()   # asleep, on both sides: lids with lashes, a smile, red cheeks
    def arc(cx, cy, r, a0, a1, t, mat, n=6):
        pts = [(cx + r * math.sin(math.radians(lerp(a0, a1, i / n))), cy - r * math.cos(math.radians(lerp(a0, a1, i / n)))) for i in range(n + 1)]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            l = math.dist((xa, ya), (xb, yb))
            nx, ny = -(yb - ya) / l * t / 2, (xb - xa) / l * t / 2
            face.face((xa - nx, ya - ny, half + 4), (xb - nx, yb - ny, half + 4), (xb + nx, yb + ny, half + 4), (xa + nx, ya + ny, half + 4), mat=mat)
        return pts
    for sx in (-1, 1):
        lid = arc(sx * 112, -262, 52, -72, 72, 13, "black")
        for i in (1, 3, 5):
            (xa, ya), dx = lid[i], (lid[i][0] - sx * 112) * 0.42
            face.face((xa - 5, ya, half + 4), (xa + dx - 4, ya - 24, half + 4), (xa + dx + 4, ya - 24, half + 4), (xa + 5, ya, half + 4), mat="black")
        face += lathe([(40, 0), (0, 0)], 10, "moon_cheek", smooth=False).rot_x(90).move(sx * 178, -338, half + 3)
    arc(0, -318, 62, -58, 58, 14, "plastic_red")
    moon += face + face.rot_y(180)
    y = -420
    out += moon.move(0, y, R) + strings(0, R, 400, y + 180)
    col += mc.move(0, y, R)
    star = prism([(x * 1.0, z) for x, z in [(330 * math.sin(TAU * i / 10) * (1 if i % 2 == 0 else 0.5), 330 * math.cos(TAU * i / 10) * (1 if i % 2 == 0 else 0.5)) for i in range(10)]], -60, 0, {"top": "plastic_orange", "side": "plastic_yellow", "bottom": "plastic_orange"})
    out += star.move(R, y - 80, 0) + strings(R, 0, 0, y - 80)
    col += cylinder(R, y - 140, 0, 235, 60, 5)
    cl = bevel_box(0, -90, 0, 560, 90, 300, 40, "cloth_white")      # lilac below, where one sees it from
    for x, z, r in ((-190, 100, 130), (0, 130, 150), (190, 100, 130), (-190, -100, 130), (0, -130, 150), (190, -100, 130)):
        cl += sphere(x, -52, z, r, 9, 6, "cloth_white", 66)
    cl = cl.paint(col=lambda p: lerp((0.80, 0.76, 0.98), (1, 1, 1), smoothstep(-100, 0, p[1])))
    m.add("cloud", cl.move(0, y - 160, -R), col=False, ao=False)
    out += strings(0, -R, 0, y - 160)
    col += cbox(0, y - 250, -R, 560, 90, 380)
    out += sphere(-R, y - 40, 0, 190, 10, 6, "plastic_blue") + lathe([(330, y - 50), (240, y - 40), (240, y - 40.1), (330, y - 50.1)], 14, "plastic_pink", -R, 0, False) + strings(-R, 0, 0, y + 150)
    col += cylinder(-R, y - 50, 0, 320, 12, 8) + cylinder(-R, y - 38, 0, 170, 150, 6)
    m.add("mobile", out, col=False)
    m.collision("col", col)


def doll(L):
    """A wooden doll, 300 high, body and head separate so that the head can follow Mario."""
    for name, coat, hair in (("doll_a", "red", "black"), ("doll_b", "blue", "paint_yellow"), ("doll_c", "purple", "oak_dark")):
        m = L.model(name, cull=300)
        m.light(200, 500, 300, (1.0, 0.8, 0.5), 1500, 0.5)
        m.add("body", lathe([(0, 0), (92, 0), (96, 30), (40, 190), (36, 205), (0, 205)], 10, f"paint_{coat}") + sphere(-70, 120, 30, 26, 6, 4, "paint_cream") + sphere(70, 120, 30, 26, 6, 4, "paint_cream") +
              cylinder(0, 0, 0, 97, 16, 10, "paint_white", 97, bottom=False, top=False), col=False)
        m.collision("col", cylinder(0, 0, 0, 90, 290, 6))
        h = L.model(name + "_head", cull=300)
        h.light(200, 500, 300, (1.0, 0.8, 0.5), 1500, 0.5)
        g = sphere(0, 50, 0, 74, 10, 7, "paint_cream") + sphere(0, 62, -8, 80, 10, 5, hair, 78, lo=8, hi=90) + sphere(0, 56, -26, 74, 8, 5, hair, 74, lo=-50, hi=20)
        for s in (-1, 1):
            g += sphere(s * 27, 52, 66, 12, 6, 4, "black") + sphere(s * 44, 28, 54, 15, 6, 3, "plastic_pink")
        g += box(-8, 14, 60, 8, 20, 74, "plastic_red", skip=("back",))
        h.add("head", g, col=False)


def yoyo(L):
    """Hangs from the slats of the bed over the track; the origin is the middle of the disc, the string goes up from it."""
    m = lamp(L.model("yoyo", cull=1100), 0.9)
    half = [(0, 14), (34, 14), (58, 22), (92, 34), (98, 46), (80, 56), (30, 58), (0, 58)]
    out = Mesh()
    for s in (1, -1):
        d = lathe([(r, y) for r, y in half], 14, ["plastic_cream", "plastic_red", "plastic_red", "plastic_yellow", "plastic_red", "plastic_white", "plastic_white"], smooth=False)
        out += d.rot_x(90) if s > 0 else d.rot_x(-90)
    out += cylinder(0, -14, 0, 30, 28, 8, "oak", bottom=False, top=False).rot_x(90)
    out += box(-5, 24, -5, 5, 590, 5, "cloth_cream", skip=("top", "bottom"))
    m.add("yoyo", out, col=False)


def soldier(L):
    """Clockwork soldier, 330 high, on tin feet, and the key that turns in his back (origin: where it goes into the back)."""
    m = lamp(L.model("soldier", cull=600, shadow=(0, 150, 150)), 0.9)
    out = Mesh()
    for s in (-1, 1):
        out += bevel_box(s * 32, 0, 10, 48, 26, 92, 8, "black")
        out += cylinder(s * 32, 26, 0, 25, 84, 7, "paint_white", bottom=False, top=False)
        out += cylinder(s * 76, 120, 0, 18, 88, 7, "paint_blue", 22, bottom=True) + sphere(s * 76, 116, 0, 24, 6, 4, "paint_cream")
        out += sphere(s * 66, 206, 0, 30, 6, 3, "paint_yellow", 14)
        out += sphere(s * 21, 246, 46, 9, 6, 4, "black", 13)
        out += box(s * 21 - 15, 264, 44, s * 21 + 15, 270, 54, "black", skip=("back",)).rot_z(0)
        out += sphere(s * 32, 228, 40, 11, 5, 3, "plastic_pink")
    out += lathe([(60, 104), (62, 120), (54, 150), (62, 206), (34, 216)], 10, ["paint_white", "paint_blue", "paint_blue", "paint_blue"])
    out += box(-10, 124, 50, 10, 204, 66, "paint_yellow", skip=("back", "bottom")) + lathe([(63, 122), (66, 126), (66, 138), (62, 142)], 10, "black")
    out += cylinder(0, 212, 0, 48, 62, 10, "paint_cream", 50)
    out += box(-22, 224, 44, 22, 231, 56, "black", skip=("back",)) + sphere(0, 240, 52, 11, 6, 4, "plastic_red")
    out += lathe([(56, 270), (58, 276), (54, 340), (62, 346), (62, 360), (0, 362)], 10, ["paint_yellow", "black", "black", "paint_yellow", "black"])
    out += box(-13, 292, 50, 13, 326, 62, "brass", skip=("back",)) + sphere(0, 384, 20, 16, 6, 4, "cloth_red", 34)
    m.add("body", out, col=False)
    m = lamp(L.model("windup_key", cull=250), 0.9)
    k = cylinder(0, 0, 0, 11, 56, 7, "brass", bottom=False).rot_x(-90)
    for s in (-1, 1):
        k += torus(0, 0, 0, 30, 9, 10, 5, "brass").rot_x(90).move(s * 37, 0, -66)
    k += box(-12, -12, -74, 12, 12, -52, "brass")
    m.add("key", k, col=False)


def cotton(L):
    """What the engine puffs: cotton wool."""
    m = lamp(L.model("cotton", cull=300), 0.8)
    out = Mesh()
    for x, y, z, r in ((0, 0, 0, 62), (48, 14, 12, 42), (-44, 20, -8, 46), (6, 44, -20, 44), (-10, -8, 46, 38), (14, 4, -50, 36)):
        out += sphere(x, y, z, r, 8, 5, "cotton")
    m.add("cotton", out, col=False)


def dust(L):
    """A dust bunny: fluff with ears and two round eyes, about 150 high."""
    m = lamp(L.model("dust_bunny", cull=400, shadow=(0, 140, 130)), 0.7)
    import random
    rnd = random.Random(5)
    out = sphere(0, 74, 0, 80, 10, 7, "dust", 70)
    for i in range(15):   # tufts
        a, b = rnd.uniform(0, TAU), rnd.uniform(-0.5, 1.1)
        d = norm((math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)))
        if d[2] > 0.55 and abs(d[1]) < 0.75:
            continue
        r = rnd.uniform(16, 26)
        t = cone(0, 0, 0, r, r * 1.9, 5, "dust", smooth=True)
        yaw, pitch = math.degrees(math.atan2(d[0], d[2])), math.degrees(math.acos(max(-1, min(1, d[1]))))
        out += t.rot_x(pitch).rot_y(yaw).move(d[0] * 68, 74 + d[1] * 58, d[2] * 68)
    for s in (-1, 1):
        out += lathe([(8, 0), (20, 26), (22, 52), (10, 84), (0, 92)], 7, "dust").scale(1, 1, 0.6).rot_z(s * -16).move(s * 30, 128, -10)
        out += lathe([(4, 8), (12, 30), (13, 52), (3, 76)], 5, "plastic_pink").scale(1, 1, 0.3).rot_z(s * -16).move(s * 30, 128, 2)
        out += sphere(s * 28, 88, 60, 23, 9, 6, "eye_white", 27) + sphere(s * 25, 88, 78, 11, 7, 5, "black", 15) + sphere(s * 21, 95, 87, 4, 5, 3, "eye_white")
        out += sphere(s * 34, 8, 30, 24, 7, 4, "dust", 14)
    out += sphere(0, 66, 78, 9, 6, 4, "plastic_pink", 7)
    m.add("dust", out, col=False)


def panel(L):
    """Back of the fireplace in the doll's house: slides down when the puzzle is solved. 340 x 360, origin at the bottom."""
    m = L.model("fire_panel", cull=500)
    m.light(0, 300, 500, (1.0, 0.7, 0.4), 1200, 0.6)
    m.add("panel", box(-170, 0, -30, 170, 360, 30, "house_brick"), col=False)
    m.collision("col", box(-170, 0, -50, 170, 360, 50))


def fire(L):
    """Flames on a log, 250 high; not baked, so they glow."""
    m = L.model("fire", cull=400)
    m.light(0, 260, 160, (1.0, 0.6, 0.25), 700, 0.9)
    log = cylinder(0, -130, 0, 27, 260, 8, {"side": "oak_dark", "top": "oak", "bottom": "oak"}).rot_z(90).move(0, 27, 0)
    log += cylinder(0, -80, 0, 20, 160, 7, {"side": "oak_dark", "top": "oak", "bottom": "oak"}).rot_x(90).move(40, 40, 0)
    f = picture(0, 135, 8, 230, 190, "house_fire") + picture(20, 115, -14, 170, 150, "house_fire") + picture(0, 118, 0, 170, 150, "house_fire", yaw=90)
    m.add("fire", log + f, col=False)


def as_glass(mesh):
    """The same thing of clear plastic, for what stands between the camera and Mario."""
    out = Mesh([f.copy() for f in mesh.faces if not f.mat.startswith("block_")])
    for f in out.faces:
        f.mat = "clear_" + f.mat.split("_", 1)[1] if f.mat.startswith(("paint_", "plastic_")) else "clear_cream"
    return out


# What turns to glass when it stands between the camera and Mario: place, yaw, boxes (x0, x1, y0, y1, z0, z1) that hide him
_cx, _cz, _f = CASTLE[0], CASTLE[1] + FRONT[0], FRONT[1] / 2
GLASS = {
    "gate": ((_cx, 14, _cz), 0, [(-500, -240, 0, 620, -_f, _f), (240, 500, 0, 620, -_f, _f), (-500, 500, 480, 800, -_f, _f)]),
    "front_o": ((_cx - 750, 14, _cz), 0, [(-250, 250, 0, 620, -_f, _f)]),
    "front_y": ((_cx + 750, 14, _cz), 0, [(-250, 250, 0, 620, -_f, _f)]),
    "ruin": (*RUIN, [(-280, 280, 270, 420, -130, 130), (-450, -210, 0, 600, -120, 120), (210, 450, 0, 600, -120, 120)]),
    "tank_rim": (((TANK[0] + TANK[1]) / 2, 0, (TANK[2] + TANK[3]) / 2), 0, rim_boxes()),
    "rings": ((RINGS[0], 0, RINGS[1]), 0, [(-460, 460, 0, 240, -460, 460), (-380, 380, 240, 410, -380, 380), (-300, 300, 410, 580, -300, 300), (-200, 200, 580, 1050, -200, 200)]),
}


def glass(L):
    rim = Mesh()
    for x0, x1, y0, y1, z0, z1 in rim_boxes():
        rim += box(x0, y0, z0, x1, y1, z1, "paint_blue")
    floor = lambda k, h: lambda p: (lerp(k, 1, smoothstep(0, h, p[1])),) * 3      # it is darker near the ground
    meshes = {"gate": gate_mesh(L), "front_o": front_mesh(L, -1).paint(col=floor(0.7, 330)), "front_y": front_mesh(L, 1).paint(col=floor(0.7, 330)),
              "ruin": ruin_mesh().paint(col=floor(0.75, 260)), "tank_rim": rim, "rings": toys.stacking_rings().paint(col=floor(0.7, 240))}
    for name, ((x, y, z), yaw, _) in GLASS.items():
        s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        for n, mesh in ((name, meshes[name]), (name + "_clear", as_glass(meshes[name]))):
            m = L.model(n, cull=1500)
            for (lx, ly, lz), color, radius, k, shadow in L.area(1).lights:       # the lamps of the room, where they are seen from here
                dx, dz = lx - x, lz - z
                m.light(dx * c - dz * s, ly - y, dx * s + dz * c, color, radius, k, shadow)
            m.add(name, mesh, col=False)


def teddy_head(L):
    m = lamp(L.model("teddy_head", cull=1000))
    m.light(-500, 300, -1900, (1.0, 0.72, 0.36), 4000, 0.6)      # the lamp on the night table
    m.add("head", toys.teddy_head(), col=False)


def paper_plane(L):
    """A dart folded from a page of a copy book, 900 long, nose to +z. It lies on its keel, 32 below the origin."""
    m = lamp(L.model("paper_plane", cull=1000, shadow=None), 0.9)
    out = Mesh()
    nose, y = 470, 26
    for s in (-1, 1):
        quads = [[(s * 26, y, -430), (0, y, nose), (s * 330, y + 22, -430)],                       # wing
                 [(s * 330, y + 22, -430), (s * 160, y + 13, 40), (s * 352, y + 86, -430)],        # its tip, folded up
                 [(s * 26, y, -430), (0, y, nose), (0, -30, 330), (0, -30, -430)]]                 # half of the keel
        for p in quads:
            uv = [(x * 1.0, z) for x, _, z in p] if p[-1][0] or len(p) < 4 else [(yy * 2.0, z) for _, yy, z in p]
            out.face(*p, mat="copy_book", uv=uv)
            out.face(*reversed(p), mat="copy_book", uv=uv[::-1])
        st = star_flat("paint_red" if s > 0 else "paint_blue", 0, 0, 0, 62)
        out += st.rot_z(s * 4).move(s * 170, y + 16, -270)
    m.add("plane", out, col=False)
    m.collision("col", Mesh().face((-60, 34, 400), (60, 34, 400), (345, 34, -430), (-345, 34, -430)))


def rocking_horse(L):
    """Of the dolls, 260 high; rocks round the origin on the floor, nose to +z."""
    m = L.model("rocking_horse", cull=350)
    m.light(200, 500, 300, (1.0, 0.8, 0.5), 1500, 0.55)
    out = Mesh()
    for s in (-1, 1):
        out += sweep([(-8, -7), (8, -7), (8, 7), (-8, 7)], [(s * 48, 10 + 44 * (abs(t) / 150) ** 2, t) for t in range(-150, 151, 50)], "paint_red", caps=True)
        for z in (-62, 62):
            out += tube([(s * 48, 16, z * 1.25), (s * 34, 118, z)], 10, 5, "paint_white", caps=False)
    for z in (-95, 95):
        out += box(-50, 14, z - 9, 50, 26, z + 9, "paint_red")
    out += sphere(0, 136, 0, 98, 10, 6, "paint_white", 46).scale(0.52, 1, 1)
    out += tube([(0, 148, 62), (0, 208, 100), (0, 244, 112)], 30, 7, "paint_white")
    out += sphere(0, 240, 132, 58, 8, 5, "paint_white", 27).scale(0.5, 1, 1).rot_x(0)
    out += tube([(0, 178, 62), (0, 226, 78), (0, 268, 100)], 13, 5, "plastic_red") + tube([(0, 160, -88), (0, 130, -128), (0, 74, -132)], 13, 5, "plastic_red")
    for s in (-1, 1):
        out += sphere(s * 27, 250, 134, 6, 5, 3, "black") + cone(s * 14, 262, 104, 8, 26, 4, "paint_white")
    out += cbox(0, 168, -4, 58, 16, 74, "plastic_blue") + sweep([(-4, -4), (4, -4), (4, 4), (-4, 4)], [(-48, 212, 92), (48, 212, 92)], "brass", caps=True)
    m.add("horse", out, col=False)
    m.collision("col", cbox(0, 0, 0, 120, 190, 230))


def portrait_eyes(L):
    """The two pupils, 0.18 of the picture apart."""
    m = L.model("portrait_eyes", cull=200)
    out = Mesh()
    for s in (-1, 1):
        out += lathe([(9.5, 0), (0, 0.5)], 8, "black", smooth=False).rot_x(90).move(s * PORTRAIT * 0.09, 0, 0)
    m.add("eyes", out, col=False)


PORTRAIT = 300      # width of the portrait with the eyes


# -- the static scene ---------------------------------------------------------------------------------------------
IDS = {}
SOLID_ONLY = ("top_wall",)   # these models are only there for their collision


def model_id(name):
    """MODEL_TBT_<NAME>; the numbers are given out in order of first use, see tbt_models.h."""
    if name not in IDS:     # 51 numbers belong to a course, and all of them are taken
        IDS[name] = [*range(0x35, 0x54), *range(0x03, 0x17)][len(IDS)]
    return "MODEL_TBT_" + name.upper()


def build(L):
    for part in (train, dominoes, jack, spinning_top, keys, small, mobile, doll, panel, fire, yoyo, soldier, dust, cotton, glass, teddy_head, paper_plane, rocking_horse, portrait_eyes):
        part(L)
    for name in L.models:
        if name not in SOLID_ONLY:
            model_id(name)
    a = L.area(1)
    for i, (x, z, yaw, h) in enumerate(domino_chain()):
        a.obj(model_id(f"domino_{'abcd'[i % 4]}"), "bhvTbtDomino", (x, 0, z), yaw, f"{i} << 16", note="domino")
    order = ["engine", "wagon_a", "wagon_b", "caboose"]
    for i, name in enumerate(order):
        (x, y, z), (dx, dz) = track.at(TRAIN_START - i * SPACING)
        a.obj(model_id(name), "bhvTbtTrain", (x, y, z), math.degrees(math.atan2(dx, dz)), f"{1 << 24 if i == 0 else 0} | ({i} << 16)", note="train")
    for i, (d, side) in enumerate(YOYOS):
        (x, y, z), (dx, dz) = track.at(d)
        a.obj(model_id("yoyo"), "bhvTbtYoyo", (x - dz * side, 760, z + dx * side), math.degrees(math.atan2(dx, dz)), f"{i} << 16", note="yo-yo")
    x, y, z = JACK
    yaw = 42
    s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    place = lambda px, pz: (x + px * c + pz * s, z - px * s + pz * c)
    a.obj(model_id("jack_box"), "bhvTbtJackBox", (x, y, z), yaw)
    lx, lz = place(0, -300)
    a.obj(model_id("jack_lid"), "bhvTbtJackLid", (lx, 540, lz), yaw)
    kx, kz = place(300, 0)
    a.obj(model_id("jack_crank"), "bhvTbtJackCrank", (kx, 300, kz), yaw)
    a.obj(model_id("jack_clown"), "bhvTbtJackClown", (x, 40, z), yaw)
    a.obj(model_id("top"), "bhvTbtTop", TOP)
    for i, (kx, ky, kz, b) in enumerate(key_places()):
        a.obj(model_id("key_black" if b else "key_white"), "bhvTbtPianoKey", (kx, ky, kz), 0, f"({i} << 16) | {b}", note="piano key")
    x0, x1, z0, z1, rim = CHEST
    a.obj(model_id("chest_lid"), "bhvTbtChestLid", ((x0 + x1) / 2, rim, z1), 0, "2 << 24")
    a.obj(model_id("mobile"), "bhvTbtMobile", MOBILE, 40)
    a.obj("MODEL_STAR", "bhvStar", (MOBILE[0] + 514, MOBILE[1] - 545, MOBILE[2] + 613), 0, "5 << 24")   # these two go round with it
    a.obj("MODEL_1UP", "bhv1Up", (MOBILE[0] - 514, MOBILE[1] - 470, MOBILE[2] - 613))
    for i in range(5):   # the fourth act has five of them, the others three
        x, y, z = track.marble_path()[8 + 13 * i]
        a.obj(model_id("marble"), "bhvTbtMarble", (x, y + 100, z), 0, f"{i} << 16", acts="ACT_4" if i in (1, 3) else "ALL_ACTS", note="marble")

    # the bear's head, the paper plane, the chimney of the doll's house, and what shows the room to whoever comes in
    x, y, z = TEDDY[0]
    s, c = math.sin(math.radians(TEDDY[1])), math.cos(math.radians(TEDDY[1]))
    nx, ny, nz = toys.TEDDY_NECK
    a.obj(model_id("teddy_head"), "bhvTbtTeddyHead", (x + nx * c + nz * s, y + ny, z - nx * s + nz * c), TEDDY[1])
    path = track.plane_path(quilt_height)
    a.obj(model_id("paper_plane"), "bhvTbtPlane", path[0], -90)
    for i, (name, (pos, turn, _)) in enumerate(GLASS.items()):
        a.obj(model_id(name), "bhvTbtGlass", pos, turn, f"{i} << 16", note="turns to glass")
    a.obj("MODEL_NONE", "bhvTbtChimney", (-5900, 3040, 6000))
    a.obj("MODEL_NONE", "bhvTbtArrival", (-2600, 30, 5650))

    # data for machines.c
    L.c(track.c_path("tbt_plane_path", path))
    step = 100
    n = round(track.total() / step)
    L.c(track.c_path("tbt_track_path", [track.at(track.total() * i / n)[0] for i in range(n)]))
    L.c(track.c_path("tbt_marble_path", track.marble_path()))
    rows = " ".join(f"{{ {x:.1f}f, {z:.1f}f, {yaw:.2f}f, {h:.1f}f }}," for x, z, yaw, h in domino_chain())
    ds = [round(d, 1) for d, _ in YOYOS]
    L.c("const u8 tbt_glass_models[][2] = { " + " ".join(f"{{ {model_id(n)}, {model_id(n + '_clear')} }}," for n in GLASS) + " };\n")
    boxes = [(i, b) for i, (_, _, bs) in enumerate(GLASS.values()) for b in bs]
    L.c("const f32 tbt_glass_boxes[][7] = { " + " ".join("{ " + ", ".join(f"{float(v)}f" for v in (i, *b)) + " }," for i, b in boxes) + " { -1.0f } }; // number, x, x, y, y, z, z\n")
    L.c(f"const f32 tbt_yoyo_places[] = {{ {', '.join(f'{float(d)}f' for d in ds)} }}; // distances on the track\n")
    L.c(f"const f32 tbt_domino_chain[][4] = {{ {rows} }}; // pivot x, z, yaw in degrees, height\n")


def write_ids(path):
    lines = ["// Generated by expansion/levels/tbt/build.py: model ids and paths of course 16.", "#pragma once", '#include "types.h"', '#include "tbt_assets.h"', ""]
    lines += [f"#define MODEL_TBT_{n.upper():<14} 0x{i:02X}" for n, i in IDS.items()]
    lines += ["", "#define TBT_LOAD_MODELS() \\"] + [f"    LOAD_MODEL_FROM_GEO(MODEL_TBT_{n.upper()}, tbt_{n}_geo), \\" for n in IDS]
    lines[-1] = lines[-1][:-3]
    lines += ["", "extern const Vec3f tbt_track_path[];   // closed, points about 100 units apart, on top of the rails", "extern const s32 tbt_track_path_count;",
              "extern const Vec3f tbt_marble_path[];  // from the shelf down to the tray, middle of the chute's floor", "extern const s32 tbt_marble_path_count;",
              "extern const Vec3f tbt_plane_path[];  // of the paper plane, points 60 units apart", "extern const s32 tbt_plane_path_count;",
              "extern const f32 tbt_domino_chain[][4]; // pivot x, z, yaw in degrees, height", "extern const f32 tbt_yoyo_places[];  // distances on the track",
              "extern const u8 tbt_glass_models[][2];  // solid, clear", "extern const f32 tbt_glass_boxes[][7];",
              f"#define TBT_TRACK_LENGTH {track.total():.1f}f", f"#define TBT_TRAIN_START {TRAIN_START}.0f", f"#define TBT_TRAIN_SPACING {SPACING}.0f",
              f"#define TBT_CLIMB {track.CLIMB}.0f       // the track leaves the floor", f"#define TBT_BRIDGE {track.CLIMB + track.RAMP:.1f}f  // the level part of the viaduct",
              f"#define TBT_FALL {track.FALL}.0f        // the way down begins", f"#define TBT_FLOOR {track.FALL + track.RAMP:.1f}f", f"#define TBT_DOMINO_COUNT {DOMINOES}", ""]
    path.write_text("\n".join(lines))
