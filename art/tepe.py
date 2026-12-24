"""The view from the ridge: eroded mountains, a lake, where the towns are, and one olive tree.  blender -b -P tepe.py
-> cache/dag_raw.glb  cache/dag_n.png (normal xz, moisture)  public/isik.json  cache/agac_raw.glb"""
import sys,os,time,math,json; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); t0=time.time()
import numpy as np,bpy,bl
from sdf import fbm
N=512; L=5600.; X0,Y0=-2800.,-1400.; c=L/N; g=(np.arange(N)+.5)*c; Y,X=np.meshgrid(Y0+g,X0+g,indexing='ij'); rng=np.random.default_rng(7)
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def gn(x,y,sd):
    """gradient noise, about -1..1"""
    r=np.random.default_rng(sd); A=r.random((256,256))*2*np.pi; i=np.floor(x).astype(int); j=np.floor(y).astype(int); u=x-i; v=y-j; f=lambda t:t*t*t*(t*(t*6-15)+10); q=lambda a,b:(np.cos(A[(i+a)&255,(j+b)&255])*(u-a)+np.sin(A[(i+a)&255,(j+b)&255])*(v-b)); U=f(u);W=f(v)
    return 1.5*((q(0,0)*(1-U)+q(1,0)*U)*(1-W)+(q(0,1)*(1-U)+q(1,1)*U)*W)
def ridged(x,y,o=7):
    wx=x+.35*gn(x*.8,y*.8,91); wy=y+.35*gn(x*.8,y*.8,92); h=np.zeros_like(x); a=1.; w=1.
    for i in range(o): n=1-np.sqrt(gn(wx*2.03**i,wy*2.03**i,i)**2+.012/(i+1)); n=n*n; h+=n*a*w; w=np.clip(n*1.5,0,1); a*=.48
    return h/1.85
wp=300*gn(X*.0011,Y*.0011,50)+110*gn(X*.004,Y*.004,51); rad=np.hypot((X-60+wp*.6)/1.15,(Y-1250+wp)/1.45); amp=st(560,2100,rad)*(.62+.5*st(1700,3300,Y))
h=-262+amp*(720*ridged(X*.00105+3,Y*.00105)-80)+16*gn(X*.004,Y*.004,60)+38*gn(X*.0014,Y*.0014,61)
lake=np.exp(-(((X-260)/520)**2+((Y-1500)/330)**2)**1.3); h=h-60*lake
# ridge flank under the path
d=np.hypot(X,Y-np.clip(Y,-30,85)); fl=-33-np.maximum(d-30,0)*(.62+.16*np.sin(np.arctan2(X,Y-40)*7+gn(X*.01,Y*.01,71)*2))-14*gn(X*.012,Y*.012,70); h=np.maximum(h,fl-6*st(200,30,d))
# rain: droplets carve valleys
for rnd in range(16):
    n=60000; p=rng.random((n,2))*(N-3)+1; v=np.zeros((n,2)); sed=np.zeros(n); wat=np.ones(n)
    for s in range(46):
        i=p.astype(int); f=p-i; a=h[i[:,1],i[:,0]]; b=h[i[:,1],i[:,0]+1]; e=h[i[:,1]+1,i[:,0]]; q=h[i[:,1]+1,i[:,0]+1]; gx=(b-a)*(1-f[:,1])+(q-e)*f[:,1]; gy=(e-a)*(1-f[:,0])+(q-b)*f[:,0]
        v=v*.55-np.stack([gx,gy],1)*.45; sp=np.linalg.norm(v,axis=1)+1e-6; p2=np.clip(p+v/sp[:,None],1,N-3); j=p2.astype(int); dh=h[j[:,1],j[:,0]]-a; cap=np.maximum(-dh,.02)*wat*1.3*np.minimum(sp,6)/3; ch=np.where(dh>0,-np.minimum(sed,dh),np.where(sed>cap,-(sed-cap)*.3,np.minimum((cap-sed)*.22,-dh*.4)))
        keep=np.hypot(X[i[:,1],i[:,0]],Y[i[:,1],i[:,0]]-40)>170; ch=ch*keep; np.add.at(h,(i[:,1],i[:,0]),-ch*.16); sed+=ch; wat*=.965; p=p2
    k=h.copy(); h=.90*h+.025*(np.roll(k,1,0)+np.roll(k,-1,0)+np.roll(k,1,1)+np.roll(k,-1,1))
