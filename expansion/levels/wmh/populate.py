# Runs in the namespace of build.py after things.py and inside.py: coins, signs, 1-ups, teleports, poles.
def path_coins(area, pts, n, dy=55, ground=None):
    """n coins evenly along a line of (x, z) or (x, y, z) points."""
    q = [(p[0], ground(*p) if len(p) == 2 else p[1], p[-1]) for p in pts]
    seg = [math.dist(p[::2], s[::2]) for p, s in zip(q, q[1:])]
    for i in range(n):
        d = sum(seg) * i / max(1, n - 1)
        for k, l in enumerate(seg):
            if d <= l or k == len(seg) - 1:
                break
            d -= l
        t = d / l
        x, y, z = (lerp(q[k][j], q[k + 1][j], t) for j in range(3))
        area.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (x, (ground(x, z) if len(pts[0]) == 2 else y) + dy, z))


def ring_coins(area, x, y, z, r, n=8):
    area.coin_ring((x, y, z), r, n)


def sign(area, pos, yaw, dialog):
    area.obj("MODEL_WOODEN_SIGNPOST", "bhvMessagePanel", pos, yaw, f"DIALOG_{dialog} << 16", note="sign")


def on(x, z, dy=0):
    return (x, G(x, z) + dy, z)


# -- area 1
path_coins(a, [(400, 5060), (470, 4560), (670, 4200)], 5, ground=G)
path_coins(a, [(700, 270, 3500), (700, 270, 2400)], 5)
for i, (_, a0, a1, _) in enumerate(P.RAMPS):
    r_ = P.TERRACES[i][0] + (-P.RAMP_W / 2 if i == 0 else P.RAMP_W / 2)
    path_coins(a, [P.polar(lerp(a0, a1, .12 + .76 * k / 6), r_) for k in range(7)], 5, ground=G)
path_coins(a, [(-1000, 1850), (-2200, 1250), (-2900, 600)], 5, ground=G)
path_coins(a, [(-3390, -700), (-3390, -1900)], 4, ground=G)
path_coins(a, [(-2480, -3600), (-2130, -4280)], 4, ground=G)
path_coins(a, [(1500, -4850), (2500, -4250), (3100, -3400)], 5, ground=G)
path_coins(a, [(1500, 1560), (2500, 700), (3050, 80)], 5, ground=G)
path_coins(a, [(5000, 60), (5480, 300), (5560, 1000)], 4, ground=G)
path_coins(a, [(-800, 5480), (-2300, 5300)], 4, ground=G)
path_coins(a, [(-5650, 215 + 50, 3600), (-5650, 215 + 66, 3975), (-5650, 215 + 50, 4350)], 4)
ring_coins(a, P.STONE[0], 330 + 70, P.STONE[1], 830)
path_coins(a, [(5250, 1470, 3650), (5250, 1470, 2650)], 5)                     # ridge of the barn
path_coins(a, [(4980, P.LOFT_Y, -1250), (4980, P.LOFT_Y, -850)], 3)                   # terrace of the watermill
path_coins(a, [(p[0], p[1], p[2]) for p in hb[2][2:-2]], 5)                           # hanging bridge
path_coins(a, [(4640, 1240, -3500), (4600, 1262, -4500), (4400, 1285, -5300)], 5)     # flume
for c_, r_ in ((5, 5), (5, 3), (3, 1), (2, 0), (0, 0), (1, 2), (1, 4), (3, 4), (4, 5), (0, 3), (4, 0), (5, 1)):  # maze
    x, z = centre(c_, r_)
    a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (x, P.MAZE_Y + 60, z))
for deg in (-60, -90, -120, 150, 120):                                               # gallery of the windmill
    x, z = P.polar(deg, 690)
    a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (x, P.TOP + 1180 + 60, z))

REDS = [("shelf behind the waterfall", (5330, P.SHELF_Y + 80, -6850)), ("rock in the pool", (4560, 150 + 80, -5950)), ("in the wheel's race, under water", (4580, -260, -620)),
        ("ridge of the covered bridge", (700, 270 + 640 + 70, 2900)), ("stepping stone", (2330, 80 + 80, 2360)), ("under the covered bridge", (700, -10, 3150)),
        ("bottom of the millpond", (-4020, G(-4020, 4180) + 90, 4180)), ("under the west bridge", (-5650, -10, 4281))]
for note, p_ in REDS:
    a.obj("MODEL_RED_COIN", "bhvRedCoin", p_, note=note)

a.obj("MODEL_BLUE_COIN_SWITCH", "bhvBlueCoinSwitch", on(2480, 3420), 0, note="blue coin switch in the stubble field")
for x, z in ((2230, 3720), (2760, 4350), (2900, 3950), (3130, 3300), (2480, 3130), (2720, 3640)):
    a.obj("MODEL_BLUE_COIN", "bhvHiddenBlueCoin", on(x, z, 60))

a.obj("MODEL_1UP", "bhv1Up", (P.SILO[0], 235 + 1420 + 296 + 60, P.SILO[1]), note="on the silo")
a.obj("MODEL_1UP", "bhv1Up", (6420, P.SHELF_Y + 60, -6880), note="shelf beyond the waterfall")
a.obj("MODEL_1UP", "bhv1Up", (LOG[0], G(*LOG[:2]) + 100, LOG[1]), note="in the hollow log")
a.obj("MODEL_HEART", "bhvRecoveryHeart", (-3800, P.PATCH_Y + 100, 1050), note="heart at the pumpkin patch")
a.obj("MODEL_HEART", "bhvRecoveryHeart", on(3050, -1750, 100), note="heart on the east side")
px, pz = P.SILO[0] + 440 * math.sin(math.radians(P.SILO_LADDER)), P.SILO[1] + 440 * math.cos(math.radians(P.SILO_LADDER))
a.obj("MODEL_NONE", "bhvPoleGrabbing", on(px, pz), param=f"{int(235 + 1500 - G(px, pz)) // 10} << 16", note="ladder of the silo")

