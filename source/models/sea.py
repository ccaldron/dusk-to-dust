import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
"""On the water: a rubber raft, the ship that came home scorched, a helicopter, and an aircraft carrier done up for Christmas.
raft: same frame as the rover. pod: Y up from its base. heli: nose to -Z. flat: bow to +X, waterline at 0."""
import sys; sys.path.insert(0,ROOT+'/models')
import geo; from geo import *
rng=np.random.default_rng(21)
def newmat(n,*v): M[n]=v; NAMES.append(n); MI[n]=len(NAMES)-1
newmat('raftor',(.78,.20,.012),.52,0,'cloth',2.4); newmat('raftdk',(.055,.056,.06),.75,0,'weave',10); newmat('raftye',(.80,.50,.03),.55,0,'cloth',3); newmat('rope',(.62,.58,.46),.95,0,'web',22); newmat('burnt',(1,1,1),.80,.12,'grain',3); newmat('glassd',(.010,.012,.015),.05,0,'none',1); newmat('navy',(.36,.38,.40),.52,.1,'grain',1.5); newmat('navyw',(.72,.73,.72),.42,.1,'grain',1.5); newmat('dayglo',(.85,.12,.015),.5,0,'grain',2); newmat('hull',(.115,.125,.135),.72,0,'none',1); newmat('deck',(.045,.047,.05),.9,0,'none',1); newmat('jet',(.30,.31,.32),.6,0,'none',1); newmat('tree',(.010,.035,.014),.95,0,'none',1); newmat('hole',(.004,.004,.004),1,0,'none',1); newmat('bag',(.70,.66,.58),.6,0,'cloth',2.2); newmat('steelb',(.30,.27,.24),.45,.8,'brushed',3); newmat('warm',(1,.62,.25),1,0,'none',1); newmat('santa',(.44,.022,.018),.85,0,'cloth',4); newmat('beard',(.86,.85,.82),.95,0,'cloth',9); newmat('elf',(.03,.30,.07),.4,0,'none',1); newmat('skin',(.60,.33,.24),.6,0,'none',1)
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
        if mt!='hole': F+= [(q[0],q[1],q[2]),(q[0],q[2],q[3])]; ms+=[MI[mt]]*2 # the doorway is a doorway
