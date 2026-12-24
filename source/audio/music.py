import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# Original score, synthesised. Three loops that share a key and tempo, a sunrise swell, and the ascent cue.
import numpy as np, subprocess, sys
from scipy.signal import fftconvolve, butter, sosfilt
SR=44100; O=ROOT+'/audio/raw/'; rng=np.random.default_rng(11)
def hz(m): return 440*2**((m-69)/12)
def t(n): return np.arange(n)/SR
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),output='sos'),x,axis=-1)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x,axis=-1)
def env(n,a,r): e=np.ones(n); A=int(a*SR);R=int(r*SR); e[:A]=.5-.5*np.cos(np.pi*np.arange(A)/A); e[-R:]*=.5+.5*np.cos(np.pi*np.arange(R)/R); return e
def ir(sec,bright=5200,seed=1):
    r=np.random.default_rng(seed); n=int(sec*SR); x=r.normal(size=(2,n)); T=t(n); out=np.zeros((2,n))
    for f0,f1,rt in ((60,500,sec*.95),(500,2200,sec*.75),(2200,bright,sec*.42)): out+=sosfilt(butter(2,[f0/(SR/2),f1/(SR/2)],'band',output='sos'),x,axis=-1)*np.exp(-6.9*T/rt)
    out[:, :int(.012*SR)]=0; return out/np.sqrt((out**2).sum(1,keepdims=True))
IRL=ir(5.5); IRS=ir(2.2,7000,2)
def verb(x,I,wet,loop=True):
    n=x.shape[1]; y=np.stack([fftconvolve(x[c],I[c]) for c in (0,1)]); 
    if loop: m=y.shape[1]-n; y2=y[:,:n].copy(); y2[:,:m]+=y[:,n:n+m] if m<=n else 0; y=y2
    else: y=y[:,:n]
    return x+wet*y
def pad(freqs,n,cut=900,det=.0032,voices=5,a=3.5,r=3.5,amp=.1,seed=0,wob=.25):
    r_=np.random.default_rng(seed); T=t(n); L=np.zeros((2,n)); 
    for f in freqs:
        for v in range(voices):
            d=1+det*(v-(voices-1)/2)/((voices-1)/2)*r_.uniform(.7,1.2); ph=r_.uniform(0,6.28); vib=.0009*np.sin(2*np.pi*r_.uniform(.08,.3)*T+ph); w=2*np.pi*f*d*T+f*d*vib*6; lfo=1+wob*np.sin(2*np.pi*r_.uniform(.04,.13)*T+ph); s=np.zeros(n)
            for h in range(1,13):
                if f*h>7000: break
                c=cut*(1+.35*np.sin(2*np.pi*.031*T+ph)); s+=np.sin(w*h+ph*h)/h/(1+(f*h/c)**2.4)
            p=.5+.42*np.sin(v*2.4+f); L[0]+=s*lfo*np.cos(p*np.pi/2); L[1]+=s*lfo*np.sin(p*np.pi/2)
    return L*env(n,a,r)*amp/np.sqrt(len(freqs)*voices)
def air(freqs,n,amp,seed,a=4,r=4,q=60): # breathy resonances
    r_=np.random.default_rng(seed); o=np.zeros((2,n)); 
    for f in freqs:
        for c in (0,1): b=f/q; o[c]+=sosfilt(butter(1,[(f-b)/(SR/2),(f+b)/(SR/2)],'band',output='sos'),r_.normal(size=n))*3.2
    return o*env(n,a,r)*amp
def place(buf,x,at):
    i=int(at*SR); n=buf.shape[1]; m=x.shape[1]; e=min(m,n-i); buf[:,i:i+e]+=x[:,:e]
    if e<m: buf[:,:m-e]+=x[:,e:] # wrap for loops
def pluck(f,d,cut0,amp,pan,seed=0,drive=1.3):
    n=int(d*SR); T=t(n); s=np.zeros(n); r_=np.random.default_rng(seed)
    for dt_ in (-.0025,.0025): 
        for h in range(1,16):
            if f*h>9000: break
            s+=np.sin(2*np.pi*f*(1+dt_)*h*T+h*r_.uniform(0,.4))/h*np.exp(-T*(2.2+f*h/cut0*5.5))
    s=np.tanh(s*drive)*np.minimum(1,T/.003)*np.minimum(1,(d-T)/.02); return np.stack([s*np.cos(pan*np.pi/2),s*np.sin(pan*np.pi/2)])*amp
