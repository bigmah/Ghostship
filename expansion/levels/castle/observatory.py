"""Area 5: the observatory. A twelve-sided room, 2800 across, door in the south (z 1400), painting in the north, under a dome with a slit
open to the east. Walk up the telescope to reach the slit."""
import math
import random

import texgen as tg
import textures as tx
from shell import *
from sm64kit import *
from mesh import polygon_normal

R, WALL_H = 1400, 760            # to the middle of a side; height of the walls
CORNER = R / math.cos(math.radians(15))
SIDE = 2 * R * math.tan(math.radians(15))
OUTLINE = [(CORNER * math.sin(math.radians(t)), CORNER * math.cos(math.radians(t))) for t in range(15, 375, 30)]
TOP = 1880
SLIT_W, SLIT_LO, SLIT_R = 190, 905, 330   # half width of the slit, where it starts, radius where it ends near the top
SCOPE = (560, 330)               # middle of the podium
POD = 375                        # its radius: the ladder stands on it as well
AIM = 21.4                       # the telescope is turned this much from due east, towards the slit
NIGHT = (0.94, 0.96, 1.24)
SCOPE_LIGHT = (1.50, 1.40, 1.36)  # objects get no light from the lamps of the room


def materials(L):
    I = "textures/inside/inside_castle_textures."
    L.material("nightpaper", tex=vanilla(I + "02000"), tile=(375, 800))
    L.material("walnut", tex=tx.walnut(), tile=(250, 210))
    L.material("walnut_plain", tex=tg.planks(32, 32, "#6a3f22", n=2, seed=3, nails=False), tile=180)
    L.material("books", tex=tx.books(), tile=(310, 270))
    L.material("marble", tex=tx.marble(), tile=520)
    L.material("night_checker", tex="checker", tile=205, tint=(0.55, 0.62, 0.95))
    L.material("dome_paint", tex=tx.night_vault(21, 0), tile=640)
    L.material("deep_sky", tex=tx.deep_sky(), tile=1500, shade=False, collide=False)
    L.material("brass", tex=tg.metal(32, 32, "#e6b04a"), envmap=True, tint=(1.0, 0.88, 0.62))
    L.material("brass_flat", tint=(0.90, 0.66, 0.28))
    L.material("brass_dark", tint=(0.50, 0.34, 0.16))
    for i in range(3):
        L.material(f"chart_{i}", tex=tx.star_chart(i + 1), fit=True, collide=False)
    for k in ("moss", "desert", "ice", "rings"):
        L.material("planet_" + k, tex=tx.planet(k), tile=(150, 120), collide=False)
    L.material("sun_ball", tex=tx.embers(), tile=130, shade=False, tint=(1.0, 0.95, 0.8), collide=False)
    L.material("sun_halo", tex=tg.glow(32, 32, "#ffd070", 1.6), fit=True, layer="transparent", shade=False, alpha=0.8, two_sided=True, collide=False)
    L.material("starbeam", tex=tx.beam(), fit=True, shade=False, layer="transparent", alpha=0.17, tint=(0.72, 0.82, 1.0), collide=False, two_sided=True)
    L.material("sky_glass", tint=(0.45, 0.65, 1.0), shade=False, collide=False)
    L.material("paper", tint=(0.94, 0.88, 0.74))


def outline(p, q, w, mat, y):
    """A flat strip on the floor from p to q."""
    dx, dz = q[0] - p[0], q[1] - p[1]
    l = math.hypot(dx, dz)
    nx, nz = -dz / l * w / 2, dx / l * w / 2
    m = Mesh().face((p[0] - nx, y, p[1] - nz), (q[0] - nx, y, q[1] - nz), (q[0] + nx, y, q[1] + nz), (p[0] + nx, y, p[1] + nz), mat=mat)
    return m if polygon_up(m) else m.flip()


def polygon_up(m):
    return polygon_normal(m.faces[0].pts)[1] > 0


