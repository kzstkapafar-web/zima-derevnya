from paths import *
import pickle, json, sys
from collections import Counter, deque
globals().update(pickle.load(open(__import__('os').environ.get('XMAS_MODEL',str(WORK/'final.pkl')),'rb')))
REG={b['name']:b for b in json.load(open(REGISTRY))}
def base(s): return s.split('[')[0]
def props(s): return dict(p.split('=') for p in s[s.index('[')+1:-1].split(',')) if '[' in s else {}
VEC={'north':(0,-1),'south':(0,1),'east':(1,0),'west':(-1,0)}; OPP={'north':'south','south':'north','east':'west','west':'east'}
bad=Counter(); where={}
def flag(t,k): bad[t]+=1; where.setdefault(t,[]).append(k)
# 1. every block and every property exists in 1.21.11
for k,s in G.items():
    n=base(s)
    if n not in REG: flag('unknown block '+n,k); continue
    st={x['name']:x for x in REG[n]['states']}
    for pk,pv in props(s).items():
        if pk not in st: flag(f'{n} has no property {pk}',k)
        elif pv not in (st[pk].get('values') or ['true','false']): flag(f'{n}.{pk}={pv} invalid',k)
for k,s in G.items():
    if base(s).endswith('leaves') and 'persistent=true' not in s: flag('leaves would decay',k)
# 2. support rules
def at(k,dx=0,dy=0,dz=0): return G.get((k[0]+dx,k[1]+dy,k[2]+dz))
def fullb(s): return s is not None and not base(s).endswith(('_stairs','_slab','_wall','_fence','_trapdoor','_door','_pane','_carpet','_bed','_button','_sign','_banner','_plate','_gate')) and base(s) not in('lantern','iron_chain','ladder','repeater','dispenser_','campfire','rail','water','candle','cake','farmland','lectern','grindstone','anvil','cauldron','brewing_stand','bell','lightning_rod','end_rod','pointed_dripstone','composter','stonecutter','snow','wheat','carrots','potatoes','beetroots') and not base(s).startswith('potted_') and not base(s).endswith('candle')
def sturdy_up(s):
    if s is None: return False
    n=base(s); p=props(s)
    if fullb(s) or n in('dispenser','composter'): return True
    if n.endswith('_slab'): return p.get('type')!='bottom'
    if n.endswith('_stairs'): return p.get('half')=='top'
    if n.endswith('_trapdoor'): return p.get('half')=='top' and p.get('open')=='false'
    return n.endswith(('_fence','_wall','campfire'))
def sturdy_down(s):
    if s is None: return False
    n=base(s); p=props(s)
    if fullb(s): return True
    if n.endswith('_slab'): return p.get('type')!='top'
    if n.endswith('_stairs'): return p.get('half')!='top'
    return n.endswith(('_fence','_wall','iron_chain'))
for k,s in G.items():
    n=base(s); p=props(s); below=at(k,0,-1); above=at(k,0,1)
    if n=='lantern':
        if p.get('hanging')=='true' and not sturdy_down(above): flag('lantern hanging in air',k)
        if p.get('hanging')!='true' and not sturdy_up(below): flag('lantern without support',k)
    elif n.endswith('_button') and p.get('face')=='wall':
        dx,dz=VEC[p['facing']]; 
        if not fullb(G.get((k[0]-dx,k[1],k[2]-dz))): flag('button without wall',k)
    elif n.endswith(('_wall_sign','_wall_banner')):
        dx,dz=VEC[p['facing']]
        if not fullb(G.get((k[0]-dx,k[1],k[2]-dz))): flag('sign/banner without wall',k)
    elif n=='ladder':
        dx,dz=VEC[p['facing']]
        if not fullb(G.get((k[0]-dx,k[1],k[2]-dz))): flag('ladder without wall',k)
    elif n=='pointed_dripstone' and not sturdy_down(above): flag('dripstone hanging in air',k)
    elif n in('repeater','rail') and not sturdy_up(below): flag(n+' without support',k)
    elif n.endswith('_pressure_plate') and not sturdy_up(below): flag('pressure plate without support',k)
    elif n.endswith('_carpet') and below is None: flag('carpet in air',k)
    elif n=='snow' and (not sturdy_up(below) or base(below) in('packed_ice','blue_ice','ice')): flag('snow layer without support',k)
    elif n.endswith('candle') and not sturdy_up(below): flag('candle without support',k)
    elif n=='cake' and not sturdy_up(below): flag('cake without support',k)
    elif n in('wheat','carrots','potatoes','beetroots') and base(below or '')!='farmland': flag('crop without farmland',k)
    elif n=='gravel' and below is None: flag('gravel would fall',k)
    elif n.endswith('_door') and p.get('half')=='lower' and not (fullb(below) or sturdy_up(below)): flag('door without floor',k)
    elif n.endswith('_bed'):
        dx,dz=VEC[p['facing']]; o=(k[0]+(dx if p['part']=='foot' else -dx),k[1],k[2]+(dz if p['part']=='foot' else -dz))
        if base(G.get(o,''))!=n: flag('bed is missing its other half',k)