def out(x,name,peak=.86,br='96k'):
    x=np.tanh(x*1.05); x=x/np.abs(x).max()*peak; y=(x.T*32767).astype('<i2').tobytes(); subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-b:a',br,O+name+'.mp3'],input=y,check=True); print(name,'%.1fs'%(x.shape[1]/SR),flush=True)
LEN=64; N=LEN*SR; CH=[[38,50,57,60,64],[34,46,53,57,62],[41,48,53,57,67],[36,48,55,62,64]] # Dm9, Bbmaj7, F/A-ish add9, C add9
which=sys.argv[1:] or ['vast','pulse','danger','sunrise','finale']
if 'vast' in which:
    b=np.zeros((2,N)); 
    for k,c in enumerate(CH): place(b,pad([hz(m) for m in c],int(20*SR),700,amp=.17,seed=k,a=5,r=5),k*16-2 if k else LEN-2); place(b,pad([hz(c[1]+24),hz(c[3]+12)],int(19*SR),2100,voices=3,amp=.030,seed=20+k,a=7,r=7),k*16-1 if k else LEN-1); place(b,air([hz(c[2]+12),hz(c[4]+12)],int(19*SR),.020,30+k,a=6,r=6),k*16-1 if k else LEN-1)
    for i,(at,m) in enumerate(((5,81),(13,76),(22,77),(29,74),(37,79),(45,72),(54,76),(60,74))): place(b,pluck(hz(m),4,2600,.030,.3+.4*(i%2),i,.8),at)
    out(verb(b,IRL,.55),'m_vast')
if 'pulse' in which:
    b=np.zeros((2,N)); bpm=90; st=60/bpm/4; pat=[0,12,7,12,0,15,7,12,0,12,10,12,3,12,7,15]
    for k,c in enumerate(CH):
        root=c[0]; q=[0,12,7,12,0,16,7,12,0,12,14,12,4,12,7,16] if k else pat
        for s in range(int(16/st)): at=k*16+s*st; a=.105*(1 if s%4==0 else .62 if s%2==0 else .42)*(.75+.25*np.sin(s*.13)); place(b,pluck(hz(root+12+q[s%16]),.34,900+700*(.5+.5*np.sin(2*np.pi*(at)/32)),a,.5+.32*np.sin(s*1.7),s),at)
        for s in range(int(16/(st*4))): place(b,pluck(hz(root),.8,420,.24,.5,s,2.0),k*16+s*st*4)
        for s in range(int(16/(st*2))):
            n=int(.09*SR); x=hp(rng.normal(size=(2,n)),6500)*np.exp(-t(n)*60)*(.020 if s%2 else .011); place(b,x,k*16+s*st*2)
    for bar in range(24): n=int(.42*SR); T=t(n); x=np.sin(2*np.pi*(46*T+26*(1-np.exp(-T*28))/28*2.2))*np.exp(-T*9)*.34; place(b,np.stack([x,x]),bar*LEN/24)
    out(verb(b,IRS,.20),'m_pulse')
if 'danger' in which:
    b=np.zeros((2,N)); place(b,pad([hz(26),hz(38),hz(39.0)],N,300,amp=.26,seed=3,a=.05,r=.05,wob=.5),0); 
    for k in range(4): place(b,pad([hz(74+(k%2)),hz(75+(k%2)),hz(81)],int(17*SR),2600,voices=4,det=.006,amp=.045,seed=60+k,a=7,r=7),k*16-.5 if k else LEN-.5); place(b,air([hz(62),hz(63)],int(17*SR),.024,70+k,a=6,r=6,q=90),k*16-.5 if k else LEN-.5)
    for s in range(LEN): n=int(.05*SR); x=hp(rng.normal(size=(2,n)),2800)*np.exp(-t(n)*150)*(.075 if s%2 else .05); place(b,x,s); f=pluck(hz(38),.5,300,.10,.5,s,2.2); place(b,f,s)
    e=b[:, :int(.05*SR)]; out(verb(b,IRL,.45),'m_danger')
