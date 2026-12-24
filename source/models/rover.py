import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import sys; sys.path.insert(0,ROOT+'/models')
from geo import *
rng=np.random.default_rng(7)
WB,TR,WR=1.15,0.915,0.409
C=Mesh(); PAN=Mesh(); 
# ---------------- frame ----------------
def rail(pts,r=.026,mat='alu',s=8,**k): C.tube(pts,r,mat,sides=s,**k)
for x in (-.47,.47):
    rail([(x,.50,-1.42),(x,.47,-1.30),(x,.455,-.80),(x,.455,.80),(x,.47,1.30),(x,.50,1.46)],.027,sub=4)
    rail([(x*.98,.40,-.74),(x*.98,.40,.74)],.018)
    for z in np.linspace(-.72,.72,7): rail([(x*.985,.40,z),(x*.985,.455,z)],.011,s=6)
for z in (-1.42,-1.15,-.78,-.30,.16,.78,1.15,1.46): rail([(-.47,.50 if abs(z)>1.3 else .458,z),(.47,.50 if abs(z)>1.3 else .458,z)],.022)
for z0,z1 in ((-1.40,-.80),(.80,1.42)):
    rail([(-.46,.46,z0),(.46,.46,z1)],.013,s=6); rail([(.46,.46,z0),(-.46,.46,z1)],.013,s=6)
# weld collars
for x in (-.47,.47):
    for z in (-1.15,-.78,.78,1.15): C.cyl((x-.036*np.sign(x),.458,z),(x+.036*np.sign(x),.458,z),.036,'aludull',12)
# floor pans with beaded ribs
for sx in (-1,1):
    C.box((sx*.235,.462,-.28),(.44,.008,1.0),'aludull',b=.003,sub=.12)
    for k in range(9): C.box((sx*.235,.468,-.72+k*.11),(.38,.007,.022),'aludull',b=.0035,sub=.12)
C.box((0,.425,.45),(.90,.05,.62),'aludull',b=.012,sub=.12)
# ---------------- foot rests ----------------
for sx in (-1,1):
    x=sx*.40; C.tube([(x-.17,.47,-.70),(x-.17,.56,-.80),(x+.17,.56,-.80),(x+.17,.47,-.70)],.012,'alu',sides=8,sub=3); C.box((x,.555,-.79),(.32,.012,.12),'aludull',b=.005,R=rotm(38,0,0),sub=.08)
    for k in range(5): C.box((x-.12+k*.06,.563,-.785),(.012,.014,.11),'aludull',b=.004,R=rotm(38,0,0))
# ---------------- seats ----------------
def seat(x):
    w=.235; y=.79
    C.tube([(x-w,y,-.10),(x+w,y,-.10),(x+w,y-.015,.34),(x+w*.98,y+.10,.41),(x+w*.94,y+.50,.50),(x-w*.94,y+.50,.50),(x-w*.98,y+.10,.41),(x-w,y-.015,.34)],.0135,'alu',sides=10,closed=True,sub=5)
    for sx in (-1,1):
        C.tube([(x+sx*w,y,-.06),(x+sx*(w-.01),.47,-.16)],.011,'alu'); C.tube([(x+sx*w,y,.28),(x+sx*(w-.01),.47,.32)],.011,'alu'); C.tube([(x+sx*w,.62,-.11),(x+sx*w,.62,.31)],.008,'alu',sides=6); C.tube([(x+sx*w*.97,y+.30,.455),(x+sx*w,.60,.62),(x+sx*w,.47,.66)],.010,'alu',sub=3)
    # webbing: interlaced straps with a little sag
    def strap(P0,P1,n,wd,ph,axis):
        t=np.linspace(0,1,15); a=np.outer(1-t,P0)+np.outer(t,P1); sag=np.sin(np.pi*t)*n; a=a+np.outer(sag,[0,-1,0]) ; off=np.outer(np.cos(t*np.pi*8+ph)*.0022,[0,1,0] if axis=='h' else [0,.2,1]); a=a+off; s=np.asarray([0,0,wd/2] if axis=='x' else [wd/2,0,0],float); return np.stack([a-s,a+s],1)
    for k in range(8): C.grid(strap((x-w,y+.004,-.075+k*.052),(x+w,y+.004,-.075+k*.052),.018,.046,k*math.pi,'x'),'web',two=True)
    for k in range(8): C.grid(strap((x-.182+k*.052,y+.004,-.10),(x-.182+k*.052,y-.008,.335),.018,.046,k*math.pi+1.57,'z'),'web',two=True)
    for k in range(7):
        yy=y+.12+k*.056; zz=.412+(k*.056)*.225; t=np.linspace(0,1,13); a=np.stack([x-w*.96+2*w*.96*t,np.full(13,yy),zz+.016*np.sin(np.pi*t)+.0022*np.cos(t*np.pi*8+k*np.pi)],1); C.grid(np.stack([a-[0,.023,.005],a+[0,.023,.005]],1),'web',two=True)
    for k in range(8):
        t=np.linspace(0,1,13); xx=x-.182+k*.052; a=np.stack([np.full(13,xx),y+.09+.41*t,.408+.41*t*.22+.016*np.sin(np.pi*t)+.0022*np.cos(t*np.pi*7+k*np.pi+1.57)],1); C.grid(np.stack([a-[.023,0,0],a+[.023,0,0]],1),'web',two=True)
    # belt
    t=np.linspace(0,1,17)
