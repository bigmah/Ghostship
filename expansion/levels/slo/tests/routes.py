"""Writes the harness scripts in this folder. Every route is spelled in places of plan.py, so after moving
something in the world:  python3 expansion/levels/slo/tests/routes.py  and run the scripts again:
  for t in expansion/levels/slo/tests/*.txt; do tools/harness/run.py $t --timeout 100 --out /tmp/slo; done
Teleports only bring Mario near; the thing that is tested is done with the stick and the buttons."""
import math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.dirname(HERE))
from plan import *
def on(q, lx, lz, y=0):
    s, c = math.sin(math.radians(q["a"])), math.cos(math.radians(q["a"]))
    x, _, z = centre(q)
    return (x + lx * c + lz * s, y, z - lx * s + lz * c)
class W(list):
    def __init__(s,title=''): super().__init__([f'# {title}']); s.n=0; s('fast on')
    def __call__(s,*a): s.extend(a); return s
    def tp(s,p,yaw=0): return s(f'tp {p[0]:.0f} {p[1]:.0f} {p[2]:.0f} {yaw:.0f}','wait 12')
    def go(s,p,r=90,t=260): return s(f'goto {p[0]:.0f} {p[-1]:.0f} {r} {t}')
    def shot(s,n): return s('fast off','wait 2',f'shot {n}.png','fast on')
    def floor(s,lo,hi): return s(f'expect floory >= {lo}',f'expect floory <= {hi}')
    def jump(s,edge,target,hold=22,r=70,brake=True,air=100):
        """run to edge (take-off), press A, steer at the target, pull back when over it like a player does"""
        back=math.degrees(math.atan2(edge[0]-target[0],edge[-1]-target[-1]))
        d=math.hypot(edge[0]-target[0],edge[-1]-target[-1])
        s(f'aim {target[0]:.0f} {target[-1]:.0f} 1',f'until near {edge[0]:.0f} {edge[1]:.0f} {edge[-1]:.0f} {r} 110',f'press A {hold}','wait 8')
        if brake: s(f'until near {target[0]:.0f} {target[1]+140:.0f} {target[-1]:.0f} 260 {air}',f'dir {back:.0f} 1')
        return s(f'until grounded == 1 {air}','stop','wait 14','state')
def hop(w,a,b,off,**k):
    """from a run towards b, take off after `off` units"""
    l=math.hypot(b[0]-a[0],b[-1]-a[-1]); e=(a[0]+(b[0]-a[0])*off/l,a[1],a[-1]+(b[-1]-a[-1])*off/l)
    w.go(a,45); return w.jump(e,b,**{'r':60,**k})
def ringp(phi,r):
    x,y,z=P(phi,r); t=math.radians(RINGED["tilt"])
    q=on(RINGED,x,z*math.cos(t)); return (q[0],RINGED["ring_y"]+z*math.sin(t),q[2])
ARCS_B=((148,215),(231,286),(302,351),(7,55),(71,132)); ARCS_A=((0,100),(125,220),(245,335))
def edge(R,cc,t,y):
    a=math.atan2(t[0]-cc[0],t[-1]-cc[-1]); return (cc[0]+R*math.sin(a),y,cc[-1]+R*math.cos(a))
def nearest(p,r,arcs,m=5):
    return min((math.hypot(ringp(f,r)[0]-p[0],ringp(f,r)[2]-p[2]),f) for f in range(360) if any(lo+m<=f<=hi-m for lo,hi in arcs))[1]
def rk(name,i): k=ROCKS[name][i]; return P(k[0],k[1],k[2]),k[3]

def stand(w,a,b,hold=20,near=110,air=110):
    """go to a, stand still, jump at b, pull back when above it"""
    if len(a) == 3 and a[1] != "here": w.go(a,45)
    w('stop','wait 32')
    back=math.degrees(math.atan2(a[0]-b[0],a[-1]-b[-1]))
    w(f'aim {b[0]:.0f} {b[-1]:.0f} 1','wait 3',f'press A {hold}',f'until near {b[0]:.0f} {b[1]+200:.0f} {b[-1]:.0f} {near+150} {air}',f'dir {back:.0f} 1','wait 7','stop',f'until grounded == 1 {air}','wait 14','state')


def placed(what):
    """(x, y, z, yaw, dialog) of every placed object whose line contains `what`"""
    for l in open(os.path.join(ROOT, "levels/slo/slo_assets.inc.c")):
        if "OBJECT" in l and what in l:
            n = [int(v) for v in re.findall(r"(?<![\w])-?\d+(?![\w])", re.sub(r"/\*.*?\*/", "", l.split("MODEL_", 1)[1]))]
            d = re.search(r"DIALOG_\d+", l)
            yield (*n[:3], n[4], d and d[0])


def save(name, w):
    # the pause stays: the run-ups are timed with it
    text = "\n".join(l for l in w if not l.startswith("shot ")).replace("fast off\nwait 2\nfast on\n", "wait 2\n")
    open(os.path.join(HERE, name + ".txt"), "w").write(text + "\nexit\n")


# ---- moss_and_rings
w=W('moss > rock > rings > hub > crown'); w('boot slo','wait 90','god on')
c=centre(MOSS); w.tp(on(MOSS,-100,-900,160)); rock,R=rk("moss-ringed",0)
w.go(edge(720,c,rock,0),80); w.jump(edge(990,c,rock,150),rock); w.shot('a').floor(290,310)
p=nearest(rock,2045,ARCS_B); t=ringp(p,2100); w.jump(edge(270,rock,t,300),t); w.shot('b').floor(t[1]-90,t[1]+90)
q=min((abs((a-p+180)%360-180),a) for a in range(360) if any(lo+6<=a<=hi-6 for lo,hi in ARCS_A))[1]
t2=ringp(q,1460); w.jump(ringp(p,1900),t2,hold=9); w.shot('c').floor(t2[1]-90,t2[1]+90)
w.go(ringp(q,1545),60); t3=on(RINGED,*P(q,800)[::2],700); w.jump(ringp(q,1310),t3); w.shot('d').floor(695,705)
w.go(on(RINGED,-640,-480),100); w.go(on(RINGED,0,-800),80); w.go(P(120,4000)); w.shot('e'); w.go(P(120,2500)); w.shot('f'); w.go(P(120,1350)); w('state').floor(795,805); w.shot('g')
save('moss_and_rings', w)

# ---- warp_into_the_sun
w=W('hub > sun rays > crown > into the sun'); w('boot slo','wait 90','god on')
a0,y0=RAYS[0]; w.tp(P(a0-34,1220,HUB_Y+20)); 
w.jump(P(a0-17,1200,HUB_Y),P(a0,1150,y0),r=70); w.floor(y0-5,y0+5)
for i in range(11):
    (a,y),(b,y2)=RAYS[i],RAYS[i+1]
    w.go(P(a-5,1170),45); w.jump(P(a+4,1160,y),P(b,1140,y2),r=70); w.floor(y2-5,y2+5)
    if i in (0,3,6,9): w.shot('r%d'%i)
a,y=RAYS[11]; w.go(P(a,1180),50); w.jump(P(a,960,y),P(a,470,CROWN_Y),r=110); w.floor(CROWN_Y-5,CROWN_Y+5); w.shot('s')
w.go(P(a+20,450),60); w.shot('t'); w('aim 0 0 1','until area == 2 200','wait 40','state').shot('u'); w('expect area == 2')
save('warp_into_the_sun', w)