if 'sunrise' in which:
    n=int(27*SR); b=np.zeros((2,n)); T=t(n); sw=np.clip(T/9,0,1)**2.2*np.clip((27-T)/12,0,1)**1.1
    b+=pad([hz(m) for m in (38,45,50,57,62,66,69)],n,2600,voices=6,amp=.42,seed=5,a=.5,r=6)*sw; b+=pad([hz(m) for m in (74,78,81,88)],n,5200,voices=4,amp=.11,seed=6,a=3,r=8)*np.clip((T-5)/6,0,1); b+=air([hz(74),hz(81),hz(86)],n,.035,8,a=6,r=9)
    for i,(at,m) in enumerate(((8.6,74),(9.2,81),(9.8,86),(11.0,88),(12.4,90),(14.2,93),(16.4,86))): place(b,pluck(hz(m),4,4200,.055,.25+.5*(i%2),i,.8),at)
    k=int(.9*SR); T2=t(k); x=np.sin(2*np.pi*(38*T2+30*(1-np.exp(-T2*14))/14*2))*np.exp(-T2*4)*.6; place(b,np.stack([x,x]),8.6); out(verb(b,IRL,.60,False),'m_sunrise')
if 'finale' in which:
    D=92; n=D*SR; b=np.zeros((2,n)); T=t(n); PR=[[38,50,57,62,66],[37,49,57,61,64],[35,47,54,62,66],[31,43,55,59,62],[42,50,57,62,66],[31,47,55,62,69],[33,45,57,62,64],[33,45,57,61,64],[38,50,57,62,66],[31,43,59,62,66],[38,50,57,66,69]]; at=[0,8,16,24,32,40,48,54,60,70,78]
    for i,c in enumerate(PR):
        e=at[i+1] if i+1<len(at) else D; d=e-at[i]+3; g=[.10,.12,.15,.18,.22,.27,.31,.35,.40,.26,.20][i]; cut=[500,620,800,1000,1300,1700,2100,2600,3200,1700,1100][i]; place(b,pad([hz(m) for m in c],min(int(d*SR),n-int(max(0,at[i]-1)*SR)),cut,voices=6,amp=g,seed=i,a=2.2,r=3),max(0,at[i]-1)); 
        if 4<=i<=8: place(b,pad([hz(c[3]+12),hz(c[4]+12)],int((d-1)*SR),4200,voices=4,amp=g*.30,seed=40+i,a=2,r=3),max(0,at[i]-.5))
    st=60/96/4; s=0; tt=14.0
    while tt<70: i=max(k for k in range(len(at)) if at[k]<=tt); c=PR[i]; a=.03+.11*np.clip((tt-14)/40,0,1); a*=1 if tt<62 else np.clip((70-tt)/8,0,1); q=[c[1],c[2],c[3],c[4],c[3]+12,c[4],c[3],c[2]][s%8]; place(b,pluck(hz(q+12),.5,700+tt*42,a*(1 if s%4==0 else .6),.5+.36*np.sin(s*1.3),s),tt); tt+=st; s+=1
    tt=24.0
    while tt<68: k=int(.5*SR); T2=t(k); a=.12+.30*np.clip((tt-24)/34,0,1); x=np.sin(2*np.pi*(44*T2+30*(1-np.exp(-T2*26))/26*2))*np.exp(-T2*8)*a; place(b,np.stack([x,x]),tt); tt+=60/96*(2 if tt<44 else 1)
    mel=[(60,74,3),(63,78,2),(65,81,4.5),(70,79,2.5),(72.5,78,2.5),(75,74,3),(78,76,2),(80,78,2),(82,74,8)]
    for a_,m,d in mel: place(b,pad([hz(m),hz(m-12)],int((d+2)*SR),3600,voices=5,amp=.17,seed=int(a_*7),a=.35,r=1.8,wob=.1),a_); place(b,pluck(hz(m+12),4,3000,.05,.6,int(a_),.8),a_)
    b*=np.clip((D-T)/7,0,1); out(verb(b,IRL,.55,False),'m_finale')
