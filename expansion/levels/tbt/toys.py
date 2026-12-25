"""Shapes that turn up all over the playroom. Every function returns a Mesh standing on y = 0 around the origin unless it says otherwise."""
import math

from mesh import *  # noqa: F401,F403
from mesh import Mesh, TAU, lerp, norm, cross, length  # noqa: F401
import art


def block(L, size, sides, color="red", top=None, bevel=None, skip=(), h=None):
    """Alphabet block. sides: up to five characters (or "star", "moon", "ball") for front, right, back, left, top; they
    are repeated when there are fewer. skip: hidden faces, by the names box() uses."""
    b = size * 0.055 if bevel is None else bevel
    sides = sides if isinstance(sides, (list, tuple)) else list(sides)
    cols = color if isinstance(color, (list, tuple)) else [color]
    mat = lambda i: art.letter(L, sides[i % len(sides)], cols[i % len(cols)])
    s, h = size / 2, h or size
    rim = "shelf"
    out = Mesh()
    y0 = b if "bottom" not in skip else 0
    for i, name in enumerate(("front", "right", "back", "left")):
        if name in skip:
            continue
        q = Mesh().face((-s + b, y0, s), (s - b, y0, s), (s - b, h - b, s), (-s + b, h - b, s), mat=mat(i))
        q.face((-s + b, h - b, s), (s - b, h - b, s), (s - b, h, s - b), (-s + b, h, s - b), mat=rim)
        if y0:
            q.face((-s + b, 0, s - b), (s - b, 0, s - b), (s - b, b, s), (-s + b, b, s), mat=rim)
        q.face((s - b, y0, s), (s, y0, s - b), (s, h - b, s - b), (s - b, h - b, s), mat=rim)
        q.face((s - b, h - b, s), (s, h - b, s - b), (s - b, h, s - b), mat=rim)
        out += q.rot_y(90 * i)
    out.face((-s + b, h, s - b), (s - b, h, s - b), (s - b, h, -s + b), (-s + b, h, -s + b), mat=top or mat(4 if len(sides) > 4 else 0))
    return out


def solid_block(size, h=None):
    """Its collision."""
    return cbox(0, 0, 0, size, h or size, size)


def book(w, h, d, color, kind=0, cover=None):
    """Standing book: w thick (x), h high, d deep (z); the spine faces +z."""
    c = f"cloth_{color}"
    o = min(14, w * 0.12)
    out = box(-w / 2, 0, -d / 2, w / 2, h, d / 2, {"side": c, "front": f"spine{kind}_{color}", "top": c}, skip=("bottom", "back"))
    out.faces[0].mat = "pages"  # top: pages, framed by the covers
    t = out.faces[0]
    x = w / 2 - o
    t.pts = [(-x, h - o, d / 2 - o), (x, h - o, d / 2 - o), (x, h - o, -d / 2), (-x, h - o, -d / 2)]
    for s in (-1, 1):
        q = Mesh().face((x, h, d / 2 - o), (w / 2, h, d / 2 - o), (w / 2, h, -d / 2), (x, h, -d / 2), mat=c)
        q.face((x, h - o, d / 2 - o), (x, h, d / 2 - o), (x, h, -d / 2), (x, h - o, -d / 2), mat=c)
        out += q if s > 0 else q.scale(-1, 1, 1)
    out.face((-w / 2, h, d / 2), (w / 2, h, d / 2), (w / 2, h, d / 2 - o), (-w / 2, h, d / 2 - o), mat=c)
    out.face((-x, h - o, d / 2 - o), (-x, h, d / 2 - o), (x, h, d / 2 - o), (x, h - o, d / 2 - o), mat=c)
    out.face((w / 2, 0, -d / 2), (-w / 2, 0, -d / 2), (-w / 2, h, -d / 2), (w / 2, h, -d / 2), mat="pages")
    return out


def lying_book(w, t, d, color, spine="front"):
    """Book lying flat: w along x, t thick, d along z, spine towards +z before turning."""
    c, o = f"cloth_{color}", min(34, t * 0.16)
    out = box(-w / 2, 0, -d / 2, w / 2, o, d / 2, c, skip=("bottom",))
    out += box(-w / 2, t - o, -d / 2, w / 2, t, d / 2, c)
    out += box(-w / 2 + o, o, -d / 2 + o, w / 2 - o, t - o, d / 2, {"side": "pages", "front": c}, skip=("top", "bottom"))
    turn = {"front": 0, "right": 90, "back": 180, "left": 270}[spine]
    return out.rot_y(turn)


def crayon(r, l, color, n=8):
    """Upright crayon with its tip up."""
    wax = f"plastic_{color}"
    body = l * 0.82
    out = lathe([(r * 0.92, 0), (r * 0.92, l * 0.03), (r, l * 0.03), (r, body)], n, [wax, wax, f"crayon_{color}"], smooth=False)
    out += lathe([(r, body), (r * 0.86, body), (r * 0.36, l * 0.97), (0, l)], n, wax, smooth=False)
    out.face(*[(x, 0, z) for x, z in reversed(circle(0, 0, r * 0.92, n))], mat=wax)
    return out


