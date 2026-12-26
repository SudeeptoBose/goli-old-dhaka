import pickle,shapely,sys
from shapely.geometry import LineString,Point,Polygon,box as sbox
import mapbox_earcut as ec
from parts import *
CB,ROADS,WATERP,GREEN=pickle.load(open('/root/goli/build/city.pkl','rb'))
CL=np.array([(300,162),(318,162),(348,162),(371,162),(393,160),(411,158),(432,157),(443,157),(478,150)],float)
yc=lambda x:np.interp(x,CL[:,0],CL[:,1]); X0,X1=323,452
line=LineString(CL)
# --- lots along the street, from the mapped outlines
lots={'N':[],'S':[]}; used=set()
for i,b in enumerate(CB):
    p=b['p']; c=p.centroid
    if not(X0-14<c.x<X1+14 and p.distance(line)<7.5) : continue
    v=np.array(p.exterior.coords)[:-1]; d=np.array([line.distance(Point(q)) for q in v]); near=v[d<d.min()+2.5]
    x0,x1=near[:,0].min(),near[:,0].max()
    if x1-x0<1.6: continue
    s='N' if c.y>yc(c.x) else 'S'; y=v[:,1]; dep=(y.max()-yc(c.x) if s=='N' else yc(c.x)-y.min())-d.min()
    lots[s].append([x0,x1,float(np.clip(d.min(),2.05,2.9)),b['f'] or max(1,min(6,round((b['h'] or 8)/3.2))),max(7,dep),True]); used.add(i)
SEQN=0
def fill(L,side):
    L.sort(); out=[]; cur=X0
    for l in L:
        l=list(l); l[0]=max(l[0],cur)
        if l[1]-l[0]<1.8 or l[0]>X1: continue
        g=l[0]-cur
        lane=side=='S' and cur<372.2 and l[0]>370.5
        if g>1.5 and not lane: out.append([cur,l[0],R(2.1,2.7),int(rng.integers(1,4)),9,False])
        elif g>0 and out and not lane: out[-1][1]+=g/2; l[0]-=g/2
        out.append(l); cur=l[1]
    return out
PASS=(335.9,339.9)
ALL={s:fill(lots[s],s) for s in lots}
for l in ALL['S']:
    if l[0]<338<l[1]: l[0],l[1]=PASS; l[5]='pass'; l[4]=20; l[2]=2.0; l[3]=3
S=[l for l in ALL['S'] if l[5]=='pass' or l[1]<=PASS[0]+.01 or l[0]>=PASS[1]-.01]
for l in ALL['S']:
    if l[5]!='pass' and l not in S:
        if l[0]<PASS[0]<l[1]: l[1]=PASS[0]
        elif l[0]<PASS[1]<l[1]: l[0]=PASS[1]
        if l[1]-l[0]>1.2 and not(l[0]>=PASS[0] and l[1]<=PASS[1]): S.append(l)
S.sort(key=lambda l:l[0])
j=[i for i,l in enumerate(S) if l[5]=='pass'][0]; S[j-1][1]=PASS[0]; S[j+1][0]=PASS[1]; ALL['S']=S
KN=['cloth','music','store','gold','tailor','kite','puja','sweet','conch','card','sound','cloth','book','phone','store','kite','conch','puja']
print({s:[(round(l[0]),round(l[1]),l[3],l[5]) for l in ALL[s]] for s in ALL})
def lotframe(l,side):
    sg=1 if side=='N' else -1; a=np.array([l[0],yc(l[0])+sg*l[2]]);b=np.array([l[1],yc(l[1])+sg*l[2]])
    if side=='S': a,b=b,a
    t=(b-a)/np.linalg.norm(b-a); return Fr(a,t,(t[1],-t[0])),np.linalg.norm(b-a)
