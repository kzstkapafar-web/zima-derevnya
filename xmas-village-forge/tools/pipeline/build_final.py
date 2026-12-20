from paths import *
import pickle, math, random
from fin import *
from nbtw import B, IA
R=random.Random(77)
M=pickle.load(open(WORK/'conv.pkl','rb')); G=M['G2']; H=M['H']; OWN=M['OWN']; path=M['path']; river=M['river']; plaza=M['plaza']; ENT2=M['ENT2']
BE={}; LAUNCHERS=[]
for k in G: OWN.setdefault(k,'decor')
def sign(x,y,z,s,lines):
    G[x,y,z]=s; OWN[x,y,z]='launcher'; BE[x,y,z]={'id':'minecraft:sign','front_text':{'messages':(lines+['']*4)[:4],'color':'black','has_glowing_text':B(0)},'back_text':{'messages':['','','',''],'color':'black','has_glowing_text':B(0)},'is_waxed':B(1)}
def rocket_box():
    cols=[0xFF2020,0x20D040,0x3070FF,0xFFD020,0xFFFFFF,0xC040E0,0xFF8020,0x40E0E0,0xFF60A0]
    shapes=['large_ball','star','burst','small_ball','creeper','large_ball','star','large_ball','burst']
    items=[{'Slot':B(i),'id':'minecraft:firework_rocket','count':64,'components':{'minecraft:fireworks':{'flight_duration':B(2+i%2),'explosions':[{'shape':shapes[i],'colors':IA([cols[i],cols[(i+3)%9]]),'fade_colors':IA([0xFFFFFF]),'has_trail':B(i%2),'has_twinkle':B(i%3==0)}]}}} for i in range(9)]
    return {'id':'minecraft:dispenser','Items':items}
def free_site(x0,z0):
    cells=[(x,z) for x in range(x0-4,x0+17) for z in range(z0-4,z0+9)]
    core={(x,z) for x in range(x0-3,x0+16) for z in range(z0-3,z0+8)}
    if any(c not in H or c in path or c in river or c in plaza for c in cells): return False
    if len({H[c] for c in core})!=1: return False
    g=H[x0,z0]
    for (x,z) in cells:
        for y in range(g+1,g+70):
            if (x,y,z) in G and OWN[x,y,z] not in('forest','decor'): return False
    return True
def launcher(x0,z0,title,n=6):
    g=H[x0,z0]
    for x in range(x0-4,x0+17):
        for z in range(z0-4,z0+9):
            for y in range(g+1,g+70):
                if (x,y,z) in G: del G[x,y,z]; OWN.pop((x,y,z),None)
    for x in range(x0-3,x0+2*n+4):
        for z in range(z0-3,z0+8):
            if x in(x0-3,x0+2*n+3) and z in(z0-3,z0+7): continue
            G[x,g,z]=R.choice(['polished_andesite','polished_andesite','stone_bricks','polished_tuff','chiseled_stone_bricks']); OWN[x,g,z]='launcher'
    def put(x,y,z,s): G[x,y,z]=s; OWN[x,y,z]='launcher'
    for dz,delay,label in ((0,4,'КАСКАД'),(4,1,'ЗАЛП')):
        z=z0+dz; put(x0,g+1,z,'chiseled_stone_bricks'); put(x0,g+1,z+1,'stone_button[face=wall,facing=south]')
        sign(x0-1,g+1,z,'spruce_wall_sign[facing=west]',['САЛЮТ!',label,'нажми','кнопку'])
        disp=[]
        for i in range(n):
            put(x0+1+2*i,g+1,z,f'repeater[delay={delay},facing=west]'); bx=x0+2+2*i; put(bx,g+1,z,'stone_bricks')
            for s in(-1,1): put(bx,g+1,z+s,'dispenser[facing=up]'); BE[bx,g+1,z+s]=rocket_box(); disp.append((bx,g+1,z+s))
        LAUNCHERS.append(dict(title=f'{title}: {label}',button=(x0,g+1,z+1),start=(x0,g+1,z),disp=disp))
    for x,z in ((x0-3,z0-2),(x0-3,z0+6),(x0+2*n+3,z0-2),(x0+2*n+3,z0+6)):
        put(x,g+1,z,'stone_brick_wall'); put(x,g+2,z,'spruce_fence'); put(x,g+3,z,'lantern[hanging=false]')
SITES=[]
for (tx,tz,title) in ((98,76,'Площадь'),(60,128,'Озеро'),(104,-8,'Замок')):
    found=None
    for r in range(0,60,2):
        for dx in range(-r,r+1,2):
            for dz in range(-r,r+1,2):
                if max(abs(dx),abs(dz))==r and free_site(tx+dx,tz+dz): found=(tx+dx,tz+dz); break
            if found: break
        if found: break
    assert found,title
    launcher(*found,title); SITES.append((title,found))