for x, z, node in (FAIRY + (3,), NORTH_RING + (4,)):
    a.obj("MODEL_NONE", "bhvFadingWarp", on(x, z), 0, f"0x{node << 16:08X}", note="teleport in the mushroom ring")

sign(a, on(160, 5230), 14, 192)
sign(a, on(1000, 1760), -20, 193)
sign(a, (430, P.TOP, -330), 0, 194)
sign(a, on(-2870, -2830), 100, 195)
sign(a, on(-3560, 700), 70, 196)
sign(a, on(4980, 60), 30, 197)
sign(a, (5250 + 190, 1476, 2080), 0, 198)
sign(a, on(150, -5300), 0, 199)
sign(a, on(-2640, 5110), 10, 200)
sign(a, (P.polar(58, 690)[0], P.TOP + 1180, P.polar(58, 690)[1]), 58, 203)

# enemies. Every act has its own mixture
def foe(model, behavior, x, z, acts="ALL_ACTS", dy=0, byte=0, y=None, yaw=0, area=None):
    (area or a).obj("MODEL_" + model, behavior, (x, (G(x, z) if y is None else y) + dy, z), yaw, f"0x00{byte:02X}0000", acts=acts, note="enemy")


ODD, EVEN = "ACT_1 | ACT_3 | ACT_5", "ACT_2 | ACT_4 | ACT_6"
goomba = lambda x, z, acts="ALL_ACTS", **kw: foe("GOOMBA", "bhvGoomba", x, z, acts, **kw)
for x, z in ((-900, 1900), (-1150, 2120), (-3650, -350), (2050, 1050), (-1750, -5450), (-1250, -5250)):
    goomba(x, z)
for x, z in ((-2900, 700), (2750, -4000), (3050, -3650)):
    goomba(x, z, EVEN)
for c_, r_ in ((3, 4), (1, 1), (4, 1)):
    goomba(*centre(c_, r_))
for deg, r_ in ((-95, 2560), (-108, 2620), (165, 1980)):
    goomba(*P.polar(deg, r_))
for deg, r_, ty, acts in ((-150, 2620, 560, "ALL_ACTS"), (70, 2020, 900, "ALL_ACTS"), (80, 1520, 1240, "ALL_ACTS"), (150, 900, 1560, EVEN)):
    foe("BLACK_BOBOMB", "bhvBobomb", *P.polar(deg, r_), acts, y=ty)
foe("KOOPA_WITH_SHELL", "bhvKoopa", 1500, 4100, byte=1)
foe("KOOPA_WITH_SHELL", "bhvKoopa", -4300, 4750, byte=1)
foe("KOOPA_WITH_SHELL", "bhvKoopa", 5650, 700, EVEN, byte=1)
for x, y, z, acts in ((2900, 420, 1750, "ALL_ACTS"), (3950, 420, 300, "ALL_ACTS"), (-2100, 420, 2250, "ALL_ACTS"), (700, 700, -5150, EVEN)):
    foe("FLYGUY", "bhvFlyGuy", x, z, acts, y=y)
foe("HEAVE_HO", "bhvHeaveHo", 5000, 1350, "ACT_2 | ACT_3 | ACT_6")
foe("CHUCKYA", "bhvChuckya", 900, -5350, "ACT_3 | ACT_6")  # lookout.c keeps him away from the cliff
# moles in the pumpkin patch, whenever nobody fights there
MOLES = "ACT_1 | ACT_2 | ACT_3 | ACT_4 | ACT_6"
for x, z in ((-5500, -250), (-4900, 150), (-5650, 500), (-5050, 850), (-4500, 450), (-5300, 200)):
    foe("DL_MONTY_MOLE_HOLE", "bhvMontyMoleHole", x, z, MOLES, y=P.PATCH_Y + 9)  # above the vines
for byte in (0, 1):
    foe("MONTY_MOLE", "bhvMontyMole", -5150, 330, MOLES if byte == 0 else "ACT_4 | ACT_6", y=P.PATCH_Y, byte=byte)
for x, z in ((-190, 330), (-520, -120), (-420, 190), (60, 460), (0, 0)):  # what the lodger left behind
    a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (P.LODGE[0] + x, P.PATCH_Y + (60 if x else 190), P.LODGE[1] + z), acts="ACT_6")

# -- area 2
for deg, r_ in ((112, 960), (175, 760), (325, 1000)):
    foe("SCUTTLEBUG", "bhvScuttlebug", *pol(deg, r_)[::2], y=20, area=b)
for deg, r_, y in ((60, 900, 1300), (330, 900, 1100)):  # low down: nobody is pushed off the hoists
    foe("SWOOP", "bhvSwoop", *pol(deg, r_)[::2], y=y, area=b)
ring_coins(b, 0, 180 + 60, 0, 300)
path_coins(b, [pol(t, 1190, lerp(0, 900, (t - 34) / 94)) for t in (50, 70, 90, 112)], 5)
ring_coins(b, 0, 1570 + 60, 0, 440)
path_coins(b, [pol(t, 1190, lerp(1890, 2480, (t - 188) / 58)) for t in (198, 210, 222, 236)], 5)
path_coins(b, [pol(t, 1080, 2960) for t in (18, 34, 50, 66)], 4)
path_coins(b, [pol(t, 1100, 900) for t in (160, 175, 190)], 3)
b.obj("MODEL_1UP", "bhv1Up", pol(225, 1180, 2855 + 55 + 60), note="at the far end of the beam under the gallery")
sign(b, pol(338, 1150, 0), 150, 201)
