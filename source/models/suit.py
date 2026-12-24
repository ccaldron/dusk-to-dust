import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import sys; sys.path.insert(0,ROOT+'/models')
from geo import *
import os
def raw(n): q=np.load(ROOT+f'/models/{n}_raw.npz'); return q
def orient(P,T): n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); return T if np.einsum('ij,ij->',P[T[:,0]],n)>0 else T[:,::-1]
def bag(M,c,s,mat,lumps,seed,R=None,sub=.03,b=.24,tint=1.0):
    r=np.random.default_rng(seed); m=Mesh(); m.box((0,0,0),s,mat,b=min(s)*b,sub=sub,seg=4,tint=tint); v=m.v[0]; ph=r.uniform(0,6,12); d=norm(v/np.asarray(s)); f=np.sin(v[:,0]*34+ph[0])*np.sin(v[:,1]*27+ph[1])+.7*np.sin(v[:,2]*41+v[:,0]*23+ph[2])+.6*np.sin(v[:,1]*61+v[:,2]*37+ph[3])+.5*np.sin(v[:,0]*83+v[:,1]*52+ph[4]); m.v[0]=v+d*(f*lumps*.4)[:,None]; m.sm[0][:]=80; M.merge(m,R=R,t=c); return m
# =============== body ===============
B=Mesh(); q=raw('body'); P,T=q['P'],orient(q['P'],q['T']); keep=~((P[T].min(1)[:,1]>.565)|(P[T].max(1)[:,1]<-.262)); T=T[keep]
N=vnormals(P,T); F=simplify(P,T,.30,.004); F,P2,N2=compact(F,P,N); print('body tris',len(F)); B.add(P2,F,'beta',nor=N2)
def frontz(x,y): # front surface of the chest at (x,y)
    d=np.hypot(P2[:,0]-x,P2[:,1]-y)+(P2[:,2]>0)*9; k=np.argsort(d)[:6]; return P2[k,2].min()
# neck ring
BU=Mesh() # what the wearer never sees: ring, shoulder straps, oxygen pack
BU.lathe([(.118,.540),(.142,.540),(.148,.548),(.148,.556),(.142,.560),(.142,.566),(.147,.570),(.147,.582),(.140,.588),(.126,.588)],'aludull',48,c=(0,0,-.006),smooth=30); BU.lathe([(.1485,.549),(.1505,.551),(.1505,.555),(.1485,.557)],'red',48,c=(0,0,-.006)); 
for a in (-70,70,180): BU.box((.151*math.sin(math.radians(a)),.553,-.006-.151*math.cos(math.radians(a))),(.022,.020,.014),'blue',b=.003,R=rotm(0,-a,0))
# chest control box, facing up at the wearer
zc=frontz(0,.36); RC=np.array([0,.372,zc-.052]); RR=rotm(8,0,0); B.box(RC,(.232,.152,.104),'white',b=.012,R=RR,sub=.05,seg=3); top=lambda x,z:RC+RR@np.array([x,.077,z])
B.box(top(-.055,.0),(.070,.004,.052),'black',b=.0015,R=RR); B.box(top(.055,.0),(.070,.004,.052),'graypaint',b=.0015,R=RR); 
for k in range(4): B.cyl(top(.030+k*.017,-.012),top(.030+k*.017,-.012)+RR@np.array([0,.010,0]),.0052,'steel' if k else 'red',10)
for k in range(5): B.box(top(-.080+k*.0125,.012),(.008,.006,.010),('white','orange','white','orange','white')[k],b=.001,R=RR)
B.box(RC+RR@np.array([0,-.01,-.056]),(.10,.05,.016),'aludull',b=.004,R=RR); B.box(RC+RR@np.array([-.07,.02,-.054]),(.035,.03,.008),'black',b=.002,R=RR); B.box(RC+RR@np.array([.07,.02,-.054]),(.035,.03,.008),'blue',b=.002,R=RR)
for sx in (-1,1): BU.tube([RC+[sx*.105,.06,.03],(sx*.13,.50,-.12),(sx*.13,.555,-.03)],.0065,'web',sub=5,sides=6); B.tube([RC+[sx*.105,-.05,.03],(sx*.19,.24,-.11),(sx*.225,.20,.03)],.0065,'web',sub=5,sides=6)
# gas connectors and hoses
CN=[(-.080,.235,'blue'),(.080,.235,'red'),(-.082,.160,'red'),(.082,.160,'blue')]
def ribbed(pts,r,mat): 
    p=catmull(pts,26); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; B.tube(p,[r*(1+.055*math.sin(l*2*np.pi/.0115)) for l in L],mat,sides=10,smooth=80)