for k,v in list(G.items()):
    if v=='gravel': G[k]='andesite' if OWN.get(k)=='railway' else 'coarse_dirt'
N6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
seen={k for k in G if OWN.get(k)=='ground'}; st=list(seen)
while st:
    x,y,z=st.pop()
    for a,b,c in N6:
        n=(x+a,y+b,z+c)
        if n in G and n not in seen: seen.add(n); st.append(n)
for k in [k for k in G if k not in seen and OWN.get(k) in('forest','decor')]: del G[k]; OWN.pop(k,None)
# a barrel is a fisherman's workstation: keep it only where a seller works, otherwise 150 decorative barrels would pull every unemployed villager to stand next to one
sellers=[e for e in ENT2 if e['still']]
def sellers_near(k): return any(abs(e['pos'][0]-k[0])<=2 and abs(e['pos'][2]-k[2])<=2 and abs(e['pos'][1]-k[1])<=1 for e in sellers)
for k,v in list(G.items()):
    if base(v)=='barrel' and not sellers_near(k): G[k]=R.choice(['spruce_planks','spruce_planks','hay_block[axis=y]','dark_oak_planks'])
# ---------- thin the forest towards the edge so it fades into the natural trees outside ----------
from collections import deque
inner={}; q=deque()
for (x,z) in H:
    if any((x+a_,z+b_) not in H for a_,b_ in VEC.values()): inner[(x,z)]=0; q.append((x,z))
while q:
    c=q.popleft()
    if inner[c]>=40: continue
    for a_,b_ in VEC.values():
        n=(c[0]+a_,c[1]+b_)
        if n in H and n not in inner: inner[n]=inner[c]+1; q.append(n)
