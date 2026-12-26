from scene import *
# --- every mapped building around, as plain blocks
zone=shapely.union_all([sbox(CY[0]-.5,CY[2]-5.2,CY[1]+.5,CY[3]),sbox(PASS[0],139,PASS[1],162)]); sz=shapely.unary_union([Polygon([f(np.array(p,float))[:2] for p in((0,0,0),(w,0,0),(w,-D,0),(0,-D,0))]) for f,w,D,H in roofs])
BLK=['#b9ada0','#cbbfae','#a8b0ae','#c9a58c','#d8cdb8','#9fb3b8','#c7b7a7','#b48a72','#d3c49b','#aebdb0','#c99b8f','#e0d8c8']
AP=[(-24.2,-.6),(27.2,-13.4)]  # Ahsan Manzil, river side, from the map
import collections; PLACES={}
def ext(p,h,c,m=CITY):
    p=shapely.geometry.polygon.orient(p); 
    for rg in [p.exterior,*p.interiors]:
        q=np.array(rg.coords); a,b=q[:-1],q[1:]; L=np.linalg.norm(b-a,axis=1); n=len(a); z=np.zeros((n,1)); s=np.cumsum(np.concatenate([[0],L]))[:-1]
        A=np.concatenate([a,z],1);B=np.concatenate([b,z],1);B2=np.concatenate([b,z+h],1);A2=np.concatenate([a,z+h],1)
        uv=lambda x,y:np.stack([x,np.full(n,y)],1); u0,u1=s,s+L
        soup(np.concatenate([np.stack([A,B,B2],1),np.stack([A,B2,A2],1)]),np.concatenate([np.stack([uv(u0,0),uv(u1,0),uv(u1,h)],1),np.stack([uv(u0,0),uv(u1,h),uv(u0,h)],1)]),c,m)
    r=[len(p.exterior.coords)-1]; v=np.array(p.exterior.coords)[:-1]
    for i in p.interiors: v=np.concatenate([v,np.array(i.coords)[:-1]]); r.append(len(v))
    t=ec.triangulate_float64(v,np.array(r,np.uint32)).reshape(-1,3); V=np.concatenate([v,np.full((len(v),1),h)],1)[t]; return V
nb=0
for i,b in enumerate(CB):
    p=b['p'];c=p.centroid; h=b['f']*3.1+.8 if b['f'] else (b['h'] or 7); h=float(np.clip(h,2.8,48))
    n=(b['n'] or '').lower()
    if n in('ahsan manzil','tara mosque','armanian church','sadarghat'): PLACES.setdefault(n,[]).append((c.x,c.y,h,p))
    if n=='ahsan manzil' or i in used or (n=='armanian church' and c.x>-390): continue
    if p.intersects(zone) or p.intersection(sz).area>.25*p.area: continue
    if p.is_valid is False: p=p.buffer(0)
    if p.geom_type!='Polygon' or p.area<4: continue
    r=np.hypot(c.x-150,c.y-0)
    if r>1150: continue
    nb+=1; k=pick(BLK); t=ext(p,h,col(k)*R(.85,1.1)); 
    if len(t): soup(t,t[...,:2],'#968f84',ROOF)
    if r<520 and h<34:
        q=np.array(p.minimum_rotated_rectangle.exterior.coords); w=np.linalg.norm(q[1]-q[0]);D=np.linalg.norm(q[2]-q[1])
        a=np.array(p.exterior.coords)
        for u,v in zip(a[:-1],a[1:]):
            L=np.linalg.norm(v-u)
            if L>.6: f=Fr(u,(v-u)); box(f,0,L,0,.12,h,h+.8,k,PLASTER)
        if p.area>25 and w>2.6 and D>2.6:
            o=p.representative_point(); g=Fr((o.x,o.y),(q[1]-q[0])); g.o[2]=h
            if rng.random()<.6: box(g,-1.1,1.1,-1.1,1.1,0,2.4,k,PLASTER); tank(g.at(0,0,2.4),R(.8,1.1))
            elif rng.random()<.6: tank(g,R(.8,1.1))
            if rng.random()<.35 and p.area>60:
                x=-w*.3; cable(g(np.array([-w*.3,1.4,1.9])),g(np.array([w*.3,1.4,1.9])),.05,.006,'#ddd')
                while x<w*.3-.5: v=R(.5,1); drape(g,x,x+v,1.4,1.9,R(.8,1.5),pick(CLOTHC)); x+=v+.2
    if any(s in n for s in('mosque','masjid','mosjid','masque','maszid')) and n!='tara mosque':
        o=p.representative_point(); g=W.at(o.x,o.y,h); s=min(3.2,p.area**.5*.22)
        lathe(g,(0,0,0),[(s,0),(s,.4*s),(s*1.08,.8*s),(s*.85,1.4*s),(s*.4,1.85*s),(.08*s,2.1*s),(0,2.5*s)],pick(['#e9f5ec','#cfe8dc','#f4efe0','#8fc7b0']),PLASTER,n=16)
        q=np.array(p.exterior.coords)[0]; g=W.at(q[0]*.92+o.x*.08,q[1]*.92+o.y*.08,h); lathe(g,(0,0,0),[(.7,0),(.7,6),(1.05,6.2),(1.05,6.5),(.55,6.6),(.55,8.6),(.75,8.8),(.6,9.7),(0,10.9)],'#f4efe0',PLASTER,n=10); lamp((0,1.2,6.9),np.array([.4,1,.6])*9,0,.12,g)
