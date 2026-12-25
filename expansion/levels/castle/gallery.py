"""Area 4, room 1: the long gallery. x -700..700, z 2400 (door to the lobby) .. -2500 (door to the conservatory)."""
import math
import random

import texgen as tg
import textures as tx
from shell import *
from sm64kit import *

SOUTH, NORTH, X = 2400, -2500, 700
WINDOWS = [1750, 850, -50, -950, -1850]
PIERS = [2200, 1300, 400, -500, -1400, -2300]
NURSERY_Z, KITCHEN_Z = 850, -950
SPRING, APEX = 850, 1180
YS = (0, 256, 512, 700)
MOON = (0.62, 0.74, 1.0)
PICTURE = (2.4, 2.0, 1.6)          # the old pictures would be black in this light


def materials(L):
    I = "textures/inside/inside_castle_textures."
    L.material("hills", tex=vanilla(I + "00000"), tile=(1088, 530))
    L.material("clouds", tex=vanilla(I + "01000"), tile=(1448, 881))
    L.material("clouds_low", tex="clouds", tile=(920, 480))  # small enough for a whole cloud between the rail and the cornice
    L.material("cloud_brick", tex=vanilla(I + "0B800"), tile=(2119, 847))
    L.material("checker", tex=vanilla(I + "04000"), tile=205)
    L.material("carpet", tex=vanilla(I + "05000"), tile=205)
    L.material("wood", tex=vanilla(I + "03800"), tile=205)
    L.material("baluster", tex=vanilla(I + "08800"), tile=(92, 92), layer="alpha", two_sided=True, collide=False)
    L.material("column", tex=vanilla(I + "07000"), tile=(424, 834))
    L.material("brick", tex=vanilla(I + "03000"), tile=(150, 150))
    L.material("hexstone", tex=vanilla(I + "0B000"), tile=205)
    L.material("runner", tex=tx.runner(), tile=(560, 560), clamp=False)
    L.material("vault", tex=tx.night_vault(), tile=700)
    L.material("lattice", tex=tx.lattice(), fit=True, shade=False, collide=False)
    L.material("lattice_moon", tex=tx.lattice(True), fit=True, shade=False, collide=False)
    L.material("moonpatch", tex=tx.moon_patch(), fit=True, shade=False, layer="transparent_decal", alpha=0.42, tint=(0.72, 0.86, 1.0), collide=False)
    L.material("moonbeam", tex=tx.beam(), fit=True, shade=False, layer="transparent", alpha=0.20, tint=(0.70, 0.84, 1.0), collide=False, two_sided=True)
    L.material("linen", tex=tx.linen(), tile=300)
    L.material("gilded", tex=tx.gilded(), tile=(180, 60))
    L.material("canvas_old", tex=tx.blank_canvas(), fit=True, collide=False)
    for i, kind in enumerate(("mill", "cake", "moon", "cap")):
        L.material("ghost_" + kind, tex=tx.ghost_canvas(kind, i + 1), fit=True, collide=False)
    L.material("portrait", tex=tx.portrait(), fit=True, collide=False)
    L.material("cobweb", tex=tx.cobweb(), fit=True, layer="transparent", alpha=0.55, shade=False, tint=(0.75, 0.82, 0.95), two_sided=True, collide=False)
    L.material("velvet", tex=tx.velvet(), tile=(160, 420), two_sided=True, collide=False)
    L.material("steel", tex=tg.metal(32, 32, "#9aa6b8"), envmap=True, tint=(0.62, 0.70, 0.86), collide=False)
    L.material("dark_iron", tint=(0.20, 0.20, 0.24))
    L.material("black", tint=(0.0, 0.0, 0.0), shade=False, collide=False)
    L.material("wax", tint=(0.93, 0.88, 0.74))


