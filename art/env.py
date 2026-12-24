"""The workshop and the quarry, with baked light.  blender -b -P env.py -- atolye|ocak [spp] [size]
-> cache/<name>_raw.glb (UV0 = light map) + cache/<name>_lm.png (sqrt-encoded, /RANGE)"""
import sys,os,time,math; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); t0=time.time()
import numpy as np,bpy,bmesh,bl
from mathutils import Vector,Matrix
from sdf import *
A=sys.argv[sys.argv.index('--')+1:]; W=A[0]; SPP=int(A[1]) if len(A)>1 else 96; SIZE=int(A[2]) if len(A)>2 else 2048; RANGE=6.
rng=np.random.default_rng(11); bl.clean(); sc=bpy.context.scene; G={}   # material -> objects
ALB=dict(floor=(.16,.15,.14),wall=(.46,.42,.37),marble=(.78,.76,.72),wood=(.26,.16,.09),dark=(.05,.05,.05),rock=(.52,.50,.46),cut=(.76,.75,.72))
MT={k:bl.mat(k,c,.8) for k,c in ALB.items()}
def reg(o,m): 
    o.data.materials.clear(); o.data.materials.append(MT[m]); G.setdefault(m,[]).append(o); return o
def box(m,c,s,rot=0,bev=.02,jit=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=(0,0,rot) if not hasattr(rot,'__len__') else rot); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=1; bpy.ops.object.modifier_apply(modifier='b')
    bpy.ops.object.transform_apply(); return reg(o,m)
def cyl(m,a,b,r,n=10):
    a,b=Vector(a),Vector(b); bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=(b-a).length,vertices=n,location=(a+b)/2); o=bpy.context.object; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(b-a).to_track_quat('Z','Y'); bpy.ops.object.transform_apply(); bpy.ops.object.shade_smooth_by_angle(angle=.7); return reg(o,m)
def rock(m,c,s,seed,tris=260,rough=.16,rot=0):
    """a broken block: box sliced by random planes"""
    r=np.random.default_rng(seed); P_=[]; v=Vol((-.8,-.8,-.8),(.8,.8,.8),.05); X,Y,Z=v.P; d=np.maximum(np.maximum(np.abs(X)-.5,np.abs(Y)-.5),np.abs(Z)-.5)
    for i in range(7): n=r.normal(size=3); n/=np.linalg.norm(n); d=np.maximum(d,X*n[0]+Y*n[1]+Z*n[2]-r.uniform(.42,.66))
    v.add((d+rough*.25*(fbm(X*5+seed,Y*5,Z*5)-.5)).astype(np.float32)); p,f=v.mesh(); o=bl.mesh('r',p*np.array(s),f,smooth=False); bl.decimate(o,min(1,tris/(2*len(f)))); o.rotation_euler=(0,0,rot); o.location=c; bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.transform_apply(); return reg(o,m)
def prism(pts,y0,y1):
    n=len(pts); V=[(a,y0,b) for a,b in pts]+[(a,y1,b) for a,b in pts]; F_=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]; return bl.mesh('p',V,F_,smooth=False)
def arch(w,z0,z1,n=14): return [(-w/2,z0),(w/2,z0)]+[(w/2*math.cos(t),z1+w/2*math.sin(t)) for t in np.linspace(0,math.pi,n)]
def cutout(o,cs):
    for c in cs:
        bm=bmesh.new(); bm.from_mesh(c.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(c.data); bm.free(); m=o.modifiers.new('x','BOOLEAN'); m.operation='DIFFERENCE'; m.object=c; m.solver='EXACT'; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='x'); bpy.data.objects.remove(c)
def bighead(m,loc,s,rot,tris,cutx=None):
    """a colossal unfinished head growing out of its block"""
    import head; v=head.build(.0022); X,Y,Z=v.P; r=fbm(X*42,Y*42,Z*42)-.5; bk=np.maximum(np.maximum(np.abs(X)-.098,np.abs(Y-.05)-.082),np.abs(Z+.030)-.168)+.010*r; v.add(bk.astype(np.float32),.004); hold=np.clip((X+.01)/.05,0,1)*.010; v.d=(v.d+(-.5+np.abs(np.sin((X*.9+Z*.5)*260))**.6)*.0022*np.clip((X+.02)/.03,0,1)).astype(np.float32); p,f=v.mesh(); o=bl.mesh('big',head.warp(p)*s,f); bl.decimate(o,tris/(2*len(f))); o.rotation_euler=rot; o.location=loc; bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.transform_apply(); return reg(o,m)
