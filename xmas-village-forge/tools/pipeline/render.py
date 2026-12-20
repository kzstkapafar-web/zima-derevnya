from paths import *
import pickle, math, random, zlib, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
globals().update(pickle.load(open(__import__('os').environ.get('XMAS_MODEL',str(WORK/'final.pkl')),'rb')))
VEC={'north':(0,-1),'south':(0,1),'east':(1,0),'west':(-1,0)}; OPP={'north':'south','south':'north','east':'west','west':'east'}; CCW={'north':'west','west':'south','south':'east','east':'north'}
def name(s): return s.split('[')[0]
def props(s): return dict(p.split('=') for p in s[s.index('[')+1:-1].split(',')) if '[' in s else {}
WOODS=dict(spruce=(114,84,50),oak=(170,136,84),birch=(200,182,128),dark_oak=(70,46,24),mangrove=(122,52,46))
DYE=dict(white=(236,238,240),red=(176,36,36),blue=(50,70,176),green=(60,120,50),yellow=(248,198,40),purple=(120,44,170),magenta=(180,70,180),lime=(110,190,40),cyan=(30,140,150),light_blue=(80,160,220),orange=(240,120,20),pink=(240,140,170),gray=(80,84,88),black=(24,24,28),brown=(110,76,44))
C=dict(cobblestone=(122,120,118),mossy_cobblestone=(104,122,98),stone=(125,125,130),stone_bricks=(136,132,130),mossy_stone_bricks=(112,128,100),cracked_stone_bricks=(126,124,122),chiseled_stone_bricks=(140,136,134),
 andesite=(150,150,150),polished_andesite=(160,160,160),tuff=(108,108,100),tuff_bricks=(114,114,106),polished_tuff=(120,120,112),calcite=(230,230,226),bricks=(164,86,66),mud_bricks=(150,120,92),
 deepslate_tiles=(62,64,74),polished_blackstone=(50,44,52),polished_blackstone_bricks=(48,42,50),blackstone=(42,38,44),red_nether_bricks=(96,28,32),dark_prismarine=(52,104,92),
 oxidized_cut_copper=(82,160,140),smooth_quartz=(232,230,224),quartz=(232,230,224),diorite=(204,204,204),snow_block=(236,242,250),snow=(236,242,250),packed_ice=(150,190,235),blue_ice=(118,166,232),
 dirt=(122,88,62),coarse_dirt=(110,80,58),dirt_path=(160,132,88),packed_mud=(140,104,76),smooth_sandstone=(226,214,170),gold_block=(250,208,64),iron_block=(216,216,216),
 glowstone=(255,214,130),sea_lantern=(176,226,236),shroomlight=(240,150,70),ochre_froglight=(255,214,110),verdant_froglight=(150,230,130),pearlescent_froglight=(238,220,240),
 hay_block=(200,170,40),pumpkin=(230,128,24),carved_pumpkin=(230,128,24),melon=(110,160,40),bookshelf=(170,136,84),barrel=(138,98,56),crafting_table=(176,122,70),chest=(150,100,50),
 white_terracotta=(218,198,180),red_terracotta=(154,58,46),glass=(196,226,240),glass_pane=(205,228,240),spruce_leaves=(36,92,58),dark_oak_leaves=(24,70,48),azalea_leaves=(60,110,56),
 flowering_azalea_leaves=(74,110,66),water=(52,96,200),farmland=(92,60,38),wheat=(216,184,84),carrots=(110,170,60),potatoes=(110,150,60),beetroots=(140,60,70),composter=(122,88,48),
 smoker=(92,84,76),blast_furnace=(100,100,106),lectern=(174,134,82),cartography_table=(104,72,48),fletching_table=(196,176,128),cauldron=(62,62,68),loom=(190,160,116),stonecutter=(128,126,124),
 smithing_table=(66,62,80),grindstone=(150,150,152),anvil=(56,56,62),bell=(240,196,60),rail=(150,150,156),brewing_stand=(150,150,150),note_block=(150,100,60),dispenser=(118,118,120),
 lantern=(255,188,78),flame=(255,150,40),end_rod=(235,245,255),lightning_rod=(190,110,70),iron_chain=(70,76,90),pointed_dripstone=(130,110,90),candle=(236,230,210),grass_block=(236,242,250),white_candle=(236,230,210),red_candle=(200,50,50),blue_candle=(60,90,200),purple_candle=(140,60,170),cake=(240,236,228),furnace=(110,110,114),campfire=(120,84,50),skin=(190,142,112),nose=(160,108,84),eye=(40,70,40),
 coat=(92,148,172),coat2=(62,110,138),fur=(232,238,244),straw=(214,180,80),dkc=(44,40,40),repeater=(150,150,150),ladder=(150,110,60),stone_button=(140,140,140),plant=(60,130,60),pot=(160,90,70))
