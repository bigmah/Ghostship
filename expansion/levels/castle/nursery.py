"""Area 4, room 2: the nursery. x 802..3002, z 0..1700, 900 high. A toy train runs round the room on a shelf and through two holes in the
painting's wall into a hidden room behind it."""
import math

import texgen as tg
import textures as tx
from shell import *
from sm64kit import *

X0, X1, Z0, Z1, H = 802, 3002, 0, 1700, 900
SHELF, SHELF_D = 430, 176          # height and depth of the train's shelf
TRACK = (X0 + 96, 96, 3640, Z1 - 96)  # x0, z0, x1, z1 of the loop: also in wing_objects.c
HOLE_W, HOLE_H, HOLE_R = 176, 290, 88   # mouse holes: high enough for Mario on top of the engine
BACK_X0, BACK_X1 = 3420, 3860      # the room behind the wall
DAIS, DAIS_Y = 2540, 2 * STEP       # the floor in front of the painting is higher: from this x on
WINDOW = (0, 505, 300, 260, 130)   # u, y, width, height, round top
WARM = (1.46, 1.34, 1.24)
PALE = (1.55, 1.62, 1.80)          # paper and ceiling: cooler than what stands in front of them
TOYS = (1.55, 1.48, 1.40)          # things that move get no light from the lamps of the room


def materials(L):
    L.material("starpaper", tex=tx.star_paper(), tile=520)
    L.material("frieze", tex=tx.toy_frieze(), tile=(240, 120))
    L.material("beadboard", tex=tx.beadboard(), tile=150)
    L.material("play_floor", tex=tx.boards(), tile=420)
    L.material("soft_sky", tex=tx.soft_sky(), tile=900)
    L.material("fur", tex=tx.fur(), tile=90)
    L.material("fur_light", tex=tx.fur("#e0b88a"), tile=90)
    L.material("quilt", tex=tx.quilt(), tile=230)
    L.material("glowstars", tex=tx.glow_dots(), tile=520, shade=False)
    L.material("house_front", tex=tx.dollhouse(), fit=True, collide=False)
    L.material("house_wall", tint=(0.95, 0.70, 0.78))
    L.material("shingle", tex=tg.shingles(32, 32, "#7a5cc0", rows=4, cols=4), tile=130)
    for name, c in dict(red=(0.88, 0.16, 0.14), blue=(0.16, 0.38, 0.86), yellow=(1.0, 0.78, 0.14), green=(0.18, 0.66, 0.26), white=(0.97, 0.95, 0.92),
                        orange=(0.96, 0.5, 0.12), pink=(0.98, 0.62, 0.74), purple=(0.55, 0.36, 0.80), cream=(1.0, 0.92, 0.76), brown=(0.42, 0.25, 0.14),
                        ink=(0.10, 0.09, 0.12), sky=(0.55, 0.78, 0.98)).items():
        L.material("p_" + name, tint=c)
    L.material("lamp_red", tint=(1.0, 0.36, 0.30), shade=False, collide=False)
    L.material("lamp_white", tint=(1.0, 0.95, 0.80), shade=False, collide=False)
    for ch, name, c in (("A", "red", "#d8303a"), ("B", "blue", "#2a62c8"), ("C", "green", "#2a9a44"), ("M", "orange", "#e07818"), ("P", "purple", "#7a48b8"), ("1", "yellow", "#d89a10"),
                        ("2", "blue", "#2a62c8"), ("3", "red", "#d8303a")):
        L.material("face_" + ch, tex=tx.letter_face(ch, c), fit=True, collide=False)


BLOCK_COL = dict(A="p_red", B="p_blue", C="p_green", M="p_orange", P="p_purple", **{"1": "p_yellow", "2": "p_blue", "3": "p_red"})


def block(ch, s=150):
    """An alphabet block with letters on five sides, standing on (0, 0, 0)."""
    m = bevel_box(0, 0, 0, s, s, s, s * 0.08, BLOCK_COL[ch])
    a, uv = s * 0.43, [(0, 0), (1, 0), (1, 1), (0, 1)]
    q = Mesh().face((-a, s / 2 - a, s / 2 + 1), (a, s / 2 - a, s / 2 + 1), (a, s / 2 + a, s / 2 + 1), (-a, s / 2 + a, s / 2 + 1), mat="face_" + ch, uv=uv)
    for k in range(4):
        m += q.rot_y(90 * k)
    return m + Mesh().face((-a, s + 1, a), (a, s + 1, a), (a, s + 1, -a), (-a, s + 1, -a), mat="face_" + ch, uv=uv)


