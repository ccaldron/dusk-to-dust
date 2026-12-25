import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# The same suit, on its feet: torso with hips instead of a lap, and a straight leg that a two-bone skin can bend.
import sys; sys.path.insert(0,ROOT+'/models')
from suit_cloth import *
def body(P,g=0.0):
    x=np.abs(P[...,0]); Q=np.stack([x,P[...,1],P[...,2]],-1); k=.05
    d=ell(P,(0,.355,.02),(.222-g,.235,.158-g)); d=smin(d,ell(P,(0,.14,.005),(.205-g,.20,.160-g)),k); d=smin(d,ell(P,(0,.0,.022),(.208-g,.135-g,.170-g)),k)
    d=smin(d,ell(Q,(.098,-.035,.018),(.122-g,.115-g,.132-g)),.04)
    d=smin(d,cone(Q,(.10,.47,.015),(.235,.455,.015),.100-g,.093-g),.05); d=smin(d,cone(P,(0,.47,.0),(0,.55,-.005),.150-g,.128-g),.04); return d
def pinb(V):
    x=np.abs(V[:,0]); w=np.zeros(len(V)); w[V[:,1]>.545]=1; w[x>.262]=np.where(V[x>.262][:,1]>.33,1,0); w[(V[:,2]>.125)&(V[:,1]>.02)]=.8; w[V[:,1]<-.115]=.9; return w
which=sys.argv[1]
if which=='body':
    def seg(V,a,b): a=np.asarray(a,float);b=np.asarray(b,float); ab=b-a;L=np.linalg.norm(ab);ab/=L; t=(V-a)@ab; r=V-a-t[:,None]*ab; x=np.cross(ab,[0,1,0] if abs(ab[1])<.9 else [0,0,1]);x/=np.linalg.norm(x);y=np.cross(ab,x); return t,np.linalg.norm(r,axis=1),np.arctan2(r@y,r@x),L
    def seedb(V):
        Q=V.copy(); Q[:,0]=np.abs(V[:,0]); d=np.zeros(len(V))
        t,r,an,L=seg(V,(0,-.12,.0),(0,.5,.0)); env=np.exp(-((t-.24)/.10)**2)*.9+.35*np.exp(-((t-.46)/.12)**2)+.55*np.exp(-((t-.07)/.06)**2); near=np.clip((V[:,2]+.20)/.05,0,1)*(np.abs(V[:,0])<.25); ph=t*2*np.pi/.052+1.3*np.sin(an)+.9*np.sin(2*an+t*7+2)+.5*np.sin(5*an+t*19); d+=near*env*(np.sin(ph)+.3*np.sin(ph*1.7+an*3))
        t,r,an,L=seg(Q,(.10,.47,.015),(.235,.455,.015)); d+=np.exp(-((t-.09)/.05)**2)*(t>0)*np.sin(t*2*np.pi/.040+1.3*np.sin(an))*.7
        e=.004; g=np.stack([body(V+np.eye(3)[k]*e)-body(V-np.eye(3)[k]*e) for k in range(3)],1); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9); return V+g*(np.clip(d,-1.3,1.3)*.0062)[:,None]
    P,T=simulate(lambda P:body(P,0),lambda P:body(P,.011),(-.36,-.22,-.26),(.36,.72,.26),pinb,grow=.105,voxel=.0072,frames=34,pressure=.8,bend=.14,seed=seedb,grav=(0,-.8,0)); np.savez(ROOT+'/models/stand_raw.npz',P=P,T=T)
if which=='leg': # hip at the origin, knee .44 along -Z, cuff at .74; +Y is the front of the leg
    KN=.44; END=.755
    def leg(P,g=0):
        d=cone(P,(0,-.006,.02),(0,.004,-KN),.124-g,.099-g); d=smin(d,cone(P,(0,.004,-KN),(0,-.004,-END),.098-g,.088-g),.03); return smin(d,ell(P,(0,-.035,-KN-.12),(.082-g,.070-g,.13)),.04)
    def pin(V): w=np.zeros(len(V)); w[V[:,2]>-.02]=1; w[V[:,2]<-(END-.015)]=1; return w
    def rings(V):
        z=-V[:,2]; a=np.arctan2(V[:,1],V[:,0]); env=sum(A*np.exp(-((z-c)/w)**2) for c,w,A in ((KN,.085,1.0),(.12,.08,.6),(.66,.07,.75),(.28,.08,.3))); ph=z*2*np.pi/.050+1.1*np.sin(a+.4)+.9*np.sin(2*a+z*8)+.7*np.sin(3*a-z*13+1); return env,np.sin(ph)+.35*np.sin(ph*1.7+a*2)
    def seed(V):
        e,q=rings(V); R=V.copy(); r=np.linalg.norm(V[:,:2],axis=1,keepdims=True); R[:,:2]+=V[:,:2]/np.maximum(r,1e-6)*(e*q*.0062)[:,None]; return R
    def rest(V):
        z=V[:,2]; e=np.clip(-z,0,.78); xs=np.linspace(0,.78,200); den=.14+.34*np.exp(-((xs-KN)/.09)**2)+.13*np.exp(-((xs-.12)/.08)**2)+.18*np.exp(-((xs-.66)/.07)**2); g=np.interp(e,xs,np.cumsum(den)*(xs[1]-xs[0])); R=V.copy(); R[:,2]=z-g; R[:,:2]*=1.03; return R
    P,T=simulate(lambda P:leg(P,0),lambda P:leg(P,.010),(-.16,-.16,-.88),(.16,.16,.18),pin,grow=0.0,voxel=.0066,frames=40,pressure=.9,bend=.12,h=.009,rest=rest,seed=seed,grav=(0,-.3,0)); np.savez(ROOT+'/models/leg_raw.npz',P=P,T=T)
