"""Assemble Onur -> public/models/onur.glb + head textures.   blender -b -P char.py -- build | preview <out>"""
import sys,os,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); t0=time.time()
import numpy as np,bl,bpy,head,body
from sdf import *
from head import st
from body import HS,HEAD,SH,EL,WR,AD,HX,ZH,ZK,ZA,J,PAR,BONES
OUT=D+'/../public'; bl.clean(); N0=len(BONES); bi={b:i for i,b in enumerate(BONES)}
def dec(p,f,tris):
    o=bl.mesh('t',p,f); n=sum(len(a)-2 for a in f); 
    if tris<n: bl.decimate(o,tris/n)
    q=bl.verts(o).astype(float); F_=[tuple(a.vertices) for a in o.data.polygons]; bpy.data.objects.remove(o); return q,F_
def grid(fn,lo,hi,h,tris): v=Vol(lo,hi,h); v.add(fn(v.P).astype(np.float32)); p,f=v.mesh(); return dec(p,f,tris)
# ---- weights
def trunk(p):
    z=p[:,2]; W=np.zeros((len(p),N0)); a=st(1.00,1.12,z); b=st(1.14,1.30,z); c=st(1.47,1.55,z); d=st(1.565,1.64,z); W[:,bi['hips']]=1-a; W[:,bi['spine']]=a*(1-b); W[:,bi['chest']]=a*b*(1-c); W[:,bi['neck']]=c*(1-d); W[:,bi['head']]=c*d; return W
def weights(p,kind):
    if kind=='head':   W=trunk(p); z=p[:,2]; f=np.clip((-p[:,1]-.02)/.04,0,1); SHL=lambda W:[(W.__setitem__((slice(None),bi['shld'+n]),W[:,bi['chest']]*st(.05,.13,p[:,0]*s_)*.6)) for n,s_ in(('L',1),('R',-1))]; h=np.maximum(st(1.488,1.605,z),st(-.040,-.075,p[:,1])*st(1.495,1.520,z)); W[:,bi['neck']]=(1-h)*st(1.44,1.50,z); W[:,bi['chest']]=(1-h)*(1-st(1.44,1.50,z)); W[:,bi['head']]=h; W[:,bi['spine']]=W[:,bi['hips']]=0; SHL(W); W[:,bi['chest']]-=W[:,bi['shldL']]+W[:,bi['shldR']]; return W
    if kind=='rigid':  W=np.zeros((len(p),N0)); W[:,bi['head']]=1; return W
    W=trunk(p)
    if kind in('tee','chest'): W[:,bi['chest']]+=W[:,bi['neck']]+W[:,bi['head']]; W[:,bi['neck']]=W[:,bi['head']]=0
    if kind=='tee':
        z=p[:,2]; lo=.35*st(1.02,.90,z); l=st(-.08,.08,p[:,0]); W*=(1-lo)[:,None]; W[:,bi['thighL']]+=lo*l; W[:,bi['thighR']]+=lo*(1-l)
    if kind in('tee','arm'):
        for n,s in(('L',1),('R',-1)):
            q=p*np.array([s,1,1]); r=q-SH; t=r@AD; per=np.linalg.norm(r-t[:,None]*AD,axis=1); lat=st(-.085,.040,t)*st(.165,.105,per)*st(.110,.160,q[:,0]) if kind=='tee' else (q[:,0]>0)*1.
            sh=st(.05,.13,q[:,0])*st(1.35,1.43,q[:,2])*(1-lat)*.6; W[:,bi['shld'+n]]+=sh*W[:,bi['chest']]; W[:,bi['chest']]*=1-sh; W*=(1-lat)[:,None]; fo=st(.285-.040,.285+.040,t); L=.285+.258; k=st(L-.030,L+.014,t); u=t-L; f1=st(.078,.100,u); f2=st(.122,.142,u)
            th=st(-.030,-.040,q[:,1]-WR[1]+.10*np.clip(u-.03,0,.05))*st(.012,.036,u)*(u<.112); f1=f1*(1-th); f2=f2*(1-th)
            W[:,bi['uarm'+n]]+=lat*(1-fo); W[:,bi['farm'+n]]+=lat*fo*(1-k); W[:,bi['hand'+n]]+=lat*k*(1-th)*(1-f1); W[:,bi['thumb'+n]]+=lat*k*th; W[:,bi['fing'+n]]+=lat*f1*(1-f2); W[:,bi['fing2'+n]]+=lat*f1*f2
    if kind in('pants','shoe'):
        W[:]=0; x,z=p[:,0],p[:,2]; up=st(ZH-.15,ZH+.05,z) if kind=='pants' else 0*z; l=st(-.03,.03,x)
        for n,q in(('L',l),('R',1-l)):
            k=st(ZK+.065,ZK-.065,z); fo=(.45*st(.13,.05,z) if kind=='pants' else st(.17,.09,z)); toe=st(-.085,-.115,p[:,1]) if kind=='shoe' else 0
            W[:,bi['thigh'+n]]+=q*(1-up)*(1-k); W[:,bi['shin'+n]]+=q*(1-up)*k*(1-fo); W[:,bi['foot'+n]]+=q*(1-up)*k*fo*(1-toe); W[:,bi['toe'+n]]+=q*(1-up)*k*fo*toe
        W[:,bi['hips']]=up
    return W/np.maximum(W.sum(1,keepdims=True),1e-9)
