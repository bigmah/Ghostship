"""Writes the walks of Windmill Hollow as harness scripts: python3 expansion/levels/wmh/tests/make.py, then
tools/harness/run.py expansion/levels/wmh/tests/roads.txt

Every leg starts with a teleport to its first point, so that one failure doesn't spoil the rest; everything after that is
real input. leg() starts, go() runs to points, pol() runs along a circle, jump() jumps, y() expects a height."""
import math
import pathlib
import re

HERE = pathlib.Path(__file__).parent


class W:
    def __init__(s, *head): s.l=list(head); s.at=None
    def __call__(s,*x): s.l+=x; return s
    def leg(s,name,x,y,z,yaw=0): s.l+=[f"echo == {name}","stop",f"tp {x:.0f} {y:.0f} {z:.0f} {yaw}","wait 12"]; return s
    def go(s,x,z,r=70,t=150): s.l.append(f"goto {x:.0f} {z:.0f} {r} {t}"); s.at=(x,z); return s
    def pol(s,cx,cz,R,*deg,**k):
        for d in deg: s.go(cx+R*math.sin(math.radians(d)), cz+R*math.cos(math.radians(d)),**k)
        return s
    def jump(s,x,z,hold=12,run=0,settle=8,n=1,stop=True):
        s.l.append(f"aim {x:.0f} {z:.0f}")
        if run: s.l.append(f"wait {run}")
        for _ in range(n): s.l+= [f"press A {hold}","wait 4","until grounded == 1 90"]
        if stop: s.l+=["stop",f"wait {settle}"]
        s.at=(x,z); return s
    def y(s,h): s.l.append(f"expect y > {h}"); return s
    def shot(s,n): s.l.append(f"shot {n}.png"); return s
    def write(s,p): (HERE / p).write_text("\n".join(s.l)+"\n")


W1 = ("boot wmh 1", "fast on", "wait 20")
M = (0, -1300)                                                          # axis of the windmill and of the hill
P = lambda d, r: (r * math.sin(math.radians(d)), r * math.cos(math.radians(d)))
at = lambda y, d, r: (lambda q: (q[0], y, q[1]))(P(d, r))               # for the inside of the windmill
C = lambda c, r: (-6600 + 580 * (c + .5), -6500 + 580 * (r + .5))       # cell of the maze

# == every road and the four ramps
w = W(*W1)
w.leg("start-foot",480,930,5560,180).go(470,5200).go(340,4900).go(480,4500).go(690,4100).go(700,3500).go(700,2600).go(700,2050).go(520,1800)
w.leg("ramp0",520,250,1700,180).pol(*M,2690,4,-3,-10,-17,-24).y(550)
w.leg("ramp1",*(-895,570,1160)).pol(*M,2700,-30,-45,-60,-72).pol(*M,2570,-80,-90,-100,-111,-120).y(890)
w.leg("ramp2",*(-1820,910,-2350)).pol(*M,2090,-130,-145,-160,-172).pol(*M,2040,-180,-190,-200,-212,-222,-232).y(1230)
w.leg("ramp3",*(1240,1250,-2270)).pol(*M,1600,-240,-255,-270,-280).pol(*M,1530,-287,-300,-315,-330,-345,-356).pol(*M,1100,-5).y(1550)
w.leg("west",520,250,1800,270).go(-300,1960).go(-1500,1700).go(-2700,850).go(-3250,50).go(-3600,330).go(-4400,330).go(-5150,330).y(200)
w.leg("patch south",-5150,220,900).go(-5300,1500).go(-5300,2100).go(-5500,2700).go(-5650,3250).go(-5650,3975).go(-5650,4650).go(-5200,5150).go(-4000,5300).go(-2300,5250).go(-800,5480).go(400,5700).y(850)
w.leg("maze",-3330,230,-150,180).go(-3420,-1300).go(-3370,-2250).go(-3410,-2850).y(180)
w.leg("north",-3370,215,-2250).go(-3010,-2640).go(-2750,-3080).go(-2480,-3600).go(-2130,-4280).go(-1400,-4960).go(-200,-5080).go(1200,-4950).go(2500,-4250).go(3250,-3200).go(3380,-1900).go(3300,-800).go(3300,-120).go(4200,-120).go(5000,-120).y(200)
w.leg("yard",5000,240,-120).go(5480,60).go(5560,900).go(5300,1620).go(4500,1940).go(3800,2350).go(3560,2950).go(3640,3700).go(3450,4400).go(2700,5000).go(1600,5520).go(620,5700).y(900)
w.leg("east",620,255,1880).go(1500,1560).go(2500,700).go(3050,80).go(3400,-120).y(200)
w.write("roads.txt")