HL.add(V,np.array(F),np.array(ms),smooth=50)
HL.box((0,3.12,-1.75),(1.45,.72,3.5),'navyw',b=.26,seg=3,sub=.5); HL.lathe([(0,0),(.36,0),(.36,.55),(.30,.6),(0,.6)],'hole',18,c=(-.40,3.12,-3.65),R=rotm(-90,0,0)); HL.lathe([(0,0),(.36,0),(.36,.55),(.30,.6),(0,.6)],'hole',18,c=(.40,3.12,-3.65),R=rotm(-90,0,0)); HL.lathe([(.55,3.45),(.40,3.75),(.20,3.85),(.18,4.25),(0,4.25)],'navy',18,c=(0,0,-1.2))
fin=np.array([[(.10*(1-u),2.45+2.35*u,9.3+.75*u+q*(1.25-.55*u)) for q in (-.5,.5)] for u in np.linspace(0,1,5)]); HL.shell(fin,.18,'navyw',smooth=30); HL.shell(fin*[-1,1,1]+[-.02,0,0],-.18,'navyw',smooth=30); HL.box((.95,4.35,10.0),(1.7,.10,.75),'navyw',b=.04)
for s in (-1,1): HL.box((s*1.45,.55,-1.0),(.75,.16,.65),'navy',b=.05); HL.lathe([(0,-1.25),(.28,-1.0),(.40,-.4),(.40,.5),(.24,1.05),(0,1.2)],'navyw',18,c=(s*1.95,.28,-.9),R=rotm(90,0,0),smooth=60); HL.lathe([(0,-.13),(.30,-.13),(.36,-.06),(.36,.06),(.30,.13),(0,.13)],'rubber',18,c=(s*1.95,-.18,-.7),R=rotm(0,0,90))
HL.box((1.50,2.62,-2.2),(.98,.14,.20),'navy',b=.04); HL.tube([(1.0,2.95,-2.05),(1.5,2.80,-2.12),(1.92,2.68,-2.18)],.030,'steelb',sides=8); HL.lathe([(0,-.16),(.13,-.16),(.15,-.12),(.15,.12),(.13,.16),(0,.16)],'dayglo',20,c=(1.93,2.62,-2.2),R=rotm(90,0,0)); HL.lathe([(.05,-.06),(.10,-.05),(.10,.05),(.05,.06)],'steelb',18,c=(1.95,2.47,-2.2),R=rotm(90,0,0)); RT_=RT
HL.cyl((0,4.35,10.05),(-.46,4.35,10.05),.10,'steelb',10); [HL.box(np.array([-.44,4.35,10.05])+rotm(k*72+17,0,0)@np.array([0,.82,0]),(.03,1.45,.17),'black',b=0.,R=rotm(k*72+17,0,0)) for k in range(5)]
# inside, past the door: somebody has been decorating
DZ0,DZ1,DY0,DY1=-2.8,-1.6,.58,2.12
fr=[(1.075,DY0-.02,DZ0-.03),(1.112,DY0+.36,DZ0-.03),(1.112,DY1-.36,DZ0-.03),(1.075,DY1+.03,DZ0-.03),(1.075,DY1+.03,DZ1+.03),(1.112,DY1-.36,DZ1+.03),(1.112,DY0+.36,DZ1+.03),(1.075,DY0-.02,DZ1+.03)]; HL.tube(fr,.036,'navyw',closed=True,sides=10,smooth=50); HL.tube([(x-.028,y,z) for x,y,z in fr],.020,'rubber',closed=True,sides=8)
HL.box((.03,DY0-.035,-1.0),(2.02,.05,4.6),'steelb',b=.004,sub=.25); [HL.box((.03,DY0-.006,z),(1.96,.012,.05),'navy',b=.003) for z in np.arange(-3.1,1.2,.40)]; HL.box((1.055,DY0-.012,-2.2),(.10,.030,1.16),'raftye',b=.006,sub=.2)
HL.box((0,2.33,-1.0),(1.9,.04,4.6),'navyw',b=.004,sub=.3)
for z in np.arange(-3.2,1.25,.62): HL.tube([(-.99,DY0,z),(-1.02,1.1,z),(-1.0,1.8,z),(-.80,2.24,z),(-.3,2.31,z),(.3,2.31,z),(.80,2.24,z)],.026,'navyw',sub=4,sides=8)
for z in np.arange(-2.89,1.2,.62):
    for y,h in ((1.00,.52),(1.56,.52)): HL.box((-1.0,y,z),(.05,h,.55),'bag',b=.022,sub=.09,seg=3); [HL.lathe([(0,.0),(.014,.0),(.010,.008),(0,.010)],'steelb',8,c=(-.974,y+dy,z+dz),R=rotm(0,0,-90)) for dy in(-.17,.17) for dz in(-.18,.18)]
