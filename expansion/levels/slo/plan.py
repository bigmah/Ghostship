"""The plan of Starlight Orrery in numbers: where everything is. build.py builds from it, and
`python3 plan.py [map.png]` checks the jumps against the metrics and draws the top view.

Angles are clockwise seen from above: 0 is south (+z, the balcony, VI on the dial), 90 east (+x, III), 180 north (XII), 270 west (IX).
Everything turns round the axis x = z = 0."""
import math
import sys

TAU = math.tau


def P(deg, r, y=0.0):
    a = math.radians(deg)
    return (r * math.sin(a), y, r * math.cos(a))


# -- the middle --------------------------------------------------------------------------------------------------
DIAL_R0, DIAL_R1 = 2350, 3150          # promenade, y = 0, with the hours
GEAR_R0, GEAR_R1, GEAR_TEETH, GEAR_Y = 1150, 2170, 2320, 150   # the toothed ring (machine) stands on the inner floor
HUB_R, HUB_Y = 1500, 800
SUN_Y, SUN_R = 2100, 900
RAY_N, RAY_START, RAY_STEP, RAY_RISE = 12, 322, 32, 172        # stairs of sun rays
RAYS = [((RAY_START + i * RAY_STEP) % 360, HUB_Y + RAY_RISE * (i + 1)) for i in range(RAY_N)]
CROWN_Y, CROWN_R, CROWN_HOLE = 3010, 620, 190
MAST_Y = 3700                          # hub of the mobile, above the crown

# -- the great wheel ---------------------------------------------------------------------------------------------
WHEEL_Y, WHEEL_R0, WHEEL_R1, WHEEL_TEETH, WHEEL_N = -1100, 4450, 5650, 5950, 40   # a fall from the dial costs nothing (less than 1150)
DEATH_Y = -4300
RAMPS = [(75, 4800, 155, 3130), (285, 4800, 205, 3130)]        # from (angle, r) on the wheel up to (angle, r) on the dial

# -- planets: angle, distance of the axis, radius, height of the equator walk --------------------------------------
MOSS = dict(a=60, r=5300, R=1060, y=150)
RINGED = dict(a=120, r=5450, R=910, y=700, ring_y=520, tilt=7, ring_a=(1225, 1625), ring_b=(1815, 2275))
ICE = dict(a=180, r=5300, R=1060, y=300)
MOON = dict(a=240, r=5300, R=1260, y=1000)
DESERT = dict(a=300, r=5300, R=1060, y=450)
GEARS = dict(moss=1050, ringed=1500, ice=1050, moon=1150, desert=1050)  # planet gears under them, on the wheel: catch who falls
PLANETS = dict(moss=MOSS, ringed=RINGED, ice=ICE, moon=MOON, desert=DESERT)

# -- terraces and small places -----------------------------------------------------------------------------------
BALCONY = dict(c=(0, 800, 6200), R=1250)
CHART = dict(a=330, r=5300, R=950, y=350)
PADS = [P(330 + 72 * i, 660) for i in range(5)]               # star switches on the chart, relative to its middle
DOCK = dict(a=150, r=4700, R=360, y=1350)                      # comet
LOOKOUT = dict(a=30, r=4700, R=330, y=1350)                    # only the mobile gets here
ROCKS = {                                                       # stepping stones: (angle, r, y, radius)
    "moss-ringed": [(84.5, 5000, 300, 340)],
    "ringed-dock": [(134.5, 4900, 1290, 260)],
    "ice-moon": [(202, 5230, 530, 300), (215.8, 5230, 765, 300)],
    "moon-crescent": [(262.5, 5600, 1140, 230), (271.5, 5000, 1320, 210), (281, 5600, 1500, 210)],
}
CRESCENT = dict(a=290.5, r=5150, R=260, y=1680)
B612 = dict(c=(6250, 260, 4750), R=330)                        # the tiny planet with the rose
FAR = dict(c=(-6300, 2200, -6300), R=520)                      # where the comet passes
MOBILE = dict(r=3700, y=1550, R=330)                           # three small planets hanging from the mast


