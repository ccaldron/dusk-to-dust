import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
"""Inside Nightjar for the ride home: cone walls, five windows, main panel, breaker panels, couches, and a little Christmas.
Same frame as the rover and the flyer: the player's eye is at (-.40, 1.62, .02), the nose is toward -Z. Light from each window is baked per vertex."""
import sys; sys.path.insert(0,ROOT+'/models')
import geo; from geo import *
import cairocffi as cairo, ctypes
ROOT_=ROOT+'/'; rng=np.random.default_rng(7)
def newmat(n,*v): M[n]=v; NAMES.append(n); MI[n]=len(NAMES)-1
newmat('cream',(.50,.485,.42),.62,0,'grain',5); newmat('wall',(.36,.365,.345),.66,0,'grain',5); newmat('dkgray',(.10,.105,.11),.6,.1,'grain',7); newmat('yellow',(.80,.50,.02),.42,0,'grain',7); newmat('tex',(1,1,1),.55,0,'grain',6); newmat('velcro',(.03,.07,.20),.95,0,'cloth',12); newmat('green',(.015,.10,.03),.8,0,'cloth',14); newmat('tinsel',(.90,.91,.93),.16,1,'none',1); newmat('ball',(.62,.02,.03),.12,.35,'none',1); newmat('goldp',(.95,.66,.24),.16,1,'none',1); newmat('ribbon',(.55,.02,.03),.5,0,'weave',20); newmat('couch',(.33,.31,.25),.92,0,'weave',9); newmat('seal',(.03,.03,.033),.8,0,'grain',12); newmat('label',(.80,.79,.74),.7,0,'none',1)
XC,YC,Z0=.25,.72,.66; TA=math.atan2(1.42,2.19); SL=math.hypot(1.42,2.19); cT,sT=math.cos(TA),math.sin(TA)
def Rb(b,h=0.): return 1.92-1.42*(b/SL)-(.13+h)*cT
def W(az,b,h=0.): r=Rb(b,h); s=.36+2.19*(b/SL)-(.13+h)*sT; return np.array([XC+r*math.sin(az),YC+r*math.cos(az),Z0-s])
def Wn(az): return -np.array([cT*math.sin(az),cT*math.cos(az),-sT]) # points into the cabin
def con(a0,b0,x,y,h=0.): b=b0+y; return W(a0+x/Rb(b),b,h)
def rrect(w0,w1,h,rad,n=7):
    C=[(-w0+rad,-h+rad),(w0-rad,-h+rad),(w1-rad,h-rad),(-w1+rad,h-rad)]; S=[math.pi,1.5*math.pi,0,.5*math.pi]; return [(cx+rad*math.cos(s+k/n*math.pi/2),cy+rad*math.sin(s+k/n*math.pi/2)) for (cx,cy),s in zip(C,S) for k in range(n+1)]
def dens(o,m): P=np.array(o+[o[0]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; q=np.linspace(0,d[-1],m+1)[:-1]; return [(np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])) for t in q]
def shr(o,g): P=np.array(o); c=P.mean(0); d=P-c; l=np.linalg.norm(d,axis=1,keepdims=True); return [tuple(c+q*(1-g/m[0])) for q,m in zip(d,l)]
rad=math.radians
WIN=[(rad(-34),1.216,dens(rrect(.30,.235,.33,.085),56)),(rad(34),1.216,dens(rrect(.30,.235,.33,.085),56)),(rad(-58),.50,dens(rrect(.27,.25,.265,.08),48)),(rad(58),.50,dens(rrect(.27,.25,.265,.08),48)),(0.,.60,[(.135*math.cos(t),.135*math.sin(t)) for t in np.linspace(0,2*math.pi,37)[:-1]])]
def inside(o,x,y):
    P=np.array(o); q=False; j=len(P)-1
    for i in range(len(P)):
        if (P[i][1]>y)!=(P[j][1]>y) and x<(P[j][0]-P[i][0])*(y-P[i][1])/(P[j][1]-P[i][1])+P[i][0]: q=not q
        j=i
    return q
A=Mesh(); PN=Mesh(); GL=Mesh(); PA=Mesh(); 
# ------------------------------------------------------------------ the artwork: main panel above, breaker panels and small print below
PX=1950; TW,TH=4096,1408; X0,PW,PH=-.80,2.10,.50; sf=cairo.ImageSurface(cairo.FORMAT_RGB24,TW,TH); cx=cairo.Context(sf); cx.set_source_rgb(.355,.372,.384); cx.paint(); cx.scale(PX,PX)
WH=(.91,.905,.875); DK=(.05,.053,.058)
def T(x,y,s,mm=4.6,c=WH,al='c',f='Barlow Condensed',rot=0): # y up from the bottom of the main panel
    cx.save(); cx.select_font_face(f,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); cx.set_font_size(mm/1000*1.38); e=cx.text_extents(s); cx.translate(x-X0,PH-y); cx.rotate(rot); cx.move_to({'c':-e[2]/2-e[0],'l':0,'r':-e[2]-e[0]}[al],-e[1]/2-(e[1]+e[3])/2+(-e[1])/2 if 0 else -e[1]/2); cx.set_source_rgb(*c); cx.show_text(s); cx.restore()
def rect(x,y,w,h,c,r=.002,line=None,lw=.0008):
    a,b=x-w/2-X0,PH-y-h/2; cx.new_sub_path(); [cx.arc(a+(w-r if i in(0,1) else r),b+(r if i in(0,3) else h-r),r,(-.5+.5*i)*math.pi,(.5*i)*math.pi) for i in range(4)]; cx.close_path()
    if c: cx.set_source_rgb(*c); cx.fill_preserve()
    if line: cx.set_source_rgb(*line); cx.set_line_width(lw); cx.stroke()
    cx.new_path()
def circ(x,y,r,c,line=None,lw=.0008): cx.new_path(); cx.arc(x-X0,PH-y,r,0,6.2832); 
def disc(x,y,r,c): circ(x,y,r,c); cx.set_source_rgb(*c); cx.fill()
def ln(x0,y0,x1,y1,c=WH,lw=.0008): cx.new_path(); cx.move_to(x0-X0,PH-y0); cx.line_to(x1-X0,PH-y1); cx.set_source_rgb(*c); cx.set_line_width(lw); cx.stroke()
def arc(x,y,r,a0,a1,c,lw): cx.new_path(); cx.arc(x-X0,PH-y,r,rad(a0-90),rad(a1-90)); cx.set_source_rgb(*c); cx.set_line_width(lw); cx.stroke()
# panel frames: origin, right, up, out
_box=Mesh.box
def box_(s,c,size,mat,b=.006,R=None,sub=None,tint=1.0,seg=2):
    m=max(size); k=min(size); 
    return _box(s,c,size,mat,b=0. if m<.036 else b,R=R,sub=None if m<.2 else sub and max(sub,.12),tint=tint,seg=1 if m<.45 or b<.012 else min(seg,2))