for z in (-3.33,1.32): HL.box((0,1.45,z),(2.0,1.8,.05),'navyw',b=.004,sub=.3)
HL.tube([(-.52,.95,-2.6),(-.52,.95,1.1)],.018,'steelb',sides=8); HL.tube([(-.92,.95,-2.6),(-.92,.95,1.1)],.018,'steelb',sides=8); HL.box((-.72,.955,-.75),(.40,.018,3.66),'raftor',b=.006,sub=.10); [HL.tube([(-.52,.95,z),(-.52,.60,z)],.014,'steelb',sides=7) for z in (-2.5,-1.3,0,1.0)]; [HL.box((-.93,1.32,z),(.012,.62,.045),'raftor',b=.003,sub=.1) for z in np.arange(-2.4,1.0,.24)]
# a wreath, a string of bulbs, and a very large red sack
w=[(-.955,1.62+.20*math.cos(t),-2.20+.20*math.sin(t)) for t in np.linspace(0,2*math.pi,41)[:-1]]; HL.tube(w,[.050+.012*math.sin(k*2.6)+.008*math.sin(k*5.1) for k in range(40)],'tree',closed=True,sides=9); 
for k in range(46): t=rng.uniform(0,6.283); ph_=rng.uniform(-2.2,2.2); c=np.array([-.955+.05*math.cos(ph_),1.62+(.20+.05*math.sin(ph_))*math.cos(t),-2.20+(.20+.05*math.sin(ph_))*math.sin(t)]); HL.tube([c,c+np.array([.055*rng.uniform(.4,1),.05*rng.normal(),.05*rng.normal()])],[.010,.002],'tree',sides=4)
for sz in (-1,1): HL.shell(np.array([[(-.895+.012*math.sin(v*3),1.42+.055*v*(1 if u<.5 else 1),-2.20+sz*(.02+.13*u)+.0) for v in (-1.0*u-.15,0,1.0*u+.15)] for u in np.linspace(0,1,5)]),.010,'santa'); HL.tube([(-.89,1.41,-2.20+sz*.01),(-.885,1.33,-2.20+sz*.05),(-.89,1.24,-2.20+sz*.08)],[.018,.022,.014],'santa',sides=6)
HL.lathe([(0,-.030),(.026,-.02),(.032,0),(.026,.02),(0,.03)],'santa',12,c=(-.888,1.42,-2.20),R=rotm(0,0,90))
bl=[(-.93,2.10-.10*abs(math.sin((z+3.2)*math.pi/.62)),z) for z in np.linspace(-3.2,1.2,72)]; HL.tube(bl,.004,'black',sides=5); [HL.lathe([(0,-.020),(.011,-.012),(.013,0),(.009,.014),(0,.020)],('santa','warm','elf','warm')[k%4],10,c=np.array(bl[k*2])+[.004,-.022,0]) for k in range(36)]
sk=Mesh(); sk.lathe([(0,0),(.30,.0),(.40,.10),(.43,.28),(.38,.52),(.24,.70),(.105,.78),(.085,.82),(.13,.90),(.17,.95),(.10,.94),(0,.90)],'santa',36,smooth=60); v=sk.v[0]; q_=np.arctan2(v[:,2],v[:,0]); rr_=1+.07*np.sin(q_*5+v[:,1]*7)*np.clip(v[:,1]*3,0,1)+.045*np.sin(q_*11-v[:,1]*13); v[:,0]*=rr_; v[:,2]*=rr_; sk.tube([(.100*math.cos(t),.80,.100*math.sin(t)) for t in np.linspace(0,6.283,20)[:-1]],.014,'rope',closed=True,sides=7); HL.merge(sk,t=(-.42,DY0-.01,-2.95))
# the door itself, slid back; a step; and which way to be rescued
HL.box((1.165,1.35,-.86),(.045,1.60,1.26),'navyw',b=.02,sub=.15,seg=2); HL.box((1.190,1.72,-.86),(.012,.44,.52),'glassd',b=.03,seg=2); [HL.tube([(1.15,y,-2.95),(1.15,y,-.10)],.014,'steelb',sides=7) for y in (.50,2.20)]; HL.tube([(1.115,1.05,-3.02),(1.16,1.05,-3.02),(1.16,1.55,-3.02),(1.115,1.55,-3.02)],.013,'raftye',sub=3,sides=7)
HL.tube([(1.0,.52,-2.62),(1.24,.30,-2.62),(1.24,.30,-1.78),(1.0,.52,-1.78)],.018,'steelb',sides=8); HL.add([(1.118,1.02,-3.62),(1.118,1.02,-3.26),(1.118,.92,-3.26),(1.118,.92,-3.62),(1.118,1.10,-3.28),(1.118,.97,-3.10),(1.118,.84,-3.28)],[(0,3,2),(0,2,1),(4,6,5)],'dayglo',smooth=5)
for k in range(26): z=-3.6+k*.205; [HL.lathe([(0,.004),(.008,.003),(.010,0)],'steelb',6,c=(1.092,y,z),R=rotm(0,0,-90)) for y in (.98,1.70) if not DZ0-.1<z<DZ1+.1 and not (-1.55<z<-.2)]
# the crew chief, on one knee at the door with a hand out. Red suit, orange vest, white beard. Draw your own conclusions
CH=Mesh(); K=np.array([.66,DY0,-1.80]); T=lambda *P: [K+np.array(p,float) for p in P]
CH.tube(T((-.10,.46,.10),(.16,.44,.14),(.36,.40,.15)),[.105,.098,.080],'santa',sub=5,sides=14); CH.tube(T((.36,.40,.15),(.38,.22,.15),(.36,.07,.15)),[.078,.066,.060],'santa',sub=4,sides=14); CH.box(K+[.41,.050,.15],(.29,.095,.105),'black',b=.03,seg=3); CH.tube(T((.33,.10,.15),(.33,.22,.15)),.073,'black',sides=14)
CH.tube(T((-.10,.44,-.10),(.10,.26,-.13),(.20,.10,-.14)),[.105,.098,.080],'santa',sub=5,sides=14); CH.tube(T((.20,.09,-.14),(-.05,.075,-.14),(-.28,.07,-.13)),[.078,.066,.060],'santa',sub=4,sides=14); CH.box(K+[-.40,.075,-.13],(.24,.11,.10),'black',b=.03,seg=3)
CH.lathe([(0,.36),(.17,.38),(.215,.46),(.225,.58),(.215,.72),(.200,.84),(.165,.93),(.09,.985),(.075,1.02),(0,1.02)],'santa',34,c=K+[-.06,0,0],smooth=70); CH.lathe([(.222,.485),(.238,.49),(.238,.535),(.222,.54)],'black',34,c=K+[-.06,0,0]); CH.box(K+[.170,.512,0],(.022,.052,.066),'gold',b=.006)
CH.lathe([(.225,.58),(.246,.60),(.240,.74),(.225,.86),(.18,.945),(.150,.95)],'dayglo',34,c=K+[-.06,0,0],a0=-150,a1=150,smooth=60); [CH.box(K+[.170,.70,sz*.085],(.045,.13,.085),'dayglo',b=.02,seg=2) for sz in(-1,1)]; [CH.tube(T((.10,.955,sz*.10),(.17,.82,sz*.09),(.19,.62,sz*.05)),.012,'black',sides=6) for sz in(-1,1)]
hd=K+np.array([.035,1.155,-.02]); CH.lathe([(0,-.155),(.09,-.15),(.125,-.10),(.150,-.02),(.152,.05),(.128,.12),(.075,.160),(0,.172)],'white',34,c=hd,smooth=70); CH.lathe([(.153,-.012),(.158,-.008),(.158,.012),(.153,.016)],'santa',34,c=hd); [CH.lathe([(0,.0),(.052,.0),(.058,.012),(.050,.034),(0,.040)],'white',18,c=hd+[-.01,-.03,sz*.140],R=rotm(sz*90,0,0)) for sz in(-1,1)]
vz=np.array([[(hd[0]+.158*math.cos(a)*math.cos(e),hd[1]+.160*math.sin(e),hd[2]+.156*math.sin(a)*math.cos(e)) for a in np.linspace(-1.05,1.05,16)] for e in np.linspace(-.42,.48,8)]); CH.shell(vz,.006,'glassd',smooth=80); CH.lathe([(0,-.02),(.020,-.014),(.024,0),(.018,.016),(0,.022)],'skin',12,c=hd+[.158,-.078,0]); CH.tube([hd+[-.01,-.06,.146],hd+[.10,-.115,.120],hd+[.165,-.118,.045]],.006,'black',sub=4,sides=6); CH.lathe([(0,-.016),(.012,-.012),(.012,.012),(0,.016)],'black',10,c=hd+[.170,-.118,.035])
bp_=lambda u,a: hd+np.array([(.118+.055*math.sin(min(1,u*1.5)*math.pi*.5)-.035*u)*math.cos(a),-.095-.30*u,(.112*(1-.10*u-.62*u*u)+.004)*math.sin(a)]) # the beard: a soft wedge, then hair laid over it
bg=np.array([[bp_(u,a)-np.array([.014,0,0])+[0,0,0] for a in np.linspace(-1.75,1.75,22)] for u in np.linspace(0,1,14)]); CH.shell(bg,.012,'beard',smooth=80)
for k in range(520):
    u=rng.uniform(-.02,.96); a=rng.uniform(-1.62,1.62); L_=rng.uniform(.045,.085)*(1.15-.3*u); w=rng.normal()*.16; P=[]
    for j in range(5): q=j/4; uu=u+q*L_/.30; P.append(bp_(min(uu,1.12),a*(1-.10*q)+w*math.sin(q*3.0)*.5)+np.array([.004+.013*math.sin(q*math.pi),0,.004*math.sin(q*5+k)]))
    CH.tube(P,[.0054,.0078,.0074,.0050,.0012],'beard',sides=4,smooth=80,tint=rng.uniform(.86,1.06))
