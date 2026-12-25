import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
"""On the water: a rubber raft, the ship that came home scorched, a helicopter, and an aircraft carrier done up for Christmas.
raft: same frame as the rover. pod: Y up from its base. heli: nose to -Z. flat: bow to +X, waterline at 0."""
import sys; sys.path.insert(0,ROOT+'/models')
import geo; from geo import *
rng=np.random.default_rng(21)
def newmat(n,*v): M[n]=v; NAMES.append(n); MI[n]=len(NAMES)-1
newmat('raftor',(.78,.20,.012),.52,0,'cloth',2.4); newmat('raftdk',(.055,.056,.06),.75,0,'weave',10); newmat('raftye',(.80,.50,.03),.55,0,'cloth',3); newmat('rope',(.62,.58,.46),.95,0,'web',22); newmat('burnt',(1,1,1),.80,.12,'grain',3); newmat('glassd',(.010,.012,.015),.05,0,'none',1); newmat('navy',(.36,.38,.40),.52,.1,'grain',1.5); newmat('navyw',(.72,.73,.72),.42,.1,'grain',1.5); newmat('dayglo',(.85,.12,.015),.5,0,'grain',2); newmat('hull',(.115,.125,.135),.72,0,'none',1); newmat('deck',(.045,.047,.05),.9,0,'none',1); newmat('jet',(.30,.31,.32),.6,0,'none',1); newmat('tree',(.010,.035,.014),.95,0,'none',1); newmat('hole',(.004,.004,.004),1,0,'none',1); newmat('bag',(.70,.66,.58),.6,0,'cloth',2.2); newmat('steelb',(.30,.27,.24),.45,.8,'brushed',3); newmat('warm',(1,.62,.25),1,0,'none',1)
RF=Mesh(); PD=Mesh(); HL=Mesh(); RT=Mesh(); FL=Mesh()
# ------------------------------------------------------------------ raft
CZ=-.33; YW=.60
def oval(a,b,t,p=2.7): c,s=math.cos(t),math.sin(t); return np.array([a*abs(c)**(2/p)*np.sign(c),0,CZ+b*abs(s)**(2/p)*np.sign(s)])
N=72; path=np.array([oval(1.24,1.02,t)+[0,.705,0] for t in np.linspace(0,2*math.pi,N,endpoint=False)])
def tubeseg(P,r,mat,sides=18,closed=True,pucker=.012):
    m=Mesh(); m.tube(P,[r*(1-pucker*(1 if k%9==0 else 0)) for k in range(len(P))],mat,sides=sides,closed=closed,smooth=80); RF.merge(m)
tubeseg(path,.195,'raftor',20)
for k in range(0,N,9): # bulkhead seams, doubled patches
    p=path[k]; d=norm(path[(k+1)%N]-path[k-1]); x=norm(np.cross(d,[0,1,0])); R=np.stack([x,d,np.cross(x,d)],1); RF.lathe([(.1945,-.022),(.1985,-.020),(.1985,.020),(.1945,.022)],'raftdk' if k%18 else 'raftye',26,c=p,R=R)
rope=[]; 
for k in range(0,N,3):
    p=path[k]; c=np.array([0,.705,CZ]); o=norm((p-c)*[1,0,1.4]); a=p+o*.200+np.array([0,.045,0]); rope.append((a,o))
    if k%6==0: RF.box(p+o*.196+[0,.045,0],(.030,.060,.075) if abs(o[0])>.7 else (.075,.060,.030),'raftdk',b=.006,seg=1)
RP=[]
for k in range(0,len(rope),2): a,o=rope[k]; b,o2=rope[(k+2)%len(rope)]; m,o3=rope[(k+1)%len(rope)]; RP+=[a+o*.012,m+o3*.040+[0,-.075,0]]
RF.tube(RP,.0065,'rope',sub=5,sides=6,closed=True)
G=[]; 
for i in range(15):
    r=i/14; row=[]
    for j in range(49): t=j/48*2*math.pi; q=oval(1.10*r,.88*r,t); row.append([q[0],.655+.010*math.sin(q[0]*16)*math.sin(q[2]*16)*(1-r**6)+.05*r**14,q[2]])
    G.append(row)
