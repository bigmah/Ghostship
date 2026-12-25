"""Things a fairground is full of. Every function returns a Mesh standing on y = 0 round the origin, front towards +z."""
import math

from sm64kit import *          # noqa: F401,F403


def tie(points, sag, n=4):
    """A cable hanging between two points."""
    a, b = points
    return [tuple(p + (q - p) * i / n - (sag * 4 * (i / n) * (1 - i / n) if k == 1 else 0) for k, (p, q) in enumerate(zip(a, b))) for i in range(n + 1)]


def string(a, b, sag=90, n=4, drop=120, mat="string"):
    """A cable of bulbs between two points, as one hanging strip."""
    m, run = Mesh(), 0.0
    path = tie((a, b), sag, n)
    for p, q in zip(path, path[1:]):
        l = math.dist(p, q)
        m.face((p[0], p[1] - drop, p[2]), (q[0], q[1] - drop, q[2]), q, p, mat=mat, uv=[(run, 0), (run + l, 0), (run + l, drop), (run, drop)])
        run += l
    return m


V0, V1 = 0.014, 0.986                                  # a cut-out's lower and upper edge: a little inside, or the opposite edge of the picture shines through


def crossed(w, h, mat="fir", turn=0):
    """Two crossed pictures; the material shows both sides."""
    m = Mesh()
    for i in range(2):
        m += Mesh().face((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0), mat=mat, uv=[(0, V0), (1, V0), (1, V1), (0, V1)]).rot_y(90 * i + turn)
    return m


def spruce(s=1.0, turn=0):
    """A fir with a body: four storeys of hanging twigs round a trunk, 900 * s high."""
    m = post(0, 0, 34 * s, -20, 300 * s, "dark_wood", 5, r2=24 * s)
    for i, (r, y0, y1, top) in enumerate(((262, 120, 440, 52), (214, 318, 612, 40), (160, 508, 772, 26), (104, 676, 912, 0))):
        n = 8 if i < 3 else 6
        ring_ = lambda rr, y, half: [(rr * s * math.sin(TAU * (j + half) / n), y * s + (18 * s * (j % 2) if rr > 60 else 0), rr * s * math.cos(TAU * (j + half) / n)) for j in range(n)]
        low, high = ring_(r, y0, 0.5 * (i % 2)), ring_(top, y1, 0.5 * (i % 2))
        for j in range(n):
            q = (j + 1) % n
            u0, u1 = 2 * j / n, 2 * (j + 1) / n
            if top:
                m.face(low[j], low[q], high[q], high[j], mat="fir_skirt", uv=[(u0, V0), (u1, V0), (u1, V1), (u0, V1)], smooth=True)
            else:
                m.face(low[j], low[q], (0, y1 * s, 0), mat="fir_skirt", uv=[(u0, V0), (u1, V0), ((u0 + u1) / 2, V1)], smooth=True)
    return m.rot_y(turn)


def beam_planes(r0, r1, length_, mat="skybeam", planes=3, n=5, fade=1.0):
    """A ray along +y out of soft pictures through its axis, wide r0 at the lamp and r1 at the end. fade: 1 = it ends in nothing, less = it reaches a wall or floor."""
    m = Mesh()
    for i in range(planes):
        q = Mesh()
        for j in range(n):
            a, b = j / n, (j + 1) / n
            wa, wb, va, vb = r0 + (r1 - r0) * a, r0 + (r1 - r0) * b, a * fade, b * fade
            q.face((-wa, length_ * a, 0), (0, length_ * a, 0), (0, length_ * b, 0), (-wb, length_ * b, 0), mat=mat, uv=[(0, va), (0.5, va), (0.5, vb), (0, vb)])
            q.face((0, length_ * a, 0), (wa, length_ * a, 0), (wb, length_ * b, 0), (0, length_ * b, 0), mat=mat, uv=[(0.5, va), (1, va), (1, vb), (0.5, vb)])
        m += q.rot_y(180 * i / planes)
    return m


