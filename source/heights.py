import json,rasterio,numpy as np,os
from concurrent.futures import ThreadPoolExecutor as P
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif')
B=(90.398,23.700,90.420,23.722)
def chk(o):
    if not o['name'].endswith('.tif'):return
    try:
        with rasterio.open('/vsicurl/https://storage.googleapis.com/open-buildings-temporal-data/'+o['name']) as r:
            b=transform_bounds('EPSG:4326',r.crs,*B)
            if r.bounds.left<b[2] and r.bounds.right>b[0] and r.bounds.bottom<b[3] and r.bounds.top>b[1]:
                w=from_bounds(*b,r.transform).intersection(rasterio.windows.Window(0,0,r.width,r.height)).round_offsets().round_lengths()
                a=r.read(window=w);t=r.window_transform(w)
                return o['name'],str(r.crs),r.descriptions,r.count,a.shape,list(t)[:6],a
    except Exception as e:return o['name'],str(e)[:90]
with P(24) as p:R=[x for x in p.map(chk,json.load(open('/root/goli/build/tiles.json'))['items']) if x]
for i,x in enumerate(R):
    print(x[:6]); 
    if len(x)>6:np.savez(f'/root/goli/build/h{i}.npz',a=x[6],t=np.array(x[5]),crs=x[1])