for sz in (-1,1): CH.tube([hd+[.158,-.092,sz*.006],hd+[.156,-.108,sz*.045],hd+[.128,-.142,sz*.088]],[.018,.020,.005],'beard',sub=4,sides=7)
def limb(P,r,m='santa'): CH.tube([K+np.array(p,float) for p in P],r,m,sub=5,sides=14,smooth=70)
limb([(-.05,.88,-.17),(.05,.83,-.25),(.18,.75,-.285),(.31,.69,-.285),(.45,.655,-.25),(.60,.635,-.195)],[.082,.078,.070,.062,.054,.047]); limb([(.575,.637,-.205),(.64,.632,-.180)],[.057,.055],'beard')
limb([(-.05,.87,.17),(.03,.88,.27),(.11,.93,.33),(.18,1.02,.345),(.26,1.14,.33),(.33,1.26,.31)],[.082,.078,.070,.060,.052,.046]); limb([(.315,1.235,.313),(.345,1.285,.305)],[.056,.054],'beard')
def mitt(c,f,u): # a gloved hand, open: palm along f
    c=np.asarray(c,float); f=norm(np.asarray(f,float)); u=norm(np.asarray(u,float)-f*np.dot(u,f)); s_=np.cross(f,u); CH.tube([c,c+f*.045,c+f*.085],[.036,.044,.038],'black',sides=12); [CH.tube([c+f*.075+s_*(k*.020),c+f*.125+s_*(k*.024)-u*.006,c+f*.165+s_*(k*.026)-u*.022],[.0125,.0115,.009],'black',sub=3,sides=8) for k in (-1.5,-.5,.5,1.5)]; CH.tube([c+f*.02+s_*.030,c+f*.055+s_*.068+u*.004,c+f*.095+s_*.082],[.015,.013,.010],'black',sub=3,sides=8)