def sun(d,e,ang=.02,col=(1,1,1)):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=ang; l.color=col; o=bpy.data.objects.new('s',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
def world(top,hor,e=1):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],rp.inputs[0]); rp.color_ramp.elements[0].color=(*hor,1); rp.color_ramp.elements[1].color=(*top,1); rp.color_ramp.elements[1].position=.6; nt.links.new(rp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=e
H=7.
if W=='atolye':
    Y0_,Y1_=-5,39; bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.scale=(14.6,Y1_-Y0_+.6,1); o.location=(0,(Y0_+Y1_)/2,0); bpy.ops.object.transform_apply(); reg(o,'floor')
    WY=[3,9,15,21,27,33]
    R_=box('wall',(7.4,(Y0_+Y1_)/2,4.5),(.8,Y1_-Y0_,9.),0,0); C=[]
    for y in WY: c=prism(arch(2.1,2.3,6.3),-1,1); c.rotation_euler=(0,0,math.pi/2); c.location=(7.4,y,0); bpy.context.view_layer.update(); c.data.transform(c.matrix_world); c.matrix_world=Matrix(); C.append(c)
    cutout(R_,C); L_=box('wall',(-7.4,(Y0_+Y1_)/2,4.5),(.8,Y1_-Y0_,9.),0,0); C=[]
    for y in WY: c=prism(arch(2.1,.35,3.6),-.42,.42); c.rotation_euler=(0,0,math.pi/2); c.location=(-7.05,y,0); bpy.context.view_layer.update(); c.data.transform(c.matrix_world); c.matrix_world=Matrix(); C.append(c)
    cutout(L_,C); E_=box('wall',(0,Y1_+.4,8),(15.6,.8,17),0,0); cutout(E_,[prism(arch(3.0,-1,4.6),Y1_-1,Y1_+2)]); box('wall',(0,Y0_-.4,8),(15.6,.8,17),0,0)
    # vault with ribs, pilasters, cornice
    def vault(r,y0,y1,m,th=.4,n=22):
        t=np.linspace(0,math.pi,n); V=[];F_=[]
        for rr in(r,r+th):
            for y in(y0,y1): V+=[(rr*math.cos(a),y,8.6+rr*.86*math.sin(a)) for a in t]
        for i in range(n-1): F_+=[(i,i+1,n+i+1,n+i),(2*n+i,3*n+i,3*n+i+1,2*n+i+1),(i,2*n+i,2*n+i+1,i+1),(n+i,n+i+1,3*n+i+1,3*n+i)]
        return reg(bl.mesh('v',V,F_,smooth=False),m)
    vault(7.05,Y0_-.5,Y1_+.5,'wall')
    for y in [0,6,12,18,24,30,36]:
        vault(6.72,y-.35,y+.35,'marble',.36,22)
        for s in(1,-1): box('marble',(s*6.78,y,4.3),(.5,.78,8.6),0,.03); box('marble',(s*6.70,y,.25),(.72,1.0,.5),0,.03); box('marble',(s*6.68,y,8.45),(.80,1.04,.34),0,.04)
    for s in(1,-1): box('marble',(s*6.86,(Y0_+Y1_)/2,8.75),(.42,Y1_-Y0_,.26),0,.03)
    for y in WY:  # window bars
        for dy in(-.35,.35): box('dark',(7.4,y+dy,4.9),(.05,.05,5.4),0,0)
        for z in(3.3,4.3,5.3,6.3): box('dark',(7.4,y,z),(.05,2.1,.05),0,0)
    # plinths of the three, dais of the first block
    for x,y in((-2.4,10.5),(2.2,18.5),(-2.2,26.5)): box('marble',(x,y,.09),(2.0,2.0,.18),0,.02); box('marble',(x,y,.36),(1.15,1.15,.40),0,.025)
    box('marble',(0,4.3,.07),(2.3,2.3,.14),.1,.03)
    # raw blocks and rubble along the walls
    k=0
    for x,y,sx,sy,sz,r in((-5.3,1.2,1.5,1.9,1.7,.2),(-5.0,3.9,1.2,1.1,1.0,.5),(5.2,6.0,1.4,1.6,1.3,-.2),(5.5,7.9,1.0,1.0,2.3,.1),(-5.4,13.2,1.6,1.4,2.6,.1),(-4.2,14.8,1.0,.8,.7,.7),(5.3,13.0,1.7,1.5,1.0,.3),(5.0,12.8,1.1,1.0,1.0,.8),(5.4,23.4,1.4,2.0,1.8,-.1),(4.3,25.0,.8,.9,.7,.4),(-5.4,21.7,1.3,1.6,1.2,-.3),(5.4,30.6,1.5,1.3,3.0,.15),(4.4,32.1,.9,.8,.8,.9),(-5.2,35.2,1.6,1.8,1.5,.2)):
        z=sz/2 if k!=7 else 1.5; rock('marble',(x,y,z*.98),(sx,sy,sz),k+3,300,.12,r); k+=1
    for i in range(150):
        s=rng.uniform(.05,.24)**1.15; side=rng.choice([-1,1]); x=side*(6.2-abs(rng.normal(0,1.1))); y=rng.uniform(-3,37); 
        if i<46: j=i%4; cx,cy=((0,4.3),(-2.4,10.5),(2.2,18.5),(-2.2,26.5))[j]; a=rng.uniform(0,6.3); q=rng.uniform(1.25,2.3); x,y=cx+q*math.cos(a),cy+q*math.sin(a)
        rock('marble',(x,y,s*.30),(s,s*rng.uniform(.6,1),s*.7),i+60,36,.05,rng.uniform(0,6))
    bighead('marble',(-3.95,31.4,2.62),14.5,(0,0,.62),26000)
    # scaffold beside the giant, table, ladder, beams
    for x in(-6.1,-2.0):
        for y in(33.6,34.6): cyl('wood',(x,y,0),(x,y,5.4),.055)
    for z in(1.9,3.7): 
        for i in range(5): box('wood',(-4.05,33.62+i*.24,z),(4.5,.21,.045),0,.006)
    for z in(1.0,2.8,4.6): cyl('wood',(-6.3,33.6,z),(-1.8,33.6,z),.035); cyl('wood',(-6.3,34.6,z),(-1.8,34.6,z),.035)
    cyl('wood',(-6.1,33.6,.2),(-2.0,33.6,3.6),.03)
    for x,y,r in((4.9,10.2,.1),(-5.0,18.2,-.05)):
        box('wood',(x,y,.92),(1.0,2.3,.07),r,.01)
        for a in(-.40,.40):
            for b in(-1.0,1.0): box('wood',(x+a*math.cos(r)-b*math.sin(r),y+a*math.sin(r)+b*math.cos(r),.45),(.09,.09,.9),r,.005)
        for i in range(9): a=rng.uniform(-.35,.35); b=rng.uniform(-1,1); t=rng.uniform(0,3); cyl('dark' if i%2 else 'wood',(x+a,y+b,.975),(x+a+.13*math.cos(t),y+b+.13*math.sin(t),.975),.012,6)
        rock('marble',(x+.1,y+.6,1.07),(.26,.22,.24),200+int(y),120,.05,.4)
    for s in(-.23,.23): cyl('wood',(6.55,1.0+s,4.6),(5.2,1.0+s,0),.035)
    for i in range(12): t=i/12+.04; cyl('wood',(5.2+1.35*t,.77,4.6*t),(5.2+1.35*t,1.23,4.6*t),.02,6)
    sun((-1,.18,-.74),13,.012,(1,.80,.58)); world((.55,.75,1.0),(1.0,.95,.85),1.6); MAXB=7
    l=bpy.data.lights.new('d','AREA'); l.energy=900; l.size=3; l.color=(1,.88,.72); o=bpy.data.objects.new('d',l); o.location=(0,41,2.8); o.rotation_euler=(math.pi/2,0,0); o.rotation_euler=Vector((0,-1,-.12)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
else:
    # the quarry: a pier of cut slabs over still water, terraces climbing on three sides
    def slab(m,x0,x1,y0,y1,z0,z1,b=.03): return box(m,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),0,b)
    y=-6.
    while y<58:   # pier: irregular slabs, wide squares at the three places to look from
        w=2.6+rng.uniform(-.25,.25); d=rng.uniform(1.8,3.0); slab('cut',-w/2+rng.uniform(-.15,.15),w/2+rng.uniform(-.15,.15),y,y+d-.03,-1.6,.30+rng.uniform(-.015,.015)); y+=d
    for cx,cy,s in((0,12,5.4),(0,31,5.4),(0,50,6.6)): slab('cut',cx-s/2,cx+s/2,cy-s/2,cy+s/2,-1.6,.36,.04)
    for s in(1,-1):     # terraces: benches of blocks, each step a storey
        for lv in range(7):
            x=s*(13+lv*3.4); y=-16.
            while y<76:
                d=rng.uniform(3,8); h=2.7*(lv+1)+rng.uniform(-.3,.5)*(1 if rng.random()<.6 else 2.4); back=rng.uniform(-.7,.7) if rng.random()<.7 else rng.uniform(-2.4,.5); xx=x+s*back; a,b=sorted((xx,s*46)); slab('cut' if rng.random()<.72 else 'rock',a,b,y,y+d-.06,-2,h,.05); y+=d
    for lv in range(8):
        yy=70+lv*3.2; x=-40.
        while x<40:
            d=rng.uniform(3,9); h=3.0*(lv+1)+rng.uniform(-.4,1.); slab('cut' if rng.random()<.72 else 'rock',x,x+d-.06,yy+rng.uniform(-1,.8),104,-2,h,.05); x+=d
    for i in range(70):
        s=rng.uniform(.5,2.6); side=rng.choice([-1,1]); rock('rock' if i%3 else 'cut',(side*rng.uniform(8.5,13.),rng.uniform(-12,70),s*.10-.3),(s,s*rng.uniform(.6,1.2),s*.9),i,90,.14,rng.uniform(0,6))
    for x,y_,h in((-7.5,20,1.5),(7.8,24,2.2),(-8.2,39,2.6),(7.2,43,1.3),(-6.6,56,1.8)): rock('cut',(x,y_,h/2-.5),(1.9,1.7,h+1),int(h*100),300,.05,x)
    sun((.80,-.52,-.36),7.0,.03,(1,.66,.40)); world((.16,.30,.62),(.80,.60,.56),1.0); MAXB=6
    # water, so that the pier gets its bounce (not exported)
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,30,-.02)); wt=bpy.context.object; wt.name='water'; wt.data.materials.append(bl.mat('wat',(.05,.14,.15),.3))
print('model',round(time.time()-t0,1),{k:len(v) for k,v in G.items()},'tris',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for v in G.values() for o in v))
# join per material, one light-map atlas over everything
def cull():
    """faces nobody can ever see (inside neighbours, under water) only waste light-map space"""
    from mathutils.bvhtree import BVHTree
    V=[];F_=[];own=[];n=0
    for m,os_ in G.items():
        for o in os_:
            bpy.context.view_layer.update(); q=[o.matrix_world@v.co for v in o.data.vertices]; V+=q; F_+=[tuple(i+n for i in p.vertices) for p in o.data.polygons]; own+=[(o,p.index) for p in o.data.polygons]; n+=len(q)
    T=BVHTree.FromPolygons(V,F_); dead={}; r=np.random.default_rng(1); dirs=[Vector(d).normalized() for d in r.normal(size=(24,3))]; k=0
    for f,(o,i) in zip(F_,own):
        P=[V[a] for a in f]; nr=(P[1]-P[0]).cross(P[-1]-P[0]); 
        if nr.length<1e-9: dead.setdefault(o,set()).add(i); continue
        nr.normalize(); seen=False
        S=[(P[0]*(1-u)+P[1]*u)*(1-v)+(P[-1]*(1-u)+P[2]*u)*v for u in(.04,.27,.5,.73,.96) for v in(.04,.27,.5,.73,.96)] if len(P)==4 else [sum(P,Vector())/len(P)]+[(sum(P,Vector())/len(P))*.15+a*.85 for a in P]
        for s in S:
            if s.z<-.12 and nr.z<.9: continue
            for d in dirs:
                if d.dot(nr)<=.05: d=d-2*d.dot(nr)*nr
                h=T.ray_cast(s+nr*.004,d)
                if h[0] is None or (h[1].dot(d)<0 and h[3]>.35): seen=True; break
            if seen: break
        if not seen: dead.setdefault(o,set()).add(i); k+=1
    for o,ix in dead.items():
        bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in ix],context='FACES'); bm.to_mesh(o.data); bm.free()
    print('culled',k,'of',len(F_),round(time.time()-t0,1))