# ---- rings_to_comet_dock
w=W('rings summit > rock > comet dock'); w('boot slo','wait 90','god on')
w.tp(on(RINGED,-700,150,710)); c=centre(RINGED)
w.go(on(RINGED,-800,110),60); w.jump(on(RINGED,-640,90,700),on(RINGED,-400,60,960),brake=False); w.floor(955,965)
w.go(on(RINGED,-470,60),50); w.jump(on(RINGED,-390,50,960),on(RINGED,-150,20,1220),hold=26,brake=False); w.floor(1215,1225); w.shot('a')
rock,R=rk("ringed-dock",0); w.go(edge(-130,(c[0],0,c[2]),rock,0),50); w('stop','wait 32'); w.jump(edge(170,c,rock,1220),rock); w.shot('b').floor(1285,1295)
d=centre(DOCK); w.go(edge(-150,rock,d,0),50); w('stop','wait 32'); w.jump(edge(190,rock,d,1290),d); w.shot('c').floor(1345,1355)
save('rings_to_comet_dock', w)

# ---- ice_moon_crescent
w=W('dial > ice > floes > moon > moonlets > crescent'); w('boot slo','wait 90','god on')
w.tp(P(178,2800,10)); w.go(P(180,3500)); w.go(P(180,4300)); w.go(P(180,4420)); w.shot('a')
w.go(on(ICE,420,-800)); w.go(on(ICE,820,-380)); w('state').shot('b')
c=centre(ICE); (f,R),(g,R2)=rk("ice-moon",0),rk("ice-moon",1); m=centre(MOON)
w.go(edge(640,c,f,0),50); w('stop','wait 32'); w.jump(edge(985,c,f,300),f,r=125); w.shot('c').floor(525,535)
w.go(edge(-150,f,g,0),60); w.jump(edge(230,f,g,530),g); w.shot('d').floor(760,770)
w.go(edge(-150,g,m,0),60); w.jump(edge(230,g,m,765),edge(1090,m,g,1000)); w.shot('e').floor(990,1060)
w.go(on(MOON,200,-600)); w.go(on(MOON,0,-60)); w('state').shot('f')
ks=[rk("moon-crescent",i) for i in range(3)]; w.go(on(MOON,-700,140)); w.go(on(MOON,-1000,230)); 
w.go(edge(1050,m,ks[0][0],0),60); w.jump(edge(1190,m,ks[0][0],1000),ks[0][0]); w.shot('g').floor(1040,1215)
for i in (0,1):
    p,q=ks[i][0],ks[i+1][0]; b=edge(-50,p,q,0); w('wait 22',f'goto {b[0]:.0f} {b[2]:.0f} 50 100 0.5','stop','wait 12'); w.jump(edge(130,p,q,p[1]-20),q,r=130,brake=False); w.floor(q[1]-90,q[1]+75)
w.shot('h'); q=ks[2][0]; e=centre(CRESCENT); b=edge(-90,q,e,0); w('wait 22',f'goto {b[0]:.0f} {b[2]:.0f} 50 100 0.5','stop','wait 12'); w.jump(edge(130,q,e,q[1]-20),e,r=130,brake=False); w.shot('i').floor(1670,1705)
save('ice_moon_crescent', w)

# ---- ice_chute
w=W('ice chute'); w('boot slo','wait 90','god on')
w.tp(on(ICE,-100,-130,530)); w('dir 20 1','until z > -4700 160','dir 0 1','state').shot('0'); w('until z > -3300 260','state').shot('a'); w('stop','wait 70','state').floor(-5,5).shot('b')
save('ice_chute', w)

# ---- warp_telescope_to_moon
w=W('desert, chart, stairs, balcony, telescope, fading warp'); w('boot slo','wait 90','god on')
w.tp(P(300,2900,10)); w.go(P(300,3700)); w.go(on(DESERT,0,-900)); w('state').shot('a').floor(445,480)
w.go(on(DESERT,0,-300)); w('state').shot('b')
(ax,az,_,ay),(bx,bz,_,by),(cx,cz,_,cy)=MESAS; a_=on(DESERT,ax,az,ay); b_=on(DESERT,bx,bz,by); c_=on(DESERT,cx,cz,cy)
w.go(on(DESERT,-60,60)); w.go(on(DESERT,-240,330),50)
stand(w,on(DESERT,-300,335,510),a_,20,near=0); w.shot('c').floor(ay-5,ay+5)
stand(w,on(DESERT,ax-70,az-70,ay),b_,24); w.floor(by-5,by+5)
stand(w,on(DESERT,bx+90,bz-90,by),c_,28); w('until grounded == 1 200','wait 20').floor(349,356).shot('d')      # a launch star lies up there and throws him to the chart
w.tp(P(330,2900,10)); w.go(P(330,3900)); w.go(P(330,4600)).floor(349,356); c=centre(CHART); w.go((c[0]+200,0,c[2]+300)); w('state').shot('e')
b=BALCONY["c"]; u=((b[0]-c[0]),(b[2]-c[2])); l=math.hypot(*u); u=(u[0]/l,u[1]/l)
w.go((c[0]+u[0]*850,0,c[2]+u[1]*850)); w.go((c[0]+u[0]*1500,0,c[2]+u[1]*1500)); w.shot('f'); w.go((c[0]+u[0]*(l-900),0,c[2]+u[1]*(l-900))); w('state').floor(799,850).shot('g')
w('stop','wait 10',f'goto {TELESCOPE[0]-280} {TELESCOPE[1]+640} 50 200',f'goto {TELESCOPE[0]-67} {TELESCOPE[1]+560} 40 200','stop','wait 100','state').shot('h'); w('expect y > 1100')
save('warp_telescope_to_moon', w)

# ---- great_wheel
w=W('wheel: gears, both ramps, spokes, poles'); w('boot slo','wait 90','god on')
Y=WHEEL_Y
w.tp(P(18,5050,Y+20)); w.shot('a'); w.go(P(35,5050)); w.go(P(50,4650)); w('state'); w.go(P(66,4620)); w.go(P(76,4800)); w('state').shot('b')
for a in (90,105,120,135,148):
    i=(a-75)/80; w.go(P(a,4800+(3130-4800)*i))
w.shot('c'); w.go(P(155,3130)); w.go(P(157,2800)); w('state').floor(-5,5).shot('d')
w.tp(P(284,4800,Y+20))
for a in (270,255,240,225,212):
    i=(285-a)/80; w.go(P(a,4800+(3130-4800)*i))
w.shot('e'); w.go(P(204,3120)); w.go(P(203,2800)); w('state').floor(-5,5)
w.tp(P(120,3800,Y+20)); w.go(P(120,2500)); w.go(P(120,640)); w('state').shot('f'); w.go(P(180,620)); w('state','expect floory <= -1095')
save('great_wheel', w)

# ---- poles
w=W('poles'); w('boot slo','wait 90','god on')
Y=WHEEL_Y
for name,q,side,top in (('moss',MOSS,1,290),('ice',ICE,-1,440),('desert',DESERT,1,590)):
    p=on(q,side*(q["R"]+150),0,0); o=on(q,side*(q["R"]+500),0,Y+20)
    w.tp(o); w(f'aim {p[0]:.0f} {p[2]:.0f} 1','wait 8','press A 15','until grounded == 0 20','wait 14','stop','state','stick 0 80','wait 230','stop','state').shot(name)
    t=on(q,side*(q["R"]-150),0,0); w(f'aim {t[0]:.0f} {t[2]:.0f} 1','wait 3','stop','wait 2','press A 20','wait 3',f'aim {t[0]:.0f} {t[2]:.0f} 1','wait 60','stop','wait 10','state').floor(q["y"]-10,q["y"]+400)
