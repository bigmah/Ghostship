"""The ground, the cliffs and the lake, and everything in the park that isn't a ride."""
import math
import random

from sm64kit import *          # noqa: F401,F403

import layout as l
import props as p
from land import Land, Zone


def craggy(outline, step=620, depth=130, seed=4):
    """Breaks long straight edges into bays and buttresses."""
    rng, out = random.Random(seed), []
    for i, a in enumerate(outline):
        b = outline[(i + 1) % len(outline)]
        length_ = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, round(length_ / step))
        nx, nz = -(b[1] - a[1]) / length_, (b[0] - a[0]) / length_
        for k in range(n):
            d = rng.uniform(-depth, depth) if k else 0
            t = (k + (rng.uniform(-0.18, 0.18) if k else 0)) / n
            out.append((round(a[0] + (b[0] - a[0]) * t + nx * d), round(a[1] + (b[1] - a[1]) * t + nz * d)))
    return out


def rim(x, z):
    """Top of the cliffs: low behind the lake so that the moon stays free."""
    y = 1250 + 260 * math.sin(x / 1500 + 1) + 200 * math.cos(z / 1300)
    y = lerp(y, 420 + 90 * math.sin(x / 900), smoothstep(-5600, -7300, z))
    y = lerp(y, 1240 + 120 * math.sin(x / 600), smoothstep(5000, 6000, z))
    return y + 0.25 * max(abs(x) - 6500, abs(z) - 7300, 0)


def bed(x, z):
    return -950 + 160 * math.sin(x / 900) * math.cos(z / 700)


def beach(z0, z1):
    return lambda x, z: l.PLAZA + (-520 - l.PLAZA) * max(0, min(1, (z - z0) / (z1 - z0)))


def mountain_step(cx, cz, r, n, seed):
    rng = random.Random(seed)
    return [(round(x), round(z)) for i in range(n) for x, z in [circle(cx, cz, r * rng.uniform(0.9, 1.08), n, start=0.2)[i]]]


CLIFF = craggy(l.CLIFF)
EDGE = [(-7950, -7950), (7950, -7950), (7950, 7950), (-7950, 7950)]


def make_land():
    b = l.base
    zones = [
        Zone("rim", EDGE, rim, "grass", "rock"),
        Zone("park", CLIFF, b, "grass", "rock"),
        Zone("lake", l.LAKE, bed, "lakebed", "rock"),
        *[Zone(f"beach{i}", o, beach(z0, z1), "pebbles", "rock") for i, (o, z0, z1) in enumerate(l.BEACHES)],
        Zone("yard_w", [(-560, 3180), (-1500, 3560), (-2600, 4250), (-4700, 4400), (-5500, 3700), (-5300, 2500), (-4300, 2100), (-3500, 2100),
                        (-2700, 2350), (-1500, 2720), (-560, 2680)], b, "dirt"),
        Zone("yard_e", [(560, 2680), (1700, 2600), (2500, 2100), (3300, 2400), (3300, 4100), (2300, 4200), (1500, 3560), (560, 3180)], b, "dirt"),
        Zone("gate", [(-560, 4400), (560, 4400), (420, 5200), (420, 6050), (700, 6300), (760, 6700), (480, 7050), (-480, 7050), (-760, 6700), (-700, 6300), (-420, 6050), (-420, 5200)], b, "cobble"),
        Zone("midway", [(-560, 4400), (-560, 1600), (560, 1600), (560, 4400)], b, "cobble"),
        Zone("plaza", circle(0, 0, 1950, 28), b, "cobble"),
        Zone("ramp_path", [(-300, -1700), (-700, -3000), (-1010, -2540), (-860, -1950), (-1000, -1600)], b, "cobble"),
        Zone("promenade", [(-520, -1700), (620, -1700), (760, -2900), (3500, -3000), (3500, -5000), (-2300, -5000), (-2300, -3500), (-760, -2900)],
             b, "cobble", "blocks"),
        Zone("jetty", l.JETTY, 40, "planks", "planks_up"),
        *[Zone(f"slipway_{i}", [(x - 220, -4680), (x + 220, -4680), (x + 220, -5000), (x - 220, -5000)], lambda x, z: 40 + 110 * max(0, min(1, (z + 5000) / 320)), "planks", "blocks")
          for i, x in enumerate((-1700, 1800))],
        Zone("hill", l.HILL_POLY, l.HILL, "grass", "blocks"),
        Zone("terrace", l.TERRACE_POLY, l.TERRACE, "cobble", "blocks"),
    ]
    for name, r in (("hill_ramp", l.HILL_RAMP), ("back_ramp", l.BACK_RAMP), ("terrace_ramp", l.TERRACE_RAMP)):
        zones.append(Zone(name, l.ramp_poly(r), l.ramp_height(r), "planks", "planks_up"))
    zones += [
        Zone("step_1", l.STEP_1_POLY, l.STEP_1, "plaster_top", "plaster"),
        Zone("step_2", l.STEP_2_POLY, l.STEP_2, "plaster_top", "plaster"),
        Zone("step_3", l.STEP_3_POLY, l.STEP_3, "plaster_top", "plaster"),
        Zone("mountain_ramp", l.ramp_poly(l.MOUNTAIN_RAMP), l.ramp_height(l.MOUNTAIN_RAMP), "planks", "planks_up", within=l.TERRACE_POLY),
        Zone("mountain_ramp_b", l.ramp_poly(l.MOUNTAIN_RAMP), l.ramp_height(l.MOUNTAIN_RAMP), "planks", "planks_up", within=l.STEP_1_POLY),
        Zone("mountain_ramp_2", l.ramp_poly(l.MOUNTAIN_RAMP_2), l.ramp_height(l.MOUNTAIN_RAMP_2), "planks", "planks_up"),
        Zone("cannon_pit", circle(*l.CANNON, 135, 8), l.TERRACE + 60 - 345, "black", "iron"),
        Zone("trench", l.TRENCH, l.TUNNEL, "lakebed", "plaster_dark", within=l.STEP_1_POLY),
    ]
    pts = []
    for cx, cz, r, h in l.MOUNDS:
        pts += [(cx, cz)] + circle(cx, cz, r * 0.5, 6, start=0.3) + circle(cx, cz, r, 9)
    pts += [(x, z) for x in range(-7600, 7700, 900) for z in range(-7600, 7700, 900)]
    return Land(zones, pts)


