import sys
from paths import *
sys.path.insert(0,str(PIPE.parent/'generator'))
from world import *
import pickle, random
from collections import Counter
rnd=random.Random(11)
VEC={'north':(0,-1),'south':(0,1),'east':(1,0),'west':(-1,0)}; LET={'n':'north','s':'south','e':'east','w':'west'}; OPP={'north':'south','south':'north','east':'west','west':'east'}
NOS={'stone_bricks':'stone_brick','mossy_stone_bricks':'mossy_stone_brick','bricks':'brick','deepslate_tiles':'deepslate_tile','red_nether_bricks':'red_nether_brick','mud_bricks':'mud_brick','tuff_bricks':'tuff_brick','polished_blackstone_bricks':'polished_blackstone_brick','nether_bricks':'nether_brick'}
def fam(m,kind):
    if m.endswith('_planks'): b=m[:-7]
    elif m.startswith('stripped_') and m.endswith('_log'): b=m[9:-4]
    elif m in NOS: b=NOS[m]
    else: b=m
    return f'{b}_{kind}'
def color(m): return m.rsplit('_',1)[0] if m.endswith(('_wool','_concrete')) else 'white'
PLAIN={'barrel':'barrel[facing=up]','hay_block':'hay_block[axis=y]','furnace':'furnace[facing=south,lit=false]','smoker':'smoker[facing=south,lit=false]','blast_furnace':'blast_furnace[facing=south,lit=false]',
 'lectern':'lectern[facing=south]','loom':'loom[facing=south]','stonecutter':'stonecutter[facing=south]','anvil':'anvil[facing=east]','grindstone':'grindstone[face=floor,facing=south]','chest':'chest[facing=south]',
 'carved_pumpkin':'carved_pumpkin[facing=south]','farmland':'farmland[moisture=7]','campfire':'campfire[lit=true,facing=north]'}
def solid(k):
    v=V.get(k); return bool(v) and v[1] in('','slabT','post','fence') and v[0] not in('water',)
G2={}; BE2={}; doors={}; beds=[]
for k,(m,s) in V.items():
    x,y,z=k; own=OWN.get(k)
    if s=='':
        if m=='snow_block' and own=='ground':
            above=V.get((x,y+1,z)); G2[k]='grass_block[snowy=%s]'%('true' if (above is None or above[1]=='layer') else 'false')
            if above is None: G2[(x,y+1,z)]='snow[layers=%d]'%(2 if rnd.random()<.25 else 1)
        elif m=='spruce_door': doors.setdefault((x,z),[]).append(y)
        elif m=='yellow_stained_glass': G2[k]='glass_pane'
        elif m.endswith('leaves'): G2[k]=m+'[persistent=true]'
        elif m=='bell': G2[k]='bell[attachment=%s,facing=north]'%('ceiling' if solid((x,y+1,z)) else 'floor')
        elif m in PLAIN: G2[k]=PLAIN[m]
        elif m=='rail': G2[k]='rail[shape=east_west]'
        elif m=='water': G2[k]='water'
        else: G2[k]=m
    elif s=='layer': G2[k]='snow[layers=1]'
    elif s in('slab','slabT'): G2[k]=f'{fam(m,"slab")}[type={"bottom" if s=="slab" else "top"}]'
    elif s.startswith('st_'): G2[k]=f'{fam(m,"stairs")}[facing={LET[s[3]]},half=bottom]'
    elif s=='fence': G2[k]=fam(m,'fence')
    elif s=='post': G2[k]=fam(m,'wall') if m not in('spruce_planks','oak_planks','birch_planks','dark_oak_planks','mangrove_planks') else fam(m,'fence')
    elif s.startswith('th_'): G2[k]=f'{fam(m,"trapdoor")}[facing={OPP[LET[s[3]]]},half=bottom,open=true]'
    elif s=='carpet': G2[k]=f'{color(m) if m.endswith("_wool") else "yellow"}_carpet'
    elif s=='lantern':
        up=V.get((x,y+1,z)); dn=V.get((x,y-1,z))
        hang=bool(up) and (up[1] in('','slab','fence','post') or up[1].startswith('st_')) and up[0]!='water'
        stand=bool(dn) and dn[1] in('','slabT','fence','post')
        G2[k]='lantern[hanging=%s]'%('true' if hang and not stand else 'false')
    elif s=='crop': G2[k]={'wheat':'wheat[age=7]','carrots':'carrots[age=7]','potatoes':'potatoes[age=7]','beetroots':'beetroots[age=3]'}[m]
    elif s=='rod': G2[k]='end_rod[facing=up]'
    elif s=='rail': G2[k]='rail[shape=east_west]'
    elif s=='candle': G2[k]=f'{"white" if m=="white_wool" else color(m)}_candle[candles={rnd.choice([1,2,3])},lit=true]'
    elif s=='cake': G2[k]='cake'
    elif s=='fire': G2[k]='campfire[lit=true,facing=north]'
    elif s=='ladder_w': G2[k]='ladder[facing=east]'
    elif s=='bed': beds.append(k)
    else: raise SystemExit(f'unmapped {m} {s}')
