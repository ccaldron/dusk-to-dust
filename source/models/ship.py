import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
"""Nightjar, close enough to hold on to: command module, service module, rails, thrusters, hatch, gas gun.
Ship frame: Y toward the apex, base of the cone at y=0, X out through the hatch. Azimuth a: x=r cos a, z=r sin a."""
import sys; sys.path.insert(0,ROOT+'/models')
import geo; from geo import *
rng=np.random.default_rng(12); D['skin']=9
def newmat(n,*v): M[n]=v; NAMES.append(n); MI[n]=len(NAMES)-1
newmat('skin',(1.,1.,1.),.5,.5,'skin',1); newmat('yellow',(.80,.50,.02),.42,0,'grain',7); newmat('glass',(.02,.022,.026),.05,0,'none',1); newmat('heat',(.16,.12,.11),.38,.85,'brushed',5); newmat('seal',(.05,.05,.055),.75,0,'grain',12); newmat('cream',(.60,.58,.50),.6,0,'grain',5); newmat('dkgray',(.10,.105,.11),.6,.1,'grain',7)
R=1.955; TA=math.atan2(1.42,2.19); SL=math.hypot(1.42,2.19)
def cone(a,b,h=0.):  # a azimuth (rad), b metres up the slope, h metres off the surface
    t=b/SL; r=1.92-1.42*t; y=.36+2.19*t; n=(math.cos(TA),math.sin(TA)); return np.array([(r+h*n[0])*math.cos(a),y+h*n[1],(r+h*n[0])*math.sin(a)])
def con(c,b,x,h=0.): r=1.92-1.42*(b/SL); return cone(c+x/r,b,h) # x metres sideways from azimuth c
def cyl_(a,y,h=0.): return np.array([(R+h)*math.cos(a),y,(R+h)*math.sin(a)])
def rrect(w0,w1,h,rad,n=7): # rounded trapezoid, half sizes: w0 bottom, w1 top
    C=[(-w0+rad,-h+rad),(w0-rad,-h+rad),(w1-rad,h-rad),(-w1+rad,h-rad)]; S=[math.pi,1.5*math.pi,0,.5*math.pi]; return [(cx+rad*math.cos(s+k/n*math.pi/2),cy+rad*math.sin(s+k/n*math.pi/2)) for (cx,cy),s in zip(C,S) for k in range(n+1)]
def dens(o,m): # resample a closed outline evenly
    P=np.array(o+[o[0]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; q=np.linspace(0,d[-1],m+1)[:-1]; return [(np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])) for t in q]
HB=1.02; HATCH=dens(rrect(.43,.385,.375,.10),72); HZ=0.
WIN=[(math.radians(34),1.60,rrect(.155,.105,.165,.05)),(math.radians(-34),1.60,rrect(.155,.105,.165,.05)),(math.radians(69),1.02,rrect(.165,.155,.165,.05)),(math.radians(-69),1.02,rrect(.165,.155,.165,.05))]
WIN=[(c,b,dens(o,40)) for c,b,o in WIN]
def scale(o,k,g=0.): # shrink an outline by g metres
    P=np.array(o); c=P.mean(0); d=P-c; l=np.linalg.norm(d,axis=1,keepdims=True); return [tuple(c+q*(1-g/m[0])*k) for q,m in zip(d,l)]