RF.grid(np.array(G),'raftdk',smooth=70,flip=True)
for z,w in ((.17,1.04),(-.98,.90)): RF.tube([[-w,.720,z],[-w*.5,.728,z],[0,.730,z],[w*.5,.728,z],[w,.720,z]],.090,'raftor',sub=5,sides=16)
RF.cyl((-.98,.760,-.60),(-.78,.760,-.86),.038,'aludull',14); RF.lathe([(0,0),(.03,0),(.034,.01),(.034,.022),(.018,.03),(0,.03)],'black',14,c=path[52]+[0,.193,0]); RF.box((.86,.70,-.66),(.24,.085,.17),'raftye',b=.02,seg=2,sub=.06,R=rotm(0,28,4)); RF.tube([(.76,.75,-.62),(.86,.765,-.66),(.96,.75,-.70)],.006,'web',sub=4)
for x in (-.55,.0,.55): RF.box((x,.898,.685),(.16,.004,.10),'raftye',b=.0015,seg=1)
# ------------------------------------------------------------------ the ship that went to the Moon, afterwards
R0=1.955; TA=math.atan2(1.42,2.19); SL=math.hypot(1.42,2.19)
def cone(a,b,h=0.): t=b/SL; r=1.92-1.42*t; y=.36+2.19*t; n=(math.cos(TA),math.sin(TA)); return np.array([(r+h*n[0])*math.cos(a),y+h*n[1],(r+h*n[0])*math.sin(a)])
def con(c,b,x,h=0.): r=1.92-1.42*(b/SL); return cone(c+x/r,b,h)
ph=rng.uniform(0,6.28,40); fq=np.round(rng.uniform(3,60,40)); am=1/np.sqrt(fq); fb=rng.uniform(.2,1.9,40)
def scorch(a,b): # 0 clean to 1 black: streaks run up from the heat shield
    s=sum(am[k]*math.sin(fq[k]*a+ph[k]+math.sin(b*fb[k]+ph[-k])*.8) for k in range(40))/2.6; return float(np.clip(.60-.24*b+.62*s+.12*math.sin(b*7+3*math.sin(a*5)),0,1))
def paint(P): 
    C=[]
    for p in P: a=math.atan2(p[2],p[0]); b=(p[1]-.36)/2.19*SL; k=scorch(a,max(0,b)); base=np.array([.50,.36,.22])*(1-.30*math.sin(a*36)**8); C.append(base*(1-k)**1.5+np.array([.030,.026,.023])*(1-(1-k)**1.5))
    return np.array(C)
PV=[];PF=[];na,nb=120,26
for j in range(nb+1):
    for i in range(na): PV.append(cone(2*math.pi*i/na,SL*j/nb))
for j in range(nb):
    for i in range(na): i2=(i+1)%na; PF.append((j*na+i,(j+1)*na+i,(j+1)*na+i2,j*na+i2))
HA=math.radians(0); HB=1.02
def inh(p,m=0): a=math.atan2(p[2],p[0]); b=(p[1]-.36)/2.19*SL; return abs(a)*(1.92-1.42*b/SL)<.40-m and abs(b-HB)<.37-m
PF=[f for f in PF if not inh(np.mean([PV[k] for k in f],0),.02)]; PD.add(PV,PF,'burnt',smooth=60); skinN=len(PV)
prof=[(0,.0-.30),(.7,-.262),(1.2,-.17),(1.62,-.02),(1.86,.10),(1.945,.20),(1.957,.28),(1.92,.36)]; PD.lathe(prof,'char',90,smooth=60); 
def rr(w0,w1,h,r,n=5):
    C=[(-w0+r,-h+r),(w0-r,-h+r),(w1-r,h-r),(-w1+r,h-r)]; S=[math.pi,1.5*math.pi,0,.5*math.pi]; return [(cx+r*math.cos(s+k/n*math.pi/2),cy+r*math.sin(s+k/n*math.pi/2)) for (cx,cy),s in zip(C,S) for k in range(n+1)]
def grow(o,g): P=np.array(o); c=P.mean(0); d=P-c; l=np.linalg.norm(d,axis=1,keepdims=True); return [tuple(c+q*(1+g/m[0])) for q,m in zip(d,l)]
def loft(c,b0,L,mat,m=PD): m.grid(np.array([[con(c,b0+y,x,h) for x,y in o+[o[0]]] for o,h in L]),mat,smooth=45,flip=True)
for c,b,o in ((math.radians(34),1.6,rr(.155,.105,.165,.05)),(math.radians(-34),1.6,rr(.155,.105,.165,.05)),(math.radians(69),1.02,rr(.165,.155,.165,.05)),(math.radians(-69),1.02,rr(.165,.155,.165,.05))):
    loft(c,b,[(grow(o,.05),.001),(grow(o,.045),.014),(o,.014),(grow(o,-.02),-.01)],'steelb'); g=grow(o,.0); PD.add([con(c,b,0,.004)]+[con(c,b+y,x,.004) for x,y in g],[(0,k+1,(k+1)%len(g)+1) for k in range(len(g))],'glassd')