Mesh.box=box_
_cyl=Mesh.cyl
def cyl_(s,a,b,r,mat,sides=16,bev=.002,tint=1.0,r2=None):
    if r>.0078: return _cyl(s,a,b,r,mat,sides,bev,tint,r2)
    a=np.asarray(a,float);b=np.asarray(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;x=norm(np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]));z=np.cross(x,d); return s.lathe([(r,0),(r2 or r,L),(0,L)],mat,7 if r2 else 6,c=a,R=np.stack([x,d,z],1),smooth=35,tint=tint)
Mesh.cyl=cyl_
class Board:
    def __init__(s,o,ex,U): s.o=np.array(o,float); s.x=norm(np.array(ex,float)); s.u=norm(np.array(U,float)); s.n=np.cross(s.x,s.u); s.R=np.stack([s.x,s.u,s.n],1)
    def __call__(s,x,y,h=0.): return s.o+s.x*x+s.u*y+s.n*h
MAIN=Board((0,.985,-.615),(1,0,0),(0,.97,-.2425)); LEFT=Board((-.965,.965,.34),(0,0,-1),(-.654,.757,0)); RIGHT=Board((1.465,.965,-.42),(0,0,1),(.654,.757,0))
TUV=[] # per mesh piece of PN: (board, x offset on the picture, y offset)
def onboard(bd,dx,dy): TUV.append((bd,dx,dy))
def board(bd,P,dx,dy): # P: grid of (x,y,h)
    G=np.array([[bd(*p) for p in r] for r in P]); PN.grid(G,'tex',smooth=20); onboard(bd,dx,dy)
def raised(bd,x,y,w,h,z,dx=0,dy=0,b=.0012): PN.box(bd(x,y,z/2),(w,h,z),'tex',b=b,R=bd.R,seg=1); onboard(bd,dx,dy)
def toggle(bd,x,y,up=1,guard=False,mat='steel'):
    A.lathe([(.0062,0),(.0060,.0026),(.0040,.0060)],'aludull',8,c=bd(x,y,0),R=bd.R@rotm(90,0,0),smooth=30); d=bd.R@norm(np.array([0,.42*up,1.])); p=bd(x,y,.004); A.cyl(p,p+d*.0185,.0017,mat,8,bev=.0006,r2=.0033)
    if guard:
        for sx in (-1,1): A.tube([bd(x+sx*.0125,y-.012,0),bd(x+sx*.0125,y-.012,.017),bd(x+sx*.0125,y+.012,.017),bd(x+sx*.0125,y+.012,0)],.0011,'steel',sides=4,caps=False)
def sw(x,y,name,a='ON',b='OFF',up=1,guard=True,bd=MAIN): T(x,y+.0245,name,3.7); T(x,y+.0165,a,2.9); T(x,y-.0165,b,2.9); toggle(bd,x,y,up,guard)
def knob(x,y,name,marks,a=0,r=.0125,bd=MAIN):
    T(x,y+.034,name,3.8); n=len(marks)
    for i,m in enumerate(marks): t=rad(-110+220*i/(n-1)); ln(x+.0165*math.sin(t),y+.0165*math.cos(t),x+.0205*math.sin(t),y+.0205*math.cos(t)); T(x+.0265*math.sin(t),y+.0255*math.cos(t),m,2.8)
    R=bd.R@rotm(90,0,0); A.lathe([(r*1.18,0),(r*1.18,.003),(r,.0045),(r*.93,.017),(r*.82,.0185),(0,.0185)],'black',18,c=bd(x,y,0),R=R,smooth=30); A.box(bd(x+.45*r*math.sin(a),y+.45*r*math.cos(a),.0192),(.0018,r*.9,.0014),'label',b=.0003,R=bd.R@rotm(0,0,-math.degrees(a)),seg=1)
    for k in range(9): t=k*2*math.pi/9; A.box(bd(x+r*.95*math.sin(t),y+r*.95*math.cos(t),.010),(.0032,.0022,.013),'black',b=.0007,R=bd.R@rotm(0,0,-math.degrees(t)),seg=1)
NEED=[]
def dial(x,y,r,lo,hi,maj,mnr,val,title,unit='',arcs=(),dyn=None,a0=-140,a1=140,fs=5.0,bd=MAIN):
    disc(x,y,r*1.02,DK); 
    for c,b,e in arcs: arc(x,y,r*.955,a0+(a1-a0)*(b-lo)/(hi-lo),a0+(a1-a0)*(e-lo)/(hi-lo),c,r*.055)
    k=lo
    while k<=hi+1e-6:
        t=rad(a0+(a1-a0)*(k-lo)/(hi-lo)); mj=abs(k/maj-round(k/maj))<1e-6; q=.80 if mj else .88; ln(x+r*q*math.sin(t),y+r*q*math.cos(t),x+r*.93*math.sin(t),y+r*.93*math.cos(t),lw=.0011 if mj else .0006)
        if mj: T(x+r*.62*math.sin(t),y+r*.62*math.cos(t),str(int(round(k))),fs)
        k+=mnr
    T(x,y-r*.52,title,fs*.72); unit and T(x,y-r*.80,unit,fs*.58); A.lathe([(r*1.17,0),(r*1.17,.005),(r*1.10,.0115),(r*1.02,.0125),(r*1.0,.009),(r*1.0,0)],'black',36,c=bd(x,y,0),R=bd.R@rotm(90,0,0),smooth=35); disk=[(x+r*math.cos(t),y+r*math.sin(t)) for t in np.linspace(0,2*math.pi,29)[:-1]]; GL.add([bd(x,y,.0095)]+[bd(a,b,.0095) for a,b in disk],[(0,k+1,(k+1)%28+1) for k in range(28)],'lens')
    for sx in (-1,1):
        for sy in (-1,1): A.cyl(bd(x+sx*r*1.02,y+sy*r*1.02,0),bd(x+sx*r*1.02,y+sy*r*1.02,.002),.0026,'steel',8)
    if dyn: NEED.append((dyn,[float(v) for v in bd(x,y,.004)],r,a0,a1,lo,hi))
    else:
        t=rad(a0+(a1-a0)*(val-lo)/(hi-lo)); d=np.array([math.sin(t),math.cos(t)]); A.add([bd(x-d[1]*.0011,y+d[0]*.0011,.0045),bd(x+d[1]*.0011,y-d[0]*.0011,.0045),bd(x+d[0]*r*.80,y+d[1]*r*.80,.0045)],[(0,1,2)],'label')
    A.cyl(bd(x,y,.002),bd(x,y,.0062),r*.085+.0008,'black',12)
def seam(x,y,w,h,t=None,sz=5.2): 
    rect(x,y,w,h,None,.004,line=(.20,.21,.22),lw=.0011); rect(x+.0008,y-.0008,w,h,None,.004,line=(.47,.485,.50),lw=.0005)
    for sx in (-1,1):
        for sy in (-1,1): A.cyl(MAIN(x+sx*(w/2-.006),y+sy*(h/2-.006),0),MAIN(x+sx*(w/2-.006),y+sy*(h/2-.006),.0016),.0032,'steel',8); 
    if t: T(x,y+h/2-.0085,t,sz)
