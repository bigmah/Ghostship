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
    def pol(s,cx,cz,r,*deg,**k):
        for d in deg: s.go(cx+r*math.sin(math.radians(d)), cz+r*math.cos(math.radians(d)),**k)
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

# == what lies above the roads
w = W(*W1)
w.leg("loft",4950,1160,-900,180).go(4950,-1700).go(4910,-2050).go(4905,-2500).go(4300,-2560).y(1190).go(3700,-2437).go(2900,-2214).go(2100,-1988).go(1650,-1880).y(1230)
w.leg("flume",4600,1210,-2500,180).go(4600,-2900,r=50).go(4630,-3500,r=50).go(4600,-4500,r=60).go(4400,-5350,r=60).go(4270,-6050,r=60).go(4270,-6500).y(1280).go(4600,-6860).go(5330,-6860).go(6000,-6860).go(6420,-6880).y(1280)
w.leg("barn",3480,240,3600,90).jump(3970,3600,run=5,settle=20).y(420).jump(3970,3280,settle=45).y(625).jump(4250,3300,run=3,settle=30).y(630).jump(4470,3220,run=4,settle=30).y(930).go(4480,3150,r=60)("stop").jump(4900,3150,settle=30).y(1150).go(5250,3000,r=25).y(1455).go(5250,2300).go(5250,1900).y(1470)
w.leg("silo",6660,320,2850,180)("aim 6681 2470","wait 6","press A 12","wait 13","stop","stick 0 80","wait 165","stick -80 0","wait 10","stop","wait 2","press A 10","wait 8","aim 6300 2250","until grounded == 1 60","stop","expect y > 1900","wait 1")
w.leg("bridge roof",1290,300,1710,0)("aim 1290 2060","wait 5","press A 12","wait 13","stop","stick 0 80","wait 80","stop","wait 5","stick -80 0","wait 15","stop","wait 2","press A 10","wait 3","aim 800 2350","wait 50","stop","wait 20").y(680).go(700,2900).y(900)
w.leg("dock",-3000,300,5000,180).go(-3000,4700).go(-3000,4250).y(50)
w.write("high_places.txt")

# == the maze: to the heart, to the switch, out by the back door; the hollow log
w = W(*W1)
w.leg("maze",-3410,200,-2750,180)
for c in ((5,5),(5,4),(5,3),(4,3),(4,2),(4,1),(3,1),(3,0),(2,0),(2,1),(1,1),(1,0),(0,0),(0,1),(0,2),(1,2),(2,2)): w.go(*C(*c),r=60)
w.y(180).go(*C(1,2),r=60)
for c in ((1,3),(0,3),(0,4),(1,4),(2,4),(2,5),(1,5),(0,5)): w.go(*C(*c),r=60)
w.y(180)
w.leg("maze exit",*(lambda q:(q[0],200,q[1]))(C(3,0))).go(*C(4,0)).go(*C(5,0)).go(-2700,-6200).go(-1500,-5700).y(200)
w.leg("log",-4330,280,6160,250).go(-4571,6070).go(-4900,5950).go(-5229,5830).go(-5450,5750).y(200)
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
w.leg("rock, from the shore under the flume",3950,300,-5150,140).go(4180,-5480,r=50).jump(4560,-5950,settle=5).y(130).go(4560,-5950,r=50)("stop","wait 5","expect coins >= 14")
w.leg("ridge",700,1000,2600,0).go(700,2950)("stop","wait 5","expect coins >= 16")
w.write("red_coins.txt")
w = W(*W1)
w.leg("blue",2480,330,3420,180)("press A 4","wait 12","press Z 5","wait 40")
w("echo == six blue coins, five each").go(2720,3640,r=50).go(2900,3950,r=50).go(2760,4350,r=50)("until coins >= 15 30","stop")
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
    w.leg(f"dialog {d}", x + 130 * math.sin(a), y + 90, z + 130 * math.cos(a), (yaw + 180) % 360)("wait 12", "press B 2", "until action == 264 30", "wait 30")
    lines = texts.split(f"DIALOG_{d}")[1].split("DIALOG_")[0].count("\\n") + 1
    for k in range(math.ceil(lines / 4)):  # A turns the pages; one more would open the sign again
        w("press A 2", "wait 24")
    w("until action != 264 10")
w.write("signs.txt")

# == up through the windmill and out onto the gallery (the machines stand still)
w = W("boot wmh 1", "fast on", "tp 0 1570 -300 180", "wait 10", "aim 0 -700", "until area == 2 150", "stop", "wait 40")
w.leg("stairs1",0,0,1043).go(330,1150).pol(0,0,1190,31,45,60,75,90,105,120,135).pol(0,0,1120,150,180,205).y(890)
w.leg("stairs2",*at(905,200,1150)).pol(0,0,1190,215,228,240).go(*P(249,1190),r=40)("stop","wait 5").y(1190).jump(*P(285,940)).y(1380)
w.leg("mid->great",*at(1400,285,1000)).jump(*P(300,430),run=5).y(1560)
w.leg("great->pinion",*at(1580,300,430)).pol(0,0,430,0,40)("stop","wait 5").jump(*P(58,880)).y(1740)
w.leg("pinion->landing2",*at(1760,52,850)).jump(*P(90,1100),run=4).y(1880)
w.leg("stairs3",*at(1900,92,1150)).pol(0,0,1130,100,120,150,175).pol(0,0,1190,190,205,220,235,250,270).y(2470)
w.leg("landing3->hoist",*at(2490,262,1050)).go(*P(284,1040),r=60)("stop","wait 6").jump(*P(307,1010),run=6,settle=12).y(2630)
w.leg("hoist->hoist",*at(2660,303,1050)).go(*P(311,1000),r=60).jump(*P(335,950),settle=12).y(2790)
w.leg("hoist->gallery",*at(2820,331,970)).go(*P(339,940),r=60).jump(*P(3,1000),settle=12).y(2950)
w.leg("beam",*at(2970,45,900)).go(*P(45,500)).go(*P(45,150),r=40).y(2900)
w.leg("gallery",*at(2970,5,960)).pol(0,0,1100,25,45,70)("aim 1500 0","until area == 1 200","stop","wait 40").y(2730)
w("echo == and back in by the door of the gallery", "aim 300 -1300", "until area == 2 200", "stop", "wait 40", "expect y > 2900")
w.write("windmill_inside.txt")