DARK=(345,366)   # the stretch that loses power first
ki=0; roofs=[]
for side in('S','N'):
    for q,l in enumerate(ALL[side]):
        f,w=lotframe(l,side); xm=(l[0]+l[1])/2
        if l[5]=='pass': PF=f;PW=w;PL=l;continue
        ki+=1; kind=KN[(ki*5+(3 if side=='N' else 0))%len(KN)]; style=['old','mid','old','brick','old','mid'][(ki*7)%6]
        if not l[5] and l[3]<3: style='brick' if ki%2 else 'mid'
        if w<2.0: kind=None
        if abs(xm-396)<5 and side=='N': kind='sweet'
        if abs(xm-415)<4 and side=='S': kind='kite'
        if abs(xm-424)<4 and side=='N': kind='conch'
        H,c,m=facade(f,w,l[3],style,kind,door=w>4.2,batt=xm<372 and rng.random()<.8,shut=rng.random()<.1)
        D=l[4]; quad(f,[(0,-.1,H),(w,-.1,H),(w,-D,H),(0,-D,H)],'#8f887c',ROOF)
        for x in(0,w): quad(f,[(x,0,0),(x,-D,0),(x,-D,H+.75),(x,0,H+.75)],col(c)*.85,m)
        quad(f,[(0,-D,0),(w,-D,0),(w,-D,H+.75),(0,-D,H+.75)],'#a5533a' if rng.random()<.6 else c,BRICK if rng.random()<.6 else PLASTER)
        roofs.append((f,w,D,H))
def roofstuff(f,w,D,H,n=1):
    if w>2.2 and D>5:
        a=R(.3,max(.4,w-2.2)); d=-R(D*.4,D*.8); box(f,a,a+1.9,d-1.6,d,H,H+2.3,'#b9ada0',PLASTER); g=f.at(a+.9,d-.8,H+2.3); tank(g,R(.8,1.05))
        for i in range(rng.integers(1,6)): plant(f.at(R(.3,w-.3),-R(.5,D-.5),H),R(1,1.8))
        if rng.random()<.6:
            d=-R(1,D-1); [tube(f,[(x,d,H),(x,d,H+2)],.02,'#7f5539',WOOD,n=4) for x in(.2,w-.2)]; cable(f(np.array([.2,d,H+1.95])),f(np.array([w-.2,d,H+1.95])),.08,.005,'#ddd'); x=.35
            while x<w-.6: v=R(.4,.9); drape(f,x,min(x+v,w-.25),d,H+1.9,R(.7,1.5),pick(CLOTHC)); x+=v+R(.05,.5)
        for x in(.15,w-.15):
            for i in range(4): tube(f,[(x+R(-.1,.1),-R(.1,.4),H+.7),(x+R(-.15,.15),-R(.1,.4),H+R(1.3,1.9))],.011,'#6b3a2a',METAL,n=4)
        if rng.random()<.5: g=f.at(R(.4,w-.4),-R(1,D-1),H); lathe(g,(0,0,1),[(0,0),(.25,.04),(.42,.16)],'#c9ccd2',METAL,n=12); tube(g,[(0,0,0),(0,0,1.05)],.025,'#777',METAL,n=5)
for r in roofs: roofstuff(*r)
# --- the corridor house
f,w,D=PF,PW,PL[4]; c='#c58f6a'; H=3.05*3; ca,cb=1.05,2.75; ch=2.65
wall(f,0,w,0,3.05,[(ca,cb,0,2.75,True)],c,PLASTER); box(f,0,w,-.12,0,H,H+.75,c,PLASTER)
quad(f,[(.2,.01,.0),(.75,.01,0),(.75,.01,.9),(.2,.01,.9)],'#7a1f1f',PLASTER); tex(f,.15,.62,1.3,1.96,.02,'p5'); tex(f,2.95,3.4,1.2,1.83,.02,'p3')
for k in(1,2):
    z=3.05*k; ops=[(.45,1.4,z+.5,z+2.3,True),(2.4,3.35,z+.5,z+2.3,True)]; wall(f,0,w,z,z+3.05,ops,c,PLASTER); [window(f,o[0],o[2],.95,1.8,'old','#1f6f5c',int(k==2),True) for o in ops]; cornice(f,w,z+3.05,'#ead7bd')
    for x in(.12,w/2,w-.12): box(f,x-.1,x+.1,-.02,.07,z,z+2.9,'#ead7bd',PLASTER)
    # inner courtyard face