for i,(x,y,m) in enumerate(CN):
    z=frontz(x,y); o=np.array([x,y,z+.008]); R=rotm(-90,0,0)@np.eye(3); tilt=rotm(-90+(8 if y>.2 else 14),0,0)@rotm(0,0,0); n=tilt@np.array([0,1,0]); B.lathe([(0,0),(.029,0),(.031,.004),(.031,.010),(.026,.014),(.026,.022),(.030,.024),(.030,.032),(.020,.036),(0,.036)],m,22,c=o,R=tilt,smooth=30); e=o+n*.036; s=np.sign(x); side=np.array([s*.270,y-.045,-.02]); ribbed([e,e+n*.022+[s*.022,-.004,0],e+[s*.085,-.018,-.020],np.array([s*.245,y-.045,-.085]),side,np.array([s*.262,y+.00,.120]),np.array([s*.225,y+.03,.215])],.0155,'hose')
z=frontz(0,.12); B.lathe([(0,0),(.022,0),(.024,.004),(.024,.010),(.014,.013),(0,.013)],'aludull',20,c=(.0,.085,frontz(0,.085)+.006),R=rotm(-82,0,0))
B.tube([RC+[.11,-.03,.0],(.20,.31,-.12),(.268,.27,-.02),(.262,.30,.14),(.22,.36,.20)],.0085,'black',sub=8,sides=8)
# leg pockets and straps
for sx in (-1,1):
    c=np.array([sx*.150,.112,-.205]); bag(B,c,(.115,.034,.165),'betaflat',.004,31+sx,R=rotm(-10,0,-sx*24),sub=.025,b=.3); B.box(c+rotm(-10,0,-sx*24)@np.array([0,.018,-.055]),(.118,.006,.050),'betaflat',b=.002,R=rotm(-10,0,-sx*24))
# life-support pack
bag(B,(0,.330,.290),(.475,.640,.245),'betaflat',.011,41,sub=.036,b=.22); bag(BU,(0,.725,.300),(.455,.150,.215),'betaflat',.007,42,sub=.036,b=.22)
for y in (.10,.33,.56): B.box((0,y,.292),(.492,.026,.262),'web',b=.010,sub=.06)
for sx in (-1,1): B.box((sx*.17,.36,.417),(.030,.62,.006),'web',b=.002,sub=.08); BU.tube([(sx*.12,.64,.20),(sx*.135,.625,.05),(sx*.150,.56,-.06),(sx*.155,.47,-.118)],.013,'web',sub=7,sides=8)
B.box((.12,.50,.418),(.12,.09,.006),'orange',b=.002); B.box((-.11,.20,.418),(.15,.10,.008),'aludull',b=.002); BU.cyl((.19,.80,.33),(.19,1.02,.33),.0022,'black',6)
# what the wearer sees instead when looking straight down: a dark neck dam inside its ring
CP=Mesh(); CP.lathe([(.186,.494),(.187,.503),(.184,.508),(.178,.507),(.176,.500)],'aludull',56,c=(0,0,-.006),smooth=40,tint=.55); CP.lathe([(.177,.501),(.150,.496),(.10,.485),(0,.478)],'black',40,c=(0,0,-.006),smooth=60)
# boots
def boot():
    from suit_cloth import cone,ell,smin,field
    g=lambda P: np.maximum(smin(smin(cone(P,(0,.060,-.035),(0,.052,-.225),.060,.056),ell(P,(0,.050,-.235),(.066,.052,.078)),.03),cone(P,(0,.075,-.012),(0,.27,.012),.064,.092),.035),.014-P[...,1]); g2=lambda P: np.maximum(g(P),P[...,1]-.262)
    v,f=field(g2,(-.12,-.01,-.34),(.12,.28,.13),.0075); f=orient(v,f[:,::-1]); from glove import smooth
    v=smooth(v,f,3); n=vnormals(v,f); d=np.zeros(len(v)); h=v[:,1]; d+=.0030*np.sin(h*150+2*np.sin(v[:,0]*40)+np.sin(v[:,2]*33)*2)*np.clip((h-.07)/.05,0,1)*np.clip((.245-h)/.02,0,1)+.0014*np.sin(v[:,2]*170+3*np.sin(v[:,0]*52))*np.clip((.11-h)/.03,0,1); v=v+n*d[:,None]; n=vnormals(v,f); F=simplify(v,f,.42,.004); F,v,n=compact(F,v,n); m=Mesh(); m.add(v,F,'glove',nor=n)
    w=lambda z: .058+.012*math.exp(-((z+.225)/.07)**2)-.010*math.exp(-((z+.10)/.06)**2)-(.05*max(0,(-z-.265)/.05)**2)-(.03*max(0,(z-.0)/.04)**2)
    zs=np.linspace(.030,-.305,17)
    for z in zs: a=max(.012,w(z)); m.box((0,.0085,z),(a*2,.019,.0135),'silicone',b=.004,seg=2)
    m.box((0,.016,-.135),(.104,.012,.30),'silicone',b=.005,sub=.05); m.tube([(0,.225,-.082),(.070,.222,-.02),(.066,.220,.065),(-.066,.220,.065),(-.070,.222,-.02)],.0085,'web',sub=5,closed=True,sides=8); m.box((0,.135,-.095),(.05,.05,.01),'web',b=.003,R=rotm(-50,0,0)); return m
