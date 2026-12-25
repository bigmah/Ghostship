"""Who is in the park: stars, enemies, boxes, balloons, and what differs from act to act. The machines are placed in rides.py."""
import math

from sm64kit import *          # noqa: F401,F403

import layout as l
import props as p
from rides import strut

WARM = (1.0, 0.72, 0.38)


def stars(k):
    a = k.a
    a.obj("MODEL_STAR", "bhvStar", (2700, l.HELTER_TOP + 130, -3600), param="0x00000000", note="star 1: balcony of the helter-skelter")
    # star 2 is the big top's (bigtop.py), star 3 falls out of the high striker (its pad has the index)
    a.obj("MODEL_STAR", "bhvStar", (-2560, 1590, -5830), param="0x03000000", note="star 4: signal box")
    a.obj("MODEL_NONE", "bhvHiddenRedCoinStar", (l.FIRE[0], 400, l.FIRE[1]), param="0x04000000", note="star 5: over the camp fire")
    a.obj("MODEL_NONE", "bhvMncBalloonGoal", (120, 450, -150), param="0x05000000", acts="ACT_6", note="star 6: by the moon fountain")


BALLOONS = [(0, 1010, 4250), (-1180, 1560, 100), (4500, 2090, 4210), (-4050, 3010, -1250), (-3330, 1010, -6110)]


def balloons(k):
    for i, q in enumerate(BALLOONS):
        k.a.obj(f"MODEL_MNC_BALLOON + {i}", "bhvMncBalloon", q, i * 40, f"{i} << 16", "ACT_6", note="balloon")
    k.a.obj("MODEL_BOBOMB_BUDDY", "bhvBobombBuddy", (-480, k.ground(-480, 1700), 1700), 20, "DIALOG_221 << 16", "ACT_6", note="balloon man")
    # what he sells: a bunch of balloons that stays, tied to his cart; in the other acts nobody is there
    m = Mesh()
    for i, (x, y, z, c) in enumerate(((-34, 330, 0, "red"), (40, 372, 14, "gold"), (0, 430, -30, "blue"), (-60, 410, 40, "green"), (66, 300, -40, "purple"))):
        m += sphere(x, y, z, 44, 8, 6, f"balloon_{c}", ry=52) + strut((x, y - 50, z), (0, 95, 0), 3, "cream_paint", n=3)
    k.put("balloon_cart", m + box(-60, 34, -40, 60, 96, 40, {"side": "red_panel", "top": "gold"}) + cylinder(0, 0, 0, 34, 14, 8, "iron").rot_z(90).move(66, 34, 0)
          + cylinder(0, 0, 0, 34, 14, 8, "iron").rot_z(90).move(-80, 34, 0), -640, 1760, 20, solid=box(-66, 0, -46, 66, 110, 46, skip=("bottom",)))


def rewards(k):
    """Coins and a 1-up that only the rides reach."""
    a = k.a
    hub = l.WHEEL[1] - l.HANG + 70
    pin = lambda deg: (l.WHEEL_R * math.sin(math.radians(deg)), hub + l.WHEEL_R * math.cos(math.radians(deg)), l.WHEEL[2])
    a.coins([pin(d) for d in (138, 124, 110, 96, 82, 14, -14, -28)])
    a.obj("MODEL_1UP", "bhv1Up", pin(0), note="1-up at the top of the wheel")
    # flying teacups: a crown of coins above them
    a.coins([(2450 + 345 * math.sin(math.radians(d)), 760, -2150 + 345 * math.cos(math.radians(d))) for d in range(0, 360, 60)])
    # brass ring, held out to the carousel's riders
    x, z = l.CAROUSEL[0], l.CAROUSEL[1]
    px, rx = x + 1010, x + 865
    y = k.ground(px, z)
    k.a.add("ring_post", p.post(px, z, 15, y - 10, y + 690, "gold", 6) + cylinder(px, y - 10, z, 60, 40, 8, {"side": "red_paint", "top": "gold"}, bottom=False)
            + strut((px, y + 660, z), (rx, y + 660, z), 11, "gold", n=4) + strut((px, y + 520, z), (rx + 45, y + 656, z), 8, "gold", n=3)
            + sphere(px, y + 710, z, 26, 6, 4, "lamp"), col=False)
    k.a.collision("ring_post_solid", cylinder(px, y - 10, z, 30, 690, 6, None, bottom=False))
    a.obj("MODEL_MNC_BRASS_RING", "bhvMncBrassRing", (rx, y + 580, z), 90, note="brass ring")