# == the same roads walked the other way: the camera looks from somewhere else, and stairs of terraces are jumps down
legs, back = [], W(*W1)
for l_ in w.l:
    f_ = l_.split()
    if l_.startswith("echo"): legs.append((l_[8:], []))
    elif f_[0] == "tp": legs[-1][1].append((float(f_[1]), float(f_[3])))
    elif f_[0] == "goto": legs[-1][1].append((float(f_[1]), float(f_[2])))
HIGH = {"start-foot": 260, "ramp0": 570, "ramp1": 910, "ramp2": 1250, "ramp3": 1570, "patch south": 900, "maze": 210, "yard": 930}
for name_, q_ in legs:
    q_ = q_[::-1]
    back.leg(name_ + ", back", q_[0][0], HIGH.get(name_, 260) + 40, q_[0][1])("wait 10")
    for x_, z_ in q_[1:]: back.go(x_, z_, r=90)
    back("stop")
    if name_ == "start-foot": back.y(880)
    elif name_ == "yard": back.y(180)
back.write("roads_back.txt")

# == what lies above the roads
w = W(*W1)
w.leg("loft",4950,1160,-900,180).go(4950,-1700).go(4910,-2050).go(4905,-2500).go(4300,-2560).y(1190).go(3700,-2437).go(2900,-2214).go(2100,-1988).go(1650,-1880).y(1230)
w.leg("flume",4600,1210,-2500,180).go(4600,-2900,r=50).go(4630,-3500,r=50).go(4600,-4500,r=60).go(4400,-5350,r=60).go(4270,-6050,r=60).go(4270,-6500).y(1280).go(4600,-6860).go(5330,-6860).go(6000,-6860).go(6420,-6880).y(1280)
w.leg("barn",3480,240,3600,90).jump(3970,3600,run=5,settle=20).y(420).jump(3970,3280,settle=45).y(625).jump(4250,3300,run=3,settle=30).y(630).jump(4470,3220,run=4,settle=30).y(930).go(4480,3150,r=60)("stop").jump(4900,3150,settle=30).y(1150).go(5250,3000,r=25).y(1455).go(5250,2300).go(5250,1900).y(1470)
w.leg("silo",6660,320,2850,180)("aim 6681 2470","wait 6","press A 12","wait 13","stop","stick 0 80","wait 165","stick -80 0","wait 10","stop","wait 2","press A 10","wait 8","aim 6300 2250","until grounded == 1 60","stop","expect y > 1900","wait 1")
w.leg("bridge roof",1290,300,1710,0)("aim 1290 2060","wait 5","press A 12","wait 13","stop","stick 0 80","wait 80","stop","wait 5","stick -80 0","wait 15","stop","wait 2","press A 10","wait 3","aim 800 2350","wait 50","stop","wait 20").y(680).go(700,2900).y(900)
w.leg("dock",-3000,300,5000,180).go(-3000,4700).go(-3000,4250).y(50)
w.write("high_places.txt")

# == the maze's back door; the hollow log
w = W(*W1)
w.leg("maze exit",*(lambda q:(q[0],200,q[1]))(C(3,0))).go(*C(4,0)).go(*C(5,0)).go(-2700,-6200).go(-1500,-5700).y(200)
w.leg("log",-5160,280,5410,-38).go(-5330,5630).go(-5560,5930,r=40)("expect lives == 5").go(-5790,6230).y(200)
w.write("maze.txt")

# == coins
w = W(*W1)
w("echo == reds: shelf, race, under both bridges, pond, stepping stone, rock in the pool, ridge of the covered bridge")
w.leg("shelf",4600,1300,-6850,90).go(5000,-6850).go(5330,-6850,r=60).go(5700,-6850)("wait 5","expect coins >= 2")
w.leg("race",4580,-60,-300,180)("aim 4580 -700","press A 2","wait 14","stick 0 60")
for k in range(4): w("press A 2","wait 14")
w("stop","expect coins >= 4")
w.leg("under covered bridge",1300,20,3150,-90)("wait 20","aim 700 3150")
for k in range(4): w("press A 3","wait 14")
w("until coins >= 6 60","stop")
w.leg("under west bridge",-5100,20,4281,-90)("wait 20","aim -5650 4281")
for k in range(3): w("press A 3","wait 14")
w("until coins >= 8 90","stop")
w.leg("pond",-3900,20,4000,-30)("wait 20","aim -4020 4180","press A 2","wait 10","stick 0 70","press A 2","wait 14","press A 2","wait 14","stop","expect coins >= 10")
w.leg("stones",2000,20,1900,30).jump(2330,2360,run=3,settle=10)("aim 2330 2360","wait 6","stop","expect coins >= 12")
w.leg("rock, from the shore under the flume",3950,300,-5150,140).go(4290,-5430,r=50).go(4420,-5570,r=40)("aim 4810 -5830","press A 4","wait 14","until grounded == 1 60","stop","wait 5").y(100).go(4810,-5830,r=60)("stop","wait 3","expect coins >= 14")
w.leg("ridge",700,1000,2600,0).go(700,2950)("stop","wait 5","expect coins >= 16")
w.leg("star 4 on the island",-3000,20,4200,-20)("expect redcoins == 8","wait 60","aim -3250 3700","press A 2","wait 14","press A 2","wait 14","expect coursestars == 0","press A 2","wait 14","press A 2","wait 14","until coursestars == 1 90")
w.write("star4_red_coins.txt")
w = W(*W1)
w.leg("blue",2480,330,3420,180)("press A 4","wait 12","press Z 5","wait 40")
w("echo == six blue coins, five each").go(2480,3130,r=50).go(2230,3720,r=60).go(2720,3640,r=50).go(2900,3950,r=60).go(2760,4350,r=60).go(3000,4200,r=90).go(3340,3800,r=90).go(3300,3400,r=90).go(3130,3300,r=50)("until coins >= 30 30","stop")
w.write("blue_coins.txt")