def post(x, z, r, y0, y1, mat, n=4, r2=None):
    return cylinder(x, y0, z, r, y1 - y0, n, mat, r2=r2, smooth=n > 4, top=False, bottom=False)


def globe(x, y, z, r, n=8, rings=5, mat="lamp", ry=None, **kw):
    """The glass ball of a lamp: brightest a little below its middle, amber towards the top and the rim below."""
    h = ry or r

    def glass(q):
        t = abs((q[1] - y) / h + 0.15)
        k = smoothstep(0.15, 1.1, t)
        return (1 - 0.10 * k, 1 - 0.36 * k, 1 - 0.62 * k) if mat != "lamp_blue" else (1 - 0.55 * k, 1 - 0.36 * k, 1 - 0.06 * k)

    return sphere(x, y, z, r, max(n, 8), max(rings, 5), mat, ry=ry, **kw).paint(col=glass)


def lantern(h=430, arm=False, paint="iron", lamp="lamp"):
    """Lamp post. The light is the caller's: park.lamp() adds glow, pool and baked light."""
    m = post(0, 0, 26, 0, h, paint, 3, r2=11)
    m += cylinder(0, h - 4, 0, 22, 78, 4, lamp, r2=38, smooth=False, top=False, bottom=False)
    return m + cone(0, h + 74, 0, 52, 44, 4, paint, smooth=False, bottom=False)


def crate(s=170, h=None):
    return cbox(0, 0, 0, s, h or s, s, "crate", skip=("bottom",))


def barrel(r=62, h=170):
    return lathe([(r * 0.82, 0), (r, h * 0.5), (r * 0.82, h)], 7, "barrel") + disc(0, h, 0, r * 0.82, 7, "dark_wood")


def bench():
    m = cbox(0, 58, 0, 240, 14, 80, "planks") + cbox(0, 90, -42, 240, 60, 12, "planks")
    for x in (-95, 95):
        m += cbox(x, 0, -10, 16, 58, 60, "iron", skip=("top", "bottom")) + cbox(x, 58, -50, 14, 80, 6, "iron", skip=("top", "bottom", "front", "left", "right"))
    return m


def sign_board(mat, w, h, thick=24, edge="gold"):
    """A sign standing on y = 0 with its picture on the front."""
    m = cbox(0, 0, -thick / 2, w, h, thick, {"side": edge, "back": "planks_up"}, skip=("front",))
    return m + picture(0, h / 2, 0, w, h, mat)


def awning(w, d, y0, y1, cloth, edge, over=55):
    """Gabled canvas roof with a scalloped edge: ridge along x."""
    x, z, m = w / 2 + over, d / 2 + over, Mesh()
    m.face((-x, y0, z), (x, y0, z), (x, y1, 0), (-x, y1, 0), mat=cloth)
    m.face((x, y0, -z), (-x, y0, -z), (-x, y1, 0), (x, y1, 0), mat=cloth)
    m.face((x, y0, z), (x, y0, -z), (x, y1, 0), mat=cloth)
    m.face((-x, y0, -z), (-x, y0, z), (-x, y1, 0), mat=cloth)
    m.face((-x, y0, z), (-x, y0, -z), (x, y0, -z), (x, y0, z), mat="dark_wood")
    for a, b in (((-x, z), (x, z)), ((x, z), (x, -z)), ((x, -z), (-x, -z)), ((-x, -z), (-x, z))):
        l = math.dist(a, b)
        m.face((a[0], y0 - 105, a[1]), (b[0], y0 - 105, b[1]), (b[0], y0 + 6, b[1]), (a[0], y0 + 6, a[1]), mat=edge,
               uv=[(0, 5), (l, 5), (l, 150), (0, 150)])
    return m


