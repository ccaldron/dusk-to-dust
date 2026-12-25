import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# Packs the second fine map (gen/moon2.c) the same way as the first.
import numpy as np, json, importlib.util, sys, io, contextlib
src=open(ROOT+'/tools/pack.py').read().split("meta={}")[0]; exec(src)
W,H,X,S=1024,4864,-512,2560; m=json.load(open(O+'meta.json'))
h=np.fromfile(D+'S1.f32','<f4').reshape(H,W); u=0.004; b=float(np.floor(h.min())); put('site.bin',enc(np.round((h-b)/u)))
a=np.fromfile(D+'S1b.rg8','u1').reshape(H//2,W//2,2); put('siteb.bin',np.concatenate([np.diff(a[:,:,c].astype(np.int16),axis=1,prepend=0).astype(np.uint8).ravel() for c in (0,1)]).tobytes())
rk=np.frombuffer(open(D+'rocks2.bin','rb').read(),dtype=[('x','<f4'),('s','<f4'),('D','<f4'),('t','u1'),('y','u1'),('k','u1'),('f','u1')]); rk=rk[np.argsort(rk['s'])]
o=b''.join([np.round((rk['x']-X)*63).clip(0,65535).astype('<u2').tobytes(),np.round((rk['s']-S)*13.4).clip(0,65535).astype('<u2').tobytes(),np.round(np.log2(rk['D']/0.4)*36).clip(0,255).astype('u1').tobytes(),rk['t'].tobytes(),rk['y'].tobytes(),rk['k'].tobytes()]); put('rocks2.bin',o)
m['W2']=dict(w=W,h=H,x0=X,s0=S,unit=u,base=b,rocks=len(rk),rx=63,rs=13.4); json.dump(m,open(O+'meta.json','w'),separators=(',',':')); print(m['W2'])