for x in (-.40,.40): seat(x)
# stowage bags under the seats
def bag(c,s,mat='beta',lumps=.012,seed=0):
    r=np.random.default_rng(seed); n=9; h=np.asarray(s)/2; U=np.linspace(-1,1,n)
    m=Mesh(); m.box((0,0,0),s,mat,b=min(s)*.24,sub=.035,seg=4); v=m.v[0]; ph=r.uniform(0,6,12); d=norm(v); f=np.sin(v[:,0]*38+ph[0])*np.sin(v[:,1]*31+ph[1])+.7*np.sin(v[:,2]*44+v[:,0]*21+ph[2])+.6*np.sin(v[:,1]*63+v[:,2]*37+ph[3]); m.v[0]=v+d*(f*lumps*.4)[:,None]; m.sm[0][:]=80; C.merge(m,t=c)
bag((-.40,.62,.08),(.38,.26,.34),'beta',.013,1); bag((.40,.62,.08),(.38,.26,.34),'beta',.013,2)
for sx in (-1,1): C.box((sx*.40,.70,-.096),(.10,.03,.012),'web',b=.004); C.box((sx*.40+.10,.63,-.098),(.03,.16,.006),'web',b=.002); C.box((sx*.40-.10,.63,-.098),(.03,.16,.006),'web',b=.002)
# ---------------- arm rest and controller ----------------
C.box((0,.60,.05),(.085,.28,.10),'aludull',b=.008,sub=.06); C.tube([(0,.70,.05),(0,.80,.10)],.020,'alu'); C.box((0,.845,.17),(.105,.045,.30),'black',b=.018,sub=.05,seg=4)
C.box((0,.80,-.13),(.12,.095,.15),'graypaint',b=.010,sub=.05,seg=3); C.lathe([(0,.0),(.043,0),(.041,.012),(.034,.017),(.036,.024),(.028,.029),(.030,.036),(.021,.041),(.0,.043)],'rubber',20,c=(0,.846,-.13))
for sx in (-1,1): C.cyl((sx*.045,.848,-.185),(sx*.045,.852,-.185),.006,'steel',8)
# ---------------- console ----------------
CC=np.array([0,1.045,-.565]); CR=rotm(-28,0,0) # leans back toward the crew
def con(p): return (np.asarray(p,float)@CR.T)+CC
CW,CH,CD=.46,.37,.115
C.box(CC-CR@np.array([0,0,CD/2+.004]),(CW,CH,CD),'graypaint',b=.012,R=CR,sub=.06,seg=3)
C.tube([con((0,-.16,-.07)),(0,.70,-.60),(0,.46,-.62)],.030,'alu',sub=4,sides=10); C.tube([con((-.12,-.15,-.08)),(-.16,.66,-.66),(-.20,.46,-.70)],.013,'alu',sub=3); C.tube([con((.12,-.15,-.08)),(.16,.66,-.66),(.20,.46,-.70)],.013,'alu',sub=3)
for sx in (-1,1): C.tube([con((sx*(CW/2+.005),-.12,-.05)),con((sx*(CW/2+.045),-.10,-.03)),con((sx*(CW/2+.045),.14,-.03)),con((sx*(CW/2+.005),.16,-.05))],.0085,'alu',sub=5)
# face plate carries its own texture; bezels, toggles and guards are real geometry
fx=lambda u,v:np.array([(u-.5)*(CW-.02),(v-.5)*(CH-.02),.0])
P=[[con(fx(u,v)+[0,0,.0012]) for v in (0,1)] for u in (0,1)]; PAN.grid(P,'panel',smooth=20,uv=[(0,0),(0,1),(1,0),(1,1)])
def bezel(u,v,r,d=.010,mat='black'):
    m=Mesh(); m.lathe([(r*1.0,0),(r*1.16,0),(r*1.18,d*.6),(r*1.10,d),(r*1.02,d*.9),(r*.985,.001)],mat,36,R=rotm(90,0,0),smooth=35); C.merge(m,R=CR,t=con(fx(u,v)+[0,0,.001]))
