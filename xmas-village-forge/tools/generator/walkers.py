# ---------- wandering snow villagers ----------
rnd=random.Random(21); WALK=0
PROFS=[None,None,None,'farmer','fisherman','librarian','mason','shepherd','nitwit','cleric','toolsmith','butcher']
for pts,w in PATHS:
    for a,b in zip(pts,pts[1:]):
        L=math.dist(a,b)
        for t in range(6,int(L),18):
            x,z=round(a[0]+(b[0]-a[0])*t/L+rnd.choice([-1,0,1])),round(a[1]+(b[1]-a[1])*t/L+rnd.choice([-1,0,1]))
            if (x,z) in path and (x,z) in H:
                y=H[x,z]+1
                if (x,y,z) not in V and (x,y+1,z) not in V and not any(abs(k[0]-x)<2 and abs(k[2]-z)<2 for k in ENT):
                    kid=rnd.random()<.18; vil(x,z,kid=kid,prof=None if kid else rnd.choice(PROFS),face=rnd.choice('se')); WALK+=1
