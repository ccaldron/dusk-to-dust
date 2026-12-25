import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# Things the crew walks up to, picks up, hits with a hammer or cuts loose.
import sys; sys.path.insert(0,ROOT+'/models')
from geo import *
import rover as RV
rng=np.random.default_rng(11)
def ground(y=0,r=4): g=Mesh(); g.grid([[(-r,y,-r),(-r,y,r)],[(r,y,-r),(r,y,r)]],'black'); return g
def bag(M,c,s,mat,seed,l=.008,R=None): RV.blanket.__globals__['C']=M; RV.blanket(c,s,mat,seed,l) if R is None else RV.blanket(c,s,mat,seed,l,R) if RV.blanket.__code__.co_argcount>5 else RV.blanket(c,s,mat,seed,l)
def circ(r,n,y=0,ph=0): return [(r*math.cos(t+ph),y,r*math.sin(t+ph)) for t in np.linspace(0,2*np.pi,n+1)[:-1]]
def bolt(M,p,n=(0,1,0),r=.007,h=.006,mat='steel'): n=norm(np.asarray(n,float)); M.cyl(np.asarray(p),np.asarray(p)+n*h,r,mat,6)
# =============== generator: a finned can around a lump of plutonium, carried like a lantern ===============
G=Mesh(); CAP=Mesh(); y0=-.66
G.lathe([(0,y0),(.118,y0),(.122,y0+.006),(.122,y0+.020),(.108,y0+.026),(.108,y0+.386),(.122,y0+.392),(.122,y0+.406),(.112,y0+.412),(.070,y0+.414),(.066,y0+.424)],'graypaint',40,smooth=30,tint=1.5)
for k in range(8):
    t=k*np.pi/4+np.pi/8; R=rotm(0,-math.degrees(t),0); G.box(R@np.array([.156,y0+.206,0]),(.096,.352,.007),'graypaint',b=.002,R=R,sub=.06,tint=1.35); G.tube([R@np.array([.202,y0+.032,0]),R@np.array([.206,y0+.206,0]),R@np.array([.202,y0+.380,0])],.0065,'graypaint',sides=6,tint=1.3)
