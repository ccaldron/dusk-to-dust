import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
"""Animated sea ripples: a loop of 32 slope maps from a real wave spectrum (gravity and surface tension), tiled 8 x 4 in one picture."""
import numpy as np, cv2
N=256; F=32; L=5.0; T=5.0; r=np.random.default_rng(4); k1=2*np.pi*np.fft.fftfreq(N,L/N); kx,kz=np.meshgrid(k1,k1); k=np.hypot(kx,kz); k[0,0]=1e-9
w=np.sqrt(9.81*k+7.4e-5*k**3); w0=2*np.pi/T; w=np.maximum(1,np.round(w/w0))*w0
th=np.arctan2(kx,-kz)-.55; spread=np.maximum(0,np.cos(th))**3*.9+.10*np.abs(np.cos(th))+.05; P=np.exp(-(2*np.pi/3.2/k)**4)*k**-3.55*spread*np.exp(-(k*.0085)**2); P[0,0]=0
h0=(r.normal(size=(N,N))+1j*r.normal(size=(N,N)))*np.sqrt(P); neg=lambda a:np.roll(np.roll(a[::-1,::-1],1,0),1,1); out=np.zeros((4*N,8*N,3),np.uint8); S=[]
for f in range(F):
    t=f*T/F; h=h0*np.exp(-1j*w*t)+np.conj(neg(h0))*np.exp(1j*w*t); S.append((np.fft.ifft2(1j*kx*h).real,np.fft.ifft2(1j*kz*h).real,np.fft.ifft2(h).real))
S=np.array(S); g=.135/np.sqrt((S[:,:2]**2).mean()); S[:,:2]*=g; S[:,2]*=1/np.abs(S[:,2]).max(); print('slope rms',np.sqrt((S[:,:2]**2).mean()),'max',np.abs(S[:,:2]).max())
for f in range(F): y,x=divmod(f,8); q=np.stack([.5+.5*S[f,2],.5+.5*np.clip(S[f,1]/.75,-1,1),.5+.5*np.clip(S[f,0]/.75,-1,1)],-1); out[y*N:(y+1)*N,x*N:(x+1)*N]=np.round(q*255) # BGR: height, slope z, slope x
cv2.imwrite(ROOT+'/public/data/ripple.webp',out,[cv2.IMWRITE_WEBP_QUALITY,90]); cv2.imwrite('/tmp/tn/ripple.jpg',out[:512,:1024])
import os; print(os.path.getsize(ROOT+'/public/data/ripple.webp')//1024,'KB')
