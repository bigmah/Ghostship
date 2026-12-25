# Runs in the namespace of build.py, called by things.py: what breaks the terrace walls. Alcoves (their holes are regions, see P.NOOKS in build.py),
# the round front door in the earth bank, and the spring that runs down over all four terraces.
# In every piece the wall is z = 0, outside is +z, y = 0 is the ground in front of it.
from land import GRASS_EDGE  # noqa: E402


def ring_y(i):
    return P.BASE_Y if i == 0 else P.TERRACES[i - 1][1]


def at_wall(result, ring, deg, name, out=0):
    """Puts a piece at the wall of a terrace."""
    x_, z_ = P.polar(deg, P.wobble(deg, P.TERRACES[ring][0]) + out)
    parts = [p.rot_y(deg).move(x_, ring_y(ring), z_) for p in result]
    parts = [Mesh([f for f in p.faces if f.mat != "meadow"]) + Mesh([f for f in p.faces if f.mat == "meadow"]).paint(col=tint) for p in parts]
    put(tuple(parts), name=name)


def wall_point(ring, deg, x, y, z):
    """The same for a single point."""
    x0_, z0_ = P.polar(deg, P.wobble(deg, P.TERRACES[ring][0]))
    s_, c_ = math.sin(math.radians(deg)), math.cos(math.radians(deg))
    return (x0_ + x * c_ + z * s_, ring_y(ring) + y, z0_ - x * s_ + z * c_)


def lid(ring, w, d):
    """The roof of an alcove: a slab level with the terrace, a lintel, posts, and what hangs over the edge there. -> (solid, picture)"""
    h = P.TERRACES[ring][1] - ring_y(ring)
    m = box(-w / 2, h - 46, -d - 4, w / 2, h, 14, {"top": "meadow", "side": "beam", "bottom": "dark"})
    v = beam((-w / 2 - 46, h - 40, 26), (w / 2 + 46, h - 40, 26), 56, "beam", 62, caps=True)
    for s in (-1, 1):
        m += cbox(s * (w / 2 + 6), -20, 18, 46, h - 40, 46, "bark", skip=("top", "bottom"))
        v += beam((s * (w / 2 - 14), h - 128, 20), (s * (w / 2 - 92), h - 62, 20), 26, "beam")
    for mat, y0, y1, v0, v1, _ in RING_FACES[ring][1] if ring != 2 else ():
        v += Mesh().face((-w / 2 - 60, h + y0 * .8, 58), (w / 2 + 60, h + y0 * .8, 58), (w / 2 + 60, h + y1, 58), (-w / 2 - 60, h + y1, 58), mat=mat, uv=[(0, v0), (w + 120, v0), (w + 120, v1), (0, v1)])
        v += Mesh().face((-w / 2 - 60, h + y1, 58), (w / 2 + 60, h + y1, 58), (w / 2 + 60, h + 2, 0), (-w / 2 - 60, h + 2, 0), mat="meadow")
    return m, v, Mesh()


beam = H.beam
floor_ = lambda w, d: Mesh()


def wine_cellar(w, d):
    """Barrels in the cool, a door further in, a lamp."""
    v = H.opening(170, 214, "door", 22).move(-62, 107, -d) + H.opening(74, 74, "round_window", 14).move(96, 168, -d)
    c = Mesh()
    for x, y, z in ((w / 2 - 74, 0, -d + 96), (w / 2 - 74, 0, -d + 250)):
        _, p, q = H.barrel(x, y, z, 66, 150, lying=90)
        v += p; c += q
    _, p, q = H.barrel(-w / 2 + 70, 0, -70, 56, 130)
    v += p; c += q
    v += beam((-20, 236, -d), (-20, 236, -d + 90), 18, "darkwood") + cbox(-20, 150, -d + 80, 44, 62, 44, "lamp", skip=("top", "bottom")) + cbox(-20, 212, -d + 80, 62, 14, 62, "iron")
    return Mesh(), v, c