save('poles', w)

# ---- inside the sun: the climb in three parts. Pistons move between 170 below and 40 above their rest height
D=1980
PENDULUM=(94,1655,2392)                       # hook; length 1180, swings 20 degrees each way
def pend(deg):
    x,_,z=P(*PENDULUM[:2]); s=math.radians(deg); a=math.radians(PENDULUM[0])
    return (x+1180*math.sin(s)*math.cos(a), PENDULUM[2]-1180*math.cos(s), z-1180*math.sin(s)*math.sin(a))
def pend_at(deg,r=45): q=pend(deg); return f'until obj bhvSloCorePendulum 0 near {q[0]:.0f} {q[1]:.0f} {q[2]:.0f} {r} 200'
aim=lambda a,r=0,z=None: f'aim {P(a,r)[0]:.0f} {P(a,r)[2]:.0f} 1' if z is None else f'aim {a:.0f} {z:.0f} 1'
LAND=('wait 10','until grounded == 1 90','stop','wait 5','state')

R=1660; F=dict(brake=False)
COG=lambda i,yaw: f'until obj bhvSloCoreCog {i} yaw {yaw} 1 1000'      # 0 = the upper pair, 1 = the lower one; the other way round after walking in from area 1
def pistons(w):                     # from the floor over the first gear to the second piston
    hop(w,P(120,1650,0),P(144,1660,160),340,hold=20,**F); w.floor(159,161)
    stand(w,P(145,1660,160),P(158,1650,230),12); w.floor(229,231).shot('b')
    hop(w,P(184,R,230),P(219,R,440),250); w.floor(439,441)
    hop(w,P(232,R,440),P(273,1500,620),260); w.floor(619,650).shot('c')
    hop(w,P(264,1500,620),P(306,1640,800),420); w.floor(799,801)
    w.go(P(316,R),50); w('stop','until obj bhvSloCorePiston any near %d 750 %d 40 300'%P(347,1640)[::2]); hop(w,P(322,R,800),P(347,1640,900),240,hold=12); w.floor(720,955).shot('d')
    hop(w,P(345,1640,900),P(359,1640,1000),110,r=90,hold=8,**F); w.floor(820,1055)
def pendulum(w,low=1):           # from the ledge at 1130 to the deck of the heart
    w('goto %d %d 170 260'%P(62,R)[::2],'stop','wait 12','goto %d %d 25 200 0.4'%P(62,R)[::2]); w('stop',pend_at(-3),pend_at(-12))
    hop(w,P(62,R,1130),pend(-19),150,hold=14); w.floor(1200,1290).shot('a')
    w(pend_at(12,50),aim(122,R),'wait 4','press A 14',*LAND).floor(1329,1331)
    w.go(P(124,1650))
    hop(w,P(136,1650,1330),P(179,1490,1510),300); w.floor(1509,1540)
    hop(w,P(170,1490,1510),P(214,1600,1690),430); w.floor(1689,1691).shot('b')
    w.go(P(227,1600)); w.go(P(227,1400),60); w('stop','wait 20',COG(low,168)); w.go(P(227,1130),40)      # when the lower cogs are elsewhere
    q=P(227,960); w('aim 0 0 1',f'until near {q[0]:.0f} 1822 {q[2]:.0f} 60 60','stop','wait 12','state').floor(1820,1824).shot('c')
    w('aim 0 0 1','wait 6','press A 16',*LAND).floor(D-1,D+1).shot('d')
TOP=lambda w: w('wait 10','aim 0 0 1','wait 3','press A 25',*LAND).floor(2609,2612).shot('c')('wait 25','aim 0 0 0.5','wait 10','press A 20','until star5 == 1 60','expect star5 == 1')
def cogs(w):                        # from the deck over both pairs of cogs to the cap and the star; starts at P(20, 590), waits for the angles of the cogs
    w(COG(1,-27),aim(-14,560),'wait 7','press A 22',*LAND).floor(D+215,D+217).shot('a')
    w.go(P(-8,556),45); w('stop',COG(0,96),aim(82,535),'wait 5','press A 25',*LAND).floor(D+431,D+433).shot('b'); TOP(w)
def cogs_by_eye(w):                 # the same from any angle: lets a cog pass overhead and jumps before the next one comes
    w('until ceil < 2200 900','until ceil > 2200 200','wait 2','press A 25','wait 7','stick 80 0',*LAND).floor(D+215,D+217).shot('a')
    w('until ceil < 2400 900','until ceil > 2400 200','wait 128','stick 80 0','wait 2','press A 25',*LAND).floor(D+431,D+433).shot('b'); TOP(w)

w=W('sun, part 1: crown > into the sun > gear > pistons'); w('boot slo','wait 90','god on')
w.tp((-330,CROWN_Y+20,330)); w('aim 0 0 1','until area == 2 200','stop','until grounded == 1 200','wait 20','state').shot('a'); w('expect area == 2')
pistons(w)
save('machine_core_pistons', w)

w=W('sun, part 2: pendulum > gear > wheel round the heart > deck'); w('boot slo','wait 90','god on','warp slo 2 10','wait 20')
w.tp(P(50,R,1150)); pendulum(w)
save('machine_core_pendulum_wheel', w)

w=W('star 6: deck > lower cog > upper cog > cap of the heart > star'); w('boot slo 6','wait 90','warp slo 2 10','wait 20')
w.tp(P(20,590,D+20)); w('expect star5 == 0'); cogs(w); w('expect hp == 8')
save('star_6_heart_of_the_sun', w)

w=W('star 6 in one go, without a teleport: from the crown into the sun, all the way up'); w('boot slo 6','wait 90'); w.tp((-330,CROWN_Y+20,330))
w('expect star5 == 0','aim 0 0 1','until area == 2 200','stop','until grounded == 1 200','wait 20')
pistons(w)
w('until obj bhvSloCorePiston any near %d 832 %d 14 400'%P(359,1640)[::2],'until obj bhvSloCorePiston any near %d 1040 %d 12 300'%P(359,1640)[::2])     # it has just come up, whenever he got here
stand(w,P(359,1640,1000),P(13,1640,1060),9); w.floor(880,1110)
w('until obj bhvSloCorePiston any near %d 892 %d 14 400'%P(13,1640)[::2],'until obj bhvSloCorePiston any near %d 1100 %d 12 300'%P(13,1640)[::2]); stand(w,(P(13,1640)[0],'here',P(13,1640)[2]),P(37,1650,1130),20); w.floor(1129,1131)
w.go(P(48,R),40); w('stop','wait 25'); pendulum(w,0); w.go(P(28,600),50); w('stop','wait 20','goto %d %d 14 200 0.35'%P(20,590)[::2],'stop','wait 20'); cogs_by_eye(w)
save('star_6_full_climb', w)

w=W('out of the sun by the brass funnel'); w('boot slo','wait 90','god on','warp slo 2 10','wait 20')
w.go(P(130,1250)); w.go(P(75,1300)); w.go(P(25,1350)); w.shot('k'); w(aim(0,1500),'until area == 1 120','stop','wait 60','state').shot('l'); w('expect area == 1').floor(799,801)
save('warp_out_of_the_sun', w)