HALO = {"glow": (230, 0), "glow_blue": (230, 1), "glow_red": (230, 2), "glow_big": (520, 0), "glow_fire": (560, 3), "glow_small": (120, 0)}     # radius, colour in halos.c


def halo(area, x, y, z, size="glow"):
    """A soft shine that always faces the camera. halos.c draws the whole list at once and dims those the camera comes close to."""
    if not hasattr(area, "halos"):
        area.halos = []
    r, colour = HALO[size]
    area.halos.append((round(x), round(y), round(z), r, colour))


def halos(L):
    """Writes the lists for halos.c; call it after everything has been placed."""
    out = "const u8 *const mnc_halo_texture = (const u8 *) mnc_tex_glow;\n"
    for i in (1, 2):
        area = L.area(i)
        out += f"const struct MncHalo mnc_halos_{i}[] = {{ {', '.join('{ %d, %d, %d, %d, %d }' % h for h in area.halos)}, {{ 0, 0, 0, 0, 0 }} }};\n"
        area.node(f"GEO_ASM({i}, geo_mnc_halos),")
    L.c(out)


class Park:
    """Area 1 with helpers that know where the ground is."""

    def __init__(self, L):
        self.L, self.a, self.count = L, L.area(1), 0
        self.land = make_land()
        self.floors, self.walls = self.land.meshes()

    def ground(self, x, z):
        return self.land.height(x, z)

    def put(self, name, mesh, x, z, yaw=0, y=None, solid=None, col=True, **kw):
        """Stands a prop on the ground. solid: simpler collision; col=False: none."""
        self.count += 1
        y = self.ground(x, z) if y is None else y
        self.a.add(f"{name}_{self.count}", mesh.rot_y(yaw).move(x, y, z), col=col and solid is None, **kw)
        if solid is not None:
            self.a.collision(f"{name}_{self.count}_solid", solid.rot_y(yaw).move(x, y, z), "SURFACE_NO_CAM_COLLISION" if kw.get("ao") is False or name == "tree" else "SURFACE_DEFAULT")
        return y

    def glow(self, x, y, z, size="glow", light=None, radius=950, power=1.0):
        """Halo plus light baked into the surroundings."""
        halo(self.a, x, y, z, size)
        if light:
            self.a.light(x, y, z, light, radius, power)

    def pool(self, x, z, r, mat="pool"):
        """Light on the ground: the ground's own triangles, cut to a square round the lamp."""
        y0, out = self.ground(x, z), Mesh()
        if all(abs(self.ground(x + dx * r, z + dz * r) - y0) < 0.5 for dx in (-1, -0.5, 0, 0.5, 1) for dz in (-1, -0.5, 0, 0.5, 1)):       # level ground
            out.face(*[(x + dx * r, y0, z + dz * r) for dx, dz in ((-1, 1), (1, 1), (1, -1), (-1, -1))], mat=mat, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
            self.a.add(f"pool_{self.count}", out, col=False, ao=False, max_edge=5000)
            return
        for f, s in self.land.tris:
            pts = [(self.land.co[i][0], s.height(*self.land.co[i]), self.land.co[i][1]) for i in f]
            for axis, sign, lim in ((0, 1, x + r), (0, -1, -(x - r)), (2, 1, z + r), (2, -1, -(z - r))):
                cut = []
                for q, nxt in zip(pts, pts[1:] + pts[:1]):
                    a, b = sign * q[axis] - lim, sign * nxt[axis] - lim
                    if a <= 0:
                        cut.append(q)
                    if (a < 0 < b) or (b < 0 < a):
                        cut.append(lerp(q, nxt, a / (a - b)))
                pts = cut
                if len(pts) < 3:
                    break
            if len(pts) >= 3 and abs(sum(q[1] for q in pts) / len(pts) - y0) < 130:
                out.face(*pts, mat=mat, uv=[((q[0] - x) / (2 * r) + 0.5, (q[2] - z) / (2 * r) + 0.5) for q in pts])
        self.count += 1
        self.a.add(f"pool_{self.count}", out, col=False, ao=False, max_edge=5000)

    def lamp(self, x, z, h=430, blue=False, y=None, pool=470):
        y = self.ground(x, z) if y is None else y
        self.put("lamp", p.lantern(h, lamp="lamp_blue" if blue else "lamp"), x, z, 45, y, p.post(0, 0, 26, 0, h + 40, None), ao=False)
        self.glow(x, y + h + 45, z, "glow_blue" if blue else "glow", (0.45, 0.62, 1.0) if blue else (1.0, 0.60, 0.26), 1050, 1.25)
        if pool:
            self.pool(x, z, pool, "pool_blue" if blue else "pool")


def ground(k):
    a = k.a
    fine = {"midway": 560, "plaza": 620, "gate": 600, "promenade": 800, "yard_w": 700, "yard_e": 700, "hill": 800, "jetty": 1000, "terrace": 850, "step_1": 700, "step_2": 700, "trench": 600}
    for name, mesh in k.floors.items():
        a.add(name, mesh, max_edge=fine.get(name, 2600 if name in ("rim", "lake") else 1100))
    for name, mesh in k.walls.items():
        a.add(f"{name}_wall", mesh, max_edge=1400 if name == "rim" else 900)
    a.water(-7900, -7900, 7900, -4300, l.WATER)
    a.add("water", quad((-7000, l.WATER, -4300), (7000, l.WATER, -4300), (7000, l.WATER, -7900), (-7000, l.WATER, -7900), "water"), col=False, ao=False, max_edge=2500)
    for x0, z0, x1, z1 in ((-7900, 7900, 7900, 7900), (7900, 7900, 7900, -7900), (7900, -7900, -7900, -7900), (-7900, -7900, -7900, 7900)):
        a.collision("edge", quad((x0, -1500, z0), (x1, -1500, z1), (x1, 9000, z1), (x0, 9000, z0)).flip())


def fence_off(k):
    """Nobody walks up on the cliffs: an invisible wall on their edge, from the top of the rock to the sky."""
    m = Mesh()
    for (xa, za), (xb, zb) in zip(CLIFF, CLIFF[1:] + CLIFF[:1]):
        m.face((xa, rim(xa, za) - 20, za), (xb, rim(xb, zb) - 20, zb), (xb, 9000, zb), (xa, 9000, za))
    f = m.faces[0]
    inwards = l.inside((f.pts[0][0] + f.pts[1][0]) / 2 + polygon_normal(f.pts)[0] * 9, (f.pts[0][2] + f.pts[1][2]) / 2 + polygon_normal(f.pts)[2] * 9, CLIFF)
    k.a.collision("cliff_edge", m if inwards else m.flip(), "SURFACE_NO_CAM_COLLISION")


def woods(k):
    """Firs on the rim and a dark wood behind them."""
    rng = random.Random(8)
    m, n = Mesh(), len(CLIFF)
    for i in range(n):
        (xa, za), (xb, zb) = CLIFF[i], CLIFF[(i + 1) % n]
        for _ in range(2 if za > -4600 else 1):
            t, d = rng.random(), rng.uniform(150, 520)
            ln = math.hypot(xb - xa, zb - za)
            x, z = xa + (xb - xa) * t + (zb - za) / ln * d, za + (zb - za) * t - (xb - xa) / ln * d
            if max(abs(x), abs(z)) < 7850 and k.land.zone(x, z).name == "rim":
                s = rng.uniform(0.75, 1.3)
                m += p.crossed(520 * s, 1000 * s, turn=rng.uniform(0, 90)).move(x, k.ground(x, z) - 40, z)
    k.a.add("firs", m, col=False, ao=False)
    back = Mesh()
    ring_ = [(x, z) for x, z in l.CLIFF]
    grown = [(max(-7880, min(7880, x * 1.13)), max(-7880, min(7880, z * 1.09))) for x, z in ring_]
    run = 0.0
    for a_, b_ in zip(grown, grown[1:] + grown[:1]):
        ln = math.dist(a_, b_)
        ya, yb = rim(*a_) - 60, rim(*b_) - 60
        back.face((a_[0], ya, a_[1]), (b_[0], yb, b_[1]), (b_[0], yb + 880, b_[1]), (a_[0], ya + 880, a_[1]), mat="treeline",
                  uv=[(run, 0), (run + ln, 0), (run + ln, 880), (run, 880)])
        run += ln
    k.a.add("woods", back, col=False, ao=False, max_edge=3000)


def entrance(k):
    """The arch with glowing letters. A pole behind the west tower leads up to the walk on top."""
    y, z = k.ground(0, l.GATE) - 10, l.GATE
    w, h, ow, oh, tx = 1500, 770, 1080, 680, 880
    m = arch(w, h, 300, ow, oh, {"side": "red_panel", "inner": "gold", "top": "planks"}, n=10)
    solid = arch(w, h, 300, ow, oh, None, n=6)
    r = ow / 2
    rim_ = [(-r, 0), (-r, oh - r)] + [(-r * math.cos(math.pi * i / 10), oh - r + r * math.sin(math.pi * i / 10)) for i in range(1, 10)] + [(r, oh - r), (r, 0)]
    m += p.ribbon(rim_, 72, 154) + p.ribbon(rim_, 72, 154).rot_y(180)
    crown = [(-690, 0), (690, 0), (690, 70), (500, 215), (220, 300), (-220, 300), (-500, 215), (-690, 70)]
    m += p.slab(crown, 60, 140, "star_cloth", "gold", "planks_up").move(0, h, 0)
    m += p.ribbon(crown[:1] + crown[:1:-1] + crown[1:2], 66, 144).move(0, h, 0)
    m += p.letters("CARNIVAL", 1120, 46).move(0, h - 6, 172) + p.letters("MIDNIGHT", 420, 30, "lamp_blue", "blue_paint").move(0, h + 190, 160)
    solid += box(-690, h, 60, 690, h + 210, 140, skip=("bottom",))
    for s in (-1, 1):
        x = s * tx
        m += lathe([(200, -80), (184, 960), (226, 990), (226, 1070)], 8, ["red_panel", "gold", "gold"], x, 0, smooth=False, start=22.5)
        m += lathe([(280, 1062), (150, 1280), (10, 1590)], 8, "red_cloth", x, 0, smooth=False, start=22.5) + lathe([(210, 1070), (280, 1062)], 8, "dark_wood", x, 0, smooth=False, start=22.5)
        m += p.band(x, 0, 230, 992, 1068, 8, start=22.5) + p.band(x, 0, 196, 560, 636, 8, start=22.5)
        m += p.flag(1590, 180).move(x, 0, 0) + p.globe(x, 1596, 0, 30, 6, 4, "lamp")
        for i, name in enumerate(("poster_boo", "poster_star") if s < 0 else ("poster_moon", "poster_boo")):
            m += picture(0, 290, 184, 140, 280, name).rot_y(45 * i * -s).move(x, 0, 0)
        solid += lathe([(196, -80), (196, 960), (226, 990), (226, 1062), (280, 1062), (120, 1330), (0, 1590)], 8, None, x, 0, smooth=False, start=22.5)
    k.a.add("arch", m.move(0, y, z), col=False)
    k.a.collision("arch_solid", solid.move(0, y, z))
    pole = (-620, z - 230)
    k.a.add("arch_pole", cylinder(pole[0], y - 40, pole[1], 16, h + 210, 6, "gold", bottom=False) + p.globe(pole[0], y + h + 180, pole[1], 34, 6, 4, "lamp"), col=False)
    k.a.obj("MODEL_NONE", "bhvPoleGrabbing", (pole[0], k.ground(*pole), pole[1]), param=f"{(h + 160) // 10} << 16", note="arch pole")
    for s in (-1, 1):
        k.a.light(s * 420, y + 640, z + 560, (1.0, 0.62, 0.3), 1300, 1.0)
        k.a.light(s * 420, y + 640, z - 500, (1.0, 0.62, 0.3), 1000, 0.7)
        k.glow(s * tx, y + 1600, z, "glow", (1.0, 0.6, 0.28), 900, 0.8)
    k.pool(0, z + 40, 800)
    fence_line(k, [(1090, z), (1600, z + 220), (2200, z + 560)])       # to the cliffs, with a gap in the west
    fence_line(k, [(-1090, z), (-1480, z + 130)])
    fence_line(k, [(-1900, z + 380), (-2230, z + 560)])
    for s in (-1, 1):
        k.put("booth", p.ticket_booth(), s * 740, z + 420, -s * 24, solid=p.booth_solid())
        for zz in (5250, 6050):
            k.lamp(s * 520, zz)
        fence_line(k, [(s * 860, 6350), (s * 930, 6800), (s * 600, 7180)], 200)


def fence_line(k, path, h=330, name="fence"):
    pts = [(x, k.ground(x, z) - 25, z) for x, z in path]
    m = Mesh()
    for (a, b) in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / 500))
        for i in range(n):
            q, r = lerp(a, b, i / n), lerp(a, b, (i + 1) / n)
            q, r = (q[0], k.ground(q[0], q[2]) - 15, q[2]), (r[0], k.ground(r[0], r[2]) - 15, r[2])
            ln = math.dist(q, r)
            m.face(q, r, (r[0], r[1] + h, r[2]), (q[0], q[1] + h, q[2]), mat="fence", uv=[(0, 0), (round(ln / 330) * 330, 0), (round(ln / 330) * 330, 330), (0, 330)])
            d = (-(r[2] - q[2]) / ln * 22, (r[0] - q[0]) / ln * 22)
            for s in (1, -1):
                u, v = (q, r) if s < 0 else (r, q)
                k.a.collision(f"{name}_solid", quad((u[0] + d[0] * s, u[1] - 40, u[2] + d[1] * s), (v[0] + d[0] * s, v[1] - 40, v[2] + d[1] * s),
                                                    (v[0] + d[0] * s, v[1] + h - 20, v[2] + d[1] * s), (u[0] + d[0] * s, u[1] + h - 20, u[2] + d[1] * s)).flip(), "SURFACE_NO_CAM_COLLISION")
            k.a.collision(f"{name}_solid", quad((q[0] + d[0], q[1] + h - 20, q[2] + d[1]), (r[0] + d[0], r[1] + h - 20, r[2] + d[1]),
                                                (r[0] - d[0], r[1] + h - 20, r[2] - d[1]), (q[0] - d[0], q[1] + h - 20, q[2] - d[1])), "SURFACE_NO_CAM_COLLISION")
    for x, y, z in pts:
        m += cbox(x, y - 20, z, 60, h + 60, 60, "blocks", skip=("bottom",)) + cone(x, y + h + 40, z, 48, 60, 4, "kerb", smooth=False, bottom=False)
        k.a.collision(f"{name}_post", cbox(x, y - 20, z, 60, h + 60, 60, skip=("bottom",)))
    k.a.add(name, m, col=False)