def models(L):
    scope_models(L)
    m = sphere(0, 0, 0, 74, 14, 10, "sun_ball") + torus(0, 0, 0, 104, 7, 24, 6, "brass_flat") + torus(0, 0, 0, 96, 5, 24, 6, "brass_flat").rot_x(90)
    for k in range(12):
        t = TAU * k / 12
        m += cone(0, 0, 0, 13, 44, 5, "brass_flat").rot_x(90).rot_y(math.degrees(t)).move(78 * math.sin(t), 0, 78 * math.cos(t))
    m += cylinder(0, 60, 0, 13, 1000, 8, "brass_flat", bottom=False, top=False)
    m += lathe([(16, 78), (30, 84), (30, 98), (16, 104)], 10, "brass_flat") + lathe([(16, 118), (26, 122), (26, 132), (16, 136)], 10, "brass_flat")
    L.model("orrery_sun", lit=False, cull=1500).add("sun", m, col=False)
    for i, (reach, y, rad, mat, extra) in enumerate(((210, 112, 30, "planet_desert", None), (330, 100, 42, "planet_moss", "moon"), (460, 126, 36, "planet_ice", None), (590, 90, 56, "planet_rings", "ring"))):
        g = Mesh() + torus(0, y, 0, 24, 6, 12, 6, "brass_flat") + tube([(0, y, 20), (0, y, reach - 12), (0, y - 14, reach), (0, 0, reach)], 7, 6, "brass_flat")
        g += tube([(0, y, -20), (0, y, -reach * 0.42)], 6, 5, "brass_flat") + sphere(0, y, -reach * 0.42, 22, 8, 6, "brass_flat")
        g += sphere(0, 0, reach, rad, 12, 8, mat)
        if extra == "moon":
            g += tube([(0, 0, reach + 70), (0, 0, reach + 40)], 3, 4, "brass_flat") + sphere(0, 0, reach + 78, 13, 7, 5, "p_white")
        if extra == "ring":
            ring_ = lathe([(rad * 1.30, 0), (rad * 1.85, 0)], 22, "planet_rings").two_sided()
            g += ring_.rot_z(18).rot_x(12).move(0, 0, reach)
        L.model(f"orrery_{i + 1}", lit=False, cull=900).add("arm", g, col=False)
    heavens = lathe([(3300, -300), (3300, 600), (3000, 1500), (2350, 2300), (1300, 2850), (0, 3050)], 20, "deep_sky", smooth=False).flip()
    L.model("heavens", lit=False, cull=6000).add("heavens", heavens, col=False, ao=False)
    arm = Mesh()  # armillary sphere
    arm += torus(0, 0, 0, 92, 6, 22, 6, "brass_flat") + torus(0, 0, 0, 92, 6, 22, 6, "brass_flat").rot_x(90) + torus(0, 0, 0, 92, 6, 22, 6, "brass_flat").rot_z(90)
    arm += torus(0, 0, 0, 84, 9, 22, 4, "p_blue").rot_z(23) + sphere(0, 0, 0, 24, 9, 6, "planet_moss") + tube([(0, -104, 0), (0, 104, 0)], 4, 5, "brass_flat")
    L.model("armillary", lit=False, cull=400).add("armillary", arm.rot_z(14), col=False)


def side(theta):
    """The wall in the direction theta (0 = south, +z; 90 = east, +x)."""
    s, c = math.sin(math.radians(theta)), math.cos(math.radians(theta))
    return Wall(R * s, R * c, theta + 180, SIDE)