# ---- in front of you
EMS=(-.40,.372,.272,.160); rect(EMS[0],EMS[1],EMS[2]+.034,EMS[3]+.040,(.10,.105,.112),.010); T(EMS[0],EMS[1]-EMS[3]/2-.0105,'ENTRY CORRIDOR',5.6)
for y0,y1,m in ((.0,.018,'alu'),): pass
bz=rrect(EMS[2]/2+.017,EMS[2]/2+.017,EMS[3]/2+.020,.012,5); bi=rrect(EMS[2]/2,EMS[2]/2,EMS[3]/2,.006,5)
def ringloft(bd,cx_,cy_,loops,mat): G=np.array([[bd(cx_+x,cy_+y,h) for x,y in o+[o[0]]] for o,h in loops]); A.grid(G,mat,smooth=35)
def mixo(k): return [(a[0]*(1-k)+b[0]*k,a[1]*(1-k)+b[1]*k) for a,b in zip(bz,bi)]
ringloft(MAIN,EMS[0],EMS[1]-.002,[(bz,0),(bz,.012),(mixo(.12),.0155),(mixo(.80),.0155),(mixo(1.),.011),(mixo(1.),.0)],'dkgray')
for sx in (-1,1):
    for sy in (-1,1): A.cyl(MAIN(EMS[0]+sx*(EMS[2]/2+.009),EMS[1]-.002+sy*(EMS[3]/2+.011),.0155),MAIN(EMS[0]+sx*(EMS[2]/2+.009),EMS[1]-.002+sy*(EMS[3]/2+.011),.0172),.0042,'steel',12)
dial(-.628,.330,.046,0,10,2,1,1,'G','',arcs=(((.72,.60,.16),5,7),((.78,.14,.08),7,10)),dyn='g',fs=6.2)
rect(-.628,.432,.062,.040,(.12,.125,.13),.003,line=WH); rect(-.628,.432,.052,.030,(.30,.03,.025),.002); T(-.628,.437,'MASTER',4.4,(.62,.5,.46)); T(-.628,.427,'ALARM',4.4,(.62,.5,.46))
FD=(-.158,.385,.060); disc(FD[0],FD[1],.076,DK); T(FD[0],FD[1]-.0925,'ATTITUDE',4.4)
A.lathe([(.086,0),(.086,.012),(.080,.020),(.066,.021),(.0605,.014),(.0605,-.002)],'dkgray',44,c=MAIN(FD[0],FD[1],0),R=MAIN.R@rotm(90,0,0),smooth=35); A.lathe([(.0615,.002),(.0625,-.03),(.055,-.07),(0,-.085)],'black',30,c=MAIN(FD[0],FD[1],0),R=MAIN.R@rotm(90,0,0))
for t in (0,90,180,270): A.box(MAIN(FD[0]+.0535*math.sin(rad(t)),FD[1]+.0535*math.cos(rad(t)),.012),(.004,.013,.0014),'yellow',b=.0004,R=MAIN.R@rotm(0,0,-t),seg=1)
A.box(MAIN(FD[0]-.020,FD[1],.0125),(.022,.0028,.0012),'yellow',b=.0004,R=MAIN.R,seg=1); A.box(MAIN(FD[0]+.020,FD[1],.0125),(.022,.0028,.0012),'yellow',b=.0004,R=MAIN.R,seg=1); A.box(MAIN(FD[0],FD[1],.0125),(.004,.004,.0012),'yellow',b=.0004,R=MAIN.R,seg=1)
q=[(FD[0]+.060*math.cos(t),FD[1]+.060*math.sin(t)) for t in np.linspace(0,2*math.pi,37)[:-1]]; GL.add([MAIN(FD[0],FD[1],.0165)]+[MAIN(a,b,.0165) for a,b in q],[(0,k+1,(k+1)%36+1) for k in range(36)],'lens')
dial(-.158,.222,.048,0,100,20,5,40,'ALTITUDE','X 1000 FT',arcs=(((.72,.60,.16),0,10),),dyn='alt',fs=5.4)
DS=(-.40,.178,.128,.078); rect(-.40,.133,.176,.212,(.205,.215,.222),.006,line=(.13,.135,.14),lw=.0016); rect(DS[0],DS[1],DS[2]+.010,DS[3]+.010,(.04,.042,.045),.003)
for j,row in enumerate((('VERB','+','7','8','9','CLR','ENTR'),('NOUN','-','4','5','6','PRO','RSET'),('0','1','2','3','KEY'))):
    n=len(row)
    for i,s in enumerate(row): x=-.40+(i-(n-1)/2)*.0238; y=.1125-.0262*j; rect(x,y,.0205,.0225,(.085,.088,.094),.002); T(x,y,s,5.6 if len(s)<2 else 3.4); raised(MAIN,x,y,.0205,.0225,.0075)