def midway(k):
    stalls = [("hoopla", "red", "purple_panel", -870, 3440, 90), ("toffee", "gold", "red_panel", -870, 2250, 90),
              ("ducks", "blue", "blue_panel", 870, 3440, -90), ("prizes", "green", "green_panel", 870, 2250, -90),
              ("lemonade", "gold", "green_panel", -1330, 1560, 139), ("lucky", "blue", "red_panel", 1330, 1560, -139)]
    for sign, cloth, paint, x, z, yaw in stalls:
        y = k.put("stall", p.stall(f"sign_{sign}", cloth, paint), x, z, yaw, solid=p.stall_solid())
        s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        k.a.light(x + 60 * s, y + 330, z + 60 * c, (1.0, 0.66, 0.32), 700, 1.5, shadow=False)
        k.pool(x + 420 * s, z + 420 * c, 430)
        k.a.obj("MODEL_MNC_GUEST + 2", "bhvMncGuest", (x - 30 * s, y + 20, z - 30 * c), yaw, "MNC_KEEPER << 24 | 2 << 16", note="keeper of the stall")
        if sign == "ducks":
            for q in range(5):
                k.a.obj("MODEL_MNC_DUCK", "bhvMncDuck", (x + 164 * s, y + 116, z + 164 * c), yaw, f"{q} << 16", note="duck: catch all five")
    for i, z in enumerate((3440, 3010, 2680, 1900)):
        y = k.ground(0, z) + (540 if i == 0 else 640)
        k.a.add("string", p.string((-640, y, z + 60), (640, y, z - 60), 110, 6), col=False, ao=False)
        k.a.light(0, y - 60, z, (1.0, 0.62, 0.3), 800, 0.7, shadow=False)
        for s in (-1, 1):
            if i in (1, 2):
                k.put("mast", p.post(0, 0, 14, 0, 670, "white_wood") + sphere(0, 680, 0, 26, 6, 4, "gold"), s * 650, z + s * -60, solid=p.post(0, 0, 24, 0, 660, None), ao=False)
    k.put("popcorn", p.popcorn_cart(), 330, 1560, 200, solid=cbox(0, 0, 0, 230, 330, 150, skip=("bottom",)))
    for x, z, s, t in ((-1240, 3300, 170, 10), (-1310, 3480, 150, 40), (1250, 3260, 170, 70), (1270, 2560, 150, 20), (-1260, 2560, 170, 35)):
        k.put("crate", p.crate(s), x, z, t)
    for x, z in ((1260, 3440), (1400, 3330), (-1230, 2720), (1150, 2650)):
        k.put("barrel", p.barrel(), x, z, solid=cylinder(0, 0, 0, 60, 170, 6, None, bottom=False))