# == warps: entrance, door on the plateau and back, mushroom rings
w = W("boot wmh 1", "wait 20", "expect y > 900", "expect z > 5400", "expect grounded == 1")
w.leg("mill door",0,1570,-300).go(0,-450)("aim 0 -700","until area == 2 150","stop","wait 30","aim 0 1500","until area == 1 200","stop","wait 30").y(1550)
w.leg("teleport",-5500,450,6250,90).go(-5200,6300,r=30)("stop","wait 90","expect z < -6000")
w.leg("teleport back",2450,400,-5900,0).go(2450,-6250,r=30)("stop","wait 90","expect z > 6000")
w.write("warps.txt")

# == signs of the valley: each one opens and closes again (264 = 0x1308 & 0x1FF is ACT_READING_SIGN)
w = W("boot wmh 1", "wait 10")
source = (HERE.parents[3] / "levels/wmh/wmh_assets.inc.c").read_text()
texts = (HERE.parents[3] / "src/port/text/wmh.inc.h").read_text()
for m in re.finditer(r"\(MODEL_WOODEN_SIGNPOST, (-?\d+), (-?\d+), (-?\d+), \d+, (-?\d+), \d+, DIALOG_(\d+)", source):
    x, y, z, yaw, d = map(int, m.groups())
    if d == 201:  # inside the windmill
        continue
    a = math.radians(yaw)
    r_ = 95 if d == 203 else 130  # the gallery is narrow
    w.leg(f"dialog {d}", x + r_ * math.sin(a), y + 60, z + r_ * math.cos(a), (yaw + 180) % 360)("wait 12", "press B 2", "until action == 264 30", "expect action == 264", "wait 30")
    lines = texts.split(f"DIALOG_{d}")[1].split("DIALOG_")[0].count("\\n") + 1
    for k in range(math.ceil(lines / 4)):  # A turns the pages; one more would open the sign again
        w("press A 2", "wait 24")
    w("until action != 264 10", "expect action != 264")
w.write("signs.txt")

# == star 1: up through the works, out at the top, round to the west side of the gallery. No teleport after the door.
P0 = lambda deg, r: P(deg, r)
def climb(w):
    """From the floor of the mill (area 2, at the door) to the gallery inside, y 2960."""
    w("echo == stairs").go(330,1150).pol(0,0,1190,31,45,60,75,90,105,120,135).pol(0,0,1120,150,180,205).y(890)
    w.pol(0,0,1190,215,228,240).go(*P(249,1190),r=40)("stop","wait 5").y(1190)
    w("echo == over the wheels").jump(*P(285,940),settle=22).y(1380).go(-640,170,r=45).jump(-330,90,settle=6).y(1560)
    w.pol(0,0,430,320,350,20,40,r=90).y(1560).jump(*P(58,820),hold=8,settle=45).go(*P(64,890),r=60).y(1740).jump(*P(90,1130),run=3,settle=20).y(1880)
    w.pol(0,0,1130,100,120,150,175).pol(0,0,1190,190,205,220,235,250,268).y(2470)
    w("echo == hoists").go(*P(279,1040),r=50)("stop","until WmhHoist:0:y > 2700 400","until WmhHoist:0:y < 2500 400")
    w.jump(*P(307,1010),run=5,hold=6,settle=8).y(2440)("until y > 2790 300").jump(*P(333,955),hold=6,settle=8).y(2600)("goto -480 830 40 90 .4","stop","until y > 2945 300")
    w.jump(*P(6,1060),run=6,hold=12,settle=6).y(2950)
    return w


DOOR = ("tp 0 1570 -300 180", "wait 10", "aim 0 -700", "until area == 2 150", "stop", "wait 40")
w = climb(W("boot wmh 1", "fast on", *DOOR))
w.pol(0,0,1100,25,45,70,90,r=50)("aim 1500 0","until area == 1 200","stop","wait 40").y(2730)
w("echo == round the gallery to the star").pol(*M,690,105,130,150,180,205,230,250,r=60)("expect coursestars == 0").jump(-690,-1300,settle=1)("until coursestars == 1 90")
w.write("star1_gallery.txt")