for k in range(12): t=k*np.pi/6; bolt(G,(.115*math.cos(t),y0+.406,.115*math.sin(t)),r=.0055)
CAP.lathe([(.064,y0+.414),(.064,y0+.428),(.058,y0+.446),(.044,y0+.460),(.022,y0+.468),(0,y0+.470)],'orange',30,smooth=60)
for k in range(3): t=k*2*np.pi/3+.5; G.tube([(.075*math.cos(t),y0+.412,.075*math.sin(t)),(.072*math.cos(t),y0+.456,.072*math.sin(t)),(.030*math.cos(t),y0+.482,.030*math.sin(t)),(0,y0+.486,0)],.0045,'steel',sub=4,sides=6)
for sx in (-1,1): G.box((sx*.128,y0+.396,0),(.026,.030,.042),'aludull',b=.004); G.cyl((sx*.128,y0+.396,-.026),(sx*.128,y0+.396,.026),.007,'steel',10)
G.tube([(-.136,y0+.396,0),(-.150,y0+.50,0),(-.120,-.035,0),(-.062,0,0),(.062,0,0),(.120,-.035,0),(.150,y0+.50,0),(.136,y0+.396,0)],.0075,'steel',sub=6,sides=9); G.cyl((-.062,0,0),(.062,0,0),.0165,'rubber',16); [G.lathe([(.0165,x),(.0195,x+.002),(.0195,x+.007),(.0165,x+.009)],'rubber',16,R=rotm(0,0,-90)) for x in np.linspace(-.055,.046,5)]
# socket low on the side, facing the wearer, and warning plates
SK=np.array([0,y0+.120,.112]); G.box(SK,(.074,.086,.026),'aludull',b=.004); G.lathe([(.016,.012),(.026,.012),(.026,.036),(.021,.036),(.021,.016),(.016,.016)],'blue',22,c=SK,R=rotm(90,0,0)); G.lathe([(0,.014),(.020,.014)],'black',18,c=SK,R=rotm(90,0,0)); G.box((0,y0+.255,.1095),(.070,.052,.003),'orange',b=.001); G.box((0,y0+.255,.1112),(.052,.034,.002),'black',b=.0008)
# =============== connector: a fat plug with a pull ring and its tail of cable ===============
PG=Mesh(); PG.lathe([(0,-.052),(.0185,-.052),(.0195,-.048),(.0195,-.016),(.0275,-.012),(.0275,.030),(.0235,.036),(.0125,.052),(.0125,.080),(0,.080)],'orange',22,R=rotm(90,0,0),smooth=34)
for k in range(9): t=k*2*np.pi/9; PG.box((.0278*math.cos(t),.0278*math.sin(t),.009),(.005,.005,.034),'orange',b=.0015,R=rotm(0,0,math.degrees(t)))
PG.tube([(-.026,0,.026),(-.046,.004,.052),(-.040,.006,.088),(0,.008,.104),(.040,.006,.088),(.046,.004,.052),(.026,0,.026)],.0048,'steel',sub=5,sides=8)
PG.tube([(0,0,.078),(0,-.020,.13),(.012,-.080,.16),(.02,-.16,.155)],.0085,'black',sub=6,sides=8)
# =============== hammer ===============
HM=Mesh(); HM.tube([(0,-.150,0),(0,-.05,0),(0,.06,0),(0,.215,0)],[.0165,.0155,.0145,.0125],'rubber',sides=14,smooth=60); [HM.lathe([(.0145,y),(.0185,y+.003),(.0185,y+.010),(.0145,y+.013)],'rubber',16) for y in np.linspace(-.145,-.03,6)]
HM.cyl((0,.20,0),(0,.285,0),.0115,'steel',12); HM.box((0,.290,-.020),(.034,.038,.078),'steel',b=.005,seg=3); HM.cyl((0,.290,-.058),(0,.290,-.092),.0205,'steel',18); HM.add([(-.016,.306,.018),(.016,.306,.018),(.016,.274,.018),(-.016,.274,.018),(-.018,.288,.118),(.018,.288,.118),(.018,.282,.118),(-.018,.282,.118)],[(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5),(4,5,6,7)],'steel',smooth=20); HM.tube(circ(.012,10,-.165),.003,'web',closed=True,sides=5)
# =============== the science station ===============
S=Mesh()
S.box((0,.105,0),(.62,.018,.58),'aludull',b=.004,sub=.1); [S.cyl((sx*.27,0,sz*.25),(sx*.27,.10,sz*.25),.014,'alu',10) for sx in(-1,1) for sz in(-1,1)]; [S.lathe([(0,0),(.040,0),(.040,.008),(.012,.012)],'aludull',16,c=(sx*.27,-.004,sz*.25)) for sx in(-1,1) for sz in(-1,1)]
bag(S,(0,.27,0),(.56,.30,.52),'silver',61,.007); S.box((0,.435,0),(.60,.012,.56),'white',b=.004,sub=.12); 
for sx in (-1,1): S.box((sx*.294,.27,0),(.010,.29,.40),'white',b=.003,sub=.1)
for k in range(5): S.box((-.20+k*.10,.225,.268),(.074,.105,.010),'graypaint',b=.003); S.cyl((-.20+k*.10,.225,.272),(-.20+k*.10,.225,.292),.017,('blue','red','blue','steel','steel')[k],14)
S.cyl((.16,.44,-.10),(.16,1.02,-.10),.011,'alu',10); S.cyl((.16,1.02,-.10),(.13,1.52,.06),.018,'white',14); S.tube([(.16+.028*math.cos(t),1.02+t*.022,-.10+t*.007+.028*math.sin(t)) for t in np.linspace(0,22,120)],.0022,'steel',sides=4,smooth=70); S.box((.16,.96,-.10),(.05,.05,.05),'aludull',b=.006)
bag(S,(-.14,.49,.04),(.20,.10,.24),'gold',62,.006); S.box((-.14,.46,.04),(.23,.02,.27),'aludull',b=.004)
# ribbon cables fan out over the soil
def ribbon(pts,w=.030):
    p=catmull(pts,9); d=np.gradient(p,axis=0); n=norm(np.stack([-d[:,2],0*d[:,0],d[:,0]],1)); S.grid(np.array([p-n*w,p-n*w*.4+[0,.003,0],p+n*w*.4+[0,.003,0],p+n*w]),'betaflat',two=True,smooth=70)
ribbon([(-.10,.20,.30),(-.12,.03,.42),(-.5,.012,.9),(-1.4,.012,1.3),(-2.3,.012,1.35)]); ribbon([(.10,.20,.30),(.13,.03,.42),(.7,.012,1.05),(1.7,.012,1.2),(2.6,.012,.7)]); ribbon([(0,.20,.30),(.0,.03,.44),(.05,.012,1.0),(.03,.014,1.50),(.10,.10,1.62)])
# seismometer under its foil skirt
def seis(c):
    S.lathe([(.62,.004),(.44,.018),(.26,.040),(.17,.060),(.150,.10),(.150,.21),(.135,.235),(.06,.250),(0,.252)],'silver',40,c=c,smooth=50); S.lathe([(.151,.12),(.156,.125),(.156,.14),(.151,.145)],'aludull',34,c=c); S.cyl(np.array(c)+[0,.25,0],np.array(c)+[0,.275,0],.022,'black',14)
