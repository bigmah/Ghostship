# Area 2 (runs in the namespace of build.py): the works inside the windmill. The axis of the shaft is (0, 0), the floor y = 0.
# Angles as everywhere: 0 = south (+z), 90 = east (+x). One climbs clockwise seen from below: stairs, gear, great wheel, pinion, stairs, hoist, gallery.
b = L.area(2)
R2, H2, N2 = 1400, 4300, 16
APO = R2 * math.cos(math.pi / N2)
pol = lambda deg, r, y=0: (r * math.sin(math.radians(deg)), y, r * math.cos(math.radians(deg)))
M("gearface", "gearface", fit=True, surface="SURFACE_NOT_SLIPPERY")
M("millstone", "millstone", fit=True, surface="SURFACE_NOT_SLIPPERY")
M("gear_wood", "gear_wood", 300, surface="SURFACE_NOT_SLIPPERY")
M("sunbeam", L.texture("sunbeam", art.sunbeam()), (1, 1), layer="transparent", alpha=.42, tint=(1, .80, .46), shade=False, two_sided=True, **LOOK)
M("wall_low", "drystone", 560)
M("wall_mid", "plaster", 520, tint=(1, .93, .86))
M("rafters", "planks", 420, tint=(.80, .70, .72))
M("cellar", L.texture("flags", tg.cobble(64, 64, "#b09a88", "#6a5448", 22, 5)), 520, surface="SURFACE_NOT_SLIPPERY")

# == shell
v2 = [math.degrees(TAU * (k + .5) / N2) for k in range(N2)]


def wall_ring(y0, y1, mat, r0=R2, r1=R2):
    m = Mesh()
    for k in range(N2):
        a0, a1 = v2[k], v2[(k + 1) % N2]
        u0, u1 = TAU * R2 * k / N2, TAU * R2 * (k + 1) / N2
        m.face(pol(a1, r0, y0), pol(a0, r0, y0), pol(a0, r1, y1), pol(a1, r1, y1), mat=mat, uv=[(u1, y0), (u0, y0), (u0, y1), (u1, y1)])
    return m


# The camera looks in from outside, through the wall. What it sees there is the mill's outer jacket: planks, beams, a few dim windows, a floor of boards.
# Nobody gets there, nothing is solid.
BACK = (.16, .10, .14)
R3, Y3 = 2700, -200
JACKET = (.30, .22, .28)
M("jacket", "planks", 640, tint=(1, 1, 1), shade=False, **LOOK)
M("jacket_beam", "gear_wood", 420, shade=False, **LOOK)
M("jacket_floor", "planks", 560, rot=90, shade=False, **LOOK)
M("jacket_window", "window", fit=True, shade=False, tint=(.60, .45, .25), **LOOK)


def dusk(p):
    """Darker towards the top and the floor; a little light around the windows."""
    k = .55 + .45 * smoothstep(-200, 700, p[1]) * (1 - .55 * smoothstep(2200, 4300, p[1]))
    near = max(max(0, 1 - math.dist(p, w_) / 900) for w_ in JACKET_WINDOWS)
    return tuple(min(1, c * k + g * near * .5) for c, g in zip(JACKET, (.55, .36, .16)))


JACKET_WINDOWS = [pol(22.5 + 45 * k, R3 * math.cos(math.pi / N2), (900, 2250, 1500, 3050, 1100, 2600, 1700, 3300)[k]) for k in range(8)]
jacket = wall_ring(Y3, 4300, "jacket", R3, R3)
for f in list(jacket.faces):  # in storeys, so that the light on it can change with the height
    (x0_, _, z0_), (x1_, _, z1_) = f.pts[0], f.pts[1]
    (ua, _), (ub, _) = f.uv[0], f.uv[1]
    jacket.faces.remove(f)
    for ya, yb in zip((Y3, 300, 900, 1500, 2100, 2700, 3300), (300, 900, 1500, 2100, 2700, 3300, 4300)):
        jacket.face((x0_, ya, z0_), (x1_, ya, z1_), (x1_, yb, z1_), (x0_, yb, z0_), mat="jacket", uv=[(ua, ya), (ub, ya), (ub, yb), (ua, yb)])