def plaza(k):
    for i in range(7):
        t = math.radians((25, 62, 118, 160, 205, 246, 335)[i])
        k.lamp(1780 * math.sin(t), 1780 * math.cos(t))
    x, z = l.POND
    y = k.ground(x, z)
    basin = lathe([(430, -30), (430, 62), (400, 74), (352, 74), (340, 60), (340, -20)], 14, ["blocks", "kerb", "kerb", "kerb", "blocks"], smooth=False)
    k.put("pond", basin, x, z)
    k.a.add("pond_water", disc(x, y + 34, z, 342, 14, "water"), col=False, ao=False)
    statue = lathe([(150, 0), (150, 60), (96, 84), (84, 230), (128, 262), (128, 290)], 8, ["blocks", "kerb", "blocks", "kerb", "kerb"], smooth=False) + disc(0, 290, 0, 128, 8, "kerb")
    k.put("statue", statue + p.crescent(190, 60).rot_y(0).move(20, 470, 0) + p.star_solid(62, 30).move(105, 480, 0), x, z,
          solid=lathe([(150, 0), (150, 60), (100, 84), (100, 290), (0, 290)], 8, None, smooth=False) + box(-150, 290, -30, 60, 650, 30))
    k.glow(x, y + 480, z, "glow_big", (1.0, 0.82, 0.5), 1100, 0.9)
    k.pool(x, z, 700)
    for dx, dz, t in ((-230, 60, 40), (190, 160, 200), (60, -250, 120), (-120, 240, 300)):
        k.a.add("duck", p.duck(1.3).rot_y(t).move(x + dx, y + 30, z + dz), col=False)
    for x, z, t in ((-420, 1180, 200), (800, 940, 160), (640, -1330, 340), (-700, -1420, 20)):
        k.put("bench", p.bench(), x, z, t, solid=cbox(0, 0, -5, 240, 72, 84, skip=("bottom",)) + cbox(0, 60, -42, 240, 90, 14))


def build(L):
    L.model("glow").add("halo", picture(0, 0, 0, 460, 460, "glow"), col=False)          # only so that the texture is exported
    k = Park(L)
    ground(k)
    fence_off(k)
    woods(k)
    entrance(k)
    midway(k)
    plaza(k)
    k.a.camera("CAMERA_MODE_FREE_ROAM").sky("sky")
    return k
