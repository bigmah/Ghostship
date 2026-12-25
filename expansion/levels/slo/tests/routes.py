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
t2=ringp(q,1460); w.jump(ringp(p,1900),t2); w.shot('c').floor(t2[1]-90,t2[1]+90)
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
a,y=RAYS[11]; w.go(P(a,1180),50); w.jump(P(a,960,y),P(a,470,CROWN_Y),r=70); w.floor(CROWN_Y-5,CROWN_Y+5); w.shot('s')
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
w.go(on(MOON,520,-350)); w.go(on(MOON,0,-60)); w('state').shot('f')
ks=[rk("moon-crescent",i) for i in range(3)]; w.go(on(MOON,-700,140)); w.go(on(MOON,-1000,230)); 
w.go(edge(1050,m,ks[0][0],0),60); w.jump(edge(1190,m,ks[0][0],1000),ks[0][0]); w.shot('g').floor(1139,1175)
for i in (0,1):
    p,q=ks[i][0],ks[i+1][0]; w.go(edge(-110,p,q,0),45); w('stop','wait 32'); w.jump(edge(150,p,q,p[1]),q,r=120); w.floor(q[1]-2,q[1]+35)
w.shot('h'); q=ks[2][0]; e=centre(CRESCENT); stand(w,(q[0],'here',q[2]),e,24); w.shot('i').floor(1675,1685)
save('ice_moon_crescent', w)

# ---- ice_chute
w=W('ice chute'); w('boot slo','wait 90','god on')
w.tp(on(ICE,-100,-130,530)); w('dir 20 1','until z > -4700 160','dir 0 1','state').shot('0'); w('until z > -3300 260','state').shot('a'); w('stop','wait 70','state').floor(-5,5).shot('b')
save('ice_chute', w)

# ---- warp_telescope_to_moon
w=W('desert, chart, stairs, balcony, telescope, fading warp'); w('boot slo','wait 90','god on')
w.tp(P(300,2900,10)); w.go(P(300,3700)); w.go(on(DESERT,0,-900)); w('state').shot('a').floor(445,480)
w.go(on(DESERT,0,-300)); w('state').shot('b')
w.go(on(DESERT,-560,-170),70); w('state'); a_=on(DESERT,-430,180,640); b_=on(DESERT,-120,520,830); c_=on(DESERT,380,420,1030)
stand(w,on(DESERT,-590,-170,510),a_,20,near=0); w.shot('c').floor(635,645)
stand(w,on(DESERT,-440,170,640),b_,24); w.floor(825,835)
stand(w,on(DESERT,-60,500,830),c_,28); w.floor(1025,1035).shot('d')
w.tp(P(330,2900,10)); w.go(P(330,3900)); w.go(P(330,4600)).floor(349,356); c=centre(CHART); w.go((c[0]+200,0,c[2]+300)); w('state').shot('e')
b=BALCONY["c"]; u=((b[0]-c[0]),(b[2]-c[2])); l=math.hypot(*u); u=(u[0]/l,u[1]/l)
w.go((c[0]+u[0]*850,0,c[2]+u[1]*850)); w.go((c[0]+u[0]*1500,0,c[2]+u[1]*1500)); w.shot('f'); w.go((c[0]+u[0]*(l-900),0,c[2]+u[1]*(l-900))); w('state').floor(799,850).shot('g')
w('stop','wait 10','goto -980 6010 50 200','goto -757 6250 40 200','stop','wait 100','state').shot('h'); w('expect y > 1100')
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

# ---- core_climb_1
w=W('crown > into the sun > climb > heart'); w('boot slo','wait 90','god on')
w.tp((-330,CROWN_Y+20,330)); w('aim 0 0 1','until area == 2 200','stop','until grounded == 1 200','wait 20','state').shot('a'); w('expect area == 2')
R=1660; F=dict(brake=False)
hop(w,P(120,1650,0),P(143,1660,160),340,hold=20,**F); w.floor(159,161)
hop(w,P(141,1640,160),P(160,1660,230),90,r=110,**F); w.floor(229,231).shot('b')
hop(w,P(184,R,230),P(219,R,440),250); w.floor(439,441)
hop(w,P(232,R,440),P(273,1500,620),260); w.floor(619,650).shot('c')
hop(w,P(264,1500,620),P(306,1640,800),420); w.floor(799,801)
hop(w,P(322,R,800),P(347,1640,900),240,hold=12); w.floor(899,901).shot('d')
hop(w,P(345,1640,900),P(359,1640,1000),110,r=90,hold=8,**F); w.floor(999,1001)
save('core_climb_1', w)