def enemies(k):
    a = k.a

    def put(model, behavior, x, z, up=0, param=0, acts="ALL_ACTS", yaw=0, y=None):
        a.obj(model, behavior, (x, (k.ground(x, z) if y is None else y) + up, z), yaw, param, acts)

    # guests of the living kind, more or less
    for x, z in ((-240, 3750), (260, 2700), (-1000, -1650), (1700, 1500)):
        put("MODEL_GOOMBA", "bhvGoomba", x, z)
    put("MODEL_NONE", "bhvGoombaTripletSpawner", 700, 1050)
    put("MODEL_NONE", "bhvGoombaTripletSpawner", 3700, 3950, y=l.STEP_1)
    for x, z in ((1150, -1900), (-1500, -3300), (3450, 1500)):
        put("MODEL_BLACK_BOBOMB", "bhvBobomb", x, z)
    # the dead staff
    for x, z in ((-4900, 3000), (-4700, 4000)):      # both west of the camp fire: the washing poles are quiet except in act 5
        put("MODEL_BOO", "bhvBoo", x, z)
    for x, z in ((-3500, 4300), (-2750, 3900), (-3100, 2950), (-2100, 3300)):
        put("MODEL_BOO", "bhvBoo", x, z, acts="ACT_5")
    put("MODEL_BOO", "bhvBoo", 5000, 4300, y=l.STEP_1)
    put("MODEL_BOO", "bhvBoo", 4450, 3000, acts="ACT_1 | ACT_4 | ACT_6", y=l.STEP_1)
    # flying and buzzing
    for x, y, z in ((-2250, 330, -5450), (3350, 330, -5450), (1350, 520, 3350)):
        put("MODEL_FLYGUY", "bhvFlyGuy", x, z, y=y)
    put("MODEL_AMP", "bhvCirclingAmp", 3480, -1190, 130, "1 << 16")
    put("MODEL_AMP", "bhvCirclingAmp", -3330, -5300, 90, "0 << 16", y=140)
    # scrapyard and grove
    put("MODEL_CHUCKYA", "bhvChuckya", 4850, -2700)
    for x, z in ((-4700, -3700), (-3600, -4250)):
        put("MODEL_SCUTTLEBUG", "bhvScuttlebug", x, z)
    put("MODEL_NONE", "bhvMrI", -2300, -4400)


def boxes(k):
    a = k.a

    def box_(x, z, content, up=0, y=None):
        a.obj("MODEL_EXCLAMATION_BOX", "bhvExclamationBox", (x, (k.ground(x, z) if y is None else y) + 200 + up, z), 0, f"{content} << 16", note="! box")

    box_(3150, -5200, 3, y=40)                       # Koopa shell: surf on the lake
    box_(-1650, 2750, 5)                             # three coins behind the stalls
    box_(6050, -900, 6)                              # ten coins behind the station
    for x, z in ((-5150, 3600), (-5150, 3810), (5550, -2500)):
        a.obj("MODEL_BREAKABLE_BOX", "bhvBreakableBox", (x, k.ground(x, z), z), 0, "1 << 16", note="box with coins")


def build(k):
    stars(k)
    balloons(k)
    rewards(k)
    enemies(k)
    boxes(k)


def big_top(L):
    """Area 2. Act 2: the show. In the other acts the troupe rehearses."""
    a = L.area(2)
    rest = "ACT_1 | ACT_3 | ACT_4 | ACT_5 | ACT_6"
    a.obj("MODEL_NONE", "bhvMncRingmaster", (0, 190, -760), param="0x01000000", acts="ACT_2", note="star 2: the show")
    for x, z in ((-620, 250), (620, 250), (0, -420), (0, 760)):
        a.obj("MODEL_BOO", "bhvBoo", (x, 0, z), acts=rest, note="the troupe")
    a.obj("MODEL_MAD_PIANO", "bhvMadPiano", (0, 120, -1960), 0, note="plays the organ stage")
    # high up: from plank to plank over the trapezes
    a.coins([(s * x, y, 0) for s in (-1, 1) for x, y in ((790, 1110), (600, 1020), (240, 1020))])
    a.obj("MODEL_1UP", "bhv1Up", (0, 1230, 0), note="1-up between the trapezes")
    a.coins([(928 * s, 960, z) for s in (-1, 1) for z in (-450, 0, 450)])
    for t in range(0, 360, 45):
        a.coins([(700 * math.sin(math.radians(t + 22)), 40, 700 * math.cos(math.radians(t + 22)))])
    a.obj("MODEL_HEART", "bhvRecoveryHeart", (0, 220, -760), acts=rest, note="heart")
    for x, z in ((1390, -300), (-1330, 520)):        # over the outer tubs
        a.obj("MODEL_HEART", "bhvRecoveryHeart", (x, 210, z), note="heart for the fight")