# ---- blue_coins
w=W('blue coins: pound the switch, ride the chute'); w('boot slo','wait 60','god on')
s=on(ICE,-40,-60,560); w.tp((s[0],700,s[2])); w('press A 6','wait 9','press Z 3','wait 40','state'); w('expect y > 400','wait 5').shot('a')
w(f'dir 25 1','until z > -4860 60','dir 8 1','until z > -4700 60','dir 3 1','until z > -3500 200','dir -8 1','until z > -3200 60','stop','wait 40','state','expect coins >= 15')
save('blue_coins', w)

# ---- red_coins
w=W('red coins round the rings, by jumping from piece to piece'); w('boot slo','wait 60','god on')
REDS=[(14,2050),(40,1425),(82,2050),(124,2050),(182,2050),(258,2050),(290,1425),(344,2050)]
def along(p0,p1,r,step=14):
    n=max(1,round(abs(p1-p0)/step))
    for i in range(1,n+1): w.go(ringp(p0+(p1-p0)*i/n,r),80)
w.tp(ringp(155,2050)); along(155,205,2050); hop(w,ringp(207,2050),ringp(240,2050),260); along(240,276,2050); hop(w,ringp(277,2050),ringp(311,2050),300); along(311,342,2050)
hop(w,ringp(341,2050),ringp(15,2050),320); w('stop','wait 12'); w.go(ringp(14,2050),35); along(20,46,2050); hop(w,ringp(46,2050),ringp(80,2050),200); w('stop','wait 12'); w.go(ringp(82,2050),35); along(86,123,2050)
w('state').shot('a')
w('stop','wait 20'); w.go(ringp(112,2080),60); w('stop','wait 20'); hop(w,ringp(104,2130),ringp(88,1440),200); along(84,40,1425); w('state'); along(40,8,1425); w('stop','wait 20'); hop(w,ringp(14,1425),ringp(328,1450),230,brake=False);  along(326,290,1425)
w('wait 10','state','expect redcoins == 8').shot('b')
c=centre(RINGED); w('until action != 0 5','wait 200','state'); w.tp((c[0]-150,1240,c[2]+100)); w('wait 10','expect star3 == 0',f'aim {c[0]:.0f} {c[2]:.0f} 0.6','wait 6','press A 20','until star3 == 1 60','expect star3 == 1')
save('star_4_red_coins', w)

# ---- secret_planet
w=W('B-612'); w('boot slo','wait 60','god on')
m=centre(MOSS); b=B612["c"]
w.tp(edge(560,m,b,420)); e=edge(1000,m,b,150); a=edge(700,m,b,0)
w('state',f'aim {b[0]:.0f} {b[2]:.0f} 1',f'until near {e[0]:.0f} 150 {e[2]:.0f} 45 90','hold Z','wait 1','press A 6','wait 6','release Z','until x > 6330 60','dir 220 1','until grounded == 1 60','stop','wait 10','state').floor(235,340).shot('c')
save('secret_planet', w)

# ---- warp_moon_to_telescope_and_net
c=[p for p in placed('bhvFadingWarp') if p[2]<0][0]
w=W('fading warp: big crater on the moon back to the telescope'); w('boot slo','wait 90')
m=on(MOON,0,-700,1150); w.tp(m); w('state','god on'); w.go((c[0]*.4+m[0]*.6,0,c[2]*.4+m[2]*.6),60); w('stop','wait 10',f'goto {c[0]} {c[2]} 45 200 0.45','stop','wait 110','state','expect z > 5500','expect y < 1000').shot('a')
# a fall from the dial into the net, no god mode
w('boot slo','wait 90','expect hp == 8'); w.tp(P(262,2480,20)); w('dir 262 1','wait 13','press A 25','until floory < -500 120','until grounded == 1 150','stop','wait 30','state','expect floory > -1100','expect hp >= 5').shot('b')
save('warp_moon_to_telescope_and_net', w)

# ---- one_ups
w=W('1-ups, without god mode: the lives counter has to go up'); w('boot slo','wait 90','state','expect lives == 4')
dx,dz=[-v/math.hypot(*TELESCOPE) for v in TELESCOPE]       # it points at the sun
pt=lambda l,y=0:(TELESCOPE[0]+dx*l*0.9455,800+420+l*0.3256+y,TELESCOPE[1]+dz*l*0.9455); sx,sz=TELESCOPE[0]-262,TELESCOPE[1]+400   # stool
# telescope: stool, barrel, tip
w.tp((sx-165,820,sz+25)); w(f'aim {sx} {sz} 1','wait 6','press A 8','wait 12','until grounded == 1 60','stop','wait 10','state').shot('s')
w(f'aim {pt(-400)[0]:.0f} {pt(-400)[2]:.0f} 1','wait 3','press A 25','wait 10','until grounded == 1 60','stop','wait 6','state').shot('a')
for l in (-300,0,300,600,860): w.go(pt(l),45,140)
w('wait 20','state').shot('b'); w('expect lives == 5')
# the ring under the hub
w.tp(P(120,2500,WHEEL_Y+20)); w.go(P(120,640)); w.go(P(150,630)); w.go(P(180,620),40); w('wait 20','state','expect lives == 6')
# the secret planet: long jump from the moss planet
m=centre(MOSS); b=B612["c"]; w.tp(edge(560,m,b,420)); e=edge(1000,m,b,150)
w(f'aim {b[0]:.0f} {b[2]:.0f} 1',f'until near {e[0]:.0f} 150 {e[2]:.0f} 45 90','hold Z','wait 1','press A 6','wait 6','release Z','until x > 6330 60','dir 220 1','until grounded == 1 60','stop','wait 32')
u=[p for p in placed('MODEL_1UP') if p[0]>6000][0]; w.go((u[0],0,u[2]),45); w('wait 20','state','expect lives == 7')
# inside the sun
u=[p for p in placed('MODEL_1UP') if p[1]<100 and p[1]>0][0]; w('warp slo 2 10','wait 20'); w.go(P(90,1300)); w.go((u[0],0,u[2]),45); w('wait 20','state','expect lives == 8')
save('one_ups', w)

# ---- signs
signs=sorted(placed('SIGNPOST'), key=lambda s: s[4]=='DIALOG_231')
for part in (0,1):
    w=W('every sign: read with B, part %d'%(part+1)); w[:]=[w[0],'boot slo','wait 60','god on']
    for x,y,z,yaw,d in signs[part*7:part*7+7]:
        if d=='DIALOG_231': w('boot slo 3','wait 60','god on')     # the comet stops at the dock from act 3 on
        w(f"warp slo {2 if d=='DIALOG_236' else 1} 10",'wait 20',f'echo {d}')
        a=math.radians(yaw); w(f'tp {x+130*math.sin(a):.0f} {y+20} {z+130*math.cos(a):.0f} {yaw+180}','wait 25','expect action != 264','press B 3','wait 35','expect action == 264')
        for _ in range(3): w('press A 3','wait 30')
        w('wait 10')
    save('signs_%d'%(part+1), w)

