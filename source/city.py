import pyarrow.parquet as pq,shapely,math,numpy as np,pickle
from rasterio.features import rasterize
from rasterio.warp import transform
from affine import Affine
O=(90.4060,23.7085);S=(math.cos(math.radians(O[1]))*111320,110760)
L=lambda g:shapely.transform(g,lambda a:(a-O)*S)
U=lambda g:shapely.transform(g,lambda a:np.array(transform('EPSG:4326','EPSG:32646',a[:,0],a[:,1])).T)
B=[]
for b in pq.read_table('ov_building.parquet').to_pylist():
    g=shapely.from_wkb(b['geometry'])
    for p in getattr(g,'geoms',[g]):
        if p.geom_type=='Polygon':B.append(dict(ll=p,p=L(p),n=(b['names'] or {}).get('primary'),f=b['num_floors'],src=b['sources'][0]['dataset']))
hs=[[] for _ in B]
for i in(0,1):
    z=np.load(f'h{i}.npz');a=z['a'];t=Affine(*z['t'])
    ids=rasterize([(U(b['ll']),k+1) for k,b in enumerate(B)],out_shape=a.shape[1:],transform=t,dtype='int32')
    m=(ids>0)&(a[2]>.2);I=ids[m];H=a[1][m];o=np.argsort(I);I=I[o];H=H[o]
    c=np.searchsorted(I,np.arange(1,len(B)+2))
    for k in range(len(B)):
        if c[k+1]>c[k]:hs[k].append(H[c[k]:c[k+1]])
for b,h in zip(B,hs):b['h']=float(np.percentile(np.concatenate(h),70)) if h else None;del b['ll']
f=np.array([(b['f'],b['h']) for b in B if b['f'] and b['h']]);print(len(B),len(f),sum(b['h'] is not None for b in B))
for k in range(1,9):print(k,np.round(np.percentile(f[f[:,0]==k,1],[10,50,90]),1))
R=[dict(g=L(shapely.from_wkb(s['geometry'])),c=s['class'],n=(s['names']or{}).get('primary')) for s in pq.read_table('ov_segment.parquet').to_pylist()]
W=[]
for w in pq.read_table('ov_water.parquet').to_pylist():
    g=shapely.make_valid(L(shapely.from_wkb(w['geometry'])))
    if g.area>300:W.append(g)
G=[(L(shapely.from_wkb(w['geometry'])),w['class']) for w in pq.read_table('ov_land_use.parquet').to_pylist()]
pickle.dump((B,R,shapely.union_all(W),G),open('city.pkl','wb'))