arm=bpy.data.armatures.new('rig'); rig=bpy.data.objects.new('rig',arm); bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
from mathutils import Vector
for b in BONES:
    e=arm.edit_bones.new(b); e.head=J[b]; e.tail=Vector(J[b])+Vector((0,0,.06)); e.roll=0
    if PAR[b]: e.parent=arm.edit_bones[PAR[b]]
bpy.ops.object.mode_set(mode='OBJECT')
def rigged(name,p,f,kind,mat,uv=None,col=None):
    o=bl.mesh(name,p,f,uv=uv if uv is not None else p[:,[0,2]],col=col if col is not None else np.ones((len(p),4)),mat=mat); W=weights(p,kind)
    if name=='chest': o.data.color_attributes['Color'].data.foreach_set('color',np.tile([.86,1,1,1],(len(p),1)).astype(np.float32).ravel())
    for b,i in bi.items():
        ix=np.nonzero(W[:,i]>.004)[0]
        if len(ix):
            g=o.vertex_groups.new(name=b)
            for k in ix: g.add([int(k)],float(W[k,i]),'REPLACE')
    m=o.modifiers.new('rig','ARMATURE'); m.object=rig; o.parent=rig; return o
def cyl(p,sleeve=False):
    a=np.arctan2(p[:,0],-p[:,1])*.16; u=np.stack([a,p[:,2]],1)
    if sleeve:
        s=np.sign(p[:,0]); q=p*np.stack([s,1+0*s,1+0*s],1); r=q-SH; t=r@AD; sl=(t>.05)&(q[:,0]>.19); per=r-t[:,None]*AD; n=np.cross(AD,[0,1.,0]); u[sl]=np.stack([np.arctan2(per[sl]@n,per[sl,1])*.075,t[sl]],1)
    return u