def stall(sign, cloth="red", paint="red_panel", w=740, d=460, goods="shelf"):
    """Booth with counter, shelves and awning. The roof is a shallow gable that can be walked on."""
    x, z = w / 2, d / 2
    m = box(-x, 0, -z, x, 400, -z + 24, {"side": "planks_up", "front": goods}, skip=("bottom", "top"))
    for s in (-1, 1):
        m += box(s * x, 0, -z, s * (x - 24), 400, z - 150, {"side": "planks_up"}, skip=("bottom", "top"))
        m += post(s * (x - 16), z - 16, 16, 0, 400, "white_wood")
    m += box(-x, 0, z - 120, x, 108, z - 26, {"side": paint, "top": "planks"}, skip=("bottom",))
    m += awning(w, d, 400, 500, f"{cloth}_cloth", f"{cloth}_edge")
    m += quad((-x, 400, z - 14), (x, 400, z - 14), (x, 460, z - 14), (-x, 460, z - 14), "bulbs")
    return m + sign_board(sign, 400, 180).move(0, 440, z + 62) + GOODS.get(sign[5:], Mesh).__call__().move(0, 108, z - 73)


def hoopla_goods():
    """Three pegs, two of them with a ring, and a bottle to win."""
    m = Mesh()
    for i, (x, c) in enumerate(((-215, "red_paint"), (-75, "blue_paint"), (75, "gold_paint"))):
        m += cylinder(x, 0, 0, 34, 12, 8, c, smooth=False, bottom=False) + cone(x, 12, 0, 17, 84, 6, "cream_paint", bottom=False)
        if i != 1:
            m += torus(x, 26, 0, 27, 6, 10, 4, "gold" if i else "red_paint")
    return m + lathe([(26, 0), (26, 46), (10, 66), (10, 88)], 7, "green_panel", 225, 0) + torus(232, 8, 14, 30, 6, 10, 4, "blue_paint").move(-80, 0, 20)


def toffee_goods():
    """A tray of toffee apples, sticks up."""
    m = box(-270, 0, -34, 270, 16, 34, {"side": "gold", "top": "cream_paint"}, skip=("bottom",))
    for i in range(6):
        x, z = -225 + 90 * i, -12 if i % 2 else 12
        m += sphere(x, 40, z, 26, 8, 6, "toffee", ry=24) + post(x, z, 4, 60, 112, "cream_paint", 3)
    return m


def lemonade_goods():
    """A barrel with a tap, and glasses."""
    m = barrel(58, 126).rot_x(90).move(-190, 62, -56) + cbox(-190, 0, 0, 120, 14, 60, "dark_wood") + strut_(-190, 40, 76)
    for x in (-60, 20, 100, 180):
        m += lathe([(17, 0), (24, 52)], 7, "lemonade", x, 0) + disc(x, 52, 0, 24, 7, "cream_paint")
    return m


def strut_(x, y, z):
    return box(x - 6, y, z - 20, x + 6, y + 12, z + 14, "gold") + box(x - 14, y + 12, z, x + 14, y + 18, z + 8, "gold")


def prize_goods():
    """Stars, a moon and a duck nobody ever wins."""
    m = star_solid(48, 18).move(-220, 48, 0) + star_solid(34, 14, "lamp_blue").rot_y(20).move(-120, 34, 10) + duck(1.35).move(10, 0, 0)
    return m + crescent(56, 20).move(150, 58, 0) + sphere(235, 34, 0, 34, 8, 5, "red_paint")


def lucky_goods():
    """A tub full of sawdust and parcels."""
    m = lathe([(120, 0), (136, 74)], 12, "ring_kerb", smooth=False).scale(1, 1, 0.42) + disc(0, 66, 0, 132, 12, "straw").scale(1, 1, 0.42)
    for x, z, c, t in ((-70, 0, "blue_paint", 20), (-10, 14, "red_paint", 60), (56, -6, "gold_paint", 35)):
        m += cbox(0, 0, 0, 44, 44, 44, c).rot_z(t / 2).rot_y(t).move(x, 56, z)
    return m


GOODS = {"hoopla": hoopla_goods, "toffee": toffee_goods, "lemonade": lemonade_goods, "prizes": prize_goods, "lucky": lucky_goods}