print('blocks',nb,{k:[(round(x[0]),round(x[1])) for x in v] for k,v in PLACES.items()})
# --- land and river
land=sbox(-1250,-1250,1450,1250).difference(WATERP); 
for g in getattr(land,'geoms',[land]):
    if g.geom_type!='Polygon' or g.area<5: continue
    # leave out the strip that the detailed street covers
    for q in [g.difference(sbox(CY[0],CY[2],CY[1],CY[3]))]:
        for p in getattr(q,'geoms',[q]):
            if p.geom_type!='Polygon': continue
            v=np.array(p.exterior.coords)[:-1]; r=[len(v)]
            for i in p.interiors: v=np.concatenate([v,np.array(i.coords)[:-1]]); r.append(len(v))
            t=ec.triangulate_float64(v,np.array(r,np.uint32)).reshape(-1,3); V=np.concatenate([v,np.full((len(v),1),-.06)],1)[t]; soup(V,V[...,:2],'#8a8074',ROAD)
RZ=-1.6; soup([[(-1300,-1300,RZ),(1500,-1300,RZ),(1500,1300,RZ)],[(-1300,-1300,RZ),(1500,1300,RZ),(-1300,1300,RZ)]],np.zeros((2,3,2)),'#1d2f3a',WATER)
for rd in ROADS: # street lights along the wider roads
    if rd['c'] in('primary','secondary','tertiary','trunk','residential') :
        g=rd['g']
        for s in np.arange(10,g.length,26 if rd['c']!='residential' else 40):
            q=g.interpolate(s)
            if np.hypot(q.x-150,q.y)<700 and not(q.x>318 and q.x<456 and 145<q.y<175): lamp((q.x,q.y,6.5),(WARM if rng.random()<.7 else TUBE)*R(16,26),0,.12)
# --- Ahsan Manzil: 52 m by 28 m on the map, two storeys, dome 27 m up
a,b=map(np.array,AP); t=(b-a)/np.linalg.norm(b-a); F=Fr(a,t,(t[1],-t[0])); LW=np.linalg.norm(b-a); DP=27.6; pk,pw='#d9717a','#f7ece0'
z1,z2,z3=1.3,6.5,12.2; mid=LW/2
box(F,-1.2,LW+1.2,-DP-1,1.4,-.1,z1,'#c7b2a4',PLASTER); box(F,1.8,LW-1.8,-DP+3.2,-3.4,z1,z3,'#cf6f78',PLASTER)
def arcade(f,w,z0,z,nb,dep=3.4,up=False,tri=None):
    bw=w/nb; ops=[(i*bw+.42,(i+1)*bw-.42,z0+(.95 if up else 0),z-.95,True) for i in range(nb)]; wall(f,0,w,z0,z,ops,pk,PLASTER,rev=.5,revc=pw)
    for i in range(nb+1): x=min(max(i*bw,.2),w-.2); box(f,x-.2,x+.2,0,.16,z0,z-.45,pw,PLASTER); box(f,x-.28,x+.28,0,.22,z-1.0,z-.8,pw,PLASTER)
    box(f,-.1,w+.1,-.2,.3,z-.45,z-.2,pw,PLASTER); box(f,-.2,w+.2,-.2,.5,z-.2,z,pw,PLASTER)
    for i in range(nb):
        x=(i+.5)*bw; rr=bw/2-.42; q=np.linspace(0,np.pi,11); tube(f,[(x+math.cos(u)*(rr+.12),.08,z-.95-rr+math.sin(u)*(rr+.12)) for u in q],.1,pw,PLASTER,n=5)
        if up: rail(f,i*bw+.45,(i+1)*bw-.45,-.2,z0,'#f7ece0',1)
        # doors behind, with green louvres and coloured glass
        quad(f,[(x-.7,-dep+.03,z0),(x+.7,-dep+.03,z0),(x+.7,-dep+.03,z0+2.6),(x-.7,-dep+.03,z0+2.6)],'#2e6f57',SHUT); quad(f,[(x-.7,-dep+.04,z0+2.65),(x+.7,-dep+.04,z0+2.65),(x+.7,-dep+.04,z0+3.4),(x-.7,-dep+.04,z0+3.4)],pick(['#ffb347','#ff6b6b','#7bdff2','#ffd166']),EMIT)
        LAMPS.append([*f(np.array([x,-dep/2,z-1.1])),*(WARM*2.6),0])
    quad(f,[(0,0,z0+.02),(w,0,z0+.02),(w,-dep,z0+.02),(0,-dep,z0+.02)],'#c9b8a8',ROOF); quad(f,[(0,0,z-.05),(w,0,z-.05),(w,-dep,z-.05),(0,-dep,z-.05)],pw,PLASTER)