def shroud(w, d, h, bumps, folds=9, seed=0, n=22, rings=9, ragged=26):
    """A dust sheet over something w x d x h. bumps: (y, scale) outline of what's below, from the floor (0) to the top (1)."""
    rng = random.Random(seed)
    ph, ph2 = rng.random() * TAU, rng.random() * TAU
    prof = lambda t: next((lerp(a[1], b[1], (t - a[0]) / (b[0] - a[0])) for a, b in zip(bumps, bumps[1:]) if a[0] <= t <= b[0]), bumps[-1][1])
    hem = [rng.random() * ragged for _ in range(n)]
    grid = []
    for k in range(rings + 1):
        t = k / rings
        row = []
        for i in range(n):
            a = TAU * i / n
            fold = (1 - t) ** 1.3
            r = prof(t) * (1 + fold * (0.10 * math.sin(folds * a + ph) + 0.05 * math.sin((folds + 4) * a + ph2)))
            y = h * t + (hem[i] if k == 0 else 0)
            row.append((w / 2 * r * math.sin(a), y, d / 2 * r * math.cos(a)))
        grid.append(row)
    out = Mesh()
    for k in range(rings):
        for i in range(n):
            j = (i + 1) % n
            out.face(grid[k][i], grid[k][j], grid[k + 1][j], grid[k + 1][i], mat="linen", smooth=True)
    top = (0, h * 1.015, 0)
    for i in range(n):
        out.face(grid[-1][i], grid[-1][(i + 1) % n], top, mat="linen", smooth=True)
    return out


KNIGHT = [(0, 1.12), (0.18, 0.98), (0.42, 0.92), (0.66, 1.02), (0.78, 0.98), (0.83, 0.52), (0.90, 0.46), (0.97, 0.34), (1, 0.12)]
CHAIR = [(0, 1.05), (0.35, 1.0), (0.45, 0.97), (0.55, 0.88), (0.9, 0.78), (1, 0.55)]


def plinth(w=190, h=46):
    return cbox(0, 0, 0, w + 26, h * 0.4, w + 26, "column") + cbox(0, h * 0.4, 0, w, h * 0.6, w, "column")


def armour():
    """A suit of armour, 330 tall with its halberd, on (0, 0, 0), facing +z."""
    m = Mesh()
    for s in (-1, 1):
        m += lathe([(24, 0), (26, 14), (19, 22), (22, 60), (24, 78), (20, 84), (28, 120), (30, 146)], 8, "steel", 30 * s, 0)
        m += cbox(30 * s, 0, 16, 40, 16, 56, "steel")
        m += sphere(62 * s, 236, 0, 32, 8, 5, "steel", 26)
        m += lathe([(17, 0), (20, 40), (16, 52), (20, 60), (22, 96)], 8, "steel").rot_z(9 * s).move(78 * s - 16 * s, 132, 6)
        m += sphere(84 * s, 128, 14, 20, 7, 4, "steel")
    m += lathe([(46, 140), (60, 150), (48, 166), (56, 200), (60, 236), (44, 262), (22, 270)], 10, "steel")
    m += lathe([(30, 266), (36, 284), (36, 316), (24, 336), (0, 344)], 10, "steel")
    m += box(-26, 296, 30, 26, 304, 39, "black") + box(-4, 272, 34, 4, 340, 42, "steel")
    m += tube([(0, 340, 0), (0, 366, -8), (0, 372, -34), (0, 350, -56)], 11, 6, "velvet", scales=[0.7, 1, 0.9, 0.3])
    pole = cylinder(98, 10, 26, 6, 350, 6, "wood") + cone(98, 360, 26, 12, 52, 6, "steel")
    pole += prism([(98, 28), (98, 24), (150, 22), (150, 30)], 300, 352, "steel")
    return m + pole