DIAL=dict(head=(.215,.775,.056),speed=(.785,.775,.056),amph=(.125,.435,.034),volt=(.375,.435,.034),batt=(.625,.435,.034),motor=(.875,.435,.034))
for k,(u,v,r) in DIAL.items(): bezel(u,v,r)
def tog(u,v,up=1,guard=True,mat='steel'):
    m=Mesh(); m.lathe([(.0075,0),(.0075,.003),(.0055,.004),(.0055,.0055),(.0,.0055)],'steel',10,R=rotm(90,0,0)); a=math.radians(24*up); d=np.array([0,math.sin(a),math.cos(a)]); m.tube([(0,0,.004),d*.012+[0,0,.004],d*.023+[0,0,.004]],[.0018,.0024,.0034],mat,sides=8)
    if guard:
        for sx in (-1,1): m.tube([(sx*.0125,-.014,0),(sx*.0125,-.013,.017),(sx*.0125,.013,.017),(sx*.0125,.014,0)],.0011,'steel',sides=5,sub=3)
    C.merge(m,R=CR,t=con(fx(u,v)+[0,0,.001]))
def brk(u,v,inn=True): m=Mesh(); m.lathe([(.006,0),(.006,.002),(.0042,.0025),(.0042,.007 if inn else .012),(.0,.0075 if inn else .0125)],'black',10,R=rotm(90,0,0)); C.merge(m,R=CR,t=con(fx(u,v)+[0,0,.001]))
for i,u in enumerate((.09,.17)): tog(u,.225)
for i,u in enumerate((.31,.39,.47,.55)): tog(u,.225,1 if i<3 else 1)
for u in (.67,.75,.83,.91): tog(u,.225,-1)
for u in np.linspace(.07,.93,14): brk(u,.085,inn=(int(u*100)%5!=0))
for u,v in ((.03,.03),(.97,.03),(.03,.97),(.97,.97),(.5,.6),(.03,.55),(.97,.55)): m=Mesh(); m.lathe([(.0045,0),(.0045,.0012),(.0,.0018)],'steel',8,R=rotm(90,0,0)); C.merge(m,R=CR,t=con(fx(u,v)+[0,0,.001]))
tog(.50,.965-.36+.03,1,False)
# drum windows
for v in (.885,.775,.665): m=Mesh(); m.box((0,0,.003),(.082,.026,.007),'black',b=.002); C.merge(m,R=CR,t=con(fx(.5,v)))
# sun shadow device and its fold-up plate
m=Mesh(); m.box((0,.022,0),(.115,.044,.004),'white',b=.0015); m.cyl((0,.012,.0),(0,.012,.034),.0014,'black',6); m.box((0,0,.004),(.12,.008,.02),'aludull',b=.002); C.merge(m,R=CR@rotm(20,0,0),t=con((0,CH/2+.008,-.03)))
# attitude indicator on the left flank
m=Mesh(); m.box((0,0,0),(.03,.085,.085),'graypaint',b=.006,seg=3); m.lathe([(.034,0),(.038,0),(.038,.007),(.034,.008),(.033,.001)],'black',28,R=rotm(0,0,90),c=(-.0145,0,0)); C.merge(m,R=CR,t=con((-CW/2-.055,.115,-.045)))
# jury-rigged dusk gauge: bracket, can, tape
DG=np.array([-.150,CH/2+.062,-.018]); DGR=CR@rotm(6,-16,0)
m=Mesh(); m.lathe([(0,-.032),(.040,-.032),(.046,-.026),(.046,0),(.049,.0),(.050,.006),(.045,.008),(.043,.0015)],'steel',36,R=rotm(90,0,0),smooth=35); C.merge(m,R=DGR,t=con(DG))
C.tube([con(DG+[0,-.045,-.02]),con((-.15,CH/2-.02,-.03))],.006,'alu'); C.tube([con(DG+[.02,-.04,-.02]),con((-.12,CH/2-.01,-.03))],.004,'alu')
def tapeband(c,R,rad,w,a0,a1,mat='tape'):
    a=np.radians(np.linspace(a0,a1,22)); rr=rad+.0012*np.sin(a*9); P=np.stack([np.stack([rr*np.cos(a),rr*np.sin(a),np.full(22,z)+.0015*np.sin(a*5)],1) for z in (-w/2,0,w/2)]); m=Mesh(); m.grid(P,mat,two=True); C.merge(m,R=R,t=c)
