# the rickshaw that rides past: sampled on its own, so the page can move it
import parts as G, numpy as np, gzip
from parts import *
for a in(T_,UV_,C_,M_,K_): a.clear()
f=Fr((0,0),(1,0)); rickshaw(f,0,True,True,True,0,wheels=False); wheel(f,(0,1.12,.35),.35,5); [wheel(f,(x,-.42,.35),.35,6) for x in(-.47,.47)]
T=np.concatenate(T_);UV=np.concatenate(UV_);C=np.concatenate(C_);M=np.concatenate(M_);K=np.concatenate(K_)
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh; from PIL import Image
SC=rs.EmbreeScene();TriangleMesh(SC,T.astype(np.float32)); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(n,axis=1);n/=A[:,None]+1e-12
N=90000; r=np.random.default_rng(1); w=A*np.where(K>4,1.6,1); i=r.choice(len(T),N,p=w/w.sum()); b=r.random((N,2)); q=b.sum(1)>1; b[q]=1-b[q]; P=T[i,0]+(T[i,1]-T[i,0])*b[:,:1]+(T[i,2]-T[i,0])*b[:,1:]; uv=UV[i,0]+(UV[i,1]-UV[i,0])*b[:,:1]+(UV[i,2]-UV[i,0])*b[:,1:]
best=None
for s in(-1,1):
    o=P+n[i]*s*.006; k=np.zeros(N)
    for _ in range(16):
        d=r.normal(size=(N,3));d/=np.linalg.norm(d,axis=1,keepdims=True);d+=n[i]*s;d/=np.linalg.norm(d,axis=1,keepdims=True); k+=(SC.run(o.astype(np.float32),d.astype(np.float32),np.full(N,9,np.float32),query='OCCLUDED')<0)*np.where(d[:,2]>-.1,1,.3)
    best=k/16 if best is None else np.maximum(best,k/16)
keep=best>.02; c=C[i].copy(); t=M[i]==TEX; S=np.asarray(Image.open('/root/goli/build/signs.png').convert('RGB'))/255.; u=np.clip(uv[t].astype(int),0,2047); c[t]*=S[u[:,1],u[:,0]]; c*=.92+.16*r.random((N,1))
P,c,best,k=P[keep],np.clip(c[keep],0,1),best[keep],K[i][keep]; X=np.round((P+[2,2,.2])/.001).astype(np.uint16); m=len(P); z=np.zeros((m,8),np.uint8); buf=np.zeros((m,16),np.uint8); buf[:,:6]=X.view(np.uint8).reshape(m,6); buf[:,6:8]=0
buf[:,8:11]=np.round(c*63); buf[:,11]=np.round(np.sqrt(best)*31); buf[:,12]=k*32; buf[:,13]=int((np.log2(.013)+9)*12)
open('/root/goli/site/data/rick.bin','wb').write(gzip.compress(buf.tobytes(),9)); print(m,P.min(0),P.max(0))
