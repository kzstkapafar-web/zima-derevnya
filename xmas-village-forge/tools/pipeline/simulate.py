# same algorithm as Installer.java, run on synthetic rolling snowy terrain with a forest
from paths import *
import pickle, math, random, statistics
from collections import deque
M=pickle.load(open(WORK/'final.pkl','rb')); G0=M['G']; H0=M['H']; ENTS0=M['ENTS']
R=random.Random(9)
minx=min(k[0] for k in G0); minz=min(k[2] for k in G0)
mask={(x-minx,z-minz):h for (x,z),h in H0.items()}
W=max(c[0] for c in mask)+1; D=max(c[1] for c in mask)+1
RING=14; BASEH=3
dist={c:0 for c in mask}; edge=dict(mask); q=deque(mask)
while q:
    c=q.popleft()
    for a in(-1,0,1):
        for b in(-1,0,1):
            n=(c[0]+a,c[1]+b)
            if n in dist or dist[c]+1>RING: continue
            dist[n]=dist[c]+1; edge[n]=edge[c]; q.append(n)
def _h(i,j,s):
    n=(i*374761393+j*668265263+s*1442695041)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535
def noise(x,z,sc,s):
    x/=sc; z/=sc; i,j=math.floor(x),math.floor(z); a,b=x-i,z-j; a,b=a*a*(3-2*a),b*b*(3-2*b)
    return (_h(i,j,s)*(1-a)+_h(i+1,j,s)*a)*(1-b)+(_h(i,j+1,s)*(1-a)+_h(i+1,j+1,s)*a)*b
PADX,PADZ=70,70
def nat(x,z): return 70+round(20*(noise(x,z,64,1)-.5)+6*(noise(x,z,21,2)-.5)+1.5*(noise(x,z,7,3)-.5))
# choose the base level like the Java code: median of an 9x9 sample grid over the footprint
hs=sorted(nat(W//2+i*W//8,D//2+j*D//8) for i in range(-4,5) for j in range(-4,5)); L=hs[40]
oy=L-BASEH
S={}                                    # final world states
def tree(x,z,top):
    h=R.randint(8,13)
    for y in range(1,h): S[x,top+y,z]='spruce_log[axis=y]'
    for y in range(3,h+2):
        r=3.2*(1-(y-3)/(h-1))+(.6 if y%2 else 0)
        for a in range(-4,5):
            for b in range(-4,5):
                if math.hypot(a,b)<=r and (x+a,top+y,z+b) not in S: S[x+a,top+y,z+b]='spruce_leaves[persistent=true]'
trees=[]
region=[(x,z) for x in range(-PADX,W+PADX) for z in range(-PADZ,D+PADZ)]
tops={}
for (x,z) in region:
    n=nat(x,z)
    if (x,z) in dist:
        d=dist[x,z]; inside=d==0; ys=oy+(mask[x,z] if inside else edge[x,z])
        target=ys if inside else round(ys+(n-ys)*(d/(RING+1)))
    else: target=n; inside=False
    tops[x,z]=(target,n,inside,(x,z) in dist)
def col(x,z,low):
    target,n,inside,adapted=tops[x,z]
    for y in range(low,target-2): S[x,y,z]='stone'
    for y in range(target-2,target): S[x,y,z]='dirt'
    if not inside:
        S[x,target,z]='grass_block[snowy=true]'; S[x,target+1,z]='snow[layers=1]'
for (x,z) in region:
    target=tops[x,z][0]; low=min([tops.get((x+a,z+b),(target,))[0] for a,b in((1,0),(-1,0),(0,1),(0,-1))]+[target])-1
    col(x,z,low)
for (x,z) in region:
    if (x,z) not in dist and noise(x,z,17,5)>.5 and R.random()<.035 and min(x%1+0,1)>=0:
        if all(((x+a,z+b) not in dist) for a in(-3,0,3) for b in(-3,0,3)): tree(x,z,tops[x,z][0])
natural=dict(S)
# structure blocks, shifted into the world
for (x,y,z),s in G0.items():
    S[x-minx,y+oy,z-minz]=s
ENTS=[dict(e,pos=(e['pos'][0]-minx,e['pos'][1]+oy,e['pos'][2]-minz)) for e in ENTS0]
base_pk=dict(OWN={},BE={},H={},SPAWN=(0,0,0),LAUNCHERS=[],CLASH=[],DOORS=[],SHOPS=[],REMOVED={},path=set(),river=set(),lake=set(),KEEP=set(),STREETS={})
pickle.dump(dict(base_pk,G=S,ENTS=ENTS),open(WORK/'sim.pkl','wb'))
pickle.dump(dict(base_pk,G=natural,ENTS=[]),open(WORK/'sim_before.pkl','wb'))
heights=[tops[c][0] for c in mask]; 
print('base level',L,'natural height spread inside footprint',min(nat(*c) for c in mask),max(nat(*c) for c in mask),'| cut/fill max',max(abs(tops[c][0]-nat(*c)) for c in mask))
steps=[abs(tops[(x,z)][0]-tops[(x+1,z)][0]) for (x,z) in dist if (x+1,z) in tops]+[abs(tops[(x,z)][0]-tops[(x,z+1)][0]) for (x,z) in dist if (x,z+1) in tops]
print('largest height step between neighbouring columns on the slope (ring + edge):',max(steps),'| columns with step>=3:',sum(s>=3 for s in steps))