seis((-2.75,.0,1.36)); 
# solar wind box on four thin legs
c=np.array([3.0,0,.55]); S.box(c+[0,.52,0],(.24,.20,.28),'white',b=.008,sub=.08); [S.tube([c+[sx*.10,.43,sz*.11],c+[sx*.22,0,sz*.23]],.007,'alu',sides=6) for sx in(-1,1) for sz in(-1,1)]; S.box(c+[0,.63,0],(.16,.012,.18),'black',b=.003); S.lathe([(0,0),(.05,0),(.05,.02),(0,.02)],'aludull',18,c=c+[0,.64,0])
# the generator's stand, 1.75 m off, waist high so a man in a suit never has to kneel
PC=np.array([0,0,1.75]); H0=.45; S.box(PC+[0,H0-.007,0],(.40,.014,.40),'aludull',b=.004,sub=.1); [S.tube([PC+[sx*.16,H0-.01,sz*.16],PC+[sx*.25,0,sz*.25]],.013,'alu',sides=8) for sx in(-1,1) for sz in(-1,1)]; [S.lathe([(0,0),(.045,0),(.045,.008),(.012,.012)],'aludull',16,c=PC+[sx*.25,-.004,sz*.25]) for sx in(-1,1) for sz in(-1,1)]; S.tube([PC+[sx*.20,.22,sz*.20] for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))],.007,'alu',closed=True,sides=6); S.lathe([(.126,H0),(.144,H0),(.144,H0+.038),(.138,H0+.038),(.134,H0+.008),(.126,H0+.008)],'aludull',36,c=PC,smooth=30)
for k in range(4): t=k*np.pi/2+np.pi/4; S.box(PC+[.165*math.cos(t),H0+.02,.165*math.sin(t)],(.05,.045,.022),'steel',b=.004,R=rotm(0,-math.degrees(t),0))
# =============== tool carrier ===============
TC=Mesh()
for k in range(3): t=k*2*np.pi/3+.5; TC.tube([(.10*math.cos(t),.74,.10*math.sin(t)),(.34*math.cos(t),0,.34*math.sin(t))],.011,'alu',sides=8); TC.lathe([(0,0),(.035,0),(.035,.007),(.01,.011)],'aludull',14,c=(.34*math.cos(t),-.003,.34*math.sin(t)))
TC.tube([(.22*math.cos(.5+k*2*np.pi/3),.36,.22*math.sin(.5+k*2*np.pi/3)) for k in range(3)],.007,'alu',closed=True,sides=6); TC.box((0,.745,0),(.42,.014,.24),'aludull',b=.004,sub=.1); TC.tube([(-.21,.80,-.12),(.21,.80,-.12),(.21,.80,.12),(-.21,.80,.12)],.006,'alu',closed=True,sides=6); [TC.cyl((sx*.21,.75,sz*.12),(sx*.21,.80,sz*.12),.005,'alu',6) for sx in(-1,1) for sz in(-1,1)]
bag(TC,(-.10,.79,.03),(.13,.075,.11),'betaflat',63,.006); [TC.lathe([(0,0),(.026,0),(.028,.07),(.028,.085),(0,.087)],'white',18,c=(.03+k*.065,.752,.05)) for k in range(3)]
TC.tube([(.13,.76,-.07),(.13,.40,-.10)],.008,'alu',sides=8); TC.tube([(.17,1.25,-.05),(.17,.75,-.05),(.17,.45,-.08)],.006,'steel',sides=6); [TC.tube([(.17+dx,.45,-.08),(.17+dx*3,.36,-.08+dz),(.17+dx,.30,-.08)],.003,'steel',sides=5) for dx,dz in((-.012,0),(.012,0),(0,.02))]
TC.lathe([(.020,0),(.030,0),(.030,.035),(.020,.035)],'aludull',18,c=(-.02,.752,-.08))
# =============== where the pebbles went through the flyer: torn skin, soot, a snapped mast ===============
def torn(M,c,n,r,seed,mat='aludull'):
    q=np.random.default_rng(seed); n=norm(np.asarray(n,float)); u=norm(np.cross(n,[.13,.9,.31])); v=np.cross(n,u); m=9
    M.add([c+n*.004+(u*math.cos(t)+v*math.sin(t))*r for t in np.linspace(0,2*np.pi,25)[:-1]],[tuple(range(24))],'black',smooth=10); M.lathe([(r,.0045),(r*1.8,.0035),(r*2.0,.002)],'char',30,c=c,R=np.stack([u,n,np.cross(u,n)],1))
    for k in range(m):
        t=k*2*np.pi/m+q.uniform(-.2,.2); w=.42; a=[u*math.cos(t+s)+v*math.sin(t+s) for s in (-w,0,w)]; l=r*q.uniform(.7,1.5); tip=c+a[1]*(r*1.05+l*.45)+n*(l*.85); M.add([c+a[0]*r+n*.003,c+a[2]*r+n*.003,tip,c+a[1]*r*1.02+n*l*.40],[(0,1,3),(1,2,3),(2,0,3),(1,0,2)],mat,smooth=25)