BT=boot(); AN=np.array([.118,-.275,-.625]); 
for sx in (-1,1): RB=rotm(26,sx*-7,0); B.merge(BT,R=RB,t=AN*[sx,1,1]-RB@np.array([0,.205,.0]))
# =============== arm ===============
A=Mesh(); q=raw('arm'); P,T=q['P'],orient(q['P'],q['T']); T=T[P[T].min(1)[:,2]>-.565]; N=vnormals(P,T); F=simplify(P,T,.40,.004); F,P2,N2=compact(F,P,N); A.add(P2,F,'beta',nor=N2)
A.lathe([(.050,.535),(.059,.535),(.061,.539),(.061,.546),(.058,.549),(.058,.556),(.061,.559),(.061,.566),(.057,.570),(.047,.570)],'blue',30,R=rotm(-90,0,0),smooth=30)
def patchof(sel,push): f=T[sel(P[T].mean(1))]; f,p,n=compact(f,P,N); return f,p+n*push,n
ST=Mesh(); f,p,n=patchof(lambda c:(c[:,2]<-.175)&(c[:,2]>-.180),.0016); ST.add(p,f,'stripe',nor=n)
PT=Mesh(); ang=lambda c:np.arctan2(c[:,1],c[:,0]); f,p,n=patchof(lambda c:(np.abs(ang(c)-.35)<.60)&(c[:,2]<-.048)&(c[:,2]>-.118),.0018); PT.add(p,f,'beta',nor=n,uv=np.stack([np.clip((np.arctan2(p[:,1],p[:,0])+.10)/.90,0,1),np.clip((p[:,2]+.106)/.046,0,1)],1))
def wts(P,N): t=np.clip((-P[:,2]-(.29-.065))/.13,0,1); t=t*t*(3-2*t); return np.round(np.stack([1-t,t,t*0,t*0],1)*255).astype('u1'),4,'u1'
# =============== glove ===============
G=Mesh(); q=raw('glove'); P,T,Pb,tip=q['P'],q['T'],q['P2'],q['tip']; T=T[P[T].max(1)[:,2]<.030]; N=vnormals(P,T); Nb=vnormals(Pb,T); F=simplify(P,T,.36,.006); F,P2,N2,Q2,M2,tp=compact(F,P,N,Pb,Nb,tip); mt=np.where((tp[F].mean(1)>.5),MI['silicone'],np.where((P2[F].mean(1)[:,1]<-.012)&(P2[F].mean(1)[:,2]<-.02),MI['silicone'],MI['glove'])); G.add(P2,F,mt,nor=N2); from scipy.spatial import cKDTree; kd=cKDTree(P2)
class Morph: 
    def __call__(s,P,N): raise NotImplementedError