# == star 2: the ride on the sails, all four bells, up to the weathercock. Boards 0-3 are arms 3, 2, 1, 0; their y is that of the pin,
# 240 above the board
w = W("boot wmh 2", "wait 20", "tp 430 2750 -760 0", "wait 5")
w("echo == gallery to the near board", "until WmhSailBoard:2:y < 2720 1000", "until WmhSailBoard:2:y > 2900 300").jump(445,-200,run=5,settle=5).y(2700)
w("echo == down to the far board", "until WmhSailBoard:3:y > 2700 500").go(150,-200,r=40,t=30)("until WmhSailBoard:3:y > 2900 500").jump(1000,-200,run=7,hold=20,settle=5).y(2900)
w("echo == over the top, down to the next near one", "until WmhSailBoard:3:y > 4262 500", "expect y > 3980", "aim 540 -200 .7", "until grounded == 0 60", "aim 420 -200", "until grounded == 1 90", "stop", "wait 5").y(2900)
w("echo == down to the last one", "until WmhSailBoard:1:y > 2900 900").jump(1000,-200,run=7,hold=20,settle=20).y(2900)
w("wait 120", "expect bhvStar:count >= 1")
w("echo == up again and over to the nest", "until WmhSailBoard:1:y > 4262 500").jump(0,-1300,run=6,hold=20,settle=5).y(3500).go(0,-1200,r=40,t=60)
w("expect coursestars == 0").jump(0,-1300,run=0,hold=16,settle=1)("until coursestars == 1 60")
w.write("star2_sails.txt")

# == star 3: through the maze to the switch, then to the gate before it closes
A_ = ((5,5),(5,4),(5,3),(4,3),(4,2),(4,1),(3,1),(3,0),(2,0),(2,1),(1,1),(1,0),(0,0),(0,1),(0,2),(1,2))   # entrance to the gate
B_ = ((1,3),(0,3),(0,4),(1,4),(2,4),(2,5),(1,5))                                                         # gate to the switch
w = W("boot wmh 3", "fast on", "wait 20")
w.leg("into the maze",-3410,200,-2750,180)
for c in A_ + B_: w.go(*C(*c),r=70)
w("echo == the switch", "expect WmhMazeGate:0:action == 0").go(*C(0,5),r=60)("stop", "until WmhMazeGate:0:action == 2 120")
for c in B_[::-1] + ((1,2),): w.go(*C(*c),r=70)
w("expect WmhMazeGate:0:action == 2").go(*C(2,2),r=70)("until WmhMazeGate:0:action == 4 20")
w.go(-4860,-4700,r=60)("expect coursestars == 0").jump(-4860,-4760,settle=1)("until coursestars == 1 60")
w.write("star3_maze.txt")

# the gate shuts again for whoever is too slow
w = W("boot wmh 3", "fast on", "wait 20").leg("too slow",*(lambda q:(q[0],200,q[1]))(C(1,5)),-90).go(*C(0,5),r=60)
w("stop", "until WmhMazeGate:0:action == 2 120").go(*C(1,5),r=60)("stop", "expect WmhMazeGate:0:action == 2", "until WmhMazeGate:0:action == 0 700", "wait 30", "expect WmhMazeGate:0:action == 0").go(*C(0,5),r=60)("stop", "until WmhMazeGate:0:action == 2 120", "wait 5", "expect WmhMazeGate:0:action == 2")
w.write("maze_gate.txt")

# == star 5: the pumpkin bursts, three jumps on the Wiggler's head
w = W("boot wmh 5", "fast on", "wait 20", "tp -3500 230 330 270", "wait 10", "expect WmhPumpkin:0:action == 0", "aim -5150 330", "until WmhPumpkin:0:action == 1 60")
w("stop", "until WmhPumpkin:0:action == 3 250", "wait 60", "press A 2", "wait 40", "press A 2", "wait 40", "press A 2", "until WmhPumpkin:0:action == 4 90", "wait 70")
PAGES = [q for _ in range(5) for q in ("press A 2", "wait 26")]
# the first time he runs after it, then it comes by itself: he gets out of its way and jumps when it is near enough
for k, (d, way) in enumerate(((820, ()), (540, ((-4500, 700), (-4500, 100))), (640, ((-5800, 700),)))):
    w(f"echo == hit {k + 1}", *(["aimobj WigglerHead"] if k == 0 else [f"goto {x} {z} 90 150" for x, z in way] + ["stop"]), f"until WigglerHead:0:dist < {d} 600", "press A 9", "until vy < 0 40",
      "until WigglerHead:0:action == 3 60", "aim -5150 330")
    w("until action == 262 200", "stop", "wait 30", *(PAGES if k == 2 else ["press A 2", "wait 26"] * (1 - k) + ["press A 2", "until action != 262 60"]), "aim -4500 700", "wait 25", "until grounded == 1 60", "stop")
