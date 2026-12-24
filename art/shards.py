"""Things that break: the three statues, the first block, and the quarry's scattered pieces.  blender -b -P shards.py -- statues|block|pieces
Per vertex: COLOR_0 = shard centre (0..1 in the mesh's box, see extras) , UV0 = (random, group)"""
import sys,os,time,math,json,base64; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); t0=time.time(); W=sys.argv[-1]
import numpy as np,bpy,bl
from sdf import *
rng=np.random.default_rng(3)
def shatter(name,p,f,n,seed,group=None,lo=None,hi=None):
    """triangles -> shards by nearest seed; every shard keeps its own vertices"""
    T=np.array([(a[0],a[i],a[i+1]) for a in f for i in range(1,len(a)-1)]); c=p[T].mean(1); r=np.random.default_rng(seed); s=p[r.choice(len(p),n,replace=False)]; w=.03*fbm(c[:,0]*9,c[:,1]*9,c[:,2]*9,3); d=np.stack([np.linalg.norm(c-q,axis=1) for q in s],1)+w[:,None]*r.random(n)[None]*2; k=d.argmin(1)
    key=T.ravel().astype(np.int64)*n+np.repeat(k,3); u,ix=np.unique(key,return_inverse=True); vi=u//n; sh=u%n; P=p[vi]; cen=np.array([c[k==i].mean(0) if (k==i).any() else s[i] for i in range(n)]); lo=p.min(0)-.01 if lo is None else lo; hi=p.max(0)+.01 if hi is None else hi
    g=group(cen) if group else np.zeros(n); col=np.concatenate([(cen[sh]-lo)/(hi-lo),np.ones((len(P),1))],1); uv=np.stack([r.random(n)[sh],g[sh]],1); o=bl.mesh(name,P,[tuple(map(int,a)) for a in ix.reshape(-1,3)],col=col,uv=uv,mat=bpy.data.materials.new(name)); g3=lambda a:[float(a[0]),float(a[2]),float(-a[1])]; o['lo']=[float(x) for x in lo]; o['hi']=[float(x) for x in hi]; return o
def export(n): bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=f'{D}/cache/{n}_raw.glb',export_format='GLB',export_yup=True,export_animations=False,export_image_format='NONE',export_vertex_color='ACTIVE',export_extras=True); print('done',n,round(time.time()-t0,1))
if W=='statues':
    from mathutils import Quaternion,Vector
    bl.clean(); bpy.ops.import_scene.gltf(filepath=D+'/cache/onur_raw.glb'); rig=next(o for o in bpy.data.objects if o.type=='ARMATURE'); M=[o for o in bpy.data.objects if o.type=='MESH']
    for o in M:
        if o.name.startswith(('hair','armhair','Ico')): bpy.data.objects.remove(o)
    M=[o for o in bpy.data.objects if o.type=='MESH' and o.vertex_groups]; cj=json.load(open(D+'/clips.json')); B=cj['bones']; raw=np.frombuffer(base64.b64decode(cj['data']),'<i2').astype(float)/32767; K=len(B)*4+3
    def pose(clip,frame,extra={},smile=0):
        c=cj['clips'][clip]; at=c['at']//2; v=raw[at+frame*K:at+(frame+1)*K]
        for i,b in enumerate(B):
            x,y,z,w=v[i*4:i*4+4]; q=Quaternion((w,x,-z,y))   # y-up -> z-up
            if b in extra: q=Quaternion(extra[b][0],math.radians(extra[b][1]))@q
            pb=rig.pose.bones[b]; R=pb.bone.matrix_local.to_quaternion(); par=pb.parent; pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=R.inverted()@q@R if False else (R.inverted()@q@R)
        for o in M:
            if o.data.shape_keys:
                for k in o.data.shape_keys.key_blocks:
                    if k.name=='smile': k.value=smile
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); P=[];F_=[];n=0
        for o in M:
            e=o.evaluated_get(dg); m=e.to_mesh(); q=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',q); mw=np.array(o.matrix_world); q=q.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]; P.append(q); F_+=[tuple(i+n for i in a.vertices) for a in m.polygons]; n+=len(q); e.to_mesh_clear()
        return np.concatenate(P),F_
    S=[pose('fold',10,{'head':((1,0,0),-6),'chest':((1,0,0),-5)}),
       pose('idle',5,{'uarmL':((0,1,0),-62),'uarmR':((0,1,0),62),'farmL':((0,1,0),-38),'farmR':((0,1,0),38),'head':((1,0,0),-10)},1.),
       pose('idle',20,{'chest':((0,0,1),8),'head':((0,0,1),-24),'uarmR':((1,0,0),-38),'farmR':((1,0,0),-92),'thighL':((1,0,0),-9),'shinL':((1,0,0),14)})]
    keep=[]
    for i,(p,f) in enumerate(S):
        o=bl.mesh('t',p,f); bpy.context.view_layer.objects.active=o; bl.decimate(o,30000/sum(len(a)-2 for a in f)); q=bl.verts(o).astype(float); F_=[tuple(a.vertices) for a in o.data.polygons]; bpy.data.objects.remove(o); q[:,2]-=q[:,2].min(); keep.append((q,F_))
    bl.clean()
    for i,(q,F_) in enumerate(keep): shatter(f'statue{i}',q,F_,130,i)
    export('statues')