def dome(r):
    """Rows of rings, opened to the east for the slit."""
    rows, n = [], 36
    for i in range(12):
        t = i / 11 * math.pi / 2
        rows.append((CORNER * math.cos(t) + 0.0, WALL_H + 46 + (TOP - WALL_H - 46) * math.sin(t)))
    rows[-1] = (0, TOP)
    # a row exactly at both ends of the slit
    def at_y(y):
        s = (y - WALL_H - 46) / (TOP - WALL_H - 46)
        return CORNER * math.sqrt(1 - s * s), y
    def at_r(q):
        return q, WALL_H + 46 + (TOP - WALL_H - 46) * math.sqrt(1 - (q / CORNER) ** 2)
    rows = [p for p in rows if abs(p[1] - SLIT_LO) > 50 and (p[0] == 0 or abs(p[0] - SLIT_R) > 60)] + [at_y(SLIT_LO), at_r(SLIT_R)]
    rows.sort(key=lambda p: p[1])
    shell_, sill, frame_ = Mesh(), Mesh(), Mesh()
    def angles(q):
        d = math.degrees(math.asin(min(1, SLIT_W / max(q, 1)))) if q >= SLIT_R - 1 else 30
        return [90 + d + (360 - 2 * d) * i / n for i in range(n + 1)]
    pt = lambda q, y, a: (q * math.sin(math.radians(a)), y, q * math.cos(math.radians(a)))
    run = [0]
    for p, q in zip(rows, rows[1:]):
        run.append(run[-1] + math.dist(p, q))
    for k in range(len(rows) - 1):
        (r0, y0), (r1, y1) = rows[k], rows[k + 1]
        a0, a1 = angles(r0), angles(r1)
        for i in range(n):
            q = [pt(r0, y0, a0[i]), pt(r0, y0, a0[i + 1]), pt(r1, y1, a1[i + 1]), pt(r1, y1, a1[i])]
            uv = [(math.radians(a0[i]) * 1020, run[k]), (math.radians(a0[i + 1]) * 1020, run[k]), (math.radians(a1[i + 1]) * 1020, run[k + 1]), (math.radians(a1[i]) * 1020, run[k + 1])]
            if r1 == 0:
                q, uv = q[:3], uv[:3]
            shell_.face(*q[::-1], mat="dome_paint", uv=uv[::-1], smooth=True)
        b0, b1 = a0[0], a1[0]
        c0, c1 = 180 - b0, 180 - b1  # the other edge, mirrored at east
        if y0 >= SLIT_LO - 1 and r1 >= SLIT_R - 1:  # open: a brass rim
            for sgn, (e0, e1) in ((1, (b0, b1)), (-1, (c0, c1))):
                p0, p1 = pt(r0, y0, e0), pt(r1, y1, e1)
                o0, o1 = pt(r0 + 90, y0 + 30, 90 + (e0 - 90) * r0 / (r0 + 90)), pt(r1 + 90, y1 + 30, 90 + (e1 - 90) * r1 / (r1 + 90))
                f = (p0, o0, o1, p1)
                frame_.face(*(f if sgn > 0 else f[::-1]), mat="brass_flat")
                frame_ += tube([tuple(v * 0.988 if j != 1 else v for j, v in enumerate(p0)), tuple(v * 0.988 if j != 1 else v for j, v in enumerate(p1))], 15, 6, "brass_flat", caps=False)
        else:
            m = 6
            for i in range(m):
                e = lambda b, i=i: 180 - b + (2 * b - 180) * i / m
                f = lambda b, i=i: 180 - b + (2 * b - 180) * (i + 1) / m
                q = [pt(r0, y0, e(b0)), pt(r0, y0, f(b0)), pt(r1, y1, f(b1)), pt(r1, y1, e(b1))]
                if r1 == 0:
                    q = q[:3]
                shell_.face(*q[::-1], mat="dome_paint", smooth=True)
    ry = at_r(SLIT_R)
    d = math.degrees(math.asin(SLIT_W / SLIT_R))
    sill += tube([pt(SLIT_R * 0.985, ry[1] - 4, 90 - d + 2 * d * i / 6) for i in range(7)], 15, 6, "brass_flat")
    # a balcony in the foot of the slit
    r0, _ = at_y(SLIT_LO)
    sill += box(r0 - 215, SLIT_LO - 26, -SLIT_W, r0 + 210, SLIT_LO, SLIT_W, "walnut_plain")
    sill += box(r0 - 222, SLIT_LO - 32, -SLIT_W - 7, r0 - 204, SLIT_LO + 2, SLIT_W + 7, "brass_flat")
    see, _ = balustrade([(r0 + 202, SLIT_LO, -SLIT_W + 12), (r0 + 202, SLIT_LO, SLIT_W - 12)], 84, posts=(0, 1), post="walnut_plain", knob="brass_flat")
    star = Mesh().face(*[(r0 - 20 + 92 * x, SLIT_LO + 1.5, 92 * z) for x, z in reversed(tg.star_points(0, 0, 1, 0.42, 8))], mat="brass_flat")
    star = (star if polygon_up(star) else star.flip()) + ring(r0 - 20, SLIT_LO + 1, 0, 118, 128, 20, "brass_flat")
    r.prop("balcony", see + star)  # what stops Mario is slit_pane()
    return shell_, frame_ + sill, r0