w("echo == the star", "until bhvStar:count >= 4 400", "until WigglerHead:count == 0 400", "wait 10", "aim -5150 330", "until near -5150 210 330 260 400", "stop", "expect WmhPumpkin:0:action == 5", "expect WigglerHead:count == 0", "expect coursestars == 0").jump(-5150,330,run=2,hold=14,settle=1)("until coursestars == 1 90")
w.write("star5_wiggler.txt")

# == star 6: by balloon to the Old Stone
w = W("boot wmh 6", "wait 20", "tp 5250 1480 2000 180", "wait 20", "expect WmhBalloon:0:action == 0").go(5250,1540,r=40)
w("stop", "echo == the flight", "until WmhBalloon:0:action == 2 120", "until WmhBalloon:0:action == 3 900", "wait 30", "expect y > 2300", "expect coins >= 6", "expect coursestars == 0").go(-330,-5870,r=60).jump(-380,-5980,run=0,settle=1)("until coursestars == 1 90")
w.write("star6_balloon.txt")

# == machines ==
SWIM = lambda n: [q for _ in range(n) for q in ("press A 2", "wait 14")]
w = W("boot wmh 1", "fast on", "wait 20", "tp 4575 -78 -1050 180", "wait 5", "echo == the river carries him to where the boards come up, and one lifts him out", "until z > -820 300", "until grounded == 1 500", "until y > 1130 500", "aim 5200 -900", "wait 14", "stop", "wait 40")
w.y(1140).go(4950,-1700).y(1140)
w.write("wheel.txt")

w = W("boot wmh 2", "fast on", "wait 20", "tp 0 1570 -300 180", "wait 10", "aim 0 -700", "until area == 2 150", "stop", "wait 40", "echo == the miller's lift", "expect WmhLift:count == 1")
w.leg("lift",-300,20,-900,-90).go(-745,-430,r=40)("stop", "until y > 2470 400", "wait 10").y(2470).go(*P(251,1190),r=60)("stop", "wait 5").y(2470)
w.write("lift.txt")

w = W("boot wmh 2", "fast on", "wait 20", "tp 5250 1480 2000 180", "wait 20").go(5250,1540,r=40)("stop", "until WmhBalloon:0:action == 3 900", "wait 30").y(2300)
w("echo == out, and in again").go(-250,-5800,r=60)("stop", "wait 40").go(-8,-5484,r=40)("stop", "until WmhBalloon:0:action == 4 120", "until WmhBalloon:0:action == 0 900", "expect x > 5000", "expect y > 1400", "wait 20")
w.go(5250,1900,r=60)("stop", "wait 5").y(1440)
w("echo == he stays on the barn: it waits", "wait 60", "expect WmhBalloon:0:action == 0")
w.write("balloon_back.txt")

# the bar of the landing stage; a stamp on the floor of the basket lifts it to the upper row of coins
w = W("boot wmh 2", "fast on", "wait 20", "tp 5250 1480 2000 180", "wait 20", "expect WmhStageGate:0:y < 1310").go(5250,1540,r=40)("stop", "until WmhBalloon:0:action == 2 120")
WAY = lambda s: (1 - s) ** 2 * 1520 + 2 * s * (1 - s) * -3300 + s * s * -5484  # z of the balloon, as in balloon_at()
for t, how in ((.30, ("press B 2",)), (.62, ("press A 2", "wait 5", "press Z 2"))):
    w(f"until WmhBalloon:0:z < {WAY(t):.0f} 900", *how, "wait 45", "expect y > 2100")
    if t < .5: w("shot balloon_high.png")
w("until WmhBalloon:0:action == 3 900", "echo == the upper row counts too", "state", "expect coins >= 11", "echo == without the balloon nobody falls off the stage")
w.leg("bar",5250,1480,2000,180)("expect WmhStageGate:0:y > 1470", "aim 5250 1500", "wait 60", "stop", "expect y > 1470", "expect z > 1720", "shot stage_bar.png", "echo == back to the barn: it opens")
w("until WmhBalloon:0:action == 0 900", "wait 30", "expect WmhStageGate:0:y < 1310").go(5250,1540,r=40)("stop", "expect z < 1600").y(1450)
w.write("balloon_play.txt")

# the orchard: a punch, a stamp on the ground, a goomba, an apple that heals
w = W("boot wmh 1", "fast on", "wait 20")
from_plan = [(-860, -4520), (-150, -4470), (560, -4440), (-1230, -4260), (260, -4760), (1010, -4640)]
(x1_, z1_), (x2_, z2_), (x3_, z3_) = from_plan[0], from_plan[1], from_plan[2]
w.leg("a punch",x1_,300,z1_+260,180)("aim %d %d" % (x1_, z1_), "wait 7", "stop", "wait 4", "press B 2", "until WmhApple:count >= 2 40", "until coins >= 1 60", "expect WmhAppleTree:count == 6", "shot orchard.png")
w.leg("a stamp, and somebody was asleep up there",x2_+240,300,z2_+120,0)("press A 12", "wait 8", "press Z 3", "until WmhApple:count >= 3 60", "expect bhvGoomba:count >= 1")
w.write("orchard.txt")