def guest(kind="plain", worried=False):
    """One of the dead public: a ghost of 190 units with a tail, facing +z, floating over y = 0."""
    prof = [(14, 6), (40, 26), (62, 74), (66, 116), (60, 152), (40, 180), (0, 190)]
    m = lathe(prof, 9, "guest").warp(lambda q: (q[0], q[1], q[2] - 34 * max(0, 1 - q[1] / 70) ** 1.5))
    m += picture(0, 124, 61, 78, 78, "guest_worried" if worried else "guest_face", 0, -7)
    for s in (-1, 1):
        a, b = ((s * 58, 92, 16), (s * 84, 150 if worried else 96, 34))
        m += tube([a, lerp(a, b, 0.55), b], 15, 5, "guest", scales=[1.1, 0.95, 0.5])
    if kind == "top":
        m += (cylinder(0, 0, 0, 58, 8, 10, "hat_black") + cylinder(0, 8, 0, 37, 58, 10, "hat_black", r2=41, bottom=False) + lathe([(39, 9), (40, 24)], 10, "red_paint")).rot_z(-9).move(8, 176, -4)
    elif kind == "straw":
        m += (cylinder(0, 0, 0, 68, 8, 10, "straw") + cylinder(0, 8, 0, 40, 34, 10, "straw", bottom=False) + lathe([(42, 9), (42, 22)], 10, "blue_paint")).rot_z(6).move(-4, 174, -4)
        m += Mesh().face((-40, 34, 58), (40, 34, 58), (44, 82, 68), (-44, 82, 68), mat="cream_paint")
    elif kind == "bow":
        for s in (-1, 1):
            m += cone(0, 0, 0, 24, 44, 5, "red_paint", smooth=False).rot_z(s * 90).move(s * 46 + 6, 190, 8)
        m += sphere(6, 190, 8, 15, 6, 4, "gold")
    return m


def stall_solid(w=740, d=460):
    """Simple collision for stall()."""
    x, z = w / 2, d / 2
    m = box(-x, 0, -z, x, 400, -z + 60, skip=("bottom", "top")) + box(-x, 0, z - 120, x, 108, z - 26, skip=("bottom",))
    for s in (-1, 1):
        m += box(s * x, 0, -z, s * (x - 40), 400, z - 150, skip=("bottom", "top"))
    a = awning(w, d, 400, 500, None, None)
    a.faces = a.faces[:5]
    return m + a


def wagon_wheel(r=95):
    return picture(0, 0, 6, 2 * r, 2 * r, "hub") + picture(0, 0, -6, 2 * r, 2 * r, "hub", 180)


BARREL_ROOF = [(-1.0, 0.0), (-0.86, 0.5), (-0.5, 0.88), (0.0, 1.0), (0.5, 0.88), (0.86, 0.5), (1.0, 0.0)]


def caravan(paint="green_panel", w=640, d=330, h=300, roof="red_paint", lit=True):
    """A showman's wagon: long side towards +z, steps and door there."""
    x, z, y0 = w / 2, d / 2, 105
    m = box(-x, y0, -z, x, y0 + h, z, {"side": paint, "bottom": "dark_wood"}, skip=("top",))
    m += box(-x - 26, y0 - 26, -z - 14, x + 26, y0, z + 14, {"side": "gold", "top": "gold", "bottom": "dark_wood"})
    prof = [(px * (z + 34), y0 + h + py * 105) for px, py in BARREL_ROOF]
    for (za, ya), (zb, yb) in zip(prof, prof[1:]):
        m.face((-x - 44, ya, -za), (x + 44, ya, -za), (x + 44, yb, -zb), (-x - 44, yb, -zb), mat=roof, smooth=True)
    for s in (-1, 1):
        cap = [(s * (x + 44), y, -zz) for zz, y in prof]
        m.face(*(cap[::-1] if s < 0 else cap), mat="gold")
    m.face(*[(sx * (x + 44), y0 + h, sz * (z + 34)) for sx, sz in ((-1, 1), (-1, -1), (1, -1), (1, 1))], mat="dark_wood")
    for px in (-190, 190):
        m += picture(px, y0 + 175, z + 3, 120, 120, "window" if lit else "window_dark")
        m += picture(px, y0 + 175, -z - 3, 120, 120, "window" if lit else "window_dark", yaw=180)
    m += picture(0, y0 + 125, z + 3, 130, 240, "door")
    m += cbox(0, 0, z + 60, 170, 52, 80, "planks", skip=("bottom",)) + cbox(0, 0, z + 28, 170, 100, 60, "planks", skip=("bottom",))
    for px in (-x + 120, x - 120):
        for s in (-1, 1):
            m += wagon_wheel().move(px, 95, s * (z + 26))
    m += post(x - 90, -70, 22, y0 + h + 60, y0 + h + 210, "iron", 5) + cone(x - 90, y0 + h + 210, -70, 42, 36, 5, "iron")
    return m


