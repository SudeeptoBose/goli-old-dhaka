# Small modelling kit: everything ends up as coloured triangles in metres (x east, y north, z up).
import numpy as np, math, json
rng=np.random.default_rng(11)
T_,UV_,C_,M_,K_=[],[],[],[],[]
LAMPS=[]   # x,y,z, r,g,b, group (0 mains, 1 battery)
ATLAS=json.load(open('/root/goli/build/signs.json'))
FLAT,PLASTER,BRICK,WOOD,SHUT,ROAD,METAL,TEX,EMIT,CITY,LEAF,WATER,ROOF,CLOTH,BEMIT=range(15)
STATIC,SWAY,KITE,STEAM,BOAT=range(5)
def hexc(h):
    h=h.lstrip('#'); h=''.join(x*2 for x in h) if len(h)==3 else h; return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def col(c): return hexc(c) if isinstance(c,str) else np.asarray(c,float)
def soup(t,uv,c,m,k=0):
    t=np.asarray(t,np.float64); n=len(t); c=col(c)
    T_.append(t);UV_.append(np.asarray(uv,np.float32));C_.append(np.broadcast_to(c,(n,3)).astype(np.float32));M_.append(np.full(n,m,np.uint8));K_.append(np.full(n,k,np.uint8))
class Fr:
    def __init__(s,o,t,n=None):
        s.o=np.array([*o,0.][:3],float); t=np.array(t[:2],float);t/=np.linalg.norm(t); s.t=np.array([*t,0]); s.n=np.array([-t[1],t[0],0.]) if n is None else np.array([*n[:2],0.])
    def __call__(s,p): p=np.asarray(p,float); return s.o+p[...,0:1]*s.t+p[...,1:2]*s.n+p[...,2:3]*np.array([0,0,1.])
    def at(s,a,d,z=0,rot=0):
        c,q=math.cos(rot),math.sin(rot); f=Fr((0,0),(1,0)); f.o=s(np.array([a,d,z])); f.t=s.t*c+s.n*q; f.n=-s.t*q+s.n*c; return f
def quad(f,p,c,m=0,k=0,uv=None):
    P=f(np.array(p,float))
    if uv is None:
        w=np.linalg.norm(P[1]-P[0]);h=np.linalg.norm(P[3]-P[0]); u0,v0=np.dot(p[0],(1,1,0)),p[0][2]; uv=np.array([(u0,v0),(u0+w,v0),(u0+w,v0+h),(u0,v0+h)])
    soup(P[[[0,1,2],[0,2,3]]],np.asarray(uv)[[[0,1,2],[0,2,3]]],c,m,k)
def box(f,a0,a1,d0,d1,z0,z1,c,m=0,k=0):
    q=lambda *p:quad(f,p,c,m,k)
    q((a0,d1,z0),(a1,d1,z0),(a1,d1,z1),(a0,d1,z1));q((a0,d0,z0),(a1,d0,z0),(a1,d0,z1),(a0,d0,z1))
    q((a0,d0,z0),(a0,d1,z0),(a0,d1,z1),(a0,d0,z1));q((a1,d0,z0),(a1,d1,z0),(a1,d1,z1),(a1,d0,z1))
    q((a0,d0,z1),(a1,d0,z1),(a1,d1,z1),(a0,d1,z1));q((a0,d0,z0),(a1,d0,z0),(a1,d1,z0),(a0,d1,z0))
def tex(f,a0,a1,z0,z1,d,id,m=TEX,c=(1,1,1),k=0,d1=None):
    x,y,w,h=ATLAS[id]; d1=d if d1 is None else d1
    quad(f,[(a0,d,z0),(a1,d1,z0),(a1,d1,z1),(a0,d,z1)],c,m,k,uv=[(x+2,y+h-2),(x+w-2,y+h-2),(x+w-2,y+2),(x+2,y+2)])
def grid(P,uv,c,m,k=0):  # P (i,j,3) world
    a,b,cc,d=[X.reshape(-1,X.shape[-1]) for X in(P[:-1,:-1],P[1:,:-1],P[1:,1:],P[:-1,1:])]
    ua,ub,uc,ud=[X.reshape(-1,2) for X in(uv[:-1,:-1],uv[1:,:-1],uv[1:,1:],uv[:-1,1:])]
    soup(np.concatenate([np.stack([a,b,cc],1),np.stack([a,cc,d],1)]),np.concatenate([np.stack([ua,ub,uc],1),np.stack([ua,uc,ud],1)]),c,m,k)