for y in (820, 1800, 2860, 3950):
    for k in range(N2):
        a0, a1 = v2[k], v2[(k + 1) % N2]
        jacket.face(pol(a1, R3 - 60, y - 40), pol(a0, R3 - 60, y - 40), pol(a0, R3 - 60, y + 70), pol(a1, R3 - 60, y + 70), mat="jacket_beam", uv=[(1050, 0), (0, 0), (0, 110), (1050, 110)])
        jacket.face(pol(a1, R3, y + 70), pol(a1, R3 - 60, y + 70), pol(a0, R3 - 60, y + 70), pol(a0, R3, y + 70), mat="jacket_beam", uv=[(1050, 0), (1050, 60), (0, 60), (0, 0)])
for k in range(0, N2, 2):
    jacket += Mesh().face((60, Y3, R3 - 40), (-60, Y3, R3 - 40), (-60, 4300, R3 - 40), (60, 4300, R3 - 40), mat="jacket_beam", uv=[(0, 0), (0, 120), (4500, 120), (4500, 0)]).rot_y(v2[k])
for k in range(N2):  # roof and floor
    a0, a1 = v2[k], v2[(k + 1) % N2]
    jacket.face(pol(a1, R3, 4300), pol(a0, R3, 4300), pol(a0, 1700, 4900), pol(a1, 1700, 4900), mat="jacket", uv=[(1050, 0), (0, 0), (200, 1150), (850, 1150)])
    for ra, rb in ((R2 + 2, 2050), (2050, R3)):
        jacket.face(pol(a0, ra, -4), pol(a0, rb, -4), pol(a1, rb, -4), pol(a1, ra, -4), mat="jacket_floor")
jacket = jacket.paint(col=dusk)
for w_, k in zip(JACKET_WINDOWS, range(8)):
    jacket += picture(0, 0, 0, 230, 280, "jacket_window").rot_y(180 + 22.5 + 45 * k).move(w_[0] * .985, w_[1], w_[2] * .985)
b.add("jacket", jacket, col=False, ao=False, max_edge=1e9)
floor2 = Mesh().face(*[pol(a_, R2 + 4, 0) for a_ in v2], mat="cellar")
b.add("floor", floor2, max_edge=520)
b.add("wall_low", wall_ring(-10, 820, "wall_low"), max_edge=640, surface="SURFACE_NO_CAM_COLLISION")
b.add("wall_mid", wall_ring(820, 3990, "wall_mid"), max_edge=760, surface="SURFACE_NO_CAM_COLLISION")
b.add("roof", wall_ring(3990, 4700, "rafters", R2, 240) + Mesh().face(*[pol(a_, 240, 4700) for a_ in v2[::-1]], mat="dark"), max_edge=900, surface="SURFACE_NO_CAM_COLLISION")
timber = Mesh()
for k in range(0, N2):
    c_ = v2[k]
    if k % 2 == 0:
        # slanted sides, so that the camera, which looks in from outside, doesn't see them
        q_ = [(-88, R2 + 2), (-44, R2 - 58), (44, R2 - 58), (88, R2 + 2)]
        for (xa, za), (xb, zb) in zip(q_, q_[1:]):
            timber += Mesh().face((xb, 0, zb), (xa, 0, za), (xa, 3990, za), (xb, 3990, zb), mat="beam").rot_y(c_)
        timber += H.beam(pol(c_, R2 - 40, 3960), pol(c_, 250, 4670), 70, "darkwood")
for y in (820, 1800, 2860, 3950):
    ring__ = Mesh()
    for k in range(N2):
        a0, a1 = v2[k], v2[(k + 1) % N2]
        for (ra, ya), (rb, yb) in (((R2, y - 10), (R2 - 50, y - 10)), ((R2 - 50, y - 10), (R2 - 50, y + 56)), ((R2 - 50, y + 56), (R2, y + 56))):
            ring__.face(pol(a1, ra, ya), pol(a0, ra, ya), pol(a0, rb, yb), pol(a1, rb, yb), mat="beam")
    timber += ring__
b.add("timber", timber, col=False, max_edge=900)