# ---- low_gravity
w=W('low gravity on the planets, normal gravity on the brass'); w('boot slo','wait 90')
L=P(120,4560,740); N=P(196,2950,20)
def leap(p,yaw,*mv): w(f'tp {p[0]:.0f} {p[1]:.0f} {p[2]:.0f} {yaw}','wait 25',f'dir {yaw} 1','wait 22',*mv)
far=lambda d: P(120,4560-d)          # yaw 300 at angle 120 runs towards the sun
# a jump: about 500 high in the zone, about 310 outside
leap(L,300,'press A 25','wait 6','until vy <= 2 60','expect y > 1130','until grounded == 1 120','stop','wait 20','expect hp == 8')
leap(N,106,'press A 25','wait 6','until vy <= 2 60','expect y < 360','expect y > 250','until grounded == 1 120','stop','wait 20')
# long jump and dive: still low, but much farther
w('echo long jump'); leap(L,300,'hold Z','wait 2','press A 5','wait 5','release Z','until grounded == 1 160','stop','wait 10','state'); f=far(1900); w(f"expect {'x <' if f[0]<L[0] else 'x >'} {f[0]:.0f}")
w('echo dive'); leap(L,300,'press A 25','wait 12','press B 2','until grounded == 1 160','stop','wait 40','state'); f=far(1200); w(f"expect {'x <' if f[0]<L[0] else 'x >'} {f[0]:.0f}")
# ground pound: comes down at full speed
w('echo ground pound'); leap(L,300,'press A 25','wait 10','stop','press Z 3','until vy <= -45 40','until grounded == 1 60','wait 20','expect hp == 8')
# falls: 1000 in the zone cost nothing, 1850 without it cost two wedges
m=on(RINGED,0,-560,0)
w('echo falls',f'tp {m[0]:.0f} 1900 {m[2]:.0f} 0','until grounded == 1 200','wait 40','state','expect hp == 8')
p=P(35,4900,760); w(f'tp {N[0]:.0f} {N[1]:.0f} {N[2]:.0f} 0','wait 20',f'tp {p[0]:.0f} {p[1]:.0f} {p[2]:.0f} 0','until grounded == 1 200','wait 40','state','expect hp == 6')
save('low_gravity', w)

# ---- star_1
w=W('star 1: up the sun rays to the crown'); w('boot slo 1','wait 90','expect star0 == 0')
a0,y0=RAYS[0]; w.tp(P(a0-34,1220,HUB_Y+20))
w.jump(P(a0-17,1200,HUB_Y),P(a0,1150,y0),r=70); w.floor(y0-5,y0+5)
for i in range(11):
    (a,y),(b,y2)=RAYS[i],RAYS[i+1]
    w.go(P(a-5,1170),45); w.jump(P(a+4,1160,y),P(b,1140,y2),r=70); w.floor(y2-5,y2+5)
a,y=RAYS[11]; w.go(P(a,1180),50); w.jump(P(a,960,y),P(a,470,CROWN_Y),r=110); w.floor(CROWN_Y-5,CROWN_Y+5); w.shot('s')
for d in range(int(a)+15,int(a)+361,15):
    w.go(P(d,430),60)
    if abs((d-180+180)%360-180)<20: break
w('goto 0 -410 60 60 0.5','press A 20','until star0 == 1 60','expect star0 == 1')
save('star_1_crown', w)

# ---- star_2
w=W('star 2: over the sinking moonlets to the crescent moon'); w('boot slo 2','wait 90','expect star1 == 0')
m=centre(MOON); ks=[rk("moon-crescent",i) for i in range(3)]; w.tp(on(MOON,-700,140,1130)); w.go(on(MOON,-1000,230))
w.go(edge(1050,m,ks[0][0],0),60); w.jump(edge(1190,m,ks[0][0],1000),ks[0][0]); w.floor(ks[0][0][1]-100,ks[0][0][1]+75)
for i in (0,1):
    p,q=ks[i][0],ks[i+1][0]; b=edge(-50,p,q,0); w('wait 22',f'goto {b[0]:.0f} {b[2]:.0f} 50 100 0.5','stop','wait 12'); w.jump(edge(130,p,q,p[1]-20),q,r=130,brake=False); w.floor(q[1]-90,q[1]+75)
w.shot('h'); q=ks[2][0]; e=centre(CRESCENT); b=edge(-90,q,e,0); w('wait 22',f'goto {b[0]:.0f} {b[2]:.0f} 50 100 0.5','stop','wait 12'); g=edge(130,q,e,q[1]-20); w(f'aim {e[0]:.0f} {e[2]:.0f} 1',f'until near {g[0]:.0f} {g[1]:.0f} {g[2]:.0f} 130 60','press A 24','wait 12','until grounded == 1 100','stop','wait 24',f'aim {e[0]:.0f} {e[2]:.0f} 0.4','until star1 == 1 100','expect star1 == 1')
save('star_2_crescent', w)

# ---- star_3
f=FAR["c"]; s3=min(range(0,16000,100),key=lambda s: math.dist(comet_point(s)[::2],f[::2])); q=comet_point(s3-120)
w=W('star 3: ride the comet and jump off at the violet world'); w('boot slo 3','wait 90','expect star2 == 0')
d=centre(DOCK); k=comet_point(0)
w.tp((d[0]-150,1370,d[2]+150)); w.go(k,60); w('stop','wait 50').shot('a')
w(f'until obj bhvSloComet 0 near {q[0]:.0f} {q[1]:.0f} {q[2]:.0f} 90 900').shot('b'); w(f'aim {f[0]} {f[2]} 1','wait 7','press A 25','until star2 == 1 60','expect star2 == 1')
save('star_3_comet', w)

# ---- star_5: the lines are jumped over
def star5(act,name,order):
    w=W(f'star 5 in act {act}: draw the constellation'); w(f'boot slo {act}','wait 90','god on' if act>4 else 'wait 1','expect star4 == 0')
    c=centre(CHART); pads=[(c[0]+p[0],c[1],c[2]+p[2]) for p in PADS]; lines=[]
    def cross(a,b,p,q):
        rx,rz=b[0]-a[0],b[2]-a[2]; sx,sz=q[0]-p[0],q[2]-p[2]; d=rx*sz-rz*sx
        return ((p[0]-a[0])*sz-(p[2]-a[2])*sx)/d
    o=pads[order[0]]; w.tp((o[0]*.8+c[0]*.2+90,370,o[2]*.8+c[2]*.2)); w('wait 10')
    for n,k in enumerate(order):
        if n:
            a,b=pads[order[n-1]],pads[k]; l=math.dist(a,b)
            w('stop','wait 24',f'aim {b[0]:.0f} {b[2]:.0f} 1')
            ts=[t for t in sorted(cross(a,b,*ln) for ln in lines if a not in ln) if 0.05<t<0.95]
            if ts: e=edge(max(40,ts[0]*l-160),a,b,350); w(f'until near {e[0]:.0f} 350 {e[2]:.0f} 90 90',f'press A {12 if len(ts)<2 else 25}','wait 6','until grounded == 1 60')
            lines.append((a,b))
        w.go(pads[k],60); w('stop','wait 6').shot('p%d'%n)
    w('wait 100','state').shot('q'); w(f'goto {c[0]:.0f} {c[2]:.0f} 60 200','stop','wait 10','press A 20','until star4 == 1 60','expect star4 == 1')
    save(name, w)
star5(4,'star_5_constellation',[0,2,4,1,3])

# ---- constellation_mistakes: a neighbour or a line that is walked through wipes everything
w=W('chart: mistakes wipe it'); w('boot slo 4','wait 90')
c=centre(CHART); pads=[(c[0]+p[0],c[1],c[2]+p[2]) for p in PADS]
w.tp((pads[0][0]*.7+c[0]*.3,370,pads[0][2]*.7+c[2]*.3)); w.go(pads[0],50); w('stop','wait 10','until obj bhvSloLightLine 0 near %d 356 %d 60 5'%(pads[0][0],pads[0][2]))
w.go((c[0]+P(6,800)[0],0,c[2]+P(6,800)[2])); w.go(pads[1],50); w('stop','wait 20','expect obj bhvSloLightLine 0 gone').shot('neighbour')
w.go(c,60); w.go(pads[2],50); w('stop','wait 10'); w.go(pads[4],50); w('stop','wait 10')
w.go((pads[2][0]*.5+pads[4][0]*.5+P(330+72*3,150)[0],0,pads[2][2]*.5+pads[4][2]*.5+P(330+72*3,150)[2]),50); w('expect obj bhvSloLightLine 1 exists','state'); w.go(c,60); w('wait 20','expect obj bhvSloLightLine 0 gone','expect star4 == 0').shot('smudged')
save('machine_constellation_mistakes', w)

