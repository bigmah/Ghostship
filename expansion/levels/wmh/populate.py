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
a.obj("MODEL_1UP", "bhv1Up", on(-4900, 5950, 100), note="in the hollow log")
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
sign(a, on(150, -5050), 0, 199)
sign(a, on(-2640, 5110), 10, 200)

# -- area 2
ring_coins(b, 0, 180 + 60, 0, 300)
path_coins(b, [pol(t, 1190, lerp(0, 900, (t - 34) / 94)) for t in (50, 70, 90, 112)], 5)
ring_coins(b, 0, 1570 + 60, 0, 440)
path_coins(b, [pol(t, 1190, lerp(1890, 2480, (t - 188) / 58)) for t in (198, 210, 222, 236)], 5)
path_coins(b, [pol(t, 1080, 2960) for t in (18, 34, 50, 66)], 4)
path_coins(b, [pol(t, 1100, 900) for t in (160, 175, 190)], 3)
b.obj("MODEL_1UP", "bhv1Up", pol(225, 1180, 2855 + 55 + 60), note="at the far end of the beam under the gallery")
sign(b, pol(338, 1150, 0), 150, 201)