H=rr(.40,.355,.36,.09); loft(0,HB,[(grow(H,.055),.001),(grow(H,.05),.018),(H,.018),(grow(H,-.01),-.03)],'steelb'); loft(0,HB,[(grow(H,-.010),-.028),(grow(H,-.012),-.15),(grow(H,.10),-.30),(grow(H,.02),-.75)],'hole'); PD.add([con(0,HB,0,-.75)]+[con(0,HB+y,x,-.75) for x,y in grow(H,.05)],[(0,k+1,(k+1)%len(H)+1) for k in range(len(H))],'hole')
# the hatch, thrown wide open to one side
o=rr(.39,.345,.35,.09); hx=con(0,HB,-.47,.03); nrm=np.array([math.cos(TA),math.sin(TA),0]); upv=np.array([-math.sin(TA),math.cos(TA),0]); side=np.array([0,0,-1.]); ang=math.radians(128); u=side*math.cos(math.pi-ang)*1.0+nrm*math.sin(math.pi-ang); u=norm(np.array([math.cos(TA)*math.sin(ang),math.sin(TA)*math.sin(ang),0])+np.array([0,0,1.])*math.cos(ang)*1.0); w=norm(np.cross(u,upv))
hp=lambda x,y,h: con(0,HB,.42,.02)*[1,1,-1]*0+cone(-.47/(1.92-1.42*HB/SL),HB,.03)+(-u*0+(-1)*np.array([0,0,1.])*0)+norm(np.array([math.cos(TA)*.62,math.sin(TA)*.62,-.78]))*(x+.41)+upv*y+norm(np.cross(norm(np.array([math.cos(TA)*.62,math.sin(TA)*.62,-.78])),upv))*h
for h0,h1,mt in ((-.05,.05,'steelb'),): PD.grid(np.array([[hp(x,y,h) for x,y in o+[o[0]]] for h in (h0,h1)]),mt,smooth=30); [PD.add([hp(0,0,h)]+[hp(x,y,h) for x,y in o],[(0,k+1,(k+1)%len(o)+1) for k in range(len(o))],m2) for h,m2 in ((h0,'burnt'),(h1,'cream' if 'cream' in MI else 'bag'))]
PD.lathe([(.50,2.55),(.47,2.62),(.40,2.66),(.40,2.80),(.30,2.86),(0,2.86)],'steelb',40); 
for k in range(3): # uprighting bags
    a=k*2.0944+.5; c=np.array([math.cos(a)*.60,3.12,math.sin(a)*.60]); m=Mesh(); m.lathe([(.56*math.sin(t),-.54*math.cos(t)) for t in np.linspace(0,math.pi,18)],'bag',34,smooth=80); v=m.v[0]; an=np.arctan2(v[:,2],v[:,0]); v*=(1-.028*np.abs(np.sin(an*4))**6)[:,None]; PD.merge(m,R=rotm(18*math.sin(a),0,18*math.cos(a)),t=c); PD.tube([c*[.4,1,.4]+[0,-.3,0],[math.cos(a)*.25,2.75,math.sin(a)*.25]],.02,'web')