wg=(LW-13)/2
SF=F; G4=[(F.at(0,0),wg,5),(F.at(LW-wg,0),wg,5)]
for f,w,n in G4: arcade(f,w,z1,z2,n); arcade(f,w,z2,z3,n,up=True)
C=F.at(wg,1.6); arcade(C,13,z1,z2,3,5); arcade(C,13,z2,z3+.8,3,5,True)
for x in(0,13): quad(C,[(x,0,z1),(x,-1.8,z1),(x,-1.8,z3),(x,0,z3)],pk,PLASTER)
for org,dr,w,n in((F(np.array([LW,0,0.])),-F.n,DP,8),(F(np.array([0,-DP,0.])),F.n,DP,8)):
    d2=dr[:2]; f=Fr(org[:2],d2,(d2[1],-d2[0])); arcade(f,w,z1,z2,n); arcade(f,w,z2,z3,n,up=True)
f=Fr(F(np.array([LW,-DP,0.]))[:2],-F.t[:2],(-F.t[1],F.t[0])); arcade(f,LW,z1,z2,15); arcade(f,LW,z2,z3,15,up=True)
quad(F,[(0,0,z3),(LW,0,z3),(LW,-DP,z3),(0,-DP,z3)],'#b9a99a',ROOF)
for f,w in((F.at(0,0),LW),(Fr(F(np.array([LW,0,0.]))[:2],-F.n[:2],F.t[:2]),DP),(Fr(F(np.array([0,-DP,0.]))[:2],F.n[:2],-F.t[:2]),DP)):
    for x in np.arange(.3,w,.55): lathe(f,(x,-.2,z3),[(.1,0),(.07,.15),(.13,.4),(.06,.7),(.12,.8)],pw,PLASTER,n=6)
    box(f,0,w,-.35,-.05,z3+.8,z3+.95,pw,PLASTER)
    for x in np.linspace(.4,w-.4,int(w/5)+1): lathe(f,(x,-.2,z3+.95),[(.3,0),(.3,.5),(.36,.6),(.3,1.0),(.12,1.35),(.05,1.8)],pw,PLASTER,n=8)
quad(C,[(2.5,.25,z3+.8),(10.5,.25,z3+.8),(8.6,.25,z3+2.6),(4.4,.25,z3+2.6)],pk,PLASTER); ball(C,(6.5,.35,z3+1.8),(.7,.12,.7),pw,PLASTER,n=12)
o8=F.at(mid,-9.5,0); c8=[(math.cos(i*np.pi/4+np.pi/8),math.sin(i*np.pi/4+np.pi/8)) for i in range(9)]; r8=5.4
for i in range(8):
    p,q=[o8(np.array([c8[j][0]*r8,c8[j][1]*r8,0]))[:2] for j in(i+1,i)]; g=Fr(p,q-p); L=np.linalg.norm(q-p); s=np.sign(np.dot(g.n[:2],(p+q)/2-o8.o[:2])); g.n*=s
    wall(g,0,L,z3,z3+4.6,[(L/2-.95,L/2+.95,z3+.7,z3+3.9,True)],pk,PLASTER,rev=.3,revc=pw); quad(g,[(L/2-1,-.3,z3+.6),(L/2+1,-.3,z3+.6),(L/2+1,-.3,z3+4),(L/2-1,-.3,z3+4)],'#ffd9a0',EMIT); box(g,-.1,L+.1,-.1,.35,z3+4.6,z3+4.95,pw,PLASTER); [box(g,x-.18,x+.18,-.1,.12,z3,z3+4.6,pw,PLASTER) for x in(.1,L-.1)]
    LAMPS.append([*g(np.array([L/2,1.8,z3+.6])),*(WARM*3.5),0])