EMIT={'lantern','flame','glowstone','sea_lantern','shroomlight','ochre_froglight','verdant_froglight','pearlescent_froglight','end_rod'}
ALIAS={'stone_brick':'stone_bricks','mossy_stone_brick':'mossy_stone_bricks','brick':'bricks','deepslate_tile':'deepslate_tiles','red_nether_brick':'red_nether_bricks','mud_brick':'mud_bricks','tuff_brick':'tuff_bricks',
 'polished_blackstone_brick':'polished_blackstone_bricks','cobblestone':'cobblestone','smooth_sandstone':'smooth_sandstone','smooth_quartz':'smooth_quartz','quartz':'quartz','cracked_stone_brick':'cracked_stone_bricks'}
_inf={}
def info(n):
    if n in _inf: return _inf[n]
    m=re.sub(r'_(stairs|slab|wall|fence_gate|fence|trapdoor|door|pressure_plate|button|wall_sign|sign|wall_banner|banner)$','',n)
    m=ALIAS.get(m,m); rgb=None; pat='stone'
    if m in C: rgb=C[m]
    for w,c in WOODS.items():
        if m==w or m==w+'_planks' or m.startswith(w+'_') and 'log' not in m and 'wood' not in m and 'leaves' not in m: rgb=c; pat='plank'
        if re.fullmatch(w+r'_(log|wood)',m) or re.fullmatch(r'stripped_'+w+r'_(log|wood)',m): rgb=tuple(int(v*(1.12 if m.startswith('stripped') else .72)) for v in c); pat='log'
    for d,c in DYE.items():
        if re.fullmatch(d+r'_(wool|carpet|bed|concrete|terracotta)',m): rgb=c; pat='smooth'
        if re.fullmatch(d+r'_stained_glass(_pane)?',m): rgb=c; pat='glass'
    if m.endswith('leaves'): pat='leaf'
    if m in('glass','glass_pane'): pat='glass'
    if m in('bricks','stone_bricks','mossy_stone_bricks','cracked_stone_bricks','deepslate_tiles','red_nether_bricks','mud_bricks','tuff_bricks','polished_blackstone_bricks','chiseled_stone_bricks'): pat='brick'
    if m in('snow_block','snow','packed_ice','blue_ice','calcite','smooth_quartz','quartz','diorite','white_terracotta','red_terracotta','smooth_sandstone','oxidized_cut_copper','dark_prismarine','gold_block','iron_block'): pat='smooth'
    if m in('dirt','coarse_dirt','dirt_path','packed_mud','farmland'): pat='dirt'
    if rgb is None: rgb=C.get(m,(128,128,128)); 
    r=(rgb,pat,m in EMIT or 'froglight' in m or m=='glass_pane' or 'stained_glass' in m and 'pane' in n)
    _inf[n]=r; return r
