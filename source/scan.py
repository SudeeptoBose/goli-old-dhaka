"""Scan the model with a virtual laser from along the camera's path, light every point, keep an even spacing, write the files."""
import numpy as np, json, sys, os, time, gzip, multiprocessing as mp
from PIL import Image
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
t0=time.time(); log=lambda *a:print(round(time.time()-t0,1),*a,flush=True)
B='/root/goli/build/'; z=np.load(B+'mesh.npz'); T,UV,C,M,K,L=[z[k] for k in('T','UV','C','M','K','L')]
E1=T[:,1]-T[:,0];E2=T[:,2]-T[:,0]; NN=np.cross(E1,E2); AR=np.linalg.norm(NN,axis=1); ok=AR>1e-9; T,UV,C,M,K,E1,E2,NN,AR=[a[ok] for a in(T,UV,C,M,K,E1,E2,NN,AR)]; NN/=AR[:,None]; AR/=2
SC=rs.EmbreeScene(); TriangleMesh(SC,T); log('scene',len(T))
SIGNS=np.asarray(Image.open(B+'signs.png').convert('RGB'))
FULL=float(os.environ.get('Q','.2')); GOAL=float(os.environ.get('GOAL','1'))
def path(n):
    P=np.array(json.load(open('/root/goli/src/path.json'))['walk'],float); u=np.linspace(0,len(P)-1.001,n); i=u.astype(int); f=(u-i)[:,None]; g=lambda k:P[np.clip(i+k,0,len(P)-1),1:]
    a,b,c,d=g(-1),g(0),g(1),g(2); 
    def lean(a,b,c): p,q=b-a,c-b; return np.where(p*q<=0,0,np.sign(p)*np.minimum(abs(p+q)/2,np.minimum(3*abs(p),3*abs(q))))
    s,e,D=lean(a,b,c),lean(b,c,d),c-b; return b+f*(s+f*(3*D-2*s-e+f*(s+e-2*D)))
CAM=path(700)[:,:3]; LOOKS=np.array(list(json.load(open('/root/goli/src/path.json'))['looks'].values()),float)
# the camera also comes down from above when you click a place on the overview
DOWN=np.array([l+np.r_[0,0,h,0,0,h*.75] for l in [*LOOKS,np.array([419.5,157,1.6,404.8,159.8,1.6])] for h in(24,60,110)])
def cast(o,d,far=None,occ=False):
    far=np.full(len(o),1e5,np.float32) if far is None else far.astype(np.float32)
    if occ: return SC.run(o.astype(np.float32),d.astype(np.float32),far,query='OCCLUDED')
    r=SC.run(o.astype(np.float32),d.astype(np.float32),far,output=1); return r['primID'],r['tfar']
def h3(i,j,k): 
    h=(i.astype(np.int64)*73856093)^(j.astype(np.int64)*19349663)^(k.astype(np.int64)*83492791); h=(h^(h>>13))*1274126177; return ((h^(h>>16))&0xffff)/65535.