# doors: two cells -> lower/upper, outside = the side whose floor is not wooden
WOODFLOOR=('planks','stripped')
for (x,z),ys in doors.items():
    ys=sorted(ys); lo=ys[0]; out=None
    for d,(a,b) in VEC.items():
        fl=V.get((x+a,lo-1,z+b)) or ('','')
        if fl[0] and not any(t in fl[0] for t in WOODFLOOR) and (x+a,lo,z+b) not in V: out=d
    out=out or 'south'; f=OPP[out]
    G2[(x,lo,z)]=f'spruce_door[facing={f},half=lower,hinge=left]'; G2[(x,lo+1,z)]=f'spruce_door[facing={f},half=upper,hinge=left]'
# beds: runs of 2-3 cells -> one proper bed (pillow = white cell)
seen=set()
for k in beds:
    if k in seen: continue
    comp=[k]; seen.add(k); st=[k]
    while st:
        c=st.pop()
        for d,(a,b) in VEC.items():
            n=(c[0]+a,c[1],c[2]+b)
            if n in beds and n not in seen: seen.add(n); comp.append(n); st.append(n)
    white=[c for c in comp if V[c][0]=='white_wool']; head=white[0] if white else comp[-1]
    foot=[c for c in comp if c!=head and abs(c[0]-head[0])+abs(c[2]-head[2])==1]
    if not foot: continue
    foot=foot[0]; dx,dz=head[0]-foot[0],head[2]-foot[2]; face=[d for d,v in VEC.items() if v==(dx,dz)][0]
    col=color(V[foot][0]) if V[foot][0]!='white_wool' else 'white'
    G2[foot]=f'{col}_bed[facing={face},part=foot]'; G2[head]=f'{col}_bed[facing={face},part=head]'
# people
JOB={'smoker','lectern','cartography_table','fletching_table','cauldron','loom','smithing_table','grindstone','stonecutter','blast_furnace','composter','brewing_stand','barrel'}
ENT2=[]
for (x,y,z),(prof,kid,face,santa) in ENT.items():
    yaw={'s':0,'e':-90,'w':90,'n':180}.get(face,0)
    if santa: ENT2.append(dict(kind='santa',pos=(x,y,z),yaw=yaw,prof=None,baby=False,still=True)); continue
    pin=bool(prof) and any(V.get((x+a,y+d,z+b),('',''))[0] in JOB for a in(-2,-1,0,1,2) for b in(-2,-1,0,1,2) for d in(0,-1))
    ENT2.append(dict(kind='villager',pos=(x,y,z),yaw=yaw,prof=prof or 'none',baby=bool(kid),still=pin))
pickle.dump(dict(G2=G2,BE2=BE2,ENT2=ENT2,H=H,OWN=dict(OWN),V=dict(V),path=set(path),river=set(river),plaza=set(plaza)),open(WORK/'conv.pkl','wb'))
print('blocks',len(G2),'entities',len(ENT2),'pinned',sum(e['still'] for e in ENT2),'beds',sum('_bed[' in s and 'head' in s for s in G2.values()),'doors',len(doors))
