# ---------- new quarters ----------
def shop(x0,z0,prof):
    TAG[0]='shop_'+prof; g=3; w,d,Hh=9,8,4; i=[p for _,_,p in SHOPS].index(prof)
    wall=['white_terracotta','spruce_planks','bricks','oak_planks','birch_planks'][i%5]
    roof=['mangrove_planks','dark_prismarine','deepslate_tiles','dark_oak_planks'][i%4]
    job,goods={'butcher':('smoker',['barrel','red_concrete','smoker']),'librarian':('lectern',['bookshelf']),'cartographer':('cartography_table',['bookshelf','cartography_table']),
      'fletcher':('fletching_table',['barrel','fletching_table']),'leatherworker':('cauldron',['barrel','cauldron']),'shepherd':('loom',['red_wool','white_wool','green_wool','blue_concrete']),
      'toolsmith':('smithing_table',['anvil','smithing_table','barrel']),'weaponsmith':('grindstone',['anvil','furnace','barrel']),'mason':('stonecutter',['andesite','stone_bricks','cobblestone']),
      'armorer':('blast_furnace',['blast_furnace','anvil']),'fisherman':('barrel',['barrel','packed_ice'])}[prof]
    def P(u,y,v,m,s=''):
        k=(x0+u,g+y,z0+d-1-v); V[k]=(m,s)
        if y>=4: CUT.add(k)
    for u in range(w):
        for v in range(d):
            P(u,0,v,'spruce_planks' if (u+v)%2 else 'oak_planks')
            su,sv=u in(0,w-1),v in(0,d-1)
            if not(su or sv): continue
            for y in range(1,Hh+2 if su else Hh+1):
                m='stone_bricks' if y==1 else wall
                if (su and sv) or y==Hh or (v==0 and u==2): m='spruce_log'
                if v==0 and 3<=u<=7 and y<Hh:
                    if y==1: P(u,y,v,'stripped_spruce_log')
                    continue
                if (su and v in(3,4) or v==d-1 and u in(3,5)) and y==2: m='window'
                P(u,y,v,m)
    P(1,1,0,'door'); P(1,2,0,'door')
    k=0
    while -1+k<=w-k:
        l,r,y=-1+k,w-k,Hh+1+k
        for v in range(-1,d+1):
            for u,sd in ((l,'e'),(r,'w')):
                m='smooth_quartz' if k==0 or noise((u+x0)*5,(v+z0)*5+y)>.42 else roof
                if l==r: P(u,y,v,'smooth_quartz','slab')
                else: P(u,y,v,m,'st_'+sd)
        for u in range(l+1,r):
            for v in (0,d-1): P(u,y,v,'spruce_log' if u==w//2 else wall)
        k+=1
    for u in range(2,9): P(u,4,-1,roof if u%2 else 'smooth_quartz','slab')
    for u in (2,8): P(u,3,-1,'lantern','lantern')
    P(3,1,1,job); P(7,2,0,'lantern','lantern'); P(4,2,0,'white_wool','candle'); P(6,2,0,'red_wool','carpet')
    for n,u in enumerate(range(1,w-1)):
        P(u,1,d-2,goods[n%len(goods)])
        if n%2: P(u,2,d-2,goods[(n+1)%len(goods)])
    vil(x0+5,z0+d-2,prof=prof,y=g+1,face='s')
    SELL.append((x0+5,g+1,z0+d,prof))
    for x in range(x0-2,x0+w+3):
        for z in range(z0-2,z0+d+4): used.add((x,z))
    HR.append((x0-2,z0-2,x0+w+1,z0+d+2)); RECTS.append((x0,z0,x0+w-1,z0+d-1,'shop_'+prof)); ROOFS.append((x0+1,z0+1,x0+w-2,z0+d-2,g))
HR.append((92,80,117,93))
for s in SHOPS: shop(*s)
for n,h in enumerate(NEWH):
    house(*h,theme=n%5)
    x0,z0,w,d=h[:4]; RECTS.append((x0,z0,x0+w-1,z0+d-1,f'house{x0},{z0}')); ROOFS.append((x0+1,z0+1,x0+w-2,z0+d-2,3))
    HR.append((x0-2,z0-2,x0+w+1,z0+d+3))
    for x in range(x0-3,x0+w+6):
        for z in range(z0-3,z0+d+7): used.add((x,z))
# inn beds (homes for the walking villagers)
TAG[0]='house100,-4'
def bed(x,y,z,c='red_wool'): V[x,y,z]=(c,'bed'); V[x,y,z+1]=(c,'bed'); CUT.add((x,y,z)); CUT.add((x,y,z+1)); V[x,y,z]=('white_wool','bed')
for x in range(101,114):
    for z in range(-3,6): V[x,8,z]=('oak_planks','') ; CUT.add((x,8,z))
for x in (102,104,106,108,110,112): bed(x,9,-3); bed(x,9,3,'blue_concrete')
vil(108,8,prof=None,y=4)
def region(a,b,c,d,tag):
    for x in range(a,c+1):
        for z in range(b,d+1): used.add((x,z))
    HR.append((a,b,c,d)); TAG[0]=tag
# ice castle
region(63,-16,87,7,'castle')
def icetower(cx,cz,r,h):
    for y in range(4,4+h):
        for x in range(cx-4,cx+5):
            for z in range(cz-4,cz+5):
                q=math.hypot(x-cx,z-cz)
                if r-1.2<q<=r+.3: V[x,y,z]=('sea_lantern' if y%5==2 and (x==cx or z==cz) else 'blue_ice' if y%5==0 else 'packed_ice','')
    for k in range(int(r*3)+1):
        rr=(r+.9)*(1-k/(r*3+1))
        for x in range(cx-5,cx+6):
            for z in range(cz-5,cz+6):
                if math.hypot(x-cx,z-cz)<=rr+.2: V[x,4+h+k,z]=('smooth_quartz' if k%4==0 else 'blue_ice','')
    V[cx,4+h+int(r*3)+1,cz]=('sea_lantern','')
for x in range(65,86):
    for z in range(-14,6):
        V[x,3,z]=('packed_ice' if (x+z)%4 else 'blue_ice','')
        if x in(65,85) or z in(-14,5):
            for y in range(4,11):
                if not(z==5 and 73<=x<=77 and y<=8): V[x,y,z]=('blue_ice' if y==7 else 'packed_ice','')
            if (x+z)%2: V[x,11,z]=('smooth_quartz','slab')
for cx,cz in ((65,-14),(85,-14),(65,5),(85,5)): icetower(cx,cz,3,13)
for x in range(70,81):
    for z in range(-12,-4):
        if x in(70,80) or z in(-12,-5):
            for y in range(4,17):
                if not(z==-5 and 74<=x<=76 and y<=7): V[x,y,z]=('sea_lantern' if y in(9,13) and x%3==0 else 'packed_ice','')
for k in range(6):
    for x in range(70+k,81-k):
        for z in range(-12+k,-4-k): V[x,17+k,z]=('smooth_quartz' if k%2 else 'blue_ice','')
icetower(75,-9,1.6,21)
for x,z in ((69,0),(81,0),(69,-3),(81,-3)):
    for y,m,s in ((4,'packed_ice',''),(5,'blue_ice',''),(6,'packed_ice',''),(7,'sea_lantern','')): V[x,y,z]=(m,s)
vil(73,7,y=4); vil(77,7,y=4)
# hedge maze (23x21), entrance on the south side
region(20,-3,44,19,'maze')
rnd=random.Random(5); NX,NZ=11,10; OPEN={(1,1)}; st=[(0,0)]; seenc={(0,0)}
while st:
    cx,cz=st[-1]
    nb=[(cx+a,cz+b,a,b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if 0<=cx+a<NX and 0<=cz+b<NZ and (cx+a,cz+b) not in seenc]
    if not nb: st.pop(); continue
    a,b,da,db=rnd.choice(nb); seenc.add((a,b)); st.append((a,b))
    OPEN.add((2*a+1,2*b+1)); OPEN.add((2*cx+1+da,2*cz+1+db))
OPEN.add((11,20))
for i in range(23):
    for j in range(21):
        if (i,j) not in OPEN:
            V[20+i,4,-2+j]=('spruce_leaves',''); V[20+i,5,-2+j]=('spruce_leaves' if (i*3+j)%11 else 'ochre_froglight','')
MAZE=(31,4,18)
# greenhouse with farmers
region(-18,38,0,54,'greenhouse')
for x in range(-16,-1):
    for z in range(40,53):
        edge=x in(-16,-2) or z in(40,52)
        if edge:
            for y in range(4,8):
                if not(z==52 and x in(-10,-9,-8) and y<7): V[x,y,z]=('spruce_log' if (x+16)%7==0 and (z-40)%6==0 or y==7 else 'glass','')
            V[x,3,z]=('stone_bricks','')
        elif x in(-13,-5): V[x,3,z]=('water','')
        elif x==-9: V[x,3,z]=('spruce_planks','')
        else: V[x,3,z]=('farmland',''); V[x,4,z]=('wheat' if x<-9 else 'carrots','crop')
for k in range(4):
    for x in range(-16+2*k,-1-2*k):
        for z in range(40,53):
            if x in(-16+2*k,-15+2*k,-2-2*k,-3-2*k) or k==3 or z in(40,52): V[x,8+k,z]=('spruce_planks' if x in(-9,) or z in(40,46,52) else 'glass',''); CUT.add((x,8+k,z))
V[-11,3,45]=('spruce_planks',''); V[-11,4,45]=('composter',''); V[-7,3,47]=('spruce_planks',''); V[-7,4,47]=('composter','')
for x,z in ((-9,43),(-9,49)): vil(x,z,prof='farmer',y=4)
for x in (-10,-8): V[x,4,41]=('barrel',''); V[x,5,41]=('lantern','lantern')
# open fields
region(-18,58,13,77,'fields')
for x in range(-15,12):
    for z in range(61,74):
        if x in(-15,11) or z in(61,73):
            if not(z==61 and -10<=x<=-8): V[x,4,z]=('spruce_planks','fence')
        elif (x+15)%7==0: V[x,3,z]=('water','')
        else: V[x,3,z]=('farmland',''); V[x,4,z]=('wheat','crop')
for x,z in ((-15,61),(11,61),(-15,73),(11,73),(-2,61),(-2,73)): V[x,5,z]=('lantern','lantern')
for y,m,s in ((3,'dirt',''),(4,'spruce_planks','fence'),(5,'spruce_planks','fence'),(6,'pumpkin','')): V[-2,y,67]=(m,s)
for x in (-3,-1): V[x,5,67]=('spruce_planks','fence')
vil(-9,59,prof='farmer')
# woodcutter yard
region(0,38,13,52,'woodyard')
for z in (40,43,46):
    for x in range(2,9):
        V[x,4,z]=('spruce_log',''); V[x,4,z+1]=('spruce_log',''); 
        if 2<x<8: V[x,5,z]=('stripped_spruce_log','')
for x,z in ((11,41),(11,45),(10,49)): V[x,4,z]=('stripped_spruce_log','')
V[5,4,50]=('crafting_table',''); vil(8,49)
# watchtower with a guard
region(4,20,14,30,'watchtower')
for y in range(4,18):
    for x,z in ((7,23),(11,23),(7,27),(11,27)): V[x,y,z]=('spruce_log','')
    if y in(8,12):
        for a in range(8,11):
            for b,c in ((a,23),(a,27)): V[b,y,c]=('spruce_planks','fence')
            V[7,y,a+16]=('spruce_planks','fence'); V[11,y,a+16]=('spruce_planks','fence')
for x in range(6,13):
    for z in range(22,29):
        V[x,17,z]=('spruce_planks','')
        if x in(6,12) or z in(22,28): V[x,18,z]=('spruce_planks','fence')
for x,z in ((6,22),(12,22),(6,28),(12,28)):
    for y in (19,20): V[x,y,z]=('spruce_planks','fence')
for k in range(4):
    for x in range(6+k,13-k):
        for z in range(22+k,29-k): V[x,21+k,z]=('smooth_quartz' if k%2 else 'mangrove_planks','')
V[9,20,25]=('lantern','lantern'); vil(9,26,y=18)
# frozen lake with a dock
TAG[0]='lake'
for x in range(18,46):
    for z in range(128,153):
        if ((x-31)/12.5)**2+((z-141)/10)**2<=1+.2*noise(x*2,z*2) and (x,z) not in path:
            V[x,3,z]=('packed_ice' if noise(x*3,z*3)<.3 else 'blue_ice','')
for z in range(125,140):
    for x in (33,34,35): V[x,4,z]=('spruce_planks','slab')
    if z%4==0:
        for x in (32,36): V[x,4,z]=('spruce_log',''); V[x,5,z]=('spruce_planks','fence'); V[x,6,z]=('lantern','lantern')
vil(34,136,prof='fisherman',y=5); vil(27,141,y=4); vil(38,143,kid=True,y=4)
for x,z in ((25,143),(39,139)):
    for a,b in ((-1,0),(1,0),(0,1),(0,-1)): V[x+a,4,z+b]=('smooth_quartz','slab')
    V[x,3,z]=('water','')
region(17,124,46,153,'lake')
# railway, station platform, tunnel portals and the Christmas train
TAG[0]='railway'
for x in range(21,134):
    V[x,3,156]=('gravel','')
    if (x,3,155) in V: V[x,3,155]=('gravel',''); V[x,3,157]=('gravel','')
    V[x,4,156]=('rail','rail')
    for z in range(152,161): used.add((x,z))
for x in range(84,130):
    for z in (153,154): V[x,4,z]=('stone_bricks','slab')
for x in (86,100,114,128):
    V[x,4,153]=('stone_bricks',''); 
    for y in (5,6,7): V[x,y,153]=('spruce_planks','fence')
    V[x,8,153]=('lantern','lantern')
for x0 in (21,131):
    for x in range(x0,x0+3):
        for z in range(152,161):
            for y in range(4,11):
                if not(154<=z<=158 and y<=8): V[x,y,z]=('mossy_stone_bricks' if noise(x*9,z*9+y*3)>.3 else 'stone_bricks','')
            V[x,11,z]=('snow_block','layer')
    for z in range(154,159): V[x0+1,8,z]=('lantern','lantern') if z==156 else V.get((x0+1,9,z))
def car(a,b,col,h,top):
    for x in range(a,b+1):
        for z in (155,156,157):
            for y in range(5,5+h): V[x,y,z]=('window' if y==6 and z==157 and (x-a)%2 and h>1 and top else col,'')
        if x in(a+1,b-1): V[x,4,155]=('black_concrete',''); V[x,4,157]=('black_concrete','')
car(100,105,'green_wool',2,True); car(108,113,'blue_concrete',2,True); car(116,118,'red_concrete',3,True); car(119,124,'black_concrete',2,False)
for x in (106,107,114,115): V[x,5,156]=('spruce_planks','fence')
for x,c in ((101,'red_concrete'),(104,'purple_concrete'),(109,'white_wool'),(112,'green_wool')): V[x,7,156]=(c,''); V[x,8,156]=('yellow_wool','carpet')
for y in (7,8,9): V[123,y,156]=('black_concrete','')
SMOKE.append((123,9,156)); V[124,7,156]=('lantern','lantern')
for x in range(116,119):
    for z in (155,156,157): V[x,8,z]=('smooth_quartz','slab')
SELL.append((98,4,153,'station')); vil(92,154,prof='cartographer',y=5)
for x in (96,104,111,120): vil(x,154,y=5)
# south gate with spawn square, well and the village bell
TAG[0]='gate'
for x0 in (71,83):
    for x in range(x0,x0+3):
        for z in range(167,170):
            for y in range(4,12): V[x,y,z]=('stone_bricks','')
    V[x0+1,12,168]=('lantern','lantern'); region(x0-1,166,x0+3,170,'gate')
for x in range(74,83):
    V[x,11,168]=('spruce_log',''); V[x,12,168]=('spruce_leaves','') 
    if x%2: V[x,10,168]=('lantern','lantern')
V[78,13,168]=('glowstone','')
TAG[0]='bell'
V[62,4,74]=('stone_bricks',''); V[62,5,74]=('bell',''); 

# stairs to the tavern beds and a ladder up the watchtower
TAG[0]='house100,-4'
for x in range(104,108): V.pop((x,8,0),None)
for i in range(5):
    for y in range(4,4+i): V[104+i,y,0]=('spruce_planks','')
    V[104+i,4+i,0]=('spruce_planks','st_e')
TAG[0]='watchtower'
for y in range(4,18): V[8,y,23]=('spruce_planks','ladder_w')
# trade quarter: no forest between shops, street decor instead
for x in range(128,176):
    for z in range(30,94): used.add((x,z))
TAG[0]='tradedeco'
def fir(x,z):
    V[x,4,z]=('spruce_log','')
    for a in (-1,0,1):
        for b in (-1,0,1):
            V[x+a,5,z+b]=('spruce_leaves','')
            if not(a and b): V[x+a,6,z+b]=('spruce_leaves','')
    V[x,7,z]=('spruce_leaves',''); V[x,8,z]=('spruce_leaves',''); V[x,9,z]=('snow_block','layer'); V[x,5,z+1]=('ochre_froglight',''); V[x+1,6,z]=('ochre_froglight','')
for z0 in (36,55,74):
    for gx in (144,156):
        V[gx,4,z0+1]=('barrel',''); V[gx,5,z0+1]=('barrel',''); V[gx,6,z0+1]=('lantern','lantern'); V[gx,4,z0+2]=('barrel',''); fir(gx,z0+5)
        for z in (z0+8,z0+14):
            for y in range(4,10): V[gx,y,z]=('spruce_planks','fence')
        for z in range(z0+9,z0+14):
            V[gx,9,z]=('spruce_planks','fence')
            if z%2: V[gx,8,z]=('lantern','lantern')
    fir(170,z0+3); fir(170,z0+6); vil(150,z0+11,y=4); vil(162,z0+12,y=4,face='e')
# clear view of the railway: no forest south of the track
for x in range(16,138):
    for z in range(157,188): used.add((x,z))
for x in range(26,130,8):
    if not 64<=x<=92: fir(x,164)