# ---- star_7
w=W('100 coins'); w('boot slo 2','wait 90','expect star6 == 0'); p=P(15,2750); w.tp((p[0],20,p[2])); w('coins 99')
u=min((q for q in placed('bhvYellowCoin') if abs(q[1])<80),key=lambda q: math.hypot(q[0]-p[0],q[2]-p[2])); w.go((u[0],0,u[2]),30); w('wait 10','state','expect coins >= 100')
w('wait 120','state').shot('a'); w('objects bhvSpawnedStar','goto %d %d 40 100 0.6'%(u[0],u[2]),'press A 22','until star6 == 1 90','expect star6 == 1')
save('star_7_hundred_coins', w)

# ---- mobile. Yaw 200 at the start, 42 angle units a frame; the worlds are 120 degrees apart
MOB=lambda i,deg,r=150: "until obj bhvSloMobileWorld %d near %d 1550 %d %d 1400"%(i,P(deg,3700)[0],P(deg,3700)[2],r)
w=W('mobile: from the floating rock at the moon onto a small world, off at the lookout with the 1-up'); w('boot slo 4','wait 90','expect lives == 4')
q=rk("moon-mobile",0)[0]; w.tp(on(MOON,150,-500,1230),50); w.go(edge(560,q,centre(MOON),0),45); w('stop','wait 32'); w.jump(edge(340,q,centre(MOON),1100),q,r=150); w.floor(1230,1260).shot('a')
def leap(w,a,b,near=300):
    back=math.degrees(math.atan2(a[0]-b[0],a[-1]-b[-1]))
    return w(f'aim {b[0]:.0f} {b[-1]:.0f} 1','wait 5','press A 25','wait 10',f'until near {b[0]:.0f} {b[1]+100:.0f} {b[-1]:.0f} {near} 60',f'dir {back:.0f} 1','until grounded == 1 60','stop','wait 10','state')
w(MOB(0,223,100)); leap(w,q,P(232,3700,1550)).floor(1480,1600).shot('b')
l=centre(LOOKOUT); w(MOB(0,24)); leap(w,P(26,3700),(l[0],1350,l[2])).floor(1345,1355).shot('c')
w(f'goto {l[0]:.0f} {l[2]:.0f} 40 80','stop','wait 20','expect lives == 5')
save('machine_mobile', w)

# ---- ring and steps
w=W('toothed ring: rides Mario round, the steps lead to the hub'); w('boot slo 2','wait 90')
w('until obj bhvSloGearRing 0 yaw 60 0.1 900'); w.tp(P(100,1900,170)); w('wait 5').floor(149,151)
for k in (1,2,3):          # 30 degrees a step, Mario stands still on it
    q=P(100-30*k,1900,150); w(f'until near {q[0]:.0f} 150 {q[2]:.0f} 40 400')
w('state').floor(149,151).shot('a')
save('machine_ring', w)

# the steps turn with the ring: from the ring up to the hub, one hop in every rest at 0 degrees
w=W('steps on the toothed ring: a stair to the hub'); w('boot slo 2','wait 90')
REST='until obj bhvSloGearRing 0 yaw 0 0.1 900'; AWAY='until obj bhvSloGearRing 0 yaw 180 158 300'   # more than 22 degrees off
w(AWAY); w.tp(P(-48,1830,170)); w(REST,'wait 3')
hop(w,P(-42,1830,150),P(-20,1835,330),190,hold=14); w.floor(329,331)
for d,y in ((0,500),(20,660)):
    w(AWAY,REST,'wait 3',aim(d,1835),'wait 5','press A 16','wait 14','stop',*LAND); w(aim(d,1835),'wait 25','stop','wait 10').floor(y-1,y+1)
w(AWAY,REST,'wait 3',aim(20,1300),'wait 2','press A 16',*LAND).floor(799,801).shot('a')
save('machine_steps', w)

# ---- clock hand: carries Mario round, about 47 degrees in 8 seconds
w=W('the hand of the great clock pushes and carries'); w('boot slo 2','wait 90')
w('until obj bhvSloClockHand 0 yaw 350 1 2000'); w.tp(P(350,2700,110)); w('state').floor(70,80)
q=P(302,2700); w(f'until near {q[0]:.0f} 74 {q[2]:.0f} 160 280','state').floor(70,80).shot('a')
save('machine_clock_hand', w)

# ---- moonlets sink under Mario and come up again
w=W('a moonlet tires and recovers'); w('boot slo 2','wait 90')
q=rk("moon-crescent",1)[0]; w.tp((q[0]+60,q[1]+60,q[2])); w('until floory < %d 60'%(q[1]+30),'wait 30').floor(q[1]-70,q[1]+20).shot('a')
w('wait 230','state').floor(q[1]-370,q[1]-250).shot('b')
w.tp((q[0]+900,-900,q[2])); w('until obj bhvSloMoonlet any near %d %d %d 45 300'%q)
save('machine_moonlet', w)

# ---- meteors on the dial, act 3
w=W('meteors: a mark on the floor, then a hit for two wedges; who keeps running is safe'); w('boot slo 3','wait 90')
w.tp(P(95,2750,20)); w('expect hp == 8','until hp < 8 700','wait 20','state','expect hp == 6').shot('a')
w('wait 60'); w.tp(P(140,2750,20))
for d in range(150,520,10): w.go(P(d%360,2760),160)
w('state','expect hp >= 6')
save('machine_meteors', w)

# ---- comet: nobody on board -> it comes back to the dock; and it does not stop in acts 1 and 2
w=W('comet: leaves with Mario, returns without him; the far net leads back to the dock'); w('boot slo 3','wait 90')
d=centre(DOCK); k=comet_point(0); q=comet_point(s3-120); f=FAR["c"]; n=FAR_NET["c"]
w.tp((d[0]-150,1370,d[2]+150)); w.go(k,60); w('stop',f'until obj bhvSloComet 0 near {q[0]:.0f} {q[1]:.0f} {q[2]:.0f} 90 900')
w(f'dir {math.degrees(math.atan2(f[0]-q[0],f[2]-q[2])):.0f} 1','until floory < 1500 60','stop','until grounded == 1 200','stop','wait 20','state').floor(960,1125).shot('a')
w('until obj bhvSloComet 0 near %d %d %d 60 700'%k,'wait 40')
w(f'goto {n[0]} {n[2]} 60 300','stop','wait 130','state').floor(1345,1355).shot('b'); w(f'expect x > {d[0]-400:.0f}',f'expect z < {d[2]+400:.0f}')
save('warp_far_net_to_dock', w)
w=W('comet: races past the dock in act 1, the sign says so'); w('boot slo 1','wait 90')
w.tp((d[0]-150,1370,d[2]+150)); w('until obj bhvSloComet 0 near %d %d %d 80 2000'%k,'wait 30').shot('a'); w('objects bhvSloComet','state')
q=comet_point(1500); w('until obj bhvSloComet 0 near %d %d %d 200 30'%q)
save('machine_comet_act_1', w)