def star_flat(r, d, mat, inner=0.45):
    """A thick star in the x-y plane."""
    pts = tg.star_points(0, 0, r, inner)
    return prism(pts, -d / 2, d / 2, mat).rot_x(90)


def teddy():
    """Sits on the floor facing +z, 330 high."""
    m = sphere(0, 105, 0, 92, 12, 8, "fur", 108) + sphere(0, 92, 40, 62, 10, 6, "fur_light", 72)
    m += sphere(0, 246, 14, 78, 12, 8, "fur", 74) + sphere(0, 228, 74, 36, 10, 6, "fur_light", 30) + sphere(0, 244, 106, 13, 6, 4, "p_ink", 10)
    for s in (-1, 1):
        m += sphere(62 * s, 306, 4, 30, 8, 5, "fur") + sphere(62 * s, 306, 20, 18, 7, 4, "fur_light")
        m += sphere(30 * s, 264, 78, 10, 6, 4, "p_ink", 13)
        m += sphere(0, 0, 0, 34, 8, 6, "fur", 62).rot_z(48 * s).rot_x(-24).move(104 * s, 140, 38)
        m += sphere(0, 0, 0, 42, 8, 6, "fur", 78).rot_x(76).rot_y(24 * s).move(66 * s, 40, 104) + sphere(88 * s, 46, 172, 34, 8, 5, "fur_light", 38)
    for s in (-1, 1):  # bow tie
        m += prism([(0, -8), (0, 8), (54 * s, 26), (54 * s, -26)] if s > 0 else [(0, 8), (0, -8), (-54, -26), (-54, 26)], -7, 7, "p_red").rot_x(90).move(0, 184, 88)
    return m + sphere(0, 184, 92, 14, 6, 4, "p_yellow")


def chest():
    """An open toy chest, 340 wide, 190 high; +z is the front."""
    w, d, h, t = 340, 210, 170, 16
    m = Mesh()
    m += box(-w / 2, 0, d / 2 - t, w / 2, h, d / 2, "p_blue") + box(-w / 2, 0, -d / 2, w / 2, h, -d / 2 + t, "p_blue")
    m += box(-w / 2, 0, -d / 2 + t, -w / 2 + t, h, d / 2 - t, "p_blue") + box(w / 2 - t, 0, -d / 2 + t, w / 2, h, d / 2 - t, "p_blue")
    for y in (0, h - 22):
        m += box(-w / 2 - 8, y, -d / 2 - 8, w / 2 + 8, y + 22, d / 2 + 8, "p_yellow", skip=("top", "bottom") if y else ("bottom",))
    m += slab([-w / 2, w / 2], [-d / 2, d / 2], h - 40, "p_brown")
    m += star_flat(46, 14, "p_yellow").move(0, 84, d / 2 + 6)
    r = d / 2 + 8
    half = lathe([(r, 0), (r, w)], 7, "p_blue", arc=180, start=-90, smooth=False) + lathe([(r - 6, 0), (r - 6, w)], 7, "p_yellow", arc=180, start=-90, smooth=False).flip()
    half = half.rot_z(-90).rot_x(-90).move(-w / 2, 0, 0)
    for s, x in ((-1, -w / 2), (1, w / 2)):  # its two ends
        end = Mesh().face(*[(x, r * math.sin(math.pi * i / 7), -s * r * math.cos(math.pi * i / 7)) for i in range(8)], mat="p_yellow")
        half += end.two_sided()
    m += half.move(0, 0, r).rot_x(-104).move(0, h, -d / 2 - 8)
    m += sphere(-88, h + 6, 14, 58, 10, 7, "p_red") + sphere(46, h - 6, 34, 40, 8, 6, "p_green") + sphere(104, h + 8, -24, 50, 9, 6, "p_orange")
    m += block("P", 92).rot_y(28).rot_z(12).move(12, h - 44, -34)
    m += tube([(118, h - 20, 40), (150, h + 110, 62)], 9, 6, "p_yellow") + star_flat(34, 12, "p_pink").rot_y(20).move(154, h + 132, 66)
    return m


