"""python3 floors.py 1 2 - simulates the game's find_floor over areas 1 and 2 and lists (x, z, floor found, higher floor hidden by it)."""
import re, sys, collections, pathlib
s=open(pathlib.Path(__file__).parents[3] / 'levels/mnc/mnc_assets.inc.c').read()
for area in sys.argv[1:]:
    i=s.index(f'mnc_area_{area}_collision[]'); q=s[i:s.index('COL_END',i)]
    V=[tuple(map(int,m)) for m in re.findall(r'COL_VERTEX\((-?\d+), (-?\d+), (-?\d+)\)',q)]
    F=[]
    for k,t in enumerate(re.findall(r'COL_TRI(?:_SPECIAL)?\((\d+), (\d+), (\d+)',q)):
        a,b,c=(V[int(j)] for j in t)
        u=[b[j]-a[j] for j in range(3)]; w=[c[j]-a[j] for j in range(3)]
        n=(u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]); l=sum(x*x for x in n)**.5
        if l and n[1]/l>0.01: F.append((-a[1],k,a,b,c,n))
    F.sort(key=lambda f:f[:2])
    cells=collections.defaultdict(list)
    for f in F:
        xs=[p[0] for p in f[2:5]]; zs=[p[2] for p in f[2:5]]
        for cx in range((min(xs)-1)//256,(max(xs)+1)//256+1):
            for cz in range((min(zs)-1)//256,(max(zs)+1)//256+1): cells[cx,cz].append(f)
    bad=[]
    for (cx,cz),fs in cells.items():
        for ix in range(8):
            for iz in range(8):
                x,z=cx*256+ix*32+16,cz*256+iz*32+16
                hs=[]
                for f in fs:
                    a,b,c,n=f[2:]
                    if (a[2]-z)*(b[0]-a[0])-(a[0]-x)*(b[2]-a[2])<0 or (b[2]-z)*(c[0]-b[0])-(b[0]-x)*(c[2]-b[2])<0 or (c[2]-z)*(a[0]-c[0])-(c[0]-x)*(a[2]-c[2])<0: continue
                    hs.append((-(x*n[0]+z*n[2]-(a[0]*n[0]+a[1]*n[1]+a[2]*n[2]))/n[1],f))
                for i,(h,f) in enumerate(hs):
                    if any(h2>h+20 for h2,_ in hs[i+1:]):
                        j=max(h2 for h2,_ in hs[i+1:])
                        bad.append((x,z,round(h),round(j)))
    print('area',area,len(bad)); g=collections.defaultdict(list)
    for x,z,h,j in bad: g[round(x,-3),round(z,-3)].append((x,z,h,j))
    for k,v in sorted(g.items()): print('  ',k,len(v),v[:4])