# 3. nothing floats
seen={k for k in G if OWN[k]=='ground'}; st=list(seen)
while st:
    x,y,z=st.pop()
    for a,b,c in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
        n=(x+a,y+b,z+c)
        if n in G and n not in seen: seen.add(n); st.append(n)
for k in G:
    if k not in seen: flag('floating '+OWN[k],k)
# 4. walking: passable / floor
def passable(s):
    if s is None: return True
    n=base(s); p=props(s)
    if n=='snow': return int(p.get('layers','1'))<=4
    return n.endswith(('_carpet','_door','_sign','_banner','_button','_pressure_plate','_gate','candle','potted_','lantern')) or n.startswith('potted_') or n in('rail','wheat','carrots','potatoes','beetroots','repeater','bell') or (n.endswith('_trapdoor') and p.get('open')=='true')
def floor(s):
    if s is None: return False
    n=base(s)
    return not passable(s) and not n.endswith(('_fence','_wall','_pane')) and n not in('iron_chain','water') or n=='snow' or n=='water'
def stand(x,y,z): return passable(G.get((x,y,z))) and passable(G.get((x,y+1,z))) and (floor(G.get((x,y-1,z))) or base(G.get((x,y,z),''))=='ladder')
def climbable(k): return base(G.get(k,''))=='ladder'
start=SPAWN; reach={start}; q=deque([start])
while q:
    x,y,z=q.popleft()
    if climbable((x,y,z)):
        for n in ((x,y+1,z),(x,y-1,z)):
            if n not in reach and (stand(*n) or climbable(n)): reach.add(n); q.append(n)
    for a,c in ((1,0),(-1,0),(0,1),(0,-1)):
        for d in (0,1,-1,2):
            n=(x+a,y+d,z+c)
            if n not in reach and (stand(*n) or climbable(n)) and (d<=0 or passable(G.get((x,y+2,z)))):
                reach.add(n); q.append(n); break
def near(pos,r=1): return any((pos[0]+a,pos[1]+d,pos[2]+c) in reach for a in range(-r,r+1) for c in range(-r,r+1) for d in (-1,0,1))
noway=[(t,p) for t,p in DOORS if not near(p,1)]
lost=[e for e in ENTS if e['kind']=='villager' and not e.get('still') and not near(e['pos'],1)]
inblock=[e for e in ENTS if not stand(*e['pos'])]
# 5. fireworks: logic of the redstone chains
fw=[]
for L in LAUNCHERS:
    sx,sy,sz=L['start']; ok=True; notes=[]
    b0=G.get(L['start'])
    if b0!='chiseled_stone_bricks': ok=False; notes.append('нет блока под кнопкой')
    btn=G.get(L['button'])
    if not btn or 'face=wall' not in btn or 'facing=south' not in btn: ok=False; notes.append('кнопка не на стене блока')
    x=sx; delay=None; n=0
    while True:
        r=G.get((x+1,sy,sz))
        if not r or base(r)!='repeater': break
        p=props(r)
        if p['facing']!='west': ok=False; notes.append('повторитель смотрит не туда')
        delay=int(p['delay']); blk=G.get((x+2,sy,sz))
        if blk!='stone_bricks': ok=False; notes.append('нет блока между повторителями')
        for dz in (-1,1):
            dk=(x+2,sy,sz+dz); d=G.get(dk)
            if d!='dispenser[facing=up]': ok=False; notes.append('нет диспенсера')
            elif dk not in BE or len(BE[dk]['Items'])<9: ok=False; notes.append('диспенсер пуст')
            if any(k[0]==dk[0] and k[2]==dk[2] and k[1]>dk[1] for k in G): ok=False; notes.append('над диспенсером есть блок')
        n+=1; x+=2
    fw.append((L['title'],ok,n*2,delay,notes[:2]))
if __name__=='__main__':
    print('blocks',len(G),'| villagers',len(ENTS),'| walkable cells',len(reach))
    print('PROBLEMS:',dict(bad))
    for t,l in where.items(): print(' ',t,Counter(OWN[k] for k in l).most_common(4),l[:2],[G[k] for k in l[:2]])
    print('clashes',Counter((a,b) for a,b,_ in CLASH).most_common(8))
    print('unreachable doors',len(noway),noway[:5],'| lost villagers',len(lost),[e['pos'] for e in lost[:4]],'| villagers in blocks',len(inblock))
    for f in fw: print('firework',f)
    if bad or noway or lost or inblock or not all(f[1] for f in fw): sys.exit('CHECK FAILED')
    print('CHECK OK')