# flotation collar the swimmers strapped on
cl=np.array([[2.13*math.cos(t),.62,2.13*math.sin(t)] for t in np.linspace(0,2*math.pi,73)[:-1]]); m=Mesh(); m.tube(cl,[.30*(1-.05*(k%6==0)) for k in range(72)],'raftor',sides=16,closed=True,smooth=80); PD.merge(m)
for k in range(12): t=k*math.pi/6; d=np.array([math.cos(t),0,math.sin(t)]); PD.tube([d*2.40+[0,.62,0],d*2.16+[0,.935,0],d*1.80+[0,.86,0],d*1.62+[0,1.05,0]],.022,'raftdk',sub=4,sides=6)
for k in range(6): t=k*math.pi/3+.26; PD.box((2.13*math.cos(t),.925,2.13*math.sin(t)),(.30,.02,.18),'raftye',b=.006,R=rotm(0,90-math.degrees(t),0),seg=1)
# ------------------------------------------------------------------ helicopter
ST=[(-7.05,.10,1.05,1.30),(-6.85,.52,.62,1.62),(-6.4,.86,.30,1.95),(-5.7,1.02,.08,2.42),(-4.9,1.08,-.05,2.72),(-3.4,1.09,-.12,2.82),(-1.0,1.09,-.12,2.82),(1.6,1.09,-.10,2.82),(2.6,1.02,.05,2.80),(3.6,.84,.42,2.76),(4.8,.62,.92,2.68),(6.4,.44,1.38,2.58),(8.2,.31,1.72,2.50),(9.2,.20,1.95,2.62)]; G=[];K=26
for z,w_,y0,y1 in ST:
    row=[]
    for k in range(K+1): t=2*math.pi*k/K; c,s=math.cos(t),math.sin(t); p=3.2; x=w_*abs(s)**(2/p)*np.sign(s); y=(y0+y1)/2-(y1-y0)/2*abs(c)**(2/p)*np.sign(c); x*=1-.42*max(0,(y0+.55-y)/.6) if y<y0+.55 else 1; row.append([x,y,z])
    G.append(row)
G=np.array(G); GG=np.array([[np.interp(q,np.arange(len(ST)),G[:,k,d]) for d in range(3)] for q in np.linspace(0,len(ST)-1,53) for k in range(K+1)]).reshape(53,K+1,3); V=GG.reshape(-1,3); F=[];ms=[]
for i in range(52):
    for j in range(K):
        q=(i*(K+1)+j,i*(K+1)+j+1,(i+1)*(K+1)+j+1,(i+1)*(K+1)+j); c=V[list(q)].mean(0); s=abs(c[0]); mt='navyw' if c[1]>1.15 else 'navy'
        if -6.55<c[2]<-5.05 and 1.52<c[1]<2.42 and not(-5.75<c[2]<-5.65): mt='glassd'
        if c[0]>0 and -2.9<c[2]<-1.45 and .45<c[1]<2.25: mt='hole'
        if s>.9 and 1.45<c[1]<2.0 and (-.4<c[2]<.2 or .9<c[2]<1.5 or -3.9<c[2]<-3.4): mt='glassd'
        if 4.9<c[2]<6.3 or c[2]<-6.75: mt='dayglo'
        F+= [(q[0],q[1],q[2]),(q[0],q[2],q[3])]; ms+=[MI[mt]]*2
HL.add(V,np.array(F),np.array(ms),smooth=50)
HL.box((0,3.12,-1.75),(1.45,.72,3.5),'navyw',b=.26,seg=3,sub=.5); HL.lathe([(0,0),(.36,0),(.36,.55),(.30,.6),(0,.6)],'hole',18,c=(-.40,3.12,-3.65),R=rotm(-90,0,0)); HL.lathe([(0,0),(.36,0),(.36,.55),(.30,.6),(0,.6)],'hole',18,c=(.40,3.12,-3.65),R=rotm(-90,0,0)); HL.lathe([(.55,3.45),(.40,3.75),(.20,3.85),(.18,4.25),(0,4.25)],'navy',18,c=(0,0,-1.2))
fin=np.array([[(.10*(1-u),2.45+2.35*u,9.3+.75*u+q*(1.25-.55*u)) for q in (-.5,.5)] for u in np.linspace(0,1,5)]); HL.shell(fin,.18,'navyw',smooth=30); HL.shell(fin*[-1,1,1]+[-.02,0,0],-.18,'navyw',smooth=30); HL.box((.95,4.35,10.0),(1.7,.10,.75),'navyw',b=.04)
for s in (-1,1): HL.box((s*1.45,.55,-1.0),(.75,.16,.65),'navy',b=.05); HL.lathe([(0,-1.25),(.28,-1.0),(.40,-.4),(.40,.5),(.24,1.05),(0,1.2)],'navyw',18,c=(s*1.95,.28,-.9),R=rotm(90,0,0),smooth=60); HL.lathe([(0,-.13),(.30,-.13),(.36,-.06),(.36,.06),(.30,.13),(0,.13)],'rubber',18,c=(s*1.95,-.18,-.7),R=rotm(0,0,90))
HL.box((1.32,2.55,-2.2),(.55,.16,.22),'navy',b=.04); HL.lathe([(0,0),(.14,0),(.14,.3),(0,.3)],'dayglo',12,c=(1.62,2.38,-2.2)); HL.tube([(1.62,2.4,-2.2),(1.62,-5.5,-2.2)],.012,'black',sides=5); RT_=RT
HL.cyl((0,4.35,10.05),(-.46,4.35,10.05),.10,'steelb',10); [HL.box(np.array([-.44,4.35,10.05])+rotm(k*72+17,0,0)@np.array([0,.82,0]),(.03,1.45,.17),'black',b=0.,R=rotm(k*72+17,0,0)) for k in range(5)]
for x in (1.12,): HL.box((x+.02,.95,-1.75),(.36,.42,.36),'dayglo',b=.10,seg=2); HL.lathe([(0,-.13),(.09,-.09),(.125,0),(.09,.09),(0,.13)],'raftye',12,c=(x+.06,1.33,-1.75),smooth=70); HL.box((x+.10,.62,-1.75),(.24,.34,.30),'black',b=.07,seg=2)
for k in range(5):
    a=k*2*math.pi/5; R=rotm(0,math.degrees(a),0); m=Mesh(); m.box((0,0,-5.0),(.44,.045,8.3),'black',b=.015,sub=2.0,seg=1); m.box((0,0,-.55),(.14,.12,.9),'steelb',b=.03,seg=1); v=m.v[0]; v[:,1]+=.020*np.maximum(0,-v[:,2]-1)**1.35*.35; RT.merge(m,R=R)
