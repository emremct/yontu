"""blender -b -P prev_head.py -- out.png [fine]"""
import sys,os; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
import numpy as np, bl, bpy, head, time
from mathutils import Vector
out=sys.argv[-1]; t0=time.time(); v=head.build(.0013); p,f=head.clean_mesh(*v.mesh()); bl.clean(); N=1024
C,NM,R=head.bake(v,N); S=head.strands(v); print('sculpt',round(time.time()-t0,1))
def img(n,a,cs):
    h,w=a.shape[:2]; q=np.ones((h,w,4),np.float32); q[...,:3]=a if a.ndim==3 else a[...,None]; im=bpy.data.images.new(n,w,h,float_buffer=True); im.colorspace_settings.name=cs; im.pixels.foreach_set(q[::-1].ravel()); return im
m=bl.mat('skin',sss=.18); nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
def tex(a,n,cs): t=nt.nodes.new('ShaderNodeTexImage'); t.image=img(n,a,cs); return t
nt.links.new(tex(C,'c','Linear Rec.709').outputs[0],b.inputs['Base Color']); nt.links.new(tex(R,'r','Non-Color').outputs[0],b.inputs['Roughness']); nn=nt.nodes.new('ShaderNodeNormalMap'); nn.inputs[0].default_value=1; nt.links.new(tex(NM,'n','Non-Color').outputs[0],nn.inputs['Color']); nt.links.new(nn.outputs[0],b.inputs['Normal'])
o=bl.mesh('h',head.warp(p),f,uv=head.uvof(p),mat=m)
bl.mesh('s',head.warp(S['p']),[tuple(map(int,a)) for a in S['f']],col=S['col'],mat=bl.mat('hair',rough=.85,vcol=True))
for s in(1,-1):
    c=head.EYE*np.array([s,1,1]); th=np.linspace(0,np.pi,121); ph=np.linspace(0,2*np.pi,61)[:-1]; V=[];K=[];Fc=[]
    for t in th:
        for a in ph:
            u=np.array([np.sin(t)*np.cos(a),-np.cos(t),np.sin(t)*np.sin(a)]); q=np.sin(t) if t<1.57 else 1; rr=q*head.ER; V.append(c+u*head.ER*(1+.03*max(0,1-(rr/.0072)**2))); K.append((.004,.003,.003) if rr<.0024 else ((.030+.018*np.sin(a*23)*np.sin(a*7),.014,.008) if rr<.0061 else ((.02,.012,.01) if rr<.0067 else (.42,.36,.34))))
    for i in range(120):
        for j in range(60): Fc.append((i*60+j,i*60+(j+1)%60,(i+1)*60+(j+1)%60,(i+1)*60+j))
    bl.mesh('e',np.array(V),Fc,col=np.array(K),mat=bl.mat('eye',rough=.06,vcol=True))
bpy.ops.mesh.primitive_torus_add(major_radius=.0062,minor_radius=.0008,location=(-.0800,.004,-.0500),rotation=(0,1.57,.5)); bpy.context.object.data.materials.append(bl.mat('ag',(.8,.78,.74),.2,1))
W=(480,640); L=[((0,-.54,-.012),(0,0,-.031),52),((.50,-.60,.03),(0,-.01,-.02),88),((.80,.02,.02),(0,.0,-.02),88)]
for i,(l,t,fl) in enumerate(L): bl.render(out.replace('.png',f'_{i}.png'),l,t,W,fl,24,'sunset',1.1,sun=2.2,film=True)
print('done',round(time.time()-t0,1))