def window_beam(z, w=320, y0=230, y1=800):
    """The light from a window at x = -X: a sheet as wide as the glass, two along its sides, and the patch on the floor."""
    reach, m = 780, Mesh()
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    m.face((-X + reach, 6, z + w / 2), (-X + reach, 6, z - w / 2), (-X + 8, y1, z - w / 2), (-X + 8, y1, z + w / 2), mat="moonbeam", uv=uv)
    for s in (-1, 1):
        zz = z + s * w * 0.36
        m.face((-X + reach * 0.42, 6, zz), (-X + reach * 0.98, 6, zz), (-X + 8, y1 - 30, zz), (-X + 8, y0 + 40, zz), mat="moonbeam", uv=[(0.1, 0), (0.9, 0), (0.9, 1), (0.1, 1)])
    patch = Mesh().face((-X + 330, 0, z + w * 0.56), (-X + reach + 60, 0, z + w * 0.56), (-X + reach + 60, 0, z - w * 0.56), (-X + 330, 0, z - w * 0.56),
                        mat="moonpatch", uv=[(0, 0), (0, 1), (1, 1), (1, 0)])
    return m, patch


def curtain(h, w, side, seed, torn=0.0, n=9, rows=6):
    """Hangs from (0, 0) down to -h, gathered towards `side` (-1 left, 1 right)."""
    rng = random.Random(seed)
    grid = []
    for k in range(rows + 1):
        t = k / rows
        row = []
        width = w * (1 - 0.42 * math.sin(math.pi * min(1, t * 1.25)) ** 2)
        for i in range(n + 1):
            s = i / n
            y = -h * t
            if k == rows:
                y += rng.random() * h * (0.10 + torn * (s if side < 0 else 1 - s))
            u = width * s
            row.append((side * -1 * (w - width) * 0 + (u if side < 0 else -u), y, 16 * math.sin(s * math.pi * 5 + seed) * (0.5 + 0.5 * t) + 22))
        grid.append(row)
    out = Mesh()
    for k in range(rows):
        for i in range(n):
            q = (grid[k + 1][i], grid[k + 1][i + 1], grid[k][i + 1], grid[k][i])
            out.face(*(q if side < 0 else q[::-1]), mat="velvet", smooth=True,
                     uv=[(p[0], p[1]) for p in (q if side < 0 else q[::-1])])
    return out