def crayon_col(r, l, n=6):
    return cylinder(0, 0, 0, r, l * 0.9, n, "plastic_red", r * 0.5)


def brick(nx, nz, color, h=170, unit=200, studs=True):
    """Building brick; the studs on top are painted."""
    m = f"plastic_{color}"
    x, z, b = nx * unit / 2, nz * unit / 2, 12
    out = box(-x, 0, -z, x, h - b, z, m, skip=("top", "bottom"))
    lo, hi = [(x, z), (-x, z), (-x, -z), (x, -z)], [(x - b, z - b), (b - x, z - b), (b - x, b - z), (x - b, b - z)]
    for i in range(4):
        j = (i + 1) % 4
        out.face((lo[j][0], h - b, lo[j][1]), (lo[i][0], h - b, lo[i][1]), (hi[i][0], h, hi[i][1]), (hi[j][0], h, hi[j][1]), mat=m)
    out.face(*[(px, h, pz) for px, pz in (hi[1], hi[0], hi[3], hi[2])], mat=f"stud_{color}" if studs else m,
             uv=[(px + x, z - pz) for px, pz in (hi[1], hi[0], hi[3], hi[2])])
    return out


def brick_col(nx, nz, h=170, unit=200):
    return cbox(0, 0, 0, nx * unit, h, nz * unit)