# Chuckya under the Old Stone can't throw anybody out of the world, however he is lured to the cliff
w = W("boot wmh 3", "fast on", "wait 20", "god on")
for k, (x, z) in enumerate(((700, -6640), (1500, -6620), (300, -6640), (900, -4560), (1700, -5600), (1100, -6640))):
    w(f"echo == lured to {x} {z}", f"tp {x} 420 {z} 0", "until grounded == 1 30", "until grounded == 0 500", "until grounded == 1 200", "wait 40", "state", "expect y > 150", "expect floory > -500")
w.write("chuckya.txt")

w = W("boot wmh 2", "fast on", "wait 20").leg("push a bale",2300,300,4100,90)("aim 3000 4100", "wait 60", "stop", "expect WmhHayBale:1:x > 2700", "expect hp == 8", "echo == ride it back", "tpobj WmhHayBale 1 0 260 0", "until grounded == 1 60", "wait 5")
w("dir -90 .4", "wait 12", "stop", "wait 80", "expect y > 500", "expect WmhHayBale:1:x < 2690")
w("echo == bales on the yard road", "tp 2700 700 5000 -60", "until WmhRollingBale:count > 0 200", "until hp < 8 200", "wait 90", "tp 3560 300 3400 0", "until WmhRollingBale:count > 0 200", "wait 1")
w.write("hay.txt")

w = W("boot wmh 1", "fast on", "wait 20", "echo == gusts on the Old Stone", "tp -480 2450 -5780 0", "until grounded == 1 60", "wait 5", "expect x < -475", "until x > -400 250", "wait 20").y(2300)
w("echo == gusts across the hanging bridge", "tp 2900 1200 -2214 90", "until grounded == 1 60", "aim 2900 -2214 .3", "wait 230", "stop", "echo == he can stand against them", "expect y > 1000", "echo == whoever does nothing is blown off", "until y < 900 400")
w.write("wind.txt")

w = W("boot wmh 1", "fast on", "wait 20", "echo == the crow on the scarecrow drops its coins", "tp -5300 230 -100 0").go(-5230,-420)("stop", "until WmhCrow:5:action == 1 60", "wait 3", "expect bhvMovingYellowCoin:count == 5", "wait 30", "shot crow.png", "until WmhCrow:5:action == 2 300")
w.write("crow.txt")

w = W("boot wmh 2", "fast on", "wait 20", "echo == the bob-omb opens the cannon", "tp -1410 800 5030 180", "until grounded == 1 60", "wait 30").go(-1410,4850,r=40,t=60)("stop", "aimobj BobombBuddy 0 .3", "wait 6", "stop", "press B 2", "wait 40", "press A 2", "wait 40", "press A 2", "wait 200", "press A 2", "wait 40", "press A 2", "wait 60", "expect bhvCannonBarrel:count == 1")
w.go(-1500,4990,r=50).go(-1700,4980,r=50)("stop", "wait 10", "dir 180 .35", "until y < 300 90", "stop", "until action == 369 200", "wait 130", "shot cannon_aim.png", "stick 0 -60", "wait 1", "stop", "press A 2", "wait 20", "until grounded == 1 300", "wait 20", "state", "shot cannon_landed.png", "expect x > 5500")
w.write("cannon.txt")

# as far to the right as it turns, at six heights: never into the heart of the maze (its east side is x -4280), and the plateau is in reach
w = W("boot wmh 3", "fast on", "wait 20", "tp -1410 800 5030 180", "until grounded == 1 60", "wait 30").go(-1410,4850,r=40,t=60)("stop", "aimobj BobombBuddy 0 .3", "wait 6", "stop", "press B 2", "wait 40", "press A 2", "wait 40", "press A 2", "wait 200", "press A 2", "wait 40", "press A 2", "wait 60")
for k, up in enumerate((0, 6, 11, 16, 21, -8)):
    w(f"echo == shot {k + 1}", "god on", "tp -1500 460 4990 180", "wait 10").go(-1700,4980,r=50)("stop", "wait 10", "dir 180 .35", "until y < 300 90", "stop", "until action == 369 200", "wait 130", "stick -80 0", "wait 45", "stop")
    if up: w(f"stick 0 {-60 if up < 0 else 60}", f"wait {abs(up)}", "stop")
    w("wait 2", "press A 2", "wait 25", "expect vy != 0", "until grounded == 1 500", "wait 5", "state", "expect x > -4200")
w.write("cannon_maze.txt")

