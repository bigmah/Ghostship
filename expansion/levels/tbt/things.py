"""Coins, signs, secrets and stars of area 1. Machines are in machines.py, area 2 in house.py."""
import math

import room
import track
from machines import key_places, model_id
from mesh import TAU

RED_COINS = [(4960, 150, -2350), (5080, 1190, 960), (5190, 1220, -1700), (5480, 1750, -2560), (5080, 1710, -420),
             (5235, 2330, 1720), (5560, 2550, -300), (5900, 2750, -2350)]
CANNON = room.CANNON


def line(a, x, y, z, yaw=0, flying=False):
    a.obj("MODEL_NONE", "bhvCoinFormation", (x, y, z), yaw, f"{'0x10' if flying else '0x00'} << 16", note="5 coins")


def ring(a, x, y, z, flying=False, upright=False, yaw=0):
    a.obj("MODEL_NONE", "bhvCoinFormation", (x, y, z), yaw, f"0x{(0x10 if flying else 0) | (3 if upright else 2):02X} << 16", note="8 coins")


def sign(a, dialog, x, y, z, yaw):
    a.obj("MODEL_WOODEN_SIGNPOST", "bhvMessagePanel", (x, y, z), yaw, f"DIALOG_{dialog} << 16")


def build(L):
    a = L.area(1)
    cx, cz = room.CASTLE
    q = room.quilt_height

    # signs
    sign(a, 181, -3050, 0, 4900, 25)
    sign(a, 182, cx - 780, 14, cz + 1900, 0)
    sign(a, 183, room.STATION_X - 560, 224, 3010, 0)
    sign(a, 184, -2130, 0, 5480, -75)
    sign(a, 185, 4450, 0, 2350, -90)
    sign(a, 186, -3380, 0, 4560, 20)
    sign(a, 189, room.HOUSE_DOOR[0] + 330, 60, 5080, 90)
    sign(a, 190, 3500, 0, 190, -90)       # left of the lowest key
    sign(a, 191, 1640, 0, 2560, -20)

    # stars that lie in plain sight; the others are made by machines
    a.obj("MODEL_STAR", "bhvStar", (cx - 170, 2010, cz - 130), 0, "0 << 24")
    a.obj("MODEL_STAR", "bhvStar", (6130, 3680, 1800), 0, "3 << 24")

    # the way to the castle, through the gate
    line(a, -1500, 0, 4450, 157)
    line(a, cx, 14, cz + 1250, 0)
    ring(a, cx + 760, 14, cz - 720)
    line(a, cx + 1250, 514, cz, 0)
    for i in range(4):
        x, z = ((-390, 390), (0, 360), (180, 400), (400, 250))[i]
        a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (cx + x, 14 + 1500, cz + z))
    a.obj("MODEL_HEART", "bhvRecoveryHeart", (cx + 760, 100, cz))
    # The cannon looks to the window (166 degrees) and turns by 38 to each side: the balloon on the rings, the tank, the drawers, the
    # window seat. The rest guards the stars that lie in the open: tower, bookcase and mobile would all be in its reach.
    a.obj("MODEL_DL_CANNON_LID", "bhvCannonClosed", (cx + CANNON[0], room.CANNON_TOP, cz + CANNON[1]), 0, "0x36 << 16")
    a.obj("MODEL_NONE", "bhvTbtCannonRest", (cx + CANNON[0], 0, cz + CANNON[1]), 0, "38 << 16")
    a.obj("MODEL_BOBOMB_BUDDY", "bhvBobombBuddyOpensCannon", (cx + 620, 14, cz + 300), 10, acts="ACT_2 | ACT_3 | ACT_4 | ACT_5 | ACT_6")

    # behind the doll's house: up the drainpipe into the gutter
    (px, pz), (gx, gy) = room.PIPE, room.GUTTER
    a.obj("MODEL_NONE", "bhvPoleGrabbing", (px, 0, pz), 0, f"{gy // 10} << 16", note="drainpipe")
    line(a, -6520, gy + 2, 5000)
    a.obj("MODEL_1UP", "bhv1Up", (-6520, gy + 2, 6300))

    # in the light that falls through the door
    line(a, -1150, 0, 6060, 110)

    # rails, station, bench
    line(a, room.STATION_X, 224, 3050, 90)
    line(a, -960, track.DECK + 24, -4500, 90)
    line(a, -1500, 1000, -5700, 90)
    a.obj("MODEL_1UP", "bhv1Up", (-650, 1700, -6640))

    # bed: up the quilt, round the hill, the dark below
    line(a, -2950, 800, 1000, 0)
    ring(a, -5500, q(-5500, 1000), 1000)
    ring(a, -5200, 0, 300)
    line(a, -4600, 24, -1500, 0)
    x, z = -3900, 1750
    a.obj("MODEL_BLUE_COIN_SWITCH", "bhvBlueCoinSwitch", (x, q(x, z), z))
    for x, z in ((-4300, 1000), (-4400, 200), (-4300, -600), (-4700, -1300), (-5400, -1350), (-5900, -800)):
        a.obj("MODEL_BLUE_COIN", "bhvHiddenBlueCoin", (x, q(x, z), z))

    ring(a, -5950, 1200, -4250)     # round the lamp on the night table, beside milk and cookies

    # aquarium: a ring over the ruin, a line through its gate
    ring(a, 2050, 800, -5980, True)
    line(a, 2050, 330, -5980, -24, True)

    # drawers, ruler
    for i, (y, z) in enumerate(((512, -3930), (912, -4280), (1312, -4630), (1712, -4980))):
        line(a, 4900, y, z, 90)
    line(a, 5000, 2200, -5600, 90)
    line(a, 5560, 2420, -4130, 0)
    a.obj("MODEL_1UP", "bhv1Up", (6360, 0, -6200))     # behind the chest of drawers

    # bookshelf
    line(a, 5050, 950, -400, 0)
    line(a, 5420, 1750, 900, 0)
    line(a, 5600, 2550, 300, 0)
    for p in RED_COINS:
        a.obj("MODEL_RED_COIN", "bhvRedCoin", p)
    a.obj("MODEL_NONE", "bhvHiddenRedCoinStar", (5620, 2800, -1700), 0, "4 << 24")

    # the tall pencil is a pole up to the second board
    (px, pz), ph = room.PENCILS
    a.obj("MODEL_NONE", "bhvPoleGrabbing", (px, 345, pz), 0, f"{(ph - 345 - 90) // 10} << 16", note="tall pencil")

    # piano: a coin on every white key
    for x, y, z, black in key_places():
        if not black:
            a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (x - 130, 345, z))
    # marble run: coins all the way up
    path = track.marble_path()
    for i in range(4, len(path) - 4, 7):
        x, y, z = path[i]
        a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (x, y + 5, z))

    # floor: along the dominoes, on the lying crayon, by the doll's house, in the toy chest
    line(a, 700, 0, 5350, 105)
    x0, x1, z0, z1, rim = room.CHEST
    ring(a, 4800, 60, 5700)
    for z in (-300, 0, 300):
        a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (-4530, 960, 5400 + z))
    # in the basket under the balloon, where the spinning top throws him
    bx, by, bz = room.BASKET
    for dx, dz in ((-110, -110), (110, -110), (-110, 110), (110, 110), (0, 0)):
        a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (bx + dx, by + 10, bz + dz))
    # on top of the balloon that is tied to the stacking rings: a shot with the cannon, through a ring of coins
    bx, by, bz = room.BALLOON_2
    a.obj("MODEL_1UP", "bhv1Up", (bx, by + 460, bz))
    for x, y, z in ((802, 1171, -418), (845, 1723, -1116), (888, 2175, -1809), (930, 2527, -2497)):
        a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (x, y - 60, z))
    # top of the bookshelf, and five and five and five on the way of the paper plane
    ring(a, 6000, 3500, -450)
    path = track.plane_path(q)
    for t in (0.27, 0.5, 0.72):
        i = round(t * (len(path) - 1))
        p0, p, p1 = path[i - 5], path[i], path[i + 5]
        line(a, p[0], p[1] + 60, p[2], math.degrees(math.atan2(p1[0] - p0[0], p1[2] - p0[2])), True)

    foes(a)