# ---- moon Goomba: it comes at Mario, he punches until it is gone; the helmet goes with it
w=W('a punch breaks the helmet of a moon Goomba'); w('boot slo 1','wait 60')
w.tp((-4746,1160,-3130)); w('expect obj bhvSloMoonGoomba 2 exists','aim -4746 -3340 0.3','wait 4','stop')
for _ in range(14): w('press B 2','wait 14')
w('expect obj bhvSloMoonGoomba 2 gone','expect obj bhvSloMoonGoomba 1 exists','state')
save('enemy_moon_goomba', w)

# ---- star chart, act 5: meteors as soon as the first line is there
w=W('meteors fall on the star chart while it is being drawn'); w('boot slo 5','wait 90')
c=centre(CHART); q=(c[0]+PADS[0][0],c[2]+PADS[0][2])
w.tp((c[0],370,c[2])); w('wait 200','expect obj bhvSloMeteorMark 0 gone'); w.go((q[0],0,q[1]),50); w('stop','until obj bhvSloMeteorMark 0 exists 300').shot('a')
save('machine_meteors_on_chart', w)


# ---- places where Mario once got stuck or lost, so that they stay repaired
w=W('inside the sun: walk from the steps against the lowest ledge, and into its other end: nobody disappears'); w('boot slo','wait 60','god on','warp slo 2 10','wait 20')
for r in (1500,1600,1700):          # the crack between step and ledge was here
    w.tp(P(146,r,180),240); w(aim(158,r),'wait 45','stop','wait 5').floor(159,161); w(aim(136,r-40),f'until near {P(136,r-40)[0]:.0f} 80 {P(136,r-40)[2]:.0f} 150 60','stop')
w.tp(P(146,1600,180),240); w(aim(158,1600),'wait 6','press A 12',*LAND).floor(229,231)
for r in (1550,1668,1800):
    w.tp(P(206,r,20),100); w(aim(190,r),'wait 45','stop','wait 5').floor(-5,40); w(aim(214,r-150),'wait 30','stop','wait 5','expect x < -560')
save('stuck_ledge_ends', w)

w=W('ice planet: stand on the crystals, slip between them, get away from all of them'); w('boot slo','wait 60','god on')
for d,r,_,t in CRYSTALS:
    p=on(ICE,*P(d,r)[::2]); w.tp((p[0],1500,p[2])); w('until grounded == 1 90','wait 10',f'expect near {p[0]:.0f} {300+t} {p[2]:.0f} 330','expect floory > 480')
    i=on(ICE,*P(d,r-330)[::2]); w(f'aim {i[0]:.0f} {i[2]:.0f} 1','wait 22','stop','until grounded == 1 300','wait 25','expect floory < 640','expect grounded == 1')      # 300: a Spindrift may twirl him away
save('stuck_ice_crystals', w)

w=W('the pond has a bottom: Mario stays on the great wheel below it'); w('boot slo','wait 60','god on')
w.tp((4250,WHEEL_Y+30,2300)); w('aim 4400 3000 1','until z > 2450 60','expect y < -900','until z > 2850 60','stop','expect y < -900','expect floory < -900')
w.tp((4700,WHEEL_Y+60,3050)); w('aim 4820 2400 1','until z < 2450 90','stop','expect y < -900')
m=centre(MOSS); w.tp((m[0],700,m[2])); w('wait 60','expect y < 290','expect y > 0','expect cammode == 8')      # and up there one still swims
save('pond_from_below', w)

w=W('launch stars: from the great wheel back up to the dial'); w('boot slo','wait 60','expect hp == 8')
for a0,r0,a1,r1 in LAUNCH:
    g=P(a1,r1); w.tp(P(a0+3,r0+130,WHEEL_Y+20)); w('wait 10',f'aim {P(a0,r0)[0]:.0f} {P(a0,r0)[2]:.0f} 0.8','until vy > 40 60','stop','until grounded == 1 120','wait 10','state').floor(-5,5); w(f'expect near {g[0]:.0f} 0 {g[2]:.0f} 330','expect hp == 8','wait 60')
save('machine_launch_stars', w)

# the desert planet: the box over the middle mesa, the launch star on the tall one
bx,bz,_,by=MESAS[1]; tx,tz,_,ty=MESAS[2]; box=on(DESERT,bx,bz); tall=on(DESERT,tx,tz)
up=on(DESERT,bx+60,bz-60,by); goal=on(DESERT,tx,tz,ty)
def onto_star(w):                   # from the middle mesa onto the star on the tall one
    w.go((up[0],0,up[2]),40); back=math.degrees(math.atan2(up[0]-goal[0],up[2]-goal[2]))
    return w('stop','wait 32',f'aim {goal[0]:.0f} {goal[2]:.0f} 1','wait 3','press A 24',f'until near {goal[0]:.0f} {ty+200} {goal[2]:.0f} 260 90',f'dir {back:.0f} 1','wait 7','stop','until floory == %d 60'%ty,f'aim {goal[0]:.0f} {goal[2]:.0f} 0.4','until vy > 30 90','stop')
w=W('ten coins over the middle mesa; the launch star on the tall mesa throws to the star chart'); w('boot slo 2','wait 60','expect hp == 8')
w.tp((box[0],by+20,box[2]),120); w('expect obj bhvExclamationBox 0 exists','press A 14','wait 60','until coins >= 5 200','state')
onto_star(w); w('until grounded == 1 120','wait 10','state').floor(349,356); w('expect hp == 8')
save('machine_launch_star_to_chart', w)

w=W('act 5: wings at the foot of the mesas, up with them and off the launch star round the sun'); w('boot slo 5','wait 60','expect hp == 8')
c=[p for p in placed('bhvExclamationBox') if p[1]==800][0]; w.tp((c[0],600,c[2]),120); w('wait 10','press A 25','until obj bhvWingCap 0 exists 40','wait 45','dir 120 0.7','until obj bhvWingCap 0 gone 90','stop')
w.tp((up[0],by+20,up[2])); onto_star(w); w('stick 0 0','until y > 1500 60','until vy < 3 90','wait 10','state','expect action == 153')      # flying
save('secret_wing_cap', w)

w=W('the camera shows Mario: on the edge of the lava, on the deck of the heart, under the planets'); w('boot slo','wait 60','god on','warp slo 2 10','wait 20')
for d in (0,90,180,270):            # by the pool it looks outwards from the middle, on the deck from outside at the heart
    p=P(d,740,20); w.tp(p,d); w('wait 45','expect cammode == 2',f'expect camy > 200'); q=P(d,-240,340); w(f'until near {p[0]:.0f} 15 {p[2]:.0f} 400 5')
    axis,sign=('z',1) if d in (0,180) else ('x',1); k=-1 if d in (0,90) else 1; w(f"expect cam{axis} {'<' if k<0 else '>'} {k*100}")
for d in (0,90,180,270):
    w.tp(P(d,640,2000),d); w('wait 70','expect cammode == 1'); axis='z' if d in (0,180) else 'x'; k=1 if d in (0,90) else -1; w(f"expect cam{axis} {'>' if k>0 else '<'} {k*1300}")
w('warp slo 1 10','wait 20')
w.tp((483,20,2861)); w('wait 60'); w.go((0,3000),60); w('stop','wait 50','state','expect camy > 480','expect camz > 3800')      # in front of the grand stairs: over them, not under
for n_,q,r0,y0 in (('ringed',RINGED,-800,760),('desert',DESERT,-850,560),('moss',MOSS,-850,300)):    # it used to stay above the planet
    s_=on(q,430 if q is not DESERT else -300,r0,y0); e=on(q,430 if q is not DESERT else -300,-1900); w.tp(s_); w(f'aim {e[0]:.0f} {e[2]:.0f} 0.7','until floory < -500 120','stop','until grounded == 1 160','wait 40',f'echo {n_}','state','expect camy < 0')
