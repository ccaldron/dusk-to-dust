import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
"""Two faces for the ride home, from the public-domain MakeHuman base mesh (CC0): comm caps, dark glasses, a day's stubble. Saved small as men_raw.npz so the source meshes are not needed again."""
import sys; sys.path.insert(0,ROOT+'/models')
import geo; from geo import *
from scipy.ndimage import gaussian_filter
def newmat(n,*v):
    if n in MI: return
    M[n]=v; NAMES.append(n); MI[n]=len(NAMES)-1
newmat('skin',(1,1,1),.46,0,'none',1); newmat('capw',(.62,.60,.54),.95,0,'weave',22); newmat('capb',(.20,.105,.055),.95,0,'weave',22); newmat('shade',(.012,.013,.015),.05,0,'none',1); newmat('goldw',(.80,.56,.22),.22,1,'none',1); newmat('foam',(.03,.03,.032),.95,0,'grain',30); newmat('hair',(.115,.088,.066),.62,0,'brushed',16)
RAW=ROOT+'/models/men_raw.npz'; MH=os.environ.get('MAKEHUMAN','/home/claude/work/mh/')
def build_raw():
    V=[];g='';G={}
    for l in open(MH+'base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l[2:].strip()
        elif l.startswith('f '): G.setdefault(g,[]).append([int(p.split('/')[0])-1 for p in l.split()[1:]])
    V=np.array(V)
    def tgt(n):
        D=np.zeros_like(V)
        for l in open(MH+n+'.target'):
            q=l.split()
            if len(q)==4 and q[0]!='#': D[int(q[0])]=[float(x) for x in q[1:]]
        return D
    ey=[np.unique(np.array(sum(G[f'helper-{s}-eye'],[]))) for s in 'lr']; F=np.array([f for f in G['body'] if len(f)==4]); out={}
    for k,mix in dict(b=(('caucasian-male-old',.78),('caucasian-male-young',.22)),o=(('african-male-old',.35),('african-male-young',.65))).items():
        P=V+sum(w*tgt(n) for n,w in mix); J=P+tgt('mouth-open')*.55; e=(P[ey[0]].mean(0)+P[ey[1]].mean(0))/2; f=lambda X:(X-e)*.1*np.array([-1,1,-1])  # metres, facing -z, eyes at the origin
        P,J=f(P),f(J); r=np.hypot(P[:,0],P[:,2]-.085); keep=(P[:,1]>-.215)&((P[:,1]>-.125)|(r<.098)); Fk=F[keep[F].all(1)]; u,i=np.unique(Fk,return_inverse=True); out[k+'P']=P[u].astype('f4'); out[k+'J']=J[u].astype('f4'); out[k+'F']=i.reshape(-1,4).astype('i4'); print(k,len(u),len(Fk),P[u].min(0).round(3),P[u].max(0).round(3))
    np.savez_compressed(RAW,**out)
if not os.path.exists(RAW): build_raw()
Q=np.load(RAW); E0=np.array([0,.722,-.050]) # where the eyes sit in a suit
def head(k,skin,lips,stub,grey):
    P,J,F=Q[k+'P'].astype(float),Q[k+'J'].astype(float),Q[k+'F']; T=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); n=vnormals(P,T)
    if (n*P).sum(1).mean()<0: T=T[:,::-1]; n=-n
    nj=vnormals(J,T); x,y,z=P.T; r=np.random.default_rng(5); ph=r.uniform(0,6.28,(18,3)); fr=r.normal(size=(18,3))*130; no=sum(np.sin(P@fr[i]+ph[i,0]) for i in range(18))/4.2
    fz=-z; col=np.tile(np.array(skin),(len(P),1)); g=lambda cx,cy,sx,sy:np.exp(-((np.abs(x)-cx)/sx)**2-((y-cy)/sy)**2)*(fz>-.01)
    red=.5*g(.040,-.040,.022,.020)+.55*g(0,-.034,.013,.018)+.2*g(0,.055,.05,.02); col*=1+red[:,None]*np.array([.06,-.13,-.15]); jaw=np.clip((-.045-y)/.02,0,1)*np.clip((y+.150)/.03,0,1)*(fz>-.055); must=g(0,-.056,.026,.0065); st=np.clip(jaw*.8+must,0,1)*(1-np.clip(g(0,-.074,.024,.012)*1.4,0,1)); col*=1-st[:,None]*stub*(np.array([.42,.36,.28])+.10*no[:,None]); lp=np.clip(np.exp(-(x/.022)**4-((y+.0735)/.0085)**2)*1.35-.18,0,1)*(fz>.0); col=col*(1-lp[:,None])+np.array(lips)*lp[:,None]; col*=1+.045*no[:,None]; brow=np.clip(np.exp(-((np.abs(x)-.031)/.018)**4-((y-.0215-.05*(np.abs(x)-.03))/.0052)**2)*1.5-.2,0,1)*(fz>0); col=col*(1-brow[:,None]*.75)+np.array(grey)*brow[:,None]*.75; neck=np.clip((-.150-y)/.03,0,1); col*=1-.18*neck[:,None]
    # the cap is grown from the head's own shape, smoothed so ears do not show
    C=np.array([0,.018,.088]); d=P-C; R=np.linalg.norm(d,axis=1); d/=R[:,None]; nt,nf=72,44; TH=np.linspace(0,2*math.pi,nt,endpoint=False); FI=np.linspace(0,math.pi,nf); S=np.zeros((nf,nt)); dirs=np.array([[[math.sin(f)*math.sin(t),math.cos(f),-math.sin(f)*math.cos(t)] for t in TH] for f in FI]); c=dirs.reshape(-1,3)@d.T; w=np.exp((c-1)*420); S=((w@R)/np.maximum(w.sum(1),1e-9)).reshape(nf,nt); S=gaussian_filter(np.concatenate([S]*3,1),(1.6,1.6))[:,nt:2*nt]; ear=np.zeros_like(S)
    m=Mesh(); X=C+dirs*(S[...,None]+.0112); fx=lambda p:((p[...,0]/.074)**2+((p[...,1]+.045)/.112)**2) # face opening
    face=(fx(X)<1)&(X[...,2]<.075); low=X[...,1]<-.135; idx=lambda i,j:i*nt+j%nt; FF=[];MM=[]
    for i in range(nf-1):
        for j in range(nt):
            q=[(i,j),(i,(j+1)%nt),(i+1,(j+1)%nt),(i+1,j)]
            if any(face[a] or low[a] for a in q): continue
            p=np.mean([X[a] for a in q],0); FF.append((idx(i,j),idx(i,j+1),idx(i+1,j+1),idx(i+1,j))); jj=(j+.5)/nt*2*math.pi; MM.append(abs(math.sin(jj))>.50 and i>=12)
    FF=np.array(FF);MM=np.array(MM); XP=X.reshape(-1,3); 
    for f in (0,1): m.add(XP,[tuple(q) for q in FF[MM==f]],('capw','capb')[f],smooth=70); m.sm[-1][:]=70
    # its bound edge, round the face and under the chin
    ring=[]
    for t in np.linspace(0,2*math.pi,64,endpoint=False):
        o=np.array([.074*1.03*math.sin(t),-.045+.112*1.03*math.cos(t)]); best=X.reshape(-1,3); q=np.hypot(best[:,0]-o[0],best[:,1]-o[1])+(best[:,2]>.10)*9; k4=np.argsort(q)[:4]; zc=best[k4,2].mean(); ring.append([o[0],o[1],zc-.001])
    ring=np.array(ring); ring[:,2]=gaussian_filter(np.concatenate([ring[:,2]]*3),2.0)[64:128]; m.tube(ring,.0052,'capw',sides=8,closed=True)
    for s in (-1,1):
        e=np.array([s*.082,-.030,.082]); rr=rotm(0,0,-s*90); m.lathe([(0,.026),(.020,.025),(.031,.017),(.034,.004),(.033,-.012)],'capb',22,c=e+np.array([s*-.004,0,0]),R=rr,smooth=60); m.tube([e+[s*.012,-.018,-.018],e+[s*.006,-.045,-.055],np.array([s*.034,-.090,-.052]),np.array([s*.012,-.082,-.066])],.0020,'foam',sub=5,sides=6); m.lathe([(0,-.007),(.0045,-.004),(.0045,.004),(0,.007)],'foam',9,c=(s*.012,-.082,-.066),R=rotm(0,0,90)); m.tube([e+[0,-.030,0],np.array([s*.050,-.118,.02]),np.array([s*.0,-.140,-.012])],.0048,'capw',sub=6,sides=7)
    # aviator glasses
    zf=lambda a,b:P[np.argsort(np.hypot(P[:,0]-a,P[:,1]-b)+(P[:,2]>.05)*9)[:5],2].min()
    for s in (-1,1):
        o=[]
        for t in np.linspace(0,2*math.pi,30,endpoint=False): a=math.cos(t);b=math.sin(t); o.append((s*(.0325+.0275*a*(1+.10*b)),-.003+(.0205 if b>0 else .0265)*b+(-.003*a if b<0 else 0)))
        z0=min(zf(s*.032,.012),zf(s*.010,-.004))-.006; Z=lambda a:z0+((abs(a)-.012)/.05)**2*.019; Lp=[(0,0,0)]; c_=np.array([s*.0325,-.005]); V=[[c_[0],c_[1],Z(c_[0])]]+[[c_[0]+(a-c_[0])*q,c_[1]+(b-c_[1])*q,Z(c_[0]+(a-c_[0])*q)-.0012*(1-q*q)] for q in (.5,1) for a,b in o]; N=30; f=[(0,i+1,(i+1)%N+1) for i in range(N)]+[(i+1,N+i+1,N+(i+1)%N+1,(i+1)%N+1) for i in range(N)]; m.add(V,f,'shade',smooth=80); m.tube([[a,b,Z(a)-.0004] for a,b in o],.0011,'goldw',sides=5,closed=True); m.tube([[s*.060,.008,Z(.060)],[s*.071,.008,Z(.060)+.012],[s*.079,-.002,.060]],.0011,'goldw',sub=4,sides=5)
        zb=z0
    m.tube([[-.0085,.006,zb+.001],[0,.0085,zb-.001],[.0085,.006,zb+.001]],.0011,'goldw',sub=3,sides=5); m.tube([[-.018,.0165,zb+.001],[.018,.0165,zb+.001]],.0010,'goldw',sides=5)
    if k=='b': # a moustache nobody at Houston has ever approved of
        for s in (-1,1):
            pts=[]
            for u in np.linspace(0,1,7): a=s*(-.0035+.0385*u); b=-.0555-.0045*u-.012*u**2.2; pts.append([a,b,zf(a,b)-.0035+.001*u])
            for q in range(3): m.tube(np.array(pts)+[0,.0042-.0042*q,.0006*abs(q-1)-.0014],[.0040,.0052,.0056,.0054,.0048,.0036,.0014],'hair',sides=9,sub=0)
    return P,J,n,nj,T,col,m