D1=Mesh(); torn(D1,np.array([.08,.64,.578]),(0,.05,1),.042,3); D1.tube([(.08,.64,.58),(.10,.60,.68),(.15,.54,.70),(.16,.44,.66)],.0045,'red',sub=5,sides=6); D1.tube([(.07,.64,.58),(.05,.58,.66),(.02,.50,.66)],.0045,'blue',sub=5,sides=6)
D2=Mesh(); torn(D2,np.array([.985,.30,-.30]),(1,0,0),.034,4); D3=Mesh(); D3.tube([(.98,.44,.72),(.98,1.02,.72),(1.03,1.10,.70)],.012,'alu',sides=9); torn(D3,np.array([1.03,1.10,.70]),(.3,1,-.1),.012,5,'alu'); D3.tube([(1.03,1.10,.70),(1.20,1.02,.66),(1.42,.62,.60),(1.46,.10,.58),(1.44,-.60,.56)],.012,'alu',sides=9,sub=3); D3.lathe([(0,0),(.16,.03),(.24,.085),(.235,.09),(.155,.038),(0,.010)],'white',26,c=(1.44,-.72,.56),R=rotm(160,0,14))
# power lead hanging from the flyer's belly, and a floodlight on her rail
LD=Mesh(); LD.tube([(-.60,.40,.70),(-.72,.30,.86),(-.86,-.02,.98),(-.90,-.20,1.02)],.0085,'black',sub=7,sides=8)
FL=Mesh(); FL.cyl((-.98,.44,-.86),(-.98,1.16,-.86),.012,'alu',10); FL.lathe([(0,0),(.055,.0),(.085,.05),(.092,.088),(.088,.090),(.0,.086)],'graypaint',26,c=(-.98,1.20,-.83),R=rotm(-112,18,0),smooth=40)
FD=Mesh(); FD.lathe([(0,.0885),(.086,.0885)],'lens',26,c=(-.98,1.20,-.83),R=rotm(-112,18,0))
HA=Mesh(); HA.tube([(-.98,.44,.12),(-1.40,.505,.20)],.014,'alu',sides=9); HA.tube([(-.98,.44,.34),(-1.40,.505,.20)],.011,'alu',sides=8); HA.tube([(-1.40,.505,.20),(-1.43,.500,.20),(-1.452,.470,.20),(-1.440,.440,.20),(-1.415,.436,.20),(-1.398,.450,.20)],.0085,'steel',sub=5,sides=8)
# =============== generator rack on the back of the rover ===============
RK=Mesh(); RK.box((0,0,0),(.34,.012,.34),'aludull',b=.003,sub=.1); RK.lathe([(.126,.004),(.146,.004),(.146,.050),(.140,.050),(.136,.012),(.126,.012)],'aludull',34,smooth=30); [RK.tube([(sx*.15,.0,sz*.15),(sx*.15,-.10,sz*.10)],.010,'alu',sides=7) for sx in(-1,1) for sz in(-1,1)]
PARTS=dict(rtg=(G,1,.4),rtgcap=(CAP,0,0),plug=(PG,0,.1),hammer=(HM,0,.1),station=(S,1,.8),tools=(TC,1,.6),dmg1=(D1,0,.2),dmg2=(D2,0,.2),dmg3=(D3,0,.3),lead=(LD,0,.2),flood=(FL,0,.2),floodglass=(FD,0,0),rack=(RK,0,.2),hookarm=(HA,0,.1))
def build():
    o={}
    for k,(m,g,d) in PARTS.items():
        oc=[(m,None,None)]; 
        if k=='station' or k=='tools' or k=='robot': oc.append((ground(),None,None))
        n=sum(len(f) for f in m.f); q=dict(mesh=m); 
        if d>0: q.update(occ=occluders(oc),maxd=d)
        if n>3000: q.update(simp=(.55,.002),mid=(.45,.006),shadow=(.15,.05))
        elif n>900: q.update(mid=(.6,.004),shadow=(.3,.05))
        o[k]=q
    return o
EXTRA=dict(socket=SK.tolist(),cradle=[0,.45+.66,1.75],bottom=-.66)

# =============== the quiet robot: a Surveyor-class lander, twenty-one years in one spot ===============
RB=Mesh(); PH=[-np.pi/2+k*2*np.pi/3 for k in range(3)]; pol=lambda r,a,y:np.array([r*math.cos(a),y,r*math.sin(a)])
top=[pol(.62,a,1.28) for a in PH]; bot=[pol(.78,a,.66) for a in PH]
for k in range(3):
    j=(k+1)%3; RB.tube([top[k],top[j]],.017,'white',sides=8); RB.tube([bot[k],bot[j]],.017,'white',sides=8); RB.tube([top[k],bot[k]],.015,'white',sides=8); RB.tube([top[k],bot[j]],.011,'white',sides=7); RB.tube([bot[k],(top[k]+top[j])/2],.011,'white',sides=7)
    a=PH[k]; ft=pol(2.05,a,.10); hip=pol(.86,a,.70); RB.tube([hip,ft],.027,'white',sides=10); RB.tube([pol(.70,a+.20,1.18),pol(1.55,a,.385)],.018,'aludull',sides=8); RB.tube([pol(.70,a-.20,1.18),pol(1.55,a,.385)],.014,'white',sides=8); RB.lathe([(0,.0),(.10,.0),(.150,.035),(.155,.075),(.12,.105),(.05,.125),(0,.13)],'aludull',22,c=pol(2.05,a,-.02),smooth=40); RB.lathe([(0,-.10),(.075,-.09),(.085,.0),(0,.0)],'graypaint',16,c=pol(.80,a,.645))
