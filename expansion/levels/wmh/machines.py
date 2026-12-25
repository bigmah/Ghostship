# Runs in the namespace of build.py after things.py and inside.py: the models of everything that moves, and where it stands.
# The behaviors are in levels/wmh/objects.c and critters.c.
import moving as V  # noqa: E402


def machine(name, parts, **kw):
    """Loads as MODEL_WMH_<NAME>; its collision, if any, is wmh_<name>_collision."""
    pic, col_ = parts
    m = L.model(name, **kw)
    m.add(name, pic, col=False)
    if col_.faces:
        m.collision(name, col_)


machine("sails", V.sails(), lit=True, cull=1700)
machine("sail_board", V.sail_board(), cull=600)
machine("bell", V.bell(), lit=True, cull=250, shadow=None)
machine("wheel", V.water_wheel(), lit=True, cull=1100, shadow=None)
machine("wheel_board", V.wheel_board(), cull=500)
machine("balloon", H.balloon(), cull=2200)
machine("balloon_door", V.balloon_door(), cull=400, shadow=None)
machine("pilot", V.pilot(), cull=300, shadow=None)
machine("burner_flame", V.flame(), cull=400, shadow=None)
L.model("balloon_shut").collision("shut", V.balloon_shut())
machine("maze_gate", H.maze_gate(), cull=700)
bale_ = H.bale(0, -190, 0, 190, 330, 90)
machine("hay_bale", (bale_[1].rot_y(-90), bale_[2].rot_y(-90)), lit=True, cull=500)
machine("leaf", (H.leaf(), Mesh()), cull=200, shadow=None)
machine("big_pumpkin", V.big_pumpkin(P.LODGE[2]), cull=700)
machine("shell", V.shell(P.LODGE[2]), cull=700)
machine("chunk", V.chunk(), lit=True, cull=250, shadow=None)
machine("crow_up", V.crow(True), lit=True, cull=250)
machine("crow_down", V.crow(False), lit=True, cull=250)
machine("straw", V.straw_tuft(), cull=150, shadow=None)
machine("lift", V.lift(), cull=600)
machine("rope", V.lift_rope(), cull=4600, shadow=None)

# small life (garden.c)
def flat_picture(name, size, mat, y0, **kw):
    """A picture that always faces the camera, its lower edge at y0."""
    L.model(name, billboard=True, **kw).add(name, picture(0, y0 + size / 2, 0, size, size, mat))


flat_picture("glow", 300, "glow", -150, cull=300)
flat_picture("puff", 200, "puff", -100, cull=400)
flat_picture("puff_thin", 200, "puff_thin", -100, cull=400)
for k_ in ("apple_tree", "apple_tree_a", "apple_tree_b"):  # the last two for lookout.c
    flat_picture(k_, 460, k_, -10, cull=600)
q_ = 620
L.model("foam_ring", cull=900).add("foam_ring", Mesh().face((-q_, 0, q_), (q_, 0, q_), (q_, 0, -q_), (-q_, 0, -q_), mat="foam_ring", uv=[(0, 0), (1, 0), (1, 1), (0, 1)]))
machine("eyes", V.eyes(), cull=100, shadow=None)
machine("apple", V.apple(), lit=True, cull=100)
machine("stage_gate", V.stage_gate(), cull=400)

LATER = "ACT_2 | ACT_3 | ACT_4 | ACT_5 | ACT_6"


def thing(area, model, behavior, pos, note, yaw=0, byte=0, star=None, **kw):
    area.obj("MODEL_WMH_" + model.upper() if model else "MODEL_NONE", behavior, pos, yaw, f"0x{(star - 1 if star else 0):02X}{byte:02X}0000", note=note, **kw)


# -- the sails: hub, four boards, the star in the weathercock's nest
thing(a, "sails", "bhvWmhSails", P.HUB, "sails")
for k in range(4):
    r_ = (V.OUTER, V.INNER)[k % 2]
    t = math.radians(90 + 90 * k)
    thing(a, "sail_board", "bhvWmhSailBoard", (P.HUB[0] + r_ * math.cos(t), P.HUB[1] + r_ * math.sin(t), P.HUB[2] + 170), f"board on arm {k}", byte=k)
thing(a, None, "bhvWmhBellStar", P.STARS[2][1], "star 2, comes when all four bells have rung", star=2)

# -- water wheel
thing(a, "wheel", "bhvWmhWheel", P.WHEEL[:3], "water wheel")
for k in range(8):
    t = math.radians(45 * k)
    thing(a, "wheel_board", "bhvWmhWheelBoard", (P.WHEEL[0] + 10, P.WHEEL[1], P.WHEEL[2]), f"board {k} of the wheel (placed at its axle)", byte=k)