def vn(p,s=1.,o=0.):
    q=p*s+o; i=np.floor(q); f=(q-i).astype(np.float32); f=f*f*(3-2*f); i=i.astype(np.int64); r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+h3(i[:,0]+a,i[:,1]+b,i[:,2]+c)*(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
    return r
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def shade(tri,p,uv,rng):
    c=C[tri].astype(np.float32).copy(); m=M[tri]; e=np.zeros(len(tri),np.uint8); w3=lambda u,s,t:np.stack([u[:,0]*s,u[:,1]*t,(u[:,0]*0+3.)],1)
    def on(k): return np.flatnonzero(m==k)
    c*= .94+.12*rng.random((len(c),1))
    i=on(1); q=p[i]
    if len(i):
        n1=vn(q,.55);n2=vn(q,2.7,9);st=vn(np.stack([(q[:,0]+q[:,1])*4,q[:,2]*.28,q[:,0]*0],1)); a=c[i]*(.70+.34*n1+.16*n2)[:,None]; a*=(1-.42*sm(.55,.85,st)*sm(.3,.8,n1))[:,None]; a=a*(1-.4*np.exp(-np.maximum(q[:,2],0)/.5))[:,None]
        far=(q[:,0]<300)|(q[:,0]>470); pe=sm(.70,.76,vn(q,1.1,31)+.12*vn(q,6))*(~far)*(q[:,1]>140); a=a*(1-pe[:,None])+pe[:,None]*np.array([.56,.29,.2])*(.75+.4*n2)[:,None]; c[i]=a
    i=on(2)
    if len(i):
        u=uv[i]; r=np.floor(u[:,1]/.078); x=u[:,0]/.25+.5*(r%2); mo=((u[:,1]/.078)%1<.14)|((x%1)<.05); v=h3(np.floor(x),r,r*0+5); a=c[i]*(.68+.5*v)[:,None]; a[mo]=np.array([.62,.57,.5]); c[i]=a*(.7+.4*vn(p[i],.6))[:,None]
    i=on(3); 
    if len(i): c[i]*=(.72+.42*vn(w3(uv[i],24,1.6)))[:,None]
    i=on(4)
    if len(i): c[i]*=(.55+.5*(np.sin(uv[i][:,1]*2*np.pi/.085)*.5+.5))[:,None]; r=sm(.62,.8,vn(p[i],2.1))[:,None]; c[i]=c[i]*(1-r*.6)+r*.6*np.array([.42,.24,.13])
    i=on(5)
    if len(i):
        q=p[i]; n=vn(q,.9); f=vn(q,7); a=c[i]*(.55+.4*n+.22*f)[:,None]; br=(vn(q,.23,50)>.52)&(q[:,1]>125)&(q[:,0]>300); x=q[:,0]/.24;y=q[:,1]/.12; ro=np.floor(y); xx=x+.5*(ro%2); mo=((y%1)<.12)|((xx%1)<.07); b=np.array([.5,.3,.23])*(.65+.6*h3(np.floor(xx),ro,ro*0))[:,None]; b[mo]=[.27,.24,.21]; a[br]=(b*(.7+.4*n)[:,None])[br]; c[i]=a
        far=(q[:,1]<118)|(q[:,0]<300)|(q[:,0]>470); g=far&(vn(q,.05,3)>.74); c[i[g]]*=[.75,.95,.62]
    i=on(6)
    if len(i): r=sm(.55,.75,vn(p[i],4))[:,None]*.55; c[i]=c[i]*(1-r)+r*np.array([.4,.23,.13])
    i=on(7)
    if len(i): u=np.clip(uv[i].astype(int),0,2047); c[i]*=SIGNS[u[:,1],u[:,0]]/255.
    e[m==8]=1; e[m==14]=2
    i=on(9)
    if len(i):
        u=uv[i]; cx=np.floor(u[:,0]/2.1);cz=np.floor(u[:,1]/3.1);fx=(u[:,0]/2.1)%1;fz=(u[:,1]/3.1)%1; w=(fx>.28)&(fx<.72)&(fz>.3)&(fz<.75); bid=np.floor(C[tri[i]][:,0]*997).astype(int); hh=h3(cx,cz,bid)
        n=vn(p[i],.35); a=c[i]*(.66+.45*n)[:,None]; br=(h3(bid,bid*3,bid)<.25); a[br]*=[.95,.72,.62]; a[(fz>.94)]*=.75; a*=(1-.35*sm(.5,.85,vn(np.stack([u[:,0]*2,u[:,1]*.2,bid*1.],1))))[:,None]
        lit=w&(hh<.42); a[w]=[.12,.12,.13]; wc=np.where((h3(cz,cx,bid)<.62)[:,None],[1,.78,.45],[.85,1,.98]); a[lit]=wc[lit]*(.55+.45*h3(cx,bid,cz))[lit,None]; e[i[lit]]=3; c[i]=a
    i=on(10); 
    if len(i): c[i]*=(.6+.7*rng.random(len(i)))[:,None]
    i=on(11)
    if len(i): c[i]=np.array([.10,.17,.2])*(.8+.4*rng.random((len(i),1)))
    i=on(12)
    if len(i): c[i]*=(.55+.6*vn(p[i],.8)-.0)[:,None]
    i=on(13)
    if len(i): c[i]*=(.78+.22*(np.sin(uv[i][:,0]*70)>0)*(np.sin(uv[i][:,1]*17)>-.4)+.08*vn(p[i],5))[:,None]
    return np.clip(c,0,1),e
def dirs(n,rng,down=0):
    k=np.arange(n)+rng.random(n)*.9; zc=1-2*(k/n) if not down else 1-2*(k/n)**.8; zc=np.clip(zc*1.0,-1,1); a=k*2.399963+rng.random()*6; r=np.sqrt(1-zc*zc); return np.stack([np.cos(a)*r,np.sin(a)*r,zc],1)
def scan(job):
    o,n,seed=job; rng=np.random.default_rng(seed); out=[]
    for s in range(0,n,400000):
        m=min(400000,n-s); d=dirs(n,rng) if n<=400000 else None
        if d is None: d=rng.normal(size=(m,3)); d/=np.linalg.norm(d,axis=1,keepdims=True)
        if o[2]>7: d=d[(d[:,2]<.35)]
        O=np.broadcast_to(o,d.shape)+rng.normal(0,.02,d.shape); pr,tf=cast(O,d); h=pr>=0; pr,tf,d,O=pr[h],tf[h],d[h],O[h]; p=O+d*tf[:,None]; vis=p.copy(); w=M[pr]==11
        if w.any(): # mirror: follow the bounce, and leave the point where the mirror image appears to be
            i=np.flatnonzero(w); keep=rng.random(len(i))<.12; j=i[~keep]; dd=d[j]*[1,1,-1]; p2,t2=cast(p[j]+[0,0,.004],dd); g=p2>=0; jj=j[g]; q=p[jj]+dd[g]*t2[g,None]; zz=p[jj][:,2]; pr[jj]=p2[g]; p[jj]=q; vis[jj]=q*[1,1,-1]+np.stack([zz*0,zz*0,2*zz],1); fl=np.zeros(len(p),bool); fl[jj]=1; kk=np.ones(len(p),bool); kk[j[~g]]=0; bad=fl&(M[pr]==11); kk&=~bad; pr,p,vis,d,fl=pr[kk],p[kk],vis[kk],d[kk],fl[kk]
        else: fl=np.zeros(len(p),bool)
        dd=d*np.where(fl[:,None],[1,1,-1],[1,1,1]); sg=np.where((NN[pr]*dd).sum(1)>0,-1,1).astype(np.int8)
        out.append((pr.astype(np.int32),p.astype(np.float32),vis.astype(np.float32),fl,sg))
    return [np.concatenate(x) for x in zip(*out)]
def light(a):
    pr,p,vis,sg,seed=a; rng=np.random.default_rng(seed); n=NN[pr].copy(); N=len(p)
    a_=T[pr];v0=p-a_[:,0];d00=(E1[pr]**2).sum(1);d01=(E1[pr]*E2[pr]).sum(1);d11=(E2[pr]**2).sum(1);d20=(v0*E1[pr]).sum(1);d21=(v0*E2[pr]).sum(1);den=d00*d11-d01*d01+1e-20;b=(d11*d20-d01*d21)/den;c=(d00*d21-d01*d20)/den; u=UV[pr]; uv=u[:,0]*(1-b-c)[:,None]+u[:,1]*b[:,None]+u[:,2]*c[:,None]
    n*=sg[:,None]; o=p+n*.012
    col,e=shade(pr,p,uv,rng)
    thin=np.isin(M[pr],[10,13]); 
    def lamps(o,n,k=10,shadow=True):
        d,i=LT.query(o,k=k,distance_upper_bound=60); R=np.zeros((len(o),4),np.float32)
        for q in range(k):
            g=np.flatnonzero(np.isfinite(d[:,q])); 
            if not len(g): break
            l=L[i[g,q]]; v=l[:,:3]+rng.normal(0,.05,(len(g),3))-o[g]; r=np.linalg.norm(v,axis=1); v/=r[:,None]; w=np.maximum(0,(v*n[g]).sum(1)*.85+.15)/(r*r+.12); pw=l[:,3:6].max(1)*w; h=pw>.004; g=g[h]
            if not len(g): continue
            l,v,r,w=l[h],v[h],r[h],w[h]; oc=cast(o[g],v,np.maximum(r-.16,.01),True)<0 if shadow else np.ones(len(g),bool); g,l,w=g[oc],l[oc],w[oc]; mn=l[:,6]<.5
            R[g[mn],:3]+=(l[:,3:6]*w[:,None])[mn]; R[g[~mn],3]+=(l[:,3]*w)[~mn]
        return R
    Ls=lamps(o,n); S=14; sky=np.zeros(N,np.float32); bn=np.zeros((N,4),np.float32)
    for q in range(S):
        d=rng.normal(size=(N,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); d=d+n; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; h,tf=cast(o,d); mi=h<0; sky+=mi*np.where(d[:,2]>-.05,1,.12)
        if q<5: g=np.flatnonzero(~mi); g=g[rng.random(len(g))<1]; hp=o[g]+d[g]*tf[g,None]; nn=NN[h[g]]; nn=nn*np.sign(-(nn*d[g]).sum(1))[:,None]; bn[g]+=lamps(hp+nn*.012,nn,5)*np.concatenate([C[h[g]]**2.2,np.full((len(g),1),.35)],1)
    sky/=S; R=Ls+bn/5*1.0
    sd=np.array([-.86,-.44,.27]);sd/=np.linalg.norm(sd); nl=np.maximum(0,(n*sd).sum(1)); nl[thin]=np.abs((n*sd).sum(1))[thin]*.7+.1; g=np.flatnonzero(nl>0); sun=np.zeros(N,np.float32); sun[g]=nl[g]*(cast(o[g],np.broadcast_to(sd,(len(g),3))+rng.normal(0,.012,(len(g),3)),None,True)<0)
    return col.astype(np.float32),e,sky,sun,R,K[pr]
if __name__=='__main__':
    from scipy.spatial import cKDTree
    CT=cKDTree(np.r_[CAM,LOOKS[:,:3]]); LT=cKDTree(L[:,:3])
    seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(CAM,axis=0),axis=1))]; J=[]; rng=np.random.default_rng(3)
    walk=CAM[:,2]<3
    for lo,hi,stp,n in((0,seg[walk].max(),2.4,900000),(seg[walk].max(),seg.max(),17,1500000)):
        for s in np.arange(lo+.3,hi,stp):
            o=np.array([np.interp(s,seg,CAM[:,k]) for k in range(3)])
            if lo==0: o=o+np.r_[rng.normal(0,.12,2),rng.uniform(-.35,.5)]
            J.append((o,int(n*FULL),len(J)))
    for o in((338,136,8),(336,134,4.5),(334,130,20),*[l[:3]+q for l in LOOKS for q in np.array([(0,0,0),(5,-2,2),(-4,4,1),(1,3,-3)])],*DOWN[:,:3]): J.append((np.array(o,float),int(1200000*FULL),len(J)))
    with mp.Pool(4) as p: Rr=p.map(scan,J,1)
    pr,P,V,FLIP,SG=[np.concatenate(x) for x in zip(*Rr)]; log('hits',len(pr),'stations',len(J))
    # thin parts the laser would miss: cables, kites, garlands
    i=np.flatnonzero((K==1)|(K==2)|((C.max(1)<.2)&(AR<.05)&(M==0))); d=CT.query(T[i,0])[0]; wt=AR[i]/np.maximum(d,1.2)**2*np.where(K[i]==2,14,1.); m=int(1600000*GOAL); q=i[rng.choice(len(i),m,p=wt/wt.sum())]; a=rng.random((m,2)); f=a.sum(1)>1; a[f]=1-a[f]; X=T[q,0]+E1[q]*a[:,:1]+E2[q]*a[:,1:]
    ex=np.concatenate([pr,q.astype(np.int32)]); P=np.concatenate([P,X.astype(np.float32)]); V=np.concatenate([V,X.astype(np.float32)]); FLIP=np.r_[FLIP,np.zeros(m,bool)]; near_=np.r_[CAM,LOOKS[:,:3]][CT.query(X)[1]]; SG=np.r_[SG,np.where((NN[q]*(near_-X)).sum(1)>0,1,-1).astype(np.int8)]; pr=ex
    # how close the camera gets to each spot while that spot is in view
    CP=np.r_[path(260),LOOKS,DOWN]; vd=np.zeros(len(V),np.float32)
    def near(q):
        r=np.full(len(q),1e4)
        for c in CP:
            f=c[3:]-c[:3]; f/=np.linalg.norm(f); rt=np.array([f[1],-f[0],0]);rt/=np.linalg.norm(rt); up=np.cross(rt,f); v=q-c[:3]; z=v@f; a=np.abs(v@rt);b=np.abs(v@up); d=np.linalg.norm(v,axis=1); inn=(z>.2)&(a<z*1.05+.3)&(b<z*.68+.3); r=np.where(inn&(d<r),d,r)
        return r
    street=(V[:,0]>318)&(V[:,0]<458)&(V[:,1]>112)&(V[:,1]<186)&(V[:,2]>-24)&(V[:,2]<40)
    for sel,vs in((np.flatnonzero(street),.4),(np.flatnonzero(~street),5.)):
        g=np.floor(V[sel]/vs).astype(np.int64)+4096; ky=g[:,0]<<40|g[:,1]<<20|g[:,2]; u,iv=np.unique(ky,return_inverse=True); cen=(np.stack([u>>40,(u>>20)&0xfffff,u&0xfffff],1)-4096+.5)*vs; parts_=np.array_split(cen,4)
        with mp.Pool(4) as p: r=np.concatenate(p.map(near_,[(near_args,x) for x in parts_])) if False else np.concatenate([near(x) for x in parts_])
        vd[sel]=r[iv]
    log('view distances'); dist=np.clip(np.where(vd>5e3,CT.query(V,workers=4)[0]*3+2,vd),1.15,None)*np.where((M[pr]==7)&(AR[pr]>.03),.45,1.); street=(V[:,0]>318)&(V[:,0]<458)&(V[:,1]>112)&(V[:,1]<186)&(V[:,2]>-24)&(V[:,2]<40)
    def thin(sel,target):
        o=sel[rng.permutation(len(sel))]; lo,hi=.0015,.08
        for _ in range(7):
            de=(lo*hi)**.5; lv=np.round(np.log2(dist[o]*de)*2); s=2**(lv/2); key=(np.floor(V[o]/s[:,None]).astype(np.int64)+(1<<20)); k=(key[:,0]*73856093)^(key[:,1]*19349663*4096)^(key[:,2]*83492791*64)^(lv.astype(np.int64)<<50); u=np.unique(k,return_index=True)[1]
            if len(u)>target: lo=de
            else: hi=de
        return o[u],s[u],de
    NS,NC=int(2800000*GOAL),int(2000000*GOAL); a,sa,da=thin(np.flatnonzero(street),NS); b,sb,db=thin(np.flatnonzero(~street),NC); log('kept',len(a),len(b),'spacing',round(da,4),round(db,4))
    I=np.r_[a,b]; size=np.r_[sa,sb]; th=(C[pr[I]].max(1)<.2)&(M[pr[I]]==0)&(AR[pr[I]]<.02)&(V[I][:,2]>2.3)|(K[pr[I]]==2)&(AR[pr[I]]<.05); size[th]=np.minimum(size[th],np.where(size[th]>.05,size[th]*.35,.019)); ns=len(a); sp=[I[x::64] for x in range(64)]
    with mp.Pool(4) as p: Rl=p.map(light,[(pr[s],P[s],V[s],SG[s],k) for k,s in enumerate(sp)],1)
    o=np.empty(len(I),int); 
    pos=np.concatenate([np.arange(len(I))[x::64] for x in range(64)]); o[pos]=np.arange(len(I)); col,e,sky,sun,R,kd=[np.concatenate(x)[o] for x in zip(*Rl)]; log('lit')
    np.savez(B+'points.npz',V=V[I],size=size,col=col,e=e,sky=sky,sun=sun,R=R,kd=kd,ns=ns,flip=FLIP[I],tri=pr[I]); log('saved')
