import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# Extra boulders round the two craters the later jobs go down into. Appends to the generator's list, then repacks that list alone.
import numpy as np, gzip, json, sys, os
D=ROOT+'/data/'; O=ROOT+'/public/data/'; T=[('x','<f4'),('s','<f4'),('D','<f4'),('t','u1'),('y','u1'),('k','u1'),('f','u1')]
rk=np.frombuffer(open(D+'rocks.bin','rb').read(),dtype=T); rk=rk[rk['f']<9]; rng=np.random.default_rng(1989); new=[]
def lane(x,s,a,b,w): a=np.array(a,float);b=np.array(b,float); d=b-a; t=np.clip(((x-a[0])*d[0]+(s-a[1])*d[1])/(d@d),0,1); return np.hypot(x-a[0]-t*d[0],s-a[1]-t*d[1])<w
def ring(cx,cs,R,n,r0,r1,p,cap,keep,minD=.5,al=2.0):
    for _ in range(n):
        a=rng.uniform(0,2*np.pi); r=R*(r0+(r1-r0)*rng.random()**p); D=min(cap,minD*(1-rng.random()*.999)**(-1/al)); x=cx+r*np.cos(a); s=cs+r*np.sin(a)
        if keep(x,s,D): continue
        new.append((x,s,D,rng.integers(0,8),rng.integers(0,256),rng.integers(60,150),9))
A=(-692,3082); w=np.array([.930,-.367]); P=np.array(A)+w*76
kA=lambda x,s,D: lane(x,s,np.array(A)-w*4,np.array(A)+w*66,3.2+D*.6) or np.hypot(x-P[0],s-P[1])<9+D or np.hypot(x-A[0],s-A[1])<6+D or lane(x,s,P,P+np.array([.93,-.37])*150,3.4+D*.6)
ring(*A,64,520,1.02,3.3,1.7,4.2,kA); ring(*A,64,90,.1,.95,1.0,2.2,kA)
B=(565,2890); u=np.array([-.52,.854]); Q=np.array(B)+u*184  # the rim where the mast stands
kB=lambda x,s,D: lane(x,s,Q,np.array(B)+u*40,2.6+D*.6) or np.hypot(x-Q[0],s-Q[1])<10+D or lane(x,s,Q,(330,2990),3.4+D*.6) or lane(x,s,(330,2990),(97,2771),4+D*.6)
ring(*B,160,620,1.0,2.0,1.6,4.8,kB); ring(*B,160,420,.05,1.0,.8,3.4,kB)
new=np.array(new,dtype=T); print('added',len(new)); al=np.concatenate([rk,new]); al=al[np.argsort(al['s'],kind='stable')]; open(D+'rocks.bin','wb').write(al.tobytes())
o=b''.join([np.round((al['x']+1024)*31).clip(0,65535).astype('<u2').tobytes(),np.round((al['s']+512)*15.9).clip(0,65535).astype('<u2').tobytes(),np.round(np.log2(al['D']/0.4)*36).clip(0,255).astype('u1').tobytes(),al['t'].tobytes(),al['y'].tobytes(),al['k'].tobytes()])
g=gzip.compress(o,9,mtime=0); open(O+'rocks.bin','wb').write(g); m=json.load(open(O+'meta.json')); m['rocks']=len(al); json.dump(m,open(O+'meta.json','w'),separators=(',',':')); print('rocks',len(al),len(g)//1024,'KB')