tapeband(con(DG+[0,0,-.016]),DGR,.0478,.020,-200,60); 
C.tube([con(DG+[0,-.02,-.032]),con((-.16,.10,-.13)),con((-.10,-.05,-.135)),(-.05,.80,-.66)],.0035,'red',sub=6,sides=6); C.tube([con(DG+[.01,-.02,-.032]),con((-.15,.09,-.135)),con((-.09,-.05,-.14)),(-.04,.80,-.665)],.0035,'black',sub=6,sides=6)
# grab handles each side of the console
for sx in (-1,1): C.tube([(sx*.225,.90,-.56),(sx*.275,.91,-.535),(sx*.292,.97,-.50),(sx*.290,1.10,-.45),(sx*.272,1.15,-.435),(sx*.225,1.155,-.45)],.0115,'alu',sub=5,sides=10); C.tube([(sx*.2925,.985,-.494),(sx*.290,1.09,-.454)],.0150,'black',sides=10)
# ---------------- nose: batteries, electronics, foil ----------------
def blanket(c,s,mat,seed,amp=.010,R=None):
    m=Mesh(); m.box((0,0,0),s,mat,b=min(s)*.20,sub=.026,seg=3); v=m.v[0]; r=np.random.default_rng(seed); f=np.zeros(len(v))
    for k in range(9): d=r.normal(size=3); d/=np.linalg.norm(d); q=v@d*r.uniform(22,70)+r.uniform(0,6); f+=(np.abs(np.sin(q))**.6-.6)/(1+k*.25)
    m.v[0]=v+norm(v/np.asarray(s))*(f*amp*.42)[:,None]; m.sm[0][:]=24; C.merge(m,R=R,t=c)
blanket((-.23,.62,-1.05),(.36,.24,.34),'silver',11); blanket((.23,.62,-1.05),(.36,.24,.34),'silver',12); blanket((0,.60,-.80),(.52,.16,.13),'gold',13,.008)
C.box((0,.748,-1.05),(.80,.006,.40),'white',b=.002,sub=.1); 
for sx in (-1,1):
    for k in range(6): C.box((sx*.20,.752,-1.20+k*.06),(.30,.004,.045),'silver',b=.0015)
# LCRU on its posts
for sx in (-1,1):
    for z in (-1.50,-1.26): C.tube([(sx*.24,.50,z*.98),(sx*.24,.70,z)],.011,'alu')
blanket((0,.80,-1.38),(.56,.17,.27),'gold',14,.007); C.box((0,.892,-1.38),(.44,.006,.20),'silver',b=.002,sub=.08); C.box((.17,.905,-1.32),(.10,.03,.06),'black',b=.005); C.box((-.05,.80,-1.238),(.26,.12,.012),'graypaint',b=.003,sub=.08)
for k in range(5): C.cyl((-.14+k*.045,.83,-1.232),(-.14+k*.045,.83,-1.222),.010,'steel',12)
C.box((0,.905,-1.40),(.08,.03,.05),'blue',b=.005)
# TV camera, right front
C.cyl((.43,.50,-1.40),(.43,.98,-1.42),.014,'alu',12); C.box((.43,.99,-1.42),(.10,.05,.10),'aludull',b=.010,sub=.05,seg=3); C.cyl((.43,1.01,-1.42),(.43,1.06,-1.42),.030,'black',16); m=Mesh(); m.box((0,0,0),(.13,.13,.27),'gold',b=.010,sub=.05,seg=3); m.box((0,.070,.0),(.132,.008,.27),'silver',b=.002); m.cyl((0,0,-.13),(0,0,-.225),.040,'black',20); m.cyl((0,0,-.225),(0,0,-.232),.034,'lens',20); m.box((.0,-.075,0),(.08,.03,.14),'graypaint',b=.005); m.box((0,.098,-.15),(.14,.004,.11),'white',b=.001); C.merge(m,R=rotm(-6,14,0),t=(.43,1.14,-1.42))
# lamp bar
C.tube([(-.46,.55,-1.47),(-.44,.64,-1.55),(.44,.64,-1.55),(.46,.55,-1.47)],.016,'black',sub=4,sides=10)
LAMPS=[(-.33,.715,-1.56),(-.115,.715,-1.575),(.115,.715,-1.575),(.33,.715,-1.56)]
for i,(x,y,z) in enumerate(LAMPS):
    m=Mesh(); m.lathe([(0,.075),(.030,.074),(.062,.050),(.082,.012),(.088,0),(.092,-.004),(.092,-.016),(.084,-.017)],'black' if i%3 else 'white',28,R=rotm(90,0,0),smooth=40); m.lathe([(0,-.020),(.05,-.017),(.084,-.012)],'lens',28,R=rotm(90,0,0)); m.cyl((0,-.05,.02),(0,-.095,.02),.010,'steel',8); C.merge(m,R=rotm(-4,-x*18,0),t=(x,y,z))
