import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# Right-hand EVA glove from capsules, with a relaxed pose and a curled grip pose on the same vertices
import sys, math; sys.path.insert(0,ROOT+'/models')
import numpy as np
from suit_cloth import cone, ell, smin, field
from geo import *
# hand frame: wrist at origin, fingers along -Z, palm facing -Y, thumb toward -X (right hand, palm down)
F=[ # base, segment lengths, radii, splay deg
 ((-.0400,.001,-.093),(.040,.027,.023),(.0136,.0128,.0122),10),((-.0133,.004,-.099),(.044,.030,.024),(.0139,.0131,.0124),3),((.0135,.003,-.095),(.041,.028,.023),(.0135,.0127,.0121),-4),((.0385,-.001,-.085),(.034,.023,.021),(.0126,.0118,.0113),-12)]
TH=((-.034,-.010,-.030),(.044,.034,.028),(.0182,.0166,.0154))
def chain(base,L,splay,curl): # curl angles in degrees at each joint, bending toward -Y
    p=[np.array(base,float)]; a=0; s=math.radians(splay); R=[]
    for l,c in zip(L,curl): a+=math.radians(c); d=np.array([-math.sin(s)*math.cos(a),-math.sin(a),-math.cos(s)*math.cos(a)]); p.append(p[-1]+d*l); R.append(d)
    return p
REL=[(16,20,14),(18,22,14),(20,24,16),(22,26,18)]; GRIP=[(50,66,38),(54,70,40),(56,72,40),(58,72,40)]
def thumb(c): # hand-built directions for the thumb
    b=np.array(TH[0]); rel=[(-.62,-.22,-.75),(-.40,-.26,-.88),(-.22,-.24,-.95)]; gr=[(-.42,-.62,-.66),(.18,-.62,-.76),(.52,-.42,-.74)]; p=[b]
    for l,r,g in zip(TH[1],rel,gr): d=norm(np.array(r)*(1-c)+np.array(g)*c); p.append(p[-1]+d*l)
    return p
def bones(c):
    B=[]; 
    for (b,L,r,s),a,g in zip(F,REL,GRIP): B.append(chain(b,L,s*(1-.6*c),[x*(1-c)+y*c for x,y in zip(a,g)]))
    return B,thumb(c)
B0,T0=bones(0); B1,T1=bones(1)
def palm(P):
    d=ell(P,(0,.000,-.055),(.0545,.0245,.060)); d=smin(d,cone(P,(-.034,-.002,-.045),(-.040,.001,-.091),.0205,.0165),.012); d=smin(d,cone(P,(.031,-.002,-.045),(.038,-.001,-.083),.0195,.0150),.012); d=smin(d,cone(P,(-.02,-.006,-.03),TH[0],.022,.019),.012); d=smin(d,cone(P,(0,0,.03),(0,0,-.035),.041,.037),.018); return d
def sdf(P):
    d=palm(P); fs=[]
    for p,(b,L,r,s) in zip(B0,F):
        f=cone(P,p[0],p[1],r[0]*1.06,r[1]*1.04); f=smin(f,cone(P,p[1],p[2],r[1]*1.04,r[2]*1.03),.004); f=np.minimum(f,cone(P,p[2],p[3],r[2]*1.08,r[2]*1.02)); fs.append(f)
    g=fs[0]
    for f in fs[1:]: g=smin(g,f,.0015)
    d=smin(d,g,.007)
    t=T0; r=TH[2]; f=cone(P,t[0],t[1],r[0]*1.1,r[1]*1.05); f=smin(f,cone(P,t[1],t[2],r[1]*1.05,r[2]*1.05),.004); f=smin(f,cone(P,t[2],t[3],r[2]*1.08,r[2]),.004); return smin(d,f,.010)
v,f=field(sdf,(-.13,-.10,-.215),(.07,.05,.055),.0030); f=f[:,::-1]
n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); vol=np.einsum('ij,ij->',v[f[:,0]],n); f=f if vol>0 else f[:,::-1]
# skin weights: nearest bones
SG=[]; 
for i,(p,q) in enumerate(zip(B0+[T0],B1+[T1])):
    for k in range(3): SG.append((p[k],p[k+1],q[k],q[k+1],i,k))
