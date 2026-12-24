"""tileable textures and small maps: blender -b -P tex.py -> cache/*.png"""
import sys,os,time; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); import numpy as np,bl
C=D+'/cache/'; rng=np.random.default_rng(7); t0=time.time()
def pn(n,f,seed,o=5,g=.5):
    """periodic gradient noise, about -1..1"""
    out=np.zeros((n,n)); a=1;tot=0
    for k in range(o):
        F=f*2**k; r=np.random.default_rng(seed+k*31); an=r.random((F,F))*6.2832; gx,gy=np.cos(an),np.sin(an); c=np.arange(n)/n*F; i=c.astype(int)%F; u=c-np.floor(c); X,Y=np.meshgrid(u,u); IX,IY=np.meshgrid(i,i); s=lambda t:t*t*t*(t*(t*6-15)+10)
        d=lambda dx,dy: gx[(IY+dy)%F,(IX+dx)%F]*(X-dx)+gy[(IY+dy)%F,(IX+dx)%F]*(Y-dy); a0=d(0,0)*(1-s(X))+d(1,0)*s(X); a1=d(0,1)*(1-s(X))+d(1,1)*s(X); out+=a*(a0*(1-s(Y))+a1*s(Y)); tot+=a; a*=g
    return out/tot*1.7
def warp(a,dx,dy): n=a.shape[0]; Y,X=np.mgrid[0:n,0:n]; return a[(Y+(dy*n)).astype(int)%n,(X+(dx*n)).astype(int)%n]
def nrm(h,s): n=h.shape[0]; gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s*n/1024; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s*n/1024; L=np.sqrt(gx*gx+gy*gy+1); return np.stack([-gx/L,gy/L,1/L],2)*.5+.5
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lerp(a,b,w): return np.array(a)*(1-w[...,None])+np.array(b)*w[...,None]
n=1024
# marble: cloudy white, grey veins, a few warm threads. alpha channels: r,g,b = colour ; second map = normal.xy + roughness
wx,wy=pn(n,3,1)*.10,pn(n,3,9)*.10; v1=1-np.abs(warp(pn(n,2,21,6,.55),wx,wy)); v2=1-np.abs(warp(pn(n,4,55,5,.5),wx*1.4,wy)); cl=pn(n,3,70,5); fine=pn(n,64,90,3)
vein=sm(.93,1.0,v1)*sm(-.3,.5,pn(n,2,5)); thin=sm(.965,1.,v2)*.6; g=.80+.055*cl+.02*fine; c=np.stack([g*1.0,g*.985,g*.955],2); c=lerp((0,0,0),(1,1,1),1-.42*vein-.22*thin)*c; c=c*(1-.18*(vein*sm(0,.6,cl))[...,None]*np.array([0,.35,.8]))
h=pn(n,48,33,4)*.35+pn(n,160,44,2)*.25-.5*vein; bl.saveimg(C+'marble_c.png',c**(1/1.15)); q=nrm(h,.55); q[...,2]=np.clip(.42+.12*cl+.10*fine+.12*vein,0,1); bl.saveimg(C+'marble_n.png',q)
# rough chiselled stone normal: strokes of a claw chisel
Y,X=np.mgrid[0:n,0:n]/n; a=X*26+Y*14; st_=np.abs(np.sin(np.pi*(a+1.5*pn(n,4,3,3))))**.6; h=st_*.5*sm(-.4,.4,pn(n,5,8))+pn(n,10,11,6,.6)*1.5; q=nrm(h,2.2); q[...,2]=np.clip(.80+.12*pn(n,32,4),0,1); bl.saveimg(C+'chisel_n.png',q)
# polished floor grime: roughness variation, height puddles
m=512; q=np.stack([np.clip(.5+.5*pn(m,4,81,6),0,1),np.clip(.5+.5*pn(m,12,82,5),0,1),np.clip(.5+.5*pn(m,40,83,3),0,1)],2); bl.saveimg(C+'noise.png',q)
# jersey knit / twill detail (r = tee height-normal x, g = y, b = twill shade)
Y,X=np.mgrid[0:m,0:m]/m; k=64; rib=np.abs(np.sin(np.pi*X*k)); v_=np.abs(((Y*k*1.0+.5*np.abs((X*k)%1-.5)*2)%1)-.5)*2; hh=rib*.5+v_*.5+.3*pn(m,64,5,2); nn=nrm(hh,1.6); tw=(np.sin(2*np.pi*(X*96+Y*96))*.5+.5)*(.8+.2*rng.random((m,m))); nn[...,2]=tw; bl.saveimg(C+'knit.png',nn)
print('done',round(time.time()-t0,1))