# low-gain antenna and mast foot of the big dish
C.cyl((.20,1.20,-.50),(.20,1.34,-.505),.010,'alu',10); C.cyl((.20,1.34,-.505),(.20,1.48,-.51),.021,'white',16); C.cyl((.20,1.48,-.51),(.20,1.493,-.51),.016,'aludull',12)
C.cyl((-.80,.50,-1.70),(-.80,.86,-1.70),.020,'aludull',14); C.box((-.80,.565,-1.70),(.07,.08,.07),'aludull',b=.008); C.tube([(-.44,.50,-1.34),(-.56,.53,-1.55),(-.80,.565,-1.70)],.018,'alu',sub=4,sides=10); C.tube([(-.45,.625,-1.53),(-.80,.76,-1.70)],.010,'alu',sides=8)
# ---------------- cables ----------------
def cable(pts,r,mat='black',seed=0,sub=6):
    p=np.asarray(pts,float); C.tube(p,r,mat,sides=6,sub=sub)
cable([(0,.80,-1.24),(.06,.66,-1.18),(.10,.52,-1.0),(.12,.50,-.8),(.05,.56,-.66),con((.05,-.17,-.09))],.008,'black'); cable([(-.10,.80,-1.24),(-.30,.72,-1.30),(-.44,.56,-1.40),(-.60,.565,-1.59),(-.765,.61,-1.69),(-.775,.80,-1.70),(-.782,.98,-1.70)],.006,'white'); cable([(.10,.82,-1.24),(.30,.78,-1.30),(.42,.70,-1.36),(.455,.85,-1.40),(.44,1.0,-1.38),(.44,1.10,-1.30)],.006,'white'); cable([(.02,.50,-.60),(.06,.50,-.30),(.07,.55,-.06),(.03,.74,-.05)],.007,'black'); cable([con((-.08,-.17,-.08)),(-.12,.62,-.62),(-.20,.50,-.70),(-.38,.485,-.80),(-.44,.49,-1.0)],.007,'rubber'); cable([con((.09,-.17,-.08)),(.13,.60,-.64),(.22,.50,-.72),(.38,.485,-.80),(.44,.49,-1.0)],.007,'rubber')
cable([(.20,1.33,-.52),(.215,1.18,-.60),(.18,.95,-.70),(.10,.78,-.70)],.0045,'white')
# ---------------- rear: tool pallet ----------------
for sx in (-1,1): C.tube([(sx*.45,.50,1.12),(sx*.45,1.04,1.14),(sx*.42,1.10,1.15)],.014,'alu',sub=2)
C.tube([(-.42,1.10,1.15),(.42,1.10,1.15)],.014,'alu'); C.tube([(-.45,.80,1.13),(.45,.80,1.13)],.012,'alu'); C.box((0,.80,1.19),(.84,.56,.02),'aludull',b=.004,sub=.10)
for k,(x,h) in enumerate(((-.36,.62),(-.29,.70),(.30,.66),(.37,.58))): C.tube([(x,.60,1.235),(x+.005,.60+h,1.24)],.011,'alu',sides=8); C.box((x+.002,.60+h*.55,1.24),(.03,.05,.03),'graypaint',b=.004)
C.tube([(-.29,1.28,1.24),(-.29,1.34,1.24),(-.33,1.38,1.24)],.008,'steel',sub=3); 
for k in range(6): C.tube([(-.365+k*.018,.60,1.235),(-.375+k*.022,.50,1.25)],.0035,'steel',sides=5)
bag((-.08,.86,1.27),(.24,.34,.12),'beta',.012,5); bag((.17,.84,1.26),(.17,.28,.10),'betaflat',.010,6); bag((0,.60,1.24),(.60,.16,.12),'beta',.012,7)
C.box((-.08,.90,1.334),(.12,.07,.004),'orange',b=.001)
blanket((0,.62,.98),(.70,.20,.24),'silver',21,.008); C.box((-.20,.58,.66),(.36,.20,.28),'graypaint',b=.012,sub=.08,seg=3); C.box((.22,.57,.66),(.34,.18,.28),'white',b=.012,sub=.08,seg=3)
C.cyl((.43,.60,1.10),(.43,.80,1.10),.016,'black',10)
C.box((.0,1.0,1.21),(.5,.10,.004),'stripe',b=.001)
# ---------------- moving parts ----------------
W=Mesh(); WM=Mesh()
prof=[(.300,-.092),(.330,-.108),(.366,-.115),(.395,-.105),(.408,-.070),(.409,0),(.408,.070),(.395,.105),(.366,.115),(.330,.108),(.300,.092)]
RX=np.array([[0,1,0],[1,0,0],[0,0,-1.]]).T # revolve about X
seg=56; an=np.linspace(0,2*np.pi,seg+1); pl=np.r_[0,np.cumsum(np.hypot(*np.diff(np.asarray(prof),axis=0).T))]
G=np.array([[(h,r*math.cos(a),r*math.sin(a)) for r,h in prof] for a in an]); UV=np.array([[(a/(2*np.pi)*64,l/pl[-1]*12) for l in pl] for a in an]).reshape(-1,2); WM.grid(G,'steel',uv=UV,smooth=80)
for k in range(34):
    a=k/34*2*np.pi
    for sg in (-1,1):
        q=[]; 
        for t in np.linspace(0,1,4):
            x=sg*(.004+.098*t); aa=a+.055*(1-t)*1.0; rr=.4125-(.0085 if t>.9 else 0)
            q.append([(x,(rr)*math.cos(aa-d),(rr)*math.sin(aa-d)) for d in (-.0295,.0295)])
        W.shell(np.array(q) if sg<0 else np.array(q)[:,::-1],.0035,'titan',smooth=25)