def web(size, u=0, y=0):
    """In the top left corner of a wall."""
    return Mesh().face((u, y - size, 6), (u + size, y - size, 6), (u + size, y, 6), (u, y, 6), mat="cobweb", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


def build(L, a):
    r = Room(L, a, 1, MOON, moods={"clouds_low": (0.86, 0.94, 1.15)})
    west, east = Wall(-X, (SOUTH + NORTH) / 2, 90, SOUTH - NORTH), Wall(X, (SOUTH + NORTH) / 2, 270, SOUTH - NORTH)
    south, north = Wall(0, SOUTH, 180, 2 * X), Wall(0, NORTH, 0, 2 * X)
    mid = (SOUTH + NORTH) / 2
    bands = [(-30, 512, "hills"), (512, SPRING, "clouds_low", -44)]
    for z in WINDOWS:
        west.window(mid - z, 190, 320, 610, 150)
    east.door(NURSERY_Z - mid).door(KITCHEN_Z - mid)
    south.door()
    north.door()
    grid_w = [mid - z for z in PIERS] + [mid - z for z in WINDOWS]
    r.add("west", west.mesh(bands, us=grid_w, ys=YS))
    r.add("east", east.mesh(bands, us=[-u for u in grid_w], ys=YS))
    for w, n in ((south, "south"), (north, "north")):
        # the ends reach up into the vault
        # shifted so that a cloud with eyes looks down over the middle of the door
        r.add(n, w.mesh([bands[0]], ys=YS) + w.mesh([bands[1]], ys=YS, bottom=512, off=-40))
        lunette = Mesh()
        pts = [(X * math.cos(math.pi * i / 10), SPRING + (APEX - SPRING) * math.sin(math.pi * i / 10)) for i in range(11)]
        for p, q in zip(pts, pts[1:]):
            lunette.face((0, SPRING, 0), (p[0], p[1], 0), (q[0], q[1], 0), mat="clouds", uv=[(c[0] + X, c[1] - 512) for c in ((0, SPRING), p, q)])
        r.add(n + "_lunette", w.put(lunette))

    # windows
    for i, z in enumerate(WINDOWS):
        u = mid - z
        r.add(f"reveal_{i}", west.reveal(u, 190, 320, 610, 70, "column", 150, "column"))
        glass = Mesh().face((-160, 0, -70), (160, 0, -70), (160, 610, -70), (-160, 610, -70), mat="lattice_moon" if i == 2 else "lattice", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        r.add(f"glass_{i}", west.put(glass, u, 190), mood=False, col=False, ao=False)
        r.a.collision(f"glass_{i}_solid", west.put(quad((-160, 0, -40), (160, 0, -40), (160, 610, -40), (-160, 610, -40)), u, 190), room=1)
        r.add(f"sill_{i}", west.put(box(-190, -26, 0, 190, 0, 44, "column"), u, 190))
        beam, patch = window_beam(z)
        r.add(f"beam_{i}", beam, mood=False, ao=False)
        r.add(f"patch_{i}", patch, mood=False, ao=False)
        a.light(-X + 130, 640, z, (0.42, 0.56, 0.90), 1150, 1.15)
        a.light(-X + 640, 120, z, (0.30, 0.42, 0.70), 620, 0.8, shadow=False)
        if i in (0, 1, 3, 4):  # what's left of the curtains
            for s in ((-1, 1) if i in (1, 4) else (-1,) if i == 0 else (1,)):
                r.prop(f"curtain_{i}_{s}", west.put(curtain(720 if i != 3 else 560, 150, s, i * 3 + s, 0.35 if i in (0, 3) else 0.1), u + s * 235, 850))
            r.prop(f"rod_{i}", west.put(tube([(-262, 0, 24), (262, 0, 24)], 9, 6, "gilded") + sphere(-268, 0, 24, 17, 8, 5, "gilded") + sphere(268, 0, 24, 17, 8, 5, "gilded"), u, 846))

    # floor, carpet, skirting
    xs = [-X, -500, -280, 0, 280, 500, X]
    zs = sorted({SOUTH, NORTH, *PIERS, *WINDOWS})
    r.add("floor", slab(xs, zs, 0, lambda x, z: "runner" if abs(x) < 280 else "checker").warp(lambda p: p))
    for f in a.parts[-1].mesh.faces:  # the runner's borders sit on its edges
        if f.mat == "runner":
            f.uv = [(p[0] + 280, -p[2]) for p in f.pts]
    doors_e = [(-(mid - z) - 90, -(mid - z) + 90) for z in (KITCHEN_Z, NURSERY_Z)]
    for w, n, gaps in ((west, "west", []), (east, "east", doors_e), (south, "south", [(-90, 90)]), (north, "north", [(-90, 90)])):
        r.add("skirting_" + n, rail(w, 0, 34, 14, "wood", gaps=gaps), col=False)
        r.add("dado_" + n, rail(w, 496, 26, 16, "wood", gaps=[(mid - z - 190, mid - z + 190) for z in reversed(WINDOWS)] if n == "west" else []), col=False)
        r.add("cornice_" + n, rail(w, SPRING - 26, 26, 34, "wood") + rail(w, SPRING - 46, 20, 18, "wood"), col=False)

    # vault with an arch on every pair of piers
    vault, n = Mesh(), 10
    arc = lambda k, rx=X, h=APEX - SPRING: (rx * math.cos(math.pi * k / n), SPRING + h * math.sin(math.pi * k / n))
    run = [0]
    for k in range(n):
        run.append(run[-1] + math.dist(arc(k), arc(k + 1)))
    for z1, z0 in zip([SOUTH] + PIERS + [], PIERS + [NORTH]):
        for k in range(n):
            (xa, ya), (xb, yb) = arc(k), arc(k + 1)
            vault.face((xa, ya, z0), (xa, ya, z1), (xb, yb, z1), (xb, yb, z0), mat="vault",
                       uv=[(z0, run[k]), (z1, run[k]), (z1, run[k + 1]), (z0, run[k + 1])], smooth=True)
    r.add("vault", vault)
    for i, z in enumerate(PIERS):
        rib = Mesh()
        for k in range(n):
            (xa, ya), (xb, yb) = arc(k), arc(k + 1)
            (xc, yc), (xd, yd) = arc(k, X - 58, APEX - SPRING - 52), arc(k + 1, X - 58, APEX - SPRING - 52)
            rib.face((xc, yc, z - 50), (xc, yc, z + 50), (xd, yd, z + 50), (xd, yd, z - 50), mat="wood")
            for s in (1, -1):
                q = ((xc, yc, z + 50 * s), (xa, ya, z + 50 * s), (xb, yb, z + 50 * s), (xd, yd, z + 50 * s))
                rib.face(*(q if s > 0 else q[::-1]), mat="wood")
        r.add(f"rib_{i}", rib, col=False)
        for w, s in ((west, -1), (east, 1)):
            u = (mid - z) * -s
            pier = box(-62, 0, 0, 62, SPRING, 58, "column", skip=("back", "bottom", "top")) + box(-82, 0, 0, 82, 60, 76, "column", skip=("back", "bottom")) \
                + box(-82, SPRING - 70, 0, 82, SPRING, 76, "column", skip=("back", "top"))
            r.add(f"pier_{i}_{s}", w.put(pier, u))

    # what was left behind
    spots = [("knight_a", -540, 1300, 90, 1), ("knight_b", 540, 400, 270, 2), ("knight_c", -540, -500, 90, 3), ("knight_d", 540, -1400, 270, 4)]
    for name, x, z, yaw, seed in spots:
        s = shroud(200 + seed * 4, 150, 340 + seed * 6, KNIGHT, seed=seed, folds=7 + seed % 3)
        if name == "knight_c":  # this one is an object: see bhvWingSheet
            r.prop(name, plinth().rot_y(yaw).move(x, 0, z), cbox(x, -10, z, 190, 56, 190))
            a.obj("MODEL_WING_SHEET", "bhvWingSheet", (x, 40, z), yaw, 0)
            continue
        r.prop(name, (plinth() + s.move(0, 40, 0)).rot_y(yaw).move(x, 0, z), cbox(x, -10, z, 190, 380, 190))
    r.prop("armour", (plinth() + armour().scale(1.08).move(0, 46, 0)).rot_y(90).move(-540, 0, -1400), cbox(-540, -10, -1400, 190, 400, 190))
    slipped = shroud(230, 170, 96, [(0, 1.15), (0.5, 0.95), (1, 0.6)], seed=8, rings=4, ragged=6)
    r.prop("slipped_sheet", slipped.move(-430, 0, -1290), None)
    r.prop("chair", shroud(260, 240, 250, CHAIR, seed=11, folds=5).rot_y(250).move(500, 0, 1990), cbox(500, -10, 1990, 230, 240, 220))
    # empty frames on the east wall, one of them hanging crooked
    for i, (z, w, h, y, turn, mat) in enumerate(((1750, 0, 0, 0, 0, None), (-50, 520, 400, 560, 0, "portrait"), (-1800, 340, 380, 640, -7, "ghost_mill"), (610, 230, 230, 610, 0, "ghost_moon"))):
        if mat:
            pic = frame(w, h, 46, 34, "gilded") + Mesh().face((-w / 2, -h / 2, 8), (w / 2, -h / 2, 8), (w / 2, h / 2, 8), (-w / 2, h / 2, 8), mat=mat)
            r.prop(f"frame_{i}", tint(east.put(pic.rot_z(turn), z - mid, y, 12), PICTURE))  # 12: the canvas hangs in front of the dado rail
    oval = frame(300, 380, 40, 30, "gilded") + Mesh().face((-150, -190, 8), (150, -190, 8), (150, 190, 8), (-150, 190, 8), mat="ghost_cap")
    r.prop("frame_s", tint(east.put(oval, 1690 - mid, 600, 12), PICTURE))
    a.light(560, 760, -50, (0.95, 0.70, 0.40), 520, 0.9, shadow=False)
    plaque = cbox(0, 0, 0, 150, 64, 10, "gilded") + cbox(0, 8, 4, 132, 48, 10, "brass_flat")
    for i in range(3):
        plaque += cbox(0, 18 + 11 * i, 9, (60, 104, 88)[i], 4, 2, "brass_dark")
    r.prop("plaque", east.put(plaque, 1690 - mid, 120))
    a.obj("MODEL_NONE", "bhvMessagePanel", (X - 26, 0, 1690), 270, "DIALOG_178 << 16", note="plaque under the oval frame")
    a.obj("MODEL_WING_HERO", "bhvWingHero", (X - 23, 600, 1690), 270, 0, note="the picture of Mario, when all 35 stars of the wing are found")
    a.obj("MODEL_TOAD", "bhvToadMessage", (-360, 0, 1720), 35, "DIALOG_170 << 24")
    lean = frame(420, 300, 40, 26, "gilded") + Mesh().face((-210, -150, 8), (210, -150, 8), (210, 150, 8), (-210, 150, 8), mat="ghost_cake")
    r.prop("frame_floor", tint(lean, PICTURE).rot_x(-14).rot_y(270).move(X - 62, 184, -1955), cbox(X - 45, -10, -1955, 90, 350, 470))
    # webs
    for n, (w, u, y, size, flip) in enumerate(((south, -X, SPRING - 46, 260, 0), (north, -X, SPRING - 46, 300, 0), (west, -SOUTH + mid + 170, SPRING - 46, 220, 0),
                                              (east, 1300 - mid + 62, SPRING - 70, 200, 0), (west, 500 + mid + 62, SPRING - 70, 190, 0))):
        r.prop(f"web_{n}", w.put(web(size), u, y), ao=False)
    # chandeliers that haven't burnt for years
    for i, z in enumerate((850, -950)):
        c = tube([(0, APEX, 0), (0, 700, 0)], 5, 5, "dark_iron", caps=False) + torus(0, 690, 0, 150, 9, 16, 6, "gilded") + sphere(0, 690, 0, 30, 8, 5, "gilded")
        for k in range(8):
            t = TAU * k / 8
            x, zz = 150 * math.sin(t), 150 * math.cos(t)
            c += cylinder(x, 694, zz, 17, 10, 6, "gilded", r2=22) + cylinder(x, 704, zz, 9, 34 - (k * 7) % 19, 6, "wax")
            if k % 2 == 0:
                c += tube([(x * 0.18, 692, zz * 0.18), (x, 692, zz)], 5, 5, "gilded", caps=False) + tube([(x, 696, zz), (0, 850, 0)], 3, 4, "dark_iron", caps=False)
        r.prop(f"chandelier_{i}", c.move(0, 0, z))
    for i, z in enumerate(WINDOWS):
        a.obj("MODEL_WING_DUST", "bhvWingSpin", (-330 + 30 * (i % 2), 430, z), 70 * i, f"0x3C{(3, 254, 2, 253, 4)[i]:02X}0000", note="dust in the moonlight")
    a.light(0, 420, SOUTH - 260, (0.95, 0.62, 0.34), 900, 0.7)
    a.light(0, 60, NORTH + 60, (1.0, 0.60, 0.28), 420, 0.9, shadow=False)  # evening, under the conservatory's door
    return dict(south=south, north=north, east=east, west=west)


def models(L):
    L.model("sheet", lit=False, cull=600).add("sheet", tint(shroud(212, 150, 358, KNIGHT, seed=3, folds=7), MOON), col=False)
    L.material("speck", tex=tg.glow(16, 16, "#ffffff", 1.6), fit=True, shade=False, layer="transparent", alpha=0.55, tint=(0.75, 0.86, 1.0), collide=False, two_sided=True)
    rng, m = random.Random(5), Mesh()
    for i in range(16):
        x, y, z, s = rng.uniform(-260, 260), rng.uniform(-240, 240), rng.uniform(-150, 150), rng.uniform(3, 6)
        t = rng.random() * TAU
        dx, dz = s * math.cos(t), s * math.sin(t)
        m.face((x - dx, y - s, z - dz), (x + dx, y - s, z + dz), (x + dx, y + s, z + dz), (x - dx, y + s, z - dz), mat="speck", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    L.model("dust", lit=False, cull=600).add("dust", m, col=False)
