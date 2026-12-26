import pyarrow.parquet as pq,shapely,math,sys,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
O=(90.4060,23.7085);kx=math.cos(math.radians(O[1]))*111320;ky=110760
X=lambda g:shapely.transform(g,lambda a:(a-O)*(kx,ky))
x0,x1,y0,y1=map(float,sys.argv[1:5]);f,ax=plt.subplots(figsize=(15,15*(y1-y0)/(x1-x0)));cm=plt.cm.viridis
B=shapely.box(x0,y0,x1,y1);zoom=x1-x0<450
for w in pq.read_table('ov_water.parquet').to_pylist():
    g=X(shapely.from_wkb(w['geometry']))
    if g.intersects(B):
        for p in getattr(g,'geoms',[g]):
            if p.geom_type=='Polygon':ax.fill(*p.exterior.xy,color='#bcd')
for b in pq.read_table('ov_building.parquet').to_pylist():
    g=X(shapely.from_wkb(b['geometry']))
    if not g.intersects(B):continue
    for p in getattr(g,'geoms',[g]):ax.fill(*p.exterior.xy,color=cm(min(1,(b['num_floors'] or 0)/9)),ec='k',lw=.3)
    n=(b['names'] or {}).get('primary');c=g.centroid
    if B.contains(c):
        if n and zoom:ax.text(c.x,c.y,n[:22],fontsize=6,color='r',ha='center')
        elif zoom and b['num_floors']:ax.text(c.x,c.y,b['num_floors'],fontsize=6,color='w',ha='center')
seen=set()
for s in pq.read_table('ov_segment.parquet').to_pylist():
    g=X(shapely.from_wkb(s['geometry']))
    if not g.intersects(B):continue
    ax.plot(*g.xy,color='orange',lw=1);n=(s['names'] or {}).get('primary');m=g.interpolate(.5,normalized=True)
    if n and (n not in seen or zoom) and B.contains(m):seen.add(n);ax.text(m.x,m.y,n,fontsize=7,color='m')
ax.set_xlim(x0,x1);ax.set_ylim(y0,y1);ax.set_aspect('equal');ax.grid(alpha=.3);plt.tight_layout();plt.savefig(sys.argv[5],dpi=100)
