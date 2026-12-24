"""Small mesh toolkit for the vehicle and suit scripts. Units metres, Y up, -Z forward (three.js axes)."""
import numpy as np, ctypes, gzip, json, os, math
HERE=os.path.dirname(os.path.abspath(__file__)); _ao=ctypes.CDLL(HERE+'/libao.so')
# material: colour (linear), roughness, metalness, detail layer, detail scale (repeats per metre)
D=dict(none=0,weave=1,brushed=2,foil=3,cloth=4,web=5,grain=6,mesh=7)
M=dict(
 beta=((.74,.73,.695),.95,0,'cloth',3.2), betaflat=((.72,.71,.675),.95,0,'weave',14), alu=((.60,.60,.605),.42,1,'brushed',3.2), aludull=((.40,.405,.41),.58,.85,'brushed',2.6), graypaint=((.255,.262,.268),.62,0,'grain',5),
 white=((.72,.72,.70),.55,0,'grain',4), gold=((.95,.62,.26),.26,1,'foil',2.4), silver=((.86,.87,.89),.24,1,'foil',2.2), kapton=((.62,.30,.07),.32,.7,'foil',2.6), black=((.022,.022,.024),.62,0,'grain',6), rubber=((.035,.035,.036),.85,0,'grain',9),
 fender=((.36,.215,.10),.6,0,'grain',4), web=((.47,.42,.32),.92,0,'web',9), titan=((.40,.385,.36),.5,.9,'brushed',5), red=((.50,.035,.025),.38,.55,'grain',8), blue=((.03,.10,.42),.36,.55,'grain',8), glove=((.33,.36,.385),.93,0,'web',26), silicone=((.13,.215,.33),.55,0,'grain',14),
 panel=((.052,.055,.060),.62,0,'grain',9), stripe=((.52,.04,.03),.9,0,'weave',14), tape=((.55,.545,.52),.45,.1,'cloth',5), paper=((.62,.57,.43),.9,0,'cloth',5), lens=((.85,.9,.95),.08,0,'none',1), orange=((.80,.21,.02),.7,0,'weave',10), plastic=((.045,.20,.34),.45,0,'grain',3), porcelain=((.70,.70,.68),.22,0,'none',1), steel=((.52,.51,.49),.36,1,'brushed',6), hose=((.62,.62,.60),.8,0,'web',14), bluecloth=((.06,.12,.33),.93,0,'weave',14), char=((.03,.028,.026),.9,.2,'grain',5), wood=((.35,.2,.08),.7,0,'grain',5))
def rotm(rx=0,ry=0,rz=0):
    a,b,c=map(math.radians,(rx,ry,rz)); X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]); Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]); return Y@X@Z
