import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import sys; sys.path.insert(0,ROOT+'/models')
from geo import *
import rover as RV
rng=np.random.default_rng(5)
def ground(y=0,r=6): g=Mesh(); g.grid([[(-r,y,-r),(-r,y,r)],[(r,y,-r),(r,y,r)]],'black'); return g
# =============== NASA lunar module, re-skinned ===============
P=np.fromfile('/tmp/lm.p','<f4').reshape(-1,3).astype(float)*1.4; I=np.fromfile('/tmp/lm.i','<u4').reshape(-1,3).astype(int); MT=np.fromfile('/tmp/lm.m','u1'); NO=np.fromfile('/tmp/lm.n','<f4').reshape(-1,3).astype(float); P[:,1]-=P[:,1].min()
mp={0:'gold',1:'aludull',2:'aludull',3:'black',4:'char',5:'graypaint',6:'kapton',7:'graypaint',8:'white',9:'white',10:'white',11:'gold'}
mats=np.array([MI[mp[int(k)]] for k in MT]); cy=P[I].mean(1)[:,1]; cr=np.hypot(P[I].mean(1)[:,0],P[I].mean(1)[:,2])
# alternate blankets on the descent stage: gold, amber, black like the flown vehicles
an=np.degrees(np.arctan2(P[I].mean(1)[:,0],P[I].mean(1)[:,2])); q=(MT==0)&(cr<2.9)&(cy>1.0); mats=np.where(q&((np.floor((an+180)/45)%4)==1),MI['kapton'],mats); mats=np.where(q&(cy<1.35),MI['char'],mats)
def lmpart(sel):
    F=I[sel]; m=mats[sel]; u,i=np.unique(F,return_inverse=True); M_=Mesh(); M_.add(P[u],i.reshape(-1,3),m,smooth=32); return M_
LM=lmpart(np.ones(len(I),bool)); TRK=lmpart((P[I].max(1)[:,1]<2.75)&(MT!=2)) 
# =============== escape flyer ===============
E=Mesh(); L=Mesh(); GL=Mesh()
RV.C=E # the seat helper draws into the rover chassis mesh; borrow it
for x in (-.40,.40): RV.seat.__globals__['C']=E; RV.seat(x)
def T(p,r=.020,mat='alu',s=8,sub=0): E.tube(p,r,mat,sides=s,sub=sub)
for z in (-.86,-.05,.72): T([(-.98,.44,z),(.98,.44,z)],.026)
for x in (-.98,-.33,.33,.98): T([(x,.44,-.86),(x,.44,.72)],.024)
for x in (-.98,.98):
    for z in (-.86,.72): T([(x,.44,z),(x*.55,-.10,z*.55)],.018); T([(x,.44,z),(x*.98,.10,z*.3)],.014)
for sx in (-1,1): E.box((sx*.40,.455,-.42),(.52,.012,.80),'aludull',b=.004,sub=.12); [E.box((sx*.40,.464,-.76+k*.10),(.46,.007,.020),'aludull',b=.003) for k in range(8)]
for sx in (-1,1):
    x=sx*.40; T([(x-.17,.47,-.72),(x-.17,.56,-.82),(x+.17,.56,-.82),(x+.17,.47,-.72)],.012,sub=3); E.box((x,.555,-.81),(.32,.012,.12),'aludull',b=.005,R=rotm(38,0,0),sub=.08)
TK=[(-.66,.03,-.52),(.66,.03,-.52),(-.66,.03,.46),(.66,.03,.46)]
for i,(x,y,z) in enumerate(TK):
    a=np.linspace(-90,90,19); E.lathe([(max(1e-7,.385*math.cos(math.radians(t))),.385*math.sin(math.radians(t))) for t in a],'gold' if i in(0,3) else 'silver',34,c=(x,y,z),smooth=70); E.lathe([(.388,-.020),(.402,-.014),(.402,.014),(.388,.020)],'aludull',34,c=(x,y,z)); E.cyl((x,y+.37,z),(x,y+.43,z),.045,'steel',14)
    for a_ in range(4): t=a_*np.pi/2+.4; T([(x+.402*math.cos(t),y,z+.402*math.sin(t)),(x+.33*math.cos(t),.43,z+.33*math.sin(t))],.009,s=6)
    E.tube([(x,y+.43,z),(x*.7,.40,z*.8),(x*.3,.20,z*.5),(0,.05,z*.12)],.014,'steel',sub=5,sides=8)