def slit_pane(r0):
    """What keeps Mario on the balcony: a wall at the parapet as high as the dome, and one on each side from the dome's edge to it."""
    front, m = r0 + 190, Mesh()
    m += quad((front, SLIT_LO - 26, SLIT_W + 40), (front, SLIT_LO - 26, -SLIT_W - 40), (front, TOP, -SLIT_W - 40), (front, TOP, SLIT_W + 40)).flip()
    ys = [SLIT_LO - 26, SLIT_LO + 90, 1130, 1280, 1450, 1620, 1760, TOP - 25]
    edge = lambda y: math.sqrt(max(0, (CORNER ** 2) * (1 - (max(0, y - WALL_H - 46) / (TOP - WALL_H - 46)) ** 2) - SLIT_W ** 2)) - 12
    for y0, y1 in zip(ys, ys[1:]):
        for z in (-SLIT_W, SLIT_W):
            q = quad((edge(y0), y0, z), (front + 10, y0, z), (front + 10, y1, z), (edge(y1), y1, z))
            m += q if z < 0 else q.flip()
    return m


def scope_axis():
    """Eyepiece and lens of the tube, with the podium's middle at (0, 0) and the tube pointing east."""
    a0, a1 = (-190, 300), (640, 838)
    return a0, a1, math.atan2(a1[1] - a0[1], a1[0] - a0[0])


def scope_models(L):
    """The telescope turns on its podium: what's drawn and what Mario walks on are one object, the toothed wheel is another."""
    a0, a1, ang = scope_axis()
    length_ = math.dist(a0, a1)
    prof = [(0, 0), (40, 0), (46, 10), (46, 60), (62, 74), (62, 280), (74, 284), (74, 300), (68, 304), (68, 560), (80, 566), (80, 590), (76, 594), (76, length_ - 60), (94, length_ - 54), (94, length_), (78, length_), (74, length_ - 40), (0, length_ - 40)]
    mats = ["black", "brass_dark", "brass", "brass", "brass", "brass_flat", "brass_flat", "brass_flat", "brass", "brass_flat", "brass_flat", "brass_flat", "brass", "brass_flat", "brass_flat", "brass_flat", "brass_dark", "sky_glass"]
    lean = -math.degrees(math.pi / 2 - ang)
    m = lathe(prof, 16, mats).rot_z(lean).move(a0[0], a0[1], 0)
    m += lathe([(0, 0), (16, 0), (16, 200), (22, 206), (22, 230), (0, 226)], 8, "brass_flat").rot_z(lean).move(a0[0] + 80, a0[1] + 160, 74)
    for s in (-1, 1):
        m += prism([(-90, 0), (90, 0), (30, -330), (-30, -330)], -13, 13, "brass_dark").rot_x(90).move(90, 90, 100 * s)
        m += sphere(90, 414, 104 * s, 30, 10, 6, "brass_flat")
    m += cylinder(90, 90, 0, 120, 24, 12, "brass_flat") + lathe([(30, 114), (22, 160), (22, 330)], 8, "brass_flat", 90, 0)
    m += tube([(90, 300, 100), (90, 300, 134)], 16, 8, "brass_flat")
    # to walk on: a flat strip along the top, and the sides
    n = (-math.sin(ang), math.cos(ang))
    c = lambda t, up, z: (lerp(a0[0], a1[0], t) + n[0] * up, lerp(a0[1], a1[1], t) + n[1] * up, z)
    walk = Mesh()
    for z0, z1, u0, u1 in ((-62, -34, 20, 66), (-34, 34, 66, 66), (34, 62, 66, 20)):
        walk.face(c(0, u0, z0), c(0, u1, z1), c(1, u1 + 12, z1), c(1, u0 + 12, z0))
    walk = walk if polygon_up(Mesh([walk.faces[1]])) else walk.flip()
    sides = Mesh()
    for z in (-62, 62):
        sides += Mesh().face(c(0, -50, z), c(1, -50, z), c(1, 30, z), c(0, 20, z)).two_sided()
    scope = L.model("telescope", lit=False, cull=1500)
    scope.add("scope", tint(m, SCOPE_LIGHT), col=False)
    scope.collision("walk", walk, "SURFACE_NOT_SLIPPERY")
    scope.collision("side", sides + cylinder(90, 80, 0, 100, 250, 8), "SURFACE_DEFAULT")
    wheel = cylinder(0, -8, 0, 116, 16, 20, "brass_flat")
    for k in range(20):
        wheel += cbox(0, -8, 122, 18, 16, 18, "brass_flat").rot_y(18 * k)
    for k in range(5):  # spokes, so that one sees it turn
        wheel += cbox(0, -11, 52, 14, 22, 84, "brass_dark").rot_y(72 * k)
    L.model("scope_wheel", lit=False, cull=300).add("wheel", tint(wheel.rot_x(90), SCOPE_LIGHT), col=False)