# == a hundred coins: roads, reds, blues and high places in one go, then the star
def body(f, until=None):
    t = (HERE / f).read_text().split("\n")[3:-1]
    return t[:t.index(until)] if until else t


w = W(*W1)(*body("roads.txt"), *body("star4_red_coins.txt", "echo == star 4 on the island"), *body("blue_coins.txt"), *body("high_places.txt"), "expect coins >= 100", "echo == the hundredth", "stop", "expect coursestars == 0")
w("tpobj SpawnedStarNoLevelExit 0 160 -250 0", "until grounded == 1 60", "aimobj SpawnedStarNoLevelExit", "wait 3", "press A 14", "until coursestars == 1 60")
w.write("star7_100_coins.txt")

# == inside: in by the gallery's door, over the beam to the hidden 1-up, out again; the sign on the ground floor
w = W("boot wmh 1", "fast on", "wait 20", "tp 690 2760 -1300 -90", "wait 10", "aim 300 -1300", "until area == 2 200", "stop", "wait 60").y(2950)
slow = lambda *pr: [f"goto {x:.0f} {z:.0f} 22 200 .5" for x, z in (P(*q) for q in pr)]
w.go(*P(70,1080),r=50)(*slow((45,1080), (45,900), (45,700), (45,500), (45,250), (45,170), (90,170), (135,170), (180,170), (225,190), (225,400), (225,700), (225,950))).y(2900)("aim {:.0f} {:.0f} .5".format(*P(225,1200)), "until lives == 5 90", "stop").y(2900)
w(*slow((225,900), (225,600), (225,300), (225,170), (270,170), (315,170), (0,170), (45,190), (45,400), (45,600))).jump(*P(45,1000),run=2).y(2950).go(*P(70,1080),r=50).go(*P(90,1080),r=40)("aim 1500 0", "until area == 1 200", "stop", "wait 30").y(2730)
w("echo == the lift's sign", "tp 0 1570 -300 180", "wait 10", "aim 0 -700", "until area == 2 150", "stop", "wait 40")
(sx, sz), sa = P(338,1150), math.radians(150)
w.leg("dialog 201",sx+130*math.sin(sa),60,sz+130*math.cos(sa),330)("wait 12","press B 2","until action == 264 30","wait 30","press A 2","wait 24","press A 2","wait 24","press A 2","wait 24","until action != 264 30")
w.write("inside.txt")

# == one pass per act: from where Mario lands to the star, with stick and buttons only, without a single teleport
def rest(name):
    """A star's test from behind its teleport on."""
    l = (HERE / f"{name}.txt").read_text().split("\n")
    i = max(k for k, x in enumerate(l) if x.startswith("tp "))
    return [x for x in l[i + 1:] if x]


def start(act): return W(f"boot wmh {act}", "fast on", "wait 20", "expect y > 900", "expect coursestars == 0")
def foot(w): return w("echo == down the road, over the bridge").go(470,5200).go(340,4900).go(480,4500).go(690,4100).go(700,3500).go(700,2600).go(700,2050).go(520,1800)
def hill(w):
    foot(w)("echo == up the hill").go(560,1620,r=50).pol(*M,2690,10,4,-3,-10,-17,-24).y(550).pol(*M,2700,-30,-45,-60,-72).pol(*M,2570,-80,-90,-100,-111,-120).y(890)
    w.pol(*M,2090,-130,-145,-160,-172).pol(*M,2040,-180,-190,-200,-212,-222,-232).y(1230)
    return w.pol(*M,1600,-240,-255,-270,-280).pol(*M,1530,-287,-300,-315,-330,-345,-356).pol(*M,1100,-5).go(0,-280,r=40).y(1550)
def mill(w): return climb(hill(w)("echo == into the mill", "stop", *DOOR[2:])).pol(0,0,1100,25,45,70,90,r=50)("aim 1500 0","until area == 1 200","stop","wait 40").y(2730)