# -- balloon
thing(a, "balloon", "bhvWmhBalloon", P.BALLOON, "balloon, at its landing stage")
a.obj("MODEL_STAR", "bhvStar", P.STARS[6][1], param=f"{6 - 1} << 24", note="star 6")

# -- maze
gx, gz = (centre(*GATE[0])[0] + centre(*GATE[1])[0]) / 2, centre(*GATE[0])[1]
thing(a, "maze_gate", "bhvWmhMazeGate", (gx, P.MAZE_Y, gz), "gate of the maze, where it is closed", 90)
a.obj("MODEL_PURPLE_SWITCH", "bhvFloorSwitchHiddenObjects", (centre(*SWITCH)[0], P.MAZE_Y, centre(*SWITCH)[1]), param="0x00020000", note="purple switch: opens the gate for 400 frames")
a.obj("MODEL_STAR", "bhvStar", P.STARS[3][1], param=f"{3 - 1} << 24", note="star 3")

# -- star 1 and the red coins' star
a.obj("MODEL_STAR", "bhvStar", P.STARS[1][1], param=f"{1 - 1} << 24", note="star 1")
a.obj("MODEL_NONE", "bhvHiddenRedCoinStar", P.STARS[4][1], param=f"{4 - 1} << 24", note="star 4, red coins")

# -- the patch: the pumpkin with the lodger
LODGE_ = (P.LODGE[0], P.PATCH_Y, P.LODGE[1])
thing(a, "big_pumpkin", "bhvWmhPumpkin", LODGE_, "it munches and grumbles", acts="ACT_1 | ACT_2 | ACT_3 | ACT_4", star=5, byte=0)
thing(a, "big_pumpkin", "bhvWmhPumpkin", LODGE_, "it bursts: Wiggler", acts="ACT_5", star=5, byte=1)
thing(a, "shell", "bhvWmhPumpkin", LODGE_, "its shell", acts="ACT_6", star=5, byte=2)
HOME = "ACT_1 | ACT_2 | ACT_3 | ACT_4"
d_ = math.radians(V.DOOR)
thing(a, "eyes", "bhvWmhEyes", (LODGE_[0] + (P.LODGE[2] * 1.02 + 4) * math.sin(d_), P.PATCH_Y + 112, LODGE_[2] + (P.LODGE[2] * 1.02 + 4) * math.cos(d_)), "somebody looks out of the door", V.DOOR, acts=HOME)
qx, qz = 104, -90  # the stovepipe, see big_pumpkin()
thing(a, None, "bhvWmhSmoke", (LODGE_[0] + qx * math.cos(d_) + qz * math.sin(d_), P.PATCH_Y + P.LODGE[2] * 1.95, LODGE_[2] - qx * math.sin(d_) + qz * math.cos(d_)), "smoke of the lodger's stove", acts=HOME)
for p_ in SMOKE:
    thing(a, None, "bhvWmhSmoke", p_, "smoke of a chimney")
thing(a, None, "bhvCcStarMarker", P.STARS[5][1], "the Wiggler's star appears here", star=5)

# -- coins in the sky: the balloon's way as in balloon_at() of objects.c, at the height of whoever stands in the basket
def balloon_at(s):
    ease = lambda t: smoothstep(0, 1, t)
    q = [(1 - s) ** 2, 2 * s * (1 - s), s * s]
    way = ((5250, 1520), (4600, -3300), (-8, -5484))
    return sum(k * w[0] for k, w in zip(q, way)), 1476 + (2350 - 1476) * ease(s * 1.6) + 640 * ease(s * 4.5) * ease((1 - s) * 3), sum(k * w[1] for k, w in zip(q, way))


# a wave: the lower ones are met by whoever just stands there, the upper ones take a tug at the burner (BOOST_HIGH in objects.c)
for s_, up_ in ((.13, 0), (.18, 0), (.23, 0), (.36, 1), (.40, 1), (.53, 0), (.57, 0), (.68, 1), (.72, 1), (.84, 0), (.89, 0)):
    x, y, z = balloon_at(s_)
    a.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", (x, y + 60 + 235 * up_, z), note="on the balloon's way" + (", high" if up_ else ""))
thing(a, "stage_gate", "bhvWmhStageGate", (P.BALLOON[0], P.BALLOON[1], P.BALLOON[2] + 206), "bar of the landing stage, down while the balloon is there")