def caravan_solid(w=640, d=330, h=300):
    """One closed body as wide as the roof: a ledge under the eaves would catch whoever jumps at the wagon."""
    x, z, top = w / 2 + 44, d / 2 + 34, 105 + h
    prof = [(px * z, top + py * 105) for px, py in BARREL_ROOF if abs(px) in (1.0, 0.5, 0.0)]
    m = Mesh()
    for (za, ya), (zb, yb) in zip(prof, prof[1:]):
        m.face((-x, ya, -za), (x, ya, -za), (x, yb, -zb), (-x, yb, -zb))
    for s in (-1, 1):
        cap = [(s * x, 0, z), (s * x, 0, -z)] + [(s * x, y, zz) for zz, y in prof]
        m.face(*(cap if s > 0 else cap[::-1]))
        m.face(*[(q, y, s * z) for q, y in ((-x, 0), (x, 0), (x, top), (-x, top))][::s])
    return m + cbox(0, 0, d / 2 + 60, 170, 52, 80, skip=("bottom",))


def popcorn_cart():
    m = box(-110, 60, -65, 110, 170, 65, "red_panel") + box(-104, 170, -60, 104, 300, 60, {"side": "popcorn", "top": "cream_paint"}, skip=("bottom",))
    m += box(-122, 160, -76, 122, 174, 76, "gold")
    for s in (-1, 1):
        for t in (-1, 1):
            m += post(s * 104, t * 60, 9, 170, 330, "gold")
        m += wagon_wheel(70).move(s * 60, 70, 78)
    m += awning(220, 130, 330, 390, "red_cloth", "red_edge", 24)
    m += picture(0, 115, 67, 180, 80, "sign_popcorn")
    return m


def small_tent(r=260, wall=230, peak=560, cloth="blue_cloth", edge="blue_edge", n=8, door=True):
    """Round tent with a dark door towards +z."""
    prof = [(r, 0), (r * 0.97, wall)]
    m = lathe(prof, n, cloth, smooth=False, start=180 / n)
    m += lathe([(r * 1.16, wall - 22), (r * 0.5, wall + (peak - wall) * 0.42), (12, peak)], n, cloth, smooth=False, start=180 / n)
    ring_ = [(x, z) for x, z in circle(0, 0, r * 1.16, n, start=math.pi / n)]
    for a, b in zip(ring_, ring_[1:] + ring_[:1]):
        l = math.dist(a, b)
        m.face((a[0], wall - 105, a[1]), (b[0], wall - 105, b[1]), (b[0], wall - 18, b[1]), (a[0], wall - 18, a[1]), mat=edge, uv=[(0, 5), (l, 5), (l, 150), (0, 150)])
    m += lathe([(r * 0.95, wall - 22), (r * 1.16, wall - 22)], n, "dark_wood", smooth=False, start=180 / n)
    m += sphere(0, peak + 18, 0, 26, 6, 4, "gold") + flag(peak + 30, 130)
    if door:
        z = r * math.cos(math.pi / n) + 4
        w = r * 0.30
        m.face((-w, 0, z), (w, 0, z), (w * 0.72, wall * 0.8, z - 4), (-w * 0.72, wall * 0.8, z - 4), mat="black")
        for s in (-1, 1):
            pts = [(s * w * 1.45, 0, z + 14), (s * w * 0.9, 0, z + 18), (s * w * 0.66, wall * 0.84, z + 4), (s * w * 0.9, wall * 0.84, z + 3)]
            m.face(*(pts if s < 0 else pts[::-1]), mat="gold_cloth")
    return m


