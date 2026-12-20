VEC={'north':(0,-1),'south':(0,1),'east':(1,0),'west':(-1,0)}; OPP={'north':'south','south':'north','east':'west','west':'east'}; CCW={'north':'west','west':'south','south':'east','east':'north'}
def base(s): return s.split('[')[0]
def props(s): return dict(p.split('=') for p in s[s.index('[')+1:-1].split(',')) if '[' in s else {}
def state(n,p): return n+('['+','.join(f'{k}={v}' for k,v in sorted(p.items()))+']' if p else '')
THIN={'lantern','iron_chain','ladder','repeater','campfire','rail','water','candle','cake','farmland','wheat','carrots','potatoes','beetroots','lectern','grindstone','anvil','cauldron','brewing_stand','bell','lightning_rod','end_rod','pointed_dripstone','composter','stonecutter','snow','bed'}
def full(G,k):
    s=G.get(k)
    if not s: return False
    n=base(s)
    return not(n in THIN or n.startswith('potted_') or n.endswith('candle') or n.endswith(('_stairs','_slab','_wall','_fence','_trapdoor','_door','_pane','_carpet','_bed','_button','_sign','_banner','_plate','_gate')) or n in('glass_pane',))
def connections(G):
    for (x,y,z),s in list(G.items()):
        n=base(s); p=props(s)
        near={d:(x+a,y,z+b) for d,(a,b) in VEC.items()}
        if n.endswith('_fence') and not n.endswith('_gate'):
            for d,k in near.items(): p[d]='true' if (full(G,k) and 'leaves' not in G[k]) or base(G.get(k,'')).endswith('_fence') else 'false'
        elif n.endswith('_pane') or n=='iron_bars':
            for d,k in near.items(): p[d]='true' if full(G,k) or base(G.get(k,'')).endswith(('_pane','_wall')) else 'false'
        elif n.endswith('_wall'):
            for d,k in near.items(): p[d]='low' if full(G,k) or base(G.get(k,'')).endswith(('_wall','_pane')) else 'none'
            on=sorted(d for d in p if p[d]=='low')
            p['up']='false' if on in(['east','west'],['north','south']) and (x,y+1,z) not in G else 'true'
        else: continue
        G[x,y,z]=state(n,p)
def stair_shapes(G):
    def st(k):
        s=G.get(k,''); return (props(s)['facing'],props(s)['half']) if base(s).endswith('_stairs') else None
    for (x,y,z),s in list(G.items()):
        me=st((x,y,z))
        if not me: continue
        f,h=me; dx,dz=VEC[f]; shape='straight'
        def can(d):
            a,b=VEC[d]; return st((x+a,y,z+b))!=(f,h)
        front,back=st((x+dx,y,z+dz)),st((x-dx,y,z-dz))
        if front and front[1]==h and front[0] not in(f,OPP[f]) and can(OPP[front[0]]): shape='outer_left' if front[0]==CCW[f] else 'outer_right'
        elif back and back[1]==h and back[0] not in(f,OPP[f]) and can(back[0]): shape='inner_left' if back[0]==CCW[f] else 'inner_right'
        p=props(s); p['shape']=shape; G[x,y,z]=state(base(s),p)