def shade(x, z, w, d=None, yaw=0, y=1.5, square=False):
    """Soft dark patch on a flat floor under something."""
    d = d or w
    q = Mesh().face((-w / 2, 0, d / 2), (w / 2, 0, d / 2), (w / 2, 0, -d / 2), (-w / 2, 0, -d / 2),
                    mat="shadow_box" if square else "shadow", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    return q.rot_y(yaw).move(x, y, z)


def soldier(coat="red"):
    """Tin soldier, 420 high."""
    out = cylinder(0, 0, 0, 105, 24, 10, "paint_green", smooth=False, bottom=False)
    for s in (-1, 1):
        out += cylinder(s * 30, 24, 0, 27, 110, 6, "paint_blue", bottom=False, top=False)
        out += cylinder(s * 84, 150, 0, 20, 96, 6, f"paint_{coat}", 24, bottom=True)
        out += sphere(s * 84, 146, 0, 22, 6, 3, "paint_white")
    out += cylinder(0, 130, 0, 56, 130, 8, f"paint_{coat}", 66)
    out += box(-12, 140, 50, 12, 258, 70, "paint_white", skip=("back", "bottom"))
    out += cylinder(0, 262, 0, 46, 62, 8, "paint_cream", 48)
    out += cylinder(0, 318, 0, 54, 92, 8, "black", 60)
    out += box(-26, 306, 44, 26, 322, 78, "black", skip=("back",))
    out += box(-10, 340, 52, 10, 374, 64, "paint_yellow", skip=("back",))
    return out


def ball(r, a, b, n=12, rings=8):
    """Beach ball with six coloured gores."""
    out = sphere(0, r, 0, r, n, rings, f"plastic_{a}")
    for f in out.faces:
        cx = sum(p[0] for p in f.pts) / len(f.pts)
        cz = sum(p[2] for p in f.pts) / len(f.pts)
        k = int((math.atan2(cx, cz) / TAU % 1) * 6 + 1e-6)
        y = sum(p[1] for p in f.pts) / len(f.pts)
        if y > 1.93 * r or y < 0.07 * r:
            f.mat = "plastic_white"
        else:
            f.mat = f"plastic_{(a, 'white', b, 'white', a, 'white')[k] if a != b else (a, 'white')[k % 2]}"
    return out


def stacking_rings(r=560, h=170, colors=("red", "orange", "yellow", "green", "blue")):
    """Tower of rings on a peg: each ring a step."""
    out = cylinder(0, 0, 0, r * 1.05, 70, 16, "paint_white", bottom=False, smooth=False)
    y, rr = 70, r * 0.95
    for c in colors:
        prof = [(rr * 0.88, y), (rr, y + h * 0.5), (rr * 0.9, y + h)]
        out += lathe(prof, 12, f"plastic_{c}")
        out.face(*[(x, y + h, z) for x, z in circle(0, 0, rr * 0.9, 12)], mat=f"plastic_{c}")
        y += h
        rr *= 0.8
    out += sphere(0, y + 60, 0, 110, 10, 6, "plastic_red")
    return out


def stacking_rings_col(r=560, h=170, n=5):
    out = cylinder(0, 0, 0, r * 1.05, 70, 12, bottom=False)
    y, rr = 70, r * 0.95
    for i in range(n):
        out += cylinder(0, y, 0, rr * 0.94, h, 12, bottom=False)
        y += h
        rr *= 0.8
    return out + cylinder(0, y, 0, 90, 150, 6, bottom=False, r2=60)


def book_tent(w, l, color):
    """Open book standing like a tent: ridge along x, w long; each cover l long. Returns (visual, collision)."""
    a = math.radians(36)
    dz, dy = l * math.cos(a), l * math.sin(a)
    vis, t = Mesh(), 34
    n = (0, math.cos(a), math.sin(a))
    for s in (1, -1):
        p = [(-w / 2, 0, dz), (w / 2, 0, dz), (w / 2, dy, 0), (-w / 2, dy, 0)]
        q = [(x, y - n[1] * t, z - n[2] * t) for x, y, z in p]
        q[0], q[1] = (-w / 2, 0, dz - t / math.sin(a)), (w / 2, 0, dz - t / math.sin(a))
        m = Mesh().face(*p, mat=f"cloth_{color}")
        m.face(q[1], q[0], q[3], q[2], mat="pages")
        for x, i, j in ((w / 2, 1, 2), (-w / 2, 0, 3)):
            f = (p[i], q[i], q[j], p[j])
            m.face(*(f if x > 0 else f[::-1]), mat=f"cloth_{color}")
        vis += m if s > 0 else m.rot_y(180)
    return vis


def button(r, h, color):
    out = cylinder(0, 0, 0, r, h, 10, f"plastic_{color}", bottom=False)
    for i in range(4):
        a = TAU * i / 4 + 0.785
        out += cylinder(math.cos(a) * r * 0.32, h, math.sin(a) * r * 0.32, r * 0.13, 3, 4, "black", bottom=False)
    return out


TEDDY_NECK = (0, 900, 40)     # where the head sits; it is a model of its own and turns


def teddy():
    """Sitting bear without his head, facing +z; with it about 1500 high."""
    f, l = "fur", "fur_light"
    out = sphere(0, 480, 0, 430, 10, 6, f, 500)
    belly = sphere(0, 455, 128, 330, 12, 8, l, 385)
    out += belly.remove(lambda n, c: c[2] < 120)
    seam = [(0, 455 + 385 * math.sin(t), 128 + 330 * math.cos(t) + 3) for t in (-0.95, -0.6, -0.25, 0.1, 0.45, 0.8)]
    out += tube(seam, 9, 4, "oak_dark", caps=False)
    for (x, y, z) in seam[1:-1]:
        out += box(-34, -6, -4, 34, 6, 12, "oak_dark", skip=("back",)).move(x, y, z)
    for s in (-1, 1):
        out += sphere(s * 420, 640, 130, 165, 7, 4, f, 290).rot_x(0)
        out += sphere(s * 300, 170, 500, 185, 7, 4, f, 175).scale(1, 1, 1)
        out += sphere(s * 300, 200, 640, 130, 6, 4, l, 150)
    # bow tie
    for s in (-1, 1):
        w = Mesh()
        a, b, c, d = (0, 880, 390), (s * 270, 760, 380), (s * 270, 1000, 380), (0, 940, 390)
        top = (s * 150, 885, 455)
        for p, q in ((a, b), (b, c), (c, d)):
            w.face(p, q, top, mat="cloth_red")
        out += w if s > 0 else w.flip()
    out += sphere(0, 895, 425, 66, 6, 4, "cloth_red")
    return out


def teddy_head():
    """Origin at the neck."""
    f, l = "fur", "fur_light"
    out = sphere(0, 1190, 40, 370, 12, 8, f, 340)
    out += sphere(0, 1110, 330, 165, 10, 5, l, 135)
    out += sphere(0, 1190, 478, 58, 7, 4, "black", 42)
    out += tube([(0, 1150, 498), (0, 1090, 494), (-62, 1112, 470)], 7, 4, "oak_dark", caps=False) + tube([(0, 1090, 494), (62, 1112, 470)], 7, 4, "oak_dark", caps=False)
    for s in (-1, 1):
        out += sphere(s * 285, 1470, 20, 140, 8, 5, f)
        out += sphere(s * 285, 1470, 70, 98, 7, 4, l)
        out += sphere(s * 150, 1270, 345, 42, 8, 5, "black") + sphere(s * 150 + 12, 1286, 382, 9, 5, 3, "cloth_white")
    x, y, z = TEDDY_NECK
    return out.move(-x, -y, -z)


def teddy_col(depth=0):
    """One closed lump: legs and belly fill down to the mattress (depth below the bear's seat), and nothing hangs over, or
    Mario drops into a crack between leg and belly and never gets out."""
    legs = [(-490, 300), (-490, 700), (-390, 760), (390, 760), (490, 700), (490, 300), (430, -430), (-430, -430)]
    out = prism(legs, -depth, 335, "fur", bottom=False)
    out += cylinder(0, 335, 0, 500, 565, 8, "fur", 350, bottom=False)
    out += cylinder(0, 900, 40, 350, 630, 8, "fur", 250, bottom=False)
    return out