g=f.at(w,-D,0,np.pi); wall(g,0,w,0,3.05,[(w-cb,w-ca,0,2.75,True)],'#c9a48a',PLASTER)
for k in(1,2):
    z=3.05*k; ops=[(.5,1.4,z+.1,z+2.2,True),(2.4,3.3,z+.1,z+2.2,True)]; wall(g,0,w,z,z+3.05,ops,'#c9a48a',PLASTER); [window(g,o[0],o[2],.9,2.1,'old','#2b5d8a',1,True) for o in ops]; balcony(g,.1,w-.1,z+.05,.85,1,'#ead7bd')
quad(f,[(0,0,H),(w,0,H),(w,-D,H),(0,-D,H)],'#8f887c',ROOF); box(g,0,w,-.12,0,H,H+.75,'#c9a48a',PLASTER)
for x in(0,w): quad(f,[(x,0,0),(x,-D,0),(x,-D,H+.7),(x,0,H+.7)],'#a5533a',BRICK)
roofstuff(f,w,D,H)
# corridor walls: niches, doors, an open stair, a bicycle, meters and pipes
cc='#8fb0a3'
for x,s in((ca,1),(cb,-1)):
    gg=Fr((0,0),(1,0)); gg.o=f(np.array([x,0,0.])); gg.t=-f.n; gg.n=f.t*s
    ops=[(4.0,4.95,0,2.1),(11.6,12.55,0,2.1)] if s==1 else [(7.2,8.3,0,2.2,True),(15,15.9,0,2.1)]
    wall(gg,.2,D,0,1.25,[(o[0],o[1],0,1.25) for o in ops],'#4f7f74',PLASTER,rev=.3); wall(gg,.2,D,1.25,ch,[(o[0],o[1],1.25,*o[3:]) for o in ops],'#d9cfb4',PLASTER,rev=.3); box(gg,.2,D,0,.012,1.22,1.27,'#7a1f1f',FLAT)
    for i,o in enumerate(ops):
        if s==-1 and i==0:
            for st in range(9): box(gg,7.2,8.3,-.35-st*.27,-.08-st*.27,0,.2*(st+1),'#8d8478',ROOF)
            quad(gg,[(7.2,-2.8,0),(8.3,-2.8,0),(8.3,-2.8,3),(7.2,-2.8,3)],'#c9b896',PLASTER); [quad(gg,[(x_,-.3,0),(x_,-2.8,0),(x_,-2.8,3),(x_,-.3,3)],'#c9b896',PLASTER) for x_ in(7.2,8.3)]; lamp((7.75,-1.6,2.3),AMBER*1.0,1,.03,gg)
        else:
            dc=pick(['#1f6f5c','#7a1f1f','#2b5d8a']); quad(gg,[(o[0],-.22,0),(o[1],-.22,0),(o[1],-.22,2.1),(o[0],-.22,2.1)],dc,WOOD); [box(gg,o[0]+.07+(j%2)*.43,o[0]+.43+(j%2)*.43,-.22,-.19,.15+(j//2)*.98,1.0+(j//2)*.98,col(dc)*.8,WOOD) for j in range(4)]
    for i in range(5): z=2.35+i*.035; tube(gg,[(a,.03+.01*i,z+R(-.03,.03)) for a in np.linspace(.3,D,16)],.009,'#17181c',FLAT,n=4,caps=False)
    if s==1:
        for i in range(5): box(gg,1.2+i*.34,1.46+i*.34,.0,.11,1.45,1.85,'#4a4f57',METAL); tube(gg,[(1.33+i*.34,.115,1.7),(1.33+i*.34,.12,1.7)],.07,'#e8e4da',FLAT,n=10)
        b=gg.at(9.2,.2,0,-np.pi/2-.0); wheel(b,(0,.52,.34),.34); wheel(b,(0,-.55,.34),.34)
        for P in([(0,.52,.34),(0,.4,.95)],[(0,.42,.8),(0,-.12,.82)],[(0,.42,.76),(0,-.05,.3)],[(0,-.05,.3),(0,-.16,.92)],[(0,-.55,.34),(0,-.05,.3)],[(0,-.55,.34),(0,-.12,.8)],[(-.2,.36,1.0),(.2,.36,1.0)]): tube(b,P,.016,'#1b4332',METAL,n=5)
        box(b,-.07,.07,-.3,-.04,.92,.97,'#222',FLAT)
quad(f,[(ca,0,ch),(cb,0,ch),(cb,-D,ch),(ca,-D,ch)],'#cfc4ab',PLASTER)
for a in np.arange(1,D,1.1): box(f,ca,cb,-a-.06,-a+.06,ch-.1,ch,'#5b3a22',WOOD)
quad(f,[(ca,.3,.02),(cb,.3,.02),(cb,-D,.02),(ca,-D,.02)],'#8a4b3a',ROAD)
lamp(((ca+cb)/2,-12.6,ch-.32),WARM*1.5,0,.045,f); tube(f,[((ca+cb)/2,-12.6,ch),((ca+cb)/2,-12.6,ch-.28)],.006,'#111',FLAT,n=3)
# a candle on the ledge, kept burning
lamp((ca+.16,-6.3,1.32),AMBER*1.5,1,.022,f); tube(f,[(ca+.16,-6.3,1.2),(ca+.16,-6.3,1.3)],.018,'#fff3d6',FLAT,n=6); box(f,ca,ca+.26,-6.5,-6.1,1.17,1.2,'#6b4a2f',WOOD)
lamp((cb-.14,-16.6,1.36),AMBER*1.3,1,.022,f); box(f,cb-.24,cb,-16.8,-16.4,1.17,1.2,'#6b4a2f',WOOD); lamp((ca+.1,-1.2,1.36),AMBER*.9,1,.02,f)
# --- courtyard (y below 140): walls, tube well, tulsi, washing
CY=[330.6,344.8,131.2,140.6]; z0=0
ground=lambda x0,x1,y0,y1,c,m,z=0,n=1:quad(W,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],c,m)
ground(CY[0],CY[1],CY[2],CY[3],'#9a6a55',ROAD,.015)
g=Fr((CY[0],CY[2]),(1,0),(0,1)); L=CY[1]-CY[0]
ops=[(i*2.35+.5,i*2.35+1.95,0,2.6,True) for i in range(6)]; wall(g,0,L,0,3.2,ops,'#d9b99b',PLASTER,rev=.35); quad(g,[(0,-2.2,0),(L,-2.2,0),(L,-2.2,3.2),(0,-2.2,3.2)],'#8fb0a3',PLASTER)
cornice(g,L,3.2,'#ead7bd',.3); ops=[(i*2.35+.75,i*2.35+1.7,3.4,5.5,True) for i in range(6)]; wall(g,0,L,3.2,6.2,ops,'#d9b99b',PLASTER); [window(g,o[0],o[2],.95,2.1,'old','#1f6f5c',1+i%2 if i%3 else 0,True) for i,o in enumerate(ops)]; balcony(g,.1,L-.1,3.25,1.1,1,'#ead7bd'); cornice(g,L,6.2,'#ead7bd',.3); box(g,0,L,-.12,0,6.2,6.9,'#d9b99b',PLASTER); quad(g,[(0,0,6.2),(L,0,6.2),(L,-5,6.2),(0,-5,6.2)],'#8f887c',ROOF)
for i in range(7): lathe(g,(i*2.35+.05 if i else .12,.06,0),[(.2,0),(.2,.18),(.14,.25),(.13,2.4),(.2,2.6)],'#ead7bd',PLASTER)
for x in np.arange(.4,L,1.0): lathe(g,(x,-.05,6.9),[(.09,0),(.05,.1),(.11,.24),(0,.36)],'#ead7bd',PLASTER,n=8)
for x,yy0,yy1,hh in((CY[0],CY[2],CY[3],6.2),(CY[1],CY[2],CY[3],6.2)):
    gg=Fr((x,yy0),(0,1),(1 if x<337 else -1,0)); LL=yy1-yy0; ops=[(1.2,2.1,3.7,5.2),(5.2,6.1,3.7,5.2),(6.6,7.5,0,2.1)]; wall(gg,0,LL,0,hh,ops,'#b86a4b',BRICK); [window(gg,o[0],o[2],.9,1.5,'mid','#dcd7c9',1) for o in ops[:2]]; quad(gg,[(6.6,-.2,0),(7.5,-.2,0),(7.5,-.2,2.1),(6.6,-.2,2.1)],'#2b5d8a',WOOD); ac(gg,3.2,3.6)
# back walls either side of the corridor house
for x0,x1 in((CY[0],PASS[0]),(PASS[1],CY[1])): gg=Fr((x1,CY[3]),(-1,0),(0,-1)); wall(gg,0,x1-x0,0,6.2,[(1.2,2.2,3.6,5.2)],'#c9a48a',PLASTER); window(gg,1.2,3.6,1.0,1.6,'old','#7a1f1f',1)
t=W.at(333.6,136.2,0,-.7); tube(t,[(0,0,0),(0,0,.75)],.06,'#1d5c4f',METAL,n=8); tube(t,[(0,0,.75),(0,0,.95)],.09,'#1d5c4f',METAL,n=8); tube(t,[(0,0,.8),(0,.3,.72),(0,.34,.6)],.035,'#1d5c4f',METAL,n=7); tube(t,[(0,.02,1.0),(0,-.45,1.12),(0,-.75,.8)],.022,'#1d5c4f',METAL,n=5); box(W,332.7,334.6,135.4,137.2,0,.07,'#8d8478',ROOF); lathe(t,(0,.42,.07),[(0,0),(.15,0),(.19,.3),(.17,.3)],'#c9ccd2',METAL)
t=W.at(341.8,135.6); box(t,-.4,.4,-.4,.4,0,.9,'#e7c9b5',PLASTER); box(t,-.48,.48,-.48,.48,.82,.92,'#c1121f',PLASTER); plant(t.at(0,0,.9),2.0); lamp((0,.5,.95),AMBER*.7,1,.02,t)
for y in(133.2,137.9):
    cable((CY[0],y,2.6),(CY[1],y,2.7),.12,.006,'#ddd'); x=CY[0]+.6
    while x<CY[1]-1:
        v=R(.7,1.1)
        if not(336.4<x+v/2<339): drape(W,x,x+v,y,2.55,R(1,1.9) if y<135 else R(.6,.9),pick(CLOTHC))
        x+=v+R(.15,.9)
person(W.at(333.2,135.6,.07,2.2),'squat',saree=True,top='#ffba08',hand='work'); person(W.at(340.4,133.0,0,.6),'stand',low='lungi',hand='cup')
for p in((336.8,135.5,3.1),(343.0,138.5,3.0)): lamp(p,WARM*1.6)
cable((CY[0],136,3.3),(CY[1],137,3.3),.25)
# --- ground of the street
xs=np.arange(X0-6,X1+20,1.0); P=np.zeros((len(xs),9,3)); uv=np.zeros((len(xs),9,2))
for i,x in enumerate(xs):
    for j,o in enumerate(np.linspace(-3.6,3.6,9)): P[i,j]=(x,yc(x)+o,.03-.05*(abs(o)/3.6)**2); uv[i,j]=(x,o)
grid(P,uv,'#8c8379',ROAD)
for sg in(-1,1):
    x=X0
    while x<X1: # drain slabs, some missing
        if rng.random()<.86: g=Fr((x,yc(x)+sg*1.85),(1,(yc(x+.5)-yc(x))/.5)); box(g,0,.56,-.2,.2,.0,.07,'#a09888',ROOF)
        x+=.6
for x,o,a,b in((425.5,.5,1.5,.5),(408.6,-.6,1.1,.6),(383.5,.3,1.6,.55),(366,-.3,1.9,.6),(352.5,.4,1.5,.65)):
    t=np.linspace(0,2*np.pi,25)[:-1]; r=1+.18*np.sin(3*t+x)+.1*np.sin(5*t); q=np.stack([x+np.cos(t)*a*r,yc(x)+o+np.sin(t)*b*r,np.full(24,.042)],1); ce=np.array([x,yc(x)+o,.042]); soup(np.stack([np.broadcast_to(ce,q.shape),q,np.roll(q,-1,0)],1),np.zeros((24,3,2)),'#223',WATER)
# --- poles, wires, flags
poles=[(434,1),(413,-1),(394,1),(373,-1),(353,1),(331,1)]; TOP=[]
for x,s in poles:
    y=yc(x)+s*1.72; tube(W,[(x,y,0),(x,y,8.6)],[.13,.09],'#8f8a80',ROOF,n=9); 
    for z in(7.1,7.8,8.3): box(W,x-.05,x+.05,y-.75,y+.75,z-.04,z+.04,'#6b3a2a',METAL); [tube(W,[(x,y+o,z+.04),(x,y+o,z+.17)],.035,'#e8e4da',FLAT,n=6) for o in(-.65,-.3,.3,.65)]
    for i in range(8): z=R(4.0,6.6); ring(W,(x+R(-.12,.12),y+R(-.12,.12)-s*.08,z),R(.14,.42),R(.008,.016),'#121216',pick(['a','d']),FLAT,n=16,rn=4)
    for i in range(4): box(W,x-.16,x+.16,y-s*.1-.1,y-s*.1+.1,z0+3.2+i*.55,3.55+i*.55,pick(['#59616b','#7d8790','#30343b']),METAL)
    TOP.append((x,y))
    if x in(413,373): tube(W,[(x+.05,y-s*.45,5.1),(x+.05,y-s*.45,6.1)],.33,'#6b7078',METAL,n=12); lamp((x,y-s*.9,6.6),TUBE*4.5,0,.07); tube(W,[(x,y,6.8),(x,y-s*.9,6.7)],.025,'#777',METAL,n=5)
    else: lamp((x,y-s*.9,6.6),WARM*4.5,0,.07); tube(W,[(x,y,6.8),(x,y-s*.9,6.7)],.025,'#777',METAL,n=5)
for (xa,ya),(xb,yb) in zip(TOP[:-1],TOP[1:]):
    for z in(7.95,8.45):
        for o in(-.65,-.3,.3,.65): cable((xa,ya+o,z),(xb,yb+o,z),R(.3,.6))
    for i in range(9): z=R(4.3,6.5); cable((xa,ya+R(-.2,.2),z),(xb,yb+R(-.2,.2),z+R(-.5,.5)),R(.25,1.0),R(.007,.018),pick(['#121216','#1b1b20','#23232a','#2b2d42']),jit=.03)
    for i in range(6): x=R(xb,xa); s=pick([-1,1]); cable((pick([xa,xb]),pick([ya,yb]),R(4.6,6.8)),(x,yc(x)+s*2.5,R(3.4,8)),R(.2,.7),R(.006,.012),jit=.02)
FL=['#e63946','#ffbe0b','#06d6a0','#3a86ff','#ff006e','#8338ec','#fb5607','#ffffff']
def flags(p,q,sag,step=.24,s=.17):
    P=cable(p,q,sag,.005,'#ddd',n=20); L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); n=int(L/step); t=np.linspace(0,1,n)
    X=np.stack([np.interp(t,np.linspace(0,1,20),P[:,k]) for k in range(3)],1); d=(np.array(q)-p);d[2]=0;d/=np.linalg.norm(d)
    for i,x in enumerate(X): soup([[x-d*s*.5,x+d*s*.5,x-np.array([0,0,s*1.35])+rng.normal(0,.02,3)]],np.zeros((1,3,2)),FL[(i//1)%8],FLAT,SWAY)
for i,x in enumerate(np.arange(388,440,3.1)): s=1 if i%2 else -1; flags((x,yc(x)-s*2.4,R(5.4,6.0)),(x+R(2,3.6),yc(x+3)+s*2.4,R(5.4,6.2)),.45)
for a,b in((436,431),(408,403),(382,377)): # long sarees drying down a facade
    x=R(b,a); s=pick([-1,1]); drape(Fr((x,yc(x)+s*2.0),(1,0),(0,-s)),0,1.05,0,9.0,4.6,pick(PAL['cloth']))
for i in range(26): # crows
    k=rng.integers(0,5); (xa,ya),(xb,yb)=TOP[k],TOP[k+1]; t=R(.1,.9); p=(xa+(xb-xa)*t,ya+(yb-ya)*t+pick([-.65,-.3,.3,.65]),8.45-4*.42*t*(1-t)+.1); g=W.at(*p,R(0,6)); ball(g,(0,0,0),(.07,.15,.08),'#17171c',FLAT,n=8); ball(g,(0,.13,.09),(.05,.06,.05),'#2b2b33',FLAT,n=7); tube(g,[(0,.18,.09),(0,.27,.07)],[.018,.004],'#0b0b0d',FLAT,n=4); quad(g,[(-.03,-.12,0),(.03,-.12,0),(.05,-.33,-.05),(-.05,-.33,-.05)],'#101014',FLAT)
# --- tea stall
t=Fr((397.2,yc(397)-1.35),(1,-.09)); t=t.at(0,0,0)
box(t,-.75,.75,-.35,.35,.0,.85,'#1d6b45',WOOD); box(t,-.82,.82,-.42,.42,.85,.9,'#b08968',WOOD); [tube(t,[(x,y,.9),(x,y,2.15)],.022,'#7f5539',WOOD,n=5) for x in(-.75,.75) for y in(-.38,.38)]; quad(t,[(-1.0,-.6,2.05),(1.0,-.6,2.05),(1.0,.85,2.28),(-1.0,.85,2.28)],'#1f6fb2',CLOTH,SWAY); r=ATLAS['tea']; tex(t,-.62,.62,.32,.32+1.24*r[3]/r[2],.36,'tea')
lathe(t,(-.4,.05,.98),[(0,0),(.16,0),(.19,.1),(.14,.22),(.05,.26),(.03,.31),(0,.31)],'#c9ccd2',METAL); tube(t,[(-.24,.05,1.08),(-.12,.05,1.2)],[.025,.012],'#c9ccd2',METAL,n=6); tube(t,[(-.4,.05,.9),(-.4,.05,.98)],.17,'#3a1a10',FLAT); lamp((-.4,.24,.97),AMBER*.6,1,0,t)
for i in range(7): lathe(t,(0.05+i*.1,-.1+(i%2)*.14,.9),[(.03,0),(.038,.09),(.034,.09)],'#e8d8b0',FLAT,n=8)
for i in range(5): x=-.65+i*.3; tube(t,[(x,-.3,1.35),(x,-.3,1.62)],.085,pick(['#f4a259','#eae2b7','#8c2f1b']),FLAT,n=10); tube(t,[(x,-.3,1.62),(x,-.3,1.66)],.088,'#d62828',FLAT,n=10)
box(t,-.75,.75,-.4,-.18,1.32,1.35,'#7f5539',WOOD); lamp((.2,.1,1.95),WARM*2.6,0,.045,t); 
for i in range(5): garland(t,(-.7+i*.33,.42,2.05),(-.7+i*.33,.42,1.65),0,['#ffd60a','#f77f00'],7,.028)
person(t.at(.1,-.75,0,0),'stand',top='#f1faee',low='lungi',hand='work',cap=True)
for x in(1.55,): box(t,x,x+1.5,.0,.3,.4,.45,'#7f5539',WOOD); [tube(t,[(a,b,0),(a,b,.42)],.025,'#7f5539',WOOD,n=4) for a in(x+.1,x+1.4) for b in(.05,.25)]; person(t.at(x+.4,.12,0,.25),'sit',top='#3a86ff',hand='cup'); person(t.at(x+1.08,.12,0,-.2),'sit',top='#e9c46a',hand='cup')
P0=t(np.array([-.12,.05,1.24])); STEAM_P=P0
# --- rickshaws, people, clutter
def rk(x,o,rot,**k): rickshaw(Fr((x,yc(x)+o),(math.cos(rot),math.sin(rot))),**k)
rk(429.6,1.05,1.35,hood=0,puller=False); rk(444.5,-1.1,1.75,hood=1,puller=False); rk(386.3,1.05,-1.72,hood=2,puller=False,up=False); rk(369.0,1.0,1.5,hood=3,puller=True); rk(356.2,-1.0,-1.4,hood=1,puller=False)
for x,o,rot,k in((433.2,-.95,.3,dict(saree=True,top='#ff006e')),(423,1.5,2.8,dict(top='#f1faee')),(411.5,1.5,3.0,dict(saree=True)),(406.2,1.5,1.6,dict(hand='cup')),(401.5,1.45,3.3,dict(low='lungi',top='#8ecae6')),(391,-1.35,.4,dict(saree=True,top='#8338ec')),(379,-1.2,.2,dict(top='#fb8500')),(377.9,-1.3,2.9,dict(saree=True,top='#06d6a0')),(364.2,-1.15,.6,dict(low='lungi')),(359.8,1.3,2.9,dict()),(348.5,1.25,3.2,dict(saree=True,top='#ffb703')),(344.0,-1.2,.8,dict(top='#eae2b7')),(334,-.4,1.2,dict()),(331,.5,-1.2,dict(saree=True)),(329,-.9,1.5,dict())): person(Fr((x,yc(x)+o),(math.cos(rot),math.sin(rot))),'stand',**k)
for x in list(rng.uniform(326,446,60)):
    s=pick([-1,1]); g=Fr((x,yc(x)+s*R(1.55,1.95)),(math.cos(R(0,6)),math.sin(R(0,6)))); g=W.at(x,yc(x)+s*R(1.6,1.9),.05,R(0,6)); q=rng.integers(0,6)
    if q==0: lathe(g,(0,0,0),[(0,0),(.17,0),(.21,.32),(.2,.33),(.16,.05)],pick(['#e63946','#1f6fb2','#2a9d8f','#ffd60a']),FLAT)
    elif q==1: box(g,-.2,.2,-.16,.16,0,.3,'#b08968',WOOD); box(g,-.18,.2,-.14,.17,.31,.58,'#c9a66b',WOOD)
    elif q==2: lathe(g,(0,0,0),[(0,0),(.2,.02),(.24,.25),(.18,.5),(.06,.58),(.09,.66)],'#d9cdb0',CLOTH)
    elif q==3: tube(g,[(0,0,0),(0,0,.62),(0,0,.7)],[.15,.15,.07],pick(['#c1121f','#6b7078','#1f6fb2']),METAL,n=10); ring(g,(0,0,.74),.09,.012,'#888','z',METAL)
    elif q==4: plant(g,1.6)
    else: [ball(g,(R(-.18,.18),R(-.18,.18),.08+R(0,.1)),.07,pick(['#e76f51','#f4a261','#6a994e']),FLAT,n=6) for _ in range(14)]
# small shrine lights and hanging bulbs over the street
for x in np.arange(328,446,8.5):
    p=(x,yc(x)-2.3,4.3);q=(x+1.5,yc(x+1.5)+2.3,4.4); P=cable(p,q,.45,.008); 
    lamp(tuple(P[7]-[0,0,.12]),WARM*2.0)
NSTREET=len(T_)
