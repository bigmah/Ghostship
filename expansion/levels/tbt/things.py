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

    # the way to the castle, through the gate
    line(a, -1500, 0, 4450, 157)
    line(a, cx, 14, cz + 1250, 0)
    ring(a, cx + 760, 14, cz - 720)
    line(a, cx + 1250, 514, cz, 0)
    for i in range(4):
        x, z = ((-390, 390), (0, 360), (180, 400), (400, 250))[i]
        a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (cx + x, 14 + 1500, cz + z))
    a.obj("MODEL_HEART", "bhvRecoveryHeart", (cx + 760, 100, cz))
    a.obj("MODEL_DL_CANNON_LID", "bhvCannonClosed", (cx + CANNON[0], room.CANNON_TOP, cz + CANNON[1]), 0)
    a.obj("MODEL_BOBOMB_BUDDY", "bhvBobombBuddyOpensCannon", (cx + 620, 14, cz + 300), 10)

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
    # on the stacking rings and high on the lantern
    a.obj("MODEL_1UP", "bhv1Up", (0, room.LANTERN[1] + 600, -300))