def cot():
    """Bars all round, a quilt, star finials: 460 x 260, 230 high."""
    w, d, m = 460, 270, Mesh()
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2):
            m += cylinder(x, 0, z, 17, 250, 8, "p_white") + sphere(x, 262, z, 25, 8, 6, "p_yellow")
    for z in (-d / 2, d / 2):
        m += cbox(0, 205, z, w, 24, 20, "p_white") + cbox(0, 62, z, w, 24, 20, "p_white")
        for i in range(1, 9):
            m += cbox(-w / 2 + w * i / 9, 84, z, 13, 122, 13, "p_white", skip=("top", "bottom"))
    for x in (-w / 2, w / 2):
        m += cbox(x, 50, 0, 18, 180, d, "p_sky") + (star_flat(50, 26, "p_yellow").rot_y(90).move(x, 148, 0))
    m += bevel_box(0, 60, 0, w - 30, 52, d - 24, 14, "p_white") + bevel_box(38, 98, 0, w - 120, 34, d - 16, 14, "quilt") + bevel_box(-172, 104, 0, 74, 40, 170, 14, "p_white")
    return m


def shelf_track(L, r):
    """The shelf with rails: a loop through both rooms."""
    x0, z0, x1, z1 = TRACK
    d = SHELF_D
    top = Mesh()
    lip = 14
    top += box(X0, SHELF - 26, Z0, X1, SHELF, Z0 + d, "p_white", skip=("back",)) + box(X0, SHELF - 26, Z1 - d, X1, SHELF, Z1, "p_white", skip=("front",))
    top += box(X0, SHELF - 26, Z0 + d, X0 + d, SHELF, Z1 - d, "p_white", skip=("left", "front", "back"))
    r.add("shelf", top)
    # the camera stays out from under the shelf: it would be pressed down to Mario's knees
    keep = Mesh()
    for z, turn in ((Z0 + d, 0), (Z1 - d, 180)):
        w = (X1 - X0) / 2 - 200
        keep += quad((-w, 60, 0), (w, 60, 0), (w, SHELF - 26, 0), (-w, SHELF - 26, 0)).rot_y(turn).move((X0 + X1) / 2, 0, z)
    r.a.collision("r2_shelf_camera", keep, "SURFACE_CAMERA_BOUNDARY", room=2)
    br = Mesh()
    bracket = prism([(0, 0), (0, -120), (18, -120), (118, -16), (118, 0)], -11, 11, "p_blue").rot_x(-90)  # in the x-y plane, wall at x = 0
    for x in range(int(X0) + 330, int(X1) - 100, 460):
        br += bracket.rot_y(-90).move(x, SHELF - 26, Z0) + bracket.rot_y(90).move(x, SHELF - 26, Z1)
    for z in (330, 1370):
        br += bracket.move(X0, SHELF - 26, z)
    r.add("brackets", br, col=False)
    # sleepers and rails
    ties, n = Mesh(), 0
    def leg(ax, az, bx, bz):
        length_ = math.hypot(bx - ax, bz - az)
        k = int(length_ // 74)
        yaw = math.degrees(math.atan2(bx - ax, bz - az))
        out = Mesh()
        for i in range(k + 1):
            out += cbox(0, 0, -length_ / 2 + length_ * i / k, 110, 7, 24, "wood", skip=("bottom",))
        for s in (-32, 32):
            out += cbox(s, 7, 0, 8, 9, length_ + 60, "p_orange", skip=("bottom",))
        return out.rot_y(yaw).move((ax + bx) / 2, SHELF, (az + bz) / 2)
    c = 70
    ties += leg(x1 - c, z0, x0 + c, z0) + leg(x0, z0 + c, x0, z1 - c) + leg(x0 + c, z1, x1 - c, z1) + leg(x1, z1 - c, x1, z0 + c)
    r.add("track", ties, col=False, ao=False)


def hidden_room(r, east):
    """What's behind the mouse holes: a den with stars that glow in the dark."""
    y, h, hw = SHELF, HOLE_H, HOLE_W / 2
    for z, u in ((TRACK[1], TRACK[1] - 850), (TRACK[3], TRACK[3] - 850)):
        r.add(f"hole_{int(z)}", east.reveal(u, y, HOLE_W, h, BACK_X0 - X1, "beadboard", HOLE_R, "p_white"))
        r.prop(f"hole_trim_{int(z)}", arch_trim(east, u, y, HOLE_W, h, HOLE_R))
        r.no_camera(f"hole_{int(z)}", east, u, y, HOLE_W, h)
    zc = (Z0 + Z1) / 2
    west = Wall(BACK_X0, zc, 90, Z1 - Z0, base=y)
    west.window(zc - TRACK[1], 0, HOLE_W, h, HOLE_R).window(zc - TRACK[3], 0, HOLE_W, h, HOLE_R)
    walls = west.mesh([(0, 420, "glowstars")], bottom=0) + Wall(BACK_X1, zc, 270, Z1 - Z0, base=y).mesh([(0, 420, "glowstars")], bottom=0)
    mid = (BACK_X0 + BACK_X1) / 2
    walls += Wall(mid, Z0, 0, BACK_X1 - BACK_X0, base=y).mesh([(0, 420, "glowstars")], bottom=0) + Wall(mid, Z1, 180, BACK_X1 - BACK_X0, base=y).mesh([(0, 420, "glowstars")], bottom=0)
    r.add("den", walls + slab([BACK_X0, BACK_X1], [Z0, Z1], y + 420, "glowstars", up=False), mood=False)
    r.add("den_floor", slab(steps(BACK_X0, BACK_X1, 2), steps(Z0, Z1, 6), y, "quilt"), mood=False)
    r.prop("den_blocks", block("M", 110).rot_y(20).move(3470, y, 850) + block("2", 110).rot_y(-14).move(3478, y, 965) + block("C", 96).rot_y(38).move(3474, y + 110, 905),
           cbox(3472, y, 905, 110, 110, 230))
    r.a.light(3560, y + 200, 850, (0.55, 0.85, 0.45), 700, 0.9)
    r.a.obj("MODEL_1UP", "bhv1Up", (3476, y + 230, 905), 0, 0, note="den behind the wall")
    for i in range(5):
        r.a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (3760, y, 450 + i * 200), 0, 0)