def centre(q):
    return q["c"] if "c" in q else P(q["a"], q["r"], q["y"])


STEPS_LOW = 1 / 0.6  # jumps on planets

# highest comfortable gaps (kb/06, 65 % of the maximum), flat .. +250
def comfortable(dy, move="single", low=False):
    table = {"single": [(-1000, 950), (-300, 730), (0, 630), (150, 570), (250, 530), (300, 500), (380, 440)],
             "double": [(-1000, 1090), (0, 760), (250, 670), (380, 610), (550, 500)],
             "long": [(-1000, 1770), (0, 1160), (150, 1010), (250, 900), (300, 810)]}[move]
    k = STEPS_LOW if low else 1.0
    dy = dy / k
    for (a, ga), (b, gb) in zip(table, table[1:]):
        if a <= dy <= b:
            return k * (ga + (gb - ga) * (dy - a) / (b - a))
    return k * table[0][1] if dy < table[0][0] else 0.0


def jumps():
    """(name, gap, height difference, low gravity, move)"""
    out = []

    def hop(name, a, b, low, move="single"):
        (ca, ra), (cb, rb) = a, b
        gap = math.hypot(ca[0] - cb[0], ca[2] - cb[2]) - ra - rb
        out.append((name, gap, cb[1] - ca[1], low, move))
        return b

    node = lambda q: (centre(q), q["R"])
    rock = lambda t: (P(t[0], t[1], t[2]), t[3])
    c = centre(RINGED)
    ring_b = ((c[0], RINGED["ring_y"], c[2]), RINGED["ring_b"][1])
    cur = node(MOSS)
    for t in ROCKS["moss-ringed"]:
        cur = hop("moss > ringed", cur, rock(t), True)
    hop("rock > outer ring", cur, ring_b, True)
    out.append(("dial > outer ring", RINGED["r"] - RINGED["ring_b"][1] * math.cos(math.radians(7)) - DIAL_R1, RINGED["ring_y"] - RINGED["ring_b"][1] * math.sin(math.radians(7)), True, "single"))
    out.append(("outer > inner ring", 250, 0, True, "single"))
    out.append(("inner ring > belt", 340, 180, True, "single"))
    top = ((c[0], 1220, c[2]), 250)
    cur = top
    for t in ROCKS["ringed-dock"]:
        cur = hop("ringed summit > rock", cur, rock(t), True)
    hop("rock > comet dock", cur, node(DOCK), True)
    cur = node(ICE)
    for t in ROCKS["ice-moon"]:
        cur = hop("ice > moon", cur, rock(t), True)
    hop("floe > moon", cur, node(MOON), True)
    cur = node(MOON)
    for t in ROCKS["moon-crescent"]:
        cur = hop("moon > crescent", cur, rock(t), True)
    hop("moonlet > crescent", cur, node(CRESCENT), True)
    hop("moss > B-612", node(MOSS), node(B612), True, "long")
    for i in range(RAY_N - 1):
        (a0, y0), (a1, y1) = RAYS[i], RAYS[i + 1]
        p, q = P(a0, 1150, y0), P(a1, 1150, y1)
        if i in (0, 5):
            out.append((f"sun ray {i + 1} > {i + 2}", math.hypot(p[0] - q[0], p[2] - q[2]) - 2 * 232, y1 - y0, False, "single"))
    out.append(("last ray > crown", 740 - CROWN_R, CROWN_Y - RAYS[-1][1], False, "single"))
    out.append(("hub > first ray", 0, RAY_RISE, False, "single"))
    return out