def fit(n,p,f):
    """trousers slip under the shirt; the ragged neck opening becomes a clean curve, kept in RIM for the collar"""
    global RIM
    if n=='pants': k=.80+.20*st(.905,.80,p[:,2]); p[:,0]*=k; p[:,1]=.006+(p[:,1]-.006)*k; return p
    from collections import Counter
    E=Counter(tuple(sorted((a[i],a[(i+1)%len(a)]))) for a in f for i in range(len(a))); b=np.unique([i for e,c in E.items() if c==1 for i in e]); b=b[(np.hypot(p[b,0],p[b,1])<.17)&(p[b,2]>1.33)]; c=p[b]; t=np.arctan2(c[:,0],-(c[:,1]-.005)); r=np.hypot(c[:,0],c[:,1]-.005)
    B=lambda t: np.stack([np.ones_like(t)]+[q(k*t) for k in(1,2,3) for q in(np.cos,np.sin)][0:6]+[np.cos(4*t)],1); cr=np.linalg.lstsq(B(t),r,rcond=None)[0]; cz=np.linalg.lstsq(B(t),c[:,2],rcond=None)[0]; g=lambda t:(B(t)@cr,B(t)@cz)
    R,Z=g(t); d0=np.stack([np.sin(t)*R,.005-np.cos(t)*R,Z],1)-c; near=np.nonzero((p[:,2]>1.30)&(np.hypot(p[:,0],p[:,1])<.22))[0]
    for i in near: q=np.linalg.norm(c-p[i],axis=1); j=q.argmin(); p[i]+=d0[j]*max(0,1-q[j]/.03)
    T=np.linspace(-np.pi,np.pi,97)[:-1]; R,Z=g(T); RIM=np.stack([np.sin(T)*R,.005-np.cos(T)*R,Z],1); return p
RIM=None
BAND=dict(tee=[],pants=[])
def hems(n,p,f):
    """ragged cut edges become clean curves with a folded hem"""
    from collections import Counter
    E=Counter(tuple(sorted((a[i],a[(i+1)%len(a)]))) for a in f for i in range(len(a))); b=np.unique([i for e,c in E.items() if c==1 for i in e]); x,z=p[b,0],p[b,2]
    sets=[(z<1.0,np.array([0,0,1.])),((x>.24)&(z>1.02),-AD),((x<-.24)&(z>1.02),-AD*np.array([-1,1,1]))] if n=='tee' else [((z<.25)&(x>0),np.array([0,0,1.])),((z<.25)&(x<0),np.array([0,0,1.]))]
    for sel,ax in sets:
        c=p[b[sel]]; m=c.mean(0); e1=np.cross(ax,[0,1.,0]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); q=c-m; t=np.arctan2(q@e2,q@e1); H=6
        B=lambda t: np.stack([np.ones_like(t)]+[g(k*t) for k in range(1,H+1) for g in(np.cos,np.sin)],1); A=B(t); L=A.T@A+np.diag([0]+[k**2*.6 for k in range(1,H+1) for _ in(0,1)]); fr,fz=[np.linalg.solve(L,A.T@y) for y in(np.hypot(q@e1,q@e2),q@ax)]
        P=lambda t:(m+(B(t)@fr*np.cos(t))[:,None]*e1+(B(t)@fr*np.sin(t))[:,None]*e2+(B(t)@fz)[:,None]*ax); d0=P(t)-c; rad=np.linalg.norm(q,axis=1).max()+.05
        for i in np.nonzero(np.linalg.norm(p-m,axis=1)<rad)[0]: e=np.linalg.norm(c-p[i],axis=1); j=e.argmin(); p[i]+=d0[j]*max(0,1-e[j]/.030)
        T=np.linspace(-np.pi,np.pi,73)[:-1]; R=P(T); out=np.cos(T)[:,None]*e1+np.sin(T)[:,None]*e2
        K=8; t=np.arange(K)/K*2*np.pi; V=((R+ax*.0110)[:,None]+ax[None,None]*(np.cos(t)*.0140)[None,:,None]+out[:,None]*(np.sin(t)*.0048+.0014)[None,:,None]).reshape(-1,3); BAND[n].append((V,orient(V,[(i*K+j,((i+1)%72)*K+j,((i+1)%72)*K+(j+1)%K,i*K+(j+1)%K) for i in range(72) for j in range(K)])))
    print(n,'hems',len(BAND[n])); return p