elif W=='block':
    bl.clean(); v=Vol((-.75,-.65,-.05),(.75,.65,2.35),.02); X,Y,Z=v.P; d=np.maximum(np.maximum(np.abs(X)-.50-.03*np.sin(Z*2),np.abs(Y)-.40),np.abs(Z-1.05)-1.05); r=np.random.default_rng(5)
    for i in range(9): n=r.normal(size=3)*np.array([1,1,.5]); n/=np.linalg.norm(n); d=np.maximum(d,X*n[0]+Y*n[1]+(Z-1.05)*n[2]-r.uniform(.62,.80)-.45*abs(n[2]))
    v.add((d+.035*(fbm(X*5,Y*5,Z*5)-.5)+.012*np.abs(np.sin((X*.7+Z*.6+Y*.3)*60))**.6).astype(np.float32)); p,f=v.mesh(); o=bl.mesh('t',p,f); bl.decimate(o,16000/(2*len(f))); q=bl.verts(o).astype(float); F_=[tuple(a.vertices) for a in o.data.polygons]; bpy.data.objects.remove(o)
    # six blows, each frees one zone: legs L/R, body front, back, shoulders, head last
    def grp(c): z=c[:,2]; return np.where(z>1.62,5,np.where(z>1.25,np.where(c[:,1]<0,4,3),np.where(z>.70,np.where(c[:,1]<0,2,3),np.where(c[:,0]<0,0,1)))).astype(float)
    shatter('block',q,F_,110,8,grp); export('block')
else:
    import head,body; bl.clean()
    def solid(name,fn,lo,hi,h,n,seed,scale,tris,off=(0,0,0)):
        """solid voronoi pieces: the shape cut by the planes between neighbouring seeds"""
        v=Vol(lo,hi,h); X,Y,Z=v.P; d=fn(v); r=np.random.default_rng(seed); idx=np.argwhere(d<-h); s=np.array(v.lo)+idx[r.choice(len(idx),n,replace=False)]*h
        for _ in range(3): q=np.array(v.lo)+idx[r.choice(len(idx),6000)]*h; k=np.stack([np.linalg.norm(q-a,axis=1) for a in s],1).argmin(1); s=np.array([q[k==i].mean(0) if (k==i).any() else s[i] for i in range(n)])
        for i in range(n):
            c=d.copy(); w=.004*(fbm(X*40,Y*40,Z*40,2)-.5)
            for j in range(n):
                if j!=i: e=s[j]-s[i]; L=np.linalg.norm(e); m=(s[i]+s[j])/2; c=np.maximum(c,((X-m[0])*e[0]+(Y-m[1])*e[1]+(Z-m[2])*e[2])/L+w)
            u=Vol(lo,hi,h); u.d=np.ascontiguousarray(np.broadcast_to(c,u.shape)).astype(np.float32); p,f=u.mesh()
            if len(p)<30: continue
            o=bl.mesh(f'{name}_{i}',(p-np.array(off))*scale,f,mat=bpy.data.materials.get(name) or bpy.data.materials.new(name)); bl.decimate(o,min(1,tris/n*1.0/(2*len(f)))); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.shade_smooth_by_angle(angle=.6)
        print(name,round(time.time()-t0,1))
    def hd(v): b=head.build(.0030); return b.d
    b=head.build(.0030); gx,gy,gz=[b.lo[i]+np.arange(b.shape[i])*.0030 for i in range(3)]; gX,gY,gZ=np.meshgrid(gx,gy,gz,indexing='ij'); near=np.abs(b.d)<.02; bd=np.zeros(b.shape,np.float32); bx,by,bz=gX[near],gY[near],gZ[near]; q=head.beard(np.abs(bx),by,bz); fl=np.abs(np.sin(bx*260*(1+1.5*np.clip(-by*4,0,1))+9*fbm(bx*18,by*18,bz*18)+np.sign(bx)*bz*70)); bd[near]=np.clip(q*1.3,0,1)*(.0068+.0062*fl); b.d=b.d-bd; solid('face',lambda v:b.d,b.lo,b.lo+(np.array(b.shape)-1.01)*.0030,.0030,30,4,17.,34000,(0,-.02,-.03))
    C_=body.WR+body.AD*.06; solid('hand',lambda v: np.maximum(body.forearm(v.P),-(v.P[0]*body.AD[0]+v.P[2]*body.AD[2]-float((body.WR-body.AD*.09)@body.AD))),C_-np.array([.12,.09,.16]),C_+np.array([.12,.09,.16]),.0028,20,5,18.,20000,C_)
    def boat(v):
        X,Y,Z=v.P; x=X; hull=np.maximum(np.maximum(np.abs(Y)*.90+(-Z)*.0-(.16+.42*(Z+.10))*np.clip(1-np.abs(x)/(.62+.5*(Z+.1)),0,1)**.8*.62,np.abs(x)-.60-.62*(Z+.10)),np.maximum(-Z-.16,Z-.10-.16*np.abs(x)/.6)); inn=np.maximum(hull+.030,-(Z+.10)); hull=np.maximum(hull,-inn); sail=np.maximum(np.maximum(np.abs(Y)-.020-.10*np.clip(.62-Z,0,.6)*np.clip(1-np.abs(x)/.33,0,1),np.abs(x)*1.35+Z-.52),-Z-.10); return np.minimum(hull,sail).astype(np.float32)
    solid('boat',boat,(-.85,-.32,-.22),(.85,.32,.62),.014,16,6,4.2,9000)
    export('pieces')