w = mill(start(1))
w("echo == round the gallery to the star").pol(*M,690,105,130,150,180,205,230,250,r=60)("expect coursestars == 0").jump(-690,-1300,settle=1)("until coursestars == 1 90")
w.write("pass1.txt")
w = mill(start(2)).pol(*M,600,75,58,45,r=40).go(425,-800,r=30)("stop", "wait 5", "goto 430 -765 12 90 .4", "stop", "face 0")
# back from another area the harness counts the same objects from the other end
w(*[re.sub(r"WmhSailBoard:(\d)", lambda m: f"WmhSailBoard:{3 - int(m[1])}", x) for x in rest("star2_sails")])
w.write("pass2.txt")
w = foot(start(3))("echo == west").go(-300,1960).go(-1500,1700).go(-2700,850).go(-3250,50).go(-3420,-1300).go(-3370,-2250).go(-3410,-2750)("stop", *rest("star3_maze"))
w.write("pass3.txt")
# all eight red coins in one trip: down the race, up by the wheel, through the waterfall, over the bridge, under it, through the pond
w = start(4)
foot(w)("echo == east to the plank bridge").go(700,1800).go(1500,1560).go(2500,700).go(3050,80).go(3400,-120).go(4200,-120).go(4560,-120,r=40)
w("stop","wait 5","echo == into the race","face 180","aim 4580 -500","press A 12","wait 30","stop","wait 10","stick 0 60","press A 2","wait 14","press A 2","wait 14","press A 2","wait 14","stop")
w("until redcoins == 1 200","echo == up by the wheel","until grounded == 1 700","until y > 1130 500","aim 5200 -900","wait 14","stop","wait 40").y(1140)
w("echo == over the flume behind the waterfall").go(4950,-1500).go(4950,-1700).go(4910,-2050).go(4905,-2500).go(4600,-2560,r=50).go(4600,-2900,r=50).go(4630,-3500,r=50).go(4600,-4500,r=60).go(4400,-5350,r=60).go(4270,-6050,r=60).go(4270,-6500).go(4600,-6860).go(5000,-6850).go(5330,-6850,r=60).y(1280)
w("until redcoins == 2 30","stop","echo == through the waterfall onto the rock in the pool","aim 5000 -5900","wait 6","press A 10","until y < 1200 200","aim 4850 -5760","until grounded == 1 200","stop","wait 30")
w.go(4810,-5830,r=50)("stop","until redcoins == 3 30","echo == back to the covered bridge").jump(4440,-5580,run=4,hold=10,settle=10)("state").go(3950,-5150).go(3300,-4600).go(3250,-3200).go(3380,-1900).go(3300,-800).go(3300,-120).go(3050,80).go(2500,700).go(1500,1560).go(1290,1690,r=40)("stop","wait 5","face 0")
w("echo == over the tree onto the bridge's roof","aim 1290 2060","wait 5","press A 12","wait 13","stop","stick 0 80","wait 80","stop","wait 5","stick -80 0","wait 15","stop","wait 2","press A 10","wait 3","aim 800 2350","wait 50","stop","wait 20").y(680).go(700,2950).y(900)
w("stop","until redcoins == 4 30","echo == down again and to the stepping stone").go(700,2300,r=60)("aim 1000 1900","until y < 400 200","until grounded == 1 60","stop","wait 20").go(1500,1650).go(2000,1880,r=40)("stop","wait 5").jump(2330,2360,run=3,settle=10)("aim 2330 2360","wait 6","stop","until redcoins == 5 30")
w("echo == swims down under the bridge","face -50","aim 1800 2700","wait 25","stop","aim 700 3150")
for k in range(9): w("press A 3","wait 14")
w("until redcoins == 6 60")

def swim(x, z, n):
    w(f"aim {x} {z}")
    for _ in range(n): w("press A 3", "wait 14")
w("echo == out on the north bank and to the pond")
swim(420, 2300, 4)
w("until grounded == 1 60","stop").go(290,2150).go(-300,1960).go(-1500,1700).go(-2300,2250).go(-3000,2560,r=50)("stop","wait 5","face -30")
swim(-4020, 4180, 9)
w("until redcoins == 7 60","echo == on to the west bridge","wait 1")
swim(-5650, 4281, 8)
w("until redcoins == 8 90","expect redcoins == 8","stop","wait 190","echo == out, along the road and over to the island")
swim(-4900, 4400, 7); swim(-4800, 5100, 6)
w("until grounded == 1 90","stop").go(-5100,5030,t=250).go(-4000,5300).go(-3800,5050).go(-3720,4800,r=50)("expect coursestars == 0","aim -3250 3700","until y < -40 90")
for _ in range(9): w("press A 3","wait 14")
w("until grounded == 1 60","stop","wait 10").jump(-3250,3700,run=2,hold=14,settle=1)("until coursestars == 1 90")
w.write("pass4.txt")
w = foot(start(5))("echo == west").go(-300,1960).go(-1500,1700).go(-2700,850).go(-3250,50).go(-3500,330,r=60)("stop", "wait 16", *rest("star5_wiggler"))  # the wait: see NOTES, the fight depends on where the Wiggler goes
w.write("pass5.txt")
w = start(6)("echo == down to the farm").go(620,5700).go(1600,5520).go(2700,5000).go(3450,4400).go(3480,3600,r=50)("stop", "wait 5", "echo == up the barn")
w.jump(3970,3600,run=5,settle=20).y(420).jump(3970,3280,settle=45).y(625).jump(4250,3300,run=3,settle=30).y(630).jump(4470,3220,run=4,settle=30).y(930).go(4480,3150,r=60)("stop").jump(4900,3150,settle=30).y(1150)
w.go(5250,3000,r=25).y(1455).go(5250,2300).go(5250,2000).y(1470)("stop", *rest("star6_balloon"))
w.write("pass6.txt")
