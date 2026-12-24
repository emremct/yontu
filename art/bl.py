"""Blender helpers"""
import bpy, numpy as np, math
from mathutils import Vector
def clean(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mesh(name,v,f,col=None,uv=None,uv2=None,mat=None,smooth=True,validate=False):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(map(float,a)) for a in v],[],f); m.update()
    if col is not None:
        c=np.ones((len(v),4),np.float32); c[:,:col.shape[1]]=col; a=m.color_attributes.new('Color','FLOAT_COLOR','POINT'); a.data.foreach_set('color',c.ravel())
    li=np.empty(len(m.loops),int); m.loops.foreach_get('vertex_index',li)
    for nm,u in (('UVMap',uv),('UV2',uv2)):
        if u is not None: l=m.uv_layers.new(name=nm); l.data.foreach_set('uv',np.asarray(u,np.float32)[li].ravel())
    m.polygons.foreach_set('use_smooth',[smooth]*len(m.polygons))
    if validate: m.validate()
    o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o)
    if mat: m.materials.append(mat)
    return o
def decimate(o,ratio):
    bpy.context.view_layer.objects.active=o; md=o.modifiers.new('d','DECIMATE'); md.ratio=ratio; bpy.ops.object.modifier_apply(modifier='d')
def verts(o):
    a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def setcol(o,c):
    m=o.data; q=np.ones((len(m.vertices),4),np.float32); q[:,:c.shape[1]]=c
    a=m.color_attributes.get('Color') or m.color_attributes.new('Color','FLOAT_COLOR','POINT'); a.data.foreach_set('color',q.ravel())
def mat(name,col=(.8,.8,.8),rough=.5,metal=0,vcol=False,sss=0,alpha_img=None,emit=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if vcol: n=nt.nodes.new('ShaderNodeVertexColor'); n.layer_name='Color'; nt.links.new(n.outputs['Color'],b.inputs['Base Color'])
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.010,.004,.002); b.inputs['Subsurface Scale'].default_value=.6
    return m
def render(path,loc,target,res=(700,900),lens=70,samples=40,hdr='courtyard',strength=.8,film=False,sun=2.5):
    s=bpy.context.scene; s.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences
    pr.compute_device_type='METAL'; pr.get_devices()
    for d in pr.devices: d.use=(d.type=='METAL')
    s.cycles.device='GPU'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y=res; s.render.film_transparent=film
    if s.world is None:
        w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; e=nt.nodes.new('ShaderNodeTexEnvironment')
        e.image=bpy.data.images.load(bpy.utils.resource_path('LOCAL')+f'/datafiles/studiolights/world/{hdr}.exr'); bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); nt.links.new(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=strength
        if sun:
            l=bpy.data.lights.new('s','SUN'); l.energy=sun; l.angle=.15; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.9,0,-.6); s.collection.objects.link(lo)
    c=bpy.data.cameras.new('c'); c.lens=lens; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); co.location=loc
    co.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.camera=co; s.render.filepath=path; bpy.ops.render.render(write_still=True)
def saveimg(path,a):
    """a: h,w,3 floats 0..1 written as is (no colour conversion); row 0 = top"""
    h,w=a.shape[:2]; q=np.ones((h,w,4),np.float32); q[...,:3]=np.clip(a,0,1); im=bpy.data.images.new('tmp',w,h,alpha=False,float_buffer=False); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(q[::-1].ravel()); im.filepath_raw=path; im.file_format='PNG'; im.save(); bpy.data.images.remove(im)