def arch_trim(wall, u, y, w, h, rise, t=26, d=16, mat="p_red"):
    """A painted arch around a hole."""
    r = w / 2
    pts = [(-r, 0)] + [(-r * math.cos(math.pi * i / 10), h - rise + rise * math.sin(math.pi * i / 10)) for i in range(11)] + [(r, 0)]
    out = Mesh()
    outer = [(p[0] * (r + t) / r, p[1] * (h + t) / h if p[1] else 0) for p in pts]
    for (a, b), (c, e) in zip(zip(pts, pts[1:]), zip(outer, outer[1:])):
        out.face((a[0], a[1], d), (b[0], b[1], d), (e[0], e[1], d), (c[0], c[1], d), mat=mat)
        out.face((c[0], c[1], d), (e[0], e[1], d), (e[0], e[1], 0), (c[0], c[1], 0), mat=mat)
        out.face((a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], d), (a[0], a[1], d), mat=mat)
    return wall.put(out, u, y)


def build(L, a):
    r = Room(L, a, 2, WARM, moods={**{m: PALE for m in ("starpaper", "frieze", "soft_sky")}, "column": (1.45, 1.45, 1.5)})
    zc, xc = (Z0 + Z1) / 2, (X0 + X1) / 2
    west, east = Wall(X0, zc, 90, Z1 - Z0), Wall(X1, zc, 270, Z1 - Z0)
    north, south = Wall(xc, Z0, 0, X1 - X0), Wall(xc, Z1, 180, X1 - X0)
    west.door()
    east.painting(y=DAIS_Y + PAINTING_Y)
    for z in (TRACK[1], TRACK[3]):
        east.window(z - zc, SHELF, HOLE_W, HOLE_H, HOLE_R)
    north.window(*WINDOW)
    bands = [(-30, 210, "beadboard"), (210, 780, "starpaper"), (780, H, "frieze")]
    for n, w in dict(west=west, east=east, north=north, south=south).items():
        r.add(n, w.mesh(bands, us=steps(-w.w / 2, w.w / 2, 6), ys=(430, 600)))
        gaps = [(-90, 90)] if n == "west" else []
        r.add("skirt_" + n, rail(w, 0, 30, 12, "p_white", gaps=gaps), col=False)
        r.add("dado_" + n, rail(w, 204, 18, 16, "p_white", gaps=gaps if n == "west" else [(-330, 330)] if n == "east" else []), col=False)
        r.add("crown_" + n, rail(w, H - 24, 24, 26, "p_white"), col=False)
    u, y, w, h, rise = WINDOW
    r.add("window_reveal", north.reveal(u, y, w, h, 60, "p_white", rise, "p_white"))
    r.add("window_glass", north.put(Mesh().face((-150, 0, -60), (150, 0, -60), (150, 260, -60), (-150, 260, -60), mat="lattice_moon", uv=[(0, 0.35), (1, 0.35), (1, 1), (0, 1)]), u, y),
          mood=False, ao=False)
    r.pane("window", north, u, y, w, h)
    r.add("window_trim", arch_trim(north, u, y, w, h, rise, 24, 18, "p_white"), col=False)
    r.add("window_sill", north.put(box(-190, -22, 0, 190, 0, 34, "p_white", skip=("back",)), u, y), col=False)
    r.add("ceiling", slab(steps(X0, X1, 6), steps(Z0, Z1, 5), H, "soft_sky", up=False))
    # floor; the dais with the painting, open where the painting's strips lie
    r.add("floor", slab(steps(X0, DAIS - TREAD, 5), [Z0, 280, 543, 748, 952, 1157, 1420, Z1], 0, "play_floor"))
    s0, s1, front = zc - 360, zc + 360, DAIS - TREAD
    r.add("dais", slab([DAIS, 2720, X1 - 102, X1], [Z0, 280, 543, 748, 952, 1157, 1420, Z1], DAIS_Y, "play_floor", skip=lambda x, z: x > X1 - 102 and 543 < z < 1157))
    riser = Mesh()
    for z0, z1, x, y0, y1, m in ((Z0, s0, DAIS, -10, DAIS_Y, "p_white"), (s1, Z1, DAIS, -10, DAIS_Y, "p_white"), (s0, s1, DAIS, STEP, DAIS_Y, "carpet"), (s0, s1, front, -10, STEP, "carpet")):
        riser += quad((x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0), m)
    riser += slab([front, DAIS], [Z0, s0], 0, "play_floor") + slab([front, DAIS], [s1, Z1], 0, "play_floor") + slab([front, DAIS], steps(s0, s1, 3), STEP, "carpet")
    riser += quad((front, -10, s1), (DAIS, -10, s1), (DAIS, STEP, s1), (front, STEP, s1), "carpet") + quad((DAIS, -10, s0), (front, -10, s0), (front, STEP, s0), (DAIS, STEP, s0), "carpet")
    r.add("steps", riser)
    r.add("carpet", slab([DAIS, 2720, X1 - 102], steps(s0, s1, 3), DAIS_Y + 1.5, "carpet") + box(DAIS - 5, DAIS_Y - 8, Z0, DAIS + 8, DAIS_Y + 3, s0, "wood", skip=("bottom",)) + box(DAIS - 5, DAIS_Y - 8, s1, DAIS + 8, DAIS_Y + 3, Z1, "wood", skip=("bottom",)), col=False, ao=False)
    for i, (za, zb, post) in enumerate(((112, s0 - 14, 1), (s1 + 14, Z1 - 112, 0))):
        see, stop = balustrade([(DAIS + 22, DAIS_Y, za), (DAIS + 22, DAIS_Y, zb)], 92, posts=(post,), post="p_white", knob="p_yellow")
        r.prop(f"balusters_{i}", see, stop, ao=False)
    # picture books next to the teddy, so that nobody gets lost behind him
    books = Mesh()
    for y, w, d_, m, yaw in ((0, 128, 176, "p_red", 4), (38, 118, 160, "p_blue", -9), (72, 108, 150, "p_yellow", 12)):
        t = 38 if y == 0 else 34
        books += (cbox(0, y, 0, w, 6, d_, m) + cbox(0, y + t - 6, 0, w, 6, d_, m) + cbox(-w / 2 + 4, y + 6, 0, 8, t - 12, d_, m, skip=("top", "bottom")) + cbox(6, y + 6, 0, w - 16, t - 12, d_ - 12, "p_cream", skip=("top", "bottom"))).rot_y(yaw)
    r.prop("books", books.move(2648, DAIS_Y, 1586), cbox(2648, DAIS_Y - 10, 1586, 134, 116, 196))
    # grey columns carry the shelf in the corners
    for i, (x, z, y) in enumerate(((X0 + 55, Z0 + 55, 0), (X0 + 55, Z1 - 55, 0), (X1 - 55, Z0 + 55, DAIS_Y), (X1 - 55, Z1 - 55, DAIS_Y))):
        top = SHELF - 26
        r.add(f"column_{i}", cbox(x, y - 10, z, 100, top - y + 10, 100, "column", skip=("bottom", "top")) + cbox(x, y - 10, z, 124, 50, 124, "column", skip=("bottom",)) + cbox(x, top - 34, z, 124, 34, 124, "column", skip=("top",)))
    rug = Mesh()
    for i, (r0, r1, m) in enumerate(((0, 175, "p_cream"), (175, 320, "p_sky"), (320, 420, "p_yellow"), (420, 455, "p_red"))):
        rug += ring(1960, 5, zc, r0, r1, 24, m) if r0 else disc(1960, 5, zc, r1, 24, m)
    rug += lathe([(462, 0), (455, 5)], 24, "p_red", 1960, zc)
    star = [(1960 + 150 * x, zc + 150 * y) for x, y in tg.star_points(0, 0, 1, 0.45)]
    rug += Mesh().face(*[(x, 6.5, z) for x, z in reversed(star)], mat="p_yellow")
    r.add("rug", rug, col=False, ao=False)

    shelf_track(L, r)
    hidden_room(r, east)

    # the way up: blocks in the corner by the door
    for ch, x, z, y, yaw, s in (("A", 1160, 1330, 0, 12, 150), ("B", 985, 1290, 0, -9, 150), ("1", 978, 1296, 150, 14, 144)):
        r.add(f"block_{ch}", block(ch, s).rot_y(yaw).move(x, y, z))
    for ch, x, z, y, yaw, s in (("C", 1790, 104, 0, 8, 150), ("3", 1955, 110, 0, -10, 150), ("M", 1872, 104, 150, 4, 140), ("P", 2130, 118, 0, 30, 120)):  # under the window
        r.add(f"block2_{ch}", block(ch, s).rot_y(yaw).move(x, y, z))
    # nothing falls between them and the wall
    r.a.collision("r2_blocks_solid", box(1726, -10, 0, 2020, 149, 60) + box(1806, 140, 0, 1938, 289, 60) + box(2084, -10, 0, 2184, 119, 70), room=2)
    r.prop("teddy", teddy().scale(1.12).rot_y(222).move(2800, DAIS_Y, 1395), cylinder(2800, DAIS_Y - 10, 1395, 105, 360, 8))
    r.prop("chest", chest().move(1420, 0, 150), cbox(1420, -10, 150, 356, 190, 226) + cbox(1420, 170, 60, 356, 130, 60))
    # its head against the wall, so close to the column that Mario doesn't fit in between
    r.prop("cot", cot().rot_y(-90).move(2738, DAIS_Y, 262), box(2584, DAIS_Y - 10, Z0 - 10, X1 - 100, DAIS_Y + 205, 508))
    # doll's house on a low table
    dh = Mesh()
    dh += cbox(0, 150, 0, 300, 230, 160, "house_wall", skip=("front",)) + Mesh().face((-150, 150, 80), (150, 150, 80), (150, 380, 80), (-150, 380, 80), mat="house_front", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for s in (-1, 1):
        dh += quad((-172, 366, 104 * s), (172, 366, 104 * s), (172, 480, 0), (-172, 480, 0), "shingle") if s > 0 else quad((172, 366, -104), (-172, 366, -104), (-172, 480, 0), (172, 480, 0), "shingle")
        g = [(150 * s, 380, 80), (150 * s, 380, -80), (150 * s, 470, 0)]
        dh.face(*(g if s > 0 else g[::-1]), mat="house_wall")
    dh += cbox(84, 440, -20, 36, 74, 36, "p_red") + cbox(0, 126, 0, 380, 24, 210, "wood")
    for x in (-168, 168):
        for z in (-84, 84):
            dh += cbox(x, 0, z, 24, 126, 24, "wood")
    r.prop("dollhouse", dh.scale(0.92).rot_y(180).move(1690, 0, 1580), cbox(1690, -10, 1580, 350, 146, 195) + cbox(1690, 130, 1580, 276, 260, 150))
    # night light on a little stool
    lamp = cylinder(0, 0, 0, 50, 70, 10, "p_blue", 42) + cylinder(0, 70, 0, 26, 56, 10, "lamp_white", 22) + lathe([(74, 116), (80, 132), (68, 168), (38, 194), (0, 204)], 12, "lamp_red") + disc(0, 116, 0, 74, 12, "lamp_white").flip()
    for k in range(5):
        t = TAU * k / 5
        lamp += sphere(66 * math.sin(t), 154, 66 * math.cos(t), 17, 7, 4, "lamp_white", 15)
    r.prop("nightlight", lamp.move(980, 0, 380), cylinder(980, -10, 380, 78, 214, 8))
    a.light(980, 190, 430, (1.0, 0.62, 0.40), 950, 0.75, shadow=False)
    a.light(xc, 700, zc, (0.95, 0.80, 0.62), 1700, 0.42, shadow=False)
    a.light(X1 - 380, 520, zc, (1.0, 0.86, 0.64), 850, 0.40, shadow=False)
    r.prop("ball", sphere(0, 0, 0, 78, 14, 9, "p_red").paint(mat="p_white", where=lambda n, c: math.atan2(c[0], c[2]) % (TAU / 3) < TAU / 6).rot_z(24).rot_x(30).move(1290, 78, 520), sphere(1290, 78, 520, 76, 8, 4))
    # paper stars on threads
    for i, (x, z, y, m, s) in enumerate(((1350, 600, 690, "p_yellow", 46), (1700, 1150, 730, "p_pink", 38), (2250, 520, 700, "p_white", 42), (2550, 1130, 740, "p_yellow", 36), (1230, 1130, 745, "p_white", 34))):
        r.prop(f"star_{i}", star_flat(s, 10, m).rot_y(40 * i).move(x, y, z) + tube([(x, y + s, z), (x, H, z)], 2, 4, "p_white", caps=False), ao=False)

    # objects
    for i in range(3):
        a.obj(f"MODEL_WING_TRAIN_{'ENGINE' if i == 0 else 'WAGON'}", "bhvWingTrain", (TRACK[0], SHELF, 850), 0, f"0x00{i:02X}0000", note="toy train")
    a.obj("MODEL_WING_ROCKING_HORSE", "bhvWingRockingHorse", (1960, 0, 1430), 200, 0)
    a.obj("MODEL_WING_MOBILE", "bhvWingSpin", (2738, 590, 350), 0, "0x00600000", note="mobile over the cot")
    a.obj("MODEL_TOAD", "bhvToadMessage", (1160, 0, 1180), 150, "DIALOG_173 << 24")
    for i in range(3):
        a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (1250 + i * 160, SHELF, Z0 + 46), 0, 0, note="on the shelf")
    r.painting(Wall(X1, zc, 270, Z1 - Z0, base=DAIS_Y), 0, 0x32, 0x64, 0x1F, "LEVEL_TBT", floor_mat="play_floor", stand=360)
    return dict(door=west)