def tex(m,f,i,j,n):
    rgb,pat,_=info(m); h=(zlib.crc32(f'{m}{f}{i}{j}'.encode())%100)/100; k=1+(h-.5)*.16
    if pat=='plank': k*=.8 if j%2 else 1.04
    elif pat=='log':
        if f==0: rgb=tuple(min(255,int(v*1.25)) for v in rgb) if 0<i<n-1 and 0<j<n-1 else rgb
        else: k*=.76 if i%2 else 1.08
    elif pat=='brick':
        if j%2 and (i+j//2*2)%4==0: k*=1.25
        elif j%2: k*=.86
    elif pat=='leaf': k=.7+h*.6
    elif pat=='smooth': k=1+(h-.5)*.05
    elif pat=='dirt': k=.85+h*.3
    elif pat=='glass':
        if m=='glass' and not(i in(0,n-1) or j in(0,n-1)): return None
        k=1
    if m=='dispenser' and f==0 and 0<i<n-1 and 0<j<n-1: rgb=(30,30,32)
    if m in('smoker','blast_furnace') and f and 0<i<n-1 and j>=n//2: return (255,140,40)
    if m=='farmland' and f==0 and i%2: k*=.75
    if m=='bookshelf' and f and j%3: return [(150,40,40),(50,90,150),(60,120,60),(200,170,90)][int(h*100)%4]
    return tuple(min(255,int(v*k)) for v in rgb)
def side(d): return lambda qx,qz:{'west':qx==0,'east':qx==1,'north':qz==0,'south':qz==1}[d]
def shapes(s):
    n,p=name(s),props(s); b=lambda *x:x+(n,)
    if n.endswith('_stairs'):
        f=p['facing']; top=p['half']=='top'; sh=p.get('shape','straight'); left=CCW[f]
        q={(a,c) for a in(0,1) for c in(0,1) if side(f)(a,c)}
        if sh.startswith('outer'): q={t for t in q if side(left if sh.endswith('left') else OPP[left])(*t)}
        elif sh.startswith('inner'): q|={(a,c) for a in(0,1) for c in(0,1) if side(left if sh.endswith('left') else OPP[left])(a,c)}
        y0,y1=(0,.5) if top else (.5,1)
        return [b(0,.5 if top else 0,0,1,1 if top else .5,1)]+[b(a/2,y0,c/2,(a+1)/2,y1,(c+1)/2) for a,c in q]
    if n.endswith('_slab'): t=p['type']; return [b(0,0 if t!='top' else .5,0,1,1 if t!='bottom' else .5,1)]
    if n.endswith('_fence'):
        l=[b(.375,0,.375,.625,1,.625)]
        for d,(dx,dz) in VEC.items():
            if p.get(d)=='true':
                for y0,y1 in((.375,.5625),(.75,.9375)): l.append(b(*(( .4375,y0,0,.5625,y1,.5) if d=='north' else (.4375,y0,.5,.5625,y1,1) if d=='south' else (0,y0,.4375,.5,y1,.5625) if d=='west' else (.5,y0,.4375,1,y1,.5625))))
        return l
    if n.endswith('_wall'):
        l=[b(.25,0,.25,.75,1,.75)] if p.get('up')=='true' else []
        for d in VEC:
            v=p.get(d,'none')
            if v!='none':
                h=.8125 if v=='low' else 1
                l.append(b(*((.3125,0,0,.6875,h,.5) if d=='north' else (.3125,0,.5,.6875,h,1) if d=='south' else (0,0,.3125,.5,h,.6875) if d=='west' else (.5,0,.3125,1,h,.6875))))
        return l or [b(.25,0,.25,.75,1,.75)]
    if n.endswith('_pane') or n=='iron_bars':
        l=[b(.4375,0,.4375,.5625,1,.5625)]
        for d in VEC:
            if p.get(d)=='true': l.append(b(*((.4375,0,0,.5625,1,.5) if d=='north' else (.4375,0,.5,.5625,1,1) if d=='south' else (0,0,.4375,.5,1,.5625) if d=='west' else (.5,0,.4375,1,1,.5625))))
        return l
    if n.endswith('_trapdoor'):
        if p['open']=='true':
            f=OPP[p['facing']]; return [b(*{'north':(0,0,0,1,1,.1875),'south':(0,0,.8125,1,1,1),'west':(0,0,0,.1875,1,1),'east':(.8125,0,0,1,1,1)}[f])]
        return [b(0,.8125 if p['half']=='top' else 0,0,1,1 if p['half']=='top' else .1875,1)]
    if n.endswith('_door'):
        f=OPP[p['facing']]; return [b(*{'north':(0,0,0,1,1,.1875),'south':(0,0,.8125,1,1,1),'west':(0,0,0,.1875,1,1),'east':(.8125,0,0,1,1,1)}[f])]
    if n.endswith('_button'):
        f=OPP[p['facing']]; return [b(*{'north':(.3,.375,0,.7,.625,.125),'south':(.3,.375,.875,.7,.625,1),'west':(0,.375,.3,.125,.625,.7),'east':(.875,.375,.3,1,.625,.7)}[f])]
    if n.endswith('_pressure_plate'): return [b(.0625,0,.0625,.9375,.0625,.9375)]
    if n.endswith('_wall_sign'): f=OPP[p['facing']]; return [b(*{'north':(0,.3,0,1,.8,.125),'south':(0,.3,.875,1,.8,1),'west':(0,.3,0,.125,.8,1),'east':(.875,.3,0,1,.8,1)}[f])]
    if n.endswith('_wall_banner'): f=OPP[p['facing']]; return [b(*{'north':(.05,0,0,.95,1,.1),'south':(.05,0,.9,.95,1,1),'west':(0,0,.05,.1,1,.95),'east':(.9,0,.05,1,1,.95)}[f])]
    if n.endswith('_carpet'): return [b(0,0,0,1,.0625,1)]
    if n=='snow': return [b(0,0,0,1,int(p['layers'])/8,1)]
    if n.endswith('_bed'): return [b(0,0,0,1,.5625,1)]
    if n=='lantern': y=.0625 if p.get('hanging')=='true' else 0; return [(.3125,y,.3125,.6875,y+.4375,.6875,'lantern'),(.375,y+.4375,.375,.625,y+.5625,.625,'iron_chain')]+([(.4375,y+.5625,.4375,.5625,1,.5625,'iron_chain')] if y else [])
    if n=='iron_chain': a=p['axis']; return [b(*((.4375,0,.4375,.5625,1,.5625) if a=='y' else (0,.4375,.4375,1,.5625,.5625) if a=='x' else (.4375,.4375,0,.5625,.5625,1)))]
    if n.endswith('candle'): c=int(p.get('candles','1')); l=[b(.42+.14*(i%2)-.07,0,.42+.14*(i//2)-.07,.54+.14*(i%2)-.07,.3125,.54+.14*(i//2)-.07) for i in range(c)]; return l+([(.46,.3125,.46,.54,.45,.54,'flame')] if p.get('lit')=='true' else [])
    if n=='campfire': return [(0,0,.18,1,.25,.38,'spruce_planks'),(0,0,.62,1,.25,.82,'spruce_planks'),(.3,.1,.3,.7,.7,.7,'flame')] if p.get('lit')=='true' else [(0,0,.18,1,.25,.38,'spruce_planks')]
    if n=='rail':
        sh=p['shape']; l=[(0,0,0,1,.0625,1,'rail')]
        if sh in('east_west',): l+=[(0,.0625,.2,1,.125,.28,'iron_block'),(0,.0625,.72,1,.125,.8,'iron_block')]
        elif sh=='north_south': l+=[(.2,.0625,0,.28,.125,1,'iron_block'),(.72,.0625,0,.8,.125,1,'iron_block')]
        else: l+=[(.2,.0625,.2,.28,.125,.8,'iron_block'),(.2,.0625,.2,.8,.125,.28,'iron_block')]
        return l
    if n=='repeater': return [(0,0,0,1,.125,1,'stone'),(.4,.125,.2,.6,.5,.4,'flame'),(.4,.125,.6,.6,.5,.8,'flame')]
    if n=='ladder': f=OPP[p['facing']]; return [b(*{'north':(0,0,0,1,1,.1),'south':(0,0,.9,1,1,1),'west':(0,0,0,.1,1,1),'east':(.9,0,0,1,1,1)}[f])]
    if n=='bell': return [b(.3,.3,.3,.7,.8,.7)]
    if n.startswith('potted_'): return [('pot',.3125,0,.3125,.6875,.375,.6875)[1:]+('pot',),(.375,.375,.375,.625,.8,.625,'plant')]
    if n=='cake': return [b(.0625,0,.0625,.9375,.5,.9375)]
    if n in('lectern','anvil','grindstone'): return [b(.1,0,.1,.9,.9,.9)]
    if n in('cauldron','composter','stonecutter'): return [b(0,0,0,1,.9 if n!='stonecutter' else .56,1)]
    if n=='brewing_stand': return [b(.4,0,.4,.6,.9,.6),b(.05,0,.05,.35,.2,.35)]
    if n in('lightning_rod',): return [b(.4375,0,.4375,.5625,1,.5625)]
    if n=='end_rod': return [b(.4375,0,.4375,.5625,1,.5625)]
    if n=='pointed_dripstone': return [b(.375,.3,.375,.625,1,.625),b(.44,.1,.44,.56,.3,.56)]
    if n in('wheat','carrots','potatoes','beetroots'): return [b(x,0,z,x+.12,.8 if n=='wheat' else .45,z+.12) for x in(.12,.44,.76) for z in(.2,.64)]
    if n=='farmland': return [b(0,0,0,1,.9375,1)]
    if n=='water': return [b(0,0,0,1,.9,1)]
    if n=='chest': return [b(.0625,0,.0625,.9375,.875,.9375)]
    return [b(0,0,0,1,1,1)]
def opaque(s):
    n=name(s); return n not in('glass',) and not n.endswith(('_stairs','_slab','_wall','_fence','_pane','_trapdoor','_door','_carpet','_bed','_button','_plate','_sign','_banner')) and n not in('lantern','iron_chain','candle','campfire','rail','repeater','ladder','bell','cake','lectern','anvil','grindstone','cauldron','composter','stonecutter','brewing_stand','lightning_rod','end_rod','pointed_dripstone','wheat','carrots','potatoes','beetroots','farmland','water','snow','chest','iron_bars') and not n.startswith('potted_') and not n.endswith('candle')
SWAP={'north':'south','south':'north','east':'west','west':'east'}
def turn(s):
    n=name(s)
    if '[' not in s: return s
    p=props(s); q={}
    for k,v in p.items():
        if k in SWAP: q[SWAP[k]]=v; 
        elif k=='facing' and v in SWAP: q[k]=SWAP[v]
        elif k=='shape' and n=='rail': q[k]='_'.join(SWAP.get(t,t) for t in v.split('_')) if v not in('east_west','north_south') else v
        else: q[k]=v
    return n+'['+','.join(f'{k}={v}' for k,v in sorted(q.items()))+']'
def person(prof,baby,face):
    A={'farmer':'straw','librarian':'brown','butcher':'white_wool','cleric':'purple','mason':'gray'}
    robe={'cleric':(120,56,150),'nitwit':(70,130,60)}.get(prof)
    l=[(.3,0,.36,.7,.3,.64,'dkc'),(.24,.3,.32,.76,.46,.68,'fur'),(.24,.46,.32,.76,1.22,.68,'coat'),(.14,.76,.6,.86,1.04,.84,'coat2'),(.4,.8,.84,.6,.94,.86,'skin'),(.22,1.14,.3,.78,1.24,.7,'fur'),
       (.26,1.24,.26,.74,1.8,.74,'skin'),(.32,1.56,.74,.68,1.6,.755,'dkc'),(.33,1.47,.74,.42,1.55,.76,'eye'),(.58,1.47,.74,.67,1.55,.76,'eye'),(.43,1.22,.74,.57,1.48,.9,'nose'),
       (.24,1.72,.24,.76,1.8,.77,'fur'),(.24,1.8,.24,.76,1.95,.76,'coat2'),(.21,1.24,.24,.27,1.8,.6,'coat2'),(.73,1.24,.24,.79,1.8,.6,'coat2')]
    if prof in('butcher','mason','toolsmith','weaponsmith','armorer','librarian','cartographer','fletcher','leatherworker','shepherd','farmer','fisherman','cleric'): l.insert(3,(.34,.38,.68,.66,1.08,.71,{'butcher':'white_wool','librarian':'red_wool','cleric':'purple_wool'}.get(prof,'brown')))
    if prof in('farmer','fisherman'): l+=[(.1,1.9,.1,.9,1.98,.9,'straw'),(.28,1.98,.28,.72,2.14,.72,'straw')]
    if face=='east': l=[(z0,y0,x0,z1,y1,x1,m) for x0,y0,z0,x1,y1,z1,m in l]
    k=.62 if baby else 1
    return [(.5+(a-.5)*k,b*k,.5+(c-.5)*k,.5+(d-.5)*k,e*k,.5+(f-.5)*k,m) for a,b,c,d,e,f,m in l]
def santa(face):
    l=[(.3,0,.3,.7,.08,.7,'andesite'),(.34,.08,.44,.46,.75,.56,'red_nether_bricks'),(.54,.08,.44,.66,.75,.56,'red_nether_bricks'),(.24,.75,.36,.76,1.4,.64,'red_nether_bricks'),(.12,.9,.42,.24,1.38,.58,'red_nether_bricks'),(.76,.9,.42,.88,1.38,.58,'red_nether_bricks'),(.28,1.4,.3,.72,1.82,.72,'red_nether_bricks')]
    return l
CACHE={}
def sprite(A,key,boxes,vis,sh):
    k=(A,key,vis,sh)
    if k in CACHE: return CACHE[k]
    size=(2*A+1,5*A+1); im=Image.new('RGB',size); al=Image.new('L',size); em=Image.new('L',size); D,Da,De=ImageDraw.Draw(im),ImageDraw.Draw(al),ImageDraw.Draw(em)
    P=lambda x,y,z:(A+(x-z)*A,3*A+(x+z)*A/2-y*A)
    for x0,y0,z0,x1,y1,z1,m in sorted(boxes,key=lambda t:t[0]+t[1]+t[2]+t[3]+t[4]+t[5]):
        faces=((0,(x0,y1,z0),(x1-x0,0,0),(0,0,z1-z0),1.0*sh),(1,(x0,y1,z1),(x1-x0,0,0),(0,y0-y1,0),.8),(2,(x1,y1,z1),(0,0,z0-z1),(0,y0-y1,0),.62))
        rgb,pat,emit=info(m)
        for f,o,u,v,light in faces:
            if not vis[f]: continue
            nu=max(1,round(4*sum(map(abs,u)))); nv=max(1,round(4*sum(map(abs,v)))); 
            if emit: light=max(light,.95)
            for i in range(nu):
                for j in range(nv):
                    q=[P(*(o[t]+u[t]*a/nu+v[t]*b/nv for t in range(3))) for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
                    c=tex(m,f,i,j,4)
                    if c is None: continue
                    if m=='glass_pane': c=(255,206,120)
                    D.polygon(q,fill=tuple(int(t*light) for t in c)); Da.polygon(q,fill=255); De.polygon(q,fill=255 if emit else 0)
    CACHE[k]=(im,al,em); return CACHE[k]
def render(A=10,region=None,rot=False,skip=(),snow=True,labels=None):
    T=(lambda x,z:(-x,-z)) if rot else (lambda x,z:(x,z))
    inr=lambda x,z:region is None or (region[0]<=x<=region[2] and region[1]<=z<=region[3])
    W={}
    for (x,y,z),s in G.items():
        if inr(x,z) and (x,y,z) not in skip:
            a,c=T(x,z); W[a,y,c]=turn(s) if rot else s
    O={k for k,s in W.items() if opaque(s)}
    E=[]
    for e in ENTS:
        x,y,z=e['pos']
        if inr(x,z): a,c=T(x,z); E.append(((a,y,c),e))
    keys=sorted(set(W)|{k for k,_ in E},key=lambda k:(k[0]+k[1]+k[2],k[1]))
    pr=lambda k:((k[0]-k[2])*A,(k[0]+k[2])*A//2-k[1]*A)
    xs,ys=zip(*map(pr,keys)); mx,my=min(xs)-4*A,min(ys)-9*A; size=(max(xs)-mx+4*A,max(ys)-my+4*A)
    sky=Image.new('RGB',(1,256))
    for y in range(256): sky.putpixel((0,y),(int(120+y*.35),int(160+y*.3),int(205+y*.18)))
    day=sky.resize(size); em=Image.new('L',size); EM=dict(E)
    def blit(k,sp):
        sx,sy=pr(k); at=(sx-mx-A,sy-my-3*A); day.paste(sp[0],at,sp[1]); em.paste(sp[2],at,sp[1])
    ents={k:e for k,e in E}
    for k in keys:
        x,y,z=k
        if k in W:
            s=W[k]; vis=(True,True,True)
            if k in O: vis=((x,y+1,z) not in O,(x,y,z+1) not in O,(x+1,y,z) not in O)
            if any(vis):
                sh=1
                if vis[0]:
                    for t in range(1,13):
                        if (x-(t+1)//2,y+t,z+t//3) in O: sh=.74; break
                blit(k,sprite(A,s,shapes(s),vis,sh))
        if k in ents:
            e=ents[k]; face='east' if e['yaw']>0 else 'south'
            if rot: face='west' if face=='east' else 'north'
            bx=santa(face) if e['kind']=='santa' else person(e['prof'],e['baby'],'east' if face in('east','west') else 'south')
            blit(k,sprite(A,('p',e['kind'],e.get('prof'),e.get('baby'),face),bx,(True,True,True),1))
    r,g,b=day.split()
    night=Image.merge('RGB',(r.point(lambda v:int(v*.40)),g.point(lambda v:int(v*.47)),b.point(lambda v:int(v*.70))))
    halo=em.filter(ImageFilter.GaussianBlur(A*1.7)); warm=Image.merge('RGB',[halo.point(lambda v,f=f:min(255,int(v*f))) for f in(3.4,2.2,1.0)])
    night=ImageChops.add(night,ImageChops.multiply(warm,day)); night=Image.composite(day,night,em)
    night=ImageChops.screen(night,Image.composite(day,Image.new('RGB',size),em).filter(ImageFilter.GaussianBlur(A*.6)))
    rnd=random.Random(3)
    def atmo(img,dark):
        o=Image.new('RGBA',size); D=ImageDraw.Draw(o)
        for (x,y,z),s in W.items():
            if name(s)=='campfire' and 'lit=true' in s and (x,y+1,z) not in W:
                cx,cy=pr((x,y,z)); cx-=mx; cy-=my
                for i in range(1,9):
                    q=A*(.3+i*.13); px=cx+i*A*.45+rnd.uniform(-A,A)*.3; py=cy-i*A*.85; gg=150 if dark else 205
                    D.ellipse([px-q,py-q,px+q,py+q],fill=(gg,gg,gg+10,max(0,115-i*13)))
        if snow:
            for _ in range(size[0]*size[1]//3200):
                px,py=rnd.randrange(size[0]),rnd.randrange(size[1]); q=rnd.choice([1,1,1,2,2,3])*A/14
                D.ellipse([px-q,py-q,px+q,py+q],fill=(255,255,255,rnd.randint(90,210)))
        return Image.alpha_composite(img.convert('RGBA'),o).convert('RGB')
    return atmo(day,False),atmo(night,True),pr,(mx,my),T