def draw(path):
    from PIL import Image, ImageDraw
    n = 1500
    k = n / 16384
    im = Image.new("RGB", (n, n), (14, 16, 44))
    d = ImageDraw.Draw(im)
    X = lambda p: (n / 2 + p[0] * k, n / 2 + p[2] * k)

    def circ(c, r, fill=None, outline=(240, 220, 160), w=2):
        x, y = X(c)
        d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=fill, outline=outline, width=w)

    def label(c, t, col=(255, 255, 255)):
        x, y = X(c)
        d.text((x, y), t, fill=col, anchor="mm", align="center")
    O = (0, 0, 0)
    for r, f in ((WHEEL_TEETH, (70, 50, 40)), (WHEEL_R1, (100, 72, 48)), (WHEEL_R0, (14, 16, 44))):
        circ(O, r, f)
    circ(BALCONY["c"], 850, (100, 72, 48))
    for name, q in PLANETS.items():
        circ(centre(q), GEARS[name] + 110, (120, 88, 56), (200, 160, 90))
    for a in range(0, 360, 60):
        d.line((*X(P(a, 700)), *X(P(a, WHEEL_R0))), fill=(100, 72, 48), width=int(260 * k))
    for a0, r0, a1, r1 in RAMPS:
        pts = [X(P(a0 + (a1 - a0) * i / 20, r0 + (r1 - r0) * i / 20)) for i in range(21)]
        d.line(pts, fill=(180, 130, 70), width=int(460 * k))
    circ(O, DIAL_R1, (40, 60, 130)); circ(O, DIAL_R0, (70, 48, 34)); circ(O, GEAR_TEETH, (170, 120, 50)); circ(O, GEAR_R0, (70, 48, 34))
    for a, r0, r1 in ((60, DIAL_R1, 4260), (120, HUB_R, 4560), (180, DIAL_R1, 4260), (240, HUB_R, 4060), (300, DIAL_R1, 4260), (330, DIAL_R1, 4370)):
        d.line((*X(P(a, r0)), *X(P(a, r1))), fill=(220, 170, 80), width=int(360 * k))
    d.line((*X((0, 0, 3130)), *X((0, 0, 4980))), fill=(170, 40, 60), width=int(640 * k))
    b, c = BALCONY["c"], centre(CHART)
    d.line((*X(b), *X(c)), fill=(220, 210, 180), width=int(360 * k))
    circ(O, HUB_R, (60, 80, 150)); circ(O, SUN_R, (255, 200, 60))
    for a, y in RAYS:
        circ(P(a, 1150), 170, (255, 230, 120)); label(P(a, 1150), str(y), (90, 40, 0))
    cols = dict(moss=(60, 150, 70), ringed=(230, 180, 120), ice=(170, 215, 250), moon=(160, 160, 175), desert=(215, 110, 60))
    r = centre(RINGED)
    for lo, hi in (RINGED["ring_b"], RINGED["ring_a"]):
        circ(r, hi, (190, 150, 110)); circ(r, lo, (14, 16, 44))
    for name, q in PLANETS.items():
        circ(centre(q), q["R"], cols[name]); label(centre(q), f"{name}\n{q['y']}", (0, 0, 0))
    circ(b, BALCONY["R"], (225, 215, 190)); label(b, "balcony\n800", (0, 0, 0))
    circ(c, CHART["R"], (50, 80, 170)); label(c, "star chart\n350")
    for name, q in (("dock", DOCK), ("lookout", LOOKOUT), ("crescent", CRESCENT), ("B-612", B612), ("far", FAR)):
        circ(centre(q), q["R"], (120, 90, 150)); label(centre(q), f"{name}\n{centre(q)[1]:.0f}")
    for ts in ROCKS.values():
        for a, rr, y, R in ts:
            circ(P(a, rr), R, (130, 110, 140)); label(P(a, rr), str(y))
    circ(O, MOBILE["r"], None, (120, 200, 255), 1)
    d.rectangle((0, 0, n - 1, n - 1), outline=(255, 80, 80), width=2)
    im.save(path)


if __name__ == "__main__":
    for name, gap, dy, low, move in jumps():
        limit = comfortable(dy, move, low)
        print(f"{'ok  ' if gap <= limit else 'HARD'} {name:22s} gap {gap:5.0f}  height {dy:+5.0f}  {move}{' low gravity' if low else ''}: comfortable {limit:.0f}")
    if len(sys.argv) > 1:
        draw(sys.argv[1])