for it in range(60):   # loose rock slides until nothing is steeper than it can be
    for ax,sg in((0,1),(0,-1),(1,1),(1,-1)): df=h-np.roll(h,sg,ax); mv=np.clip(df-.62*c,0,None)*.22; h=h-mv+np.roll(mv,-sg,ax)
print('eroded',round(time.time()-t0,1),h.min(),h.max())
LAKE=-282.; wet=np.exp(-np.maximum(h-LAKE,0)/26); 
def up2(a):
    b=np.repeat(np.repeat(a,2,0),2,1)
    for ax in(0,1): b=(np.roll(b,1,ax)+2*b+np.roll(b,-1,ax))/4
    return b
H=up2(h); G2=(np.arange(2*N)+.5)*c/2; YY,XX=np.meshgrid(Y0+G2,X0+G2,indexing='ij'); H=H+5*(fbm(XX*.018,YY*.018,XX*0,4)-.5)*st(-275,-180,H); gy,gx=np.gradient(H,c/2); nl=np.sqrt(1+gx*gx+gy*gy)
im=np.stack([-gx/nl*.5+.5,gy/nl*.5+.5,up2(wet)],2); bl.saveimg(D+'/cache/dag_n.png',np.clip(im,0,1)[::-1])   # x, z(three) = -y
sh=np.clip((-(gx*.6)+gy*.55+.55)/nl,0,1); bl.saveimg(D+'/cache/dag_view.png',np.repeat(sh[::-1,:,None],3,2)*np.where(H<LAKE,.3,1)[::-1,:,None])
bl.clean(); s=2; hh=h[::s,::s]; M=hh.shape[0]; P=np.stack([X[::s,::s],Y[::s,::s],np.maximum(hh,LAKE)],2).reshape(-1,3); I=np.arange(M*M).reshape(M,M); F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],2).reshape(-1,4); o=bl.mesh('dag',P,[tuple(map(int,a)) for a in F]); bl.decimate(o,.42)
bpy.ops.export_scene.gltf(filepath=D+'/cache/dag_raw.glb',export_format='GLB',export_yup=True,export_animations=False,export_normals=False,export_materials='NONE')
# towns: flat ground, near water, in clusters and along roads
gy,gx=np.gradient(h,c); flat=(np.hypot(gx,gy)<.16)&(h>LAKE+2)&(Y>420)&(Y<3300); ii=np.argwhere(flat); C=[(-420,1150,150,360),(430,1010,110,200),(820,1750,170,300),(-760,1900,150,220),(80,2120,190,260),(-120,820,70,90),(1200,1300,120,120)]; pts=[]
for cx,cy,r,n in C:
    q=ii[np.argsort(np.hypot(X[ii[:,0],ii[:,1]]-cx,Y[ii[:,0],ii[:,1]]-cy)/r+rng.random(len(ii))*1.6)[:n*2]]; q=q[rng.permutation(len(q))[:n]]; pts+=[(X[a,b]+rng.uniform(-5,5),Y[a,b]+rng.uniform(-5,5),h[a,b]+3) for a,b in q]
for (a,b) in((0,1),(0,3),(1,2),(3,4),(4,2),(5,0),(5,1)):
    A,B=np.array(C[a][:2],float),np.array(C[b][:2],float); n=int(np.linalg.norm(B-A)/26)
    for t in np.linspace(0,1,n): q=A+(B-A)*t+np.array([60*math.sin(t*5+a),40*math.sin(t*7+b)]); i=int((q[1]-Y0)/c); j=int((q[0]-X0)/c); 
    for t in np.linspace(0,1,n):
        q=A+(B-A)*t+np.array([60*math.sin(t*5+a),40*math.sin(t*7+b)]); i=int((q[1]-Y0)/c); j=int((q[0]-X0)/c)
        if h[i,j]>LAKE+1 and rng.random()<.8: pts.append((q[0],q[1],h[i,j]+3))
