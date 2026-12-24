"""drape the garments: blender -b -P cloth.py -- tee|pants   -> cache/<name>.npz"""
import sys,os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); os.makedirs(D+'/cache',exist_ok=True)
import numpy as np,bl,bpy,bmesh,body,time
from sdf import *
w=sys.argv[-1]; t0=time.time(); bl.clean(); sc=bpy.context.scene
v=Vol((-.62,-.24,-.02),(.62,.24,1.64),.008); v.add(body.bodyc(v.P)+.001); v.add(np.minimum(body.shoe(v.P),body.sole(v.P))+.001); p,f=v.mesh(); col=bl.mesh('body',p,f); c=col.modifiers.new('c','COLLISION'); col.collision.thickness_outer=.003; col.collision.cloth_friction=8
bpy.ops.mesh.primitive_plane_add(size=3,location=(0,0,.002)); fl=bpy.context.object; fl.modifiers.new('c','COLLISION'); fl.collision.thickness_outer=.003; fl.collision.cloth_friction=20
fn=body.tee0 if w=='tee' else body.pants0; h=.0115 if w=='tee' else .0105
v=Vol((-.62,-.30,-.02),(.62,.30,1.64),h); v.add(fn(v.P)); p,f=v.mesh(); o=bl.mesh('g',p,f); bpy.context.view_layer.objects.active=o; o.select_set(True)
bm=bmesh.new(); bm.from_mesh(o.data)
def cut(co,no):  # drop everything on the side of the normal
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True)
if w=='tee':
    cut((0,0,.890),(0,0,-1)); 
    for s in(1,-1):
        co=(body.SH+body.AD*.238)*np.array([s,1,1]); no=np.array([s*body.AD[0],0,body.AD[2]]); G=[x for x in bm.verts if s*x.co.x>.240]; S_=set(G); E_=[e for e in bm.edges if e.verts[0] in S_ and e.verts[1] in S_]; F2=[f for f in bm.faces if all(x in S_ for x in f.verts)]
        bmesh.ops.bisect_plane(bm,geom=G+E_+F2,plane_co=co,plane_no=no); bmesh.ops.delete(bm,geom=[x for x in bm.verts if s*x.co.x>.240 and (np.array(x.co)-co)@no>1e-5],context='VERTS')
    ring=[x for x in bm.verts if (x.co.x/.108)**2+((x.co.y-.004)/.100)**2<1 and x.co.z>1.40+.62*(x.co.y+.02)]; bmesh.ops.delete(bm,geom=ring,context='VERTS')
else: cut((0,0,1.045),(0,0,1)); cut((0,0,.040),(0,0,-1))
bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0035); bmesh.ops.delete(bm,geom=[x for x in bm.verts if not x.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free()
sb=o.modifiers.new('s','SMOOTH'); sb.factor=.5; sb.iterations=3; bpy.ops.object.modifier_apply(modifier='s')
q=bl.verts(o); g=o.vertex_groups.new(name='pin')
if w=='tee': r=np.sqrt((q[:,0]/.108)**2+((q[:,1]-.004)/.100)**2); W=np.clip((1.35-r)/.18,0,1)*(q[:,2]>1.40)
else: W=np.clip((q[:,2]-1.005)/.02,0,1)
for i in np.nonzero(W>0)[0]: g.add([int(i)],float(W[i]),'REPLACE')
m=o.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=7; s.mass=.26 if w=='tee' else .34; s.tension_stiffness=s.compression_stiffness=22; s.shear_stiffness=6; s.bending_stiffness=.35 if w=='tee' else .9; s.vertex_group_mass='pin'; s.air_damping=2; s.shrink_min=-.03 if w=='tee' else -.055
m.collision_settings.distance_min=.003; m.collision_settings.use_self_collision=True; m.collision_settings.self_distance_min=.003; m.point_cache.frame_end=70; sc.frame_end=60
for i in range(1,61): sc.frame_set(i)
for md,k in(('SMOOTH',2),): x=o.modifiers.new('z',md); x.iterations=k; x.factor=.4
x=o.modifiers.new('u','SUBSURF'); x.levels=1
dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).to_mesh(); P=np.empty(len(e.vertices)*3,np.float32); e.vertices.foreach_get('co',P); P=P.reshape(-1,3); F_=[tuple(a.vertices) for a in e.polygons]
np.savez_compressed(f'{D}/cache/{w}.npz',p=P,fi=np.concatenate([np.array(a) for a in F_]),fl=np.array([len(a) for a in F_])); print('DONE',w,len(P),P.min(0).round(3),P.max(0).round(3),round(time.time()-t0,1))
