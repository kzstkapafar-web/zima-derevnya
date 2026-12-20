# turn every decorative shape into a block that exists in vanilla, then drop floating vegetation
def setk(k,m,s=''): dict.__setitem__(V,k,(m,s)); OWN.setdefault(k,'decor')
N6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
MAP=dict(orn_red='red_concrete',orn_gold='ochre_froglight',orn_blue='sea_lantern',orn_white='pearlescent_froglight',orn_purple='purple_concrete',dark_leaves='dark_oak_leaves',
         berry_leaves='flowering_azalea_leaves',fire='campfire',ice_rod='end_rod',door='spruce_door',window='yellow_stained_glass',garland='spruce_leaves')
for k,(m,s) in list(V.items()):
    if s!='bulb': continue
    x,y,z=k; host=None
    for a,b,c in N6:
        n=V.get((x+a,y+b,z+c))
        if n and (n[0].endswith('leaves') or n[0].endswith('_log')) and n[1]=='': host=(x+a,y+b,z+c); break
    del V[k]; CUT.discard(k)
    if host: setk(host,{'glowstone':'ochre_froglight'}.get(m,m))
STONE={'stone_bricks','mossy_stone_bricks','cobblestone','andesite','bricks','deepslate_tiles'}
SLAB=STONE|{'spruce_planks','oak_planks','birch_planks','dark_oak_planks','mangrove_planks','dark_prismarine','smooth_quartz'}
WOOD={'spruce_planks','oak_planks','birch_planks','dark_oak_planks','mangrove_planks'}
for k,(m,s) in list(V.items()):
    x,y,z=k
    if s=='bow': m,s=('yellow_wool' if m=='gold_block' else m if m.endswith('wool') else 'red_wool'),'carpet'
    elif s=='bush':
        if m in('red_concrete','blue_concrete','purple_concrete'): s='candle'
        else: s=''
    elif s=='panel': s=''
    elif s.startswith('wr_'): m,s='berry_leaves',''
    elif s.startswith('gl_'): m,s=('ochre_froglight' if (x+z)%3==0 else 'spruce_leaves'),''
    elif s.startswith('fb_'): m,s='berry_leaves',''
    elif s.startswith('th_'): m='spruce_planks'
    if s in('slab','slabT') and m not in SLAB:
        if m.endswith('_wool') and V.get((x,y-1,z),('',''))[0].endswith('_planks') and V[x,y-1,z][1]=='': s='bed'
        elif m=='snow_block': m='smooth_quartz'
        elif m=='stripped_spruce_log': m='spruce_planks'
        else: s=''
    if s=='carpet' and m=='gold_block': m='yellow_wool'
    if s=='post' and m not in STONE: s='fence' if m in WOOD else ''
    if s=='fence' and m in STONE: s='post'
    if s=='fence' and m not in WOOD: s=''
    setk(k,MAP.get(m,m),s)
# ground connectivity: remove leaves / snow that hang in the air
def connected():
    seen={k for k in V if OWN.get(k)=='ground'}; st=list(seen)
    while st:
        x,y,z=st.pop()
        for a,b,c in N6:
            n=(x+a,y+b,z+c)
            if n in V and n not in seen: seen.add(n); st.append(n)
    return seen
ok=connected(); REMOVED=0
for k in [k for k in V if k not in ok]:
    if V[k][0].endswith('leaves') or V[k][1]=='layer': del V[k]; CUT.discard(k); REMOVED+=1

def solid_top(k): return k in V and V[k][1] in('','slabT')
for k in [k for k,(m,s) in V.items() if s=='layer']:
    x,y,z=k; b=(x,y-1,z)
    if not solid_top(b):
        del V[k]; CUT.discard(k)
        if b in V and V[b][1]=='slab': setk(b,'smooth_quartz','slab')
for k in [k for k,(m,s) in V.items() if s=='candle']:
    b=(k[0],k[1]-1,k[2])
    if not(solid_top(b) or (b in V and V[b][1] in('fence','post'))): del V[k]
ok=connected()
for k in [k for k in V if k not in ok and OWN.get(k)=='tree']: del V[k]; REMOVED+=1
# nobody may stand inside a block or in the air
def _pass(k): return k not in V or V[k][1] in('carpet','layer','rail','crop') or V[k][1].startswith('th_') or V[k][0]=='spruce_door'
def _ok(x,y,z): return _pass((x,y,z)) and _pass((x,y+1,z)) and (x,y-1,z) in V and V[x,y-1,z][1] not in('fence','post')
for k,e in list(ENT.items()):
    if _ok(*k): continue
    del ENT[k]; x,y,z=k
    for a,c,d in sorted(((a,c,d) for a in range(-3,4) for c in range(-3,4) for d in(0,1,-1)),key=lambda t:abs(t[0])+abs(t[1])+abs(t[2])):
        if _ok(x+a,y+d,z+c) and (x+a,y+d,z+c) not in ENT: ENT[x+a,y+d,z+c]=e; break
# concrete carpets/beds and wool stairs do not exist in the game
for k,(m,s) in list(V.items()):
    if s in('carpet','bed') and m.endswith('_concrete'): setk(k,m.replace('_concrete','_wool'),s)
    elif s.startswith('st_') and m.endswith('_wool'): setk(k,'mangrove_planks',s)
# no overhanging branches inside the maze
for k in [k for k in V if 20<=k[0]<=42 and -2<=k[2]<=18 and OWN.get(k)=='forest']: del V[k]
# every seller outside the shops gets the workstation of the profession
jobs={'farmer':'composter','butcher':'smoker','fisherman':'barrel','shepherd':'loom','cartographer':'cartography_table'}
for x,y,z,kind in SELL:
    if kind=='stall':
        k=(x-1,4,z-3); prof=ENT[x,4,z-3][0]; setk(k,jobs[prof]); OWN[k]='stalls'
setk((91,4,154),'stone_bricks'); setk((91,5,154),'cartography_table'); OWN[91,4,154]=OWN[91,5,154]='railway'
