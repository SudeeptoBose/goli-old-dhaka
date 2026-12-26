# writes walk.js (camera path, point counts), subset fonts, and the dots of the loading rickshaw
import json,gzip,numpy as np,base64,re,subprocess,sys
S='/root/goli/site/';w=json.load(open('/root/goli/src/path.json'))['walk'];i=json.load(open(S+'data/info.json'))
open(S+'walk.js','w').write("// Where you stand and what you look at, in metres on the map (east, north, up). One line is about a dozen steps.\nexport const WALK = [\n"+",\n".join('  '+json.dumps(r[1:]) for r in w)+"\n];\n// The two places you can fly to that the walk does not pass.\nexport const LOOKS = "+json.dumps(json.load(open('/root/goli/src/path.json'))['looks'])+";\nexport const INFO = "+json.dumps(i)+";\n")
b=np.frombuffer(gzip.decompress(open(S+'data/rick.bin','rb').read()),np.uint8).reshape(-1,16);p=b[:,:6].copy().view(np.uint16)*.001-[2,2,.2];k=b[:,12]>>5;c=(b[:,8:11]/63*255).astype(int)
near=p[:,0]>-.1; r=np.random.default_rng(2); idx=np.flatnonzero(near|(k>0)); g=np.floor(p[idx][:,1:]/.034).astype(int); o=np.argsort(-p[idx][:,0]); _,u=np.unique(g[o],axis=0,return_index=True); s=idx[o[u]]; r.shuffle(s)
out=np.zeros((len(s),6),np.uint8); out[:,0]=np.clip((p[s,1]+1)/2.6*255,0,255);out[:,1]=np.clip(p[s,2]/2.1*255,0,255);out[:,2:5]=c[s];out[:,5]=np.where(k[s]>4,k[s]-4,0)
t=open(S+'loader.js').read();t=re.sub(r"const DOTS = '[^']*'","const DOTS = '"+base64.b64encode(out.tobytes()).decode()+"'",t);open(S+'loader.js','w').write(t);print('loader dots',len(s),len(t)//1024,'KB')
bn=''.join(set(''.join(re.findall('[\u0980-\u09ff]+',open(S+'index.html').read()+open(S+'main.js').read()))))
for f,o,u in(('Galada-Regular','bangla','U+0980-09FF,U+200C,U+200D,U+25CC'),('HindSiliguri-Regular','text','U+0020-007E,U+00A0-00FF,U+2013-2019,U+201C,U+201D'),('HindSiliguri-Bold','bold','U+0020-007E,U+00A0-00FF,U+2013-2019')):
    a=[f'--unicodes={u}'] if o!='bangla' else [f'--text={bn} '] ; subprocess.run(['pyftsubset',f'/root/goli/build/{f}.ttf',*a,'--flavor=woff2',"--layout-features=*",f'--output-file={S}fonts/{o}.woff2'],check=True)
