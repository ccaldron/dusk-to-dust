import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# Packs generator output for the web: 16-bit heights, plane-predicted, byte planes split, gzip.
import numpy as np, gzip, json, sys, os
D=ROOT+'/data/'; O=ROOT+'/public/data/'
def enc(h):
    h=h.astype(np.uint16).astype(np.int64); p=np.zeros_like(h)
    p[1:,1:]=h[1:,:-1]+h[:-1,1:]-h[:-1,:-1]; p[0,1:]=h[0,:-1]; p[1:,0]=h[:-1,0]
    r=((h-p)&0xffff).astype(np.uint16); s=r.astype(np.int16).astype(np.int32); z=((s<<1)^(s>>31)).astype(np.uint16)
    return (z&255).astype(np.uint8).tobytes()+(z>>8).astype(np.uint8).tobytes()
def put(name,raw):
    g=gzip.compress(raw,9,mtime=0); open(O+name,'wb').write(g); print(name,len(raw)//1024,'KB ->',len(g)//1024,'KB')
meta={}
L1=np.fromfile(D+'L1.f32','<f4').reshape(4096,2048); u=0.004; b=float(np.floor(L1.min())); meta['L1']=dict(w=2048,h=4096,unit=u,base=b,x0=-1024,s0=-512,step=1); put('l1.bin',enc(np.round((L1-b)/u)))
L2=np.fromfile(D+'L2.f32','<f4').reshape(2049,2049); u=0.03; b=float(np.floor(L2.min())); meta['L2']=dict(w=2049,h=2049,unit=u,base=b,x0=-8192,s0=-6144,step=8); put('l2.bin',enc(np.round((L2-b)/u)))
for n,un in (('A',2e-5),('B',1e-4)):
    a=np.fromfile(D+f'tile{n}.i16','<i2').reshape(1024,1024); put(f'tile{n}.bin',enc((a.astype(np.int32)+32768).astype(np.uint16))); meta['tile'+n]=dict(unit=un)
a=np.fromfile(D+'L1b.rg8','u1').reshape(2048,1024,2); put('l1b.bin',np.concatenate([np.diff(a[:,:,0].astype(np.int16),axis=1,prepend=0).astype(np.uint8).ravel(),np.diff(a[:,:,1].astype(np.int16),axis=1,prepend=0).astype(np.uint8).ravel()]).tobytes())
rk=np.frombuffer(open(D+'rocks.bin','rb').read(),dtype=[('x','<f4'),('s','<f4'),('D','<f4'),('t','u1'),('y','u1'),('k','u1'),('f','u1')])
rk=rk[np.argsort(rk['s'])]
o=b''.join([np.round((rk['x']+1024)*31).clip(0,65535).astype('<u2').tobytes(),np.round((rk['s']+512)*15.9).clip(0,65535).astype('<u2').tobytes(),np.round(np.log2(rk['D']/0.4)*36).clip(0,255).astype('u1').tobytes(),rk['t'].tobytes(),rk['y'].tobytes(),rk['k'].tobytes()]); meta['rocks']=len(rk); put('rocks.bin',o)
meta['route']=json.load(open(D+'route.json'))
json.dump(meta,open(O+'meta.json','w'),separators=(',',':'))
print('meta',os.path.getsize(O+'meta.json')//1024,'KB')
