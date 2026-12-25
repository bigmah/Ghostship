"""Writes act_1.txt ... act_6.txt: one complete pass per act, from the balcony to the star, without god mode and without a teleport.
It takes parts of the tests of routes.py and writes those again:  python3 expansion/levels/slo/tests/acts.py"""
from routes import *            # writes the other tests again on the way
def calm(w,p):             # brakes in time, then stands there
    w.go(p,240); w('stop','wait 24',f'goto {p[0]:.0f} {p[-1]:.0f} 35 200 0.35','stop','wait 32')
def balcony_to_ringed(w):      # as in full1 of the second critic
    w.go((0,0,5000)); w.go((0,0,3400)); w.go(P(5,2800))
    for d in (20,35,50,60): w.go(P(d,2750),120)
    w.go(P(60,3500)); w.go(P(60,4250)); w.go(on(MOSS,-100,-900)); 
    c=centre(MOSS); rock,R=rk("moss-ringed",0)
    calm(w,edge(740,c,rock,0)); w.jump(edge(990,c,rock,150),rock,r=100); w.shot('rock').floor(290,310)
    p=nearest(rock,2045,ARCS_B); t=ringp(p,2100); calm(w,edge(0,rock,t,300)); w.jump(edge(270,rock,t,300),t); w.shot('ring').floor(t[1]-90,t[1]+90); return p
def ring_to_planet(w,p):
    q=min((abs((a-p+180)%360-180),a) for a in range(360) if any(lo+6<=a<=hi-6 for lo,hi in ARCS_A))[1]
    t2=ringp(q,1460); w.jump(ringp(p,1900),t2,hold=9); w.floor(t2[1]-90,t2[1]+90)
    calm(w,ringp(q,1560)); t3=on(RINGED,*P(q,800)[::2],700); w.jump(ringp(q,1310),t3,r=115); w.floor(695,705)
def to_hub(w):
    w.go(on(RINGED,-640,-480),100); w.go(on(RINGED,0,-800),80); w.go(P(120,4000)); w.go(P(120,2500)); w.go(P(120,1350)); w('state').floor(795,805)
def lines(test,first,last=None):     # part of one of the tests in the folder
    s=[l for l in open(f'{HERE}/{test}.txt').read().split('\n')]
    i=[k for k,l in enumerate(s) if l.startswith(first)][0]; e=len(s) if last is None else [k for k,l in enumerate(s) if l.startswith(last) and k>i][0]
    return [l for l in s[i:e] if l not in ('exit','')]
def steady(w,L,skip=''):           # stands still before every run-up
    for l in L:
        if re.match(r'goto \S+ \S+ 45 260$',l) and l!=skip: calm(w,tuple(map(float,l.split()[1:3])))
        else: w(l.replace(' 70 110',' 105 110').replace(' 60 110',' 95 110'))