# engine
E.lathe([(.0,.16),(.13,.16),(.15,.12),(.15,.02),(.10,-.05),(.075,-.10),(.085,-.15),(.15,-.24),(.215,-.36),(.262,-.50),(.290,-.64),(.297,-.66),(.284,-.64),(.255,-.50),(.205,-.36),(.14,-.24),(.075,-.16),(.0,-.15)],'char',40,smooth=50); E.lathe([(.152,.09),(.17,.085),(.17,.055),(.152,.05)],'gold',30); 
for k in range(5): E.lathe([(.16+.034*k,-.255-.085*k),(.168+.034*k,-.26-.085*k),(.166+.034*k,-.272-.085*k)],'steel',36)
for k in range(4): t=k*np.pi/2+.78; T([(.14*math.cos(t),.14,.14*math.sin(t)),(.55*math.cos(t),.42,.55*math.sin(t))],.016)
E.cyl((-.20,.10,.10),(-.20,.30,.10),.05,'silver',16); E.cyl((.22,.12,-.08),(.22,.34,-.08),.06,'white',16)
RV.blanket.__globals__['C']=E; RV.blanket((0,.30,.36),(.44,.20,.40),'gold',51,.009); RV.blanket((0,.32,-.42),(.36,.18,.34),'silver',52,.008); E.box((0,.62,.50),(.62,.28,.14),'graypaint',b=.015,sub=.08,seg=3); E.box((0,.62,.574),(.50,.20,.006),'aludull',b=.002)
# thruster clusters on outriggers
for sx in (-1,1):
    for z in (-.80,.66):
        T([(sx*.98,.44,z),(sx*1.18,.62,z)],.014); E.box((sx*1.18,.64,z),(.09,.09,.09),'white',b=.012,seg=3)
        for d in ((sx,0,0),(0,1,0),(0,-1,0),(0,0,-1 if z<0 else 1)): d=np.array(d,float); c=np.array([sx*1.18,.64,z]); RR=np.stack([norm(np.cross(d,[.3,.5,.8])),d,np.cross(norm(np.cross(d,[.3,.5,.8])),d)],1); E.lathe([(.012,.045),(.016,.06),(.030,.10),(.034,.115),(.030,.112),(.012,.06)],'char',14,c=c,R=RR)
