"""Tiny SDF sculpting kit (numpy + OpenVDB, both bundled with Blender)."""
import numpy as np, openvdb as vdb
F=np.float32
class Vol:
    def __init__(s,lo,hi,h):
        s.lo=np.array(lo,F); s.h=h
        n=np.ceil((np.array(hi)-np.array(lo))/h).astype(int)+1
        ax=[(s.lo[i]+np.arange(n[i])*h).astype(F) for i in range(3)]
        s.X,s.Y,s.Z=np.meshgrid(*ax,indexing='ij',sparse=True)
        s.shape=tuple(n); s.d=np.full(s.shape,1e3,F)
    @property
    def P(s): return s.X,s.Y,s.Z
    def add(s,d,k=0.0): s.d=smin(s.d,d,k); return s
    def sub(s,d,k=0.0): s.d=-smin(-s.d,d,k); return s
    def inter(s,d,k=0.0): s.d=-smin(-s.d,-d,k); return s
    def mesh(s):
        g=vdb.FloatGrid(1.0); g.copyFromArray(np.ascontiguousarray(np.broadcast_to(s.d,s.shape)/s.h).astype(F))
        p,t,q=g.convertToPolygons(isovalue=0.0,adaptivity=0.0)
        fs=[tuple(int(i) for i in f) for f in t]+[tuple(int(i) for i in f) for f in q]; return p*s.h+s.lo,orient(p,fs)
    def sample(s,p):
        q=np.clip((np.asarray(p,F)-s.lo)/s.h,0,np.array(s.shape)-1.001); i=q.astype(int); f=q-i; d=s.d; o=0
        for a in (0,1):
            for b in (0,1):
                for c in (0,1):
                    w=(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
                    o=o+w*d[i[:,0]+a,i[:,1]+b,i[:,2]+c]
        return o
def smin(a,b,k):
    if k<=0: return np.minimum(a,b)
    h=np.clip(0.5+0.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def ell(P,c,r):
    x,y,z=P[0]-c[0],P[1]-c[1],P[2]-c[2]
    k0=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); k1=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)
    return k0*(k0-1)/np.maximum(k1,1e-6)
def sph(P,c,r): return np.sqrt((P[0]-c[0])**2+(P[1]-c[1])**2+(P[2]-c[2])**2)-r
def cap(P,a,b,ra,rb=None):
    rb=ra if rb is None else rb; a=np.array(a,F); b=np.array(b,F); ba=b-a
    x,y,z=P[0]-a[0],P[1]-a[1],P[2]-a[2]; h=np.clip((x*ba[0]+y*ba[1]+z*ba[2])/float(ba@ba),0,1)
    return np.sqrt((x-ba[0]*h)**2+(y-ba[1]*h)**2+(z-ba[2]*h)**2)-(ra+(rb-ra)*h)
def ecap(P,a,b,ra,rb,sy):
    """capsule along z-ish axis whose y extent is scaled by sy (elliptic limb/torso section)"""
    a=np.array(a,F); b=np.array(b,F); S=np.array([1,1/sy,1],F)
    return cap((P[0],P[1]/sy,P[2]),a*S,b*S,ra,rb)*min(1,sy)
def poly(P,pts,r,k=0.0):
    d=None
    for i in range(len(pts)-1):
        ra=r[i] if hasattr(r,'__len__') else r; rb=r[i+1] if hasattr(r,'__len__') else r
        e=cap(P,pts[i],pts[i+1],ra,rb); d=e if d is None else smin(d,e,k)
    return d
_rng=np.random.default_rng(5); _PERM=_rng.random((64,64,64)).astype(F)
def noise(x,y,z):
    """trilinear value noise, any broadcastable inputs, 0..1"""
    x,y,z=np.broadcast_arrays(x,y,z); ix,iy,iz=np.floor(x).astype(int),np.floor(y).astype(int),np.floor(z).astype(int)
    fx,fy,fz=x-ix,y-iy,z-iz; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy); fz=fz*fz*(3-2*fz); o=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                o=o+(fx if a else 1-fx)*(fy if b else 1-fy)*(fz if c else 1-fz)*_PERM[(ix+a)&63,(iy+b)&63,(iz+c)&63]
    return o
def fbm(x,y,z,o=4):
    s=0;a=.5
    for i in range(o): s=s+a*noise(x,y,z); x,y,z=x*2.03+17,y*2.03+5,z*2.03+9; a*=.5
    return s

def orient(V,F):
    """make faces wind counter-clockwise seen from outside (sign of the enclosed volume)"""
    V=np.asarray(V,float); c=V.mean(0); T=np.array([(f[0],f[i],f[i+1]) for f in F[::max(1,len(F)//4000)] for i in range(1,len(f)-1)]); a,b,d=V[T[:,0]]-c,V[T[:,1]]-c,V[T[:,2]]-c
    return [tuple(f[::-1]) for f in F] if np.einsum('ij,ij->i',a,np.cross(b,d)).sum()<0 else F