RT.lathe([(0,-.18),(.30,-.16),(.34,0),(.20,.14),(0,.16)],'steelb',18)
# ------------------------------------------------------------------ aircraft carrier
L=[]; warm=(1.,.60,.24)
def lt(p,c,s=1.0): L.append([float(p[0]),float(p[1]),float(p[2]),float(c[0]),float(c[1]),float(c[2]),float(s)])
xs=np.linspace(-164,164,42); hb=lambda x:19.5*np.clip(1-np.clip((x-40)/124,0,1)**2.1,0.02,1)*(1-.25*np.clip((-x-120)/44,0,1)); H_=[]
for x in xs: b=hb(x); fl=np.clip((x-60)/104,0,1); H_.append([[x-3*fl,-4,-b*.86],[x,1.5,-b*(1-.1*fl)],[x+2*fl,9,-b*(1+.15*fl)-1.0*fl],[x+5*fl,17.6,-b*(1+.30*fl)-4*fl],[x+5*fl,17.6,b*(1+.30*fl)+4*fl],[x+2*fl,9,b*(1+.15*fl)+1.0*fl],[x,1.5,b*(1-.1*fl)],[x-3*fl,-4,b*.86]])
FL.grid(np.array(H_),'hull',smooth=35); FL.add(np.array(H_[0]),[tuple(range(8))],'hull')
out=[(168,-9),(168,9),(120,17),(60,20),(20,25),(-20,33),(-90,33),(-112,26),(-164,22),(-164,-20),(-120,-24),(-60,-40),(20,-41),(52,-33),(110,-15)]; n=len(out); FL.add([(x,19.6,z) for x,z in out],[tuple(range(n))[::-1]],'deck'); FL.add([(x,17.4,z*.93) for x,z in out],[tuple(range(n))],'hull'); FL.add([(x,19.6,z) for x,z in out]+[(x,17.4,z*.93) for x,z in out],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'hull',smooth=20)
for x0 in (62,-8,-118): FL.box((x0,12.2,20.6),(26,8.6,1.2),'hole',b=.0); 
for x0 in (62,-8,-118): # hangar bays lit from inside
    FL.box((x0,12.0,21.25),(24,7.6,.1),'warm',b=0.)
for x,y,z,a,b,c in ((-46,25,25,46,11,10),(-44,33,25,38,6,9),(-42,38.5,25,30,5,8.4),(-40,43,25,20,4,7.4),(-52,47,25,8,9,6)): FL.box((x,y,z),(a,b,c),'hull',b=.3,seg=1)
FL.box((-40,43.4,25),(20.3,1.5,7.7),'glassd',b=0.); FL.box((-42,38.9,25),(30.3,1.2,8.7),'glassd',b=0.); FL.cyl((-46,45,25),(-46,64,25),.9,'hull',8); FL.cyl((-58,40,25),(-58,56,25),.6,'hull',8)
for y,w_ in ((52,11),(56,8),(60,5)): FL.box((-46,y,25),(1,.5,w_),'hull',b=0.)
FL.box((-46,50,25),(7,4,.6),'hull',b=0.,R=rotm(0,40,0)); FL.box((-58,54,25),(6,2.4,.5),'hull',b=0.,R=rotm(0,-30,0))
for k in range(30): # parked jets
    x=rng.uniform(70,150) if k<11 else rng.uniform(-155,-75) if k<22 else rng.uniform(-12,40); z=rng.uniform(4,13) if k<11 else rng.uniform(8,20) if k<22 else rng.uniform(14,22); R=rotm(0,rng.uniform(-30,30)+(0 if k%2 else 180),0); c=np.array([x,21.2,z]); FL.box(c,(15,1.7,1.7),'jet',b=.4,R=R,seg=1); FL.box(c+[0,.2,0],(5,.3,8.5),'jet',b=0.,R=R); [FL.box(c+R@np.array([-6,1.7,s*1.3]),(2.6,2.8,.25),'jet',b=0.,R=R@rotm(s*12,0,-18)) for s in (-1,1)]
