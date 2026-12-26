import time;t0=time.time()
from far import *
np.savez('/root/goli/build/mesh.npz',T=np.concatenate(T_).astype(np.float32),UV=np.concatenate(UV_),C=np.concatenate(C_),M=np.concatenate(M_),K=np.concatenate(K_),L=np.array(LAMPS,np.float32),steam=STEAM_P)
print('tris',sum(map(len,T_)),'lamps',len(LAMPS),round(time.time()-t0,1),'s')