json.dump([[round(float(x)),round(float(z)),round(float(-y))] for x,y,z in pts],open(D+'/../public/isik.json','w'),separators=(',',':')); print('lights',len(pts))
# the olive: trunk and branches leaning with the wind, leaves as small cards
bl.clean(); V=[];Fc=[];col=[]; tips=[]
def limb(p,d,r,l,lv):
    k=9 if lv<2 else 6; ns=7 if lv<2 else 5; q=np.array(p,float); d=np.array(d,float); base=len(V); ring=None
    for i in range(ns+1):
        t=i/ns; rr=r*(1-.45*t)*(1+(.55*(1-t)**6 if lv==0 else 0)); a=np.cross(d,[.3,.9,.2]); a/=np.linalg.norm(a); b=np.cross(d,a); s=len(V)
        for j in range(k): w=2*math.pi*j/k; f=1+(.20*math.sin(w*3+t*5)+.10*math.sin(w*5-t*9))*(1 if lv<2 else .3); V.append(q+rr*f*(math.cos(w)*a+math.sin(w)*b)); col.append((.55+.45*t if lv==0 else 1,min(1,lv*.22+t*.2),0))
        if ring is not None: Fc.extend([(ring+j,ring+(j+1)%k,s+(j+1)%k,s+j) for j in range(k)])
        ring=s
        if i<ns: d=d+rng.normal(0,.16 if lv<2 else .22,3)+np.array([.05,0,.07 if lv<2 else .0]); d/=np.linalg.norm(d); q=q+d*l/ns; 
        if lv>=2 and i>1: tips.append((q.copy(),lv))
    if lv<4:
        for m in range(3 if lv else 4): e=d+rng.normal(0,.62,3)+np.array([.16,0,.30]); e/=np.linalg.norm(e); limb(q-d*l*rng.uniform(0,.35),e,r*(.56 if lv else .60),l*rng.uniform(.62,.86),lv+1)
rng=np.random.default_rng(int(os.environ.get('SEED','4'))); limb((0,0,-.15),(.02,.02,1),.17,1.45,0); bark=bl.mesh('bark',np.array(V),Fc,col=np.array(col)); print('tips',len(tips))
T=np.array([t[0] for t in tips]); cen=T.mean(0); LV=[];LF=[];LU=[];LC=[];nm=[]
for i in range(6400):
    q=T[rng.integers(len(T))]+rng.normal(0,.10,3); u=rng.normal(size=3); u[2]*=.5; u/=np.linalg.norm(u); w=np.cross(u,rng.normal(size=3)); w/=np.linalg.norm(w); s=rng.uniform(.055,.092); b=len(LV); out=(q-cen)/np.array([1.6,1.4,1.0]); ao=np.clip(np.linalg.norm(out),.25,1)
    for a,e in((-1,-1),(1,-1),(1,1),(-1,1)): LV.append(q+u*a*s+w*e*s*.92); LU.append((a*.5+.5,e*.5+.5)); LC.append((ao,rng.random(),.8))
    LF.append((b,b+1,b+2,b+3)); nm+=[tuple(out/np.linalg.norm(out)*.8+np.array([0,0,.35]))]*4
lf=bl.mesh('leaf',np.array(LV),LF,col=np.array(LC),uv=np.array(LU)); lf.data.normals_split_custom_set([tuple(np.array(n)/np.linalg.norm(n)) for n in nm])
bpy.ops.export_scene.gltf(filepath=D+'/cache/agac_raw.glb',export_format='GLB',export_yup=True,export_animations=False,export_materials='NONE',export_vertex_color='ACTIVE',export_all_vertex_colors=True)
print('done tepe',round(time.time()-t0,1),'tree',len(V),'z',np.array(V)[:,2].max())