def small_tent_solid(r=260, wall=230, peak=560, n=8):
    return lathe([(r, 0), (r, wall - 22), (r * 1.16, wall - 22), (r * 0.5, wall + (peak - wall) * 0.42), (0, peak)], n, None, smooth=False, start=180 / n)


def flag(y=0, h=160, mat="red_paint"):
    m = post(0, 0, 6, y, y + h, "gold")
    q = Mesh().face((0, y + h - 70, 0), (130, y + h - 30, 14), (0, y + h, 0), mat=mat)
    return m + q.two_sided()


def ticket_booth():
    """Octagonal kiosk with a lit window."""
    m = cylinder(0, 0, 0, 150, 30, 8, "gold", smooth=False, bottom=False)
    m += lathe([(130, 30), (130, 330)], 8, "red_panel", smooth=False, start=22.5)
    m += lathe([(190, 320), (110, 400), (10, 520)], 8, "gold_cloth", smooth=False, start=22.5) + lathe([(120, 322), (190, 320)], 8, "dark_wood", smooth=False, start=22.5)
    m += globe(0, 535, 0, 24, 6, 4, "lamp")
    z = 130 * math.cos(math.pi / 8) + 3
    m += picture(0, 200, z, 86, 110, "window")
    m += box(-60, 128, z - 4, 60, 140, z + 40, "gold") + sign_board("sign_tickets", 230, 100, 16).move(0, 330, 176)
    return m


def booth_solid(r=135, h=330):
    return lathe([(r, 0), (r, h), (190, h), (110, h + 70), (0, h + 190)], 8, None, smooth=False, start=22.5)


def slab(outline, z0, z1, front, side, back=None):
    """Extrudes an (x, y) outline, counter-clockwise seen from +z, from z0 (back) to z1 (front)."""
    m = Mesh()
    m.face(*[(x, y, z1) for x, y in outline], mat=front)
    m.face(*[(x, y, z0) for x, y in reversed(outline)], mat=back or side)
    for (xa, ya), (xb, yb) in zip(outline, outline[1:] + outline[:1]):
        m.face((xa, ya, z1), (xa, ya, z0), (xb, yb, z0), (xb, yb, z1), mat=side)
    return m


def ribbon(points, width, z, mat="bulbs"):
    """Flat band of bulbs along (x, y) points, facing +z, on the left of the direction of travel."""
    m, run = Mesh(), 0.0
    n = len(points)
    normals = []
    for i in range(n):
        a, b = points[max(0, i - 1)], points[min(n - 1, i + 1)]
        l = math.dist(a, b) or 1
        normals.append((-(b[1] - a[1]) / l, (b[0] - a[0]) / l))
    for i in range(n - 1):
        a, b, na, nb = points[i], points[i + 1], normals[i], normals[i + 1]
        l = math.dist(a, b)
        m.face((a[0], a[1], z), (b[0], b[1], z), (b[0] + nb[0] * width, b[1] + nb[1] * width, z), (a[0] + na[0] * width, a[1] + na[1] * width, z),
               mat=mat, uv=[(run, 0), (run + l, 0), (run + l, 90), (run, 90)])
        run += l
    return m


def band(cx, cz, r, y0, y1, n, mat="bulbs", start=0, r1=None):
    """Band of bulbs round a drum; a whole number of repeats so that it closes."""
    r1 = r1 or r
    m = Mesh()
    side = 2 * r * math.sin(math.pi / n)
    per = max(1, round(side * n / 360)) * 360 / n
    for i in range(n):
        a, b = math.radians(start) + TAU * i / n, math.radians(start) + TAU * (i + 1) / n
        m.face((cx + r * math.sin(a), y0, cz + r * math.cos(a)), (cx + r * math.sin(b), y0, cz + r * math.cos(b)),
               (cx + r1 * math.sin(b), y1, cz + r1 * math.cos(b)), (cx + r1 * math.sin(a), y1, cz + r1 * math.cos(a)), mat=mat,
               uv=[(per * i, 0), (per * (i + 1), 0), (per * (i + 1), 90), (per * i, 90)])
    return m