W.lathe([(.318,-.085),(.324,-.08),(.324,.08),(.318,.085),(.314,.08),(.314,-.08),(.318,-.085)],'titan',40,R=RX,smooth=30)
for k in range(20):
    a=k/20*2*np.pi; W.tube([(0,.262*math.cos(a),.262*math.sin(a)),(.0,.316*math.cos(a+.06),.316*math.sin(a+.06))],.006,'titan',sides=5)
W.lathe([(0,.070),(.050,.072),(.060,.060),(.110,.052),(.150,.066),(.200,.050),(.262,.062),(.296,.094),(.306,.095),(.306,.086),(.270,.052),(.200,.036),(.10,.036),(0,.036)],'alu',48,R=RX,smooth=32)
W.lathe([(.262,-.090),(.306,-.095),(.306,-.086),(.262,-.080)],'alu',40,R=RX,smooth=32)
for k in range(10): a=k/10*2*np.pi; W.cyl((.060,.085*math.cos(a),.085*math.sin(a)),(.070,.085*math.cos(a),.085*math.sin(a)),.007,'steel',6)
W.cyl((.066,0,0),(.082,0,0),.030,'gold',16)
MOT=Mesh(); MOT.cyl((-.02,0,0),(-.215,0,0),.098,'black',28); MOT.cyl((-.06,0,0),(-.075,0,0),.112,'aludull',28); MOT.cyl((-.215,0,0),(-.25,0,0),.055,'aludull',16); MOT.box((-.14,.10,0),(.10,.035,.08),'silver',b=.006); MOT.tube([(-.18,.09,0),(-.18,.20,0),(-.14,.24,0)],.014,'alu',sub=2)
def fender(patched):
    F=Mesh(); a=np.radians(np.linspace(-80,80,22)); xs=np.linspace(-.150,.165,9); P=np.array([[(x,(.475+.012*math.cos(x*9)-.020*(abs(x)/.16)**4)*math.cos(q),-(.475+.012*math.cos(x*9)-.020*(abs(x)/.16)**4)*math.sin(q)) for x in xs] for q in a]); F.shell(P[:,::-1],.004,'fender',smooth=60)
    for q in np.radians((-40,10,60)): F.tube([(x,(.471-.02*(abs(x)/.16)**4)*math.cos(q),-(.471-.02*(abs(x)/.16)**4)*math.sin(q)) for x in np.linspace(-.14,.155,7)],.006,'aludull',sides=6)
    F.tube([(-.10,.46,0),(-.12,.30,0),(-.13,.12,0)],.010,'alu',sides=6)
    if patched:
        a=np.radians(np.linspace(-96,-52,10)); P=np.array([[(x+.004*math.sin(q*20+i),(.482+.008*math.sin(x*30+q*6))*math.cos(q),-(.482+.008*math.sin(x*30+q*6))*math.sin(q)) for i,x in enumerate(np.linspace(-.165,.175,9))] for q in a]); F.shell(P[:,::-1],.0015,'paper',smooth=50)
        for x in (-.12,.13): F.shell(np.array([[(x+d,.4875*math.cos(q),-.4875*math.sin(q)) for d in (.024,-.024)] for q in np.radians(np.linspace(-84,-44,9))]),.001,'tape')
        F.shell(np.array([[(x,.4868*math.cos(q),-.4868*math.sin(q)) for q in np.radians((-56,-62))] for x in np.linspace(-.16,.17,9)])[::-1],.001,'tape')
    return F
