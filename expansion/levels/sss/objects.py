"""What lies and stands around in area 1: coins, signs, poles, warps, stars, enemies and machines."""
import math

from shapes import *
import world as W
from world import C, CX, CZ, height, river_at, river_side, roll_point

LINE, RING, RING_UP, ARROW, COLUMN, FLY = 0x00, 0x02, 0x03, 0x04, 0x01, 0x10


def place(L, a, info):
    def coin_group(x, y, z, yaw, kind, note=""):
        a.obj("MODEL_NONE", "bhvCoinFormation", (x, y, z), yaw, f"0x{kind << 16:08X}", note=note)

    def machine(name, x, y, z, yaw=0, byte=0, star=0, acts="ALL_ACTS", note=""):
        """byte: 2nd parameter byte, star: 1st one"""
        model = "MODEL_NONE" if name in ("JawMaker", "Doughnut", "Fudge", "Lakitu") else "MODEL_SSS_" + name.upper()
        a.obj(model, "bhvSss" + name, (x, y, z), yaw, f"0x{(star << 24) + (byte << 16):08X}", acts, note=note)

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
    fx, fz = W.WARP_A
    a.obj("MODEL_NONE", "bhvFadingWarp", ground(fx, fz, 14), 0, "0x00140000", note="fading warp, meadow")
    ux, uy, uz = C(*W.WARP_B, W.Y3)
    a.obj("MODEL_NONE", "bhvFadingWarp", (ux, uy + 14, uz), 205, "0x00150000", note="fading warp, third tier")
    m, s = Mesh(), Mesh()                                       # two big peppermints, lying on the ground
    for x, y, z in ((fx, height(fx, fz), fz), (ux, uy, uz)):
        n, r = 16, 132
        m += facing([(x + r * .93 * math.sin(TAU * i / n), y + 14, z + r * .93 * math.cos(TAU * i / n)) for i in range(n)], (0, 1, 0), mat="mintdisc",
                    uv=[(.5 + .5 * math.sin(TAU * i / n), .5 - .5 * math.cos(TAU * i / n)) for i in range(n)])
        for i in range(n):
            m += lathe([(r, -10), (r, 9), (r * .93, 14)], 1, "red" if i // 2 % 2 else "white", x, z, arc=360 / n, start=360 / n * i).move(0, y, 0)
        s += prism(circle(x, z, r, 12), y - 20, y + 14, None)
    a.add("warp_marks", m, col=False, ao=False)
    a.collision("warp_marks_solid", s, "SURFACE_NOT_SLIPPERY")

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

    # -- machines
    x, y, z = river_at(420)[0]
    for i in range(info["rafts"]):
        machine("Raft", x, y, z, byte=i, note="cookie raft")
    for i, t in enumerate((-9.5, 9.5)):
        machine("Mint", *C(1790, t, W.Y2 - 64), byte=i, note="peppermint disc")
    for i, (r, t) in enumerate(W.CANDLES):
        machine("Candle", *C(r, t, W.Y4), t, byte=i, star=1, note="candle")
    x, _, z = river_side(W.PIERS[0][0] - 215, 720)
    sign(x, z, 80, "DIALOG_208")
    machine("Jelly", jx, height(jx, jz), jz, note="jelly at the doughnut")
    machine("Jelly", *C(1215, 238, W.Y3), note="jelly on the third tier")
    x, z = W.JELLY3
    machine("Jelly", x, height(x, z), z, note="jelly on the far bank")
    x, y, z = C(*W.JAW_HOLE, W.Y1)
    machine("JawMaker", x, y, z, W.JAW_HOLE[1], byte=11, acts="ACT_1", note="jawbreakers, now and then")
    machine("JawMaker", x, y, z, W.JAW_HOLE[1], byte=6, acts="ACT_2 | ACT_3 | ACT_4 | ACT_5 | ACT_6", note="jawbreakers, one after the other")
    machine("Doughnut", W.DOUGH[0], dough_y, W.DOUGH[1], W.DOUGH_YAW, note="through the doughnut")
    machine("Fudge", *river_at(3000)[0], note="bubbles and sound of the river")
    machine("Lakitu", 0, start_y, 6550, note="camera")

    # -- stars
    LATER = "ACT_2 | ACT_3 | ACT_4 | ACT_5 | ACT_6"
    a.obj("MODEL_STAR", "bhvStar", C(590, 0, W.Y4 + 230), 0, "0x00000000", "ACT_1", note="star 1, in front between two candles: not on the way from candle to candle")
    a.obj("MODEL_NONE", "bhvCcStarMarker", (CX, W.Y4 + 320, CZ), 0, "0x01000000", note="star 2 lands here, below the crown")
    x, y, z = roll_point(W.STAR3[0], -146, W.STAR3[1])
    a.obj("MODEL_STAR", "bhvStar", (x, y + 92, z), 0, "0x02000000", note="star 3, inside the Swiss roll")
    machine("Dome", x, y, z, W.ROLL_YAW, star=2, note="over star 3 until all five bells have rung")
    for i, d in enumerate(W.BELLS):
        (x, y, z), yaw = river_at(d)
        machine("Bell", x, y + W.BELL_Y, z, yaw, byte=i, note="sugar bell")
    a.obj("MODEL_NONE", "bhvHiddenRedCoinStar", (3960, 500, 1720), 0, "0x03000000", note="star 4, red coins")
    lx, lz = W.LAKE
    a.obj("MODEL_SSS_BOSS0", "bhvSssBully", (lx, 240, lz), 90, "0x04000000", "ACT_5", note="star 5, the burnt bully")

    # -- enemies
    def foe(model, bhv, x, z, y=None, yaw=0, param=0, acts="ALL_ACTS"):
        a.obj(model, bhv, (x, height(x, z) if y is None else y, z), yaw, param, acts)
    foe("MODEL_NONE", "bhvGoombaTripletSpawner", 1000, 3450)
    for r, t in ((2480, 288), (2560, 312), (2350, 324)):                             # first tier, left
        x, y, z = C(r, t, W.Y1)
        foe("MODEL_GOOMBA", "bhvGoomba", x, z, y)
    x, y, z = C(1750, 326, W.Y2)
    foe("MODEL_GOOMBA", "bhvGoomba", x, z, y)
    foe("MODEL_GOOMBA", "bhvGoomba", 3450, 2850)
    foe("MODEL_GOOMBA", "bhvGoomba", 4750, 3250)
    foe("MODEL_KOOPA_WITH_SHELL", "bhvKoopa", -2850, 1000, param="0x00010000")       # his shell floats on fudge
    foe("MODEL_BLACK_BOBOMB", "bhvBobomb", -3500, -2500)
    foe("MODEL_BLACK_BOBOMB", "bhvBobomb", -2900, -5700)
    for x, z in ((-2950, 3350), (-2950, 4560), (-2180, 6300)):
        foe("MODEL_PIRANHA_PLANT", "bhvPiranhaPlant", x, z)
    x, _, z = W.in_house(760, 0, 720)
    foe("MODEL_PIRANHA_PLANT", "bhvPiranhaPlant", x, z)
    foe("MODEL_BULLY", "bhvSmallBully", -4100, -2050)                                # on the bank of the river
    foe("MODEL_BULLY", "bhvSmallBully", -3900, -600)
    for s in (-1, 1):
        foe("MODEL_BULLY", "bhvSmallBully", lx + 330 * s, lz - 200 * s, 240, 90 * s, 0, "ACT_1 | ACT_2 | ACT_3 | ACT_4")
    foe("MODEL_SPINDRIFT", "bhvSpindrift", 2900, -5150)
    foe("MODEL_SPINDRIFT", "bhvSpindrift", -500, -6250)
    foe("MODEL_FLYGUY", "bhvFlyGuy", 5250, 3050, height(5250, 3050) + 250)
    a.coin_ring((lx, 300, lz), 520, 8, acts="ACT_6")                                 # nobody is left to guard them

    # -- cannon
    a.obj("MODEL_DL_CANNON_LID", "bhvCannonClosed", (W.CANNON[0], cannon_y, W.CANNON[1]), 180, "0x00400000", note="cannon")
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
    a.coins([C(2000, 15, 275 + 60), C(2120, 0, 548 + 60), C(2230, -15, W.Y1 + 60)])                # up the steps
    a.coins([(p[0], -160 + 60, p[2]) for p in (W.roll_point(545, 0, z) for z in (440, 680))])       # the first ledge in the Swiss roll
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
    a.coins([(lerp(-3900, -5100, i / 4), lerp(height(-3900, 620), height(-5100, 420), i / 4) + W.BRIDGE_RISE * math.sin(math.pi * (.1 + .2 * i)) + 70, lerp(617, 421, i / 4)) for i in range(5)])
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
    for x, z in ((-2700, 4460), (-2330, 4600), (-1980, 4790), (-1580, 4890), (-1180, 4820), (-780, 4700)):
        a.obj("MODEL_BLUE_COIN", "bhvHiddenBlueCoin", ground(x, z, 40), 0, 0)

    # -- 1-ups and hearts
    x, y, z = roll_point(0, 890, 920)
    a.obj("MODEL_1UP", "bhv1Up", (x, y, z), note="on the Swiss roll")
    x, y, z = W.in_house(215, house_y + 1390, -270)
    a.obj("MODEL_1UP", "bhv1Up", (x, y, z), note="on the chimney")
    x, z, y, _ = W.MACARONS[1]
    a.obj("MODEL_1UP", "bhv1Up", (x, y + 60, z), note="on the highest macaron")
    x, z = -7150, -2250
    a.obj("MODEL_1UP", "bhv1Up", ground(x, z, 60), note="behind the bluffs, over the fudge")
    a.obj("MODEL_HEART", "bhvRecoveryHeart", ground(-2250, -4560, 100))
    a.obj("MODEL_HEART", "bhvRecoveryHeart", roll_point(580, -60, 560), note="where one rests in the Swiss roll")
    x, y, z = C(2560, 300, W.Y1)
    a.obj("MODEL_HEART", "bhvRecoveryHeart", (x, y + 100, z))