def letters(string_, width, depth, mat="lamp", side="red_paint", resolution=1):
    """Solid letters scaled to a width, bottom at y = 0."""
    t = text3d(string_, 100, depth, mat, side, resolution)
    (x0, y0, _), (x1, _, _) = t.bounds()
    k = width / (x1 - x0)
    t = t.remove(lambda n, c: n[2] < -0.9)
    return t.move(-(x0 + x1) / 2, -y0, 0).warp(lambda p: (p[0] * k, p[1] * k, p[2]))


def fir_solid(h=700):
    return post(0, 0, 40, -30, h, None)


def duck(s=1.0):
    m = sphere(0, 0, 0, 30, 8, 5, "duck", ry=21).scale(1, 1, 1.3).move(0, 18, -4) + sphere(0, 52, 20, 20, 8, 5, "duck")
    m += cone(0, 14, -34, 14, 26, 5, "duck") + cone(0, 0, 0, 11, 20, 6, "duck_bill", bottom=False).scale(1, 1, 0.6).rot_x(90).move(0, 49, 36)
    for q in (-1, 1):
        m += sphere(q * 12, 58, 34, 5, 4, 3, "black") + sphere(0, 0, 0, 16, 5, 3, "duck").scale(0.45, 0.8, 1.2).move(q * 30, 24, -6)
    return m.scale(s)


def swan_boat():
    """A pedal boat shaped like a swan."""
    hull = [(-0.0, -150), (-70, -110), (-95, 0), (-70, 110), (0, 170), (70, 110), (95, 0), (70, -110)]
    m = Mesh()
    top, low = [(x, 60, z) for x, z in hull], [(x * 0.7, -10, z * 0.85) for x, z in hull]
    for i in range(8):
        j = (i + 1) % 8
        m.face(low[j], low[i], top[i], top[j], mat="swan", smooth=True)
    m.face(*top[::-1], mat="red_paint") if polygon_normal(top)[1] < 0 else m.face(*top, mat="red_paint")
    neck = [(0, 40, 150), (0, 130, 185), (0, 220, 160), (0, 280, 170), (0, 285, 215)]
    m += tube(neck, 26, 6, "swan", scales=[1.5, 1.0, 0.8, 0.85, 0.9])
    m += cone(0, 0, 0, 14, 40, 5, "duck_bill", bottom=False).rot_x(100).move(0, 282, 235)
    for s in (-1, 1):
        m += slab([(-110, 20), (60, 20), (90, 70), (-150, 130)], -6, 6, "swan", "swan").rot_y(90).move(s * 92, 20, -20)
    return m


def crescent(r=200, depth=50, mat="moon", n=10):
    outer = [(r * math.cos(a), r * math.sin(a)) for a in [math.radians(60 + 240 * i / n) for i in range(n + 1)]]
    end, start = outer[-1], outer[0]
    k = 8
    cx, rr = r * 0.52, math.dist(start, (r * 0.52, 0))
    a0, a1 = math.atan2(end[1], end[0] - cx), math.atan2(start[1], start[0] - cx)
    a0, a1 = a0 % TAU, a1 % TAU
    inner = [(cx + rr * math.cos(a0 + (a1 - a0) * i / k), rr * math.sin(a0 + (a1 - a0) * i / k)) for i in range(1, k)]
    return slab(outer + inner, -depth / 2, depth / 2, mat, "gold", mat)


def star_solid(r=100, depth=40, mat="lamp", side="gold"):
    return slab([(r * (1 if i % 2 == 0 else 0.45) * math.sin(-TAU * i / 10), r * (1 if i % 2 == 0 else 0.45) * math.cos(TAU * i / 10)) for i in range(10)],
                -depth / 2, depth / 2, mat, side, mat)