if W=='ocak': cull(); G={m:[o for o in v if len(o.data.polygons)] for m,v in G.items()}
J=[]
for m,os_ in G.items():
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active=os_[0]; 
    if len(os_)>1: bpy.ops.object.join()
    o=bpy.context.object; o.name=m; o.data.name=m; [o.data.uv_layers.remove(u) for u in list(o.data.uv_layers)]; o.data.uv_layers.new(name='LM'); [o.data.color_attributes.remove(c) for c in list(o.data.color_attributes)]; J.append(o)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in J]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=0,margin_method='ADD',correct_aspect=False); 
bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
UP={'floor':2.4} if W=='atolye' else {}   # more light-map texels where one looks most
for o in J:
    m=o.data; n=len(m.loops); uv=np.empty(n*2,np.float32); m.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); k=np.full(n,UP.get(o.name,1.),np.float32)
    if W=='ocak':
        vi=np.empty(n,int); m.loops.foreach_get('vertex_index',vi); q=bl.verts(o); lt=np.empty(len(m.polygons),int); m.polygons.foreach_get('loop_total',lt); fi=np.repeat(np.arange(len(lt)),lt); x=np.abs(q[vi,0]); near=np.minimum.reduceat(x,np.r_[0,np.cumsum(lt)[:-1]])[fi]; zz=np.maximum.reduceat(q[vi,2],np.r_[0,np.cumsum(lt)[:-1]])[fi]; k=np.where(near<4,3.2,1.)*np.where((zz<-.1),.15,1.)
    m.uv_layers[0].data.foreach_set('uv',(uv*k[:,None]).ravel())
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='ADD',margin=2.2/SIZE,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); print('uv',round(time.time()-t0,1))
im=bpy.data.images.new('lm',SIZE,SIZE,float_buffer=True); im.colorspace_settings.name='Non-Color'
for m in MT.values(): t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.nodes.active=t; t.select=True
sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',d.type=='METAL') for d in pr.devices]; sc.cycles.device='GPU'; sc.cycles.samples=SPP; sc.cycles.max_bounces=MAXB; sc.cycles.diffuse_bounces=MAXB; sc.cycles.sample_clamp_indirect=6; sc.render.bake.margin=4
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in J]; bpy.context.view_layer.objects.active=J[0]
bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},use_clear=True); print('baked',round(time.time()-t0,1))
a=np.empty(SIZE*SIZE*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(SIZE,SIZE,4)[::-1,:,:3]; np.save(f'{D}/cache/{W}_lm.npy',a.astype(np.float16))
L=np.log(a+.004); acc=np.zeros_like(L); ws=np.zeros(L.shape[:2]+(1,),np.float32); lum=L.mean(2,keepdims=True)
from itertools import product
med=np.median(np.stack([np.roll(lum,(i,j),(0,1)) for i,j in product((-1,0,1),repeat=2)]),0)
for i,j in product(range(-3,4),repeat=2):
    s=np.roll(L,(i,j),(0,1)); ms=np.roll(med,(i,j),(0,1)); w=np.exp(-(i*i+j*j)/9.-((ms-med)/.16)**2); acc+=s*w; ws+=w
a=np.maximum(np.exp(acc/ws)-.004,0); q=np.sqrt(np.clip(a/RANGE,0,1))+(rng.random(a.shape)-.5)/255; bl.saveimg(f'{D}/cache/{W}_lm.png',q)
for o in J: o.data.materials.clear(); o.data.materials.append(bpy.data.materials.new('m_'+o.name))
bpy.ops.export_scene.gltf(filepath=f'{D}/cache/{W}_raw.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_image_format='NONE',export_vertex_color='NONE')
if 'look' in A:
    pass
print('done',W,round(time.time()-t0,1),'mean light',a.mean().round(3),'p99',np.percentile(a,99).round(2))