def telescope(L, a, r):
    px, pz = SCOPE
    pod = cylinder(px, 0, pz, POD, 90, 16, {"top": "walnut_plain", "side": "walnut", "bottom": None}, bottom=False) + lathe([(POD + 12, 0), (POD + 12, 14), (POD, 20)], 16, "brass_flat", px, pz) + lathe([(POD, 78), (POD + 12, 82), (POD + 12, 92), (POD - 4, 92)], 16, "brass_flat", px, pz)
    steps_ = Mesh()
    for i in range(3):
        x, y = px - POD - 118 + i * 42, 26 + 26 * i
        steps_ += box(x, 0, pz - 90, px - POD + 30, y, pz + 90, "walnut_plain", skip=("bottom",)) + box(x - 3, y - 6, pz - 92, x + 7, y + 1, pz + 92, "brass_flat", skip=("bottom",))
    turn = lambda m: m.move(-px, 0, -pz).rot_y(AIM).move(px, 0, pz)  # so that it looks out through the slit
    r.add("podium", pod + turn(steps_))
    a.obj("MODEL_WING_TELESCOPE", "bhvWingTelescope", (px, 0, pz), round(AIM), 0, note="turns with the sky, tooth by tooth")
    # a library ladder up to the eyepiece, on two wheels; it climbs towards +z
    x0, x1, lad, solid = px - 292, px - 180, Mesh(), Mesh()
    side_ = lambda x, path, w, d: sweep([(-w, -d), (-w, d), (w, d), (w, -d), (-w, -d)], [(x, y, z) for y, z in path], "brass_flat", caps=True)
    for i in range(3):
        y, z = 160 + i * 70, pz - 200 + i * 60
        lad += box(x0 - 2, y - 12, z, x1 + 2, y, z + 60, "walnut_plain") + box(x0 - 4, y - 14, z - 4, x1 + 4, y + 2, z + 3, "brass_flat")
        solid += box(x0, 90, z, x1, y, z + 60, skip=("bottom",))
    for x in (x0 - 4, x1 + 4):
        lad += side_(x, [(112, pz - 222), (300, pz - 46)], 5, 9) + side_(x, [(300, pz - 26), (100, pz - 26)], 5, 7)   # stringer, and the leg at the back
        lad += tube([(x, 176, pz - 176), (x, 262, pz - 176), (x, 392, pz - 54), (x, 300, pz - 30)], 6, 6, "brass_flat")
        wheel_ = cylinder(0, -5, 0, 22, 10, 12, "brass_dark") + cylinder(0, -7, 0, 9, 14, 8, "brass_flat")
        lad += wheel_.rot_z(90).move(x, 112, pz - 214) + sphere(x, 98, pz - 26, 9, 7, 5, "brass_dark")
    r.add("ladder", turn(lad), col=False)
    r.a.collision("ladder_solid", turn(solid), room=1)
    r.a.obj("MODEL_1UP", "bhv1Up", (CORNER - 60, SLIT_LO + 8, 0), 0, 0, note="balcony in the slit")


def bookcase(h=620, w=640, d=96):
    m = cbox(0, 0, 0, w, h, d, "walnut_plain", skip=("back", "bottom"))
    for i, x in enumerate((-w / 2 + 18, 0, w / 2 - 18)):
        m += cbox(x, 0, d / 2 + 6, 36 if x else 26, h, 14, "walnut_plain", skip=("back", "bottom"))
    for x0, x1 in ((-w / 2 + 36, -13), (13, w / 2 - 36)):
        m += Mesh().face((x0, 60, d / 2 + 2), (x1, 60, d / 2 + 2), (x1, h - 40, d / 2 + 2), (x0, h - 40, d / 2 + 2), mat="books", uv=[(x0, 0), (x1, 0), (x1, h - 100), (x0, h - 100)])
    m += cbox(0, h, 6, w + 30, 24, d + 26, "walnut_plain") + cbox(0, 0, 8, w + 16, 46, d + 18, "walnut_plain") + cbox(0, h - 40, d / 2 + 4, w, 40, 18, "walnut_plain")
    return m