def foes(a):
    cx, cz = room.CASTLE

    def foe(model, bhv, pos, yaw=0, param="0", acts="ALL_ACTS"):
        a.obj(model, bhv, pos, yaw, param, acts=acts)
    # rug and floor
    foe("MODEL_NONE", "bhvGoombaTripletSpawner", (2000, 14, -500))
    foe("MODEL_GOOMBA", "bhvGoomba", (-1900, 14, 900), 90)
    foe("MODEL_GOOMBA", "bhvGoomba", (3000, 0, 4300), 180)
    foe("MODEL_NONE", "bhvGoombaTripletSpawner", (3050, 24, -2300), 0, f"{2 | 2 << 2} << 16")          # five tiny ones before the drawers
    foe("MODEL_KOOPA_WITH_SHELL", "bhvKoopa", (-300, 0, -3600), 90, "1 << 16")
    # castle: guards of tin, bob-ombs in the yard
    foe(model_id("soldier"), "bhvTbtSoldier", (cx + 1250, 514, cz), 0, "8 << 16")
    foe(model_id("soldier"), "bhvTbtSoldier", (cx + 750, 14, cz - 150), 0, "4 << 16")     # not in the south yard: there the way up begins
    foe(model_id("soldier"), "bhvTbtSoldier", (cx - 800, 1014, cz - 1250), 90, "3 << 16", acts="ACT_1")
    foe(model_id("soldier"), "bhvTbtSoldier", (cx, 14, cz + 2180), 90, "9 << 16", acts="ACT_1 | ACT_2")
    foe("MODEL_BLACK_BOBOMB", "bhvBobomb", (cx + 150, 14, cz - 750), 0)
    foe("MODEL_BLACK_BOBOMB", "bhvBobomb", (cx - 800, 14, cz - 500), 0)
    # over the bed and in the dark below
    foe("MODEL_FLYGUY", "bhvFlyGuy", (-5400, 2700, 900), 90)
    foe("MODEL_FLYGUY", "bhvFlyGuy", (-4600, 2350, -900), 90, "1 << 16")
    for i, (x, z) in enumerate(((-5700, -900), (-5900, 500), (-5300, -1900), (-6100, 1500), (-5350, 1300))):
        foe(model_id("dust_bunny"), "bhvTbtDustBunny", (x, 0, z), 90, f"{i} << 16")
    # books that fly at Mario, more of them when he is after the red coins
    for x, y, z, acts in ((5150, 1000, -900, "ALL_ACTS"), (5330, 1800, 250, "ALL_ACTS"), (5600, 2600, 900, "ALL_ACTS"), (4900, 200, 1500, "ACT_5"), (5330, 1800, -1900, "ACT_5"), (5600, 2600, -900, "ACT_5")):
        foe("MODEL_BOOKEND", "bhvFlyingBookend", (x, y, z), -90, "0", acts)
    for i, (x, z) in enumerate(((6330, -300), (5850, 520))):    # two more on top of the shelf
        a.obj(model_id("dust_bunny"), "bhvTbtDustBunny", (x, 3500, z), -90, f"{i + 5} << 16")
    # aquarium
    for i in range(5):
        foe("MODEL_CYAN_FISH", "bhvTbtFish", (2400, (640, 420, 780, 530, 720)[i], -5900), 0, f"{i} << 16")
    foe("MODEL_NONE", "bhvChirpChirp", (2400, 600, -5900))
    a.obj("MODEL_NONE", "bhvTbtAirStone", (2860, 240, -6150))