# ---- act 1
w=W('act 1'); w('boot slo 1','wait 110'); p=balcony_to_ringed(w); ring_to_planet(w,p); to_hub(w); a0,y0=RAYS[0]
for d in (150,180,210,240,270): w.go(P(d,1230),120)
calm(w,P(a0-34,1220)); steady(w,lines('star_1_crown','aim')); save('act_1', w)
# ---- act 2
w=W('act 2'); w('boot slo 2','wait 110','goto 0 6000 60 300','goto -627 6100 40 200','stop','wait 100','state').shot('a')
w.go(on(MOON,-700,140)); w.go(on(MOON,-1000,230)); L=lines('star_2_crescent','goto %d %d'%tuple(round(v) for v in on(MOON,-1000,230)[::2])); calm(w,tuple(map(float,L[1].split()[1:3]))); w(*L[2:]); save('act_2', w)
# ---- act 3
w=W('act 3'); w('boot slo 3','wait 110'); p=balcony_to_ringed(w); ring_to_planet(w,p); w.go(on(RINGED,-640,-480),100); w.go(on(RINGED,-800,-100),80)
w(*lines('rings_to_comet_dock','goto')); d=centre(DOCK); k=comet_point(0); w('state').shot('dock'); w('until obj bhvSloComet 0 near %d %d %d 60 1500'%k); w(*lines('star_3_comet','goto')); w('state').shot('z'); save('act_3', w)
# ---- act 4
w=W('act 4'); w('boot slo 4','wait 110'); p=balcony_to_ringed(w); w('stop','wait 20')
for f in range(int(p),244,-8): w.go(ringp(f,2050),80)
calm(w,ringp(243,2050)); hop(w,ringp(243,2050),ringp(207,2050),250,r=90); w('state')
for f in (195,183,170,156): w.go(ringp(f,2050),70)
w('stop','wait 24')
s=lines('star_4_red_coins','tp')[1:]; i=[k_ for k_,l in enumerate(s) if l.startswith('tp')][0]
steady(w,s[:i],'goto %d %d 45 260'%tuple(round(v) for v in ringp(14,1425)[::2])); w.go(ringp(270,1560),60); w('stop','wait 12'); w.jump(ringp(270,1310),on(RINGED,*P(270,800)[::2],700),r=115); w.floor(695,705); w.go(on(RINGED,-640,-480),100); w.go(on(RINGED,-800,-100),80)
c=centre(RINGED); w.go(on(RINGED,-800,110),60); w.jump(on(RINGED,-640,90,700),on(RINGED,-400,60,960),brake=False); w.floor(955,965)
w.go(on(RINGED,-470,60),50); w.jump(on(RINGED,-390,50,960),on(RINGED,-150,20,1220),hold=26,brake=False); w.floor(1215,1225)
w('expect star3 == 0',f'aim {c[0]:.0f} {c[2]:.0f} 0.6','wait 6','press A 20','until star3 == 1 90','expect star3 == 1','state').shot('z'); save('act_4', w)
# ---- act 5
w=W('act 5'); w('boot slo 5','wait 90')
b=BALCONY["c"]; c=centre(CHART); u=((b[0]-c[0]),(b[2]-c[2])); l=math.hypot(*u); u=(u[0]/l,u[1]/l)
w('goto -300 6000 80 200'); w.go((c[0]+u[0]*(l-1050),0,c[2]+u[1]*(l-1050))); w('state').shot('a'); w.go((c[0]+u[0]*1500,0,c[2]+u[1]*1500)); w.go((c[0]+u[0]*850,0,c[2]+u[1]*850)); w('stop','wait 20')
w.go((c[0]+500,0,c[2]+190)); w.go((c[0],0,c[2]+90)); w('state').shot('b')      # around the switch at the foot of the stairs: whoever steps on it starts there
pads=[(c[0]+p[0],c[1],c[2]+p[2]) for p in PADS]; drawn=[]
def cross(a,b,p,q):
    rx,rz=b[0]-a[0],b[2]-a[2]; sx,sz=q[0]-p[0],q[2]-p[2]; d=rx*sz-rz*sx
    return ((p[0]-a[0])*sz-(p[2]-a[2])*sx)/d
for n,k in enumerate([0,2,4,1,3]):
    if n:
        a,b_=pads[[0,2,4,1,3][n-1]],pads[k]; L=math.dist(a,b_)
        w('stop','wait 24',f'aim {b_[0]:.0f} {b_[2]:.0f} 1')
        ts=[t for t in sorted(cross(a,b_,*ln) for ln in drawn if a not in ln) if 0.05<t<0.95]
        if ts: e=edge(max(40,ts[0]*L-160),a,b_,350); w(f'until near {e[0]:.0f} 350 {e[2]:.0f} 90 90',f'press A {12 if len(ts)<2 else 25}','wait 6','until grounded == 1 60')
        drawn.append((a,b_))
    w.go(pads[k],60); w('stop','wait 6','state').shot('p%d'%n)
w('wait 100','state').shot('q'); w(f'goto {c[0]:.0f} {c[2]:.0f} 60 200','stop','wait 10','press A 20','until star4 == 1 60','expect star4 == 1')
save('act_5', w)
# ---- act 6
w=W('act 6'); w('boot slo 6','wait 60','star 0','warp slo 1 10','wait 110')
p=balcony_to_ringed(w); ring_to_planet(w,p); to_hub(w)
for d in (90,60,30,8,LAUNCH_HUB[0][0]+12): w.go(P(d,1240),100)
p=P(*LAUNCH_HUB[0]); w(f'aim {p[0]:.0f} {p[2]:.0f} 0.8','until vy > 40 80','stop','until grounded == 1 150','wait 30','state').floor(CROWN_Y-1,CROWN_Y+1).shot('crown')
w(*lines('star_6_full_climb','aim')); w('state').shot('z'); save('act_6', w)