mitt(K+[.645,.630,-.178],(.97,-.02,.14),(.05,-1,0)); mitt(K+[.350,1.292,.303],(.10,.99,.05),(-1,0,0))
CH.tube(T((-.28,.50,0),(-.55,.95,-.05),(-.75,1.62,-.10)),.012,'raftye',sub=4,sides=6)
# the net: a ring to sit on, a cage of rope, and a hook. In the rider's frame, seat at the usual place
NT=Mesh(); C0=np.array([-.40,0,-.34]); ring=lambda R,y,n=40: [C0+[R*math.cos(t),y,R*math.sin(t)] for t in np.linspace(0,2*math.pi,n+1)[:-1]]
NT.tube(ring(.78,.42),.045,'steelb',closed=True,sides=12); NT.tube(ring(.80,.50,64),[.085*(1-.07*(k%8==0)) for k in range(64)],'raftor',closed=True,sides=14,smooth=80); NT.tube(ring(.62,1.62),.014,'steelb',closed=True,sides=9); NT.tube(ring(.22,2.36,24),.016,'steelb',closed=True,sides=9)
for k in range(14):
    t=k*2*math.pi/14+.112; c,q=math.cos(t),math.sin(t); fr_=-math.sin(t)>.80 # open in front
    NT.tube([C0+[.80*c,.56,.80*q],C0+[.74*c,1.10,.74*q],C0+[.62*c,1.62,.62*q],C0+[.40*c,2.06,.40*q],C0+[.22*c,2.36,.22*q]],.0085,'rope',sub=4,sides=6)