prof=[(5.1,0),(5.2,.9),(5.35,2.0),(5.1,3.6),(4.3,5.4),(3.0,6.9),(1.6,7.9),(.55,8.5),(.4,8.8),(.55,9.1),(.2,9.4),(.12,10.2),(0,10.9)]; Z8=z3+4.95; lathe(o8,(0,0,Z8),prof,'#cfd6d2',PLASTER,n=32)
for i in range(16): u=i*np.pi/8; tube(o8,[(math.cos(u)*(r+.04),math.sin(u)*(r+.04),Z8+z) for r,z in prof[:8]],.09,pw,PLASTER,n=5)
sw=5.2 # the great stair down to the garden
for i in range(26): y=1.7+i*.62; z=z2-.02-i*.25; box(C,6.5-sw/2-i*.11,6.5+sw/2+i*.11,y,y+.64,0,max(z,.1),'#ead9c9',PLASTER)
for s in(-1,1): tube(C,[(6.5+s*(sw/2+.15),1.7,z2+.7),(6.5+s*(sw/2+3.1),17.9,.9)],.2,pw,PLASTER,n=8); [lathe(C,(6.5+s*(sw/2+.15+i*.98),1.9+i*5.4,z2-.4-i*2.1),[(.25,0),(.25,1.2),(.4,1.3),(.1,1.6)],pw,PLASTER) for i in range(4)]
for x in np.linspace(1,LW-1,14):
    if abs(x-mid)>5: lamp((x,4.2,.3),WARM*13,0,.1,F)
for x in(mid-9,mid+9): lamp((x,16,.4),WARM*50,0,.12,F)
for x in(mid-4,mid+4): lamp((x,-2,z3+2.2),WARM*16,0,.08,F)
soup(F(np.array([[(-14,2,-.03),(LW+12,2,-.03),(LW+12,44,-.03)],[(-14,2,-.03),(LW+12,44,-.03),(-14,44,-.03)]],float)),np.zeros((2,3,2)),'#5f7f45',LEAF); box(F,mid-2.4,mid+2.4,17,44,-.05,.0,'#b98a78',ROAD)
def tree(p,h,r,n=420):
    g=W.at(*p,0); tube(g,[(0,0,0),(.1,0,h*.35),(.2,.1,h*.7)],[.22,.16,.08],'#5b4636',WOOD,n=7)
    d=rng.normal(size=(n,3));d/=np.linalg.norm(d,axis=1,keepdims=True);c_=np.array([p[0],p[1],h])+d*(r*rng.random((n,1))**.4)*[1,1,.75]; e=rng.normal(size=(n,3,3))*.3; soup(c_[:,None]+e,np.zeros((n,3,2)),np.array(col('#4a6b35'))*rng.uniform(.6,1.4,(n,1)),LEAF)
def palm(p,h):
    g=W.at(*p,0,R(0,6)); tube(g,[(0,0,0),(.2,0,h*.5),(.5,0,h)],[.2,.15,.13],'#7a6a55',WOOD,n=8)
    for i in range(16):
        u=i*2.4; el=R(-.2,.9); q=[(.5+math.cos(u)*s*2.7*math.cos(el*(1-s*.6)),math.sin(u)*s*2.7*math.cos(el),h+math.sin(el)*2.2*s-1.9*s*s) for s in np.linspace(0,1,7)]; q=np.array(q); sd=np.array([-math.sin(u),math.cos(u),0])
        for j in range(6):
            for v in(-1,1): soup(g(np.array([[q[j],q[j+1],(q[j]+q[j+1])/2+sd*v*.45+[0,0,-.28]]])),np.zeros((1,3,2)),pick(['#4f7a3a','#6a994e','#3d6b32']),LEAF)