# ---- core_climb_2
w=W('piston > catwalk > heart'); w('boot slo','wait 90','god on')
R=1660; F=dict(brake=False)
w('warp slo 2 10','wait 20'); w.tp(P(356,1640,1020))
hop(w,P(357,1640,1000),P(12,1640,1060),60,hold=6); w.floor(1059,1061)
hop(w,P(10,1640,1060),P(38,1650,1130),170); w.floor(1129,1131).shot('e')
w.go(P(66,1690)); 
for a in (78,90,102,114): w.go(P(a,1690),60)
w.go(P(124,1650)); w('state').floor(1329,1331).shot('f')
hop(w,P(136,1650,1330),P(179,1490,1510),300); w.floor(1509,1540)
hop(w,P(170,1490,1510),P(214,1600,1690),430); w.floor(1689,1691).shot('g')
w.go(P(227,1600)); w.go(P(227,1200)); w.go(P(227,560)); w('state').floor(1979,1981).shot('h')
w('stop')
save('core_climb_2', w)

# ---- warp_out_of_the_sun
w=W('deck > cogs > heart cap, exit funnel'); w('boot slo','wait 90','god on','warp slo 2 10','wait 20'); D=1980; F=dict(brake=False)
w.tp(P(290,640,D+20)); hop(w,P(345,590,D),P(40,575,D+170),110); w('state').floor(D+169,D+171)
hop(w,P(36,575,D+170),P(100,575,D+330),130,hold=22); w.floor(D+329,D+331)
hop(w,P(96,575,D+330),P(160,560,D+480),130,hold=22); w.floor(D+479,D+481)
hop(w,P(160,600,D+480),(0,2610,0),110,hold=22); w.floor(2609,2611).shot('i')
w('aim 1200 1200 1','until floory < 100 100','until grounded == 1 100','stop','wait 30','state').shot('j')
w.go(P(20,1350)); w.shot('k'); w(f'aim {P(0,1500)[0]:.0f} {P(0,1500)[2]:.0f} 1','until area == 1 120','stop','wait 60','state').shot('l'); w('expect area == 1').floor(799,801)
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
w('wait 10','objects bhvRedCoin','state','expect coins == 19').shot('b')
save('red_coins', w)

# ---- secret_planet
w=W('B-612'); w('boot slo','wait 60','god on')
m=centre(MOSS); b=B612["c"]
w.tp(edge(560,m,b,420)); e=edge(1000,m,b,150); a=edge(700,m,b,0)
w('state',f'aim {b[0]:.0f} {b[2]:.0f} 1',f'until near {e[0]:.0f} 150 {e[2]:.0f} 45 90','hold Z','wait 1','press A 6','wait 6','release Z','until x > 6330 60','dir 220 1','until grounded == 1 60','stop','wait 10','state').floor(235,340).shot('c')
save('secret_planet', w)

# ---- warp_moon_to_telescope_and_net
c=[p for p in placed('bhvFadingWarp') if p[2]<0][0]
w=W('fading warp: big crater on the moon back to the telescope'); w('boot slo','wait 90')
m=on(MOON,0,-700,1150); w.tp(m); w('state'); w.go((c[0]*.4+m[0]*.6,0,c[2]*.4+m[2]*.6),60); w('stop','wait 25',f'goto {c[0]} {c[2]} 45 200 0.45','stop','wait 110','state','expect z > 5500','expect y < 1000').shot('a')
# a fall from the dial into the net, no god mode
w('expect hp == 8'); w.tp(P(262,2480,20)); w('dir 262 1','wait 13','press A 25','until floory < -500 120','until grounded == 1 150','stop','wait 30','state','expect floory > -1100','expect hp >= 5').shot('b')
save('warp_moon_to_telescope_and_net', w)

# ---- one_ups
w=W('1-ups, without god mode: the lives counter has to go up'); w('boot slo','wait 90','state','expect lives == 4')
dx,dz=0.1204,-0.9927
pt=lambda l,y=0:(-690+dx*l*0.9455,800+420+l*0.3256+y,5690+dz*l*0.9455)
# telescope: stool, barrel, tip
w.tp((-1080,820,6110)); w('aim -915 6085 1','wait 6','press A 8','wait 12','until grounded == 1 60','stop','wait 10','state').shot('s')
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
w=W('every sign: read with B'); w[:]=[w[0],'boot slo','wait 60','god on']
for x,y,z,yaw,d in placed('SIGNPOST'):
    w(f"warp slo {2 if d=='DIALOG_236' else 1} 10",'wait 20',f'echo {d}')
    a=math.radians(yaw); w(f'tp {x+130*math.sin(a):.0f} {y+20} {z+130*math.cos(a):.0f} {yaw+180}','wait 25','expect action != 264','press B 3','wait 35','expect action == 264')
    for _ in range(3): w('press A 3','wait 30')
    w('wait 10')
save('signs', w)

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