R_=lambda y: np.interp(y,[.56,1.10,1.62,2.06,2.36],[.80,.74,.62,.40,.22])
for d in (1,-1):
    for k in range(14):
        t0=k*2*math.pi/14+.112; P=[]
        for j in range(13):
            y=.56+(1.62-.56)*j/12; t=t0+d*j*.112*2*1.0/2; P.append((t,y))
        run=[]; 
        for t,y in P:
            if -math.sin(t)>.62 and y>.95: 
                if len(run)>1: NT.tube(run,.0055,'rope',sides=5)
                run=[]; continue
            run.append(C0+[R_(y)*math.cos(t),y,R_(y)*math.sin(t)])
        if len(run)>1: NT.tube(run,.0055,'rope',sides=5)
for x in np.linspace(-.66,.66,9): h=math.sqrt(max(0,.76**2-x*x)); NT.tube([C0+[x,.43,-h],C0+[x,.40,0],C0+[x,.43,h]],.0075,'rope',sub=3,sides=5); NT.tube([C0+[-h,.43,x],C0+[0,.40,x],C0+[h,.43,x]],.0075,'rope',sub=3,sides=5)
NT.box(C0+[0,.80,.36],(.62,.05,.36),'raftor',b=.02,sub=.08,seg=3); [NT.tube([C0+[sx*.30,.80,.36],C0+[sx*.62,1.62*0+1.10,.42]],.012,'web',sides=6) for sx in(-1,1)]
[NT.tube([C0+[.22*math.cos(a),2.36,.22*math.sin(a)],C0+[0,2.66,0]],.010,'steelb',sides=7) for a in (.4,2.0,3.54,5.1)]; NT.lathe([(.020,-.03),(.042,-.02),(.042,.03),(.020,.04)],'steelb',16,c=C0+[0,2.68,0]); NT.tube([C0+[0,2.70,0],C0+[.045,2.76,0],C0+[.040,2.84,0],C0+[0,2.86,0],C0+[-.035,2.82,0]],.012,'gold',sub=5,sides=8)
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
if '--stats' in sys.argv: print({k:sum(len(f) for f in m.f) for k,m in dict(raft=RF,pod=PD,heli=HL,chief=CH,net=NT,rotor=RT,flat=FL).items()}); sys.exit()
CP=paint(np.array(PV)); 
def podcol(P,N): # scorch colours on the cone, written over the plain ones
    a=np.arctan2(P[:,2],P[:,0]); r=np.hypot(P[:,0],P[:,2]); b=(P[:,1]-.36)/2.19*SL; on=(np.abs(r-(1.92-1.42*b/SL))<.004)&(b>-.01)&(b<SL+.01); c=np.zeros((len(P),4),'u1'); C=paint(P[on]); c[on,:3]=np.round(np.clip(C,0,1)**.5*255); c[on,3]=255; return c,4,'u1'
pack(ROOT+'/public/data/sea.bin',dict(raft=dict(mesh=RF,occ=occ(RF),maxd=.5,rays=64,simp=(.8,.002),shadow=(.3,.01)),pod=dict(mesh=PD,occ=occ(PD),maxd=1.2,rays=64,simp=(.85,.002),shadow=(.22,.02),extra=dict(wt=podcol)),heli=dict(mesh=HL,occ=occ(HL),maxd=1.6,rays=48,simp=(.8,.003)),chief=dict(mesh=CH,occ=occ(CH),maxd=.45,rays=64,simp=(.9,.0015)),net=dict(mesh=NT,occ=occ(NT),maxd=.4),rotor=dict(mesh=RT),flat=dict(mesh=FL,occ=occ(FL),maxd=14,rays=48,simp=(.9,.01))),extra=dict(lights=[[round(v,2) for v in l] for l in L],yw=YW))