for x in(-6,3,11,19,LW-19,LW-11,LW-3,LW+6): palm(F(np.array([x,R(9,13),0.]))[:2],R(6,9))
for x in(-9,-3,5,LW-5,LW+3,LW+9): tree(F(np.array([x,R(27,40),0.]))[:2],R(4,6),R(1.8,2.8))
for i in range(60):
    q=(R(560,660),R(40,130)); tree(q,R(7,12),R(2.5,4.5),160) if 610<q[0]<665 else None
for i in range(16): person(F.at(mid+R(-14,14),R(19,42),0,R(0,6)),'stand',saree=rng.random()<.4)
# --- boats
def nouka(p,rot,s=1.,light=True):
    g=W.at(p[0],p[1],RZ,rot); n=11; u=np.linspace(-1,1,n); P=np.zeros((n,5,3))
    for i,x in enumerate(u):
        w=.75*(1-abs(x)**2.4)*s; z=(.05+.95*abs(x)**2.6)*s
        for j,v in enumerate((-1,-.7,0,.7,1)): P[i,j]=(v*w,x*3.6*s,z+(.42*s if abs(v)==1 else (.12*s if abs(v)==.7 else -.05*s)))
    grid(g(P),P[...,:2],'#3a2a22',WOOD,BOAT); 
    if rng.random()<.5: q=np.linspace(0,np.pi,7); PP=np.array([[(math.cos(a)*.72*s,y*s,.4*s+math.sin(a)*.85*s) for a in q] for y in(-1.2,-.4,.4,1.2)]); grid(g(PP),PP[...,:2],'#a98d5b',CLOTH,BOAT)
    person(g.at(0,-2.6*s,.75*s),'stand',k=BOAT); tube(g,[(.4,-2.3,1.6),(.9,-3.8,-.1)],.03,'#7f5539',WOOD,BOAT,4)
    if light: lamp((0,1.3*s,1.0*s),WARM*2.4,0,.06,g)
rv=0
while rv<46:
    x,y=R(-330,330),R(-330,-60); q=Point(x,y)
    if WATERP.contains(q.buffer(5)): nouka((x,y),R(0,6.28),R(.9,1.3)); rv+=1
def launch(p,rot,L=46,B=10,fl=3):
    g=W.at(p[0],p[1],RZ,rot); w=B/2
    P=np.array([[(-w*s_,y,z) for z in(0,2.6)] for s_,y in((.75,-L/2),(1,-L/2+4),(1,L/2-12),(.6,L/2-4),(.05,L/2))]); Q=P*[-1,1,1]; grid(g(P),P[...,1:],'#7a1f2b',METAL,BOAT); grid(g(Q),Q[...,1:],'#7a1f2b',METAL,BOAT)
    quad(g,[(-w,-L/2,2.6),(w,-L/2,2.6),(w,L/2-6,2.6),(-w,L/2-6,2.6)],'#8a8d91',METAL,BOAT)
    for k in range(fl):
        z=2.6+k*2.7; a,b_=-L/2+1+k*1.5,L/2-12-k*3
        for x in(-w+.7,w-.7): f=Fr((0,0),(1,0)); f.o=g(np.array([x,a,0.])); f.t=g.n; f.n=g.t*np.sign(x); n=int((b_-a)/2.1); wall(f,0,b_-a,z,z+2.5,[(i*2.1+.5,i*2.1+1.6,z+1,z+1.9) for i in range(n)],'#eef1f2',PLASTER,rev=.1); quad(f,[(0,-.3,z+.9),(b_-a,-.3,z+.9),(b_-a,-.3,z+2),(0,-.3,z+2)],TUBE if k%2 else [1,.86,.6],EMIT); rail(f,0,b_-a,.65,z,'#eef1f2')
        for y in(a,b_): quad(g,[(-w+.7,y,z),(w-.7,y,z),(w-.7,y,z+2.5),(-w+.7,y,z+2.5)],'#dfe5e8',PLASTER,BOAT)
        box(g,-w,w,a-.6,b_+.8,z+2.5,z+2.7,['#1f6fb2','#e63946','#f7f7f2'][k%3],METAL,BOAT)
        for y in np.arange(a+3,b_,7): LAMPS.append([*g(np.array([w+.6,y,z+2.2])),*(TUBE*3),0]); LAMPS.append([*g(np.array([-w-.6,y,z+2.2])),*(WARM*3),0])
    box(g,-1.6,1.6,L/2-22,L/2-17,2.6+fl*2.7,5+fl*2.7,'#f7f7f2',PLASTER,BOAT)