save('camera', w)

w=W('beyond the outer net the sun pulls Mario back'); w('boot slo','wait 60','expect hp == 8')
p=on(ICE,0,1000,360); w.tp(on(ICE,0,520,520),180); w('dir 180 1','until z < -6200 60','press A 25','until z < -7000 90','until grounded == 1 300','stop','wait 30','state','expect floory > -1200','expect floory < -900','expect hp >= 5')
p=P(20,7900,-600); w.tp(p,20); w('until grounded == 1 200','wait 20','state','expect floory > -1200','expect hp >= 5')
p=P(30,2000,300); w.tp(P(90,1900,WHEEL_Y+300)); w('until grounded == 1 100','wait 20','expect floory > -1200')      # between the catwalks
for d,r in ((15,3095),(195,3112),(35,804)):                      # and dropped exactly on the seams of the nets, then across them
    w.tp(P(d,r,WHEEL_Y+500),d); w('until grounded == 1 100','wait 10','expect floory > -1200'); w.tp(P(d,r-250 if r>1000 else 1050,WHEEL_Y+100),d); w(f'dir {d if r>1000 else d+180} 1','wait 60','stop','wait 15','state','expect floory > -1120','expect floory < -900')
save('outer_net', w)

# ---- off the edge in every direction: from the secret planet, from the comet, from below the nets
MOVES={'jump':['press A 25'],'long jump':['hold Z','wait 2','press A 5','wait 6','release Z'],'walk':[]}
HOME=('until grounded == 1 300','wait 5','state','expect y > -1200','expect hp == 8','expect lives >= 4')      # there is a 1-up on the secret planet
w=W('off the secret planet: walk, jump and long jump in twelve directions, the sun always brings him back'); w('boot slo 1','wait 50'); b=B612['c']
for kind,move in MOVES.items():
    for d in range(0,360,30):
        s_,u,e=P(d+180,150),P(d,2500),P(d,300); w(f'echo {kind} {d}'); w.tp((b[0]+s_[0],b[1]+40,b[2]+s_[2]))
        w(f'aim {b[0]+u[0]:.0f} {b[2]+u[2]:.0f} 1','wait 19',*move,'wait 40','stop',*HOME)
save('overboard_secret_planet', w)

w=W('off the comet, outwards, all along its way'); path,step=comet_path(); d=centre(DOCK); k=comet_point(0)
ref=(1854,1597,-5544); i0=min(range(len(path)),key=lambda j:math.dist(path[j][:3],ref))
for t,kind in ((60,'jump'),(210,'long jump'),(285,'jump'),(435,'long jump'),(585,'jump'),(660,'long jump'),(735,'jump'),(885,'jump'),(960,'long jump'),(1110,'jump')):
    at_=i0*step
    for _ in range(t): at_+=path[int(at_/step)%len(path)][3]
    q=path[int(at_/step)%len(path)]
    w('boot slo 3','wait 50',f'echo {kind} at {t}'); w.tp((d[0]-150,1370,d[2]+150)); w.go(k,60); w('stop','until obj bhvSloComet 0 near %d %d %d 60 400'%ref,f'wait {t}')
    w(f'aim {q[0]*3:.0f} {q[2]*3:.0f} 1','wait 7',*MOVES[kind],'wait 60','stop',*HOME)
save('overboard_comet', w)

w=W('below the nets there is nothing: the sun lifts Mario up through them, also when he dives down there with wings'); w('boot slo 5','wait 60')
for d in range(0,360,45): p=P(d,7500); w(f'echo below {d}',f'tp {p[0]:.0f} -1500 {p[2]:.0f}',*HOME)
for r in (1000,3000,5000): w(f'echo below r {r}',f'tp {r} -1500 0',*HOME)
w('echo dive','cap wing 3000','tp 7600 -500 0 180','wait 1','action 0x10880899','vel 40','stick 0 80','until y < -1500 100','stop','wait 40',*HOME)
save('overboard_below_the_nets', w)

# ---- wings: every launch star is a runway; nobody touches the stick for ten seconds
w=W('with wings on: high up and past the sun from every launch star, still flying after 300 frames')
for i,(a0,r0,_,_) in enumerate(LAUNCH):
    p=P(a0,r0); w('boot slo 5','wait 60',f'echo wheel {i}','cap wing 3000'); w.tp(P(a0,r0-300,WHEEL_Y+20)); w(f'aim {p[0]:.0f} {p[2]:.0f} 0.8','until vy > 40 80','stick 0 0','until action == 153 60','expect y > 1800','wait 300','state','expect action == 153','expect y > 1000','expect hp == 8')
save('wing_flights', w)

# ---- the launch star on the hub: a short cut to the crown for who has its star
w=W('hub to crown with a launch star, only when star 1 is there'); w('boot slo 6','wait 60','expect hp == 8','expect obj bhvSloLaunchStar 4 gone','star 0','warp slo 1 11','wait 40','expect obj bhvSloLaunchStar 4 exists','state').floor(HUB_Y-1,HUB_Y+1)
p=P(*LAUNCH_HUB[0]); w.go(P(LAUNCH_HUB[0][0]+12,LAUNCH_HUB[0][1]),60); w(f'aim {p[0]:.0f} {p[2]:.0f} 0.8','until vy > 40 80','stop','until grounded == 1 150','wait 30','state').floor(CROWN_Y-1,CROWN_Y+1); w('expect hp == 8').shot('a')
w('aim 0 0 1','until area == 2 100','stop','wait 20','expect area == 2')
save('machine_launch_star_to_crown', w)

# ---- the hundredth coin on the comet: the star waits at the dock
d=centre(DOCK); k=comet_point(0)
w=W('100th coin on the comet: its star appears at the dock, where the comet stops'); w('boot slo 3','wait 50','expect star6 == 0'); w.tp((d[0]-150,1370,d[2]+150)); w('coins 99'); w.go(k,60); w('stop','until coins >= 100 900','wait 100','state')
w(f'until obj bhvSpawnedStarNoLevelExit 0 near {d[0]:.0f} {d[1]+249:.0f} {d[2]:.0f} 60 5','until obj bhvSloComet 0 near %d %d %d 60 1900'%k,'wait 20').shot('a')
w.go((d[0],0,d[2]),110); w('stop','wait 25',f'aim {d[0]:.0f} {d[2]:.0f} 0.5','press A 22','until star6 == 1 60','state','expect star6 == 1')
save('star_7_on_the_comet', w)

# ---- three more views
w=W('views: the heart on arrival, over the ramp to Mario behind it, over the pistons'); w('boot slo 2','wait 60','god on')
w.tp((-330,CROWN_Y+20,330)); w('aim 0 0 1','until area == 2 200','stop','until grounded == 1 200','wait 5','state','expect camy > 1500').shot('heart'); w('until camy < 500 160','wait 40','state','expect camz > -400','expect camy < 400').shot('then')
p=P(359,1640,1080); w.tp(p); w('wait 60','state','expect camy > 1350','expect y > 780').shot('piston')
w('warp slo 1 10','wait 20'); w.tp((3653,-1060,821),90); w.go((4000,0,450),60); w.go((4250,0,250),40,200); w('stop','wait 70','state','expect camy > -500').shot('ramp')
save('camera_views', w)