def cider_press(w, d):
    """Apples in crates, a screw press, a tub."""
    v, c = Mesh(), Mesh()
    for x in (-78, 78):
        v += cbox(x, 0, -d + 90, 34, 236, 34, "beam", skip=("bottom",))
    v += beam((-100, 222, -d + 90), (100, 222, -d + 90), 44, "beam", caps=True) + cylinder(0, 118, -d + 90, 15, 170, 6, "iron")
    v += cylinder(0, 26, -d + 90, 62, 84, 10, {"top": "straw_dark", "side": "planks"}) + cylinder(0, 108, -d + 90, 54, 16, 10, "endgrain_plain") + cbox(0, 0, -d + 90, 190, 28, 150, "stone")
    c += cbox(0, 0, -d + 90, 190, 250, 150, "wood")
    r = random.Random(3)
    for x, z, yaw in ((-w / 2 + 62, -60, 12), (w / 2 - 66, -86, -8)):
        v += cbox(x, 0, z, 104, 60, 104, "crate", yaw, skip=("bottom", "top")) + cbox(x, 44, z, 98, 4, 98, "dark", yaw, skip=("bottom", "side"))
        for k in range(7):
            v += sphere(x + 33 * ((k % 3) - 1) + 4 * r.random(), 62 + 6 * r.random(), z + 33 * ((k // 3) - 1) + 4 * r.random(), 19, 6, 4, ("red", "apple_gold", "red")[k % 3])
        c += cbox(x, 0, z, 108, 74, 108, "crate", yaw)
    return Mesh(), v, c


def log_store(w, d):
    """Firewood stacked to the roof, a chopping block with an axe."""
    v = Mesh()
    for row in range(6):
        for k in range(7 - row % 2):
            r = 21 + (row * 5 + k * 3) % 4
            x, y = -w / 2 + 30 + k * 46 + (row % 2) * 23, 23 + row * 40
            f = lathe([(r, -d + 6), (r, -d + 128 - (k * 7 + row * 5) % 13)], 7, "bark", smooth=True).rot_x(90) + disc(0, 0, 0, r, 7, "endgrain").rot_x(90).move(0, 0, -d + 128 - (k * 7 + row * 5) % 13)
            v += f.move(x, y, 0)
    c = cbox(0, 0, -d + 62, w, 280, 130, "wood")
    v += cylinder(70, 0, -56, 44, 62, 9, {"top": "endgrain", "side": "bark"}) + beam((62, 60, -58), (-20, 178, -30), 12, "wood", caps=True) + box(-16, -34, -5, 16, 14, 5, "iron").rot_z(-35).move(66, 72, -58)
    c += cylinder(70, 0, -56, 46, 62, 6, "wood")
    for x, z, yaw in ((-78, -40, 20), (-60, -4, -50), (24, 0, 75)):
        v += lathe([(15, -46), (15, 46)], 6, "bark").rot_x(90).rot_y(yaw).move(x, 14, z) + disc(0, 0, 0, 15, 6, "endgrain").rot_x(90).move(0, 0, 46).rot_y(yaw).move(x, 14, z)
    return Mesh(), v, c


def bakehouse(w, d):
    """The miller's oven, and loaves on a shelf."""
    v = arch(190, 210, 90, 104, 108, {"side": "stone", "inner": "dark", "top": "stone"}).move(-46, 0, -d + 48)
    v += quad((-100, 0, -d + 20), (8, 0, -d + 20), (8, 112, -d + 20), (-100, 112, -d + 20), "embers", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    v += box(-104, 0, -d + 90, 12, 14, -d + 130, "stone") + H.slab([(-150, 206, -d + 100), (58, 206, -d + 100), (30, 262, -d + 2), (-122, 262, -d + 2)], 10, "roof_red", "white")
    for y in (92, 168):
        v += box(68, y, -d + 4, w / 2, y + 12, -d + 84, "planks")
        for k in range(2):
            v += sphere(96 + 44 * k, y + 22, -d + 46, 21, 7, 4, ("bread", "bread_dark")[(k + y) % 2], 15).scale(1, 1, 1)
    v += beam((w / 2 - 26, 0, -60), (w / 2 - 40, 226, -96), 12, "wood") + cbox(w / 2 - 41, 200, -98, 54, 70, 8, "planks")  # his shovel
    _, p, q = H.sack(-w / 2 + 62, 0, -52, .85, 20)
    c = cbox(-46, 0, -d + 60, 200, 260, 130, "stone") + cbox(w / 2 - 40, 0, -d + 44, 90, 260, 90, "wood") + q
    return Mesh(), v + p, c


NOOK_THINGS = dict(cellar=wine_cellar, cider=cider_press, logs=log_store, oven=bakehouse)
for name_, (ring_, deg_, w_, d_) in P.NOOKS.items():
    at_wall(total(lid(ring_, w_, d_), NOOK_THINGS[name_](w_, d_)), ring_, deg_, "nook_" + name_)
    # not a dark hole: there is a lamp in each
    a.light(*wall_point(ring_, deg_, 0, 190, -d_ * .45), (1.0, .66, .30), 640, 1.35 if name_ == "cider" else .62)
glows.append(wall_point(0, P.NOOKS["cellar"][1], -20, 180, -P.NOOKS["cellar"][3] + 80))
SMOKE = [wall_point(3, P.NOOKS["oven"][1], -46, 320 + 120, -P.NOOKS["oven"][3] - 40)]
at_wall((Mesh(), cbox(-46, 300, -P.NOOKS["oven"][3] - 40, 76, 110, 76, "drystone", skip=("bottom",)) + cbox(-46, 400, -P.NOOKS["oven"][3] - 40, 96, 18, 96, "stone"), cbox(-46, 300, -P.NOOKS["oven"][3] - 40, 80, 118, 80, "stone")), 3, P.NOOKS["oven"][1], "oven_chimney")


# == the round door in the second terrace: somebody small lives in the hill
def hill_house():
    v, c = Mesh(), Mesh()
    n = 14
    outline = [(320 * math.cos(math.pi * k / n), 296 * math.sin(math.pi * k / n) ** .8) for k in range(n + 1)]
    front = 42
    v += Mesh().face(*[(x, max(y, -10), front) for x, y in outline], mat="plaster")
    for (xa, ya), (xb, yb) in zip(outline, outline[1:]):  # a rim of stone, and turf over it
        p = lambda k, x, y, z: (x * k, max(-10, y * k), z)
        v.face(p(1, xa, ya, front + 22), p(1.10, xa, ya, front + 22), p(1.10, xb, yb, front + 22), p(1, xb, yb, front + 22), mat="stone")
        v.face(p(1, xb, yb, front), p(1, xa, ya, front), p(1, xa, ya, front + 22), p(1, xb, yb, front + 22), mat="stone")
        v.face(p(1.10, xa, ya, front + 22), p(1.10, xa, ya, -40), p(1.10, xb, yb, -40), p(1.10, xb, yb, front + 22), mat="stone")
    v += H.round_pane("round_door", 0, 116, 104, front + 6, 18, 24, wall=front)
    for s in (-1, 1):
        v += H.round_pane("round_window", s * 206, 128, 50, front + 5, wall=front)
        v += box(s * 206 - 62, 50, front, s * 206 + 62, 74, front + 34, "planks")  # flower boxes
        for k in (-1, 0, 1):
            v += Mesh().face((s * 206 + k * 40 - 34, 70, front + 20), (s * 206 + k * 40 + 34, 70, front + 20), (s * 206 + k * 40 + 34, 122, front + 22), (s * 206 + k * 40 - 34, 122, front + 22), mat="tuft", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    v += box(-120, -10, front, 120, 14, front + 96, "stone", skip=("bottom",)) + box(-62, 14, front + 24, 62, 18, front + 84, "patchwork", skip=("bottom",))
    v += beam((146, 226, front), (146, 226, front + 58), 14, "iron") + cbox(146, 146, front + 50, 38, 58, 38, "lamp", skip=("top", "bottom")) + cbox(146, 204, front + 50, 54, 14, 54, "iron") + cbox(146, 138, front + 50, 46, 9, 46, "iron")
    c = prism([(-330, -40), (-330, front + 20), (330, front + 20), (330, -40)], -20, 250, "plaster", bottom=False) + box(-120, -20, front, 120, 14, front + 96, "stone")
    # its letter box, by the way to the door
    v += cbox(-236, -10, 190, 22, 110, 22, "bark") + cbox(-236, 100, 190, 52, 40, 80, "red") + box(-206, 124, 176, -202, 156, 200, "white")
    c += cbox(-236, -10, 190, 50, 150, 70, "wood")
    return Mesh(), v, c


HOLE_RING, HOLE_DEG = P.HILL_HOUSE
at_wall(hill_house(), HOLE_RING, HOLE_DEG, "hill_house")
for s_ in (-1, 1):
    a.light(*wall_point(HOLE_RING, HOLE_DEG, s_ * 206, 120, 190), (1.0, .66, .30), 560, .8)
glows.append(wall_point(HOLE_RING, HOLE_DEG, 146, 175, 92))
at_wall((Mesh(), H.tube([(120, 320, -150), (120, 420, -150), (138, 446, -150), (138, 520, -150)], 24, 8, "iron") + cone(138, 536, -150, 46, 34, 8, "iron"), cylinder(130, 330, -150, 34, 200, 6, "iron")), HOLE_RING, HOLE_DEG, "hill_chimney")
SMOKE.append(wall_point(HOLE_RING, HOLE_DEG, 138, 560, -150))


# == the spring: out of a pipe in the white wall, down over the terraces, into a trough at the road
def spring():
    v, c, w_ = Mesh(), Mesh(), 92
    deg = P.SPRING
    r_ = [P.wobble(deg, q[0]) for q in P.TERRACES]
    y_ = [P.BASE_Y] + [q[1] for q in P.TERRACES]
    st = lambda *k, **kw: box(*k, **kw)
    def fall(z0, y0, z1, y1, w):
        m = Mesh()
        steps = [(z0 - 26, y0), (z0, y0 - 4), (lerp(z0, z1, .6), lerp(y0, y1, .28)), (z1, lerp(y0, y1, .65)), (z1 + 4, y1)]
        run_ = 0
        for (za, ya), (zb, yb) in zip(steps, steps[1:]):
            l_ = math.hypot(zb - za, yb - ya)
            m.face((-w / 2, yb, zb), (w / 2, yb, zb), (w / 2, ya, za), (-w / 2, ya, za), mat="rill_fall", uv=[(0, -run_ - l_), (w, -run_ - l_), (w, -run_), (0, -run_)], smooth=True)
            run_ += l_
        s_ = w * 1.9
        for k, q in enumerate((1.0, .6)):
            m.face((-s_ * q / 2, y1 + 5 + 3 * k, z1 + s_ * q / 2), (s_ * q / 2, y1 + 5 + 3 * k, z1 + s_ * q / 2), (s_ * q / 2, y1 + 5 + 3 * k, z1 - s_ * q / 2), (-s_ * q / 2, y1 + 5 + 3 * k, z1 - s_ * q / 2), mat="foam", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        return m
    def rill(za, zb, y):
        m = Mesh().face((-w_ / 2, y + 8, zb), (w_ / 2, y + 8, zb), (w_ / 2, y + 8, za), (-w_ / 2, y + 8, za), mat="rill", uv=[(0, -zb), (w_, -zb), (w_, -za), (0, -za)])
        n_ = max(2, round((zb - za) / 105))
        for s in (-1, 1):  # stones along both sides
            for k in range(n_):
                z_ = lerp(za, zb, (k + .5) / n_)
                m += bevel_box(s * (w_ / 2 + 15 + 4 * math.sin(k * 2.7)), y - 20, z_, 40, 46 + 8 * math.sin(k * 1.9 + s), 84, 9, "stone", 6 * math.sin(k * 3.1 + s))
        return m
    # the pipe: a lion would be too much for a miller. A barrel's lid with a spout
    v += cylinder(0, 0, 0, 78, 26, 10, {"top": "endgrain", "side": "iron"}).rot_x(90).move(0, y_[3] + 232, r_[3] - 8)
    v += H.tube([(0, y_[3] + 232, r_[3]), (0, y_[3] + 232, r_[3] + 50), (0, y_[3] + 214, r_[3] + 72)], 24, 8, "brass")
    v += fall(r_[3] + 66, y_[3] + 212, r_[3] + 100, y_[3] + 8, 40)
    for i in (2, 1, 0):  # over the terrace, then over its edge in a wooden spout
        z0 = r_[i + 1] + 70
        v += rill(z0, r_[i] - 40, y_[i + 1])
        v += box(-w_ / 2 - 14, y_[i + 1] - 26, r_[i] - 70, w_ / 2 + 14, y_[i + 1] + 3, r_[i] + 62, "planks")
        for s in (-1, 1):
            v += box(s * (w_ / 2 + 14) - 9, y_[i + 1] - 26, r_[i] - 70, s * (w_ / 2 + 14) + 9, y_[i + 1] + 40, r_[i] + 62, "beam")
        v += Mesh().face((-w_ / 2, y_[i + 1] + 14, r_[i] + 60), (w_ / 2, y_[i + 1] + 14, r_[i] + 60), (w_ / 2, y_[i + 1] + 10, r_[i] - 44), (-w_ / 2, y_[i + 1] + 10, r_[i] - 44), mat="rill", uv=[(0, -r_[i] - 60), (w_, -r_[i] - 60), (w_, -r_[i] + 44), (0, -r_[i] + 44)])
        v += fall(r_[i] + 62, y_[i + 1] + 14, r_[i] + 110, y_[i] + (8 if i else 74), w_)
        c += box(-w_ / 2 - 20, y_[i + 1] - 26, r_[i] - 10, w_ / 2 + 20, y_[i + 1] + 2, r_[i] + 62, "deck")
    # trough
    zt = r_[0] + 128
    v += lathe([(168, -30), (160, 80), (126, 84), (118, 30)], 10, ["drystone", "stone", "dark"], smooth=True).move(0, y_[0], zt) + disc(0, y_[0] + 66, zt, 124, 10, "well_water")
    c += cylinder(0, y_[0] - 20, zt, 166, 102, 8, "stone")
    return Mesh(), v, c


put(spring(), P.MILL[0], 0, P.MILL[1], P.SPRING, "spring")