RV.blanket.__globals__['C']=RB; RV.blanket((-.40,1.02,-.30),(.40,.44,.36),'white',81,.006,rotm(0,30,0)); RV.blanket((.42,1.00,-.28),(.36,.40,.34),'white',82,.006,rotm(0,-30,0)); 
for sx in (-1,1): RB.box((sx*.41,1.235,-.29),(.40,.012,.36),'lens',b=.003,R=rotm(0,sx*-30,0),tint=.35)
for a,m_ in ((PH[0]+1.05,'gold'),(PH[1]+1.05,'gold'),(PH[2]+1.05,'silver')): RB.lathe([(max(1e-6,.175*math.cos(t)),.175*math.sin(t)) for t in np.linspace(-np.pi/2,np.pi/2,15)],m_,26,c=pol(.52,a,.80),smooth=70)
RB.lathe([(0,.62),(.30,.62),(.36,.56),(.37,.34),(.30,.24),(.14,.20),(0,.20)],'char',30,smooth=40); RB.lathe([(.12,.20),(.17,.08),(.20,.05),(.185,.05),(.10,.19)],'steel',26)
# mast with its two square sails
RB.cyl((-.10,1.28,-.12),(-.10,2.62,-.12),.022,'white',12); RB.box((-.10,2.60,-.12),(.09,.10,.09),'aludull',b=.010)
Rp=rotm(38,24,0); RB.box((-.10,2.93,-.16),(.86,1.02,.022),'black',b=.004,R=Rp,sub=.2); [RB.box(np.array([-.10,2.93,-.16])+Rp@np.array([-.36+i*.144,-.43+j*.143,.0125]),(.134,.133,.003),'blue',b=.001,R=Rp,tint=.45) for i in range(6) for j in range(7)]
Rq=rotm(-42,24,0); RB.box((.18,2.55,.14),(.78,.78,.030),'white',b=.004,R=Rq,sub=.2); [RB.box(np.array([.18,2.55,.14])+Rq@np.array([0,-.34+j*.085,.017]),(.72,.010,.004),'graypaint',b=.001,R=Rq) for j in range(9)]
for a in (.3,2.2): RB.tube([pol(.62,a,1.28),pol(1.02,a,1.55),pol(1.20,a,1.50)],.010,'alu',sub=4,sides=7); RB.lathe([(0,0),(.09,.01),(.10,.03),(.02,.05),(0,.05)],'white',18,c=pol(1.20,a,1.50))
# the dead scoop on its scissor arm, still down in its own last trench
RB.box((.62,.74,.52),(.10,.10,.34),'white',b=.01); 
for k in range(5): z0=.70+k*.15; RB.tube([(.66+(.05 if k%2 else -.05),.72-k*.115,z0),(.66+(-.05 if k%2 else .05),.72-(k+1)*.115,z0+.15)],.007,'alu',sides=6); RB.tube([(.66+(-.05 if k%2 else .05),.72-k*.115,z0),(.66+(.05 if k%2 else -.05),.72-(k+1)*.115,z0+.15)],.007,'alu',sides=6)
RB.box((.66,.09,1.50),(.07,.09,.14),'aludull',b=.008); RB.tube([(-.10,1.9,-.10),(.05,1.6,.05),(.22,1.30,.10),(.35,1.12,.05)],.007,'black',sub=6,sides=6)
# plumbing panel at chest height on the front (+Z), where the valve sits
VC=np.array([0,1.06,.60]); RB.tube([(-.30,1.28,.44),(-.30,.86,.60)],.012,'alu',sides=8); RB.tube([(.30,1.28,.44),(.30,.86,.60)],.012,'alu',sides=8); RB.box((0,1.06,.505),(.60,.34,.012),'aludull',b=.004,sub=.1); RB.tube([(-.30,1.02,.44),(-.26,1.0,.58),(-.20,1.02,.62)],.014,'steel',sub=4,sides=8); RB.tube([(.30,1.10,.44),(.26,1.12,.58),(.20,1.10,.62)],.014,'steel',sub=4,sides=8)
SP=[np.array([-.150,1.02,.62]),np.array([.150,1.10,.62]),np.array([0,.905,.60])]; SD=[np.array([1.,0,0]),np.array([-1.,0,0]),np.array([0,1.,0])]
# valve body: something worth climbing down for
VL=Mesh(); VL.lathe([(0,-.075),(.034,-.075),(.044,-.062),(.044,-.020),(.054,-.012),(.054,.012),(.044,.020),(.044,.050),(.030,.066),(.030,.085),(.016,.090),(0,.090)],'gold',28,smooth=34); VL.cyl((-.105,-.040,0),(.105,-.040,0),.015,'steel',14); VL.cyl((-.105,.040,0),(.105,.040,0),.015,'steel',14); [VL.cyl((sx*.082,y,0),(sx*.104,y,0),.022,'aludull',6) for sx in(-1,1) for y in(-.04,.04)]; VL.cyl((0,-.075,0),(0,-.115,0),.013,'steel',12); VL.lathe([(.012,0),(.040,.004),(.042,.012),(.012,.014)],'red',20,c=(0,.090,0)); [bolt(VL,(.049*math.cos(t),.012,.049*math.sin(t)),r=.005) for t in np.linspace(0,2*np.pi,9)[:-1]]; VL.box((0,.0,.050),(.040,.030,.004),'white',b=.001)
# a strut, whole, along +X; and one cut end
SU=Mesh(); SU.cyl((-.052,0,0),(.052,0,0),.0085,'steel',12); [SU.cyl((sx*.052,0,0),(sx*.070,0,0),.0135,'aludull',6) for sx in(-1,1)]; SC=Mesh(); SC.cyl((-.052,0,0),(-.012,.004,0),.0085,'steel',12); SC.cyl((-.070,0,0),(-.052,0,0),.0135,'aludull',6); SC.lathe([(0,0),(.0085,0),(.004,.006),(0,.007)],'silver',10,c=(-.012,.004,0),R=rotm(0,0,-84))
# its eye: a turret with a mirror hood. Origin at the bearing
EY=Mesh(); EY.lathe([(0,-.02),(.075,-.02),(.080,0),(.080,.24),(.088,.25),(.088,.30),(.070,.315),(0,.315)],'white',30,smooth=30); EY.box((0,.43,-.005),(.150,.20,.150),'aludull',b=.012,sub=.06,seg=3); EY.box((0,.435,.074),(.118,.150,.010),'black',b=.004); EY.lathe([(.030,0),(.046,.0),(.048,.018),(.040,.026),(.030,.024)],'black',26,c=(0,.440,.078),R=rotm(90,0,0)); EY.lathe([(0,.012),(.031,.012)],'lens',24,c=(0,.440,.078),R=rotm(90,0,0)); EY.shell(np.array([[(x,.555+.02*(1-abs(z)*3),z*.5+.03) for z in (-.22,-.08,.08,.24)] for x in (-.10,-.03,.03,.10)]),.006,'white'); EL=Mesh(); EL.lathe([(0,.002),(.0075,.002),(.0085,0)],'red',12,c=(.045,.375,.082),R=rotm(90,0,0)); ST_=Mesh(); ST_.cyl((.30,1.28,.18),(.30,1.42,.18),.05,'white',18); RB.merge(ST_)
# =============== bolt cutters: origin between the grips ===============
CT=Mesh(); 
for sx in (-1,1): CT.tube([(sx*.052,-.115,0),(sx*.046,.02,0),(sx*.022,.16,0),(sx*.014,.245,0)],[.0125,.0120,.009,.008],'red',sides=10,smooth=60); CT.tube([(sx*.053,-.125,0),(sx*.050,-.045,0)],.0155,'rubber',sides=12); CT.box((sx*.016,.262,0),(.034,.050,.018),'steel',b=.003); CT.add([(sx*.002,.285,.008),(sx*.034,.280,.008),(sx*.026,.330,.007),(sx*.005,.352,.004),(sx*.002,.285,-.008),(sx*.034,.280,-.008),(sx*.026,.330,-.007),(sx*.005,.352,-.004)],[(0,1,2,3),(7,6,5,4),(0,3,7,4),(1,5,6,2),(3,2,6,7),(0,4,5,1)],'steel',smooth=20)
CT.cyl((0,.262,-.013),(0,.262,.013),.010,'aludull',12); CT.cyl((-.02,.245,.0),(.02,.245,.0),.005,'steel',8)
# =============== winch on the front bumper, and its hook ===============
WN=Mesh(); WN.box((0,.50,-1.66),(.34,.10,.14),'aludull',b=.008,sub=.08); WN.cyl((-.10,.505,-1.72),(.10,.505,-1.72),.042,'steel',22); [WN.cyl((sx*.10,.505,-1.72),(sx*.112,.505,-1.72),.060,'graypaint',24) for sx in(-1,1)]; [WN.lathe([(.043,x),(.0475,x+.004),(.043,x+.008)],'web',22,c=(0,.505,-1.72),R=rotm(0,0,-90)) for x in np.linspace(-.095,.085,20)]; WN.box((.155,.505,-1.70),(.07,.11,.10),'black',b=.008); WN.lathe([(.012,0),(.022,.0),(.024,.012),(.012,.014)],'steel',16,c=(0,.505,-1.80),R=rotm(-90,0,0))
HK=Mesh(); HK.tube([(0,-.03,0),(0,.005,0),(.020,.022,0),(.036,.045,0),(.034,.085,0),(.008,.108,0),(-.020,.094,0),(-.026,.070,0)],.0068,'steel',sub=6,sides=9); HK.tube([(.018,.024,0),(-.024,.072,0)],.0038,'aludull',sides=6); HK.cyl((0,-.055,0),(0,-.025,0),.013,'aludull',14); HK.tube([(0,-.055,0),(0,-.10,0)],.006,'web',sides=7)
# =============== relay mast: lies on the rim until someone stands it up. Origin at the hinge, pole along +Y ===============
MS=Mesh(); MS.cyl((0,.02,0),(0,3.7,0),.026,'white',16); MS.cyl((0,1.8,0),(0,1.92,0),.034,'aludull',16); MS.box((.0,.62,.10),(.30,.34,.16),'white',b=.012,sub=.1,seg=3); MS.box((.0,.62,.184),(.20,.22,.008),'black',b=.002); MS.lathe([(0,0),(.17,.022),(.33,.085),(.44,.175),(.436,.182),(.325,.094),(.165,.032),(0,.010)],'white',40,c=(0,3.45,-.05),R=rotm(-58,0,0),smooth=60); MS.tube([(0,3.45,-.05),(0,3.62,-.32)],.008,'alu',sides=7); MS.lathe([(0,0),(.028,0),(.030,.05),(0,.055)],'aludull',14,c=(0,3.62,-.32),R=rotm(120,0,0)); MS.cyl((0,3.70,0),(0,3.92,0),.030,'white',16); MS.box((.0,2.5,.02),(.62,.86,.016),'black',b=.003,R=rotm(-24,0,0),sub=.2); [MS.box(np.array([0,2.5,.02])+rotm(-24,0,0)@np.array([-.23+i*.153,-.34+j*.17,.0095]),(.142,.158,.003),'blue',b=.001,R=rotm(-24,0,0),tint=.5) for i in range(4) for j in range(5)]; MS.lathe([(.012,0),(.045,0),(.045,.012),(.012,.012)],'steel',16,c=(0,3.10,0))
MB=Mesh(); [MB.tube([(0,.05,0),(.55*math.cos(a),.0,.55*math.sin(a))],.020,'aludull',sides=9) for a in (.6,2.7,4.7)]; [MB.lathe([(0,0),(.09,0),(.10,.02),(.03,.04),(0,.04)],'aludull',18,c=(.55*math.cos(a),-.01,.55*math.sin(a))) for a in (.6,2.7,4.7)]; MB.box((0,.05,0),(.11,.09,.09),'steel',b=.008)
# =============== the buddy hose: one connector each end, and the harness loop on a man's back ===============
BH=Mesh(); BH.lathe([(0,-.045),(.020,-.045),(.024,-.038),(.024,-.004),(.031,.0),(.031,.022),(.024,.030),(.016,.050),(.016,.085),(0,.085)],'blue',24,R=rotm(90,0,0),smooth=34); BH.tube([(0,0,.082),(0,-.02,.14),(.02,-.08,.17)],.0155,'hose',sub=6,sides=10); BH.lathe([(.0315,.004),(.0345,.007),(.0345,.014),(.0315,.017)],'aludull',24,R=rotm(90,0,0))
PARTS.update(dict(robot=(RB,1,.7),valve=(VL,0,.12),strut=(SU,0,0),strutc=(SC,0,0),eye=(EY,0,.25),eyeled=(EL,0,0),cutters=(CT,0,.1),winch=(WN,0,.2),hook=(HK,0,0),mast=(MS,0,.5),mastbase=(MB,1,.3),bhose=(BH,0,.1)))
EXTRA.update(dict(valve=VC.tolist(),struts=[p.tolist() for p in SP],sdir=[d.tolist() for d in SD],eye=[.30,1.42,.18],hook=[0,.505,-1.83]))
# =============== the stray supply lander's cargo: two fat tanks, a mast with a strobe, and a hose on a reel at the corner. In the truck's frame ===============
SU2=Mesh(); D45=np.array([.7071,0,.7071])
for sx in (-1,1): SU2.lathe([(max(1e-6,.62*math.cos(t)),.62*math.sin(t)) for t in np.linspace(-np.pi/2,np.pi/2,22)],'gold',40,c=(sx*.70,2.06,0),smooth=70); [SU2.tube([(sx*.70+a*.60,1.34,b*.60),(sx*.70+a*.44,1.80,b*.44)],.022,'aludull',sides=8) for a in(-.7,.7) for b in(-.7,.7)]; SU2.lathe([(.625,-.014),(.640,-.010),(.640,.010),(.625,.014)],'aludull',44,c=(sx*.70,2.06,0))
for sz in (-1,1): SU2.lathe([(max(1e-6,.36*math.cos(t)),.36*math.sin(t)) for t in np.linspace(-np.pi/2,np.pi/2,16)],'silver',30,c=(0,1.78,sz*.92),smooth=70)
SU2.cyl((0,1.34,0),(0,4.30,0),.028,'white',14); SU2.lathe([(.05,4.28),(.075,4.30),(.075,4.36),(.05,4.40)],'aludull',20); SU2.lathe([(.055,4.40),(.055,4.50),(.03,4.55),(0,4.56)],'lens',18); [SU2.tube([(0,3.6,0),(a,1.36,b)],.004,'steel',sides=5) for a,b in((1.3,1.3),(-1.3,1.3),(1.3,-1.3),(-1.3,-1.3))]
SU2.tube([(.70,1.46,.10),(.80,1.42,.60),D45*1.55+[0,1.42,0],D45*2.28+[0,1.30,0]],.026,'steel',sub=6,sides=10); RC=D45*2.42+[0,1.12,0]; RR=rotm(0,45,0)
for e in (-1,1): SU2.tube([D45*1.35+np.array([e*.13,1.34,-e*.13]),D45*2.42+np.array([e*.17,1.12,-e*.17])],.020,'aludull',sides=8)
T90=RR@rotm(0,0,90); [SU2.lathe([(.05,-.006),(.31,-.006),(.325,0),(.31,.006),(.05,.006)],'graypaint',40,c=RC+RR@np.array([e*.125,0,0]),R=T90) for e in(-1,1)]; SU2.cyl(RC+RR@np.array([-.16,0,0]),RC+RR@np.array([.16,0,0]),.035,'steel',14)
for lay,n in((.155,7),(.195,7),(.235,6)):
    for k in range(n): SU2.lathe([(lay-.017,-.012),(lay,-.018),(lay+.018,0),(lay,.018),(lay-.017,.012)],'hose',34,c=RC+RR@np.array([-.102+(k+.5*(n==6))*.034,0,0]),R=T90)