if __name__=='__main__':
    S=Mesh(); X=Mesh(); HD=Mesh(); GLS=Mesh(); GUN=Mesh(); IN=Mesh()
    # ---- skins: the texture carries seams, tape, rivets; holes are cut by its alpha
    def lath(prof,mat,seg,smooth=40,m=S): m.lathe(prof,mat,seg,smooth=smooth)
    def fine(p,step):
        o=[p[0]]
        for a,b in zip(p[:-1],p[1:]):
            n=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/step)); o+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(1,n+1)]
        return o
    lath(fine([(1.92,.36),(.50,2.55)],.10),'skin',120); lath([(1.70,.02),(1.86,.05),(1.94,.13),(1.957,.22),(1.945,.31),(1.92,.36)],'char',96,smooth=60)
    lath([(.50,2.55),(.47,2.60),(.42,2.63)],'silver',56); lath([(.42,2.63),(.42,2.70),(.455,2.71),(.455,2.80),(.43,2.815),(.43,2.86),(.40,2.875),(.355,2.875),(.345,2.72),(.10,2.70),(0,2.70)],'aludull',56,smooth=30)
    for k in range(12): t=k*np.pi/6; X.box((.44*math.cos(t),2.76,.44*math.sin(t)),(.05,.06,.045),'steel',b=.006,R=rotm(0,-math.degrees(t),0))
    X.cyl((0,2.70,0),(0,3.02,0),.055,'steel',18); X.lathe([(0,3.16),(.028,3.15),(.05,3.09),(.05,3.02),(0,3.0)],'aludull',20)
    for k in range(3): t=k*2*np.pi/3; X.tube([(.05*math.cos(t),3.0,.05*math.sin(t)),(.30*math.cos(t),2.80,.30*math.sin(t))],.012,'steel',sides=8)
    lath(fine([(1.955,-.02),(1.955,-7.36)],.16),'skin',120); lath([(1.70,.02),(1.72,-.02),(1.955,-.02)],'black',96); lath([(1.955,-7.36),(1.90,-7.40),(1.30,-7.42),(.60,-7.40),(.0,-7.40)],'gold',72,smooth=30)
    # engine bell
    lath([(.33,-7.36),(.30,-7.62),(.34,-7.88),(.48,-8.22),(.70,-8.68),(.94,-9.25),(1.12,-9.80),(1.235,-10.32),(1.245,-10.36),(1.215,-10.35),(1.09,-9.78),(.90,-9.22),(.66,-8.68),(.44,-8.22),(.30,-7.90),(.0,-7.85)],'heat',72,smooth=60,m=X)
    for k in range(9): y=-8.35-.23*k; r=np.interp(-y,[8.22,8.68,9.25,9.80,10.32],[.48,.70,.94,1.12,1.235]); X.lathe([(r+.001,y+.02),(r+.022,y+.01),(r+.022,y-.012),(r+.004,y-.022)],'heat',60)
    # radiators stand a little proud of the skin
    def panel(a0,a1,y0,y1,h,mat='white',m=X,na=None):
        n=na or max(4,int(abs(a1-a0)*R/.09)); G=np.array([[cyl_(a0+(a1-a0)*i/n,y0+(y1-y0)*j/max(1,int(abs(y1-y0)/.16)),h) for j in range(max(1,int(abs(y1-y0)/.16))+1)] for i in range(n+1)]); m.shell(G[:, ::-1],h+.002,mat,smooth=50)
    for k in range(8): a=k*np.pi/4+np.pi/8; panel(a-.34,a+.34,-.52,-.08,.010,'skin')
    for a in (math.radians(58),math.radians(-62),math.radians(180)): panel(a-.52,a+.52,-6.55,-3.7,.012,'skin')
    # ---- thruster quads
    QY=-1.02; QA=[math.radians(27+90*k) for k in range(4)]
    def quad(a):
        rad=np.array([math.cos(a),0,math.sin(a)]); tan=np.array([-math.sin(a),0,math.cos(a)]); up=np.array([0,1.,0]); B=np.stack([rad,up,tan],1); c=rad*(R+.0)
        c0=rad*(R+.010)+up*QY; X.box(c0,(.03,.98,.62),'aludull',b=.010,R=B,sub=.10); 
        for y in (-.44,.44):
            for z in np.linspace(-.27,.27,7): X.cyl(c0+B@np.array([.014,y,z]),c0+B@np.array([.021,y,z]),.009,'steel',8)
        for z in (-.27,.27):
            for y in np.linspace(-.34,.34,8): X.cyl(c0+B@np.array([.014,y,z]),c0+B@np.array([.021,y,z]),.009,'steel',8)
        X.box(c0+rad*.075,(.13,.30,.30),'white',b=.035,R=B,sub=.07,seg=4); X.box(c0+rad*.15,(.05,.17,.17),'aludull',b=.02,R=B,seg=3)
        for d in (up,-up,tan,-tan):
            e=c0+rad*.125+d*.13; n=norm(d*.96+rad*.17); Q=np.stack([norm(np.cross(n,[.31,.52,.79])),n,np.cross(norm(np.cross(n,[.31,.52,.79])),n)],1); X.lathe([(0,-.02),(.030,-.02),(.032,.02),(.022,.045),(.030,.075),(.052,.125),(.071,.185),(.078,.225),(.080,.226),(.074,.222),(.066,.185),(.046,.125),(.018,.07),(0,.05)],'heat',26,c=e,R=Q,smooth=60); X.lathe([(.034,.0),(.045,.004),(.045,.018),(.034,.022)],'steel',20,c=e,R=Q)
    for a in QA: quad(a)
    # ---- yellow rails
    RAIL=[]
    def rail(P,r=.0175,off=True):
        P=np.asarray(P,float); X.tube(P,r,'yellow',sides=12); RAIL.append(P[1:-1].round(3).tolist())
    def arail(a,y0,y1,h=.085): # along the service module
        n=max(2,int(abs(y1-y0)/.12)); ys=np.linspace(y0,y1,n+1); s=np.sign(y1-y0); rail([cyl_(a,y0-s*.035,.004),cyl_(a,y0-s*.030,h*.6)]+[cyl_(a,y,h) for y in ys]+[cyl_(a,y1+s*.030,h*.6),cyl_(a,y1+s*.035,.004)])
        for y in np.linspace(y0,y1,max(2,int(abs(y1-y0)/.55)+1)): X.cyl(cyl_(a,y,.0),cyl_(a,y,.012),.042,'aludull',18); X.cyl(cyl_(a,y,.0),cyl_(a,y,h),.011,'yellow',10)
    def crail(y,a0,a1,h=.085):
        n=max(4,int(abs(a1-a0)*R/.12)); s=np.sign(a1-a0); rail([cyl_(a0-s*.018,y,.004),cyl_(a0-s*.015,y,h*.6)]+[cyl_(a,y,h) for a in np.linspace(a0,a1,n+1)]+[cyl_(a1+s*.015,y,h*.6),cyl_(a1+s*.018,y,.004)])
        for a in np.linspace(a0,a1,max(2,int(abs(a1-a0)*R/.6)+1)): X.cyl(cyl_(a,y,0),cyl_(a,y,.012),.042,'aludull',18); X.cyl(cyl_(a,y,0),cyl_(a,y,h),.011,'yellow',10)
    for a in (-.115,.115):
        for y0,y1 in ((-6.75,-5.45),(-5.25,-3.95),(-3.75,-2.45),(-2.25,-.95),(-.78,-.16)): arail(a,y0,y1)
    for y in (-6.95,-5.35,-3.85): crail(y,-.95,-.20); crail(y,.20,.95)
    def srail(c,x0,b0,x1,b1,h=.075): # straight rail on the cone, in metres round the hatch
        n=8; Q=[(x0+(x1-x0)*k/n,b0+(b1-b0)*k/n) for k in range(n+1)]; L=math.hypot(x1-x0,b1-b0); ux,ub=(x1-x0)/L,(b1-b0)/L; rail([con(c,b0-ub*.035,x0-ux*.035,.004),con(c,b0-ub*.03,x0-ux*.03,h*.6)]+[con(c,b,x,h) for x,b in Q]+[con(c,b1+ub*.03,x1+ux*.03,h*.6),con(c,b1+ub*.035,x1+ux*.035,.004)])
        for k in (0,n): x,b=Q[k]; X.cyl(con(c,b,x,0),con(c,b,x,.012),.040,'aludull',16)
    srail(0,-.60,.10,-.56,.70); srail(0,.60,.10,.56,.70); srail(0,-.55,.80,-.49,1.42); srail(0,.55,.80,.49,1.42); srail(0,-.36,1.56,.36,1.56); srail(0,-.30,.44,.30,.44)
    # ---- windows and the hatch frame: rings lofted down into the wall
    def loft(c,b0,loops,mat,m,smooth=50):
        P=np.array([[con(c,b0+y,x,h) for x,y in o]+[con(c,b0+o[0][1],o[0][0],h)] for o,h in loops]); m.grid(P,mat,smooth=smooth,flip=True)
    for c,b,o in WIN:
        loft(c,b,[(scale(o,1,-.055),.001),(scale(o,1,-.050),.012),(scale(o,1,-.004),.014),(scale(o,1,.004),.006),(scale(o,1,.020),-.045),(scale(o,1,.034),-.050),(scale(o,1,.038),-.075)],'aludull',X); 
        g=scale(o,1,.030); n=len(g); V=[con(c,b,0,-.072)]+[con(c,b+y,x,-.072) for x,y in g]; GLS.add(V,[(0,k+1,(k+1)%n+1) for k in range(n)][::1],'glass',smooth=60)
        for k in range(0,n,4): x,y=scale(o,1,-.028)[k]; X.cyl(con(c,b+y,x,.012),con(c,b+y,x,.018),.007,'steel',8)
    loft(0,HB,[(scale(HATCH,1,-.045),.002),(scale(HATCH,1,-.040),.016),(scale(HATCH,1,-.004),.016),(scale(HATCH,1,.004),.004),(scale(HATCH,1,.012),-.05),(scale(HATCH,1,.030),-.055),(scale(HATCH,1,.034),-.075),(scale(HATCH,1,.010),-.080),(scale(HATCH,1,.010),-.16)],'cream',X); loft(0,HB,[(scale(HATCH,1,.016),-.049),(scale(HATCH,1,.020),-.040),(scale(HATCH,1,.028),-.044),(scale(HATCH,1,.030),-.054)],'seal',X)
    # ---- the hatch door: a thick curved plug, hinge on the aft-left edge
    od=scale(HATCH,1,.012); n=len(od)
    def cap(h,mat,inset,flip,m): 
        rr=[1,.86,.66,.44,.22]; o=scale(HATCH,1,inset); c=np.array(o).mean(0); P=np.array([[con(0,HB+c[1]+(y-c[1])*k,c[0]+(x-c[0])*k,h) for x,y in o]+[con(0,HB+c[1]+(o[0][1]-c[1])*k,c[0]+(o[0][0]-c[0])*k,h)] for k in rr]); m.grid(P,mat,smooth=60,flip=flip); q=len(o); m.add([con(0,HB+c[1],c[0],h)]+list(P[-1][:-1]),[(0,k+1,(k+1)%q+1) if flip else (0,(k+1)%q+1,k+1) for k in range(q)],mat,smooth=60)
    cap(.010,'silver',.022,True,HD); loft(0,HB,[(scale(HATCH,1,.022),.010),(scale(HATCH,1,.013),.004),(scale(HATCH,1,.013),-.035),(scale(HATCH,1,.045),-.040),(scale(HATCH,1,.048),-.095)],'aludull',HD); HD.f[-1]=HD.f[-1]; cap(-.095,'cream',.048,False,HD)
    ring=[(.118*math.cos(t),.10+.118*math.sin(t)) for t in np.linspace(0,2*math.pi,33)[:-1]]; loft(0,HB,[(scale(ring,1,-.030),.010),(scale(ring,1,-.026),.024),(ring,.024),(scale(ring,1,.010),.012)],'aludull',HD); HD.add([con(0,HB+.10,0,.013)]+[con(0,HB+y,x,.013) for x,y in scale(ring,1,.008)],[(0,(k+1)%32+1,k+1) for k in range(32)][::1],'glass',smooth=60)
    hx=[(-.17,-.13),(-.17,-.13),(-.10,-.13),(.0,-.13),(.10,-.13),(.17,-.13),(.17,-.13)]; hh=[.008,.075,.085,.085,.085,.075,.008]; HD.tube([con(0,HB+y,x,h) for (x,y),h in zip(hx,hh)],.0185,'yellow',sides=12); HANDLE=[con(0,HB-.13,x,.085) for x in (-.13,.13)]
    for x in (-.17,.17): HD.cyl(con(0,HB-.13,x,.008),con(0,HB-.13,x,.018),.036,'steel',16)
    for k in range(0,72,6): x,y=scale(HATCH,1,.075)[k]; q=con(0,HB+y,x,-.098); HD.cyl(q,q+(con(0,HB+y,x,-.125)-con(0,HB+y,x,-.098)),.018,'steel',12)
    lk=scale(HATCH,1,.105); HD.tube([con(0,HB+y,x,-.118) for x,y in lk],.009,'steel',sides=8,closed=True); HD.box(con(0,HB-.05,0,-.13),(.20,.26,.05),'aludull',b=.015,R=rotm(0,0,math.degrees(TA)),seg=3); HD.tube([con(0,HB-.02,-.05,-.15),con(0,HB+.06,-.05,-.19),con(0,HB+.14,.03,-.19)],.011,'steel',sides=10); HD.box(con(0,HB+.16,.05,-.19),(.05,.035,.11),'red',b=.012,seg=3)
    # stencils and small print come from the skin; a few honest lumps
    for a,y,s in ((-.42,-2.9,.16),(.40,-2.55,.12),(-.36,-1.7,.10),(.55,-5.0,.13),(-.62,-.9,.14)): X.box(cyl_(a,y,.012),(.02,s,s*1.5),'aludull',b=.006,R=rotm(0,-math.degrees(a),0)); [X.cyl(cyl_(a+dz/R,y+dy,.021),cyl_(a+dz/R,y+dy,.027),.007,'steel',8) for dy in (-s*.38,s*.38) for dz in (-s*.6,0,s*.6)]
    for a in (-.50,.62): X.lathe([(0,.03),(.03,.03),(.045,.02),(.05,0)],'black',18,c=cyl_(a,-3.3,0),R=rotm(0,-math.degrees(a),0)@rotm(0,0,-90))
    # EVA floodlight on its boom, scimitar aerials, docking lamp
    fa=-.50; X.tube([cyl_(fa,-.30,.0),cyl_(fa,-.24,.22),cyl_(fa+.02,-.10,.42)],.016,'aludull',sub=4,sides=10); LP=cyl_(fa+.02,-.06,.46); LD=norm(con(0,HB,0,0)-LP); LQ=np.stack([norm(np.cross(LD,[0,1,0])),LD,np.cross(norm(np.cross(LD,[0,1,0])),LD)],1); X.lathe([(0,-.09),(.05,-.085),(.065,-.05),(.075,.045),(.070,.05),(.062,.035),(0,.03)],'white',26,c=LP,R=LQ); X.lathe([(0,.036),(.060,.036)],'lens',26,c=LP,R=LQ)
    for a in (1.25,-1.35): G=np.array([[cyl_(a+.0,-.62+.34*u+.10*v*v,.02+.30*v*(1-.55*u*u)) for u in np.linspace(-1,1,13)] for v in np.linspace(0,1,7)]); X.grid(G,'white',two=True,smooth=60)
    # high-gain dishes on the aft end
    X.tube([cyl_(1.15,-7.2,-.05),cyl_(1.15,-7.45,.45),cyl_(1.15,-7.62,1.0)],.045,'alu',sub=5,sides=12); HC=cyl_(1.15,-7.7,1.15); ex=np.array([math.cos(1.15),0,math.sin(1.15)]); ez=np.array([-math.sin(1.15),0,math.cos(1.15)])
    for u in (-1,1):
        for v in (-1,1): c=HC+ez*.42*u+np.array([0,.42*v,0])+ex*.05; Q=np.stack([ez,ex,np.cross(ez,ex)],1); X.lathe([(0,.0),(.20,.03),(.33,.085),(.40,.14),(.402,.15),(.39,.145),(.32,.095),(.19,.042),(0,.012)],'white',36,c=c,R=Q,smooth=60); X.tube([c+ex*.01,c+ex*.20],.006,'steel',sides=6); X.box(c+ex*.20,(.03,.03,.03),'steel',b=.004); X.tube([HC,c],.018,'alu',sides=8)
    X.box(HC,(.16,.16,.16),'aludull',b=.02,seg=3)
    # ---- gas gun: grip, twin puller nozzles out to the sides. Origin at the palm, barrel along -Z
    GUN.box((0,-.005,.0),(.034,.115,.040),'black',b=.012,R=rotm(-14,0,0),seg=4,sub=.03); GUN.box((0,.075,-.055),(.050,.052,.20),'aludull',b=.012,sub=.04,seg=3); GUN.box((0,.028,-.050),(.012,.050,.012),'red',b=.004,R=rotm(16,0,0),seg=2); GUN.tube([(0,.045,-.012),(0,.005,-.070),(0,.045,-.095)],.0045,'steel',sub=5,sides=8)
    GUN.tube([(-.30,.078,-.115),(-.15,.080,-.140),(0,.080,-.145),(.15,.080,-.140),(.30,.078,-.115)],.0105,'steel',sub=4,sides=10); 
    for sx in (-1,1): GUN.lathe([(.011,-.02),(.016,-.015),(.016,.0),(.009,.008),(.013,.024),(.026,.062),(.028,.064),(.022,.058),(.007,.02),(0,.018)],'heat',20,c=(sx*.305,.078,-.105),R=rotm(90,0,0)@rotm(0,0,0)); 
    GUN.lathe([(0,.0),(.034,.004),(.036,.02),(.036,.13),(.030,.15),(.012,.158),(0,.158)],'white',26,c=(0,.120,.02),R=rotm(-90,0,0)); GUN.tube([(0,.12,.02),(.02,.10,.07),(.05,.02,.11),(.09,-.10,.16)],.0085,'hose',sub=5,sides=10); GUN.lathe([(0,0),(.019,0),(.019,.012),(0,.012)],'paper',22,c=(.029,.085,-.02),R=rotm(0,0,-90))
    occ=occluders([(S,None,None),(X,None,None)]); occ2=occluders([(S,None,None),(X,None,None),(HD,None,None)]); A=Mesh(); A.merge(S); A.merge(X)
    Y=Mesh() # what casts shadows: the hull and anything bigger than a hand
    for src in (S,X):
        base=0; offs=[]; n0=0
        for v,f,m,sm,ti in zip(src.v,src.f,src.m,src.sm,src.tint):
            if np.linalg.norm(v.max(0)-v.min(0))>.30: Y.add(v,np.asarray(f)-n0,'white')
            n0+=len(v)
    if '--stats' in sys.argv: print(sum(len(f) for f in S.f),sum(len(f) for f in X.f),sum(len(f) for f in HD.f),sum(len(f) for f in GUN.f)); sys.exit()
    pack(ROOT+'/public/data/ship.bin',dict(ship=dict(mesh=A,occ=occ,maxd=.9,rays=72,simp=(.60,.0012),mid=(.55,.004)),shade=dict(mesh=Y,simp=(.12,.02)),door=dict(mesh=HD,occ=occluders([(HD,None,None)]),maxd=.25,simp=(.75,.0008),shadow=(.25,.01)),wglass=dict(mesh=GLS),gun=dict(mesh=GUN,occ=occluders([(GUN,None,None)]),maxd=.12,rays=64,simp=(.8,.0004))),
        extra=dict(rails=RAIL,handle=[list(map(float,p)) for p in HANDLE],hinge=[list(map(float,con(0,HB-.30,-.44,.0))),list(map(float,con(0,HB+.30,-.40,.0)))],hc=list(map(float,con(0,HB,0,0))),lamp=[list(map(float,LP+LD*.05)),list(map(float,LD))],quad=[float(QA[0]),QY],ta=TA))