def tube(f,pts,r,c,m=0,k=0,n=6,caps=True):  # r scalar or list, or list of (ra,rb) ellipses in frame axes for vertical lofts
    p=f(np.asarray(pts,float)); N=len(p); r=np.broadcast_to(np.asarray(r,float),(N,)) if np.ndim(r)<2 else np.asarray(r,float)
    d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9
    if r.ndim==2: A=np.broadcast_to(f.t,(N,3));B=np.broadcast_to(f.n,(N,3)); ra,rb=r[:,0],r[:,1]
    else:
        up=np.where(np.abs(d[:,2:3])>.9,np.array([[1.,0,0]]),np.array([[0,0,1.]])); A=np.cross(d,up);A/=np.linalg.norm(A,axis=1,keepdims=True);B=np.cross(d,A); ra=rb=r
    t=np.linspace(0,2*np.pi,n+1); P=p[:,None]+A[:,None]*(ra[:,None]*np.cos(t))[...,None]+B[:,None]*(rb[:,None]*np.sin(t))[...,None]
    L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); uv=np.stack(np.broadcast_arrays(t[None]*np.maximum(ra,rb).mean(),L[:,None]),-1)
    grid(P,uv,c,m,k)
    if caps:
        for e in(0,-1): q=P[e,:-1]; ce=np.broadcast_to(p[e],q.shape); tt=np.stack([ce,q,np.roll(q,-1,0)],1); soup(tt,np.zeros((len(tt),3,2)),c,m,k)
def ball(f,p,r,c,m=0,k=0,n=8):
    r=np.broadcast_to(np.asarray(r,float),(3,)); u=np.linspace(0,np.pi,n//2+2);v=np.linspace(0,2*np.pi,n+1)
    P=np.stack([np.sin(u)[:,None]*np.cos(v)*r[0]+p[0],np.sin(u)[:,None]*np.sin(v)*r[1]+p[1],np.broadcast_to(np.cos(u)[:,None],(len(u),n+1))*r[2]+p[2]],-1)
    grid(f(P),P[...,[0,2]],c,m,k)
def lathe(f,p,prof,c,m=0,k=0,n=12): # prof [(r,z)]
    prof=np.array(prof,float); tube(f,np.stack([np.full(len(prof),p[0]),np.full(len(prof),p[1]),p[2]+prof[:,1]],1),np.stack([prof[:,0]]*2,1),c,m,k,n,caps=False)
def ring(f,p,r,th,c,axis='d',m=0,k=0,n=20,rn=5):
    t=np.linspace(0,2*np.pi,n+1); a,b=np.cos(t)*r,np.sin(t)*r; z=np.zeros(n+1)
    q={'d':np.stack([a,z,b],1),'a':np.stack([z,a,b],1),'z':np.stack([a,b,z],1)}[axis]+np.array(p); tube(f,q,th,c,m,k,rn,False)
def wall(f,a0,a1,z0,z1,ops,c,m=PLASTER,d=0,rev=.22,revc=None):
    """wall with openings (a0,a1,z0,z1,arched)"""
    A=sorted({a0,a1,*[v for o in ops for v in o[:2]]});Z=sorted({z0,z1,*[v for o in ops for v in o[2:4]]})
    for i in range(len(A)-1):
        for j in range(len(Z)-1):
            x,y=(A[i]+A[i+1])/2,(Z[j]+Z[j+1])/2
            if a0<x<a1 and z0<y<z1 and not any(o[0]<x<o[1] and o[2]<y<o[3] for o in ops): quad(f,[(A[i],d,Z[j]),(A[i+1],d,Z[j]),(A[i+1],d,Z[j+1]),(A[i],d,Z[j+1])],c,m)
    rc=revc if revc is not None else col(c)*.85
    for o in ops:
        x0,x1,y0,y1=o[:4]; arch=len(o)>4 and o[4]
        ys=y1-(x1-x0)/2 if arch else y1
        for x in(x0,x1): quad(f,[(x,d,y0),(x,d-rev,y0),(x,d-rev,ys),(x,d,ys)],rc,m)
        quad(f,[(x0,d,y0),(x1,d,y0),(x1,d-rev,y0),(x0,d-rev,y0)],rc,m)
        if arch:
            t=np.linspace(0,np.pi,11);ax=(x0+x1)/2+np.cos(t)*(x1-x0)/2;az=ys+np.sin(t)*(y1-ys)
            for i in range(10):
                quad(f,[(ax[i],d,az[i]),(ax[i+1],d,az[i+1]),(ax[i+1],d,y1),(ax[i],d,y1)],c,m); quad(f,[(ax[i],d,az[i]),(ax[i+1],d,az[i+1]),(ax[i+1],d-rev,az[i+1]),(ax[i],d-rev,az[i])],rc,m)
        else: quad(f,[(x0,d,y1),(x1,d,y1),(x1,d-rev,y1),(x0,d-rev,y1)],rc,m)
def cable(p,q,sag,r=.011,c='#15151a',k=0,n=14,jit=0):
    t=np.linspace(0,1,n)[:,None]; P=np.asarray(p)*(1-t)+np.asarray(q)*t; P[:,2]-=sag*4*(t*(1-t))[:,0]
    if jit: P[1:-1]+=rng.normal(0,jit,(n-2,3))
    tube(W,P,r,c,FLAT,k,4,False); return P
W=Fr((0,0),(1,0))
def lamp(p,rgb,g=0,bulb=.045,f=W):
    P=f(np.array(p,float)); LAMPS.append([*P,*rgb,g]); 
    if bulb: ball(f,p,bulb,np.clip(np.array(rgb)/max(rgb)*.35+.68,0,1),BEMIT if g else EMIT,n=6)
WARM=np.array([1.,.62,.28]);TUBE=np.array([.75,.95,1.]);AMBER=np.array([1.,.55,.2])