for x,y,r in((95,-168,2.62),(140,-192,2.62),(185,-222,2.62),(-120,-150,1.05)): launch((x,y),r)
# --- Tara mosque and the Armenian church, simply
if 'tara mosque' in PLACES:
    x,y,h,p=PLACES['tara mosque'][0]; g=W.at(x,y,h); [lathe(g,(i*4.2,0,0),[(1.9,0),(1.9,.5),(2.1,1.2),(1.7,2.4),(.8,3.3),(.1,3.7),(0,4.6)],'#f5f8ff',PLASTER,n=18) for i in(-2,-1,0,1,2)]
a_,b_=np.array([-399.4,431.8]),np.array([-374.,428.2]); t_=(b_-a_)/np.linalg.norm(b_-a_); A_=Fr(a_,t_,(t_[1],-t_[0])); aw,ad=np.linalg.norm(b_-a_),17.; cw,cy_='#fbf6e8','#e9cf7a'
wall(A_,0,aw,0,4.6,[(i*aw/8+.55,(i+1)*aw/8-.55,.3,3.1,True) for i in range(8)],cw,PLASTER,rev=.45,revc=cy_); box(A_,-.2,aw+.2,-.3,.35,4.6,4.9,cy_,PLASTER) # the veranda
quad(A_,[(0,-3.2,0),(aw,-3.2,0),(aw,-3.2,4.6),(0,-3.2,4.6)],'#efe4c8',PLASTER); quad(A_,[(0,0,4.85),(aw,0,4.85),(aw,-3.4,4.95),(0,-3.4,4.95)],'#b9ada0',ROOF)
g=A_.at(0,-3.3); wall(g,0,aw,4.9,8.6,[(i*aw/6+1.3,(i+1)*aw/6-1.3,5.7,7.3,True) for i in range(6)],cw,PLASTER,rev=.3,revc=cy_); box(g,-.2,aw+.2,-.2,.3,8.6,8.9,cy_,PLASTER)
for i in range(6): x=(i+.5)*aw/6; quad(g,[(x-.8,-.28,5.7),(x+.8,-.28,5.7),(x+.8,-.28,8),(x-.8,-.28,8)],'#2e6f57' if i%2 else '#ffd9a0',SHUT if i%2 else EMIT)
nd=ad-6.6; box(A_,0,aw,-ad+3.3,-3.6,0,8.6,cw,PLASTER); box(A_,0,aw,-ad,-ad+3.3,0,4.8,cw,PLASTER)
for s,e in((-3.0,-3.3-nd/2),(-3.6-nd,-3.3-nd/2)): quad(A_,[(-.3,s,8.9),(aw+.3,s,8.9),(aw+.3,e,11.4),(-.3,e,11.4)],'#a5876f',ROOF)
for x in(0,aw): soup(A_(np.array([[(x,-3.3,8.8),(x,-3.3-nd,8.8),(x,-3.3-nd/2,11.4)]],float)),np.zeros((1,3,2)),cw,PLASTER)
lathe(A_,(aw,-ad/2,0),[(4.6,0),(4.6,6.6),(4.9,6.7),(4.9,7),(0,9)],cw,PLASTER,n=28)
TW=A_.at(-2.4,-ad/2) # the bell tower at the west door
for k,(r,z0,z) in enumerate(((2.7,0,6.2),(2.4,6.2,11.2),(2.1,11.2,15.6))):
    for q in range(4):
        u=q*np.pi/2; c_,s_=math.cos(u),math.sin(u); p0=TW(np.array([-r*c_-r*s_,-r*s_+r*c_,0.]))[:2]; p1=TW(np.array([r*c_-r*s_,r*s_+r*c_,0.]))[:2]; d_=(p1-p0)/np.linalg.norm(p1-p0); o_=(p0+p1)/2-TW.o[:2]; f=Fr(p0,d_,o_/np.linalg.norm(o_))
        wall(f,0,2*r,z0,z,[(r-.8,r+.8,z0+(.2 if k==0 else 1),z-1.7,True)],cw,PLASTER,rev=.5,revc=cy_); box(f,-.15,2*r+.15,-.2,.28,z-.3,z,cy_,PLASTER); [box(f,x-.16,x+.16,0,.12,z0,z-.3,cy_,PLASTER) for x in(.2,2*r-.2)]
    LAMPS.append([*TW(np.array([0,0,z-2.])),*(WARM*9),0])
