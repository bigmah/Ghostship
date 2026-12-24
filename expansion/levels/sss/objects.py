"""What lies and stands around in area 1: coins, signs, poles, warps, and the first position of every machine."""
import math

from shapes import *
import world as W
from world import C, CX, CZ, height, river_at, roll_point

SOLID = "bhvSssSolid"                   # a model that only stands there; machines get their own behavior later
RAFT, MINT, CANDLE, FLAME, JELLY, JAW, BUMP = ("MODEL_SSS_" + n for n in ("RAFT", "MINT", "CANDLE", "FLAME", "JELLY", "JAWBREAKER", "BUMPER"))
LINE, RING, RING_UP, ARROW, COLUMN, FLY = 0x00, 0x02, 0x03, 0x04, 0x01, 0x10


def place(L, a, info):
    def coin_group(x, y, z, yaw, kind, note=""):
        a.obj("MODEL_NONE", "bhvCoinFormation", (x, y, z), yaw, f"0x{kind << 16:08X}", note=note)

    def solid(model, col, x, y, z, yaw=0, note=""):
        a.obj(model, SOLID, (x, y, z), yaw, f"0x{col << 16:08X}", note=note)

    def sign(x, z, yaw, dialog, y=None):
        a.obj("MODEL_WOODEN_SIGNPOST", "bhvMessagePanel", (x, height(x, z) if y is None else y, z), yaw, f"{dialog} << 16")

    def pole(x, z, h, y=None):
        a.obj("MODEL_NONE", "bhvPoleGrabbing", (x, height(x, z) if y is None else y, z), 0, f"{int(h / 10)} << 16", note="pole")

    ground = lambda x, z, dy=0: (x, height(x, z) + dy, z)
    p0, p1, slice_top = info["fork"]
    dough_y = info["dough"]
    sauce, wafers, cones, road = info["ice"]
    house_y, cup_y, (start_y, cannon_y) = info["house"], info["cup"], info["start"]

    # -- warps
    a.obj("MODEL_NONE", "bhvSpinAirborneWarp", (0, start_y + 900, 6550), 180, "0x000A0000", note="start")
    mx, _, mz = C(1700, 15)
    a.obj("MODEL_NONE", "bhvAirborneWarp", (mx, 535, mz), 15, "0x000C0000", note="back from the slide")
    dx, dy, dz = C(W.TIERS[3][0] + W.LIP - 30, W.DOOR_T, W.Y3)
    a.obj("MODEL_NONE", "bhvWarp", (dx, dy, dz), 0, "0x0C0B0000", note="into the slide")
    fx, fz = -650, 1500
    a.obj("MODEL_NONE", "bhvFadingWarp", ground(fx, fz), 0, "0x00140000", note="fading warp, meadow")
    ux, uy, uz = C(1230, 200, W.Y3)
    a.obj("MODEL_NONE", "bhvFadingWarp", (ux, uy, uz), 200, "0x00150000", note="fading warp, third tier")
    m = Mesh()
    for x, y, z in ((fx, height(fx, fz), fz), (ux, uy, uz)):
        m += picture(0, 0, 0, 230, 230, "mint_mark").rot_x(-90).move(x, y + 3, z)
    a.add("warp_marks", m, col=False, ao=False)

    # -- signs
    sign(330, 6260, 20, "DIALOG_205")
    sign(700, 960, 18, "DIALOG_206")
    x, y, z = C(780, 16, W.Y4)
    sign(x, z, 0, "DIALOG_207", y)
    sign(-3560, 330, 60, "DIALOG_208")
    sign(3330, 1330, 0, "DIALOG_209")
    sign(-2460, -5230, 140, "DIALOG_210")
    x, y, z = C(1230, 17, W.Y3)
    sign(x, z, 0, "DIALOG_211", y)
    jx, jz = W.pol_out(W.DOUGH, 960)
    sign(jx + 330, jz + 60, 0, "DIALOG_212")
    x, _, z = W.in_house(330, 0, 830)
    sign(x, z, W.HOUSE_YAW, "DIALOG_213")
    sign(1950, -5560, 170, "DIALOG_214")

    # -- poles
    for x, z, h, R, _ in W.LOLLIES:
        pole(x, z, h - 10)
    for x, z, h, _ in W.CANES:
        pole(x, z, h)

    # -- machines (first position; see NOTES.md for their paths)
    d, n = 520, 0
    while d < W.RIVER_LENGTH - 300:
        (x, y, z), yaw = river_at(d)
        solid(RAFT, 0, x, y - 14, z, yaw + 37 * n, "raft")
        d += 700
        n += 1
    for t in (-9.5, 9.5):
        x, y, z = C(1790, t, W.Y2 - 64)
        solid(MINT, 1, x, y, z, 0, "peppermint disc")
    for r, t in W.CANDLES:
        x, y, z = C(r, t, W.Y4)
        solid(CANDLE, 2, x, y, z, t, "candle")
        a.obj(FLAME, "bhvSssFlame", (x, y + 318, z), 0, 0, note="flame")
    solid(JELLY, 3, jx, height(jx, jz), jz, 0, "jelly at the doughnut")
    x, y, z = C(1215, 238, W.Y3)
    solid(JELLY, 3, x, y, z, 0, "jelly on the third tier")
    x, z = -6250, 3300
    solid(JELLY, 3, x, height(x, z), z, 0, "jelly on the far bank")

    # -- cannon
    a.obj("MODEL_CANNON_BASE", "bhvCannon", (W.CANNON[0], cannon_y - 340, W.CANNON[1]), 180, "0x00600000", note="cannon") if False else None
    a.obj("MODEL_DL_CANNON_LID", "bhvCannonClosed", (W.CANNON[0], cannon_y, W.CANNON[1]), 180, "0x00000000", note="cannon")
    bx, bz = W.CANNON[0] - 640, W.CANNON[1] + 330
    a.obj("MODEL_BOBOMB_BUDDY", "bhvBobombBuddyOpensCannon", ground(bx, bz, 24), 200, 0)

    # -- yellow coins, in the order of the walk
    coin_group(*ground(60, 5000, 30), 180, LINE)
    coin_group(*ground(40, 3450, 30), 0, RING)
    x, y, z = W.DOUGH[0], dough_y, W.DOUGH[1]
    coin_group(x, y - 200, z, W.DOUGH_YAW, RING_UP | FLY, "in the doughnut")
    for t0, y0, y1 in ((40, 155, 300), (74, 565, 730)):
        a.coins([C(2990, t0 + 3.2 * i, lerp(y0, y1, i / 4) + 60) for i in range(5)])
    a.coins([C(2400, 118 + 7 * i, W.Y1 + 60) for i in range(5)])                     # first tier
    coin_group(*C(2420, 178, W.Y1 + 60), 0, RING)
    a.coins([C(2620, 214 + 9 * i, W.Y1 + 60) for i in range(6)])                     # the narrow ledge below the second ramp
    a.coins([C(2290, 214 + 9 * i, lerp(W.Y1, W.Y2, (19 + 9 * i) / 75) + 70) for i in range(5)])
    a.coins([C(1760, 300 + 7 * i, W.Y2 + 60) for i in range(5)])
    a.coins([C(1790, t, W.Y2 + 90) for t in (-9.5, 9.5)])
    a.coins([C(1670, 74 + 12 * i, lerp(W.Y2, W.Y3, (14 + 12 * i) / 82.5) + 70) for i in range(5)])
    a.coins([C(1970, 80 + 12 * i, W.Y2 + 60) for i in range(4)])
    a.coins([C(1215, 168 + 8 * i, W.Y3 + 60) for i in range(4)])
    a.coins([C(1215, 252 + 8 * i, W.Y3 + 60) for i in range(4)])
    a.coins([C(390, 72 * i, W.Y4 + 60) for i in range(5)])                           # round the rosette
    # fork and slice
    a.coins([(lerp(p0[0], p1[0], f), lerp(p0[1], p1[1], f) + 70, lerp(p0[2], p1[2], f)) for f in (.15, .35, .55, .75)])
    x, _, z = pol(*W.SLICE, 1050, 84)
    a.coins([pol(*W.SLICE, 1050, t, slice_top + 60) for t in (70, 98)])
    # forest
    x, z = -2560, 4640
    coin_group(*ground(x, z, 30), 0, RING)
    for i in (1, 6):
        x, z, h, *_ = W.LOLLIES[i]
        a.coins([(x, height(x, z) + 160 + 150 * k, z) for k in range(4)])
    # bridge and bluffs
    a.coins([(lerp(-3900, -5100, i / 4), lerp(height(-3900, 620), height(-5100, 420), i / 4) + 150 * math.sin(math.pi * (.1 + .2 * i)) + 70, lerp(617, 421, i / 4)) for i in range(5)])
    for x, z, w, dd, h, yaw in W.BLUFFS:
        a.coins([(x + 140 * s, height(x, z) + h + 60, z) for s in (-1, 1)])
    # round the north
    a.coins([ground(x, z, 60) for x, z in ((-3300, -400), (-3260, -900), (-3200, -1500), (-3130, -2100), (-3050, -2700))])
    a.coins([ground(x, z, 60) for x, z in ((-300, -5480), (150, -5450), (600, -5450), (1050, -5440))])
    a.coins([ground(x, z, 60) for x, z in ((3000, -5880), (3450, -5860), (3900, -5800), (4350, -5600))])
    a.coins([W.in_house(x, house_y + 80, z) for x, z in ((-420, -180), (-420, 200), (380, 240), (380, -160))])
    # teacup: a ring on the milk, more at the bottom
    a.coins([(p[0], W.MILK_Y - 90, p[2]) for p in (pol(*W.CUP, 480, 45 * i) for i in range(8))])
    a.coins([(p[0], cup_y + 320, p[2]) for p in (pol(*W.CUP, 170, 90 * i) for i in range(4))])

    # -- red coins of the ice cream peak
    reds = []
    x, z = 5250, 2550
    reds.append(ground(x, z, 70))
    reds.append((road[7][0], road[7][1] + 80, road[7][2]))
    reds.append((road[24][0], road[24][1] + 80, road[24][2]))
    reds.append((wafers[1][0], wafers[1][1] + 80, wafers[1][2]))
    reds += [(x, y + 80, z) for x, y, z in cones]
    reds.append((W.SCOOP[0], 1980, W.SCOOP[1]))
    for p in reds:
        a.obj("MODEL_RED_COIN", "bhvRedCoin", p)
    a.coins([(road[i][0], road[i][1] + 70, road[i][2]) for i in (3, 5, 10, 14, 17, 20)])

    # -- blue coins: the switch is in the forest, the coins run to the edge of the wood
    x, z = -3120, 4420
    a.obj("MODEL_BLUE_COIN_SWITCH", "bhvBlueCoinSwitch", ground(x, z), 0, 0)
    for x, z in ((-2700, 4460), (-2250, 4500), (-1800, 4560), (-1350, 4650), (-900, 4700), (-450, 4600)):
        a.obj("MODEL_BLUE_COIN", "bhvHiddenBlueCoin", ground(x, z, 40), 0, 0)

    # -- 1-ups and hearts
    x, y, z = roll_point(0, 890, 920)
    a.obj("MODEL_1UP", "bhv1Up", (x, y, z), note="on the Swiss roll")
    x, y, z = W.in_house(330, house_y + 1410, -270)
    a.obj("MODEL_1UP", "bhv1Up", (x, y, z), note="on the chimney")
    x, z, y, _ = W.MACARONS[1]
    a.obj("MODEL_1UP", "bhv1Up", (x, y + 60, z), note="on the highest macaron")
    x, z = -7150, -2250
    a.obj("MODEL_1UP", "bhv1Up", ground(x, z, 60), note="behind the bluffs, over the fudge")
    a.obj("MODEL_HEART", "bhvRecoveryHeart", ground(-2250, -4560, 100))
    x, y, z = C(2560, 300, W.Y1)
    a.obj("MODEL_HEART", "bhvRecoveryHeart", (x, y + 100, z))