# windows: sun from the west, lamps elsewhere
WIN = [(270, 520), (292.5, 1420), (247.5, 2380), (270, 3560), (315, 2560), (225, 1500), (135, 1500), (45, 2700), (180, 3500), (22.5, 3640), (337.5, 640), (112.5, 480)]
from mesh import polygon_normal  # noqa: E402
wins, rays = Mesh(), Mesh()
for deg, y in WIN:
    wins += H.flat_opening(210, 250, "window", 30).rot_y(180).move(0, y, APO).rot_y(deg)
    west = 200 < deg < 330
    p_ = pol(deg, APO - 60, y)
    b.light(*pol(deg, APO - 230, y - 40), (1.0, .66, .32) if west else (.95, .72, .60), 1500 if west else 900, .95 if west else .45, shadow=False)
    if west:  # a shaft of evening light, slanting down to the east
        d_ = norm((.80, -.50, -.36))
        qb = p_[0] * d_[0] + p_[2] * d_[2]  # it ends where it would come out through the opposite wall, or at the floor
        qa, qc = d_[0] ** 2 + d_[2] ** 2, p_[0] ** 2 + p_[2] ** 2 - 1290 ** 2
        reach_ = min(1700, (-qb + math.sqrt(max(0, qb * qb - qa * qc))) / qa, p_[1] / -d_[1])
        side_ = pol(deg + 90, 1)
        for o_, w_ in ((0, 100), (0, 150)):
            A = [tuple(p_[i] + side_[i] * s_ * w_ + (0, h_, 0)[i] for i in range(3)) for s_, h_ in ((-1, 0), (1, 0))]
            B = [tuple(p_[i] + side_[i] * s_ * w_ * 1.5 + d_[i] * reach_ for i in range(3)) for s_ in (-1, 1)]
            if o_ == 0 and w_ == 150:
                A = [(p_[0], p_[1] + s_ * 120, p_[2]) for s_ in (-1, 1)]
                B = [(p_[0] + d_[0] * reach_, p_[1] + d_[1] * reach_ + s_ * 180, p_[2] + d_[2] * reach_) for s_ in (-1, 1)]
            rays.face(A[0], A[1], B[1], B[0], mat="sunbeam", uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
b.add("windows", wins, col=False)
b.add("sunbeams", rays, col=False, ao=False, max_edge=1e9)

# == the axle and its frame
b.add("axle", lathe([(74, 90), (74, 3190)], 8, "bark") , max_edge=1200, surface="SURFACE_NO_CAM_COLLISION")
frame2 = Mesh()
for deg in (0, 90, 180, 270):  # the hurst round the millstones
    frame2 += cbox(330, 0, 330, 70, 330, 70, "beam", skip=("top", "bottom")).rot_y(deg)
# the beam that holds the axle's upper end and the middle of the gallery; one can balance along it
frame2 += H.beam(pol(225, APO, 2855), pol(45, APO, 2855), 130, "beam", 110)
b.add("cross_beam", frame2, max_edge=900)
bed = lathe([(470, 0), (470, 60), (440, 74)], 16, "stone", smooth=True) + disc(0, 74, 0, 440, 16, "stone")
b.add("bed_stone", bed)
# hopper over the stones, on the axle side away from the door
hop = lathe([(60, 470), (230, 760), (230, 800)], 4, "planks", smooth=False, start=45) + lathe([(214, 800), (50, 480)], 4, "dark", smooth=False, start=45)
b.add("hopper", (hop + Mesh().face((-150, 760, -150), (-150, 760, 150), (150, 760, 150), (150, 760, -150), mat="hay_top")).move(0, 0, -290), col=False)
hs = Mesh()
for x_ in (-150, 150):
    for z_ in (-440, -140):
        hs += cbox(x_, 74 if False else 0, z_, 30, 760, 30, "darkwood", skip=("top", "bottom"))
b.add("hopper_legs", hs, col=False)

# == the way up
F = {}
def deck2(name, *args, **kw):
    b.add(name, H.sector(*args, **kw), max_edge=700)


def stair2(name, *args):
    _, pic, col_ = H.winding_stairs(*args)
    b.add(name, pic, col=False, max_edge=900)
    b.add(name + "_ramp", col_, vis=False)


WALL = 1370
stair2("stairs1", 1010, WALL, 34, 128, 0, 900)
# the low end of the space below is boarded up: too low to stand in, and one got stuck there
cup = Mesh()
under = lambda t: lerp(0, 900, (t - 34) / 94) - 40
for k in range(4):
    t0, t1 = lerp(38, 62, k / 4), lerp(38, 62, (k + 1) / 4)
    cup.face(pol(t0, 1016, 0), pol(t1, 1016, 0), pol(t1, 1016, under(t1)), pol(t0, 1016, max(2, under(t0))), mat="planks")
cup.face(pol(62, 1016, 0), pol(62, WALL + 8, 0), pol(62, WALL + 8, under(62)), pol(62, 1016, under(62)), mat="planks")
if polygon_normal(cup.faces[0].pts)[0] * pol(45, 1)[0] + polygon_normal(cup.faces[0].pts)[2] * pol(45, 1)[2] > 0:
    cup.faces[:4] = cup.flip().faces[:4]
if polygon_normal(cup.faces[-1].pts)[0] * pol(152, 1)[0] + polygon_normal(cup.faces[-1].pts)[2] * pol(152, 1)[2] < 0:
    cup.faces[-1:] = cup.flip().faces[-1:]
b.add("cupboard", cup, max_edge=700)
deck2("landing1", 960, WALL, 128, 212, 900)
stair2("stairs2", 1010, WALL, 212, 250, 900, 1220)
deck2("stub2", 1010, WALL, 250, 254, 1220, n=1)
deck2("landing2", 900, WALL, 78, 188, 1890)
stair2("stairs3", 1010, WALL, 188, 246, 1890, 2480)
deck2("landing3", 940, WALL, 246, 290, 2480)
deck2("gallery", 760, WALL, 356, 496, 2960)
deck2("crown", 60, 250, 0, 360, 2918, thick=40)  # on the cross beam, round the axle: one can get past it
# splinters where the stairs broke off, and the piece that lies below
sp = Mesh()
for k, (r_, l_, dy_) in enumerate(((1050, 150, 0), (1130, 90, -8), (1210, 190, 4), (1300, 110, -4))):
    p0, p1 = pol(253, r_, 1200 + dy_), pol(253 + math.degrees(l_ / r_), r_, 1196 + dy_ - 24 * (k % 2))
    sp += H.beam(p0, p1, 58, "planks", 22, caps=True)
sp += H.beam(pol(262, 1180, 30), pol(287, 1050, 190), 90, "planks", 26, caps=True) + H.beam(pol(268, 960, 20), pol(281, 1290, 120), 80, "planks", 24, caps=True)
b.add("splinters", sp, col=False)
# props under the landings
br = Mesh()
for a0, a1, y in ((128, 212, 900), (78, 188, 1890), (246, 290, 2480), (-4, 136, 2960)):
    n_ = max(2, round((a1 - a0) / 28))
    for k in range(n_ + 1):
        t = lerp(a0 + 5, a1 - 5, k / n_)
        br += H.beam(pol(t, 1040, y - 44), pol(t, WALL, y - 390), 50, "darkwood")
b.add("braces", br, col=False)


def rail2(a0, a1, r, y):
    n_ = max(1, round(abs(a1 - a0) / 13))
    v, c = H.rail([pol(lerp(a0, a1, k / n_), r, y) for k in range(n_ + 1)], h=108, t=36)
    b.add(f"rail{len(b.parts)}", v, col=False, ao=False)
    b.collision(f"rail{len(b.parts)}", c, "SURFACE_NO_CAM_COLLISION")


rail2(134, 206, 984, 900)
rail2(112, 182, 924, 1890)
rail2(250, 268, 964, 2480)
rail2(8, 35, 784, 2960)
rail2(54, 74, 784, 2960)
rail2(106, 130, 784, 2960)

# == what lies around
stuff, hard2 = Mesh(), Mesh()
def lay(parts, deg, r_, y=0, yaw=0):
    global stuff, hard2
    x_, _, z_ = pol(deg, r_)
    _, pic, col_ = [p.rot_y(yaw).move(x_, y, z_) for p in parts]
    stuff += pic
    hard2 += col_


sacks = lambda s_=1.2: total(H.sack(0, 0, 0, s_), H.sack(140, 0, 40, s_, 50), H.sack(40, 0, 150, s_ * .95, 90))
lay(sacks(), 330, 1130, yaw=20)
lay(total(H.sack(0, 0, 0, 1.1), H.sack(120, 0, 30, .9, 40)), 68, 1240, yaw=60)
lay(sacks(1.1), 200, 1150, yaw=70)
# on the landings at the inner edge, by the railing: at the wall they would stand between Mario and the camera, which looks in from outside
lay(H.sack(0, 0, 0, 1.1), 146, 1046, 900)
lay(H.sack(0, 0, 0, .95), 154, 1042, 900)
lay(H.sack(0, 0, 0, 1.15), 117, 862, 2960)
lay(H.sack(0, 0, 0, 1.0), 125, 858, 2960)
lay(total(H.crate(0, 0, 0, 200, 8), H.crate(215, 0, 20, 170, 30)), 172, 1130)
lay(total(H.barrel(0, 0, 0), H.barrel(150, 0, 30), H.barrel(60, 0, 150)), 211, 1200)
lay(H.barrel(0, 0, 0), 162, 1008, 1890)
lay(H.crate(0, 0, 0, 140, 172), 172, 1006, 1890)
lay(H.crate(0, 0, 0, 150, 14), 14, 878, 2960)
lay(H.barrel(0, 0, 0), 25, 870, 2960)
lay(H.barrel(0, 0, 0), 254, 1040, 2480)
b.add("stuff", stuff, col=False)
b.collision("stuff_col", hard2, "SURFACE_NO_CAM_COLLISION")
# on the landings by the railing as well, with the arm towards the wall
for deg, r_, y in ((200, 1290, 0), (176, 1040, 900), (104, 985, 1890), (275, 1015, 2480), (62, 868, 2960)):
    x_, _, z_ = pol(deg, r_)
    turn = deg + 90 if r_ > 1200 else deg - 90
    _, pic, _ = H.lantern(x_, y, z_, 300, turn)
    b.add(f"lamp{deg}_{y}", pic, col=False)
    b.light(*H.lamp_pos(x_, y, z_, 300, turn), (1.0, .64, .26), 1100, .85, shadow=False)

b.light(0, 420, 1180, (1.0, .64, .26), 1100, .7, shadow=False)
# == doors: bottom south, top east
for deg, y in ((0, 0), (90, 2960)):
    fr2 = box(-150, y, -40, -95, y + 262, 30, "beam", skip=("back",)) + box(95, y, -40, 150, y + 262, 30, "beam", skip=("back",)) + box(-172, y + 262, -44, 172, y + 312, 36, "beam", skip=("back",))
    b.add(f"door_frame{deg}", (fr2.rot_y(180).move(0, 0, APO - 30)).rot_y(deg), max_edge=900)
b.camera("CAMERA_MODE_RADIAL", focus=(0, 0, 0), far=16000).sky(BACK)
b.fog = False

# == machines: models; machines.py has the objects
GEARS = {"mid": (pol(285, 940), 1390, 390), "great": ((0, 0, 0), 1570, 610), "pinion": (pol(58, 880), 1750, 235)}
for name, (r_, h_, teeth_, tooth_, hub_) in dict(gear_mid=(390, 100, 14, 70, 80), gear_great=(610, 110, 22, 75, 130), gear_pinion=(235, 100, 9, 65, 60)).items():
    pic, col_ = H.gear(r_, h_, teeth_, tooth_, hub=hub_)
    L.model(name, lit=True, cull=r_ + 200).add("gear", pic, col=False).collision("disc", col_)
pic, col_ = H.gear(560, 110, 20, 75, hub=110)
L.model("brake_wheel", lit=True, cull=900).add("gear", pic.move(0, 55, 0).rot_x(90), col=False).collision("disc", col_.move(0, 55, 0).rot_x(90))
pic, col_ = H.runner_stone()
L.model("runner_stone", lit=True, cull=700).add("stone", pic, col=False).collision("stone", col_)
pic, col_ = H.hoist()
L.model("hoist", cull=2300).add("hoist", pic, col=False).collision("pallet", col_)
shaft = H.beam((0, 3790, -APO), (0, 3790, APO), 150, "beam", 150)
b.add("windshaft", shaft, max_edge=900)
post = lathe([(56, 0), (56, 1290)], 8, "bark").move(GEARS["mid"][0][0], 0, GEARS["mid"][0][2]) + H.beam((GEARS["pinion"][0][0], 1580, GEARS["pinion"][0][2]), pol(58, APO, 1380), 90, "beam") + cbox(GEARS["pinion"][0][0], 1530, GEARS["pinion"][0][2], 110, 90, 110, "beam")
b.add("bearings", post)
b.obj("MODEL_CASTLE_WOODEN_DOOR", "bhvDoorWarp", (0, 0, APO - 30), 0, "0x00010000", note="to the plateau")
b.obj("MODEL_CASTLE_WOODEN_DOOR", "bhvDoorWarp", (APO - 30, 2960, 0), 90, "0x00020000", note="to the gallery")