raised(MAIN,-.40,.133,.176,.212,.0026)
for i,(n,a,b,u) in enumerate((('CM RCS','ON','OFF',1),('SM RCS','ON','OFF',-1),('PYRO ARM','A','SAFE',1),('LIFT','UP','DOWN',1),('.05 G','ON','OFF',1),('EMS','AUTO','STBY',1))): sw(-.665+.052*(i%3),.200-.075*(i//3),n,a,b,u)
for i,(n,a,b,u) in enumerate((('ELS LOGIC','ON','OFF',1),('ELS','AUTO','MAN',1),('DROGUE','DEPLOY','SAFE',-1),('MAIN','DEPLOY','SAFE',-1),('FLOAT BAG','FILL','VENT',-1))): sw(-.268+.0475*i,.100,n,a,b,u)
for i in (2,3): rect(-.268+.0475*i,.100,.0,.0,None,0) if 0 else None
T(-.158,.052,'LANDING SYSTEM',4.6); ln(-.29,.052,-.205,.052); ln(-.111,.052,-.030,.052); T(-.16,.030,'CHUTES: PULL',6.4,(.95,.72,.16))
T(-.615,.052,'ENTRY',4.6); ln(-.70,.052,-.640,.052); ln(-.590,.052,-.535,.052)
# ---- middle
seam(.255,.435,.485,.088); CW=['BMAG 1 TEMP','CO2 PP HI','PITCH GMBL 1','YAW GMBL 1','HGA LIMIT','CRYO PRESS','FC 1','FC 2','FC 3','BMAG 2 TEMP','GLYCOL TEMP','PITCH GMBL 2','YAW GMBL 2','CM RCS 1','SM RCS A','INV 1','INV 2','INV 3','O2 FLOW HI','SUIT COMP','CMC','ISS','CM RCS 2','SM RCS B','AC BUS 1','AC BUS 2','CREW ALERT','URINE DUMP','NIGHT LIGHT','TREE','HAM','O DELL','SPS PRESS','MAIN A','MAIN B','JOY']
for k,s in enumerate(CW): j,i=divmod(k,9); x=.255+(i-4)*.0515; y=.4635-.0192*j; on={'CM RCS 1':(1.,.70,.16),'TREE':(.35,1.,.45),'NIGHT LIGHT':(1.,.93,.75),'JOY':(1.,.80,.30)}.get(s); rect(x,y,.0485,.0168,on or (.115,.12,.125),.0014,line=(.05,.05,.052)); T(x,y,s,3.5,(.08,.07,.05) if on else (.40,.41,.41))
for i,(n,v) in enumerate((('H2 PR',.6),('O2 PR',.7),('H2 QTY',.22),('O2 QTY',.28),('TEMP',.5),('FUEL',.18),('OXID',.2),('CABIN',.62))):
    x=.045+.060*i; rect(x,.322,.026,.098,DK,.002,line=(.18,.19,.2)); T(x,.380,n,3.7)
    for k in range(11): ln(x-.010,.279+.0086*k,x-(.003 if k%5==0 else .006),.279+.0086*k,lw=.0005)
    for k in (0,1,2): T(x-.0165+.0225,.279+.043*k,('0','50','99')[k],2.9)
    rect(x-.001,.279+.086*v,.020,.0026,(.96,.62,.12),.0006); GL.add([MAIN(x-.013,.273,.004),MAIN(x+.013,.273,.004),MAIN(x+.013,.371,.004),MAIN(x-.013,.371,.004)],[(0,1,2,3)],'lens')
SWN=['H2 FAN 1','H2 FAN 2','O2 HTR 1','O2 HTR 2','H2 HTR 1','H2 HTR 2','CABIN FAN','SUIT H2O','S BAND','TAPE','VHF A','VHF B','TV','POWER AMP','BIOMED','RANGING','LM TUNL','BUS TIE A','BUS TIE B','INVERT 1','INVERT 2','BAT CHG','UP TLM','POSTLDG']
for k,n in enumerate(SWN): j,i=divmod(k,8); sw(.045+.060*i,.226-.070*j,n,('ON','AUTO','A','HI')[k%4],('OFF','OFF','B','LOW')[k%4],1 if (k*7)%5 else -1)
seam(.255,.135,.485,.245)
# ---- right
seam(.915,.250,.755,.470,'ELECTRICAL AND ENVIRONMENT')
for i,(n,lo,hi,mj,mn,v,u) in enumerate((('DC VOLTS',20,45,5,1,28,''),('DC AMPS',0,100,20,5,46,''),('AC VOLTS',90,130,10,2,115,''),('CABIN',0,16,4,1,5,'PSIA'),('SUIT',30,100,20,5,58,'DEG F'),('PP CO2',0,30,10,2,4,'MM HG'))): dial(.605+.124*i,.408,.038,lo,hi,mj,mn,v,n,u,fs=4.5)
for i,(n,m) in enumerate((('DC SOURCE',['FC1','FC2','A','B','BAT','CHG']),('AC SOURCE',['1A','1B','1C','2A','2B']),('CABIN TEMP',['COLD','','65','','HOT']),('LIGHTS',['OFF','','DIM','','BRT']),('VOLUME',['OFF','2','4','6','MAX']),('MOOD',['LOW','','OK','','XMAS']))): knob(.605+.124*i,.300,n,m,rad((-66,55,0,-55,20,110)[i]))
SN=['FC1 HTR','FC2 HTR','FC3 HTR','FC1 PUMP','FC2 PUMP','FC3 PUMP','GLYCOL 1','GLYCOL 2','RAD A','RAD B','WASTE','POTABLE','MN BUS A','MN BUS B','NONESS','AC1 A','AC1 B','AC1 C','AC2 A','AC2 B','AC2 C','CO2 1','CO2 2','VENT']
for k,n in enumerate(SN): j,i=divmod(k,12); sw(.588+.0595*i,.200-.080*j,n,('ON','AUTO')[k%2],'OFF',1 if (k*5)%7 else -1)
# ---- breakers and small print along the bottom of the picture
BY=lambda y:-.02-y # rows below the main panel in picture space
def breakers(bd,dx,dy,rows,cols,names,r):
    for j in range(rows):
        for i in range(cols):
            x=.042+.0420*i; y=.030+.0455*j; k=(i*7+j*13)%len(names); T(dx+X0+x,-dy-.205+y+.0155 if 0 else BY(.205)+y+.0165,names[k],2.8); T(X0+dx+x,BY(.205)+y-.0140,('5','10','2','15')[(i+j*3)%4],2.8)
            out=(i*31+j*17+r)%23==0; h=.0145 if out else .0080; A.lathe([(.0078,0),(.0074,.0024),(.0057,.0030),(.0055,h),(0,h+.0010)],'black',8,c=bd(x,y,0),R=bd.R@rotm(90,0,0),smooth=30); out and A.lathe([(.0060,.0045),(.0060,.0105)],'label',8,c=bd(x,y,0),R=bd.R@rotm(90,0,0))
        if j: ln(X0+dx+.02,BY(.205)+.0065+.0455*j,X0+dx+.75,BY(.205)+.0065+.0455*j,(.62,.63,.63),.0005)
BN=['EPS A','EPS B','RCS','SPS','SCS','ECS','LOGIC','PYRO A','PYRO B','ELS A','ELS B','SEP','FLT BUS','BAT A','BAT B','BAT C','MNA','MNB','GMBL','UTIL','LTG','TV','WASTE','COFFEE']
breakers(LEFT,.0,.02,4,17,BN,3); breakers(RIGHT,.80,.02,4,17,BN,11)
PLQ=[('HATCH: PUSH, THEN PRAY',1.62,.03,.20),('NO STEP',1.62,.07,.09),('RESCUE: PULL',1.62,.11,.14),('STOW BEFORE ENTRY',1.62,.15,.16),('FOOD  LOCKER B1',1.86,.03,.16),('BOONE: DO NOT TOUCH',1.86,.07,.18),('OXYGEN',1.86,.11,.09),('WASTE. REALLY.',1.86,.15,.14)]
for s,x,y,w in PLQ: rect(X0+x+w/2,BY(y+.013),w,.026,(.80,.79,.74),.002); T(X0+x+w/2,BY(y+.013),s,9.5,(.07,.07,.075))
img=np.ndarray((TH,TW,4),np.uint8,sf.get_data())[...,:3].copy(); import cv2
def wear(im): r=np.random.default_rng(2); n=cv2.resize(r.random((22,64)).astype('f4'),(TW,TH),interpolation=cv2.INTER_CUBIC); g=cv2.GaussianBlur(r.random((TH//2,TW//2)).astype('f4'),(0,0),1.1); g=cv2.resize((g-g.mean())/g.std(),(TW,TH)); k=1+.055*(n-.5)*2+.020*g; o=im.astype('f4')*k[...,None]; 
img=np.clip(img.astype('f4')*(1+.05*(cv2.resize(rng.random((22,64)).astype('f4'),(TW,TH),interpolation=cv2.INTER_CUBIC)-.5)*2)[...,None],0,255).astype('u1')
for k in range(420): # scuffs and chips
    x,y=rng.integers(0,TW),rng.integers(0,975); l=rng.exponential(16); a=rng.uniform(0,6.28); c=int(rng.choice([150,62,128])); cv2.line(img,(int(x),int(y)),(int(x+l*math.cos(a)),int(y+l*math.sin(a))),(c,c,c),1,cv2.LINE_AA)
cv2.imwrite(ROOT_+'public/data/cabin.webp',img,[cv2.IMWRITE_WEBP_QUALITY,88]); cv2.imwrite('/tmp/tn/cabin_tex.jpg',img)
# ------------------------------------------------------------------ panel boards, cut to the curve of the wall
def edge(Y,h=.0): p=MAIN(0,Y,h); s=Z0-p[2]; b=(s+.13*sT-.36)/2.19*SL; r=Rb(b)-.035; dy=p[1]-YC; w=math.sqrt(max(.01,r*r-dy*dy)); return XC-w,XC+w
G=[]
for Y in np.linspace(0,PH,12): a,b=edge(Y); G.append([(x,Y,0) for x in np.linspace(max(a,-.80),min(b,1.30),46)])
board(MAIN,[[(0,0,0)]*1],0,0) if 0 else None
board(MAIN,[list(r) for r in np.array(G).transpose(1,0,2)],0,0)
rim=[MAIN(*G[k][0][:2],.004) for k in range(12)]; rim2=[MAIN(*G[k][-1][:2],.004) for k in range(12)]; A.tube(rim,.009,'dkgray',sides=8); A.tube(rim2,.009,'dkgray',sides=8)
for bd,L in ((LEFT,0),(RIGHT,.80)): board(bd,[[(x,y,0) for y in np.linspace(0,.205,5)] for x in np.linspace(0,.76,14)],L,-.225-0); A.tube([bd(0,0,0),bd(.76,0,0),bd(.76,.205,0),bd(0,.205,0)],.0075,'dkgray',sides=8,closed=True); 
for sx,bd in ((-1,LEFT),(1,RIGHT)): c=bd(.38,.05,-.13); A.box(c,(.76,.30,.24),'wall',b=.02,R=bd.R,sub=.10)
# glare shield, with a padded lip
xa,xb=edge(PH)[0]-.01,edge(PH)[1]+.01; GS=[]
for x in np.linspace(xa,xb,40): u=(x-xa)/(xb-xa); d=.105*min(1,math.sin(math.pi*u)*4.5+.2); GS.append([MAIN(x,PH-.002,0),MAIN(x,PH+.010,.02),MAIN(x,PH+.017,d*.6),MAIN(x,PH+.014,d),MAIN(x,PH+.004,d+.004),MAIN(x,PH-.001,d-.006),MAIN(x,PH-.004,.02),MAIN(x,PH-.006,.0)])
A.grid(np.array(GS),'black',smooth=70)
A.tube([MAIN(x,-.012,.012) for x in np.linspace(-.62,1.12,24)],.013,'dkgray',sides=10); 
for x in (-.60,-.33,.02,.50,.98): A.tube([MAIN(x-.055,-.030,.01),MAIN(x-.05,-.034,.055),MAIN(x+.05,-.034,.055),MAIN(x+.055,-.030,.01)],.0085,'aludull',sides=9,sub=4) if abs(x+.16)>.1 else None
# the chute handle's housing
HP=MAIN(-.16,-.020,.030); A.box(MAIN(-.16,-.020,.006),(.135,.052,.05),'dkgray',b=.008,R=MAIN.R,seg=3,sub=.03)
for k in range(8): A.box(MAIN(-.16-.0585+.0167*k,-.0455+.0,.018),(.0085,.0030,.024),'yellow' if k%2==0 else 'black',b=.0008,R=MAIN.R,seg=1)
# ------------------------------------------------------------------ walls
na,nb=132,46; AZ=np.linspace(-math.pi,math.pi,na+1); BB=np.linspace(-.42,2.28,nb+1)
hole=[(a,b,shr(o,.006),shr(o,-.012)) for a,b,o in WIN]; V=[];F=[]
for i in range(na+1):
    for j in range(nb+1): V.append(W(AZ[i],BB[j]))
for i in range(na):
    for j in range(nb):
        a=(AZ[i]+AZ[i+1])/2; b=(BB[j]+BB[j+1])/2
        if any(abs(a-c)<.6 and (inside(o2,(a-c)*Rb(b),b-b0) or any(inside(o,(AZ[i+p_]-c)*Rb(BB[j+q_]),BB[j+q_]-b0) for p_ in (0,1) for q_ in (0,1))) for c,b0,o,o2 in hole): continue
        k=i*(nb+1)+j; F.append((k,k+1,k+nb+2,k+nb+1))
A.add(V,F,'wall',smooth=60)
def loft(c,b0,loops,mat,m=A,smooth=45): m.grid(np.array([[con(c,b0,x,y,h) for x,y in o+[o[0]]] for o,h in loops]),mat,smooth=smooth)
for w,(c,b0,o) in enumerate(WIN):
    k=1 if w<4 else .7; loft(c,b0,[(shr(o,-.082*k),-.004),(shr(o,-.078*k),.013),(shr(o,-.050*k),.021),(shr(o,-.012*k),.021),(shr(o,-.004*k),.017),(shr(o,-.002),.004)],'cream'); loft(c,b0,[(shr(o,-.002),.006),(shr(o,.006),.004),(shr(o,.010),-.004),(shr(o,.010),-.030)],'seal'); loft(c,b0,[(shr(o,.010),-.028),(shr(o,.016),-.034),(shr(o,.018),-.060),(shr(o,-.008),-.085),(shr(o,-.014),-.150)],'aludull')
    n=len(o); 
    for q in range(0,n,4 if w<4 else 6): x,y=shr(o,-.032*k)[q]; p=con(c,b0,x,y,.020); d=Wn(c+x/Rb(b0+y)); A.cyl(p,p+d*.0035,.0062,'steel',8)
    g=shr(o,.013); P=[con(c,b0,0,0,-.050)]+[con(c,b0,x*.5,y*.5,-.050) for x,y in g]+[con(c,b0,x,y,-.050) for x,y in g]; f=[(0,q+1,(q+1)%n+1) for q in range(n)]+[(q+1,n+q+1,n+(q+1)%n+1,(q+1)%n+1) for q in range(n)]; bb=np.abs(np.array(g)).max(0); PA.add(P,f,'lens',uv=[(0,0)]+[(x*.5/bb[0],y*.5/bb[1]) for x,y in g]+[(x/bb[0],y/bb[1]) for x,y in g],smooth=80,tint=(w+.5)/5)
# hatch: a square plug with its latch ring and handle
HO=dens(rrect(.37,.33,.40,.09),64); loft(0,.55,[(shr(HO,-.030),-.002),(shr(HO,-.028),.012),(shr(HO,-.008),.014),(HO,.004)],'aludull'); loft(0,.55,[(shr(HO,.006),.002),(shr(HO,.010),.030),(shr(HO,.020),.036),(shr(HO,.065),.036),(shr(HO,.075),.024),(shr(HO,.15),.022)],'cream')
for q in range(0,64,5): x,y=shr(HO,.043)[q]; p=con(0,.55,x,y,.035); A.box(p+Wn(x/Rb(.55+y))*.010,(.040,.026,.026),'steel',b=.005,R=rotm(0,0,-math.degrees(x/1.5))@rotm(-33+90,0,0),seg=1)
A.box(con(0,.55,.0,-.20,.06),(.30,.10,.07),'aludull',b=.012,R=rotm(-33+90,0,0),seg=2,sub=.05); A.tube([con(0,.55,.09,-.20,.09),con(0,.55,.09,-.20,.15),con(0,.55,.02,-.06,.17),con(0,.55,-.10,.02,.16)],.012,'steel',sub=5,sides=9); A.box(con(0,.55,-.12,.03,.16),(.10,.032,.032),'red',b=.012,R=rotm(20,0,30),seg=3)
# ring frames and ribs, broken where a window or the hatch is in the way
def clear(a,b,m=.075): return not any(abs(a-c)<.75 and inside(shr(o,-m),(a-c)*Rb(b),b-b0) for c,b0,o in WIN+[(0.,.55,HO)])
def strip(P,wd,hh,mat='cream'):
    run=[]
    for a,b in P+[None]*0:
        if clear(a,b): run.append((a,b)); continue
        if len(run)>2: emit(run,wd,hh,mat)
        run=[]
    if len(run)>2: emit(run,wd,hh,mat)
def emit(run,wd,hh,mat):
    ring=abs(run[0][1]-run[-1][1])<1e-6; G=[]
    for a,b in run: G.append([W(a,b+s*wd/2,h) if ring else W(a+s*wd/2/Rb(b),b,h) for s,h in ((-1,0),(-1,hh),(-.45,hh+.004),(.45,hh+.004),(1,hh),(1,0))])
    A.grid(np.array(G),mat,smooth=30)
for b in (-.10,.16,.835,1.62,1.95): strip([(a,b) for a in np.linspace(-math.pi,math.pi,97)],.034,.024)
for d in (-158,-136,-114,-92,-76,-16.2,16.2,76,92,114,136,158,180): strip([(rad(d),b) for b in np.linspace(-.30,2.0,40)],.026,.020)
for b in (-.10,.16,.835):
    for a in np.linspace(-math.pi,math.pi,80): clear(a,b) and A.cyl(W(a,b,.026),W(a,b,.0295),.0045,'steel',6)
# placards on the walls sample the picture
def placard(k,c,ax,up): s,x,y,w=PLQ[k]; n=np.cross(ax,up); bd=Board(np.array(c)-np.array(ax)*w/2-np.array(up)*.013,ax,up); PN.grid(np.array([[bd(0,0,.001),bd(0,.026,.001)],[bd(w,0,.001),bd(w,.026,.001)]]),'tex'); TUV.append((bd,x,-(y+.026)-.02))
def wframe(a,b,h=.004): n=Wn(a); up=norm(np.array([-sT*math.sin(a),-sT*math.cos(a),-cT])); return W(a,b,h),norm(np.cross(up,n)),up
c,ax,up=wframe(rad(-74),.93); placard(2,c,ax,up); c,ax,up=wframe(0,1.17); placard(0,c,ax,up); c,ax,up=wframe(rad(-9),.02); placard(5,c,ax,up)
# ------------------------------------------------------------------ the rest of the room
A.lathe([(0,0),(1.0,.0),(1.70,.06)],'wall',64,c=(XC,YC,.62),R=rotm(90,0,0)@rotm(180,0,0),smooth=50); A.lathe([(0,0),(.70,0)],'dkgray',40,c=(XC,YC,-1.32),R=rotm(90,0,0)); A.lathe([(.36,.0),(.36,.06),(.41,.07),(.43,.05),(.43,.0)],'aludull',40,c=(XC,YC,-1.31),R=rotm(90,0,0))
def locker(c,s,R=None,mat='wall',hd=True):
    R=np.eye(3) if R is None else R; A.box(c,s,mat,b=.010,R=R,sub=.12,seg=2); A.box(np.array(c)+R@np.array([0,0,s[2]/2+.004]),(s[0]*.88,s[1]*.86,.010),'cream' if mat=='wall' else 'wall',b=.004,R=R,seg=1,sub=.12)
    if hd: A.tube([np.array(c)+R@np.array([-.035,-s[1]*.22,s[2]/2+.008]),np.array(c)+R@np.array([-.035,-s[1]*.22,s[2]/2+.030]),np.array(c)+R@np.array([.035,-s[1]*.22,s[2]/2+.030]),np.array(c)+R@np.array([.035,-s[1]*.22,s[2]/2+.008])],.0045,'steel',sides=6); [A.cyl(np.array(c)+R@np.array([sx*s[0]*.38,sy*s[1]*.36,s[2]/2+.008]),np.array(c)+R@np.array([sx*s[0]*.38,sy*s[1]*.36,s[2]/2+.012]),.008,'steel',8) for sx in (-1,1) for sy in (-1,1)]
for j,y in enumerate((.76,.50,.24)):
    for i,x in enumerate(np.linspace(-.42,.92,5)): locker((x,y,-.95+.05*j),(.315,.24,.30),R=rotm(-12*j,0,0))
for sx in (-1,1):
    for k,(a,b) in enumerate(((100,.45),(100,1.05),(124,.45),(124,1.05),(148,.45),(148,1.05))): a=rad(a*sx); n=Wn(a); up=norm(np.array([-sT*math.sin(a),-sT*math.cos(a),-cT])); R=np.stack([np.cross(up,n),up,n],1); locker(W(a,b,.085),(.40,.46,.15),R=R,hd=k%2==0)
for a0,b0,a1,b1,r,m in ((-80,-.2,-86,1.9,.012,'black'),(-83,-.2,-89,1.9,.008,'red'),(-88,-.3,-94,1.8,.015,'hose'),(82,-.2,87,1.9,.012,'black'),(86,-.3,92,1.8,.015,'hose'),(-13.5,.0,-13.0,1.75,.009,'black'),(13.5,.0,13.0,1.75,.009,'black')):
    P=[W(rad(a0+(a1-a0)*t+1.0*math.sin(t*9+a0)),b0+(b1-b0)*t,.045) for t in np.linspace(0,1,10)]; A.tube(P,r,m,sub=4,sides=7); [A.box(p,(.03,.03,.03),'aludull',b=.006,seg=1) for p in P[1::3]]
c=np.array([-1.10,.70,-.28]); A.lathe([(0,0),(.052,.0),(.056,.01),(.056,.28),(.046,.315),(.018,.335),(.018,.36),(0,.36)],'red',22,c=c,R=rotm(8,0,-14)); A.box(c+[-.06,.375,-.01],(.09,.022,.03),'black',b=.006,seg=2)
for x,y,z,r in ((-.92,1.92,-.30,0),(1.42,1.92,-.30,0)): pass
# couches
def couch(x,me):
    C=lambda dx,y,z:np.array([x+dx,y,z]); A.box(C(0,1.18,.525),(.50,.86,.045),'couch',b=.018,sub=.09,seg=2); A.box(C(0,.735,-.06),(.47,.050,.52),'couch',b=.02,sub=.09,seg=2); A.box(C(0,.55,-.40),(.44,.36,.045),'couch',b=.018,R=rotm(-22,0,0),sub=.09,seg=2); A.box(C(0,1.70,.46),(.30,.24,.07),'couch',b=.02,sub=.08,seg=3)
    for s in (-1,1):
        A.tube([C(s*.265,1.70,.53),C(s*.265,.80,.53),C(s*.265,.72,.42),C(s*.265,.70,-.30),C(s*.24,.40,-.50)],.014,'aludull',sub=5,sides=9); A.box(C(s*.185,1.68,.36),(.030,.20,.18),'couch',b=.012,sub=.06,seg=2); A.box(C(s*.268,.955,-.02),(.052,.030,.30),'black',b=.010,sub=.08,seg=2); A.tube([C(s*.268,.945,.10),C(s*.268,.74,.16)],.010,'aludull',sides=8)
        for y in (.86,1.02): A.box(C(s*.10,y+.10,.497),(.045,.40,.006),'web',b=.002,sub=.1)
    if me or 1:
        g=C(.268,.972,-.150); A.box(g,(.050,.024,.060),'aludull',b=.006,seg=2); A.lathe([(.014,0),(.017,.01),(.014,.022),(.016,.05),(.019,.075),(.019,.10),(.014,.112),(0,.115)],'black',16,c=g+[0,.010,0],R=rotm(-8,0,0),smooth=60); A.box(g+[0,.100,-.030],(.010,.014,.010),'red',b=.003,seg=1)
        g=C(-.268,.972,-.150); A.box(g,(.050,.024,.060),'aludull',b=.006,seg=2); A.cyl(g,g+[0,.07,0],.009,'steel',12); A.box(g+[0,.078,0],(.078,.022,.026),'black',b=.009,seg=3)
for x in (-.40,.25,.90): couch(x,x<0)
for a,b in (((-.66,.72,.50),(-1.22,1.05,.42)),((-.66,.72,.50),(-1.05,.18,.40)),((1.16,.72,.50),(1.72,1.05,.42)),((1.16,.72,.50),(1.55,.18,.40)),((-.08,1.72,.53),(-.08,2.10,.40)),((.58,1.72,.53),(.58,2.10,.40))): A.tube([a,b],.020,'aludull',sides=12); m=np.array(a)*.45+np.array(b)*.55; A.cyl(np.array(a)*.8+np.array(b)*.2,m,.032,'steel',14)
# Christmas: tinsel along the glare shield, glass balls, a very small tree
TS=Mesh(); P=[]; 
for t in np.linspace(0,1,64): x=xa+.10+(xb-xa-.20)*t; u=(t*6)%1; P.append(MAIN(x,PH-.004-.030*math.sin(math.pi*u)**.8,.112+.004*math.sin(t*40)))
P=np.array(P); TS.tube(P,.0022,'tinsel',sides=5)
for k in range(1100): i=rng.uniform(0,62.99); p=P[int(i)]*(1-i%1)+P[int(i)+1]*(i%1); d=norm(rng.normal(size=3)); e=norm(np.cross(d,rng.normal(size=3))); l=rng.uniform(.012,.024); TS.add([p-e*.0013,p+e*.0013,p+d*l+e*.0010,p+d*l-e*.0010],[(0,1,2,3)],'tinsel',smooth=5)
for k,t in enumerate((1/12,3/12,5/12,7/12,9/12,11/12)): x=xa+.10+(xb-xa-.20)*t; p=MAIN(x,PH-.049,.114); A.lathe([(0,-.0115)]+[(.0115*math.cos(a),.0115*math.sin(a)) for a in np.linspace(-1.4,1.4,11)]+[(0,.0115)],('ball','goldp','blue')[k%3],16,c=p,smooth=80); A.cyl(p+[0,.010,0],p+[0,.0145,0],.0032,'goldp',8)
tp=MAIN(.255,PH+.016,.060); A.lathe([(0,0),(.013,0),(.015,.016),(0,.016)],'red',14,c=tp)
for j,(r,y,h) in enumerate(((.036,.018,.040),(.029,.038,.036),(.021,.058,.032),(.013,.076,.028))):
    n=26; V=[tp+[0,y+h,0]]; F=[]
    for i in range(n): a=i*2*math.pi/n+j; q=r*(1 if i%2 else .74)*(1+.08*math.sin(i*7.3)); V.append(tp+[q*math.cos(a),y-(.005 if i%2 else 0),q*math.sin(a)])
    F=[(0,(i+1)%n+1,i+1) for i in range(n)]+[tuple(range(1,n+1))]; A.add(V,F,'green',smooth=30)
    for i in range(5): a=i*1.2566+j*.6; A.lathe([(0,-.0022),(.0022,0),(0,.0022)],('ball','goldp','blue','goldp')[(i+j)%4],7,c=tp+[r*.72*math.cos(a),y+h*.30,r*.72*math.sin(a)],smooth=80)
A.lathe([(0,-.005),(.005,0),(0,.005)],'goldp',5,c=tp+[0,.108,0])
# a book of procedures, held open with a clip, and tape, and velcro
A.box(MAIN(.36,PH+.03,.085),(.15,.012,.20),'paper',b=.002,R=MAIN.R@rotm(70,0,4)) if 0 else None
for k in range(34):
    a=rad(rng.uniform(-175,175)); b=rng.uniform(.0,1.9)
    if clear(a,b,.10) and not 12<abs(math.degrees(a))<20: n=Wn(a); up=norm(np.array([-sT*math.sin(a),-sT*math.cos(a),-cT])); A.box(W(a,b,.0015),(.028,.028,.003),'velcro',b=.001,R=np.stack([np.cross(up,n),up,n],1),seg=1)
# moving parts
PL=Mesh(); H=np.array([(-.052,0,0),(-.052,0,.030),(-.046,0,.040),(.046,0,.040),(.052,0,.030),(.052,0,0)]); 
seg=catmull(H,5); 
for i in range(0,len(seg)-1): PL.tube(seg[i:i+2],.0100,'yellow' if (i//2)%2==0 else 'black',sides=12,caps=i in(0,len(seg)-2))
PL.cyl((0,0,-.10),(0,0,.034),.004,'steel',8); PL.box((0,0,.036),(.020,.024,.012),'yellow',b=.004,seg=2)
BE=Mesh(); BE.tube([(0,0,0),(.001,-.030,0),(0,-.060,0)],.0016,'ribbon',sides=6); 
for s in (-1,1): BE.tube([(0,-.058,0),(s*.014,-.050,.003),(s*.017,-.058,.004),(0,-.060,0)],.0020,'ribbon',sides=6,sub=4)
BE.lathe([(0,-.0165)]+[(.0165*math.cos(a),.0165*math.sin(a)) for a in np.linspace(-1.35,1.35,15)]+[(0,.0165)],'goldp',24,c=(0,-.080,0),smooth=80); BE.lathe([(.0168,-.0012),(.0180,0),(.0168,.0012)],'goldp',24,c=(0,-.080,0)); BE.box((0,-.0935,0),(.0025,.008,.020),'black',b=.001,seg=1)
NE=Mesh(); NE.add([(-.012,-.10,0),(.012,-.10,0),(.004,.86,0),(-.004,.86,0),(-.012,-.10,-.02),(.012,-.10,-.02),(.004,.86,-.02),(-.004,.86,-.02)],[(0,1,2,3),(4,7,6,5),(0,3,7,4),(1,5,6,2),(2,6,7,3)],'label')
# ------------------------------------------------------------------ light
lib=ctypes.CDLL(HERE+'/liblight.so'); f32=lambda a:np.ascontiguousarray(a,np.float32); fp=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); ip=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_int))
NS=24; WP=[];WNv=[];WA=[];META=[]
for c,b0,o in WIN:
    g=shr(o,.013); Pg=np.array(g); mn,mx=Pg.min(0),Pg.max(0); q=[]; i=0
    while len(q)<NS: # an even scatter over the opening
        i+=1; x=mn[0]+(mx[0]-mn[0])*((i*.7548776662)%1); y=mn[1]+(mx[1]-mn[1])*((i*.5698402910)%1)
        if inside(g,x,y): q.append(con(c,b0,x,y,-.06))
    WP+=q; WNv.append(-Wn(c)); a=0.5*abs(sum(Pg[k][0]*Pg[(k+1)%len(Pg)][1]-Pg[(k+1)%len(Pg)][0]*Pg[k][1] for k in range(len(Pg)))); WA.append(a); up=norm(np.array([-sT*math.sin(c),-sT*math.cos(c),-cT])); ax=norm(np.cross(up,Wn(c))); META.append(dict(c=[float(v) for v in con(c,b0,0,0,-.012)],n=[float(v) for v in -Wn(c)],x=[float(v) for v in ax],y=[float(v) for v in up],h=[float((mx[0]-mn[0])/2*(.89 if len(WP)<=NS*2 else .97)),float((mx[1]-mn[1])/2)],r=float(.085 if len(META)<4 else .135),a=float(a)))
WP+= [MAIN(xa+.06+(xb-xa-.12)*((k+.5)/NS),PH-.012,.088) for k in range(NS)]; WNv.append(-norm(MAIN.u*-.75+MAIN.n*-.25)*1.0); WNv[-1]=norm(MAIN.u*.85+MAIN.n*.30); WA.append(.055) # floodlight strip under the glare shield, shining down on the panel
WP=f32(np.array(WP)); WNv=f32(np.array(WNv)); WA=f32(np.array(WA)); NW=6
ALL=[A,PN]; OV=[];OT=[];OA=[];n0=0
for m in ALL:
    v=np.concatenate(m.v); f=np.concatenate(m.f); mm=np.concatenate(m.m); OV.append(v); OT.append(f+n0); n0+=len(v); OA.append(np.array([.16 if NAMES[k]=='tex' else np.mean(M[NAMES[k]][0])*(1-.4*M[NAMES[k]][2]) for k in mm]))
OV=f32(np.concatenate(OV)); OT=np.ascontiguousarray(np.concatenate(OT),np.int32); OA=f32(np.concatenate(OA)); print('occluder tris',len(OT))
def bake(P,N,rays=40):
    P=f32(P); r=[]
    for s in (1,-1): n=f32(N*s); o=np.zeros((len(P),NW),np.float32); lib.light(fp(OV),len(OV),ip(OT),len(OT),fp(OA),fp(P),fp(n),len(P),NW,NS,fp(WP),fp(WNv),fp(WA),rays,fp(o)); r.append(o)
    k=(r[1].sum(1)>r[0].sum(1)*1.6)[:,None]; return np.where(k,r[1],r[0])
CACHE={}
def lit(P,N):
    k=len(P)
    if k not in CACHE: E=bake(P,N); CACHE[k]=np.round(np.clip(E/.60,0,1)**.5*255).astype('u1'); print('   light',(CACHE[k]/255.)**2 .__pow__(1) if 0 else (E.mean(0)).round(4))
    return CACHE[k]
ex=dict(wl=lambda P,N:(lit(P,N)[:,:4],4,'u1'),wm=lambda P,N:(np.concatenate([lit(P,N)[:,4:6],np.zeros((len(P),2),'u1')],1),4,'u1'))
# texture coordinates on the boards, piece by piece (arrays() keeps the piece in the tint)
for k,ti in enumerate(PN.tint): ti[:]=1
Pb=[(np.concatenate([PN.v[k]]),TUV[k]) for k in range(len(PN.v))]
def tuv(P,N):
    o=np.zeros((len(P),2)); best=np.full(len(P),1e9)
    for v,(bd,dx,dy) in Pb:
        lo,hi=v.min(0)-1e-4,v.max(0)+1e-4; q=np.all((P>=lo)&(P<=hi),1); d=P[q]-bd.o; x=d@bd.x; y=d@bd.u; h=np.abs(d@bd.n)*0+(hi-lo).max(); s=np.nonzero(q)[0]; m=h<best[s]; best[s[m]]=h if np.ndim(h)==0 else h[m]; X=(x-X0 if bd is MAIN else x)+dx; Y=PH-y if bd is MAIN else PH-(y+dy); o[s[m]]=np.stack([X/PW if 0 else X*PX/TW,Y*PX/TH],1)[m]
    return np.round(np.clip(o,0,1)*65535).astype('<u2')
ex2=dict(ex); ex2['tuv']=lambda P,N:(tuv(P,N),2,'u2')
occ=(OV,OT)
if '--stats' in sys.argv:
    from collections import Counter; ct=Counter(); big=[]
    for v,f,m in zip(A.v,A.f,A.m): ct[NAMES[m[0]]]+=len(f); big.append((len(f),NAMES[m[0]],v.mean(0).round(2).tolist()))
    print(ct.most_common(16)); print(sorted(big,reverse=True)[:24]); print({k:sum(len(f) for f in m.f) for k,m in dict(A=A,PN=PN,GL=GL,PA=PA).items()}); sys.exit()
pack(ROOT_+'public/data/cabin.bin',dict(cab=dict(mesh=A,occ=occ,maxd=.5,rays=48,simp=(.72,.0010),mid=(.52,.004),extra=ex),board=dict(mesh=PN,occ=occ,maxd=.12,rays=32,extra=ex2),dials=dict(mesh=GL),panes=dict(mesh=PA),pull=dict(mesh=PL),bell=dict(mesh=BE),needle=dict(mesh=NE),tinsel=dict(mesh=TS)),
  extra=dict(win=META,main=dict(o=MAIN.o.tolist(),x=MAIN.x.tolist(),u=MAIN.u.tolist(),n=MAIN.n.tolist()),ems=EMS,dsky=DS,ball=FD,need=NEED,pull=[float(v) for v in HP],bell=[float(v) for v in MAIN(-.055,PH-.004,.100)],flood=[float(v) for v in MAIN(-.2,PH,.08)]))