def segd(P,a,b): ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab),0,1); return np.linalg.norm(P-a-t[:,None]*ab,axis=1),((P-a)@ab)/np.linalg.norm(ab)
def frame(a,b,up): z=norm(b-a); x=norm(np.cross(up,z)); y=np.cross(z,x); return np.stack([x,y,z],1)
def pose(P,N):
    D=[]; X=[]; NN=[]
    for (a0,b0,a1,b1,i,k) in SG:
        d,_=segd(P,a0,b0); D.append(d); up=np.array([0,1.,0]) if i<4 else np.array([.3,.9,0.]); R=frame(a1,b1,up if i<4 else np.array([.5,.8,.3]))@frame(a0,b0,up if i<4 else np.array([.5,.8,.3])).T; X.append((P-a0)@R.T+a1); NN.append(N@R.T)
    pd=np.maximum(palm(P),-.008)+.008; pd=np.where(P[:,2]>-.070,pd*.25,pd*1.35); D.append(pd); X.append(P); NN.append(N); D=np.stack(D); W=1/(np.maximum(D,1e-4)**5); 
    # a fingertip must not follow its neighbour
    own=np.argmin(D[:-1],0); fi=np.array([s[4] for s in SG]); mask=np.concatenate([(fi[:,None]==fi[own][None,:]).astype(float),np.ones((1,len(P)))]); W*=mask; W/=W.sum(0); return np.einsum('kn,kni->ni',W,np.stack(X)),norm(np.einsum('kn,kni->ni',W,np.stack(NN)))
import scipy.sparse as sp
def smooth(v,f,it,l=.5):
    n=len(v); I=np.r_[f[:,0],f[:,1],f[:,2],f[:,1],f[:,2],f[:,0]];J=np.r_[f[:,1],f[:,2],f[:,0],f[:,0],f[:,1],f[:,2]]; A=sp.coo_matrix((np.ones(len(I)),(I,J)),shape=(n,n)).tocsr(); A.data[:]=1; dg=np.asarray(A.sum(1)).ravel(); 
    for _ in range(it): v=v+l*((A@v)/dg[:,None]-v)
    return v
def vnorm(v,f): fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); n=np.zeros_like(v); [np.add.at(n,f[:,k],fn) for k in range(3)]; return norm(n)
v=smooth(v,f,3); n=vnorm(v,f)
# creases: rings at the joints, soft folds over the back of the hand, a seam bead round each fingertip cap
d=np.zeros(len(v)); tip=np.zeros(len(v))
for (a0,b0,a1,b1,i,k) in SG:
    dist,t=segd(v,a0,b0); L=np.linalg.norm(b0-a0); r=(F[i][2] if i<4 else TH[2])[k]; near=np.exp(-np.clip(dist-r*1.15,0,1)/.003); env=np.exp(-((t)/.0085)**2)+(.5*np.exp(-((t-L)/.0085)**2) if k<2 else 0); d+=near*env*np.sin(t*2*np.pi/.0072+np.sin(v[:,0]*300+v[:,1]*200)*.9)*.00085; 
    if k==2: tip=np.maximum(tip,near*np.clip((t-.002)/.0012,0,1)); d+=near*np.exp(-((t-.0015)/.0012)**2)*.0007
back=np.clip(n[:,1],0,1)*np.exp(-((v[:,2]+.055)/.035)**2); d+=back*(np.sin(v[:,2]*520+4*np.sin(v[:,0]*85)+2*np.sin(v[:,0]*190))*.00042+np.sin(v[:,0]*330+3*np.sin(v[:,2]*120))*.00025); d+=.00028*np.sin(v[:,0]*410+v[:,2]*180)*np.sin(v[:,1]*390+v[:,2]*260)*(1-tip)
v=v+n*d[:,None]; n=vnorm(v,f); v2,n2=pose(v,n)
np.savez(ROOT+'/models/glove_raw.npz',P=v,T=f,P2=v2,tip=tip); print('glove',len(v),len(f))
if __name__=='__main__':
    from preview import render
    a=v.copy(); b=v2.copy(); b[:,0]+=.17; P=np.r_[a,b]; T=np.r_[f,f+len(a)]; c=(P.min(0)+P.max(0))/2; render(P,T,'/tmp/glove.jpg',[(30,40,.75,c),(-60,-25,.75,c),(150,30,.75,c)],size=560,samples=16)
