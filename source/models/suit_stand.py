import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# The standing suit, assembled from the seated one's own parts: same chest box, hoses and pack, new hips, legs and boots.
import sys; sys.path.insert(0,ROOT+'/models')
from geo import *
src=open(ROOT+'/models/suit.py').read(); G_={}
a=src.index('# leg pockets and straps'); b=src.index('# life-support pack'); c=src.index('# what the wearer sees instead'); d=src.index('# boots'); e=src.index('BT=boot();')
exec(src[:a].replace("raw('body')","raw('stand')"),G_); exec(src[b:c],G_); exec(src[d:e],G_)
B,BU=G_['B'],G_['BU']; raw,orient,bag=G_['raw'],G_['orient'],G_['bag']
# a belt with a carabiner, for the cable later on
P=G_['P2']; 
def ringat(y,push,n=44):
    o=[]
    for t in np.linspace(0,2*np.pi,n+1)[:-1]:
        dr=np.array([math.sin(t),0,-math.cos(t)]); s=(np.abs(P[:,1]-y)<.03); q=P[s]; ang=np.arctan2(q[:,0],-q[:,2]); df=np.abs((ang-t+np.pi)%(2*np.pi)-np.pi); k=q[df<.16]; r=(np.hypot(k[:,0],k[:,2]).max() if len(k) else .17)+push; o.append(dr*r+[0,y,0])
    return o
B.tube(ringat(.035,.004),.012,'web',closed=True,sides=8); f=min(ringat(.035,.008),key=lambda p:p[2]); B.box(np.array(f)+[0,0,-.006],(.055,.038,.014),'steel',b=.004); B.tube([np.array(f)+[.014*math.cos(t),-.034+.022*math.sin(t),-.010] for t in np.linspace(0,2*np.pi,13)[:-1]],.0035,'steel',closed=True,sides=6)
BT=G_['boot']()
# leg
L=Mesh(); q=raw('leg'); PP,T=q['P'],orient(q['P'],q['T']); T=T[(PP[T].min(1)[:,2]>-.757)&(PP[T].max(1)[:,2]<.085)]; N=vnormals(PP,T); F=simplify(PP,T,.34,.004); F,P2,N2=compact(F,PP,N); print('leg tris',len(F)); L.add(P2,F,'beta',nor=N2)
def frontr(ang,z):
    s=(np.abs(P2[:,2]-z)<.02); q=P2[s]; an=np.arctan2(q[:,1],q[:,0]); df=np.abs((an-ang+np.pi)%(2*np.pi)-np.pi); k=q[df<.25]; return np.hypot(k[:,0],k[:,1]).max()
for z0 in (-.70,): # cuff strap
    L.tube([(frontr(t,z0)*1.02*math.cos(t),frontr(t,z0)*1.02*math.sin(t),z0) for t in np.linspace(-np.pi,np.pi,29)[:-1]],.007,'web',closed=True,sides=6)
# strap-on pocket, front and outside of the thigh (built for the right leg, mirrored in game)
an=math.radians(48); r=frontr(an,-.25); c_=np.array([r*math.cos(an),r*math.sin(an),-.245]); RZ=rotm(0,0,math.degrees(an)-90); bag(L,c_+RZ@np.array([0,.012,0]),(.125,.036,.175),'betaflat',.004,37,R=RZ,sub=.025,b=.3); L.box(c_+RZ@np.array([0,.033,.062]),(.128,.006,.046),'betaflat',b=.002,R=RZ)
for z0 in (-.185,-.305): L.tube([(frontr(t,z0)*1.015*math.cos(t),frontr(t,z0)*1.015*math.sin(t),z0) for t in np.linspace(-np.pi,np.pi,29)[:-1]],.0055,'web',closed=True,sides=6)
def wts(P,N): t=np.clip((-P[:,2]-(.44-.085))/.17,0,1); t=t*t*(3-2*t); return np.round(np.stack([1-t,t,t*0,t*0],1)*255).astype('u1'),4,'u1'
if __name__=='__main__':
    occ=occluders([(B,None,None),(BU,None,None)]); ol=occluders([(L,None,None)]); ob=occluders([(BT,None,None)])
    pack(ROOT+'/public/data/stand.bin',dict(stand=dict(mesh=B,occ=occ,maxd=.6,fine=(.045,.65),simp=(.42,.0022),shadow=(.10,.02),mid=(.26,.012)),leg=dict(mesh=L,occ=ol,maxd=.12,fine=(.035,.7),simp=(.6,.0015),shadow=(.08,.05),mid=(.26,.010),extra=dict(wt=wts)),boot=dict(mesh=BT,occ=ob,maxd=.12,simp=(.5,.0015),shadow=(.12,.05),mid=(.3,.006))),extra=dict(hip=[.100,-.012,.016],thigh=.44,shin=.42,ankle=.092))
    v=[];t=[];n=0
    def put(m,R=None,tt=None,mir=False):
        global n
        P,N,U,mm,ti,F=m.arrays(); P=P*[-1 if mir else 1,1,1]; F=F[:,::-1] if mir else F; P=P@np.asarray(R).T if R is not None else P; P=P+np.asarray(tt) if tt is not None else P; v.append(P); t.append(F+n); n+=len(P)
    put(B); put(BU); RL=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
    for mir in (0,1): sx=-1 if mir else 1; put(L,RL,(sx*.10,-.012,.016),mir); put(BT,None,(sx*.105,-.965,.02),mir)
    np.savez('/tmp/wk/standall.npz',P=np.concatenate(v),T=np.concatenate(t))