ARM=Mesh() # right side, pivot at chassis: x from .47 to .80
for y,dy in ((0,0),(-.10,0)):
    for z in (-.11,.11): ARM.tube([(0,y,z),(.24,y+.01,z*.35),(.33,y+.01,0)],.013,'alu',sides=8,sub=3)
ARM.cyl((0,0,-.14),(0,0,.14),.021,'aludull',12); ARM.cyl((0,-.10,-.14),(0,-.10,.14),.021,'aludull',12); ARM.cyl((.03,-.09,.0),(.26,.02,0),.016,'black',10); ARM.cyl((.10,-.055,0),(.24,.012,0),.022,'steel',12); ARM.cyl((.33,-.12,0),(.33,.04,0),.020,'aludull',12)
H=Mesh(); H.tube([(0,0,0),(0,.06,0),(0,.085,0)],.0085,'steel',sides=12); H.tube([(-.062,.092,0),(-.05,.094,0),(.05,.094,0),(.062,.092,0)],[.011,.0145,.0145,.011],'black',sides=14,sub=3); H.box((0,.093,0),(.034,.036,.036),'graypaint',b=.006,seg=3); H.cyl((.0,.113,0),(0,.118,0),.006,'red',10)
N=Mesh(); N.box((0,.0,0),(.0022,.0022,.0012),'white',b=.0003); N.add([(-.0016,-.010,0),(.0016,-.010,0),(.0005,.040,0),(-.0005,.040,0),(-.0016,-.010,.0012),(.0016,-.010,.0012),(.0005,.040,.0012),(-.0005,.040,.0012)],[(4,5,6,7),(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'orange',smooth=10); N.lathe([(.0045,0),(.0045,.002),(0,.0025)],'black',12,R=rotm(90,0,0))
A=Mesh(); AM=Mesh() # high gain antenna, pivot at top of mast foot
A.cyl((0,0,0),(0,1.38,0),.015,'alu',12); A.cyl((0,1.32,0),(0,1.44,0),.024,'aludull',14); A.box((0,1.44,0),(.07,.05,.07),'graypaint',b=.008,seg=3); A.cyl((.03,1.27,0),(.10,1.22,.02),.006,'alu',6)
ed=np.array([-.13528,.54258,.82904]); ed/=np.linalg.norm(ed); xx=norm(np.cross([0,1,0],ed)); yy=np.cross(ed,xx); DR=np.stack([xx,yy,ed],1); DC=np.array([0,1.48,.02])
nr=16; rim=.485; dep=.13; f=lambda r:dep*(r/rim)**2
for k in range(nr): a=k/nr*2*np.pi; A.tube([DR@np.array([r*math.cos(a),r*math.sin(a),f(r)])+DC for r in np.linspace(.03,rim,7)],.0042,'gold',sides=5)
A.tube([DR@np.array([rim*math.cos(a),rim*math.sin(a),f(rim)])+DC for a in np.linspace(0,2*np.pi,48,endpoint=False)],.0035,'gold',sides=5,closed=True)
A.cyl(DC,DR@np.array([0,0,.30])+DC,.010,'alu',10); A.cyl(DR@np.array([0,0,.24])+DC,DR@np.array([0,0,.33])+DC,.028,'white',16); A.lathe([(0,0),(.055,0),(.055,.02),(.02,.05),(0,.05)],'aludull',20,R=DR@np.array([[1,0,0],[0,0,-1],[0,1,0.]]).T,c=DC); A.cyl(DR@np.array([.10,.12,.02])+DC,DR@np.array([.10,.12,.12])+DC,.016,'black',12)
a=np.linspace(0,2*np.pi,nr*2+1); R_=np.linspace(.05,rim,6); G=np.array([[DR@np.array([r*math.cos(q),r*math.sin(q),f(r)-.006*(math.cos(q*nr)*.5-.5)*-(r/rim)])+DC for r in R_] for q in a]); UV=np.array([[(r*math.cos(q)*26,r*math.sin(q)*26) for r in R_] for q in a]).reshape(-1,2); AM.grid(G,'gold',uv=UV,smooth=80)
FL=Mesh() # whip and pennant, pivot at whip foot
FL.tube([(0,0,0),(0,.6,0),(0,1.2,0),(0,1.75,0)],[.0055,.0045,.0032,.002],'white',sides=6,sub=6)
t=np.linspace(0,1,14); P=np.array([[(.004*math.sin(u*9)*u,1.70-.02*0-v*.20*(1-u)-.10*u,u*.36+.01*math.sin(v*5)) for v in np.linspace(0,1,7)] for u in t]); P[:,:,0]+=np.array([[.022*math.sin(u*7+v*1.5)*u for v in np.linspace(0,1,7)] for u in t]); FL.grid(P,'orange',two=True,smooth=80)
SM=Mesh() # low-poly caster is unnecessary: the full chassis is reused
if __name__=='__main__':
    wheels=[(sx*TR,WR,z) for z in (-WB,WB) for sx in (-1,1)]
    def wo(m): return [(W,None if x>0 else rotm(0,180,0),(x,y,z)) for x,y,z in wheels]
    occ=occluders([(C,None,None),(PAN,None,None),(H,None,(0,.885,-.13)),(A,None,(-.80,.86,-1.70))]+wo(W)+[(ARM,None,(.47,.46,-WB)),(ARM,None,(.47,.46,WB)),(ARM,rotm(0,180,0),(-.47,.46,-WB)),(ARM,rotm(0,180,0),(-.47,.46,WB))]+[(fender(False),None if x>0 else rotm(0,0,0),(x,y,z)) for x,y,z in wheels])
    g=Mesh(); g.grid([[(-3,-.0,-3),(-3,0,3)],[(3,0,-3),(3,0,3)]],'black'); V2,T2=occluders([(g,None,None)]); occ=(np.concatenate([occ[0],V2]),np.concatenate([occ[1],T2+len(occ[0])]))
    wocc=occluders([(W,None,None),(MOT,None,None)])
    con_=dict(c=CC.tolist(),r=CR.tolist(),w=CW,h=CH,dial={k:[*con(fx(u,v)+[0,0,.004]).tolist(),r] for k,(u,v,r) in DIAL.items()},drum=[con(fx(.5,v)+[0,0,.0072]).tolist() for v in (.885,.775,.665)],dusk=[*con(DG).tolist()],duskr=DGR.tolist(),att=con((-CW/2-.0715,.115,-.045)).tolist(),lamps=LAMPS,handle=[0,.885,-.13],hga=[-.80,.86,-1.70],flag=[.43,.80,1.10],arm=[.47,.46],wheel=[TR,WR,WB])
    pack(ROOT+'/public/data/rover.bin',dict(chassis=dict(mesh=C,occ=occ,maxd=1.0,aopow=.8,simp=(.45,.0022),shadow=(.16,.02),mid=(.33,.009)),panel=dict(mesh=PAN,occ=occ),wheel=dict(mesh=W,occ=wocc,maxd=.5,shadow=(.25,.05),mid=(.32,.009)),wheelmesh=dict(mesh=WM),motor=dict(mesh=MOT,occ=wocc,maxd=.4,mid=(.35,.008)),fender=dict(mesh=fender(False),occ=occluders([(fender(False),None,None),(W,None,None)]),maxd=.4,mid=(.5,.004)),fenderx=dict(mesh=fender(True),occ=occluders([(fender(True),None,None),(W,None,None)]),maxd=.4,mid=(.5,.004)),arm=dict(mesh=ARM,mid=(.35,.008)),handle=dict(mesh=H,occ=occ,aoff=(0,.885,-.13),maxd=.3),needle=dict(mesh=N),hga=dict(mesh=A,mid=(.45,.006)),hgamesh=dict(mesh=AM),flag=dict(mesh=FL)),extra=con_)
