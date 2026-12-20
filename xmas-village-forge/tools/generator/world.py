import os
HERE=os.path.dirname(os.path.abspath(__file__))
import math, random
R=random.Random(12)
from collections import Counter
TAG=['ground']; OWN={}; CLASH=Counter(); SELL=[]; RECTS=[]; ROOFS=[]
class Grid(dict):
    def __setitem__(s,k,v):
        if TAG[0] in('forest','decor') and k in s and OWN.get(k) not in(None,'ground','forest','decor'): return
        if k in s and OWN.get(k) not in (None,'ground',TAG[0]) and TAG[0]!='ground': CLASH[OWN[k],TAG[0]]+=1
        OWN[k]=TAG[0]; super().__setitem__(k,v)
V=Grid(); TREES=set(); HR=[]; ENT={}; CUT=set(); SMOKE=[]; used=set(); H={}; locked=set()
def put(x,y,z,m,s=''): V[x,y,z]=(m,s)
def box(x1,y1,z1,x2,y2,z2,m,s=''):
    for x in range(x1,x2+1):
        for y in range(y1,y2+1):
            for z in range(z1,z2+1): V[x,y,z]=(m,s)
C=75
def noise(x,z): return (math.sin(x/7.3)+math.sin(z/9.1+1)+math.sin((x+z)/5.7)+math.sin((x-z)/11.9+2))/4
for x in range(-44,196):
    for z in range(-44,196):
        q=math.hypot(x-C,z-C); t=math.atan2(z-C,x-C)
        if q<=108+4*math.sin(3*t+1)+3*math.sin(5*t+2)+2*math.sin(11*t)+1.5*noise(x*3,z*3):
            e=max(0,(q-93)/16)
            H[x,z]=3+max(0,round(e*(1.1+1.4*noise(x,z))))
def flatten(x1,z1,x2,z2,L):
    for k in H:
        x,z=k; d=math.hypot(max(x1-x,0,x-x2),max(z1-z,0,z-z2))
        if d<=3: H[k]=L; locked.add(k)
        elif d<12 and k not in locked: H[k]=round(L+(H[k]-L)*(d-3)/9)
# ---------- layout ----------
TX,TZ=75,74
flatten(36,21,73,46,5); flatten(104,30,117,45,6)
HOUSES=[ # x0,z0,w,d,face,H,wall,roof
 (46,22,19,13,'s',9,'red_terracotta','dark_oak_planks'),(35,25,9,10,'s',5,'white_terracotta','dark_oak_planks'),
 (98,49,17,12,'s',8,'birch_planks','dark_prismarine'),(25,52,11,12,'e',5,'bricks','mangrove_planks'),
 (19,72,11,17,'e',8,'stone_bricks','deepslate_tiles'),(104,68,9,10,'s',5,'oak_planks','mangrove_planks'),
 (120,82,9,10,'s',5,'white_terracotta','dark_prismarine'),(26,39,9,10,'e',5,'spruce_planks','mangrove_planks'),
 (86,34,9,10,'s',5,'stripped_spruce_log','deepslate_tiles'),(94,114,9,10,'s',5,'bricks','dark_oak_planks'),
 (46,118,9,10,'e',5,'oak_planks','dark_prismarine'),(112,104,9,9,'s',5,'white_terracotta','mangrove_planks')]
def rect(h):
    x0,z0,w,d,f=h[:5]; return (x0,z0,x0+(w if f=='s' else d)-1,z0+(d if f=='s' else w)-1)
for h in HOUSES:
    a,b,c,d=rect(h)
    if (a,b) not in locked: flatten(a-1,b-1,c+1,d+3,3)
    HR.append((a-2,b-2,c+2,d+3))
    for x in range(a-4,c+9):
        for z in range(b-4,d+10): used.add((x,z))
flatten(28,83,36,92,3); flatten(71,39,81,50,5); HR.append((70,38,82,50))
def rz(x): return 101+6*math.sin((x-20)/19)
river={k for k in H if abs(k[1]-rz(k[0]))<=3.6}
pond={k for k in H if ((k[0]-50)/10.5)**2+((k[1]-90)/8)**2<=1+.25*noise(k[0]*2,k[1]*2)}
for k in H:
    d=abs(k[1]-rz(k[0]))
    if k in river: H[k]=2
    elif d<10: H[k]=min(H[k],3+max(0,int(d-7)))
    if k in pond: H[k]=3
plaza={k for k in H if math.hypot(k[0]-TX,k[1]-TZ)<=19.5+1.5*noise(k[0]*3,k[1]*3)}
PATHS=[([(78,146),(79,130),(75,118),(77,108),(77,96),(75,91)],6),([(55,37),(60,45),(70,50),(74,57)],5),
 ([(92,68),(99,65),(106,63)],4),([(88,60),(98,48),(110,47)],3),([(58,70),(46,62),(37,57)],4),([(57,78),(46,76),(36,77)],4),
 ([(93,78),(100,84),(116,84),(124,94)],3),([(77,116),(90,127),(99,126)],3),([(76,120),(64,124),(57,122)],3),
 ([(36,43),(46,50),(61,61)],3),([(90,46),(84,52),(81,57)],3),([(79,111),(96,109),(116,115)],3)]
path=set()
exec(open(os.path.join(HERE,'plan.py'),encoding='utf-8').read())
def segd(px,pz,a,b):
    dx,dz=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((px-a[0])*dx+(pz-a[1])*dz)/(dx*dx+dz*dz)))
    return math.hypot(px-a[0]-t*dx,pz-a[1]-t*dz)
