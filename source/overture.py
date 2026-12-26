import pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.compute as pc, sys, os
rel,theme,typ=sys.argv[1:4]
B=(90.398,23.700,90.420,23.722)
s=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'),tls_ca_file_path=os.path.expanduser('~/.ccr/ca-bundle.crt')) if 0 else fs.S3FileSystem(anonymous=True,region='us-west-2')
d=ds.dataset(f'overturemaps-us-west-2/release/{rel}/theme={theme}/type={typ}/',filesystem=s,format='parquet')
f=(pc.field('bbox','xmin')<B[2])&(pc.field('bbox','xmax')>B[0])&(pc.field('bbox','ymin')<B[3])&(pc.field('bbox','ymax')>B[1])
t=d.to_table(filter=f);print(typ,t.num_rows,t.column_names)
import pyarrow.parquet as pq;pq.write_table(t,f'/root/goli/build/ov_{typ}.parquet')
