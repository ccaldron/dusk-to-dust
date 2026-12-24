import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# Suit fabric: signed-distance body -> quad mesh -> cloth simulation with growth, so the creases are physical
import sys, math, time; sys.path.insert(0,ROOT+'/models')
import numpy as np, bpy
from skimage import measure
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def cone(P,a,b,r1,r2): a=np.asarray(a,float);b=np.asarray(b,float); ab=b-a; t=np.clip(((P-a)@ab)/(ab@ab),0,1); return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-(r1+(r2-r1)*t)
def ell(P,c,r): q=(P-np.asarray(c))/np.asarray(r); k=np.linalg.norm(q,axis=-1); k2=np.linalg.norm(q/np.asarray(r),axis=-1); return k*(k-1)/np.maximum(k2,1e-9)
def field(fn,lo,hi,h):
    ax=[np.arange(l,u+h,h) for l,u in zip(lo,hi)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1); D=np.empty(P.shape[:3]); 
    for i in range(len(ax[0])): D[i]=fn(P[i])
    v,f,_,_=measure.marching_cubes(D,0,spacing=(h,h,h)); return v+np.asarray(lo),f
def obj(name,v,f): m=bpy.data.meshes.new(name); m.from_pydata([tuple(x) for x in v],[],[tuple(int(i) for i in x) for x in f]); m.update(); o=bpy.data.objects.new(name,m); bpy.context.collection.objects.link(o); return o
def sel(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def get(o): 
    m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); m.calc_loop_triangles(); t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',t); return v.reshape(-1,3).copy(),t.reshape(-1,3).copy()
def simulate(outer,inner,lo,hi,pin,grow=.14,voxel=.0075,frames=34,pressure=1.5,bend=.35,tension=12,grav=(0,-1.6,0),h=.010,growmap=None,quality=7,rest=None,seed=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.gravity=grav; t0=time.time()
    v,f=field(outer,lo,hi,h); o=obj('suit',v,f[:,::-1]); sel(o); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=voxel; r.use_smooth_shade=True; bpy.ops.object.modifier_apply(modifier='r')
    s=o.modifiers.new('s','SMOOTH'); s.iterations=4; s.factor=.5; bpy.ops.object.modifier_apply(modifier='s')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    v,f=field(inner,lo,hi,h*1.3); c=obj('body',v,f[:,::-1]); sel(c); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); cm=c.modifiers.new('c','COLLISION'); c.collision.thickness_outer=.003; c.collision.cloth_friction=6
    n=len(o.data.vertices); V=np.empty(n*3); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); w=pin(V)
    if seed is not None:
        V2=seed(V); o.data.vertices.foreach_set('co',V2.ravel()); o.data.update()
    g=o.vertex_groups.new(name='pin'); 
    for i in np.nonzero(w>0)[0]: g.add([int(i)],float(w[i]),'REPLACE')
    gm=np.ones(n) if growmap is None else np.clip(growmap(V),0,1); g2=o.vertex_groups.new(name='grow')
    for i in range(n): g2.add([i],float(gm[i]),'REPLACE')
    if rest is not None:
        o.shape_key_add(name='Basis'); k=o.shape_key_add(name='rest'); R=rest(V); k.data.foreach_set('co',R.ravel()); k.value=0
    sel(o); cl=o.modifiers.new('cloth','CLOTH'); st=cl.settings
    if rest is not None: st.rest_shape_key=o.data.shape_keys.key_blocks['rest']
    st.quality=quality; st.mass=.25; st.tension_stiffness=tension; st.compression_stiffness=tension; st.shear_stiffness=tension*.4; st.bending_stiffness=bend; st.tension_damping=4;st.compression_damping=4;st.shear_damping=4;st.bending_damping=.5; st.air_damping=3
    st.vertex_group_mass='pin'; st.pin_stiffness=5; st.vertex_group_shrink='grow'; st.shrink_min=0; st.shrink_max=-grow; st.use_pressure=pressure>0; st.uniform_pressure_force=pressure
    cs=cl.collision_settings; cs.use_collision=True; cs.collision_quality=3; cs.distance_min=.004; cs.use_self_collision=False; cl.point_cache.frame_start=1; cl.point_cache.frame_end=frames+1; sc.frame_start=1; sc.frame_end=frames+1
    for fr in range(1,frames+1): sc.frame_set(fr)
    P,T=get(o); print('cloth verts',len(P),'tris',len(T),'%.0fs'%(time.time()-t0)); return P,T
# ---------------- seated body ----------------
KN=np.array([.118,.085,-.405]); AN=np.array([.118,-.275,-.625])
def body(P,g=0.0):
    x=np.abs(P[...,0]); Q=np.stack([x,P[...,1],P[...,2]],-1); k=.05
    d=ell(P,(0,.355,.02),(.222-g,.235,.158-g)); d=smin(d,ell(P,(0,.14,.005),(.205-g,.20,.160-g)),k); d=smin(d,ell(P,(0,.0,.03),(.205-g,.135-g,.175-g)),k)
    d=smin(d,cone(Q,(.105,.012,.0),KN,.118-g,.098-g),.045); d=smin(d,cone(Q,KN,AN,.097-g,.086-g),.03); d=smin(d,cone(Q,(.10,.47,.015),(.235,.455,.015),.100-g,.093-g),.05); d=smin(d,cone(P,(0,.47,.0),(0,.55,-.005),.150-g,.128-g),.04); return d
