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


def crossed(w, h, mat="fir", turn=0):
    """Two crossed pictures; the material shows both sides."""
    m = Mesh()
    for i in range(2):
        m += Mesh().face((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0), mat=mat, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]).rot_y(90 * i + turn)
    return m


def post(x, z, r, y0, y1, mat, n=4, r2=None):
    return cylinder(x, y0, z, r, y1 - y0, n, mat, r2=r2, smooth=n > 4, top=False, bottom=False)


def lantern(h=430, arm=False, paint="iron", lamp="lamp"):
    """Lamp post. The light is the caller's: park.lamp() adds glow, pool and baked light."""
    m = cylinder(0, 0, 0, 34, 40, 5, paint, r2=18, bottom=False, top=False) + post(0, 0, 14, 30, h, paint, 3)
    m += cylinder(0, h, 0, 20, 14, 4, paint, r2=34, top=False) + cylinder(0, h + 12, 0, 26, 62, 4, lamp, r2=38, smooth=False, top=False, bottom=False)
    return m + cone(0, h + 74, 0, 52, 44, 4, paint, smooth=False)


def crate(s=170, h=None):
    return cbox(0, 0, 0, s, h or s, s, "crate", skip=("bottom",))


def barrel(r=62, h=170):
    return lathe([(r * 0.82, 0), (r, h * 0.5), (r * 0.82, h)], 8, "barrel") + disc(0, h, 0, r * 0.82, 8, "dark_wood")


def bench():
    m = cbox(0, 58, 0, 240, 14, 80, "planks") + cbox(0, 90, -42, 240, 60, 12, "planks")
    for x in (-95, 95):
        m += cbox(x, 0, -10, 16, 58, 70, "iron", skip=("top", "bottom")) + cbox(x, 72, -42, 14, 30, 10, "iron", skip=("top", "bottom"))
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
               uv=[(0, 0), (l, 0), (l, 150), (0, 150)])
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
    return m + sign_board(sign, 400, 180).move(0, 440, z + 62)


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
    m = lathe([(r, -14), (r, 14)], 10, "dark_wood").rot_x(90)
    for s in (1, -1):
        m += Mesh().face(*[(r * math.sin(TAU * i / 10) * s, r * math.cos(TAU * i / 10), 14 * s) for i in range(10)][::-1], mat="hub",
                         uv=[(0.5 + 0.5 * math.sin(TAU * i / 10), 0.5 + 0.5 * math.cos(TAU * i / 10)) for i in range(10)][::-1])
    return m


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
    x, z, top = w / 2 + 44, d / 2 + 34, 105 + h
    m = box(-w / 2 - 26, 0, -d / 2 - 40, w / 2 + 26, 105 + h - 40, d / 2 + 40, skip=("bottom",))
    prof = [(px * z, top + py * 105) for px, py in BARREL_ROOF if abs(px) in (1.0, 0.5, 0.0)]
    for (za, ya), (zb, yb) in zip(prof, prof[1:]):
        m.face((-x, ya, -za), (x, ya, -za), (x, yb, -zb), (-x, yb, -zb))
    for s in (-1, 1):
        cap = [(s * x, y, -zz) for zz, y in prof]
        m.face(*(cap[::-1] if s < 0 else cap))
    m.face((-x, top, z), (-x, top, -z), (x, top, -z), (x, top, z))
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
        m.face((a[0], wall - 105, a[1]), (b[0], wall - 105, b[1]), (b[0], wall - 18, b[1]), (a[0], wall - 18, a[1]), mat=edge, uv=[(0, 0), (l, 0), (l, 150), (0, 150)])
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
    m += sphere(0, 535, 0, 24, 6, 4, "lamp")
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
    return t.move(-(x0 + x1) / 2, -y0, 0).warp(lambda p: (p[0] * k, p[1] * k, p[2]))


def fir_solid(h=700):
    return post(0, 0, 40, -30, h, None)


def duck(s=1.0):
    m = sphere(0, 16, 0, 34, 6, 3, "duck", ry=22) + sphere(0, 52, 18, 20, 5, 3, "duck")
    m += cone(0, 0, 0, 9, 18, 4, "duck_bill", bottom=False).rot_x(90).move(0, 50, 34)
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
