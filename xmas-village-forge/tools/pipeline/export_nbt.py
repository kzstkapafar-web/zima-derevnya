from paths import *
import pickle, struct, os, math, json, shutil, zipfile
from collections import deque
from fin import base, props
from nbtw import B, F, IA, save
M=pickle.load(open(WORK/'final.pkl','rb')); G=M['G']; BE=M['BE']; ENTS=M['ENTS']; H=M['H']
DP=str(REPO/'datapack'); shutil.rmtree(DP,ignore_errors=True)
MOD=str(REPO)
os.makedirs(DP+'/data/xmasvillage/structure'); os.makedirs(DP+'/data/xmasvillage/function')
minx=min(k[0] for k in G); minz=min(k[2] for k in G); maxx=max(k[0] for k in G); maxz=max(k[2] for k in G); maxy=max(k[1] for k in G)
W,D,Hh=maxx-minx+1,maxz-minz+1,maxy+1
pal={}; blocks=[]
for (x,y,z),s in G.items():
    if s not in pal: pal[s]=len(pal)
    e={'pos':[x-minx,y,z-minz],'state':pal[s]}
    if (x,y,z) in BE: e['nbt']=BE[x,y,z]
    blocks.append(e)
palette=[]
for s in pal:
    n=base(s); p=props(s); d={'Name':'minecraft:'+n}
    if p: d['Properties']=p
    palette.append(d)
PROF={'none','armorer','butcher','cartographer','cleric','farmer','fisherman','fletcher','leatherworker','librarian','mason','nitwit','shepherd','toolsmith','weaponsmith'}
ents=[]
for e in ENTS:
    x,y,z=e['pos']; px,pz=x-minx+.5,z-minz+.5
    if e['kind']=='santa':
        item=lambda i:{'id':'minecraft:'+i,'count':1,'components':{'minecraft:dyed_color':0xB02020}}
        nbt={'id':'minecraft:armor_stand','ShowArms':B(1),'Rotation':[F(e['yaw']),F(0)],'equipment':{'head':item('leather_helmet'),'chest':item('leather_chestplate'),'legs':item('leather_leggings'),'feet':item('leather_boots')}}
    else:
        pr=e['prof'] if e['prof'] in PROF else 'none'
        nbt={'id':'minecraft:villager','VillagerData':{'level':2 if pr!='none' else 1,'profession':'minecraft:'+pr,'type':'minecraft:snow'},'PersistenceRequired':B(1),'Rotation':[F(e['yaw']),F(0)]}
        if e['baby']: nbt['Age']=-24000
        if e['still']: nbt['NoAI']=B(1)
    ents.append({'pos':[px,float(y),pz],'blockPos':[x-minx,y,z-minz],'nbt':nbt})
root={'DataVersion':4671,'size':[W,Hh,D],'palette':palette,'blocks':blocks,'entities':ents}
save(DP+'/data/xmasvillage/structure/xmas_village.nbt',root)
# terrain adaptation field: how far each outside column is from the village and what level the edge has
RING=14; MG=16; bw,bd=W+2*MG,D+2*MG
mask={(x-minx,z-minz):h for (x,z),h in H.items()}
dist={c:0 for c in mask}; edge=dict(mask); q=deque(mask)
while q:
    c=q.popleft()
    for a in(-1,0,1):
        for b in(-1,0,1):
            n=(c[0]+a,c[1]+b)
            if n in dist or not(-MG<=n[0]<W+MG and -MG<=n[1]<D+MG): continue
            if dist[c]+1>RING: continue
            dist[n]=dist[c]+1; edge[n]=edge[c]; q.append(n)
GX,GZ=78-minx,168-minz
spz=max(z for (x,z) in mask if abs(x-GX)<=3)+38
buf=bytearray()
for iv in range(bd):
    for iu in range(bw):
        c=(iu-MG,iv-MG)
        if c in mask: buf+=bytes((mask[c],0,mask[c]))
        elif c in dist: buf+=bytes((255,dist[c],edge[c]))
        else: buf+=bytes((255,255,0))
os.makedirs(MOD+'/src/main/resources/data/xmasvillage/xmas',exist_ok=True)
open(MOD+'/src/main/resources/data/xmasvillage/xmas/surface.bin','wb').write(struct.pack('>iiiiiiiiii',0x584D5631,W,D,MG,3,GX,GZ,spz,bw,bd)+bytes(buf))
shutil.copy(DP+'/data/xmasvillage/structure/xmas_village.nbt',MOD+'/src/main/resources/data/xmasvillage/structure/xmas_village.nbt') if os.path.isdir(MOD+'/src/main/resources/data/xmasvillage/structure') else (os.makedirs(MOD+'/src/main/resources/data/xmasvillage/structure'),shutil.copy(DP+'/data/xmasvillage/structure/xmas_village.nbt',MOD+'/src/main/resources/data/xmasvillage/structure/xmas_village.nbt'))
open(DP+'/pack.mcmeta','w').write(json.dumps({'pack':{'description':'Новогодняя деревня: структура и салюты','min_format':[94,1],'max_format':[94,1]}},ensure_ascii=False))
fn=DP+'/data/xmasvillage/function/'
x0,x1=-GX,W-GX; z0,z1=-spz,D-spz
open(fn+'prepare.mcfunction','w').write(f'# Встаньте на место, где должен оказаться игрок у южных ворот деревни (на равной снежной местности)\nforceload add ~{x0} ~{z0} ~{x1} ~{min(z1,z0+127)}\nforceload add ~{x0} ~{z0+128} ~{x1} ~{z1}\ntellraw @s {{"text":"Подождите ~15 секунд, затем: /function xmasvillage:place_here","color":"gold"}}\n')
open(fn+'place_here.mcfunction','w').write(f'# Ставит деревню так, чтобы вы стояли в 38 блоках к югу от её ворот\nexecute at @s run place template xmasvillage:xmas_village ~{-GX} ~-4 ~{-spz}\nsetworldspawn ~ ~ ~\ntellraw @s {{"text":"Деревня установлена. Идите на север по дороге.","color":"green"}}\n')
open(fn+'release.mcfunction','w').write('forceload remove all\n')
print('size',W,Hh,D,'blocks',len(blocks),'palette',len(palette),'entities',len(ents),'gate',GX,GZ,'spawn z',spz,'nbt',round(os.path.getsize(DP+'/data/xmasvillage/structure/xmas_village.nbt')/1e6,2),'MB')
pickle.dump(dict(W=W,D=D,Hh=Hh,GX=GX,GZ=GZ,spz=spz,MG=MG),open(WORK/'geom.pkl','wb'))