# strobe mast, whip, docking ring
E.cyl((.0,.44,.74),(.0,2.05,.80),.013,'alu',10); E.cyl((0,2.05,.80),(0,2.12,.80),.035,'white',18); E.cyl((0,2.12,.80),(0,2.19,.80),.028,'lens',18); E.cyl((0,2.19,.80),(0,2.20,.80),.032,'aludull',18)
E.lathe([(.20,0),(.235,.01),(.235,.05),(.21,.06),(.12,-.06),(.02,-.12),(0,-.12)],'aludull',36,c=(0,.62,-1.02),R=rotm(-90,0,0)); T([(-.18,.62,-1.0),(-.33,.45,-.86)],.014); T([(.18,.62,-1.0),(.33,.45,-.86)],.014); T([(0,.80,-1.0),(0,1.0,-.80),(0,.70,-.60),(0,.46,-.60)],.014,sub=4)
# pilot station on the left: stalk, attitude ball housing, clock, etched pane; hand controller between the seats
E.tube([(-.40,.46,-.70),(-.40,.80,-.68),(-.40,.96,-.64)],.017,'alu',sub=4,sides=10); PC=np.array([-.40,1.01,-.62]); PR=rotm(-30,0,0); E.box(PC,(.27,.15,.085),'graypaint',b=.014,R=PR,sub=.05,seg=3)
E.lathe([(.050,0),(.058,0),(.060,.006),(.054,.012),(.050,.011)],'black',34,c=PC+PR@np.array([-.055,0,.043]),R=PR@rotm(90,0,0)); E.lathe([(.034,0),(.040,0),(.041,.005),(.036,.009),(.034,.008)],'black',30,c=PC+PR@np.array([.065,.012,.043]),R=PR@rotm(90,0,0))
for k in range(3): E.cyl(PC+PR@np.array([.035+k*.03,-.052,.043]),PC+PR@np.array([.035+k*.03,-.052,.056]),.007,('red','steel','steel')[k],10)
W,HH=.40,.40; GC=np.array([-.40,1.47,-.70]); fr=[(-W/2,-HH/2),(-W/2,HH/2),(W/2,HH/2),(W/2,-HH/2)]; E.tube([GC+[x,y,0] for x,y in fr],.0075,'alu',closed=True,sides=8); E.tube([PC+[-.10,.06,-.03],GC+[-.17,-HH/2,0]],.008,'alu'); E.tube([PC+[.10,.06,-.03],GC+[.17,-HH/2,0]],.008,'alu')
GL.add([GC+[-W/2,-HH/2,0],GC+[W/2,-HH/2,0],GC+[W/2,HH/2,0],GC+[-W/2,HH/2,0]],[(0,1,2,3)],'white',uv=[(0,0),(1,0),(1,1),(0,1)])
E.box((0,.62,.0),(.10,.32,.14),'aludull',b=.010,sub=.07); E.box((0,.80,-.13),(.12,.095,.15),'graypaint',b=.010,sub=.05,seg=3); E.lathe([(0,.0),(.043,0),(.041,.012),(.034,.017),(.036,.024),(.028,.029),(.030,.036),(.021,.041),(.0,.043)],'rubber',20,c=(0,.846,-.13)); E.box((0,.845,.17),(.105,.045,.30),'black',b=.018,sub=.05,seg=4)
for sx in (-1,1): E.tube([(sx*.68,.46,-.30),(sx*.70,.95,-.32),(sx*.69,1.02,-.20),(sx*.68,.95,.05),(sx*.68,.46,.10)],.013,'alu',sub=5,sides=8)
# legs stay behind
for sx in (-1,1):
    for z in (-.86,.72):
        s=np.sign(z); f=np.array([sx*1.42,-.93,z+s*.52]); L.tube([(sx*.98,.40,z),f+[0,.05,0]],.030,'aludull',sides=10); L.tube([(sx*.55,-.08,z*.6),f+[-sx*.12,.16,-s*.10]],.018,'alu',sides=8); L.tube([(sx*.98,.40,z*.2),f+[-sx*.06,.22,-s*.14]],.016,'alu',sides=8); L.lathe([(0,.05),(.05,.05),(.07,.03),(.20,.02),(.24,.045),(.25,.045),(.21,.0),(0,-.005)],'gold',26,c=f)
