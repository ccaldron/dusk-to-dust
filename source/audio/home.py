import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
"""Sounds for the way home: Silent Night (Gruber, 1818) for strings, choir and bells; the sea; a helicopter."""
import sys; sys.argv=['x','none']; exec(open(ROOT+'/audio/music.py').read())
def choir(f,d,amp,pan=.5,seed=0):
    n=int(d*SR); T=t(n); r_=np.random.default_rng(seed); s=np.zeros((2,n))
    for v in range(5):
        dt_=1+r_.normal()*.0028; ph=r_.uniform(0,6.28); vib=np.cumsum(1+.0052*np.sin(2*np.pi*r_.uniform(4.6,5.6)*T+ph)*np.clip(T/.8,0,1))/SR; w=2*np.pi*f*dt_*vib; x=np.zeros(n)
        for h in range(1,15):
            q=f*h
            if q>4200: break
            fm=1/(1+((q-380)/160)**2)+.42/(1+((q-820)/190)**2)+.05/(1+((q-2550)/420)**2)+.02; x+=np.sin(w*h+ph*h)*fm/h**.35
        p=np.clip(pan+r_.uniform(-.32,.32),0,1); s[0]+=x*np.cos(p*np.pi/2); s[1]+=x*np.sin(p*np.pi/2)
    return s*env(n,.22,.40)*amp/2.3
def bell(f,d,amp,pan): 
    n=int(d*SR); T=t(n); s=sum(a*np.sin(2*np.pi*f*m*T)*np.exp(-T*k) for m,a,k in ((1,1,1.5),(2.0,.45,2.6),(3.01,.25,4.4),(4.1,.13,7),(5.43,.10,11)))*np.minimum(1,T/.002); return np.stack([s*np.cos(pan*np.pi/2),s*np.sin(pan*np.pi/2)])*amp
B=.90; MEL=[(67,1.5),(69,.5),(67,1),(64,3),(67,1.5),(69,.5),(67,1),(64,3),(74,2),(74,1),(71,3),(72,2),(72,1),(67,3),(69,2),(69,1),(72,1.5),(71,.5),(69,1),(67,1.5),(69,.5),(67,1),(64,3),(69,2),(69,1),(72,1.5),(71,.5),(69,1),(67,1.5),(69,.5),(67,1),(64,3),(74,2),(74,1),(77,1.5),(74,.5),(71,1),(72,3),(76,3),(72,1),(67,1),(64,1),(67,1.5),(65,.5),(62,1),(60,6)]
C=[48,55,60,64];G=[43,53,59,62];Fm=[41,53,57,60]; H=[(C,12),(G,6),(C,6),(Fm,6),(C,6),(Fm,6),(C,6),(G,6),(C,6),(C,3),(G,3),(C,8)]
tot=6+72*B+9; n=int(tot*SR); b=np.zeros((2,n)); TR=-2; T0=4.0; at=T0-3.4
place(b,pad([hz(m+TR) for m in C],int(7*SR),700,voices=5,amp=.10,seed=1,a=3,r=2.5),at)
at=T0; i=0
for c,l in H: d=l*B; place(b,pad([hz(m+TR) for m in c],int((d+1.6)*SR),900+400*min(1,(at-T0)/40),voices=6,amp=.15+.07*min(1,(at-T0)/45),seed=10+i,a=.9,r=1.5),max(0,at-.45)); place(b,pad([hz(c[0]-12+TR)],int((d+1.2)*SR),300,voices=3,amp=.10,seed=50+i,a=.8,r=1.2),max(0,at-.3)); at+=d; i+=1
at=T0; i=0; third={67:64,69:65,64:60,74:71,71:67,72:67,77:74,76:72,65:62,62:59,60:55}
for m,l in MEL:
    d=l*B; k=(at-T0)/(72*B); g=np.clip((k-.02)*9,.0,1); a=.085+.05*k; place(b,choir(hz(m+TR),d+.35,a,.5,100+i),at-.08); place(b,choir(hz(third[m]+TR),d+.35,a*.62*g,.34,200+i),at-.08); place(b,choir(hz(m-12+TR),d+.35,a*.50*g,.66,300+i),at-.08)
    place(b,bell(hz(m+12+TR),3.2,.040 if l>=1 else .028,.35+.3*(i%2)),at); at+=d; i+=1
for q,m in enumerate((72,79,84,88)): place(b,bell(hz(m+TR),5,.030,.3+.13*q),at-6*B+1.6+q*B*.75)
Tt=t(n); b*=np.clip((tot-Tt)/6,0,1); b=hp(b,60); out(verb(b,IRL,.62,False),'m_carol',br='80k')
# the sea against a rubber boat: sixteen seconds, looped
n=16*SR; x=rng.normal(size=(2,n)); Tt=t(n); s=lp(x,520,1)*.55*(.62+.38*np.sin(2*np.pi*Tt/8+1))+lp(hp(x,900,1),3800,1)*.10*(.55+.45*np.sin(2*np.pi*Tt/8+1.9)); b=np.zeros((2,n)); f=int(1.0*SR); s2=s.copy(); w=np.linspace(0,1,f); s2[:,:f]=s[:,:f]*w+s[:,-f:]*(1-w); b+=s2*.5
for k in range(26):
    d=rng.uniform(.10,.32); m=int(d*SR); T2=t(m); f0=rng.uniform(260,760); g=np.sin(2*np.pi*(f0*T2+f0*1.4*T2**2*rng.uniform(.4,1.6)))*np.exp(-T2*rng.uniform(12,26))*np.minimum(1,T2/.012)*rng.uniform(.03,.10); p=rng.uniform(.15,.85); place(b,np.stack([g*np.cos(p*1.57),g*np.sin(p*1.57)]),rng.uniform(0,15.9))
for k in range(9): m=int(rng.uniform(.5,1.1)*SR); T2=t(m); g=lp(hp(rng.normal(size=(2,m)),500),2600)*np.sin(np.pi*T2/T2[-1])**2*rng.uniform(.10,.22); place(b,g,k*1.77+rng.uniform(0,.4))
b=np.concatenate([b,b[:,:int(.2*SR)]],1); out(b*.8,'a_sea',.8,'64k')
# five blades and two turbines
n=8*SR; T2=t(n); bp=17.0; ph=(T2*bp)%1; chop=np.exp(-ph*9)*1.0+np.exp(-((ph-.5)**2)*60)*.12; x=rng.normal(size=n); f=int(.4*SR); w=np.linspace(0,1,f); lo=lp(x,190)*3.2; mid=lp(hp(x,300,1),1500,1)*.9; body=(lo*1.2+mid*.55)*chop+np.sin(2*np.pi*bp*2*T2)*.35*chop; wh=.045*np.sin(2*np.pi*1180*T2+.6*np.sin(2*np.pi*3.375*T2))+.03*np.sin(2*np.pi*2365*T2)+.018*np.sin(2*np.pi*3540*T2); y=body+wh+lp(hp(x,1800,1),6000,1)*.05; y[:f]=y[:f]*w+y[-f:]*(1-w); y=np.concatenate([y,y[:int(.2*SR)]]); out(np.stack([y,np.roll(y,int(.0009*SR))])*.5,'a_heli',.85,'64k')
import shutil
for q in ('m_carol','a_sea','a_heli'): shutil.copy(O+q+'.mp3',ROOT+'/public/data/')