trunks={(x,z) for (x,y,z),v in G.items() if OWN.get((x,y,z))=='forest' and base(v)=='spruce_log' and (x,y-1,z) in G and OWN.get((x,y-1,z))!='forest' or ((x,y,z) in G and OWN.get((x,y,z))=='forest' and base(G[x,y,z])=='spruce_log' and 'axis=y' in G[x,y,z] and False)}
trunks={(x,z) for (x,y,z),v in G.items() if OWN.get((x,y,z))=='forest' and base(v)=='spruce_log' and base(G.get((x,y-1,z),''))!='spruce_log'}
cell={}
for t in trunks: cell.setdefault((t[0]//8,t[1]//8),[]).append(t)
def nearest(x,z):
    best=None; bd=49
    for i in(-1,0,1):
        for j in(-1,0,1):
            for t in cell.get((x//8+i,z//8+j),[]):
                d=(t[0]-x)**2+(t[1]-z)**2
                if d<bd: bd=d; best=t
    return best
doomed={t for t in trunks if R.random()<max(0.0,min(.88,.88*(1-inner.get(t,40)/28)))}
cut=0
for k,v in list(G.items()):
    if OWN.get(k) in('forest','snow') and (base(v).endswith('leaves') or base(v)=='spruce_log' or base(v)=='snow'):
        t=nearest(k[0],k[2])
        if t in doomed: del G[k]; OWN.pop(k,None); cut+=1
print('forest thinning: trees',len(trunks),'removed',len(doomed),'blocks',cut)
seen2={k for k in G if OWN.get(k)=='ground'}; st2=list(seen2)
while st2:
    x,y,z=st2.pop()
    for a_,b_,c_ in N6:
        n=(x+a_,y+b_,z+c_)
        if n in G and n not in seen2: seen2.add(n); st2.append(n)
for k in [k for k in G if k not in seen2 and OWN.get(k) in('forest','decor','snow')]: del G[k]; OWN.pop(k,None)
# ---------- life for the vanilla villager AI: bells (meeting points) and enough beds ----------
FLOORS=('_planks','_wood')
def air(k): return k not in G
def solidwall(k): return k in G and full(G,k) and 'leaves' not in G[k] and base(G[k]) not in('glass_pane',)
doors=[k for k,v in G.items() if base(v)=='spruce_door' and 'half=lower' in v]
def near_door(x,y,z): return any(abs(d[0]-x)<=3 and abs(d[2]-z)<=3 and d[1]==y for d in doors)
bedcells=[k for k,v in G.items() if base(v).endswith('_bed')]
people=set((e['pos'][0],e['pos'][2]) for e in ENT2)
cands=[]
for (x,z),h in H.items():
    y=h+1; fl=G.get((x,h,z),'')
    if not(base(fl).endswith('_planks') or base(fl).startswith('stripped_') and base(fl).endswith('_wood')): continue
    if not(air((x,y,z)) and air((x,y+1,z))): continue
    if not any((x,y+t,z) in G for t in range(2,14)): continue
    for d,(a_,b_) in VEC.items():
        hx,hz=x+a_,z+b_; bx,bz=x+2*a_,z+2*b_
        fh=G.get((hx,H.get((hx,hz),-9),hz),'')
        if not(base(fh).endswith('_planks') or base(fh).startswith('stripped_') and base(fh).endswith('_wood')): continue
        if H.get((hx,hz))!=h or not(air((hx,y,hz)) and air((hx,y+1,hz))): continue
        if not(solidwall((bx,y,bz)) and solidwall((bx,y+1,bz))): continue
        if near_door(x,y,z) or near_door(hx,y,hz): continue
        if any(abs(p[0]-x)<=1 and abs(p[1]-z)<=1 or abs(p[0]-hx)<=1 and abs(p[1]-hz)<=1 for p in people): continue
        cands.append((x,z,d,y))
R.shuffle(cands); placed=[(k[0],k[2]) for k in bedcells]; added=0; COLS=['red','blue','green','white','purple','yellow','cyan','orange']
for x,z,d,y in cands:
    a_,b_=VEC[d]; cells=[(x,z),(x+a_,z+b_)]
    if added>=46: break
    if any(abs(c[0]-p[0])<=1 and abs(c[1]-p[1])<=1 for c in cells for p in placed): continue
    if any(not air((c[0],y,c[1])) for c in cells): continue
    col=R.choice(COLS)
    G[x,y,z]=f'{col}_bed[facing={d},part=foot]'; G[x+a_,y,z+b_]=f'{col}_bed[facing={d},part=head]'
    OWN[x,y,z]=OWN[x+a_,y,z+b_]='home'; placed+=cells; added+=1
def free_ground(x,z):
    h=H.get((x,z))
    return h is not None and (x,h,z) in G and (x,z) not in river and air((x,h+1,z)) and air((x,h+2,z)) and all(air((x+i,H.get((x+i,z+k),0)+1,z+k)) for i in(-1,0,1) for k in(-1,0,1))
bells=[]
for tx,tz in ((90,74),(106,86),(108,10)):
    done=False
    for r in range(0,16):
        for dx in range(-r,r+1):
            for dz in range(-r,r+1):
                if max(abs(dx),abs(dz))==r and not done and free_ground(tx+dx,tz+dz):
                    x,z=tx+dx,tz+dz; h=H[x,z]; G[x,h+1,z]='bell[attachment=floor,facing=north]'; OWN[x,h+1,z]='bell'; bells.append((x,z)); done=True
connections(G); stair_shapes(G)
# people: all sellers stay, the rest is thinned to a sane total
pin=[e for e in ENT2 if e['still']]; rest=[e for e in ENT2 if not e['still']]
for e in rest:
    if e['prof'] not in('farmer','none'): e['prof']='none'      # free workstations are taken by the unemployed, as in vanilla
babies=[e for e in rest if e['baby']]; adults=[e for e in rest if not e['baby']]
def spread(pool,n,start):
    out=list(start); pool=pool[:]
    while pool and len(out)-len(start)<n:
        best=max(pool,key=lambda e:min([(e['pos'][0]-o['pos'][0])**2+(e['pos'][2]-o['pos'][2])**2 for o in out] or [1e9])); out.append(best); pool.remove(best)
    return out[len(start):]
pickA=spread(adults,50,pin); pickB=spread(babies,12,pin+pickA)
ENTS=pin+pickA+pickB
for e in ENTS: e['still']=False
DOORS=[]
for k,s in G.items():
    if base(s)=='spruce_door' and 'half=lower' in s:
        f=props(s)['facing']; a,b=VEC[f]; DOORS.append(('door',(k[0]-a,k[1],k[2]-b)))
SPAWN=(78,H[78,174]+1,174)
pickle.dump(dict(G=G,OWN=OWN,BE=BE,ENTS=ENTS,H=H,SPAWN=SPAWN,LAUNCHERS=LAUNCHERS,CLASH=[],DOORS=DOORS,SHOPS=[],REMOVED={},path=path,river=river,lake=set(),KEEP=set(),STREETS={},SITES=SITES),open(WORK/'final.pkl','wb'))
print('beds added',added,'bells',bells,'beds total',sum('part=head' in v for v in G.values()));print('blocks',len(G),'villagers',len(ENTS),'pinned',len(pin),'sites',SITES)
