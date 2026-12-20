# automatic inspection of the build
from world import *
from collections import Counter, deque
FULL=lambda k: k in V and V[k][1]==''
def topface(k):
    if k not in V: return False
    m,s=V[k]; return s in('','slabT') 
bad=Counter(); where={}
def flag(t,k): bad[t]+=1; where.setdefault(t,[]).append((k,V.get(k),OWN.get(k)))
for k,(m,s) in V.items():
    x,y,z=k; b=(x,y-1,z); a=(x,y+1,z)
    if s=='layer' and not topface(b): flag('snow_layer_unsupported',k)
    if s=='lantern' and not (topface(b) or (b in V and V[b][1] in('fence','post')) or (a in V and (V[a][1] in('','slab','fence','post') or V[a][1].startswith('st_')))): flag('lantern_floating',k)
    if s in('carpet','candle','cake','crop') and b not in V: flag(s+'_unsupported',k)
    if s=='candle' and b in V and V[b][1] not in('','slabT','fence','post'): flag('candle_bad_support',k)
    if s=='rail' and not FULL(b): flag('rail_unsupported',k)
    if s=='bed' and not topface(b): flag('bed_unsupported',k)
    if m=='spruce_door' and y==4 and not FULL(b) and V.get(b,('',''))[0]!='spruce_door': flag('door_unsupported',k)
ok=connected()
for k in V:
    if k not in ok: flag('floating_block',k)
def passable(k):
    if k not in V: return True
    m,s=V[k]; return s in('carpet','layer','rail','crop','ladder_w') or s.startswith('th_') or m=='spruce_door'
def floor(k): return k in V and not passable(k) and V[k][1] not in('fence','post')
def stand(k):
    x,y,z=k; return passable(k) and passable((x,y+1,z)) and (floor((x,y-1,z)) or ladder(k) or ladder((x,y-1,z)))
def ladder(k): return V.get(k,('',''))[1]=='ladder_w'
for (x,y,z),e in ENT.items():
    if not (passable((x,y,z)) and passable((x,y+1,z))): flag('villager_inside_block',(x,y,z))
    elif (x,y-1,z) not in V: flag('villager_in_air',(x,y,z))
SPAWN=(78,H[78,174]+1,174); seen={SPAWN}; q=deque([SPAWN])
while q:
    x,y,z=q.popleft()
    if ladder((x,y,z)):
        for n in ((x,y+1,z),(x,y-1,z)):
            if n not in seen and stand(n): seen.add(n); q.append(n)
    for a,c in ((1,0),(-1,0),(0,1),(0,-1)):
        for d in (0,1,-1):
            n=(x+a,y+d,z+c)
            if n not in seen and stand(n): seen.add(n); q.append(n); break
def reach(x,y,z,r=1): return any((x+a,y+d,z+c) in seen for a in range(-r,r+1) for c in range(-r,r+1) for d in (-1,0,1))
unreach=[s for s in SELL if not reach(*s[:3])]
doors={(k[0],k[2]):k for k,v in V.items() if v[0]=='spruce_door'}
nodoor=[k for k in doors.values() if not reach(k[0],4 if k[1]<6 else 6,k[2],1)]
lonely=[k for k in ENT if not reach(*k,1)]
beds=[k for k,v in V.items() if v[1]=='bed']
nobed=[k for k in beds if not reach(k[0],k[1],k[2],2)]
star=sum(1 for k,v in V.items() if k[1]>=53 and v[0]=='ochre_froglight' and OWN.get(k)=='tree')
lit=sum(1 for k,v in V.items() if v[0] in('ochre_froglight','sea_lantern','pearlescent_froglight') and OWN.get(k)=='tree')
holes=0
for a,b,c,d,g in ROOFS:
    for x in range(a,c+1):
        for z in range(b,d+1):
            if not any((x,y,z) in V for y in range(g+4,g+30)): holes+=1
uneven=sum(len({H.get((x,z)) for x in range(a,c+1) for z in range(b,d+1)})>1 for a,b,c,d,t in RECTS)
overlap=[(p[4],q_[4]) for i,p in enumerate(RECTS) for q_ in RECTS[i+1:] if p[0]<=q_[2] and q_[0]<=p[2] and p[1]<=q_[3] and q_[1]<=p[3]]
WOOD='spruce oak birch dark_oak mangrove'.split()
SL=[w+'_planks' for w in WOOD]+['dark_prismarine','deepslate_tiles','smooth_quartz','stone_bricks','mossy_stone_bricks','cobblestone','andesite','bricks']
def real(m,s):
    if s=='': return m in SL or m.endswith(('_wool','_log','_leaves','_concrete','_terracotta','_froglight','_table','_ice','furnace')) or m in {'snow_block','dirt','stone','gravel','dirt_path','gold_block','glowstone','barrel','bookshelf','pumpkin','glass','yellow_stained_glass','spruce_door','sea_lantern','farmland','water','composter','smoker','lectern','cauldron','loom','stonecutter','grindstone','anvil','bell'}
    if s in('slab','slabT') or s.startswith('st_'): return m in SL
    if s=='fence': return m.endswith('_planks')
    if s=='post': return m in('stone_bricks','mossy_stone_bricks','cobblestone','andesite','bricks','deepslate_tiles')
    if s.startswith('th_'): return m.endswith('_planks')
    if s in('carpet','bed'): return m.endswith('_wool')
    return {'ladder_w':m=='spruce_planks','layer':m=='snow_block','lantern':m=='lantern','candle':m.endswith(('_wool','_concrete')),'cake':m=='white_wool','fire':m=='campfire','rod':m=='end_rod','rail':m=='rail','crop':m in('wheat','carrots')}.get(s,False)
FAKE=Counter((m,s) for m,s in V.values() if not real(m,s))
if __name__=='__main__':
    print('not vanilla',FAKE.most_common(20))
    print('size',max(k[0] for k in H)-min(k[0] for k in H)+1,max(k[1] for k in H)-min(k[1] for k in H)+1,'blocks',len(V),'villagers',len(ENT),'walkers',WALK,'sellers',len(SELL),'removed_floating_veg',REMOVED)
    print('issues',dict(bad))
    for t,l in where.items(): print(t,Counter(o for _,_,o in l).most_common(6),l[:3])
    print('clashes',CLASH.most_common(25))
    print('unreachable sellers',unreach); print('unreachable doors',len(nodoor),nodoor[:8])
    print('villagers nobody can reach',len(lonely),lonely[:6],'| beds',len(beds),'unreachable',len(nobed),nobed[:4],'| star blocks',star,'| tree lights',lit)
    print('roof holes',holes,'uneven',uneven,'overlap',overlap)
    print('reach cells',len(seen),'z',min(k[2] for k in seen),max(k[2] for k in seen),'x',min(k[0] for k in seen),max(k[0] for k in seen))
if __name__=='__main__':
    lane=[(x,4,z) for x in range(21,42) for z in range(-1,18) if (x,4,z) not in V]
    print('maze corridor cells',len(lane),'unreachable',sum(k not in seen for k in lane))