def build(L, a):
    r = Room(L, a, 1, NIGHT)
    walls = {t: side(t) for t in range(0, 360, 30)}
    walls[0].door()
    walls[180].painting()
    bands = [(-30, 210, "walnut"), (210, WALL_H, "nightpaper")]
    for t, w in walls.items():
        if t in (30, 330, 150, 210):
            w.window(0, 260, 280, 440, 140)
        r.add(f"wall_{t}", w.mesh(bands, us=(-125, 125), ys=(480,), off=0))
        gaps = [(-90, 90)] if t == 0 else []
        r.add(f"trim_{t}", rail(w, 0, 28, 14, "walnut_plain", gaps=gaps) + rail(w, 204, 18, 18, "brass_flat", gaps=gaps or ([(-318, 318)] if t == 180 else [])) + rail(w, WALL_H - 10, 30, 50, "walnut_plain") + rail(w, WALL_H + 20, 28, 30, "brass_flat"), col=False)
        if t in (30, 330, 150, 210):
            r.add(f"reveal_{t}", w.reveal(0, 260, 280, 440, 60, "column", 140, "column"))
            r.add(f"glass_{t}", w.put(Mesh().face((-140, 0, -60), (140, 0, -60), (140, 440, -60), (-140, 440, -60), mat="lattice", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]), 0, 260), mood=False, ao=False)
            r.pane(f"window_{t}", w, 0, 260, 280, 440)
            x, y, z = w.at(0, 480, 120)
            a.light(x, y, z, (0.34, 0.48, 0.86), 700, 0.8, shadow=False)
    # pilasters in the corners
    pil = Mesh()
    for t in range(0, 360, 30):
        s, c = math.sin(math.radians(t + 15)), math.cos(math.radians(t + 15))
        pil += (cbox(0, 0, 0, 84, WALL_H, 60, "walnut_plain", skip=("bottom", "top")) + cbox(0, 0, 0, 104, 70, 84, "walnut_plain", skip=("bottom",)) + cbox(0, WALL_H - 60, 0, 104, 60, 84, "brass_flat", skip=("top",))).rot_y(t + 195).move((CORNER - 14) * s, 0, (CORNER - 14) * c)
    r.add("pilasters", pil)
    shell_, frame_, r0 = dome(r)
    r.add("dome", shell_)
    r.add("slit", frame_)
    # The dome leans inwards from the start, so for Mario it is a ceiling, and a ceiling doesn't stop who comes from the side: upright walls do
    foot, high = Mesh(), 1080
    for t in range(0, 360, 30):
        w, half = side(t), SIDE / 2 + 2
        if t == 90:  # the slit is open above the balcony
            foot += w.put(quad((-half, 700, 0), (half, 700, 0), (half, SLIT_LO - 26, 0), (-half, SLIT_LO - 26, 0)))
            for u0, u1 in ((-half, -SLIT_W), (SLIT_W, half)):
                foot += w.put(quad((u0, SLIT_LO - 26, 0), (u1, SLIT_LO - 26, 0), (u1, high, 0), (u0, high, 0)))
        else:
            foot += w.put(quad((-half, 700, 0), (half, 700, 0), (half, high, 0), (-half, high, 0)))
    r.a.collision("dome_foot", foot, room=1)
    r.a.collision("slit_pane", slit_pane(r0), room=1)
    ribs = Mesh()
    for t in range(15, 375, 30):
        if t in (75, 105):
            continue
        path = []
        for i in range(10):
            e = i / 9 * math.radians(80)
            path.append(((CORNER - 18) * math.cos(e) * math.sin(math.radians(t)), WALL_H + 40 + (TOP - 24 - WALL_H - 40) * math.sin(e), (CORNER - 18) * math.cos(e) * math.cos(math.radians(t))))
        ribs += tube(path, 20, 5, "brass_flat", caps=False)
    ribs += torus(0, TOP - 34, 0, 250, 22, 24, 6, "brass_flat") + lathe([(60, TOP - 90), (90, TOP - 60), (90, TOP - 10)], 12, "brass_flat")
    r.add("ribs", ribs, col=False, ao=False)

    # floor with the map of the stars
    ang = [math.radians(15 + 30 * i) for i in range(12)]
    floor = Mesh()
    edge = [(CORNER * math.sin(t), CORNER * math.cos(t)) for t in ang]
    inner = [(660 * math.sin(t), 660 * math.cos(t)) for t in ang]
    pz = -R
    for i in range(12):
        p, q, pi, qi = edge[i], edge[(i + 1) % 12], inner[i], inner[(i + 1) % 12]
        if i == 5:  # in front of the painting the strips are cut out
            y = 0
            zc = pz + 102
            left, right = max(p, q), min(p, q)
            li, ri = max(pi, qi), min(pi, qi)
            floor.face((ri[0], y, ri[1]), (li[0], y, li[1]), (307, y, zc), (-307, y, zc), mat="night_checker")
            floor.face((li[0], y, li[1]), (left[0], y, left[1]), (307, y, pz), (307, y, zc), mat="night_checker")
            floor.face((right[0], y, right[1]), (ri[0], y, ri[1]), (-307, y, zc), (-307, y, pz), mat="night_checker")
            continue
        floor.face((pi[0], 0, pi[1]), (p[0], 0, p[1]), (q[0], 0, q[1]), (qi[0], 0, qi[1]), mat="night_checker")
    floor.face(*[(x, 0, z) for x, z in inner], mat="night_checker")
    r.add("floor", floor)
    m = Mesh()
    for r0_, r1_ in ((628, 660), (438, 452), (246, 258)):
        m += ring(0, 3, 0, r0_, r1_, 36, "brass_flat")
    m += disc(0, 2, 0, 628, 36, "marble") + Mesh().face(*[(x, 4, z) for x, z in reversed(tg.star_points(0, 0, 96, 0.42, 8))], mat="brass_flat")
    for k in range(12):
        t = TAU * k / 12
        m += outline((258 * math.sin(t), 258 * math.cos(t)), (438 * math.sin(t), 438 * math.cos(t)), 6, "brass_flat", 4)
        m += outline((452 * math.sin(t), 452 * math.cos(t)), (628 * math.sin(t), 628 * math.cos(t)), 10, "brass_flat", 4)
    rng = random.Random(8)
    for k in range(12):  # a constellation in every field
        t0, pts = TAU * (k + 0.5) / 12, []
        for j in range(4):
            q, t = 480 + 40 * j + rng.uniform(-12, 12), t0 + rng.uniform(-0.16, 0.16)
            pts.append((q * math.sin(t), q * math.cos(t)))
        for p, q in zip(pts, pts[1:]):
            m += outline(p, q, 4, "p_white", 4)
        for j, p in enumerate(pts):
            s = [(p[0] + x, 5.5, p[1] + z) for x, z in tg.star_points(0, 0, 15 if j % 2 else 21, 0.42)]
            star = Mesh().face(*s, mat="p_yellow")
            m += star if polygon_up(star) else star.flip()
    r.add("starmap", m, col=False, ao=False)
    carpet = slab([-130, 130], steps(660, R, 3), 4, "carpet") + slab([-150, -130], [660, R], 4, "brass_flat") + slab([130, 150], [660, R], 4, "brass_flat")
    r.add("carpet", carpet, col=False)

    telescope(L, a, r)

    # shelves, charts, desk
    for t in (60, 120, 240, 300):
        w = walls[t]
        r.prop(f"books_{t}", w.put(bookcase(), 0, 0, 50), w.put(cbox(0, -10, 0, 670, 654, 220)))
    for t, mats in ((90, ("chart_0",)), (270, ("chart_1", "chart_2"))):
        w = walls[t]
        for i, mt in enumerate(mats):
            u = 0 if len(mats) == 1 else (-165, 165)[i]
            pic = frame(250, 250, 22, 18, "gilded") + Mesh().face((-125, -125, 6), (125, -125, 6), (125, 125, 6), (-125, 125, 6), mat=mt, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
            r.prop(f"chart_{t}_{i}", w.put(pic, u, 480))
    desk = cbox(0, 118, 0, 380, 18, 190, "walnut_plain")
    for s in (-1, 1):
        desk += cbox(150 * s, 0, 0, 74, 118, 170, "walnut_plain", skip=("bottom",))
        for y in (20, 64):
            desk += cbox(150 * s, y, 87, 58, 36, 6, "walnut_plain") + sphere(150 * s, y + 18, 92, 6, 6, 4, "brass_flat")
    desk += Mesh().face((-80, 138, 60), (60, 138, 74), (74, 138, -50), (-66, 138, -64), mat="chart_2", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for i, (y, m_, yaw) in enumerate(((0, "p_red", 8), (22, "p_blue", -12), (42, "p_green", 20))):
        desk += cbox(-140, 136 + y, -20, 74, 20, 100, m_, yaw=yaw)
    desk += lathe([(26, 0), (28, 6), (8, 14), (8, 26), (12, 30)], 8, "brass_flat").move(132, 136, 10) + cylinder(132, 164, 10, 9, 46, 7, "wax")
    a.collision("r1_desk_camera", cbox(-1060, 150, 0, 230, 190, 420, skip=("top", "bottom")), "SURFACE_CAMERA_BOUNDARY", room=1)
    r.prop("desk", desk.rot_y(90).move(-1060, 0, 0), cbox(-1060, -10, 0, 200, 148, 390))
    a.obj("MODEL_WING_FLAME", "bhvWingFlicker", (-1050, 210, -132), 0, "0x24000000")
    a.light(-1030, 260, -132, (1.0, 0.62, 0.30), 620, 1.0, shadow=False)
    stand = lathe([(80, 0), (84, 10), (30, 26), (20, 60), (26, 120), (16, 150), (40, 190), (44, 200)], 10, "walnut_plain")
    r.prop("globe_stand", stand.move(-820, 0, 640), cylinder(-820, -10, 640, 84, 210, 8))
    a.obj("MODEL_WING_ARMILLARY", "bhvWingSpin", (-820, 306, 640), 0, "0x00180000")
    # orrery under the dome
    a.obj("MODEL_WING_ORRERY_SUN", "bhvWingSpin", (0, 800, 0), 0, "0x00100000")
    for i, v in enumerate((40, 26, 17, 10)):
        a.obj(f"MODEL_WING_ORRERY_{i + 1}", "bhvWingSpin", (0, 800, 0), 80 * i, f"0x00{v:02X}0000")
    a.light(0, 800, 0, (1.0, 0.74, 0.36), 1500, 0.95, shadow=False)
    a.light(0, 300, 200, (0.9, 0.7, 0.5), 1300, 0.35, shadow=False)
    halo = Mesh()
    for t in (0, 90):
        halo += Mesh().face((-230, -230, 0), (230, -230, 0), (230, 230, 0), (-230, 230, 0), mat="sun_halo", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]).rot_y(t)
    r.add("halo", halo.move(0, 800, 0), mood=False, ao=False, col=False)
    # starlight through the slit
    beam = Mesh()
    for z, k in ((-90, 1.0), (90, 0.86)):
        beam.face((-420 * k, 6, z - 100), (-420 * k, 6, z + 100), (1240, 1330 * k, z * 0.6 + 90), (1240, 1330 * k, z * 0.6 - 90), mat="starbeam", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    r.add("starlight", beam, mood=False, ao=False, col=False)
    a.light(900, 1000, 0, (0.40, 0.55, 1.0), 1300, 0.7, shadow=False)
    a.light(0, 480, -R + 330, (0.85, 0.80, 0.95), 850, 0.45, shadow=False)
    a.obj("MODEL_WING_HEAVENS", "bhvWingSpin", (0, 0, 0), 0, "0x00010000", note="the sky behind the slit")
    a.obj("MODEL_TOAD", "bhvToadMessage", (-560, 0, 520), 40, "DIALOG_176 << 24")
    for i in range(4):
        t = i / 3
        q = lerp(-40, 560, t)
        a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (SCOPE[0] + q * math.cos(math.radians(AIM)), lerp(300, 838, (150 + 600 * t) / 830) + 108, SCOPE[1] - q * math.sin(math.radians(AIM))), 0, 0, note="on the telescope")
    r.painting(walls[180], 3, 0x32, 0x64, 0x1F, "LEVEL_SLO", floor_mat="night_checker")
    return walls[0]