lathe(TW,(0,0,15.6),[(2.5,0),(2.5,.25),(1.9,.5),(1.75,1.2),(1.1,4),(.35,7),(.12,7.6),(.12,8.6),(0,8.7)],'#e8e2d2',PLASTER,n=8); box(TW,-.06,.06,-.06,.06,24,25.6,'#e9cf7a',METAL); box(TW,-.5,.5,-.06,.06,24.9,25.05,'#e9cf7a',METAL)
for i in range(8): LAMPS.append([*A_(np.array([(i+.5)*aw/8,-1.6,3.4])),*(WARM*2.4),0])
for x,y in((3,5),(aw/2,5.5),(aw-3,5),(-6,3)): lamp((x,y,.4),WARM*22,0,.1,A_)
yard=[(-420,407),(-404.5,407),(-403,424),(-370,419),(-371,429),(-399,432),(-401,449),(-420,449)]; soup(np.array([[(*yard[i],.02) for i in tr] for tr in((0,1,2),(0,2,5),(2,3,4),(2,4,5),(0,5,6),(0,6,7))],float),np.zeros((6,3,2)),'#5f7f45',LEAF)
for i in range(46): # graves, all around the church
    x,y=(R(-418,-405),R(409,446)) if i<30 else (R(-402,-374),R(422.5,427)); g=W.at(x,y,0,-.14+R(-.08,.08)); w_=R(.4,.6); box(g,-1.0,1.0,-w_,w_,0,R(.15,.5),pick(['#d8d2c4','#b9b4a8','#8f8b84','#e6dfd0']),PLASTER)
    if i%4==0: box(g,-1.2,-1.0,-w_,w_,0,R(.8,1.4),'#e6dfd0',PLASTER)
for x,y in((-419,412),(-406,447),(-419,428),(-401,425)): tree((x,y),R(5,7),R(1.6,2.4))
palm((-408,430),8); palm((-377,424),7)
for x,y in((-411,420),(-409,436),(-392,425)): person(W.at(x,y,0,R(0,6)),'stand')
# --- kites over the roofs, each with someone holding the other end
hold=[(f,w,D,H) for f,w,D,H in roofs if w>2.5]
def flyer(o,far):
    d=R(0,6.28); L=R(14,38) if not far else R(25,70); el=R(.45,1.0); q=o+np.array([math.cos(d)*L*math.cos(el),math.sin(d)*L*math.cos(el),L*math.sin(el)]); s=R(.42,.6)*(1 if not far else 1.7); g=W.at(*q,R(0,6)); 
    c1,c2=pick(FL),pick(FL)
    kite_shape(g,(0,0,0),s,c1,c2,KITE); cable(o,q,-.02*L,.006 if not far else .012,'#efe9da',KITE,24)
for i in range(22):
    f,w,D,H=hold[i%len(hold)]; a,d=R(.6,w-.6),-R(1,D-1); person(f.at(a,d,H,R(0,6)),'stand',hand='up'); flyer(f(np.array([a,d+.3,H+1.5])),False)
g=Fr((CY[0],CY[2]),(1,0),(0,1))
for a,d in((3.2,-2.0),(9.5,-3)): person(g.at(a,d,6.2,R(0,2)),'stand',hand='up'); flyer(g(np.array([a,d+.2,7.8])),False)
for i in range(60):
    b=CB[rng.integers(len(CB))]; c=b['p'].centroid
    if np.hypot(c.x-200,c.y-30)<330: flyer(np.array([c.x,c.y,(b['f'] or 3)*3.1+2]),True)

for i in range(46): # the ones you fly between
    x,y=R(140,325),R(-20,128); z=R(24,58)*(1 if i%3 else .8); g=W.at(x,y,z,R(-.9,.9)+2.2); s_=R(.75,1.3); c1,c2=pick(FL),pick(FL); kite_shape(g,(0,0,0),s_,c1,c2,KITE)
    a=R(0,6.28); L_=R(15,34); cable((x+math.cos(a)*L_,y+math.sin(a)*L_,R(12,17)),(x,y,z),.8,.012,'#efe9da',KITE,24)
