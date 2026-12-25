import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
"""Packs the skies: eight heights for the ride down, and the big sunrise. Stored as sqrt(y/(1+y)), y = light / scale."""
import numpy as np, cv2, json, os
O=ROOT+'/public/data/'; W,H=1536,512; a=np.fromfile('/tmp/tn/fall.raw','f4').reshape(7,H,W,3).copy(); d=np.fromfile('/tmp/tn/dawn4k.raw','f4').reshape(1024,4096,4)[...,:3].copy()
for k,g in ((0,(.85,1,1.05)),(1,(.74,1,1.02)),(2,(.78,1,1)),(3,(.88,1,1))): a[k]*=np.array(g,'f4')
# sea level: the big sunrise above, a rough sea below
sm0=cv2.resize(d,(W,1024),interpolation=cv2.INTER_AREA); v=(np.arange(H//2)+.5)/(H//2); el=v**3*np.pi/2; mp=np.repeat(((1-np.sqrt(el[::-1]/(np.pi/2)))*1024-.5)[:,None],W,1).astype('f4'); up=cv2.remap(sm0,np.tile(np.arange(W,dtype='f4'),(H//2,1)),mp,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); lo=np.zeros_like(up); nv=np.sin(el); fr=.02+.98*(1-nv)**5; fr=fr*(.55+.45*np.clip(el*3,0,1)); sm=cv2.GaussianBlur(np.concatenate([up[:,-60:],up,up[:,:60]],1),(0,0),14)[:,60:-60]
for j in range(H//2): e=min(1.2,el[j]+.16); r=int((1-np.cbrt(e/(np.pi/2)))*(H//2)); lo[j]=sm[np.clip(r,0,H//2-1)]*fr[j]*1.0+np.array([.010,.030,.045])*.55
a=np.concatenate([a,np.concatenate([up,lo])[None]]); S=[.05,.06,.10,.18,.32,.38,.42,.45]; at=np.zeros((4*H,2*W,3),'u1'); r=np.random.default_rng(1); enc=lambda x,s:np.sqrt((x/s)/(1+x/s))
for k in range(8): e=enc(np.maximum(a[k],0),S[k])*255+r.uniform(-.5,.5,(H,W,1)); y,x=divmod(k,2); at[y*H:(y+1)*H,x*W:(x+1)*W]=np.clip(np.round(e),0,254)[...,::-1]
cv2.imwrite(O+'fall.jpg',at,[cv2.IMWRITE_JPEG_QUALITY,95,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); e=enc(np.maximum(d,0),.45)*255+r.uniform(-.5,.5,(1024,4096,1)); cv2.imwrite(O+'dawn.webp',np.clip(np.round(e),0,254).astype('u1')[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
lowres=[[[round(float(x),6) for x in p] for p in cv2.resize(a[k],(8,8),interpolation=cv2.INTER_AREA).reshape(-1,3)] for k in range(8)]
json.dump(dict(scale=S,h=[118000,72000,44000,25000,12000,7000,3300,3],dip=[10.94,8.57,6.71,5.07,3.51,2.68,1.84,0],low=lowres),open(O+'fall.json','w'),separators=(',',':')); print([os.path.getsize(O+f)//1024 for f in ('fall.jpg','dawn.webp','fall.json')],'KB'); cv2.imwrite('/tmp/tn/fall_p.jpg',cv2.resize(at,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