for pts,w in PATHS:
    for a,b in zip(pts,pts[1:]):
        for k in H:
            if segd(k[0],k[1],a,b)<=w/2+.5*noise(k[0]*4,k[1]*4) and k not in river: path.add(k)
for (x,z),h in H.items():
    low=min(H.get(n,-1) for n in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)))
    n=R.random()
    if (x,z) in river: m='blue_ice' if noise(x*4,z*4)>.3 else 'packed_ice'
    elif (x,z) in pond: m='packed_ice'
    elif (x,z) in plaza:
        q=math.hypot(x-TX,z-TZ); m='bricks' if int(q)in(10,17) else ('stone_bricks' if (int(q)//2+int(math.atan2(z-TZ,x-TX)*6))%2 else 'andesite')
    elif (x,z) in path: m=R.choice(['dirt_path']*6+['gravel']*2+['cobblestone'])
    else: m='snow_block'
    if (x,z) not in river and any(n2 in river for n2 in ((x+1,z),(x-1,z),(x,z+1),(x,z-1))): m=R.choice(['andesite','cobblestone','stone'])
    for y in range(max(0,min(low+1,h)),h+1):
        put(x,y,z,m if y==h else ('dirt' if y>h-3 else 'stone'))
for x,z in path:
    for dx,dz,d in ((1,0,'e'),(-1,0,'w'),(0,1,'s'),(0,-1,'n')):
        if (x+dx,z+dz) in path and H[x+dx,z+dz]==H[x,z]+1: put(x,H[x,z]+1,z,'stone_bricks','st_'+d); break
used|=path|river|pond|plaza
# ---------- people ----------
ROBES=['red_wool','green_wool','blue_concrete','purple_concrete','spruce_planks','red_concrete','white_terracotta']
def vil(x,z,robe=None,kid=False,face='s',santa=False,y=None,prof=None):
    y=H.get((x,z),3)+1 if y is None else y
    ENT[x,y,z]=(prof,kid,face,santa)
# ---------- houses ----------
def house(x0,z0,w,d,face,Hh,wall,roof,chim=True,inside=True,theme=0):
    TAG[0]=f'house{x0},{z0}'
    g=H[x0,z0]; uc=w//2
    def W(u,y,v): return (x0+u,g+y,z0+d-1-v) if face=='s' else (x0+d-1-v,g+y,z0+w-1-u)
    D=dict(f='s',b='n',l='w',r='e') if face=='s' else dict(f='e',b='w',l='s',r='n')
    def P(u,y,v,m,s=''):
        k=W(u,y,v); V[k]=(m,s)
        if y>=4: CUT.add(k)
    for u in range(w):
        for v in range(d):
            P(u,0,v,'spruce_planks' if (u+v//3)%2 else 'oak_planks')
            sideu=u in(0,w-1); sidev=v in(0,d-1)
            if not(sideu or sidev): continue
            post=(sideu and sidev) or (sidev and u%4==0) or (sideu and v%4==0)
            for y in range(1,Hh+2 if sideu else Hh+1):
                m=R.choice(['stone_bricks']*3+['mossy_stone_bricks','cobblestone']) if y==1 else wall
                if post or y==Hh or (Hh>=8 and y==5): m='spruce_log' if wall!='spruce_planks' else 'dark_oak_log'
                P(u,y,v,m)
    levels=[2]+([6] if Hh>=8 else [])
    for y in levels:
        for u in range(2,w-1,4):
            for v,out,wd in ((0,-1,D['b']),(d-1,d,D['f'])):
                if v==0 and y==2 and abs(u-uc)<=1: continue
                for yy in (y,y+1): P(u,yy,v,'window'); P(u-1,yy,out,'mangrove_planks' if roof!='mangrove_planks' else 'dark_prismarine','th_'+wd); P(u+1,yy,out,'mangrove_planks' if roof!='mangrove_planks' else 'dark_prismarine','th_'+wd)
                P(u,y-1,out,'berry_leaves','fb_'+wd)
        for v in range(2,d-1,4):
            for u,out,wd in ((0,-1,D['r']),(w-1,w,D['l'])):
                P(u,y,v,'window'); P(u,y+1,v,'window'); P(out,y-1,v,'berry_leaves','fb_'+wd)
    for y in (1,2): P(uc,y,0,'door')
    for u in (uc-1,uc+1):
        for y in (1,2,3): P(u,y,0,'spruce_log')
    P(uc,3,-1,'garland','wr_'+D['b'])
    for u in range(uc-2,uc+3):
        for v in (-1,-2): P(u,4,v,roof,'slab'); P(u,5,v,'snow_block','layer') if v==-2 else None
    for u in (uc-2,uc+2):
        for y in (1,2,3): P(u,y,-2,'spruce_planks','fence')
    for u in (uc-1,uc+1): P(u,3,-1,'lantern','lantern')
    P(uc,1,-1,'red_wool','carpet')
    for u in range(w):
        if abs(u-uc)>2: P(u,Hh,-1,'garland','gl_'+D['b'])
    k=0
    while -1+k<=w-k:
        l,r,y=-1+k,w-k,Hh+1+k
        for v in range(-1,d+1):
            for u,side in ((l,D['r']),(r,D['l'])):
                m='smooth_quartz' if (k==0 and R.random()<.7) or noise((u+x0)*5,(v+z0)*5+y)>.42 else roof
                if l==r: P(u,y,v,'snow_block','slab')
                else: P(u,y,v,m,'st_'+side)
        for u in range(l+1,r):
            for v in (0,d-1): P(u,y,v,'spruce_log' if u==uc else wall)
        k+=1
    for u in (uc-1,uc+1):
        if w>8: P(u,Hh+2,0,'window')
    for v in range(-1,d+1):
        for u in (-1,w):
            if R.random()<.4: P(u,Hh,v,'ice_rod','rod')
    if chim:
        top=Hh+1+(w+1)//2
        for y in range(1,top+2): P(w-3,y,d-3,'bricks')
        P(w-3,top+2,d-3,'fire','fire'); SMOKE.append(W(w-3,top+2,d-3))
    if not inside: return
    for u in (uc-1,uc+1):
        for y in (1,2): P(u,y,d-2,'bricks')
    for u in (uc-1,uc,uc+1): P(u,3,d-2,'bricks')
    P(uc,1,d-2,'fire','fire')
    for u in range(uc-2,uc+3):
        for v in range(d-6,d-2): P(u,1,v,['red_wool','green_wool','blue_concrete','purple_concrete','red_wool'][theme] if u in(uc-2,uc+2) or v in(d-6,d-3) else ['white_wool','white_wool','white_wool','gold_block','green_wool'][theme],'carpet')
    for v,m in ((d-4,'red_wool'),(d-3,'red_wool'),(d-2,'white_wool')): P(1,1,v,m,'slab')
    for v in range(2,4 if w<15 else d-5):
        P(2,1,v,'spruce_planks','fence'); P(2,2,v,'red_wool','carpet') if v%2 else P(2,2,v,'white_wool','cake')
        P(1,1,v,'spruce_planks','st_'+D['l']); P(3,1,v,'spruce_planks','st_'+D['r'])
    for y in (1,2): P(w-2,y,d-2,'bookshelf'); P(w-2,y,d-3,'bookshelf') if w>8 else None
    P(w-2,1,1,'spruce_leaves'); P(w-2,2,1,'spruce_leaves','bush'); P(w-2,3,1,'gold_block','bulb')
    for v,ms in zip((3,4,5),[(('barrel',''),('barrel',''),None),(('furnace',''),('bricks',''),('barrel','')),(('bookshelf',''),('bookshelf',''),('bookshelf','')),(('crafting_table',''),('barrel',''),('crafting_table','')),(('red_concrete',''),('blue_concrete',''),('green_wool',''))][theme]):
        if ms and v<d-3:
            P(w-2,1,v,*ms)
            P(w-2,2,v,*[('white_wool','candle'),('white_wool','cake'),('bookshelf',''),('lantern','lantern'),('gold_block','bow')][theme])
    P(1,1,1,'barrel'); P(1,2,1,'lantern','lantern')
    for u,y,v in ((uc+2,1,d-2),(uc+2,2,d-2),(uc-2,1,d-2)): P(u,y,v,R.choice(['red_concrete','blue_concrete','gold_block']),'bush')
    k=W(uc+1,1,3); vil(k[0],k[2],face=face,y=g+1)
for i,h in enumerate(HOUSES): house(*h,chim=i!=4,inside=i!=4,theme={6:1,7:2,8:3,9:4,10:2,11:1}.get(i,0))
# chapel pews + bell tower
TAG[0]='house19,72'
for x in range(23,32,2):
    for z in (74,75,76,78,79,80): put(x,4,z,'spruce_planks','st_w')
    put(x,4,73,'white_wool','candle'); put(x,4,81,'white_wool','candle')
def tower(cx,cz,r,h,wall,roof,g):
    for y in range(1,h+1):
        for x in range(cx-int(r)-1,cx+int(r)+2):
            for z in range(cz-int(r)-1,cz+int(r)+2):
                q=math.hypot(x-cx,z-cz)
                if r-1.2<q<=r+.3:
                    m='stone_bricks' if y<=2 else wall
                    if y%6 in(3,4) and (x==cx or z==cz): m='window'
                    if y%6==0 or y==h: m='spruce_log'
                    put(x,g+y,z,m); used.add((x,z))
                    if y>3: CUT.add((x,g+y,z))
    n=int(r*2.6)
    for k in range(n):
        rr=(r+1.4)*(1-k/n)
        for x in range(cx-int(rr)-1,cx+int(rr)+2):
            for z in range(cz-int(rr)-1,cz+int(rr)+2):
                if math.hypot(x-cx,z-cz)<=rr+.2: put(x,g+h+1+k,z,'smooth_quartz' if k==0 or noise(x*5,z*5+k*3)>.4 else roof); CUT.add((x,g+h+1+k,z))
    put(cx,g+h+n+1,cz,'gold_block','post'); put(cx,g+h+n+2,cz,'lantern','lantern'); CUT.update({(cx,g+h+n+1,cz),(cx,g+h+n+2,cz)})
TAG[0]='santatower'; tower(69,29,3.5,17,'red_terracotta','mangrove_planks',5)
# bell tower
TAG[0]='belltower'
g=3
for y in range(1,22):
    for x in range(28,35):
        for z in range(84,91):
            ex,ez=x in(28,34),z in(84,90)
            if not(ex or ez): continue
            if 15<=y<=18 and not(ex and ez): 
                continue
            m='spruce_log' if (ex and ez) or y in(7,14,19) else 'stone_bricks'
            if y in(3,4,10,11) and (x==31 or z==87): m='window'
            put(x,g+y,z,m); used.add((x,z))
box(29,17,85,33,17,89,'spruce_planks','slab'); put(31,21,87,'bell'); box(29,22,87,33,22,87,'spruce_planks')
for x in (28,34):
    for z in (84,90): put(x,18,z,'lantern','lantern')
for k in range(9):
    a=4-k//2
    box(31-a,25+k,87-a,31+a,25+k,87+a,'smooth_quartz' if k%3==0 else 'deepslate_tiles')
for y in (34,35,36): put(31,y,87,'gold_block','post')
put(30,35,87,'gold_block','post'); put(32,35,87,'gold_block','post')
# windmill
TAG[0]='windmill'
cx,cz,g=110,37,6
tower(cx,cz,4.6,17,'stripped_spruce_log','mangrove_planks',g)
hy,hz=g+16,cz+7
for z in range(cz+5,hz+1): put(cx,hy,z,'dark_oak_log')
for i in range(1,13):
    for sx,sy in ((1,1),(-1,1),(1,-1),(-1,-1)):
        put(cx+sx*i,hy+sy*i,hz,'dark_oak_planks'); put(cx+sx*(i-1),hy+sy*i,hz,'dark_oak_planks')
        if i>2:
            for o in (1,2,3): put(cx+sx*i,hy+sy*i-sy*o,hz,'white_wool' if (i+o)%5 else 'spruce_planks','panel')
# ---------- great tree ----------
TAG[0]='tree'
G=3
for y in range(G+1,G+40):
    for dx in range(-3,4):
        for dz in range(-3,4):
            if dx*dx+dz*dz<=(11 if y<G+24 else 2): put(TX+dx,y,TZ+dz,'dark_oak_log' if (dx*3+dz+y//5)%4==0 else 'spruce_log')
for a in range(8):
    c,s=math.cos(a*math.pi/4+.3),math.sin(a*math.pi/4+.3)
    for q,hh in ((4,3),(5,2),(6,1)):
        for y in range(1,hh+1): put(TX+round(q*c),G+y,TZ+round(q*s),'spruce_log')
y0,top=G+14,G+50
leafs=[]
for y in range(y0,top):
    f=(y-y0)/(top-y0); tier,p=(y-y0)//4,(y-y0)%4
    r=(12*(1-f)+1.6)*(1-.16*p)*(.9 if tier==0 else 1)
    for dx in range(-19,20):
        for dz in range(-19,20):
            q=math.hypot(dx,dz); rr=r*(1+.16*math.cos(9*math.atan2(dz,dx)+tier*1.9))
            if q<=rr:
                m='dark_leaves' if p>1 or noise(dx*9,dz*9+y*4)>.3 else 'spruce_leaves'
                if q>rr-1.3 and R.random()<.075: m=R.choice(['orn_red','orn_red','orn_gold','orn_blue','orn_white','orn_purple'])
                put(TX+dx,y,TZ+dz,m)
                if q>rr-1.6: leafs.append((TX+dx,y,TZ+dz))
                if p==0 and q>rr-1.1 and R.random()<.55: put(TX+dx,y-1,TZ+dz,'spruce_leaves')
for x,y,z in leafs:
    if (x,y+1,z) not in V and R.random()<.55: put(x,y+1,z,'snow_block','layer')
seen=[]
for i in range(3000):
    t=i/3000; y=y0+int(t*(top-y0-4)); th=t*4.5*math.tau
    r=(12*(1-(y-y0)/(top-y0))+1.6)*1.3+1
    for j in range(60):
        k=(TX+round((r-.4*j)*math.cos(th)),y,TZ+round((r-.4*j)*math.sin(th)))
        if k in V and V[k][0] in('spruce_leaves','dark_leaves'):
            if k not in seen: seen.append(k)
            break
for n,k in enumerate(seen):
    if n%3<2: put(*k,['orn_gold','orn_gold','orn_red','orn_gold','orn_blue','orn_gold','orn_white'][n%7])
put(TX,top,TZ,'gold_block'); put(TX,top+1,TZ,'gold_block')
STAR=["....#....","....#....","...###...","#########",".#######.","..#####..","..##.##..",".##...##."]
for j,row in enumerate(STAR):
    for i,c in enumerate(row):
        if c=='#': put(TX+i-4,top+7-j,TZ,'orn_gold')
# trunk decorations
for i in range(64):
    y=G+3+i*11/64; th=i*math.tau/20
    put(TX+round(4.2*math.cos(th)),int(y),TZ+round(4.2*math.sin(th)),['glowstone','orn_red','orn_gold'][i%3],'bulb')
for dx,dz in ((-7,5),(5,7),(7,-3),(1,8),(8,2),(-3,8)):
    put(TX+dx,y0-1,TZ+dz,'deepslate_tiles','fence')
    put(TX+dx,y0-2,TZ+dz,'lantern','lantern')
def present(x,z,w,hh,d,c,rib,g=4):
    box(x,g,z,x+w-1,g+hh-1,z+d-1,c); mx,mz=x+w//2,z+d//2
    for y in range(g,g+hh):
        put(mx,y,z+d-1,rib); put(x+w-1,y,mz,rib)
    for i in range(x,x+w): put(i,g+hh-1,mz,rib)
    for k in range(z,z+d): put(mx,g+hh-1,k,rib)
    put(mx,g+hh,mz,rib,'bow')
for i in range(22):
    a=i*math.tau/22+R.random()*.15; q=R.uniform(8.5,11); s=R.choice([1,1,2,2,3])
    present(TX+round(q*math.cos(a))-1,TZ+round(q*math.sin(a))-1,s,min(2,s),s,R.choice(['red_concrete','blue_concrete','green_wool','purple_concrete','white_wool']),R.choice(['gold_block','gold_block','red_wool','white_wool']))
for i in range(96):
    a=i*math.tau/96
    if i%24 in(22,23,0,1,2): continue
    x,z=TX+round(14*math.cos(a)),TZ+round(14*math.sin(a))
    put(x,4,z,'spruce_planks','fence')
    if i%8==4: put(x,5,z,'lantern','lantern')
HR.append((71,132,85,136))
exec(open(os.path.join(HERE,'expand.py'),encoding='utf-8').read())
# ---------- street life ----------
def lamp(x,z):
    TAG[0]='lamp'
    if (x,z) not in H or (x,z) in river or any(a<=x<=c and b<=z<=d for a,b,c,d in HR) or any(abs(k[0]-x)<2 and abs(k[2]-z)<2 and k[1]==H[x,z]+2 for k in [(x+i,H[x,z]+2,z+j) for i in(-1,0,1) for j in(-1,0,1)] if k in V): return
    g=H[x,z]; put(x,g+1,z,'stone_bricks','post')
    for y in range(2,6): put(x,g+y,z,'deepslate_tiles','fence')
    for s in (-1,1): put(x+s,g+5,z,'deepslate_tiles','fence'); put(x+s,g+4,z,'lantern','lantern')
    put(x,g+6,z,'snow_block','slab'); used.add((x,z))
side=1
for pts,w in PATHS:
    for a,b in zip(pts,pts[1:]):
        L=math.dist(a,b)
        for t in range(3,int(L),9):
            ux,uz=(b[0]-a[0])/L,(b[1]-a[1])/L; side=-side
            x,z=round(a[0]+ux*t-uz*side*(w/2+1.5)),round(a[1]+uz*t+ux*side*(w/2+1.5))
            if (x,z) not in plaza: lamp(x,z)
for i in range(8):
    a=i*math.tau/8+.39; lamp(TX+round(17*math.cos(a)),TZ+round(17*math.sin(a)))
for z in (113,121,128,141):
    TAG[0]='lights'
    for x in (72,85):
        for y in range(4,11): put(x,y,z,'spruce_planks','fence')
    for x in range(73,85):
        put(x,10,z,'spruce_planks','fence')
        if x%2: put(x,9,z,'lantern','lantern')
# bridge
TAG[0]='bridge'
for z in range(94,111):
    a=abs(z-102); t=3+(2 if a<=3 else 1 if a<=5 else 0)
    for x in range(73,82):
        put(x,t,z,'stone_bricks' if (x+z)%5 else 'mossy_stone_bricks')
        if 3<a<=6: put(x,3,z,'stone_bricks')
    for x in (73,81):
        put(x,t+1,z,'stone_bricks','post')
        if z%4==2: put(x,t+2,z,'lantern','lantern')
# arch
TAG[0]='arch'
for x0 in (72,82):
    box(x0,4,133,x0+2,11,135,'stone_bricks'); put(x0+1,6,136,'garland','wr_n'); put(x0+1,12,134,'lantern','lantern')
box(72,12,134,84,12,134,'spruce_log'); 
for x in range(75,82): put(x,11,134,'garland','gl_n'); put(x,10,134,R.choice(['orn_red','orn_gold']),'bulb'); put(x,13,134,'red_wool'); put(x,14,134,'snow_block','layer')
for x,y in ((78,14),(78,15),(77,14),(79,14),(78,16)): put(x,y,134,'glowstone')
# stalls
TAG[0]='stalls'
for i,(x,z) in enumerate([(95,82),(103,82),(111,82),(95,88),(104,88)]):
    c=['red_wool','green_wool','blue_concrete'][i%3]
    for a in (x,x+4):
        for b in (z,z+3):
            for y in (4,5,6,7): put(a,y,b,'spruce_planks','fence')
    for a in range(x-1,x+6):
        m=c if (a-x)%2 else 'white_wool'
        for b,yy in ((z-1,7),(z,8),(z+1,8),(z+2,7)): put(a,yy,b,m,'slab' if yy==8 else 'slabT')
    for a in range(x,x+5):
        put(a,4,z+3,'barrel'); g_=R.choice([('white_wool','cake'),('pumpkin','bush'),('white_wool','candle'),('red_concrete','bush'),('lantern','lantern')]); put(a,5,z+3,*g_)
    put(x+2,7,z+1,'lantern','lantern'); vil(x+2,z+1,y=4,prof=['farmer','butcher','fisherman','shepherd','farmer'][i]); SELL.append((x+2,4,z+4,'stall')); vil(x+1,z+5,kid=i%2==0)
    for a,b,y in ((x-1,z,4),(x-1,z+1,4),(x-1,z,5),(x+5,z,4)): put(a,y,b,'barrel')
    for a in range(x-2,x+7):
        for b in range(z-2,z+6): used.add((a,b))
# campfire circle
TAG[0]='campfire'
put(92,4,58,'fire','fire'); put(92,5,58,'fire','bulb'); SMOKE.append((92,5,58))
for dx,dz in ((-3,-1),(-3,0),(-3,1),(3,-1),(3,0),(3,1),(-1,-3),(0,-3),(1,-3)): put(92+dx,4,58+dz,'stripped_spruce_log','slab')
for dx,dz in ((-2,2),(2,2),(0,3),(2,-2),(-2,-2)): vil(92+dx,58+dz,face='e' if dx<0 else 's')
# pond rim, skaters, benches
TAG[0]='pond'
for x,z in pond:
    if any(n not in pond for n in ((x+1,z),(x-1,z),(x,z+1),(x,z-1))):
        if x<58: put(x,4,z,'stripped_spruce_log','slab')
for x,z in ((46,88),(49,92),(53,87),(55,93),(44,93),(51,85),(57,89)): vil(x,z,face=R.choice('se'),kid=R.random()<.5)
for x,z in ((45,100),(46,100),(47,100),(54,80),(55,80),(56,80)): put(x,H[x,z]+1,z,'spruce_planks','st_s' if z>90 else 'st_n')
for x,z in ((38,83),(62,83),(61,97),(39,97)): lamp(x,z)
# carolers, Santa, walkers, elves, snowball fight
for i,x in enumerate(range(69,83,2)): vil(x,90-(i%2),'red_concrete' if i%2 else 'green_wool')
for x,z in ((66,66),(85,68),(88,80),(63,80),(72,57),(84,90),(77,116),(79,126),(76,141),(78,103),(48,60),(42,76),(70,48),(101,66),(33,58),(78,93),(36,79),(99,111)):
    vil(x,z,face=R.choice('se'),y=(6 if (x,z)==(78,103) else None))
for x,z in ((100,64),(103,65),(110,64),(113,63)): vil(x,z,'green_wool',True)
for i,(x,z) in enumerate(((99,63),(101,63),(112,65),(114,65),(115,63),(97,62))): present(x,z,1+i%2,1+i%2,1+i%2,['red_concrete','blue_concrete','purple_concrete'][i%3],'gold_block',H[x,z]+1)
# sleigh
TAG[0]='sleigh'
for x in range(40,50):
    for z in (67,71): put(x,4,z,'gold_block','slab')
for z in (67,71): put(50,4,z,'gold_block'); put(50,5,z,'gold_block')
for x in (42,47):
    for z in (68,70): put(x,4,z,'spruce_planks')
box(41,5,68,48,5,70,'red_concrete'); box(41,6,67,44,6,67,'red_concrete'); box(41,6,71,44,6,71,'gold_block','slab'); box(40,6,68,40,8,70,'red_concrete'); box(48,6,68,48,6,70,'red_concrete')
for x,z,c in ((41,68,'green_wool'),(41,70,'blue_concrete'),(42,69,'white_wool'),(43,68,'purple_concrete'),(44,70,'green_wool'),(42,70,'red_wool')):
    put(x,6,z,c); put(x,7,z,'gold_block','bow')
put(42,7,69,'green_wool'); put(42,8,69,'gold_block','bow'); put(48,7,69,'lantern','lantern')
vil(52,71,'red_concrete',santa=True,y=4)
for x,z in ((39,73),(43,73),(47,73),(51,66)): vil(x,z,'green_wool',True,y=4)
for x,z,c in ((40,73,'blue_concrete'),(45,73,'purple_concrete'),(49,73,'red_concrete'),(50,73,'green_wool')): put(x,4,z,c); put(x,5,z,'gold_block','bow')
for x in range(38,54):
    for z in range(64,75): used.add((x,z))
# snow fort
TAG[0]='fort'
for x in range(57,68):
    for z in range(111,118):
        if z==111 or x in(57,67):
            put(x,4,z,'blue_ice'); put(x,5,z,'packed_ice')
            if (x+z)%2==0: put(x,6,z,'snow_block','slab')
for x in (57,67):
    for y in range(4,8): put(x,y,111,'packed_ice')
    put(x,8,111,'red_wool'); put(x,9,111,'lantern','lantern')
for x,z in ((60,113),(64,113),(62,115),(59,120),(66,120)): vil(x,z,kid=True)
for x,z in ((61,114),(65,115),(58,114)): put(x,4,z,'snow_block','slab')
def snowman(x,z):
    TAG[0]='snowman'
    g=H[x,z]; put(x,g+1,z,'snow_block'); put(x,g+2,z,'snow_block'); put(x,g+3,z,'pumpkin'); put(x,g+4,z,'deepslate_tiles','slab')
    put(x-1,g+2,z,'spruce_planks','fence'); put(x+1,g+2,z,'spruce_planks','fence'); used.add((x,z))
for p in ((63,56),(90,93),(66,120),(34,66),(116,72),(88,120),(40,108),(100,30)): snowman(*p)
# ---------- forest and ground decor ----------
TAG[0]='forest'
def free(x,z,r): return all((i,k) in H and (i,k) not in used for i in range(x-r,x+r+1) for k in range(z-r,z+r+1))
for a,b,c,d in ((98,28,130,62),(28,34,82,54),(26,78,40,100),(68,128,90,150),(53,104,72,122)):
    for x in range(a,c):
        for z in range(b,d): used.add((x,z))
for _ in range(9000):
    x,z=R.randint(-40,190),R.randint(-40,190); r=R.choice([2,2,3,3,4])
    if (x,z) not in H: continue
    if math.hypot(x-C,z-C)<72 and R.random()<.8: continue
    if x+z>175: r=2
    if not free(x,z,r-1): continue
    g=H[x,z]; hh=r*3+R.randint(0,3); before=set(V)
    for y in (1,2,3): put(x,g+y,z,'spruce_log')
    for y in range(3,hh+2):
        q=r*(1-(y-3)/hh)+(.7 if y%2 else -.1)
        for i in range(-r-1,r+2):
            for k in range(-r-1,r+2):
                if math.hypot(i,k)<=q:
                    put(x+i,g+y,z+k,'spruce_leaves' if y%2 else 'dark_leaves')
                    if math.hypot(i,k)>q-1 and R.random()<.3: put(x+i,g+y+1,z+k,'snow_block','layer')
    put(x,g+hh+2,z,'spruce_leaves'); put(x,g+hh+3,z,'snow_block','layer')
    TREES.update(set(V)-before)
    for i in range(x-r,x+r+1):
        for k in range(z-r,z+r+1): used.add((i,k))
TAG[0]='decor'
for _ in range(11000):
    x,z=R.randint(-40,190),R.randint(-40,190)
    if not free(x,z,0) or (x,H[x,z]+1,z) in V: continue
    y=H[x,z]+1; n=R.random()
    if n<.55: put(x,y,z,'snow_block','layer')
    elif n<.72: put(x,y,z,'berry_leaves','bush')
    elif n<.8: put(x,y,z,'andesite','slab' if n<.76 else '')
    elif n<.83: put(x,y,z,'spruce_log','slab')
def table(x1,z,x2,y,top):
    for x in range(x1,x2+1):
        put(x,y,z,'spruce_planks','fence'); put(x,y+1,z,*top[x%len(top)])
        put(x,y,z-1,'spruce_planks','st_n'); put(x,y,z+1,'spruce_planks','st_s')
# Santa hall
TAG[0]='house46,22'
table(49,27,58,6,[('red_wool','carpet'),('white_wool','cake'),('red_wool','carpet'),('white_wool','candle')])
for y,m,s in ((6,'spruce_leaves',''),(7,'spruce_leaves',''),(8,'spruce_leaves','bush'),(9,'gold_block','bulb')): put(62,y,31,m,s)
for x,z,c in ((61,32,'red_concrete'),(63,31,'blue_concrete'),(62,33,'purple_concrete'),(48,32,'green_wool')): put(x,6,z,c); put(x,7,z,'gold_block','bow')
for z in range(23,27): put(63,6,z,'bookshelf'); put(63,7,z,'bookshelf')
# toy workshop
TAG[0]='house98,49'
for z in (52,56):
    for x in range(101,110): put(x,4,z,'crafting_table'); put(x,5,z,*[('red_concrete','bush'),('gold_block','bow'),('blue_concrete','bulb'),('white_wool','candle')][x%4])
    for x in (102,105,108): vil(x,z+1,'green_wool',True,y=4)
for x in range(100,113,2): put(x,4,50,'barrel'); put(x,5,50,['red_concrete','blue_concrete','purple_concrete'][x%3]); put(x,6,50,'gold_block','bow')
# bakery
TAG[0]='house25,52'
for z in range(54,61): put(27,4,z,'furnace' if z%2 else 'bricks'); put(30,4,z,'barrel'); put(30,5,z,*(('white_wool','cake') if z%2 else ('orn_gold','bow')))
vil(29,57,face='e',y=4,prof='farmer')
TAG[0]='bandstand'; bx,bz,g=76,44,5
for x in range(bx-4,bx+5):
    for z in range(bz-4,bz+5):
        if math.hypot(x-bx,z-bz)<=4.4: put(x,g+1,z,'oak_planks' if (x+z)%2 else 'spruce_planks','slab')
for a in range(8):
    x,z=bx+round(4*math.cos(a*math.pi/4)),bz+round(4*math.sin(a*math.pi/4))
    for y in range(2,6): put(x,g+y,z,'spruce_planks','fence')
    put(x,g+6,z,'garland')
for k,rr in enumerate((5,3.8,2.6,1.4,.3)):
    for x in range(bx-5,bx+6):
        for z in range(bz-5,bz+6):
            if math.hypot(x-bx,z-bz)<=rr+.2: put(x,g+7+k,z,'red_wool' if int((math.atan2(z-bz,x-bx)+3.15)*2.55)%2 else 'white_wool')
put(bx,g+12,bz,'gold_block','post'); put(bx,g+13,bz,'glowstone','bulb')
for x,z,c in ((bx-2,bz,'red_concrete'),(bx,bz+2,'blue_concrete'),(bx+2,bz+1,'green_wool'),(bx+1,bz-2,'purple_concrete')): vil(x,z,c,y=g+2)
put(bx,g+2,bz,'bookshelf'); put(bx,g+3,bz,'lantern','lantern')
for x,z in ((bx-3,bz+3),(bx+3,bz+3),(bx+3,bz-3)): put(x,g+5,z,'lantern','lantern')
for x,z in ((73,51),(76,52),(79,51)): vil(x,z)
def cane(x,z,dx):
    TAG[0]='cane'
    if (x,z) not in H or (x,H[x,z]+1,z) in V: return
    g=H[x,z]
    for y in range(1,6): put(x,g+y,z,'red_wool' if y%2 else 'white_wool','post')
    put(x+dx,g+5,z,'white_wool','post'); put(x+2*dx,g+5,z,'red_wool','post'); put(x+2*dx,g+4,z,'white_wool','post')
for x,z,dx in ((66,47,1),(69,54,1),(78,50,-1),(72,97,1),(82,97,-1),(72,111,1),(84,113,-1),(73,138,1),(83,138,-1),(91,70,1),(61,69,-1)):
    cane(x,z,dx)
TAG[0]='house46,22'
for x in range(50,59):
    for z in range(29,33): put(x,6,z,'gold_block' if x in(50,58) or z in(29,32) else 'red_wool','carpet')
put(54,6,31,'red_wool','st_n'); put(53,6,31,'spruce_planks','fence'); put(55,6,31,'spruce_planks','fence')
for x,z in ((51,30),(57,31)): vil(x,z,'green_wool',True,y=6)
# Santa's courtyard
TAG[0]='yard'
def small_tree(x,z):
    g=H[x,z]; put(x,g+1,z,'spruce_log')
    for y,rr in zip(range(2,8),(2.2,1.5,1.8,1,1.2,0)):
        for i in range(-2,3):
            for k in range(-2,3):
                if math.hypot(i,k)<=rr: put(x+i,g+y,z+k,'spruce_leaves' if y%2 else 'dark_leaves')
    for dx,y,dz,m in ((0,2,2,'orn_red'),(2,2,0,'orn_gold'),(0,4,2,'orn_blue'),(2,4,0,'orn_red'),(1,3,1,'glowstone'),(0,8,0,'orn_gold')): put(x+dx,g+y,z+dz,m,'bulb')
small_tree(50,38); small_tree(65,38)
fx,fz=49,45; g=H[fx,fz]
for x in range(fx-3,fx+4):
    for z in range(fz-3,fz+4):
        q=math.hypot(x-fx,z-fz)
        if q<=3.2: put(x,g+1,z,'stone_bricks' if q>2.2 else 'blue_ice','slab')
for y,m,sh_ in ((1,'packed_ice',''),(2,'packed_ice','post'),(3,'blue_ice','post'),(4,'blue_ice',''),(5,'packed_ice','post'),(6,'glowstone','bulb')): put(fx,g+y,fz,m,sh_)
for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)): put(fx+dx,g+4,fz+dz,'packed_ice','slab'); put(fx+dx,g+3,fz+dz,'ice_rod','rod')
for x,z,c,k in ((64,44,'red_concrete',2),(66,45,'blue_concrete',1),(65,47,'green_wool',1),(62,37,'purple_concrete',1)):
    present(x,z,k,k,k,c,'gold_block',H[x,z]+1)
for x,z in ((54,45),(52,39),(62,42),(67,42)): vil(x,z,'green_wool',True)
for x in range(45,63):
    put(x,H[x,49]+1,49,'spruce_planks','fence')
    if x%4==1: put(x,H[x,49]+2,49,'lantern','lantern')
for x,z,dx in ((53,40,1),(60,40,-1),(56,44,1),(63,43,-1),(54,48,1),(66,49,-1)): cane(x,z,dx)
snowman(68,41)
TAG[0]='house46,22'
def up(x,y,z,m,s=''): put(x,y,z,m,s); CUT.add((x,y,z))
for x in range(47,64):
    for z in range(23,34):
        if not(x>=62 and 27<=z<=31): up(x,10,z,'oak_planks' if (x+z//3)%2 else 'spruce_planks')
for i,z in enumerate(range(31,26,-1)): put(63,6+i,z,'spruce_planks','st_n'); CUT.add((63,6+i,z)) if i>2 else None
for z in range(23,34):
    if z not in(28,29): up(55,11,z,'white_terracotta'); up(55,12,z,'white_terracotta')
for bx_,c in ((48,'red_wool'),(52,'green_wool'),(58,'blue_concrete')):
    for x in (bx_,bx_+1): up(x,11,24,'white_wool','slab'); up(x,11,25,c,'slab'); up(x,11,26,c,'slab')
    up(bx_+2,11,24,'barrel'); up(bx_+2,12,24,'lantern','lantern')
for x in range(49,53):
    for z in range(29,32): up(x,11,z,'red_wool' if x in(49,52) else 'white_wool','carpet')
for x in range(47,50): up(x,11,33,'bookshelf'); up(x,12,33,'bookshelf')
up(58,11,31,'spruce_planks','fence'); up(58,12,31,'white_wool','carpet'); up(59,11,31,'spruce_planks','fence'); up(59,12,31,'white_wool','candle'); up(58,11,32,'spruce_planks','st_s')
for x,z,c in ((53,32,'red_concrete'),(54,31,'gold_block'),(61,24,'purple_concrete')): up(x,11,z,c,'bush')
TAG[0]='windmill'
for x,z in ((108,35),(112,35),(108,39),(112,39),(107,37)): put(x,7,z,'barrel'); put(x,8,z,'white_wool','slab')
put(110,7,37,'crafting_table'); put(110,8,37,'lantern','lantern')
LABELS=[((75,58,74),'Главная ель на толстом стволе'),((55,22,28),'Резиденция Санты с башней'),((45,11,69),'Сани Санты с подарками'),((110,30,37),'Ветряная мельница'),((106,19,55),'Мастерская эльфов'),((92,6,58),'Костёр с брёвнами'),((31,30,87),'Часовня и колокольня'),((31,13,57),'Пекарня'),((50,6,90),'Каток'),((104,9,84),'Ярмарка'),((77,7,102),'Каменный мост через реку'),((62,9,112),'Снежная крепость'),((78,16,134),'Входная арка'),((78,5,141),'Спавн игрока'),((76,17,44),'Беседка с музыкантами')]

LABELS+=[((138,14,40),'Торговый квартал: 9 лавок'),((123,14,64),'Бронник'),((75,28,-9),'Ледяной замок'),((31,7,8),'Еловый лабиринт'),((107,20,1),'Таверна с ночлегом'),
 ((-9,13,46),'Теплица с фермерами'),((-2,7,67),'Зимние поля'),((5,6,44),'Двор дровосека'),((9,26,25),'Сторожевая башня'),((31,6,141),'Озеро с причалом'),((34,13,119),'Дом рыбака'),((110,10,156),'Станция и поезд'),((78,14,168),'Южные ворота и спавн')]
LABELS=[l for l in LABELS if l[1]!='Спавн игрока']
exec(open(os.path.join(HERE,'walkers.py'),encoding='utf-8').read())
exec(open(os.path.join(HERE,'vanilla.py'),encoding='utf-8').read())