def norm(v): v=np.asarray(v,float); return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
class Mesh:
    """triangle soup grouped by part; every add() carries its own material"""
    def __init__(s): s.v=[];s.f=[];s.m=[];s.uv=[];s.sm=[];s.n=0;s.tint=[];s.nr=[]
    def add(s,v,f,mat,uv=None,smooth=40,tint=1.0,R=None,t=None,nor=None):
        v=np.asarray(v,float); 
        if R is not None: v=v@np.asarray(R).T
        if t is not None: v=v+np.asarray(t,float)
        if isinstance(f,np.ndarray) and f.shape[1]==3: tri=f
        else:
            tri=[]
            for q in f:
                for k in range(1,len(q)-1): tri.append((q[0],q[k],q[k+1]))
            tri=np.asarray(tri,int)
        if tri.size==0: return s
        s.v.append(v); s.f.append(tri+s.n); s.n+=len(v); s.m.append(np.full(len(tri),MI[mat]) if isinstance(mat,str) else np.asarray(mat)); s.nr.append(None if nor is None else (np.asarray(nor)@np.asarray(R).T if R is not None else np.asarray(nor))); s.sm.append(np.full(len(tri),smooth,float)); s.tint.append(np.full(len(tri),tint,float)); s.uv.append(None if uv is None else np.asarray(uv,float)); return s
    def merge(s,o,R=None,t=None,mirror=None):
        base=s.n
        for v,f,m,sm,ti,uv,nr in zip(o.v,o.f,o.m,o.sm,o.tint,o.uv,o.nr):
            v=v.copy(); f=f.copy()
            nr=None if nr is None else nr.copy()
            if mirror is not None:
                v[:,mirror]*=-1; f=f[:,::-1]
                if nr is not None: nr[:,mirror]*=-1
            if R is not None and nr is not None: nr=nr@np.asarray(R).T
            if R is not None: v=v@np.asarray(R).T
            if t is not None: v=v+np.asarray(t,float)
            s.v.append(v); s.f.append(f+base); s.m.append(m); s.sm.append(sm); s.tint.append(ti); s.uv.append(uv); s.nr.append(nr)
        s.n+=o.n; return s
    # ---- primitives ----
    def box(s,c,size,mat,b=.006,R=None,sub=None,tint=1.0,seg=2):
        h=np.asarray(size,float)/2; b=min(b,h.min()*.95); c=np.asarray(c,float)
        # rounded box from a subdivided cube: clamp to inner box, push out by b
        ax=[]
        for k in range(3):
            i=h[k]-b; n=1 if sub is None else max(1,int(round(2*i/sub))); a=np.linspace(-i,i,n+1); e=[math.tan(t) for t in np.linspace(0,math.pi/4,seg+1)[1:]] if b>0 else []; ax.append(np.concatenate([[-i-b*x for x in e[::-1]],a,[i+b*x for x in e]]))
        V=[];F=[];n=0
        for k in range(3):
            u,w=(k+1)%3,(k+2)%3
            for sg in (-1,1):
                U,W=np.meshgrid(ax[u],ax[w],indexing='ij'); P=np.zeros(U.shape+(3,)); P[...,u]=U;P[...,w]=W;P[...,k]=sg*h[k]; inner=np.clip(P,-(h-b),h-b); d=P-inner; l=np.linalg.norm(d,axis=-1,keepdims=True); P=inner+d/np.maximum(l,1e-9)*b if b>0 else P
                a,q=U.shape; V.append(P.reshape(-1,3)); idx=np.arange(a*q).reshape(a,q)+n; n+=a*q
                for i in range(a-1):
                    for j in range(q-1):
                        f=(idx[i,j],idx[i+1,j],idx[i+1,j+1],idx[i,j+1]); F.append(f if sg>0 else f[::-1])
        V=np.concatenate(V); 
        if R is not None: V=V@np.asarray(R).T
        return s.add(V+c,F,mat,smooth=50,tint=tint)
    def tube(s,pts,r,mat,sides=8,caps=True,closed=False,smooth=60,sub=0,tint=1.0,rfun=None):
        p=np.asarray(pts,float)
        if sub: p=catmull(p,sub,closed)
        n=len(p)
        if np.ndim(r) and len(r)!=n: r=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(r)),r)
        T=np.gradient(p,axis=0) if not closed else np.roll(p,-1,0)-np.roll(p,1,0); T=norm(T); a=np.array([0,1,0.]) if abs(T[0][1])<.9 else np.array([1.,0,0]); N=norm(np.cross(T[0],a)); fr=[]
        for i in range(n):
            N=norm(N-T[i]*np.dot(N,T[i])); fr.append((N.copy(),np.cross(T[i],N)))
        V=[]; ang=np.linspace(0,2*math.pi,sides,endpoint=False)
        for i in range(n):
            R=(r[i] if np.ndim(r) else r)*(rfun(i/(n-1)) if rfun else 1); A,B=fr[i]; V.append(p[i]+R*(np.cos(ang)[:,None]*A+np.sin(ang)[:,None]*B))
        V=np.concatenate(V); F=[]; m=n if closed else n-1
        for i in range(m):
            for j in range(sides):
                a0=i*sides+j;b0=i*sides+(j+1)%sides;a1=((i+1)%n)*sides+j;b1=((i+1)%n)*sides+(j+1)%sides; F.append((a0,b0,b1,a1))
        if caps and not closed: F.append(tuple(range(sides))[::-1]); F.append(tuple((n-1)*sides+j for j in range(sides)))
        return s.add(V,F,mat,smooth=smooth,tint=tint)
    def lathe(s,prof,mat,seg=24,c=(0,0,0),R=None,smooth=40,a0=0,a1=360,tint=1.0):
        """prof: (radius, height) pairs, revolved round Y"""
        pr=np.asarray(prof,float); full=abs(a1-a0)>=359.9; k=seg if full else seg+1; an=np.radians(np.linspace(a0,a1,seg+1))[:k]; V=[]
        for r,h in pr: V.append(np.stack([r*np.cos(an),np.full(k,h),r*np.sin(an)],1))
        V=np.concatenate(V); F=[]
        for i in range(len(pr)-1):
            for j in range(seg):
                j2=(j+1)%k; q=(i*k+j,(i+1)*k+j,(i+1)*k+j2,i*k+j2)
                if pr[i][0]<1e-6: q=(i*k+j,(i+1)*k+j,(i+1)*k+j2)
                elif pr[i+1][0]<1e-6: q=(i*k+j,(i+1)*k+j,i*k+j2)
                F.append(q)
        if R is not None: V=V@np.asarray(R).T
        return s.add(V+np.asarray(c,float),F,mat,smooth=smooth,tint=tint)
    def cyl(s,a,b,r,mat,sides=16,bev=.002,tint=1.0,r2=None):
        a=np.asarray(a,float);b=np.asarray(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; r2=r if r2 is None else r2; bev=min(bev,r*.5,L*.4,r2*.5+1e-6); x=norm(np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0])); z=np.cross(x,d); R=np.stack([x,d,z],1)
        return s.lathe([(0,0),(r-bev,0),(r,bev),(r2,L-bev),(r2-bev,L),(0,L)],mat,sides,c=a,R=R,smooth=35,tint=tint)
    def grid(s,P,mat,smooth=80,two=False,uv=None,tint=1.0,flip=False):
        P=np.asarray(P,float); a,b=P.shape[:2]; idx=np.arange(a*b).reshape(a,b); F=[]
        for i in range(a-1):
            for j in range(b-1): F.append((idx[i,j],idx[i,j+1],idx[i+1,j+1],idx[i+1,j]) if flip else (idx[i,j],idx[i+1,j],idx[i+1,j+1],idx[i,j+1]))
        V=P.reshape(-1,3); s.add(V,F,mat,uv=uv,smooth=smooth,tint=tint)
        if two: s.add(V,[f[::-1] for f in F],mat,uv=uv,smooth=smooth,tint=tint)
        return s
    def shell(s,P,th,mat,smooth=60,tint=1.0):
        """thickened grid with closed rim"""
        P=np.asarray(P,float); n=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); n=norm(n); Q=P-n*th; s.grid(P,mat,smooth,tint=tint); s.grid(Q,mat,smooth,flip=True,tint=tint)
        def rim(a,b,fl): s.grid(np.stack([a,b]),mat,30,flip=fl,tint=tint)
        rim(P[0],Q[0],False); rim(P[-1],Q[-1],True); rim(P[:,0],Q[:,0],True); rim(P[:,-1],Q[:,-1],False); return s
    # ---- finishing ----
    def arrays(s):
        V=np.concatenate(s.v); F=np.concatenate(s.f); m=np.concatenate(s.m); sm=np.concatenate(s.sm); ti=np.concatenate(s.tint)
        uv=np.concatenate([np.full((len(v),2),np.nan) if u is None else u for v,u in zip(s.v,s.uv)])
        a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; fn=np.cross(b-a,c-a); ar=np.linalg.norm(fn,axis=1); k=ar>1e-12; F,m,sm,fn,ar,ti=F[k],m[k],sm[k],fn[k],ar[k],ti[k]; un=fn/ar[:,None]
        # weld by position for smoothing, keep creases sharper than the smoothing angle
        key=np.round(V*2e4).astype(np.int64); _,w=np.unique(key,axis=0,return_inverse=True); w=w.ravel(); cor=w[F].ravel(); fi=np.repeat(np.arange(len(F)),3); order=np.argsort(cor,kind='stable'); cs=cor[order]; st=np.r_[0,np.nonzero(np.diff(cs))[0]+1,len(cs)]
        CN=np.zeros((len(F)*3,3)); cosm=np.cos(np.radians(sm))
        for i in range(len(st)-1):
            o=order[st[i]:st[i+1]]; f=fi[o]; U=un[f]; W=fn[f]; dt=U@U.T; ok=dt>=np.minimum(cosm[f][:,None],cosm[f][None,:])-1e-6; same=(m[f][:,None]==m[f][None,:])|True; CN[o]=(ok&same).astype(float)@W
        CN=norm(CN); NR=np.concatenate([np.full((len(v),3),np.nan) if n is None else n for v,n in zip(s.v,s.nr)])[F].reshape(-1,3); q=~np.isnan(NR[:,0]); CN[q]=NR[q]; P=V[F].reshape(-1,3); mm=np.repeat(m,3); tt=np.repeat(ti,3); U=uv[F].reshape(-1,2)
        # box-projected detail coordinates in metres where no uv was given
        q=np.isnan(U[:,0]); fa=np.repeat(np.argmax(np.abs(un),1),3); U2=np.stack([np.where(fa==0,P[:,2],P[:,0]),np.where(fa==1,P[:,2],P[:,1])],1); U=np.where(q[:,None],U2,U)
        rec=np.concatenate([np.round(P*2e4),np.round(CN*120),np.round(U*4e3),mm[:,None],np.round(tt*100)[:,None]],1).astype(np.int64); _,ix,inv=np.unique(rec,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
        return P[ix],CN[ix],U[ix],mm[ix],tt[ix],inv.reshape(-1,3)
NAMES=list(M); MI={k:i for i,k in enumerate(NAMES)}
def catmull(p,sub,closed=False):
    p=np.asarray(p,float); n=len(p); o=[]
    for i in range(n if closed else n-1):
        g=lambda k:p[k%n] if closed else p[min(max(k,0),n-1)]; a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for k in range(sub): t=k/sub; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    if not closed: o.append(p[-1])
    return np.array(o)
def ambient(P,N,occ,rays=96,maxd=1.2,bias=.003):
    V,T=occ; V=np.ascontiguousarray(V,np.float32);T=np.ascontiguousarray(T,np.int32);p=np.ascontiguousarray(P,np.float32);n=np.ascontiguousarray(N,np.float32);o=np.zeros(len(p),np.float32); f=lambda a,t:a.ctypes.data_as(ctypes.POINTER(t))
    _ao.ao(f(V,ctypes.c_float),len(V),f(T,ctypes.c_int),len(T),f(p,ctypes.c_float),f(n,ctypes.c_float),len(p),rays,ctypes.c_float(maxd),ctypes.c_float(bias),f(o,ctypes.c_float)); return o
def occluders(meshes): # list of (Mesh, R, t)
    V=[];T=[];n=0
    for m,R,t in meshes:
        v=np.concatenate(m.v); v=v@np.asarray(R).T if R is not None else v; v=v+np.asarray(t) if t is not None else v; V.append(v);T.append(np.concatenate(m.f)+n);n+=len(v)
    return np.concatenate(V),np.concatenate(T)
def simplify(P,F,ratio,err=.01,lock=False):
    import subprocess,tempfile
    d=tempfile.mkdtemp(); np.asarray(P,np.float32).tofile(d+'/p'); np.asarray(F,np.uint32).tofile(d+'/i'); subprocess.run(['node',HERE+'/simplify.mjs',d,str(ratio),str(err),'1' if lock else '0'],check=True); return np.fromfile(d+'/o',np.uint32).reshape(-1,3).astype(int)
def simplify_attr(P,N,A,F,ratio,err):
    import subprocess,tempfile
    d=tempfile.mkdtemp(); np.asarray(P,np.float32).tofile(d+'/p'); np.asarray(F,np.uint32).tofile(d+'/i'); np.concatenate([N,A[:,None]],1).astype(np.float32).tofile(d+'/a'); subprocess.run(['node',HERE+'/simplify.mjs',d,str(ratio),str(err),'0'],check=True); return np.fromfile(d+'/o',np.uint32).reshape(-1,3).astype(int)
def vnormals(v,f):
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); n=np.zeros_like(v); [np.add.at(n,f[:,k],fn) for k in range(3)]; return norm(n)
def compact(F,*arr): u,i=np.unique(F,return_inverse=True); return (i.reshape(-1,3),)+tuple(a[u] for a in arr)
def pack(path,parts,extra=None):
    """parts: dict name -> dict(mesh=Mesh, pivot=(x,y,z), occ=(V,T) or None, ao offset, extras={attr:array func})"""
    head=[];blob=b''
    for name,q in parts.items():
        P,N,U,mm,tt,F=q['mesh'].arrays(); ao=np.ones(len(P)) if q.get('occ') is None else ambient(P+np.asarray(q.get('aoff',(0,0,0))),N,q['occ'],q.get('rays',96),q.get('maxd',1.2)); ao=np.clip(ao,0,1)**q.get('aopow',1.0); ao=ao*(1-q['fine'][1]+q['fine'][1]*np.clip(ambient(P+np.asarray(q.get('aoff',(0,0,0))),N,q['occ'],64,q['fine'][0],.0012),0,1)) if q.get('fine') else ao
        if q.get('simp'): F=simplify_attr(P,N,ao,F,*q['simp']); F,P,N,U,mm,tt,ao=compact(F,P,N,U,mm,tt,ao)
        pv=np.asarray(q.get('pivot',(0,0,0)),float); X=P-pv; mn=X.min(0);mx=X.max(0);sc=np.maximum(mx-mn,1e-6)
        pos=np.round((X-mn)/sc*65535).astype('<u2'); nn=N/np.abs(N).sum(1,keepdims=True); ox=np.where(nn[:,2]>=0,nn[:,0],(1-np.abs(nn[:,1]))*np.where(nn[:,0]>=0,1,-1)); oy=np.where(nn[:,2]>=0,nn[:,1],(1-np.abs(nn[:,0]))*np.where(nn[:,1]>=0,1,-1)); oct_=np.round(np.stack([ox,oy],1)*32767).astype('<i2')
        ds=np.array([M[k][4] for k in NAMES])[mm]; uv=np.round((U*ds[:,None])*512); wrap=np.floor(uv.min(0)/512)*512; uv=np.clip(uv-wrap,-32768,32767).astype('<i2')
        col=np.array([M[k][0] for k in NAMES])[mm]*tt[:,None]; c8=np.round(np.clip(col,0,1)**.5*255).astype('u1'); a8=np.round(ao*255).astype('u1'); r8=np.round(np.array([M[k][1] for k in NAMES])[mm]*255).astype('u1'); m8=np.round(np.array([M[k][2] for k in NAMES])[mm]*255).astype('u1'); d8=np.array([D[M[k][3]] for k in NAMES])[mm].astype('u1')
        # vertex cache friendly order
        idx=F.astype('<u4') if len(P)>65535 else F.astype('<u2')
        A=[('position',pos.tobytes(),3,'u2'),('oct',oct_.tobytes(),2,'i2'),('uv',uv.tobytes(),2,'i2'),('col',np.concatenate([c8,a8[:,None]],1).tobytes(),4,'u1'),('par',np.stack([r8,m8,d8,np.zeros_like(d8)],1).tobytes(),4,'u1')]
        for k,fn in (q.get('extra') or {}).items(): arr,sz,ty=fn(P,N); A.append((k,arr.tobytes(),sz,ty))
        h=dict(name=name,nv=len(P),ni=int(F.size),i32=bool(len(P)>65535),min=[float(x) for x in mn],size=[float(x) for x in sc],pivot=[float(x) for x in pv],attr=[]) ; h.update(q.get('meta') or {})
        for k,b,sz,ty in A: b+=b'\0'*(-len(b)%4); h['attr'].append([k,len(blob),sz,ty]); blob+=b
        b=idx.tobytes(); b+=b'\0'*(-len(b)%4); h['idx']=len(blob); blob+=b
        if q.get('shadow'):
            pk=np.round(P*4e3).astype(np.int64); _,first,inv=np.unique(pk,axis=0,return_index=True,return_inverse=True); W=first[inv.ravel()][F]; W=W[(W[:,0]!=W[:,1])&(W[:,1]!=W[:,2])&(W[:,2]!=W[:,0])]; F2=simplify(P,W,*q['shadow']).astype(idx.dtype); b=F2.tobytes(); b+=b'\0'*(-len(b)%4); h['idx2']=len(blob); h['ni2']=int(F2.size); blob+=b
        if q.get('mid'): F3=simplify_attr(P,N,ao,F,*q['mid']).astype(idx.dtype); b=F3.tobytes(); b+=b'\0'*(-len(b)%4); h['idx3']=len(blob); h['ni3']=int(F3.size); blob+=b
        head.append(h); print(f'  {name:14s} v {len(P):6d} t {F.shape[0]:6d} ao {ao.mean():.2f}')
    J=json.dumps(dict(parts=head,extra=extra or {}),separators=(',',':')).encode(); J+=b' '*(-len(J)%4); raw=np.array([len(J)],'<u4').tobytes()+J+blob; g=gzip.compress(raw,9,mtime=0); open(path,'wb').write(g); print(os.path.basename(path),len(raw)//1024,'KB ->',len(g)//1024,'KB, tris',sum(h['ni'] for h in head)//3)