CU=Mesh(); a=np.linspace(0,2*np.pi,41)[:-1]; prof=[(.047,-.046),(.053,-.040),(.063,-.026),(.0745,-.008),(.0785,.012),(.0800,.034),(.0825,.058),(.0865,.084),(.0905,.108),(.0885,.111),(.081,.106)]
G2=np.array([[((r*(1+.022*math.sin(t*5+k*1.3)+.015*math.sin(t*9-k*2)))*math.cos(t),(r*.93*(1+.022*math.sin(t*5+k*1.3)))*math.sin(t),z) for t in np.r_[a,a[:1]]] for k,(r,z) in enumerate(prof)]); CU.grid(G2,'betaflat',smooth=80,flip=True); CU.tube([(.0815*math.cos(t),.0760*math.sin(t),.020) for t in a[::2]],.0055,'web',closed=True,sides=6); CU.box((.083,.0,.020),(.012,.024,.020),'steel',b=.002)
# checklist flip-book on the left cuff (built for the right hand, mirrored in game)
CK=Mesh(); CK.box((0,.092,.060),(.108,.007,.098),'black',b=.003,R=None,sub=.05); 
for k in range(9): a_=np.linspace(0,2*np.pi,9)[:-1]; CK.tube([(-.045+k*.01125,.098+.0055*math.cos(t),.013+.0055*math.sin(t)) for t in a_],.0010,'steel',closed=True,sides=5)
CK.tube([(-.058,.089,.045),(-.084,.036,.045),(-.082,-.034,.045),(0,-.087,.045),(.082,-.034,.045),(.084,.036,.045),(.058,.089,.045)],.0045,'web',sub=5,sides=6)
CF=Mesh(); CF.add([(-.050,.0962,.107),(.050,.0962,.107),(.050,.0962,.018),(-.050,.0962,.018)],[(0,1,2,3)],'white',uv=[(0,0),(1,0),(1,1),(0,1)])
# =============== helmet ===============
H=Mesh(); V=Mesh()
def sph(c,r,az,el): return np.array([[ (c[0]+r[0]*math.sin(math.radians(a))*math.cos(math.radians(e)),c[1]+r[1]*math.sin(math.radians(e)),c[2]-r[2]*math.cos(math.radians(a))*math.cos(math.radians(e))) for e in el] for a in az])
hc=(0,.722,-.012); H.shell(sph(hc,(.172,.176,.176),np.linspace(62,298,36),np.linspace(-50,88,20)),.004,'white',smooth=60); H.shell(sph(hc,(.172,.176,.176),np.linspace(-62,62,24),np.linspace(48,88,8)),.004,'white',smooth=60); H.shell(sph(hc,(.172,.176,.176),np.linspace(-62,62,24),np.linspace(-52,-40,4)),.004,'white',smooth=60)
V.grid(sph((0,.722,-.022),(.170,.172,.176),np.linspace(-84,84,40),np.linspace(-44,54,24)),'gold',smooth=80,uv=None)
rim=[tuple(sph((0,.722,-.022),(.1725,.1745,.1785),[a],[e])[0][0]) for a,e in [(-84,-40),(-85,-10),(-85,25),(-80,50),(-45,55),(0,56),(45,55),(80,50),(85,25),(85,-10),(84,-40),(50,-45),(0,-46),(-50,-45)]]; H.tube(rim,.0055,'white',closed=True,sub=5,sides=8)
for sx in (-1,1): H.lathe([(0,0),(.030,0),(.032,.004),(.032,.011),(.022,.014),(0,.014)],'white',22,c=(sx*.172,.735,-.004),R=rotm(0,0,-sx*90)); H.shell(sph((0,.722,-.022),(.1785,.180,.184),np.linspace(sx*62,sx*97,8)[::sx],np.linspace(-30,46,10)),.0025,'white',smooth=60); H.box((sx*.120,.856,-.108),(.040,.030,.046),'white',b=.008,R=rotm(20,-sx*38,sx*-20),seg=3); H.cyl((sx*.128,.858,-.128),(sx*.133,.857,-.137),.0135,'lens',14)
H.shell(sph((0,.722,-.022),(.180,.184,.188),np.linspace(-58,58,20),np.linspace(42,66,5)),.0025,'white',smooth=60); H.lathe([(.126,.0),(.150,.0),(.156,.010),(.150,.024),(.132,.030)],'betaflat',44,c=(0,.566,-.006),smooth=60)
if __name__=='__main__':
    # shading: seat and torso occlude each other
    occB=occluders([(B,None,None),(BU,None,None),(H,None,None)]); occA=occluders([(A,None,None)]); occG=occluders([(G,None,None),(CU,None,None)]); occH=occluders([(H,None,None),(V,None,None),(B,None,None),(BU,None,None)])
    def morph(P,N): d,i=kd.query(P); return Q2[i],M2[i]
    def p2(P,N): return None
    MORP=dict(mesh=G,occ=occG,maxd=.10,fine=(.012,.5))
    # morph target quantised in the same box as the base pose
    def pk(P,N):
        X,_=morph(P,N); mn=P.min(0); sc=np.maximum(P.max(0)-mn,1e-6); return X,mn,sc
    import geo
    _p,_n,_u,_m,_t,_f=G.arrays(); X,MN_=morph(_p,_n); lo=np.minimum(_p.min(0),X.min(0)); hi=np.maximum(_p.max(0),X.max(0))
    # widen the base box so both poses fit, by adding two degenerate corner points
    G.add([lo,hi,(lo+hi)/2],np.array([[0,1,2]]),'glove',nor=np.tile([0,1.,0],(3,1)))
    def q2(P,N): X,_=morph(P,N); c=np.linalg.norm(X-P,axis=1)>.4; mn=P.min(0); sc=P.max(0)-mn; return np.round(np.clip((X-mn)/sc,0,1)*65535).astype('<u2'),3,'u2'
    def n2(P,N): _,M_=morph(P,N); nn=M_/np.abs(M_).sum(1,keepdims=True); ox=np.where(nn[:,2]>=0,nn[:,0],(1-np.abs(nn[:,1]))*np.where(nn[:,0]>=0,1,-1)); oy=np.where(nn[:,2]>=0,nn[:,1],(1-np.abs(nn[:,0]))*np.where(nn[:,1]>=0,1,-1)); return np.round(np.stack([ox,oy],1)*32767).astype('<i2'),2,'i2'
    pack(ROOT+'/public/data/suit.bin',dict(body=dict(mesh=B,occ=occB,maxd=.6,fine=(.045,.65),simp=(.42,.0022),shadow=(.10,.02),mid=(.26,.012)),collar=dict(mesh=BU,occ=occB,maxd=.6,simp=(.6,.002),shadow=(.25,.02),mid=(.45,.006)),cap=dict(mesh=CP),helmet=dict(mesh=H,occ=occH,maxd=.3,simp=(.6,.0012),shadow=(.15,.05),mid=(.75,.0015)),visor=dict(mesh=V,mid=(.4,.0015)),arm=dict(mesh=A,occ=occA,maxd=.10,fine=(.030,.7),shadow=(.10,.05),mid=(.28,.009),extra=dict(wt=wts)),armstripe=dict(mesh=ST,extra=dict(wt=wts)),armpatch=dict(mesh=PT,extra=dict(wt=wts)),glove=dict(mesh=G,occ=occG,maxd=.08,fine=(.010,.55),shadow=(.14,.05),mid=(.32,.005),extra=dict(pos2=q2,oct2=n2)),cuff=dict(mesh=CU,occ=occG,maxd=.08,mid=(.5,.003)),check=dict(mesh=CK,mid=(.4,.002)),checkface=dict(mesh=CF)),extra=dict(shoulder=[.235,.455,.015],upper=.29,fore=.26,hc=[0,.722,-.022]))
