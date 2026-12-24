# quick shaded previews of raw meshes: python3 preview.py out.jpg file.npz [az el dist cy]
import sys, numpy as np, bpy, math
def render(P,T,out,views,size=640,samples=24,N=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; m=bpy.data.meshes.new('m'); m.from_pydata(P.tolist(),[],T.tolist()); m.update(); o=bpy.data.objects.new('o',m); sc.collection.objects.link(o)
    for p in m.polygons: p.use_smooth=True
    mt=bpy.data.materials.new('x'); mt.use_nodes=True; b=mt.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(.75,.74,.72,1); b.inputs['Roughness'].default_value=.9; m.materials.append(mt)
    L=bpy.data.lights.new('s','SUN'); L.energy=3.2; L.angle=.02; lo=bpy.data.objects.new('s',L); lo.rotation_euler=(math.radians(20),math.radians(55),0); sc.collection.objects.link(lo); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.11,.13,1)
    cam=bpy.data.cameras.new('c'); cam.lens=60; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=False; sc.render.resolution_x=sc.render.resolution_y=size; sc.render.image_settings.file_format='JPEG'; fs=[]
    from mathutils import Vector, Matrix
    for i,(az,el,d,c) in enumerate(views):
        a,e=math.radians(az),math.radians(el); p=Vector(c)+Vector((math.sin(a)*math.cos(e),math.sin(e),-math.cos(a)*math.cos(e)))*d; f=(Vector(c)-p).normalized(); r=f.cross(Vector((0,1,0))).normalized(); u=r.cross(f); co.matrix_world=Matrix(((r.x,u.x,-f.x,p.x),(r.y,u.y,-f.y,p.y),(r.z,u.z,-f.z,p.z),(0,0,0,1))); lo.matrix_world=co.matrix_world@Matrix.Rotation(math.radians(-50),4,'Y')@Matrix.Rotation(math.radians(-30),4,'X'); sc.render.filepath=f'/tmp/pv{i}.jpg'; bpy.ops.render.render(write_still=True); fs.append(sc.render.filepath)
    from PIL import Image
    W=Image.new('RGB',(size*len(fs),size)); [W.paste(Image.open(f),(k*size,0)) for k,f in enumerate(fs)]; W.save(out,quality=88)
if __name__=='__main__':
    q=np.load(sys.argv[2]); P,T=q['P'],q['T']; c=(P.min(0)+P.max(0))/2; d=np.linalg.norm(P.max(0)-P.min(0))*1.75; render(P,T,sys.argv[1],[(35,12,d,c),(-70,10,d,c),(100,35,d,c)])
