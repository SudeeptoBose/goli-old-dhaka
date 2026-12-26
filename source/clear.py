# walks the camera path and lists places where the eye is under the ground, inside something, or closer than .35 m to a point
import json,numpy as np
from scipy.spatial import cKDTree
w=np.array(json.load(open('/root/goli/src/path.json'))['walk'])[:,1:]
P=np.load('/root/goli/build/points.npz')['V']
def lean(a,b,c):
    p,q=b-a,c-b;return np.where(p*q<=0,0,np.sign(p)*np.minimum(abs(p+q)/2,np.minimum(3*abs(p),3*abs(q))))
def at(u):
    i=int(u);f=u-i;g=lambda k:w[min(max(i+k,0),len(w)-1)];a,b,c,d=g(-1),g(0),g(1),g(2);s,e,D=lean(a,b,c),lean(b,c,d),c-b
    return b+f*(s+f*(3*D-2*s-e+f*(s+e-2*D)))
U=np.arange(0,len(w)-1,.02);E=np.array([at(u)[:3] for u in U]);d,_=cKDTree(P).query(E);T=cKDTree(P[:,:2]);bad=0
for u,e,n in zip(U,E,d):
    z=P[T.query_ball_point(e[:2],.8 if u<11.5 else 2),2]; floor=np.percentile(z,5) if len(z) else -9; top=z.max() if len(z) else -9
    if n<.35 or e[2]<floor+.8 or (u>11.7 and e[2]<top+.5): bad+=1;print(round(u,2),e.round(1),'near',round(n,2),'floor',round(floor,1),'top',round(top,1))
print('checked',len(U),'bad',bad)