L.box((0,-.90,0),(.9,.02,.9),'char',b=.006,sub=.2)
# =============== the convenience ===============
Z=Mesh(); w,d,h=1.12,1.16,2.12
for sx in (-1,1): Z.box((sx*w/2,h/2+.10,0),(.045,h,d),'plastic',b=.012,sub=.18); [Z.box((sx*(w/2+.028),h/2+.10,-.38+k*.19),(.018,h*.86,.055),'plastic',b=.006,sub=.4) for k in range(5)]
Z.box((0,h/2+.10,d/2),(w,h,.045),'plastic',b=.012,sub=.18); Z.box((0,.09,0),(w+.10,.18,d+.10),'graypaint',b=.02,sub=.2); 
for sx in (-1,1): Z.box((sx*(w/2-.07),h/2+.10,-d/2),(.16,h,.05),'plastic',b=.012,sub=.2)
Z.box((0,h+.02,-d/2),(w,.18,.05),'plastic',b=.012,sub=.2); a=np.linspace(-1,1,13); G=np.array([[(x*(w/2+.05),h+.11+.16*(1-x*x)*(1-.25*z*z),z*(d/2+.05)) for z in np.linspace(-1,1,9)] for x in a]); Z.shell(G,.025,'white')
Z.box((0,.40,.30),(1.02,.46,.52),'white',b=.03,sub=.12,seg=3); tt=np.linspace(0,2*np.pi,33)[:-1]; Z.tube([(.195*math.cos(t),.648,.27+.235*math.sin(t)) for t in tt],.030,'white',closed=True,sides=10); Z.lathe([(.16,0),(.15,-.04),(.0,-.05)],'black',28,c=(0,.655,.27)); R_=rotm(-78,0,0); Z.lathe([(0,0),(.20,0),(.215,.008),(.20,.022),(0,.03)],'white',30,c=(0,.86,.535),R=R_)
Z.lathe([(.018,-.055),(.055,-.055),(.055,.055),(.018,.055)],'white',22,c=(.40,.95,.10),R=rotm(0,0,90)); Z.tube([(.40,.95,.04),(.33,.95,.04),(.33,.95,.16),(.40,.95,.16)],.007,'steel',sides=6)
Z.tube([(-.42,.19,-.20),(-.47,.78,-.33)],.014,'wood',sides=8); Z.lathe([(.075,-.02),(.078,0),(.072,.03),(.045,.065),(.018,.08),(0,.08)],'red',22,c=(-.42,.20,-.20),R=rotm(8,0,5))
DR=Mesh(); DR.box((0,0,0),(.78,.045,1.92),'plastic',b=.012,sub=.2); DR.box((.28,.03,.0),(.05,.03,.16),'white',b=.01); DR.box((0,.028,-.55),(.34,.006,.22),'white',b=.003); Z.merge(DR,R=rotm(4,24,6),t=(.35,.10,-1.55))
# =============== depot clutter ===============
K=Mesh(); K.box((0,.26,0),(.90,.50,.60),'graypaint',b=.02,sub=.15,seg=3); K.box((0,.52,0),(.86,.03,.56),'aludull',b=.01,sub=.2); [K.box((x,.26,-.305),(.05,.48,.02),'aludull',b=.004) for x in (-.36,0,.36)]; K.box((.0,.36,-.312),(.30,.12,.006),'orange',b=.002); K.tube([(-.46,.30,-.1),(-.52,.34,-.06),(-.52,.34,.06),(-.46,.30,.1)],.010,'steel',sub=3,sides=6)
FP=Mesh(); FP.cyl((0,0,0),(0,2.35,0),.014,'alu',10); FP.cyl((0,2.30,0),(1.32,2.30,0),.008,'alu',8); FQ=Mesh(); u=np.linspace(0,1,26); v=np.linspace(0,1,12); G=np.array([[(.02+1.27*a,1.52+.78*b,.030*math.sin(a*17+b*2.2)*(1-.55*b)+.014*math.sin(a*41+b*5)) for b in v] for a in u]); FQ.grid(G,'white',two=True,uv=np.array([[(a,b) for b in v] for a in u]).reshape(-1,2),smooth=80)
WB=Mesh(); WB.cyl((0,0,0),(0,.95,0),.006,'white',6); WB.add([(0,.94,0),(.26,.86,.01),(0,.78,0)],[(0,1,2)],'orange'); WB.add([(0,.94,0),(.26,.86,.01),(0,.78,0)],[(2,1,0)],'orange'); WB.box((0,.62,0),(.05,.05,.004),'steel',b=.001)
# =============== command module and service module ===============
S=Mesh(); S.lathe([(0,3.35),(.20,3.33),(.42,3.20),(.62,2.86),(1.90,.42),(1.955,.30),(1.93,.16),(1.70,.02)],'silver',56,smooth=34); S.lathe([(1.955,.02),(1.955,-7.30),(1.70,-7.36),(.6,-7.38),(0,-7.38)],'aludull',56,smooth=30)
for k in range(6): t=k*np.pi/3+.3; S.box((1.965*math.cos(t),-3.6,1.965*math.sin(t)),(.02,6.9,.10),'silver',b=.004,R=rotm(0,-math.degrees(t),0))
S.lathe([(.35,-7.3),(.30,-7.7),(.42,-8.1),(.80,-8.9),(1.10,-9.8),(1.24,-10.4),(1.20,-10.4),(1.0,-9.7),(.70,-8.9),(.25,-7.8)],'char',44,smooth=50)
for k in range(4):
    t=k*np.pi/2+.35; c=np.array([2.05*math.cos(t),-.95,2.05*math.sin(t)]); S.box(c,(.18,.32,.32),'white',b=.02,R=rotm(0,-math.degrees(t),0)); 
    for dy,ds in ((1,0),(-1,0),(0,1),(0,-1)): d_=np.array([-math.sin(t)*ds,dy,math.cos(t)*ds]); S.cyl(c+d_*.12+[.12*math.cos(t),0,.12*math.sin(t)],c+d_*.34+[.12*math.cos(t),0,.12*math.sin(t)],.04,'char',10,r2=.08)