def models(L):
    """Things that move in here."""
    e = L.model("train_engine", lit=False, cull=300)
    m = cbox(0, 20, 0, 74, 18, 150, "p_red") + lathe([(30, 0), (30, 84)], 12, "p_blue").rot_x(90).move(0, 66, -14) + sphere(0, 66, 70, 29, 10, 5, "p_ink")
    m += torus(0, 0, 0, 30, 5, 12, 6, "p_yellow").rot_x(90).move(0, 66, 66) + torus(0, 0, 0, 30, 5, 12, 6, "p_yellow").rot_x(90).move(0, 66, 12)
    m += cylinder(0, 90, 44, 10, 26, 8, "p_yellow", 17) + sphere(0, 98, 10, 13, 8, 5, "p_yellow")
    m += cbox(0, 38, -44, 72, 76, 62, "p_red") + bevel_box(0, 112, -44, 92, 14, 84, 5, "p_blue") + cbox(0, 70, -44, 74, 30, 34, "lamp_white")
    m += prism([(-32, 74), (32, 74), (0, 104)], 12, 30, "p_yellow")
    for z, rr in ((-46, 25), (6, 18), (50, 18)):
        for s in (-1, 1):
            m += (cylinder(0, 0, 0, rr, 10, 10, "p_yellow") + cylinder(0, 10, 0, rr * 0.45, 5, 8, "p_red")).rot_z(-90 * s).move(37 * s, rr, z)
    e.add("engine", tint(m, TOYS), col=False)
    # Mario may walk along the train: no gaps between the cars, a tongue closes the corners in the curves. No undersides either, and walls
    # down to the shelf: under a low ceiling he'd be squashed, and that takes three seconds. The cars are 148 apart (wing_objects.c).
    # The tongue is only a floor: walls that overlap push twice, and between shelf and wall that was enough to throw him into the gallery.
    e.collision("box", cbox(0, -20, 3, 84, 128, 154, skip=("bottom",)))
    w = L.model("train_wagon", lit=False, cull=300)
    m = cbox(0, 22, 0, 74, 46, 126, "p_green") + cbox(0, 60, 0, 82, 10, 136, "p_yellow") + cbox(0, 30, 70, 14, 10, 30, "p_ink") + cbox(0, 60, 70, 46, 9, 26, "p_blue")
    for x, y, z, c, s in ((-14, 80, 30, "p_red", 24), (16, 82, -4, "p_blue", 27), (-12, 78, -34, "p_orange", 24)):
        m += sphere(x, y, z, s, 9, 6, c)
    for z in (-36, 36):
        for s in (-1, 1):
            m += (cylinder(0, 0, 0, 18, 10, 10, "p_yellow") + cylinder(0, 10, 0, 8, 5, 8, "p_red")).rot_z(-90 * s).move(37 * s, 18, z)
    w.add("wagon", tint(m, TOYS), col=False)
    w.collision("box", cbox(0, -20, 0, 84, 104, 148, skip=("bottom",)) + quad((-34, 84, 118), (34, 84, 118), (34, 84, 74), (-34, 84, 74)))

    h = L.model("rocking_horse", lit=False, cull=500)
    R, m = 330, Mesh()
    for s in (-1, 1):
        path = [(56 * s, R - (R - 9) * math.cos(t), (R - 9) * math.sin(t)) for t in [(-0.62 + 1.24 * i / 10) for i in range(11)]]
        m += tube(path, 13, 6, "p_red")
        for z, zz in ((70, 92), (-70, -98)):
            m += tube([(44 * s, 150, z), (50 * s, 90, (z + zz) / 2), (56 * s, R - (R - 9) * math.cos(zz / R) + 8, zz)], 19, 7, "p_white", scales=[1.2, 0.85, 0.7])
    for zz in (120, -126):
        m += cbox(0, R - (R - 9) * math.cos(zz / R) - 2, zz, 112, 14, 26, "p_blue")
    m += sphere(0, 0, 0, 62, 12, 8, "p_white", 118).rot_x(90).scale(1, 1.0, 1).move(0, 172, 0)
    m += tube([(0, 186, 74), (0, 246, 112), (0, 296, 138)], 40, 9, "p_white", scales=[1.25, 0.95, 0.8])
    m += sphere(0, 0, 0, 36, 10, 6, "p_white", 40).rot_x(0).move(0, 304, 146) + tube([(0, 306, 150), (0, 276, 208)], 30, 8, "p_white", scales=[1, 0.72]) + sphere(0, 272, 210, 23, 8, 5, "p_pink")
    for s in (-1, 1):
        m += cone(19 * s, 334, 134, 13, 38, 6, "p_white") + sphere(31 * s, 312, 164, 8, 6, 4, "p_ink", 11)
        m += sphere(30 * s, 166, 158, 11, 6, 4, "p_yellow")
    m += tube([(-78, 262, 128), (78, 262, 128)], 9, 6, "p_red")
    for i in range(7):
        t = i / 6
        m += sphere(0, lerp(346, 208, t), lerp(112, 36, t) - 6 * math.sin(math.pi * t), 21, 7, 5, "p_orange", 26)
    m += tube([(0, 206, -104), (0, 214, -146), (0, 160, -176), (0, 104, -170)], 22, 7, "p_orange", scales=[0.6, 1, 0.95, 0.3])
    m += bevel_box(0, 218, -6, 84, 20, 116, 8, "p_red") + bevel_box(0, 228, -58, 78, 34, 22, 8, "p_red") + cbox(0, 150, 0, 128, 72, 26, "p_yellow", skip=("top", "bottom"))
    h.add("horse", tint(m, TOYS), col=False)
    # Closed down to the floor and without undersides: a ceiling that comes down with the head would squash Mario.
    h.collision("body", cbox(0, 0, 0, 120, 238, 230, skip=("bottom",)) + cbox(0, 0, 140, 60, 330, 80, skip=("bottom",)))

    m = Mesh() + torus(0, 0, 0, 120, 6, 18, 6, "p_white") + cylinder(0, 0, 0, 5, 340, 6, "p_white", bottom=False) + tube([(-120, 0, 0), (120, 0, 0)], 4, 5, "p_white") + tube([(0, 0, -120), (0, 0, 120)], 4, 5, "p_white")
    for i, (c, k) in enumerate((("p_yellow", "s"), ("p_white", "m"), ("p_pink", "s"), ("p_sky", "c"), ("p_yellow", "s"), ("p_white", "c"))):
        t = TAU * i / 6
        x, z, drop = 120 * math.sin(t), 120 * math.cos(t), 62 + (i % 2) * 34
        m += tube([(x, 0, z), (x, -drop, z)], 2, 4, "p_white", caps=False)
        if k == "s":
            m += star_flat(34, 10, c).rot_y(math.degrees(t)).move(x, -drop - 28, z)
        elif k == "m":
            m += sphere(x, -drop - 24, z, 26, 10, 7, c)
        else:
            m += sphere(x, -drop - 22, z, 22, 8, 5, c) + sphere(x + 20 * math.cos(t), -drop - 26, z - 20 * math.sin(t), 16, 7, 4, c) + sphere(x - 20 * math.cos(t), -drop - 26, z + 20 * math.sin(t), 16, 7, 4, c)
    L.model("mobile", lit=False, cull=500).add("mobile", tint(m, TOYS), col=False)