def flesh(P,J,n,nj,T,col,m): # one part: the skin moves its jaw, the rest does not
    V0,N0,U0,mm,tt,F0=m.arrays(); lo=P; pos=np.concatenate([P,V0])+E0; jw=np.concatenate([J,V0+np.where((V0[:,1]<-.075)[:,None]&(V0[:,2]<.02)[:,None],0,0)])+E0; nn=np.concatenate([n,N0]); n2=np.concatenate([nj,N0]); c=np.concatenate([col,np.array([M[k][0] for k in NAMES])[mm]*tt[:,None]]); rm=np.concatenate([np.tile([M['skin'][1],0,0],(len(P),1)),np.array([[M[k][1],M[k][2],D[M[k][3]]/255.] for k in NAMES])[mm]]); ds=np.array([M[k][4] for k in NAMES])[mm]; uv=np.concatenate([np.zeros((len(P),2)),U0*ds[:,None]]); return pos,jw,nn,n2,c,rm,uv,np.concatenate([T,F0+len(P)]),len(P)
def octa(N): nn=N/np.maximum(np.abs(N).sum(1,keepdims=True),1e-9); ox=np.where(nn[:,2]>=0,nn[:,0],(1-np.abs(nn[:,1]))*np.where(nn[:,0]>=0,1,-1)); oy=np.where(nn[:,2]>=0,nn[:,1],(1-np.abs(nn[:,0]))*np.where(nn[:,1]>=0,1,-1)); return np.round(np.stack([ox,oy],1)*32767).astype('<i2')
def save(path):
    head_=[];blob=b''
    for name,a in dict(headb=('b',(.43,.245,.160),(.33,.150,.120),.80,(.16,.13,.11)),heado=('o',(.155,.078,.046),(.150,.062,.050),.30,(.02,.017,.015))).items():
        pos,jw,nn,n2,c,rm,uv,T,ns=flesh(*head(*a)); ao=np.concatenate([np.ones(ns),np.ones(len(pos)-ns)]); ao=ambient(pos,nn,(pos,T),64,.10,.0015); ao=np.clip(ao*1.25,0,1); mn=np.minimum(pos.min(0),jw.min(0));sc=np.maximum(pos.max(0),jw.max(0))-mn; q=lambda X:np.round((X-mn)/sc*65535).astype('<u2').tobytes(); wr=np.floor(uv.min(0)); u=np.clip(np.round((uv-wr)*512),-32768,32767).astype('<i2'); A=[('position',q(pos),3,'u2'),('oct',octa(nn).tobytes(),2,'i2'),('pos2',q(jw),3,'u2'),('oct2',octa(n2).tobytes(),2,'i2'),('uv',u.tobytes(),2,'i2'),('col',np.concatenate([np.round(np.clip(c,0,1)**.5*255),np.round(ao*255)[:,None]],1).astype('u1').tobytes(),4,'u1'),('par',np.concatenate([np.round(rm*255),np.zeros((len(rm),1))],1).astype('u1').tobytes(),4,'u1')]; h=dict(name=name,nv=len(pos),ni=int(T.size),i32=False,min=mn.tolist(),size=sc.tolist(),pivot=[0,0,0],attr=[],skin=ns)
        for k,b,sz,ty in A: b+=b'\0'*(-len(b)%4); h['attr'].append([k,len(blob),sz,ty]); blob+=b
        b=T.astype('<u2').tobytes(); b+=b'\0'*(-len(b)%4); h['idx']=len(blob); blob+=b; head_.append(h); print(name,len(pos),len(T))
    J=json.dumps(dict(parts=head_,extra=dict(eyes=E0.tolist())),separators=(',',':')).encode(); J+=b' '*(-len(J)%4); g=gzip.compress(np.array([len(J)],'<u4').tobytes()+J+blob,9,mtime=0); open(path,'wb').write(g); print('men.bin',len(g)//1024,'KB')
if __name__=='__main__': save(ROOT+'/public/data/men.bin')