M=dict(head=bl.mat('head',(.64,.36,.27),.5),skin=bl.mat('skin',(.60,.32,.235),.5),hair=bl.mat('hair',(.02,.013,.01),.7,vcol=True),eye=bl.mat('eye',(.5,.45,.42),.05),tee=bl.mat('tee',(.80,.78,.74),.9),pants=bl.mat('pants',(.10,.10,.105),.9),shoe=bl.mat('shoe',(.03,.03,.034),.6),sole=bl.mat('sole',(.70,.68,.64),.7),metal=bl.mat('metal',(.85,.83,.80),.2,1))
O=[]
# head
W=lambda p: head.warp(p)*HS
v=head.build(.0011); p,f=head.clean_mesh(*v.mesh()); q,F_=dec(p,f,33000); o=rigged('head',W(q)+HEAD,F_,'head',M['head'],uv=head.uvof(q))
ul=o.data.uv_layers[0].data
for a in o.data.polygons:   # no seam at the back of the head
    u=[ul[i].uv[0] for i in a.loop_indices]
    if max(u)-min(u)>.5:
        for i in a.loop_indices:
            if ul[i].uv[0]<.5: ul[i].uv[0]+=1
o.shape_key_add(name='Basis'); O.append(o)
for k,fn in(('smile',head.deform_smile),('blink',head.deform_blink)): s=o.shape_key_add(name=k); s.data.foreach_set('co',(W(q+fn(q))+HEAD).astype(np.float32).ravel()); s.value=0
S=head.strands(v,12000); q=S['p']; rt=S['root']
o=rigged('hair',W(q)+HEAD,[tuple(map(int,a)) for a in S['f']],'rigid',M['hair'],uv=np.stack([S['t'],S['kind']/2],1),col=np.concatenate([S['col'],np.ones((len(q),1))],1)); o.shape_key_add(name='Basis'); O.append(o)
for k,fn in(('smile',head.deform_smile),('blink',head.deform_blink)):
    d=fn(rt); 
    if k=='blink': d=np.where((S['kind']==2)[:,None],d,0); d[:,2]-=S['t']*.0050*(np.abs(d[:,2])>.0002)
    s=o.shape_key_add(name=k); s.data.foreach_set('co',(W(q+d)+HEAD).astype(np.float32).ravel()); s.value=0
o.data.normals_split_custom_set_from_vertices([tuple(a) for a in S['n']/np.maximum(np.linalg.norm(S['n'],axis=1,keepdims=True),1e-9)])
for s,n in((1,'eyeL'),(-1,'eyeR')):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=24,radius=head.ER); e=bpy.context.object; p=bl.verts(e).astype(float); F_=[tuple(a.vertices) for a in e.data.polygons]; bpy.data.objects.remove(e); p=np.stack([p[:,0],-p[:,2],p[:,1]],1); r=np.hypot(p[:,0],p[:,2]); 
    p=np.where((p[:,1]<0)[:,None],p*(1+.030*np.clip(1-(r/.0070)**2,0,1))[:,None],p); O.append(rigged(n,(p+head.EYE*np.array([s,1,1]))*HS+HEAD,F_,'rigid',M['eye'],uv=np.stack([p[:,0],p[:,2]],1)/head.ER*.5+.5))
P_=[];Q_=[]
for sx in(-1,1):
    bpy.ops.mesh.primitive_torus_add(major_radius=.0064,minor_radius=.0009,major_segments=28,minor_segments=8,location=(sx*.0850,.0045,-.0515),rotation=(0,1.57,-sx*.5)); e=bpy.context.object; bpy.ops.object.transform_apply(); n0=sum(map(len,P_)); P_.append(bl.verts(e).astype(float)); Q_+=[tuple(i+n0 for i in a.vertices) for a in e.data.polygons]; bpy.data.objects.remove(e)
