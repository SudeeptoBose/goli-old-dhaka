import numpy as np,gzip,os,glob,json
B='/root/goli/build/';O='/root/goli/site/data/';z=np.load(B+'points.npz');V,size,col,e,sky,sun,R,kd,ns=[z[k] for k in('V','size','col','e','sky','sun','R','kd','ns')]; ns=int(ns)
for f in glob.glob(O+'street*')+glob.glob(O+'city*'):os.remove(f)
rng=np.random.default_rng(5)
# steam from the kettle
ST=np.load(B+'mesh.npz')['steam']
q6=lambda x,b=6:np.clip(np.round(x*(2**b-1)),0,2**b-1).astype(np.uint8)
R=np.maximum(R,0); em=np.isin(e,[1,3]); R[em]=R[em]+np.array([1,1,1,0])*np.where(e[em]==3,1.6,3.2)[:,None]; R[e==2,3]+=3.2
def write(name,idx,org,step,per):
    n=len(idx); print(name,n,(V[idx].max(0)-org)/step); assert ((V[idx]-org)/step).max()<65535 and (V[idx]-org).min()>=0
    idx=idx[rng.permutation(n)]; k=0
    for s in range(0,n,per):
        i=idx[s:s+per]; X=np.round((V[i]-org)/step).astype(np.int64); c=X>>8; key=0
        for b in range(8): key=key|((c[:,0]>>b&1)<<(3*b))|((c[:,1]>>b&1)<<(3*b+1))|((c[:,2]>>b&1)<<(3*b+2))
        o=np.lexsort((X[:,2],X[:,1]>>4,X[:,0]>>4,key)); i=i[o];X=X[o]; cols=[]
        for a in range(3): d=np.diff(X[:,a],prepend=0); d=(d+32768)%65536-32768; zz=((d<<1)^(d>>15))&65535; cols+= [(zz>>8).astype(np.uint8),(zz&255).astype(np.uint8)]
        g=q6(col[i,1]);r=q6(col[i,0]);b=q6(col[i,2]); cols+=[g,r-g,b-g,q6(np.sqrt(sky[i]),5),(kd[i]*32+q6(sun[i],4)).astype(np.uint8),np.clip(np.round((np.log2(size[i])+9)*12),0,255).astype(np.uint8)]
        L=[q6(np.sqrt(np.minimum(R[i,j],4)/4)) for j in range(4)]; cols+=[L[1],L[0]-L[1],L[2]-L[1],L[3]]
        d=gzip.compress(b''.join(x.tobytes() for x in cols),9); open(f'{O}{name}-{k}.bin','wb').write(d); print(name,k,len(i),len(d)//1024,'KB',round(len(d)/len(i),2)); k+=1
    return k
i=np.arange(len(V)); pn=int(os.environ.get('PER','400000'))
a=write('street',i[:ns],np.array([318,112,-24.]),.0025,pn); b=write('city',i[ns:],np.array([-1320,-1320,-60.]),.0445,pn)
json.dump(dict(street=a,city=b,ns=ns,nc=len(V)-ns),open(O+'info.json','w'))