# -- hay
thing(a, "hay_bale", "bhvWmhHayBale", (2560, G(2560, 4100), 4100), "bale to push and to ride", 90, byte=6)
thing(a, "hay_bale", "bhvWmhHayBale", (1480, G(1480, -5700), -5700), "bale to push and to ride", 0, byte=8)
thing(a, None, "bhvWmhBaleCart", (1600, G(1600, 5520) + 150, 5520), "bales come loose here and roll down the yard road", acts=LATER)
put(H.cart(0, 0, 0, load="hay"), 1480, G(1480, 5190), 5190, yaw=20, name="hay_cart", big=True)  # on the hill's side of the road

thing(a, None, "bhvWmhLookout", (0, 0, 0), "the camera's helper: thins out trees, holds shots on some roads")
thing(b, None, "bhvWmhLookout", (0, 0, 0), "the same inside the mill", byte=1)

# -- the wild orchard on the hill's side of the north road
for k, (x, z) in enumerate(ORCHARD):
    thing(a, "apple_tree", "bhvWmhAppleTree", (x, G(x, z), z), "apple tree: punch it, or stamp on the ground", byte=(1, 4, 2, 3, 1, 2)[k])

# -- lamps shine
for p_ in glows:
    thing(a, "glow", "bhvWmhGlow", p_, "light round a lamp")

# -- wind, leaves, crows
thing(a, None, "bhvWmhWind", (P.STONE[0], P.STONE[3], P.STONE[1]), "gusts on the Old Stone, to the east", 90, byte=10)
thing(a, None, "bhvWmhWind", (2900, 1080, -2220), "gusts across the hanging bridge", 0, byte=11)
thing(a, None, "bhvWmhLeafFall", (0, 1600, 0), "leaves in the air")
for x, y, z, n_ in ((-5267, P.PATCH_Y + 433, -776, 5), (CROW_MAN[0] + 183, P.MAZE_Y + 6 + 562, CROW_MAN[1] - 187, 0), (P.BARN[0], P.BARN_RIDGE + 4, 3840, 3), (-165, P.START_Y - 60 + 452, 4880, 0), (P.CANNON[0] - 700, G(P.CANNON[0] - 700, 4900), 4900, 2),
                    (P.STONE[0] + 560, G(P.STONE[0] + 560, -5500), -5500, 0)):
    thing(a, "crow_down", "bhvWmhCrow", (x, y, z), "crow", 180, byte=n_)

# -- what one hears
a.obj("MODEL_NONE", "bhvWaterfallSoundLoop", (P.FALLS_X, 500, -6400), note="waterfall")
for k, (x, z) in enumerate(((-2650, 1750), (1500, -6300), (3500, 5250), (-4750, 6300), (6300, -3500))):
    a.obj("MODEL_NONE", "bhvBirdsSoundLoop", (x, G(x, z) + 450, z), param=f"0x{k % 3:04X}0000", note="birds")

# -- the cannon south of the river, with its bob-omb. It can turn a quarter to each side of (parameter << 8) + 90 degrees: from the south-east
# by the barn, where it looks at first, to just past the windmill. The heart of the maze stays out of its reach
a.obj("MODEL_DL_CANNON_LID", "bhvCannonClosed", (P.CANNON[0], P.CANNON[2] - 2, P.CANNON[1]), 90, "0x00070000", acts=LATER, note="cannon")
a.obj("MODEL_BOBOMB_BUDDY", "bhvBobombBuddyOpensCannon", (P.CANNON[0] + 290, P.CANNON[2], P.CANNON[1] + 40), 20, acts=LATER, note="opens the cannon")
a.obj("MODEL_DL_CANNON_LID", "bhvCannonClosed", (P.CANNON[0], P.CANNON[2] - 2, P.CANNON[1]), 90, "0x00070000", acts="ACT_1", note="cannon, stays shut")

# -- inside the mill
for k, (name, pos, note) in enumerate((("gear_mid", (GEARS["mid"][0][0], GEARS["mid"][1], GEARS["mid"][0][2]), "gear"), ("gear_great", (0, GEARS["great"][1], 0), "great wheel on the axle"),
                                       ("gear_pinion", (GEARS["pinion"][0][0], GEARS["pinion"][1], GEARS["pinion"][0][2]), "pinion"), ("runner_stone", (0, 180, 0), "upper millstone"),
                                       ("brake_wheel", (0, 3790, 260), "brake wheel on the windshaft, turns with the sails"))):
    thing(b, name, "bhvWmhGear", pos, note, byte=k)
HOIST = [(pol(307, 1010), 2480), (pol(335, 950), 2640)]
for k, (p_, y) in enumerate(HOIST):
    thing(b, "hoist", "bhvWmhHoist", (p_[0], y, p_[2]), f"sack hoist {k}: from here 320 up and down", byte=k)
thing(b, "lift", "bhvWmhLift", (pol(240, 860)[0], 25, pol(240, 860)[2]), "the miller's lift, up to the third landing", 240, acts=LATER)