S.cyl((0,3.3,0),(0,3.75,0),.10,'aludull',18); S.tube([(0,3.7,0),(0,4.05,0)],.04,'steel'); S.tube([(1.7,-7.2,0),(2.6,-7.7,0)],.05,'alu'); 
for a,b in ((0,0),(1,0),(0,1),(1,1)): S.lathe([(0,0),(.30,.05),(.40,.13),(.39,.135),(.29,.06),(0,.012)],'white',26,c=(2.7,-7.85+a*.84-.42,b*.84-.42),R=rotm(0,0,-90))
for sx in (-1,1): S.box((sx*.62,1.75,.98),(.26,.34,.04),'black',b=.03,R=rotm(-28,sx*32,0))
if __name__=='__main__':
    g=ground(); occE=occluders([(E,None,None),(L,None,None),(ground(-.95),None,None)]); occL=occluders([(LM,None,None),(g,None,None)]); 
    pack(ROOT+'/public/data/props.bin',dict(lm=dict(mesh=LM,occ=occL,maxd=1.6,rays=64,simp=(.30,.010),mid=(.35,.03),shadow=(.07,.06)),truck=dict(mesh=TRK,occ=occluders([(TRK,None,None),(g,None,None)]),maxd=1.4,rays=64,simp=(.30,.010),mid=(.35,.03),shadow=(.07,.06)),less=dict(mesh=E,occ=occE,maxd=.8,simp=(.45,.0025),shadow=(.2,.03),mid=(.4,.008)),legs=dict(mesh=L,occ=occE,maxd=.6),pane=dict(mesh=GL),potty=dict(mesh=Z,occ=occluders([(Z,None,None),(ground(0,3),None,None)]),maxd=1.0,simp=(.5,.003)),crate=dict(mesh=K,occ=occluders([(K,None,None),(ground(0,3),None,None)]),maxd=.6),pole=dict(mesh=FP),flagq=dict(mesh=FQ),marker=dict(mesh=WB),csm=dict(mesh=S,occ=occluders([(S,None,None)]),maxd=1.2)),
      extra=dict(ball=(PC+PR@np.array([-.055,0,.040])).tolist(),clock=(PC+PR@np.array([.065,.012,.0445])).tolist(),pr=PR.tolist(),pane=GC.tolist(),strobe=[0,2.155,.80],handle=[0,.885,-.13],foot=-.95))