SU2.box(RC+RR@np.array([0,.36,-.02]),(.30,.10,.016),'orange',b=.004,R=RR); SU2.box(RC+RR@np.array([0,.36,-.009]),(.22,.05,.006),'black',b=.002,R=RR); SU2.box(np.array([-.70,2.06,.632]),(.36,.22,.006),'white',b=.003); SU2.box(np.array([-.70,2.06,.637]),(.28,.06,.004),'orange',b=.002)
# the coupling at the end of the hose. Held like a flashlight, business end along -Z
NZ=Mesh(); NZ.lathe([(0,-.215),(.026,-.215),(.030,-.208),(.030,-.170),(.052,-.166),(.056,-.158),(.056,-.112),(.052,-.104),(.034,-.098),(.030,-.070),(.0235,-.064),(.0235,.058),(.030,.064),(.030,.085),(0,.085)],'orange',30,R=rotm(90,0,0)@rotm(0,0,0),smooth=34); NZ.lathe([(.0242,-.060),(.0262,-.056),(.0262,.050),(.0242,.054)],'rubber',26,R=rotm(90,0,0)); [NZ.box((.0565*math.cos(t),.0565*math.sin(t),-.135),(.008,.008,.044),'orange',b=.002,R=rotm(0,0,math.degrees(t))) for t in np.linspace(0,2*np.pi,11)[:-1]]
NZ.tube([(0,0,.080),(0,-.02,.15),(.01,-.09,.22),(.01,-.18,.25)],.024,'hose',sub=6,sides=12); NZ.tube([(.030,0,.074),(.070,0,.05),(.074,0,-.02),(.054,0,-.10)],.006,'steel',sub=5,sides=8)
# where it goes on the chair, low on the left. Faces -X
PT=Mesh(); PC2=np.array([-1.075,.205,-.62]); RX=rotm(0,0,90); PT.box(PC2+[.03,0,0],(.024,.24,.24),'aludull',b=.006,sub=.06); PT.lathe([(.036,0),(.064,0),(.066,.006),(.066,.034),(.058,.040),(.040,.040),(.036,.034)],'orange',30,c=PC2+[.018,0,0],R=RX); PT.lathe([(0,.010),(.037,.010)],'black',24,c=PC2+[.018,0,0],R=RX); [bolt(PT,PC2+[.018,sy*.10,sz*.10],n=(-1,0,0),r=.008) for sy in(-1,1) for sz in(-1,1)]; PT.tube([PC2+[.04,0,0],PC2+[.20,-.02,.06],PC2+[.36,-.20,.16]],.020,'steel',sub=5,sides=10); PT.box(PC2+[.016,.098,0],(.004,.026,.13),'orange',b=.001)
PARTS.update(dict(supply=(SU2,0,1.0),nozzle=(NZ,0,.12),port=(PT,0,.2))); EXTRA.update(dict(reel=RC.tolist(),port=(PC2+[-.022,0,0]).tolist(),beacon=[0,4.48,0]))
if __name__=='__main__': pack(ROOT+'/public/data/mission.bin',build(),extra=EXTRA)