O.append(rigged('ring',np.concatenate(P_)*HS+HEAD,Q_,'rigid',M['metal']))
# skin of arms and chest
arms=lambda P: np.maximum(body.forearm(P),-(np.abs(P[0])*AD[0]+P[2]*AD[2]-(SH[0]*AD[0]+SH[2]*AD[2])-.205))
p,f=grid(arms,(-.66,-.12,.74),(.66,.12,1.36),.0026,12000); O.append(rigged('arms',p,f,'arm',M['skin'],uv=cyl(p,True)))
# clothes and shoes
for n,tr in(('tee',12000),('pants',13000)):
    z=np.load(f'{D}/cache/{n}.npz'); F_=[tuple(int(i) for i in a) for a in np.split(z['fi'],np.cumsum(z['fl'])[:-1])]; p=fit(n,z['p'].astype(float),F_); p=hems(n,p,F_); p,f=dec(p,F_,tr); o=rigged(n,p,f,n,M[n],uv=cyl(p,n=='tee')); O.append(o)
n=len(RIM); tg=np.roll(RIM,-1,0)-np.roll(RIM,1,0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); out=RIM-np.array([0,.005,0]); out[:,2]=0; out/=np.linalg.norm(out,axis=1,keepdims=True); up=np.cross(tg,out); up*=np.sign(up[:,2:3]); K=8; an_=np.arange(K)/K*2*np.pi
sl=out*.80-up*.60; nn=np.cross(tg,sl); nn*=np.sign(np.sum(nn*(out+up),1))[:,None]; cp=RIM+sl*.004; V=(cp[:,None]+sl[:,None]*(np.cos(an_)*.0105)[None,:,None]+nn[:,None]*(np.sin(an_)*.0030)[None,:,None]).reshape(-1,3); Fc=[(i*K+j,((i+1)%n)*K+j,((i+1)%n)*K+(j+1)%K,i*K+(j+1)%K) for i in range(n) for j in range(K)]
O.append(rigged('collar',V,orient(V,Fc),'tee',M['tee'],uv=np.stack([np.repeat(np.arange(n)/n*.6,K),np.tile(np.arange(K)/K*.03,n)],1)))
for nm,k,kd in(('hem','tee','tee'),('cuff','pants','pants')):
    b0=0; Vs=[];Fs=[]
    for a,b in BAND[k]: Vs.append(a); Fs+=[tuple(i+b0 for i in c) for c in b]; b0+=len(a)
    V=np.concatenate(Vs); O.append(rigged(nm,V,Fs,kd,M[k],uv=cyl(V,k=='tee')))
# the hair on his forearms
rg=np.random.default_rng(9); Pt=[];Nm=[]
for sd in(1,-1):
    m=9000; t=rg.uniform(.235,.560,m); a=rg.uniform(0,2*np.pi,m); fw=np.array([0,-1.,0]); ou=np.cross(AD,fw); ou=ou if ou[0]>0 else -ou; q=SH+t[:,None]*AD+(np.cos(a)[:,None]*ou+np.sin(a)[:,None]*fw)*.05
    fn=lambda p:body.forearm((p[:,0],p[:,1],p[:,2])); ok=rg.random(m)<(.30+.70*np.clip(np.cos(a)*.8+.35,0,1))*st(.235,.33,t)*st(.565,.52,t)*.42; q=q[ok]
    for _ in range(8): e=.001; g=np.stack([fn(q+np.eye(3)[i]*e)-fn(q-np.eye(3)[i]*e) for i in range(3)],1); g/=np.linalg.norm(g,axis=1,keepdims=True); q=q-g*fn(q)[:,None]*.9
    n=len(q); d=AD*.85+fw*rg.normal(-.30,.22,n)[:,None]; d=d-g*np.sum(d*g,1)[:,None]; d/=np.linalg.norm(d,axis=1,keepdims=True); L=rg.uniform(.012,.022,n)[:,None]; pt=np.stack([q-g*.0004,q+d*L*.5+g*.0014,q+d*L+g*.0008],1); pt[...,0]*=sd; g=g*np.array([sd,1,1]); Pt.append(pt); Nm.append(g)
