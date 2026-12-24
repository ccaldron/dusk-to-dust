import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# Tileable surface-detail layers for vehicles and suits: RG slope, B albedo, A roughness (or coverage for wire mesh)
import numpy as np, os
from PIL import Image
N=512; y,x=np.mgrid[0:N,0:N]/N; rng=np.random.default_rng(3); out=[]
def slopes(h,k): sx=(np.roll(h,-1,1)-np.roll(h,1,1))*N/2*k; sy=(np.roll(h,-1,0)-np.roll(h,1,0))*N/2*k; f=lambda s:.5+.5*s/(1+np.abs(s)); return f(sx),f(sy)
def spec(beta,lo=1,hi=256,seed=0,ax=1,ay=1):
    r=np.random.default_rng(seed); f=np.fft.fftfreq(N)*N; FX,FY=np.meshgrid(f*ax,f*ay); k=np.sqrt(FX**2+FY**2); a=np.where((k>=lo)&(k<=hi),np.maximum(k,1e-6)**(-beta),0); z=np.fft.ifft2(a*np.exp(2j*np.pi*r.random((N,N)))).real; return z/z.std()
def vor(n,seed,p=2):
    r=np.random.default_rng(seed); P=r.random((n,2)); d1=np.full((N,N),9.);d2=d1.copy();idx=np.zeros((N,N),int); 
    for i,(a,b) in enumerate(P):
        dx=np.abs(x-a);dx=np.minimum(dx,1-dx);dy=np.abs(y-b);dy=np.minimum(dy,1-dy);d=np.hypot(dx,dy); c=d<d1; d2=np.where(c,d1,np.minimum(d2,d)); d1=np.where(c,d,d1); idx[c]=i
    return d1,d2,idx,P
def add(h,k,al,ro): a,b=slopes(h,k); out.append(np.stack([a,b,np.clip(al,0,1),np.clip(ro,0,1)],-1))
add(np.zeros((N,N)),1,np.full((N,N),.5),np.full((N,N),.5))
# 1 plain weave
t=32; wx=np.sin(np.pi*t*x*2);wy=np.sin(np.pi*t*y*2); ov=(np.floor(x*t*2)+np.floor(y*t*2))%2; warp=np.abs(np.sin(np.pi*x*t*2))*(ov*.6+.4); weft=np.abs(np.sin(np.pi*y*t*2))*((1-ov)*.6+.4); h=np.maximum(warp,weft); add(h*.0035+spec(1.6,2,40,1)*.0009,1.0,.5+.16*(h-.7)+.03*spec(1.3,2,60,2),.5+.0*h)
# 2 brushed metal with scratches
s=spec(.35,8,256,5,ax=.06,ay=1); h=s*.00022; sc=np.zeros((N,N))
for i in range(70):
    a=rng.uniform(0,np.pi);cx,cy=rng.random(2);L=rng.uniform(.02,.16); dx=(x-cx+.5)%1-.5;dy=(y-cy+.5)%1-.5; u=dx*np.cos(a)+dy*np.sin(a);v=-dx*np.sin(a)+dy*np.cos(a); sc=np.maximum(sc,np.exp(-(v/.0011)**2)*(np.abs(u)<L)*rng.uniform(.3,1))
add(h-sc*.0006,1.0,.5+.05*s*.5+.10*sc+.05*spec(1.6,1,20,6),.5+.10*spec(1.5,1,24,7)-.12*sc)
# 3 crinkled foil: tilted facets at three scales
h=np.zeros((N,N)); r=np.random.default_rng(9)
for n,a in ((26,1.),(90,.62),(330,.34)):
    d1,d2,idx,P=vor(n,n+1); g=r.normal(size=(n,2)); dx=(x-P[idx,0]+.5)%1-.5;dy=(y-P[idx,1]+.5)%1-.5; h+=a*(dx*g[idx,0]+dy*g[idx,1])*.55+a*.16*np.minimum(d2-d1,.03)
from scipy.ndimage import gaussian_filter
h=gaussian_filter(h,1.1,mode='wrap'); add(h,1.25,.5+.10*spec(1.4,2,40,11),.5+.08*spec(1.2,2,40,12))
# 4 soft fabric creases over fine weave
w=spec(1.7,2,26,21); w2=spec(1.7,2,26,22); q=np.sin(6.283*(x*3+w*.16))+np.sin(6.283*(y*2+x+w2*.18)); cr=1-np.abs(np.sin(6.283*(x*2-y*3+w*.22))); h=.010*q*.35+.013*cr**2+.004*spec(1.5,6,60,23); weave=np.sin(2*np.pi*96*x)*np.sin(2*np.pi*96*y); add(h*.55+weave*.00028,1.0,.5+.05*spec(1.4,2,60,24)+.05*weave,.5+0*x)
# 5 coarse webbing
t=8; ov=(np.floor(x*t*2)+np.floor(y*t))%2; a=np.abs(np.sin(np.pi*x*t*2));b=np.abs(np.sin(np.pi*y*t*1)); rib=np.sin(2*np.pi*x*t*8)*.12; h=np.where(ov>0,a**.6,(b**.6)*.8)+rib*ov; add(h*.011,1.0,.5+.22*(h-.7)+.04*spec(1.2,3,80,31),.5+0*x)
# 6 fine paint grain, chips
g=spec(.6,12,200,41); ch=np.clip(spec(1.5,3,50,42)-1.9,0,1); add(g*.00035-ch*.0012,1.0,.5+.035*spec(1.3,2,60,43)+.30*ch,.5+.07*spec(1.4,2,40,44)-.10*ch)
# 7 woven wire mesh (alpha in A)
t=16; u=(x+y)*t;v=(x-y)*t; du=np.abs(u-np.round(u));dv=np.abs(v-np.round(v)); wr=.17; al=np.maximum(np.clip((wr-du)/.05+.5,0,1),np.clip((wr-dv)/.05+.5,0,1)); hh=np.maximum(np.sqrt(np.clip(1-(du/wr)**2,0,1))*(1+.3*np.sin(np.pi*v)),np.sqrt(np.clip(1-(dv/wr)**2,0,1))*(1-.3*np.sin(np.pi*u))); a,b=slopes(hh*.010,1.); out.append(np.stack([a,b,.42+.16*hh,al],-1))
# 8 two smooth noises for dust and grime
n1=spec(1.5,1,90,51);n2=spec(1.25,3,160,52); out.append(np.stack([np.clip(.5+.2*n1,0,1),np.clip(.5+.2*n2,0,1),np.clip(.5+.2*spec(1.9,1,12,53),0,1),np.full((N,N),1.)],-1))
im=np.concatenate(out,0); A=np.uint8(np.round(im*255)); print(A.shape)
Image.fromarray(A[...,:3]).save(ROOT+'/public/data/detail_rgb.webp',quality=92,method=6); Image.fromarray(A[...,3]).convert('RGB').save(ROOT+'/public/data/detail_a.webp',quality=86,method=6)
print([os.path.getsize(ROOT+'/public/data/'+f)//1024 for f in ('detail_rgb.webp','detail_a.webp')],'KB'); W=Image.new('RGB',(1536,1536))
for i in range(9): W.paste(Image.fromarray(A[i*N:(i+1)*N,:,:3]),((i%3)*512,(i//3)*512))
W.resize((1000,1000)).save('/tmp/det.jpg')