# the tree they put on it
TX,TZ,TH=16.,6.,21.; 
for j in range(7): y=20.4+j*2.55; r=5.6*(1-j/7.6); FL.lathe([(r,0),(r*.55,1.6),(r*.42,3.0)],'tree',13,c=(TX,y,TZ),smooth=20)
CC=[(1,.05,.03),(.05,.9,.12),(.08,.22,1),(1,.62,.06),(1,.75,.45)]
for k in range(190): t=k/190; y=20.8+17.6*t; r=5.7*(1-t*.96)+.25; a=t*2*math.pi*9.5; lt((TX+r*math.cos(a),y,TZ+r*math.sin(a)),CC[k%5],1.0)
lt((TX,39.6,TZ),(1,.86,.50),7.0)
def string(a,b,sag,n,cols,s=1.0): a=np.array(a,float);b=np.array(b,float); [lt(a+(b-a)*(k/n)-np.array([0,sag*4*(k/n)*(1-k/n),0]),cols[k%len(cols)],s) for k in range(n+1)]
string((166,20.6,0),(-46,64,25),7,78,CC); string((-46,64,25),(-163,20.6,8),6,46,CC); string((-46,60,25),(TX,40,TZ),4,26,[CC[4]]); lt((-46,65.5,25),(1,.9,.62),9.0)
for i in range(1,8): a,b=out[i],out[i+1]; string((a[0],20.0,a[1]),(b[0],20.0,b[1]),0,max(2,int(math.dist(a,b)/4.2)),[CC[4]],.8)
for y in (30,36,41): string((-26 if y<35 else -30,y,30.4),(-62 if y<35 else -56,y,30.4),0,11,[CC[4],CC[0],CC[4],CC[1]],.8)
for x0 in (62,-8,-118): [lt((x0+dx,15.4,21.8),(1,.62,.28),1.6) for dx in np.linspace(-10,10,6)]
for k in range(34): lt((rng.uniform(-140,120),rng.uniform(6,16),20.2),(1,.66,.34),.7)
print('lights',len(L))
def occ(m): return occluders([(m,None,None)])
def tintpod(path): pass
if '--stats' in sys.argv: print({k:sum(len(f) for f in m.f) for k,m in dict(raft=RF,pod=PD,heli=HL,rotor=RT,flat=FL).items()}); sys.exit()
CP=paint(np.array(PV)); 
def podcol(P,N): # scorch colours on the cone, written over the plain ones
    a=np.arctan2(P[:,2],P[:,0]); r=np.hypot(P[:,0],P[:,2]); b=(P[:,1]-.36)/2.19*SL; on=(np.abs(r-(1.92-1.42*b/SL))<.004)&(b>-.01)&(b<SL+.01); c=np.zeros((len(P),4),'u1'); C=paint(P[on]); c[on,:3]=np.round(np.clip(C,0,1)**.5*255); c[on,3]=255; return c,4,'u1'
pack(ROOT+'/public/data/sea.bin',dict(raft=dict(mesh=RF,occ=occ(RF),maxd=.5,rays=64,simp=(.8,.002),shadow=(.3,.01)),pod=dict(mesh=PD,occ=occ(PD),maxd=1.2,rays=64,simp=(.85,.002),shadow=(.22,.02),extra=dict(wt=podcol)),heli=dict(mesh=HL,occ=occ(HL),maxd=1.6,rays=48,simp=(.8,.003)),rotor=dict(mesh=RT),flat=dict(mesh=FL,occ=occ(FL),maxd=14,rays=48,simp=(.9,.01))),extra=dict(lights=[[round(v,2) for v in l] for l in L],yw=YW))