pt=np.concatenate(Pt); nm=np.concatenate(Nm); n=len(pt); sd=np.cross(nm,pt[:,2]-pt[:,0]); sd/=np.linalg.norm(sd,axis=1,keepdims=True); V,Fc=head.ribbon(pt,np.array([1,.8,.15])[None]*rg.uniform(.00010,.00017,n)[:,None],sd)
o=rigged('armhair',V,[tuple(map(int,a)) for a in Fc],'arm',M['hair'],uv=np.stack([np.tile(np.repeat([.45,.8,1.],2),n),np.zeros(len(V))],1),col=np.tile([.075,.045,.030,1.],(len(V),1))); o.data.normals_split_custom_set_from_vertices([tuple(a) for a in np.repeat(nm,6,0)]); O.append(o); print('arm hairs',n)
p,f=grid(body.shoe,(-.18,-.21,0),(.18,.11,.15),.0026,6000); O.append(rigged('shoe',p,f,'shoe',M['shoe'])); p,f=grid(body.sole,(-.18,-.22,-.006),(.18,.12,.035),.0028,1600); O.append(rigged('sole',p,f,'shoe',M['sole']))
print('built',round(time.time()-t0,1),sum(sum(len(a.vertices)-2 for a in o.data.polygons) for o in O))
sc=bpy.context.scene
if 'preview' in sys.argv:
    C,NM,R=head.bake(v,1024)
    def img(n,a,cs): h,w=a.shape[:2]; q=np.ones((h,w,4),np.float32); q[...,:3]=a; im=bpy.data.images.new(n,w,h,float_buffer=True); im.colorspace_settings.name=cs; im.pixels.foreach_set(q[::-1].ravel()); return im
    nt=M['head'].node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=img('c',C,'Linear Rec.709'); nt.links.new(t.outputs[0],b.inputs['Base Color'])
    out=sys.argv[-1]
    for i,(l,t,fl) in enumerate([((.3,-3.4,1.2),(0,0,.90),62),((2.2,2.4,1.3),(0,0,.90),62),((.35,-1.5,1.50),(0,0,1.40),62)]): bl.render(f'{out}_{i}.png',l,t,(460,800),fl,16,'courtyard',1.,sun=2.4,film=True)
else:
    sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); sc.cycles.device='GPU'; sc.cycles.samples=48; w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=.22
    for o in O:
        if o.name in('hair','armhair'): continue
        for x in O: x.hide_render=x.name=='armhair' or (x.name in('hem','cuff','collar') and x is not o)   # thin trims must not blacken what they cover
        o.data.color_attributes.active_color=o.data.color_attributes['Color']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    h=next(o for o in O if o.name=='head'); ca=h.data.color_attributes['Color']; n=len(ca.data); c=np.empty(n*4,np.float32); ca.data.foreach_get('color',c); c=c.reshape(-1,4)   # the collar must not leave a hard edge on the chest
    P=bl.verts(h); vi=np.arange(n) if ca.domain=='POINT' else np.array([l.vertex_index for l in h.data.loops]); w=np.clip((HEAD[2]-.165-P[vi,2])/.03,0,1)[:,None]; c[:,:3]=1-(1-c[:,:3])*(1-.75*w); ca.data.foreach_set('color',c.ravel())
    print('ao',round(time.time()-t0,1)); bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=D+'/cache/onur_raw.glb',export_format='GLB',export_yup=True,export_animations=False,export_image_format='NONE',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_morph=True,export_morph_normal=False,export_skins=True,export_influence_nb=4)
    C,NM,R=head.bake(v,2048); srgb=np.where(C<.0031308,C*12.92,1.055*np.maximum(C,1e-5)**(1/2.4)-.055); bl.saveimg(D+'/cache/head_c.png',srgb); NM=NM.copy(); NM[...,2]=R; bl.saveimg(D+'/cache/head_n.png',NM)
print('done',round(time.time()-t0,1))