def pinb(V): 
    x=np.abs(V[:,0]); w=np.zeros(len(V)); w[V[:,1]>.545]=1; w[x>.262]=np.where(V[x>.262][:,1]>.33,1,0); ank=np.linalg.norm(np.stack([x,V[:,1],V[:,2]],1)-AN,axis=1); w[(V[:,1]<-.285)]=1; w[(V[:,2]>.125)&(V[:,1]>.02)]=.8; return w
if __name__=='__main__':
    which=sys.argv[1]
    if which=='body':
        def seg(V,a,b): a=np.asarray(a,float);b=np.asarray(b,float); ab=b-a;L=np.linalg.norm(ab);ab/=L; t=(V-a)@ab; r=V-a-t[:,None]*ab; x=np.cross(ab,[0,1,0] if abs(ab[1])<.9 else [0,0,1]);x/=np.linalg.norm(x);y=np.cross(ab,x); return t,np.linalg.norm(r,axis=1),np.arctan2(r@y,r@x),L
        def seedb(V):
            Q=V.copy(); sg=np.sign(V[:,0]); Q[:,0]=np.abs(V[:,0]); d=np.zeros(len(V)); 
            for a,b,pk in (((.105,.012,0),KN,((.10,.10,.8),(.36,.075,1.0))),(KN,AN,((.04,.07,1.0),(.40,.06,.8),(.22,.10,.35)))):
                t,r,an,L=seg(Q,a,b); near=np.exp(-np.clip(r-.12,0,1)/.02)*((t>-.05)&(t<L+.05)); env=sum(A*np.exp(-((t-c)/w)**2) for c,w,A in pk); ph=t*2*np.pi/.046+1.2*np.sin(an+sg)+.8*np.sin(2*an+t*8+sg)+.6*np.sin(3*an-t*13); d+=near*env*(np.sin(ph)+.3*np.sin(ph*1.6+an*2))
            t,r,an,L=seg(V,(0,-.05,.0),(0,.5,.0)); env=np.exp(-((t-.17)/.10)**2)*.9+.35*np.exp(-((t-.40)/.12)**2); near=np.clip((V[:,2]+.20)/.05,0,1)*(np.abs(V[:,0])<.25); ph=t*2*np.pi/.052+1.3*np.sin(an)+.9*np.sin(2*an+t*7+2)+.5*np.sin(5*an+t*19); d+=near*env*(np.sin(ph)+.3*np.sin(ph*1.7+an*3))
            t,r,an,L=seg(Q,(.10,.47,.015),(.235,.455,.015)); d+=np.exp(-((t-.09)/.05)**2)*(t>0)*np.sin(t*2*np.pi/.040+1.3*np.sin(an))*.7
            n=V-np.array([0,.2,-.1]); m=np.linalg.norm(n,axis=1,keepdims=True); 
            # push along approximate normals from the distance field
            e=.004; g=np.stack([body(V+np.eye(3)[k]*e)-body(V-np.eye(3)[k]*e) for k in range(3)],1); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9); return V+g*(np.clip(d,-1.3,1.3)*.0062)[:,None]
        P,T=simulate(lambda P:body(P,0),lambda P:body(P,.011),(-.36,-.42,-.76),(.36,.72,.26),pinb,grow=.105,voxel=.0072,frames=34,pressure=.8,bend=.14,seed=seedb,grav=(0,-.8,0)); np.savez(ROOT+'/models/body_raw.npz',P=P,T=T)
    if which=='arm': # straight sleeve, shoulder at origin, hand along -Z; .29 upper, .26 fore
        def arm(P,g=0): 
            d=cone(P,(0,0,.02),(0,0,-.29),.096-g,.080-g); return smin(d,cone(P,(0,0,-.29),(0,0,-.545),.079-g,.064-g),.03)
        def pin(V): w=np.zeros(len(V)); w[V[:,2]>-.02]=1; w[V[:,2]<-.532]=1; return w
        gm=lambda V: .62+.38*np.exp(-((V[:,2]+.29)/.09)**2)
        def rings(V):
            z=-V[:,2]; a=np.arctan2(V[:,1],V[:,0]); env=sum(A*np.exp(-((z-c)/w)**2) for c,w,A in ((.29,.075,1.0),(.10,.07,.55),(.47,.06,.6))); ph=z*2*np.pi/.040+1.1*np.sin(a+.4)+.9*np.sin(2*a+z*9)+.7*np.sin(3*a-z*15+1); return env,np.sin(ph)+.35*np.sin(ph*1.7+a*2)
        def seed(V):
            e,q=rings(V); R=V.copy(); r=np.linalg.norm(V[:,:2],axis=1,keepdims=True); R[:,:2]+=V[:,:2]/r*(e*q*.0050)[:,None]; return R
        def rest(V):
            z=V[:,2]; e=np.clip(-z,0,.55); xs=np.linspace(0,.55,200); den=.16+.34*np.exp(-((xs-.29)/.075)**2)+.12*np.exp(-((xs-.10)/.07)**2)+.14*np.exp(-((xs-.47)/.06)**2); g=np.interp(e,xs,np.cumsum(den)*(xs[1]-xs[0])); R=V.copy(); R[:,2]=z-g; R[:,:2]*=1.03; return R
        P,T=simulate(lambda P:arm(P,0),lambda P:arm(P,.009),(-.13,-.13,-.64),(.13,.13,.14),pin,grow=0.0,voxel=.0054,frames=40,pressure=.9,bend=.10,h=.008,rest=rest,seed=seed,grav=(0,-.5,0)); np.savez(ROOT+'/models/arm_raw.npz',P=P,T=T)
