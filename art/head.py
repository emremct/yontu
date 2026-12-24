"""Onur's head, sculpted by eye with signed distance fields. Metres, faces -Y, origin between the ears.
A lofted base carries the proportions, 2-D brushes model the features, beard is a sculpted mass plus real strands."""
import numpy as np
from sdf import *
EYE=np.array([.0300,-.0698,.008]); ER=.0152; HL=.0126; MZ=-.0640; MW=.0262
def G2(ax,z,cx,cz,sx,sz,rot=0.):
    a,b=ax-cx,z-cz; c,s=np.cos(rot),np.sin(rot); u,w=a*c+b*s,-a*s+b*c; return np.exp(-(u/sx)**2-(w/sz)**2)
def seg(ax,z,a,b):
    ba=(b[0]-a[0],b[1]-a[1]); h=np.clip(((ax-a[0])*ba[0]+(z-a[1])*ba[1])/(ba[0]**2+ba[1]**2),0,1); return np.hypot(ax-a[0]-ba[0]*h,z-a[1]-ba[1]*h),h
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lids(ex):
    a=np.clip(ex/HL,-1,1); base=-.0004+.0002*a
    top=base+.0026*np.maximum(1-np.abs(a+.10*(1-a*a))**2.1,0)**.80; bot=base-.0046*np.maximum(1-np.abs(a-.08*(1-a*a))**2.1,0)**.85
    return a,top,np.minimum(bot,top)
def mouth(x):
    t=x/MW; q=np.clip(1-np.abs(t)**2.4,0,1); mz=MZ+.0004*np.abs(t)**2.4-.0005*np.exp(-(t/.2)**2)
    hu=.0056*q**.8-.0010*np.exp(-(t/.13)**2)*q; hl=.0092*q**.75
    return t,mz,np.maximum(hu,1e-4),np.maximum(hl,1e-4),q
Z_=np.array([-.1120,-.1085,-.1035,-.0965,-.0880,-.0790,-.0690,-.0560,-.0420,-.0270,-.0120,.0060,.0180,.0300,.0450,.0620,.0820,.1000])
W_=np.array([ .0090, .0260, .0368, .0472, .0560, .0628, .0672, .0696, .0708, .0716, .0720,.0720,.0718,.0720,.0726,.0722,.0680,.0560])
FY=np.array([-.0640,-.0770,-.0860,-.0915,-.0925,-.0900,-.0890,-.0905,-.0900,-.0880,-.0865,-.0875,-.0900,-.0922,-.0932,-.0922,-.0865,-.0720])
def sm(z,T):
    i=np.interp; return (i(z-.004,Z_,T)+2*i(z,Z_,T)+i(z+.004,Z_,T))/4
def beard(ax,y,z):
    """0..1 density of the beard (cheek line, moustache, soul patch, throat) by place on the head"""
    # cheeks: only stubble at the top, thickening slowly down to the jaw
    line=np.interp(ax,[0,.008,.018,.026,.034,.044,.053,.060,.066,.072],[-.0445,-.0450,-.0470,-.0500,-.0545,-.0570,-.0480,-.0320,-.0140,.006]); k=line-z
    side=st(.054,.066,ax); d=(.30*st(-.006,.010,k)+.62*st(.004,.034-.010*side,k))+.08*st(.03,.05,k)
    d=np.maximum(d,.93*st(.056,.032,ax)*st(-.0630,-.0725,z))                                  # full from the mouth down
    t,mz,hu,hl,q=mouth(ax); lip=st(1.02,.90,np.abs(t))*st(.0012,-.0010,z-mz-hu*.10)*st(-.0022,.0008,z-mz+hl*.86); d=d*(1-lip)
    bare=G2(ax,z,.0185,MZ-.0125,.0070,.0034,.30); d=d*(1-.20*np.clip(bare*1.2,0,1))        # the two clear patches beside the soul patch
    mt=np.interp(ax,[0,.012,.024,.036,.044,.050],[-.0400,-.0402,-.0448,-.0515,-.0588,-.066]); mb=np.interp(ax,[0,.022,.030,.038,.046],[MZ-.002,MZ-.003,-.0720,-.0800,-.0820])
    d=np.maximum(d,1.08*st(.0030,-.0085,z-mt)*st(-.006,.004,z-mb)*st(.0500,.0330,ax)*(1-lip))
    d=np.clip(d,0,1)*(1-.10*np.exp(-(ax/.0020)**2)*(z>MZ)*(z<-.046))*st(.012,-.004,y)*st(0,.020,z-np.interp(y,[-.100,-.060,-.030,-.005,.02],[-.138,-.142,-.122,-.086,-.050]))
    return np.clip(d,0,1)
def bvol(ax,y,z):
    """how far the beard stands off the skin"""
    v=.0018+.0095*st(-.035,-.100,z)*st(.085,.030,ax)+.0030*G2(ax,z,.055,-.070,.014,.026)+.0036*G2(ax,z,.014,-.0540,.022,.0080)+.0018*G2(ax,z,.034,-.0640,.009,.012,-.5)+.0035*G2(ax,z,0,-.092,.026,.018)
    return v*st(.030,-.010,y)
def brushes(ax,z):
    B=0
    def b(mm,*a): nonlocal B; B=B+mm*.001*G2(ax,z,*a)
    b(4.2,.0290,.0212,.0220,.0066,.04); b(1.5,.0345,.0168,.0110,.0032,-.10); b(1.6,.0100,.0260,.010,.008); b(-1.6,0,.0150,.009,.007)     # brow bone, glabella, nasion
    b(-1.2,.0260,.0155,.0110,.0030,.05); b(-4.4,.0138,.0095,.0052,.0090)                             # orbit
    b(-1.0,.0225,-.0085,.0100,.0040,-.35); b(.8,.0290,-.0040,.011,.003)                              # tear trough, lower lid bag
    b(2.6,.0500,-.0160,.0140,.0100,-.25); b(3.4,.0370,-.0290,.0160,.0140)                            # cheekbone, cheek
    b(-1.6,.0480,-.0440,.0120,.0150,.25); b(-1.4,.0660,.0300,.011,.018)                              # hollow, temple
    b(1.6,0,-.0530,.0190,.0110); b(-.5,0,-.0500,.0026,.0070)
    b(-2.4,0,-.0800,.0150,.0040); b(3.2,0,-.0960,.0150,.0100)
    b(1.6,0,.0620,.036,.022)
    d,h=seg(ax,z,(.0205,-.0310),(.0335,-.0570)); B=B-.0011*np.exp(-(d/.0040)**2)*(1-.4*h)+.0006*np.exp(-((d-.006)/.004)**2)*(ax>.022)
    b(-1.5,.0190,-.0300,.0018,.0056,.15)
    t,mz,hu,hl,q=mouth(ax); u=(z-mz)/hu; l=(mz-z)/hl; on=np.clip(q*3,0,1)
    U=np.where((u>0)&(u<1.25),np.sin(np.pi*np.clip(u/1.25,0,1)**.72),0); L=np.where((l>0)&(l<1.3),np.sin(np.pi*np.clip(l/1.3,0,1)**.66),0)
    B=B+on*(.0020*U*q**.5+.0040*L*q**.6)-.0016*np.exp(-((z-mz)/.0008)**2)*np.clip((1.05-np.abs(t))*12,0,1)
    ex=ax-EYE[0]; a,top,bot=lids(ex); zz=z-EYE[2]; k=np.clip((1.12-np.abs(a))*5,0,1)*(np.abs(ex)<HL+.0028)
    B=B-.0013*np.exp(-((zz-top-.0032+.0009*a**2)/.0008)**2)*k+.0014*np.exp(-((zz-top-.0058)/.0020)**2)*k-.0004*np.exp(-((zz-bot+.0044)/.0013)**2)*k
    return B
def hairline(ax,y):
    """edge of the buzzed sides: a horseshoe that climbs from the temple up over the back of the crown"""
    return np.interp(y,[-.060,-.045,-.030,-.010,.020,.060,.120],[.040,.052,.066,.080,.092,.092,.070])
def scalp(ax,y,z):
    side=st(-.057,-.020,y-.30*np.clip(z-.030,0,1))*st(-.012,.012,z-(-.004+.0*y)+.078*st(.008,.034,y)); top=st(.012,-.030,z-hairline(ax,y)); return np.clip(side*top,0,1)
def soften(v,n=6,it=3):
    """melt the edge under the jaw into one round mass of beard (and leave everything above it alone)"""
    z=v.Z.ravel(); i0,i1=np.searchsorted(z,[-.170,-.070]); a=v.d[:,:,i0:i1].astype(np.float32); b=np.clip(a,-.03,.03)
    for _ in range(it):
        for ax in(0,1,2):
            c=np.cumsum(np.pad(b,[(n+1,n) if k==ax else (0,0) for k in range(3)],mode='edge'),axis=ax,dtype=np.float64); m=b.shape[ax]; b=((np.take(c,np.arange(2*n+1,2*n+1+m),ax)-np.take(c,np.arange(m),ax))/(2*n+1)).astype(np.float32)
    zz=z[i0:i1]; w=(st(-.078,-.100,zz)*st(-.168,-.140,zz)).astype(np.float32)[None,None]*np.asarray(st(.045,.015,v.Y),np.float32); near=np.abs(a)<.025; v.d[:,:,i0:i1]=np.where(near,a*(1-w)+(b-.0016)*w,a)
def build(h=.0011):
    v=Vol((-.142,-.175,-.300),(.142,.140,.140),h); P=v.P; X,Y,Z=P; AX=np.abs(X); M=(AX,Y,Z)
    v.add(ell(P,(0,.011,.040),(.0765,.1000,.0835))); v.add(ell(P,(0,.040,.012),(.066,.078,.070)),.02)
    zq=Z-.46*np.maximum(Y+.074,0); W=sm(zq,W_); f=sm(Z,FY); yc=-.012-.020*np.clip((-.066-Z)/.045,0,1)
    dep=np.where(Y<yc,yc-f,.072); n=2.18; r=((AX/W)**n+(np.abs(Y-yc)/np.maximum(dep,.01))**n)**(1/n); d=(r-1)*W; d=-smin(-d,zq+.114,.046); d=-smin(-d,-(Z-.098),.046)
    gx=np.gradient(d,h); d=d/np.clip(np.sqrt(sum(q*q for q in gx)),.35,3); v.add(d.astype(F),.018)
    # nose: straight bridge, broad round tip, full wings
    v.add(poly(P,np.array([(0,-.0862,.0135),(0,-.0935,.0010),(0,-.1025,-.0140),(0,-.1085,-.0250)]),[.0040,.0043,.0060,.0080],.004),.0105)
    v.add(ell(P,(0,-.1098,-.0285),(.0106,.0086,.0086)),.006); v.add(cap(M,(.0042,-.0910,-.006),(.0105,-.0965,-.0300),.0046,.0072),.009)
    v.add(ell(M,(.0143,-.0960,-.0318),(.0062,.0098,.0072)),.0050); v.add(cap(P,(0,-.0970,-.0400),(0,-.1085,-.0352),.0034,.0038),.004)
    v.sub(ell(M,(.0078,-.1015,-.0392),(.0040,.0066,.0040)),.0020)
    front=np.clip((-.034-Y)/.022,0,1); nose=1-np.clip((-.098-Y)/.008,0,1)*(np.abs(Z+.014)<.030)*np.clip((.024-AX)/.004,0,1)
    v.d=(v.d-(brushes(AX,Z)*front*nose)).astype(F)
    # ears
    K=(AX-.0025-.42*(Y-.010),Y,Z-.002); e=ell(K,(.0725,.016,-.010),(.0052,.0165,.0305)); e=-smin(-e,ell(K,(.0785,.0125,-.006),(.0054,.0100,.0190)),.003)
    th=np.sqrt((np.sqrt(((Y-.0165)/.0152)**2+((Z+.005)/.0265)**2)-1)**2*.0152**2+(K[0]-.0762)**2)-.0021; e=smin(e,np.where((Z>-.026)|(Y>.014),th,1),.003); e=smin(e,ell(K,(.0735,.0075,-.0365),(.0042,.0070,.0080)),.005); v.add(e.astype(F),.005)
    # lids round the eyeball
    ex,ey,ez=AX-EYE[0],Y-EYE[1],Z-EYE[2]; rr=np.sqrt(ex*ex+ey*ey+ez*ez); v.add(rr-(ER+.0018),.0050); a,top,bot=lids(ex)
    v.sub(np.maximum(np.maximum(ez-top,bot-ez),np.maximum(np.abs(ex)-HL,ey))*.9,.0007)
    v.d=(v.d+(.0010*np.exp(-((ez-top-.0032+.0009*a**2)/.0008)**2)*np.clip((1.1-np.abs(a))*5,0,1)*(rr<ER+.005)*(ey<0))).astype(F)
    v.sub(rr-(ER+.00015),0); v.add(ell((ex,ey,ez),(-HL+.0011,-.0094,-.0008),(.0017,.0020,.0013)),.0006)
    # neck, adam's apple, the long muscles
    v.add(ecap(P,(0,.020,-.05),(0,.030,-.26),.0640,.0740,1.0),.032); v.add(cap(M,(.050,.026,-.055),(.014,-.020,-.196),.0078,.0085),.028); v.add(ell(P,(0,-.030,-.138),(.010,.012,.014)),.016)
    v.add(ell(P,(0,-.030,-.100),(.045,.050,.026)),.030)                                   # soft underside of the chin
    sk=v.d.copy(); bd=beard(AX,Y,Z)*np.clip((.040-Y)/.02,0,1); v.d=(v.d-bvol(AX,Y,Z)*st(0,.8,bd)*st(.022,.010,sk)).astype(F); v.skin=sk; soften(v)
    import body; v.add((body.torso((X*body.HS,Y*body.HS+body.HEAD[1],Z*body.HS+body.HEAD[2]))/body.HS+.014*st(-.205,-.285,Z)+.024*np.clip((AX-.108)/.03,0,1)*st(-.205,-.245,Z)+.085*st(-.225,-.085,Z)).astype(F)*np.ones(v.shape,F),.040); v.d=np.maximum(v.d,-(Z+.290)); return v
# ---- uv: cylindrical, denser at the front
Z0,Z1,Y0=-.293,.130,.010
def gu(t): return .72*(1-np.maximum(1-t,0)**1.8)+.28*t
_T=np.linspace(0,1,4001)
def uvof(p):
    th=np.arctan2(p[:,0],-(p[:,1]-Y0))/np.pi; return np.stack([.5+.5*np.sign(th)*gu(np.abs(th)),(p[:,2]-Z0)/(Z1-Z0)],1)
def surface(v,n=640):
    u=(np.arange(n)+.5)/n*2-1; th=np.sign(u)*np.interp(np.abs(u),gu(_T),_T)*np.pi; z=Z1-(np.arange(n)+.5)/n*(Z1-Z0); T,Zz=np.meshgrid(th,z); T=T.ravel(); Zz=Zz.ravel()
    dx,dy=np.sin(T),-np.cos(T); r=np.full(T.shape,.160); act=np.arange(len(T)); pt=lambda r,i: np.stack([dx[i]*r,Y0+dy[i]*r,Zz[i]],1)
    for k in range(70):
        d=v.sample(pt(r[act],act)); go=(d>.00006)&(r[act]>.004); r[act]-=np.where(go,np.clip(d*.75,.00005,.012),0); act=act[go]
        if not len(act): break
    return np.stack([dx*r,Y0+dy*r,Zz],1).reshape(n,n,3)
def up(a,n):
    m=a.shape[0]; c=np.clip((np.arange(n)+.5)/n*m-.5,0,m-1.001); i=c.astype(int); f=(c-i).astype(np.float32); a=a.astype(np.float32); sh=[1]*(a.ndim)
    s0=list(sh); s0[0]=n; a=a[i]*(1-f.reshape(s0))+a[i+1]*f.reshape(s0); s1=list(sh); s1[1]=n; return a[:,i]*(1-f.reshape(s1))+a[:,i+1]*f.reshape(s1)
BASE=np.array([.630,.365,.295])
def brow(ax,z):
    t=(ax-.0100)/.0470; c=np.clip(t,0,1); bz=sum(np.interp(c+o,[0,.20,.42,.62,.76,.88,1],[.0196,.0206,.0220,.0234,.0238,.0218,.0174]) for o in(-.06,0,.06))/3
    hw=sum(np.interp(c+o,[0,.12,.45,.66,.82,1],[.0036,.0050,.0052,.0045,.0031,.0014]) for o in(-.06,0,.06))/3
    e=np.abs(z-bz)/np.maximum(hw,1e-4); return np.clip(1.25-1.05*e,0,1)*np.clip(t*3.2+.10,0,1)*np.clip((1-t)*7,0,1),bz,hw
def paint(p):
    """per texel: albedo (linear), height (m), roughness"""
    x,y,z=p.reshape(-1,3).astype(np.float64).T; ax=np.abs(x); n=len(x); col=np.tile(BASE,(n,1)); H=np.zeros(n); R=np.full(n,.50); fr=np.clip((-.030-y)/.02,0,1)
    def mix(c,w):
        nonlocal col; w=np.clip(w,0,1)[:,None]; col=col*(1-w)+np.array(c)*w
    lo=fbm(x*70+9,y*70+9,z*70+9,3); mi=fbm(x*330+3,y*330+1,z*330+7,3); hi=noise(x*1500,y*1500,z*1500); po=noise(x*2300+5,y*2300,z*2300+3); fi=noise(x*4200,y*4200+9,z*4200)
    # fair skin that reddens in the sun: forehead, nose, cheeks
    mix([.620,.285,.232],.78*G2(ax,z,0,.050,.062,.040)*fr); mix([.600,.235,.198],.55*G2(ax,z,.040,-.030,.028,.021)*fr); mix([.595,.225,.190],.62*G2(ax,z,0,-.020,.0170,.0220)*fr)
    mix([.500,.275,.215],.60*G2(ax,z,.029,.0155,.016,.0050)*fr); mix([.420,.225,.200],.72*G2(ax,z,.0265,-.0050,.0140,.0056,-.15)*fr); mix([.36,.185,.155],.72*G2(ax,z,.0150,.0085,.0048,.0085)*fr)
    mix([.45,.20,.16],.6*G2(ax,z,.0205,-.0325,.0018,.0056)*fr); mix([.10,.035,.028],.95*G2(ax,z,.0078,-.0405,.0040,.0026)*(y<-.090))
    mix([.60,.27,.21],.55*st(.062,.074,ax)*st(-.05,-.03,z)*st(.03,.01,z)*(y>-.008)*(y<.04))                     # ears
    col*=(1+.24*(lo-.47)+.24*(mi-.47)+.09*(hi-.5))[:,None]; col[:,1:]*=(1-.12*(np.clip(mi-.52,0,1)))[:,None]
    for mx,mz_,r_ in ((-.0262,-.0205,.0011),(-.0470,-.0040,.0006),(.0180,.0520,.0007),(.0420,-.0180,.0006),(-.0350,-.0130,.0005)): mix([.13,.055,.040],.9*np.exp(-(((x-mx)**2+(z-mz_)**2)/r_**2)**1.5)*fr); H+=.00025*np.exp(-((x-mx)**2+(z-mz_)**2)/r_**2)*fr
    pw=(.25+.75*np.clip(G2(ax,z,.020,-.022,.024,.018)+.7*G2(ax,z,0,.045,.035,.020)+.9*G2(ax,z,0,-.024,.014,.016),0,1))*fr+.2; pit=np.clip((po-.60)/.30,0,1); H-=.000105*pw*pit; H+=.000040*(fi-.5)+.000045*(hi-.5)+.000055*(mi-.47); col*=(1-.11*pw*pit)[:,None]
    H-=.00006*np.clip(1-np.abs(np.sin((z+.0022*np.sin(x*48+3)+.0012*lo)*300))*3,0,1)*G2(ax,z,0,.056,.036,.013)*fr                                   # forehead lines
    for a,b in (((.0480,.0095),(.0590,.0135)),((.0480,.0065),(.0600,.0050)),((.0475,.0035),(.0570,-.0030)),((.0205,-.0040),(.0385,-.0070))): d,h=seg(ax,z,a,b); H-=.00012*np.exp(-(d/.0004)**2)*np.sin(np.pi*np.clip(h*.9+.05,0,1))*fr; mix([.45,.24,.19],.20*np.exp(-(d/.0006)**2)*fr)
    oil=np.clip(G2(ax,z,0,-.014,.011,.030)+1.0*G2(ax,z,0,.070,.045,.034)+.5*G2(ax,z,.040,-.012,.014,.010),0,1)+.7*st(.085,.11,z); R+=-.15*np.clip(oil,0,1)+.10*(mi-.47)+.06*pw*pit
    t,mz,hu,hl,q=mouth(ax); u=(z-mz)/hu; l=(mz-z)/hl; e=.26+.05*(mi-.47)*4; on=(np.abs(t)<1)*(y<-.066); U=np.clip((1.0-u)/e,0,1)*(z>=mz)*on; L=np.clip((1.0-l)/e,0,1)*(z<mz)*on; lp=U+L
    cr=np.abs(np.sin(x*2300+7*noise(x*260,z*240,0*x)+z*160))**.6; mix([.500,.232,.212],.88*lp*np.clip(q*4,0,1)); mix([.43,.165,.145],.40*U*np.clip(q*5,0,1)); col*=(1-.16*lp*(1-cr))[:,None]
    H-=.00009*lp*(1-cr); R=R*(1-lp)+lp*(.40+.08*(1-cr)); mix([.105,.035,.030],.88*np.exp(-((z-mz)/.0007)**2)*np.clip((1.04-np.abs(t))*14,0,1)*(y<-.066))
    ex=ax-EYE[0]; zz=z-EYE[2]; a,top,bot=lids(ex); nr=(np.abs(ex)<HL+.0020)*(y<EYE[1]+.004); k=np.clip((1.10-np.abs(a))*8,0,1)*nr
    mix([.44,.235,.185],.40*np.clip((zz-top)/.0008,0,1)*np.clip((top+.0036-zz)/.0010,0,1)*k); mix([.30,.140,.110],.60*np.exp(-((zz-top-.0033+.0009*a*a)/.00055)**2)*k)
    mix([.030,.018,.016],.92*np.clip(1.4-np.abs(zz-top-.0003)/.0007,0,1)*k); mix([.52,.27,.23],.7*np.clip(1.3-np.abs(zz-bot)/.0007,0,1)*k); mix([.55,.22,.19],.9*G2(ax,z,EYE[0]-HL+.0011,EYE[2]-.0008,.0017,.0013)*(y<EYE[1])); R=np.where(k*(np.abs(zz-bot)<.0008)>0,.25,R)
    # brows
    b,bz,hw=brow(ax,z); c=np.clip((ax-.0100)/.0470,0,1); ang=.75*(1-c)**2.6+.14-.62*c**2; s=np.abs(np.sin((z*np.cos(ang)-ax*np.sin(ang))*4300+5*noise(x*900,z*900,0*x))); mix([.070,.046,.037],np.clip(b*(.20+.50*s*(noise(x*1300,z*1300,0*x+3)>.25)),0,.94)*fr); H+=.00010*b*s*fr
    # buzzed sides: thousands of stubs
    sc=scalp(ax,y,z+.006*(noise(x*300,y*300,z*300)-.5)); stub=noise(x*2900,y*2900,z*1700); mix([.060,.042,.036],np.clip(sc*(.56+.62*stub)*(.62+.38*st(.075,.02,z)),0,.92)); H+=.00012*sc*stub; R=R+.12*sc
    fz=st(.060,.10,z)*(1-sc); mix([.20,.12,.09],.16*fz*(stub>.66))                                                # the faint shadow on the crown
    # beard: single dark hairs where it is thin, a dark mass where it is thick
    bd=beard(ax,y,z+.006*(noise(x*260,y*260,z*200)-.5)*(1-np.clip(1.6*G2(ax,z,0,MZ-.003,.030,.0115),0,1))); uu=np.arctan2(x,-(y-Y0))*.085; wv=noise(uu*150,z*150,0*z)-.5
    s1=noise((uu+.0016*wv)*6400,z*700+uu*900,0*z+2.5); s2=noise((uu-.0012*wv)*5200+31,z*520-uu*700,0*z+7.5); s3=noise(uu*1500,z*160,0*z+4.5); hr=np.clip((np.maximum(s1,s2)-(.93-.70*bd))*7,0,1)
    mix([.200,.125,.105],.50*st(.02,.60,bd)); mix([.020,.0140,.0115],np.clip(hr*.84*st(0,.16,bd),0,1)); mix([.0165,.0120,.0100],.90*st(.50,1.0,bd)*(.72+.28*s3)); mix([.075,.052,.040],.30*bd*np.clip((s1*s2-.42)*6,0,1))
    H+=.00030*bd*(s1*.5+s2*.5+.8*s3); R=R*(1-bd)+bd*.74
    mix(BASE*.96,np.clip((-.125-z)/.03,0,1)*.55*(1-bd)); return np.clip(col,.002,1),H,np.clip(R,.2,.9)
def bake(v,N=2048):
    P=up(surface(v),N); cols=[];hs=[];rs=[]
    for i in range(0,N,256): c,h,r=paint(P[i:i+256]); cols.append(c.reshape(-1,N,3)); hs.append(h.reshape(-1,N)); rs.append(r.reshape(-1,N))
    C=np.concatenate(cols); H=np.concatenate(hs); R=np.concatenate(rs); su=np.maximum(np.linalg.norm(np.roll(P,-1,1)-np.roll(P,1,1),axis=2),.0001); sv=2*(Z1-Z0)/N
    nx=-(np.roll(H,-1,1)-np.roll(H,1,1))/su; ny=-(np.roll(H,1,0)-np.roll(H,-1,0))/sv; L=np.sqrt(nx*nx+ny*ny+1); return C,np.stack([nx/L,ny/L,1/L],2)*.5+.5,R
# ---- strands
def project(v,p,it=8):
    p=p.copy()
    for _ in range(it): d=v.sample(p); e=.001; n=np.stack([v.sample(p+np.eye(3)[a]*e)-v.sample(p-np.eye(3)[a]*e) for a in range(3)],1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); p=p-n*d[:,None]
    return p,n
def ribbon(paths,wd,side):
    n,k,_=paths.shape; V=np.stack([paths-side[:,None]*wd[...,None],paths+side[:,None]*wd[...,None]],2).reshape(-1,3); i=np.arange(n)[:,None]*k*2+np.arange(k-1)[None]*2; i=i.ravel(); return V,np.stack([i,i+1,i+3,i+2],1)
def strands(v,nb=9000,seed=4):
    """beard, brows, lashes as tapered ribbons: dict of p,f,n,t(0 root..1 tip),root,col"""
    r=np.random.default_rng(seed); out=[]; b0=0
    def put(pt,wd,sd,nm,col,kind):
        nonlocal b0; n,k,_=pt.shape; V,Fc=ribbon(pt,wd,sd); out.append((V,Fc+b0,np.repeat(nm,k*2,0),np.tile(np.repeat(np.linspace(0,1,k),2),n),np.repeat(pt[:,0],k*2,0),np.repeat(col,k*2,0),np.full(len(V),kind))); b0+=len(V)
    # beard
    th=r.uniform(-1.75,1.75,90000); z=r.uniform(-.150,-.002,90000); c=np.stack([np.sin(th)*.085,Y0-np.cos(th)*.12,z],1); s0=np.zeros(len(c)); q=c.copy(); ax=np.array([0,Y0,0]); dr=(np.stack([np.sin(th),-np.cos(th),0*th],1)); rad=np.full(len(th),.150)
    for _ in range(50): p=np.stack([dr[:,0]*rad,Y0+dr[:,1]*rad,z],1); rad-=np.clip(v.sample(p)*.8,-.002,.01)
    p=np.stack([dr[:,0]*rad,Y0+dr[:,1]*rad,z],1); bd=beard(np.abs(p[:,0]),p[:,1],p[:,2]); ok=np.nonzero(r.random(len(p))<(p[:,2]>-.128)*((p[:,1]>-.080)|(p[:,2]>-.121))*(np.abs(v.sample(p))<.001)*(.10*(bd>.06)+.90*bd**1.4)*np.where(np.abs(th)<.9,1,.75)*(1+1.2*np.exp(-((p[:,2]+.113)/.008)**2)+2.2*G2(np.abs(p[:,0]),p[:,2],.018,-.055,.026,.012)))[0][:nb]; p=p[ok]; bd=bd[ok]; p,nm=project(v,p,3); n=len(p); x,y,z=p.T; axx=np.abs(x)
    mus=np.clip(1.4*G2(axx,z,.016,-.054,.024,.009),0,1); chin=st(-.070,-.100,z); L=(.0055+.0100*chin*st(.075,.02,axx)+.0022*mus)*r.uniform(.60,1.40,n)*(.30+.70*bd)
    d=np.stack([np.sign(x)*(.10+.95*mus)+x*2.0*(1-chin),-.18-.25*chin,-1.0+.25*mus],1)+r.normal(0,.30,(n,3)); d=d-nm*np.sum(d*nm,1,keepdims=True)*.9+nm*.34; d/=np.linalg.norm(d,axis=1,keepdims=True); k=4; q=p-nm*.0009; pts=[]; cur=r.normal(0,.30,(n,3))
    for i in range(k): pts.append(q.copy()); d=d+cur*.35+np.array([0,0,-.12]); d/=np.linalg.norm(d,axis=1,keepdims=True); q=q+d*(L/(k-1))[:,None]
    pt=np.stack(pts,1); sd=np.cross(pt[:,-1]-pt[:,0],nm); sd/=np.maximum(np.linalg.norm(sd,axis=1,keepdims=True),1e-9); g=r.random(n)[:,None]; col=np.array([.022,.0150,.0120])*(1-g**4)+np.array([.105,.072,.054])*g**4; put(pt,np.linspace(1,.2,k)[None]*r.uniform(.00010,.00019,n)[:,None],sd,nm,col,0)
    for s in(-1,1):
        x=r.uniform(.0095,.0580,6000); z=r.uniform(.009,.036,6000); b,bz,hw=brow(x,z); ok=r.random(6000)<b*.52; x,z,bz=x[ok],z[ok],bz[ok]; n=len(x); c=np.clip((x-.0100)/.0470,0,1); a=.72*(1-c)**2.6+.12-.70*c**2+r.normal(0,.16,n)-(z-bz)*60; L=r.uniform(.0060,.0098,n)*(1-.25*c); k=4; pts=[]; px,pz=x.copy(),z.copy()
        def fy(x,z):
            y=np.full(len(x),-.132)
            for _ in range(50): y=y+np.clip(v.sample(np.stack([x,y,z],1))*.8,0,.01)
            return y
        for i in range(k): pts.append(np.stack([s*px,fy(s*px,pz)-.0002-r.uniform(.0003,.0009,n)*np.sin(np.pi*min(i/(k-1)*.8+.1,1)),pz],1)); q=a-(i/(k-1))*.40; px=px+np.cos(q)*L/(k-1); pz=pz+np.sin(q)*L/(k-1)
        pt=np.stack(pts,1); d=pt[:,-1]-pt[:,0]; sd=np.cross(d,np.tile([0,-1.,0],(n,1))); sd/=np.linalg.norm(sd,axis=1,keepdims=True); put(pt,np.linspace(1,.15,k)[None]*r.uniform(.00009,.00016,n)[:,None],sd,np.tile([0,-1.,.15],(n,1)),np.tile([.060,.041,.033],(n,1)),1)
        for upper,n in((True,70),(False,36)):
            a=np.sort(r.uniform(-.80,.96,n)); ex=a*HL; _,top,bot=lids(ex); z=top if upper else bot; ro=ER+.0012; y=-np.sqrt(np.maximum(ro*ro-ex*ex-z*z,1e-7)); root=np.stack([ex,y,z],1); o=root/np.linalg.norm(root,axis=1,keepdims=True); L=r.uniform(.0034,.0048,n) if upper else r.uniform(.0022,.0034,n); k=4; pts=[]; d=o*np.array([.9,1,0])+np.array([0,0,-.15 if upper else -.55]); d[:,0]+=.4*a+r.normal(0,.10,n); d/=np.linalg.norm(d,axis=1,keepdims=True); q=root.copy()
            for i in range(k): pts.append(q.copy()); d=d+np.array([0,0,.40 if upper else 0]); d/=np.linalg.norm(d,axis=1,keepdims=True); q=q+d*(L/(k-1))[:,None]
            pt=np.stack(pts,1)+EYE; pt[...,0]*=s; sd=np.tile([1.,0,0],(n,1)); put(pt,np.repeat(np.linspace(1,.12,k)[None]*(.00016 if upper else .0001),n,0),sd,np.tile([0,-.8,.6],(n,1)),np.tile([.020,.013,.011],(n,1)),2 if upper else 1)
    c=[np.concatenate([o[i] for o in out]) for i in range(7)]; return dict(p=c[0],f=c[1],n=c[2],t=c[3],root=c[4],col=c[5],kind=c[6])
def deform_smile(p):
    x,y,z=p.T; ax=np.abs(x); s=np.sign(x); d=np.zeros_like(p); f=np.clip((-.030-y)/.02,0,1)
    w=G2(ax,z,.0285,-.0650,.0165,.0150)*f; d[:,0]+=s*w*.0050; d[:,2]+=w*.0062; d[:,1]+=w*.0034
    w=G2(ax,z,.0380,-.0300,.0160,.0135)*f; d[:,2]+=w*.0046; d[:,1]-=w*.0032
    ex,ez=ax-EYE[0],z-EYE[2]; _,top,bot=lids(ex); w=np.exp(-((ez-bot+.0012)/.0030)**2)*np.exp(-(ex/.0130)**4)*f*(ez<(top+bot)/2); d[:,2]+=w*.0014; return d
def deform_blink(p):
    x,y,z=p.T; ax=np.abs(x); c=np.stack([ax,y,z],-1)-EYE; r=np.linalg.norm(c,axis=1); d=np.zeros_like(p); a,top,bot=lids(c[:,0])
    w=np.clip(1-(c[:,2]-top)/.0085,0,1)*(c[:,2]>top-.0014)*(np.abs(a)<.999)*(y<EYE[1])*(r<.0222); w=w*w*(3-2*w); dz=(bot-top+.0004)*w; nz=c[:,2]+dz; q=np.sqrt(np.maximum(r*r-c[:,0]**2-nz**2,1e-8)); d[:,2]=dz; d[:,1]=np.where(w>0,-q-c[:,1],0); return d

def clean_mesh(p,f):
    """keep the biggest connected piece"""
    n=len(p); lab=np.arange(n); E=np.concatenate([np.array([(a[i],a[(i+1)%len(a)]) for a in f for i in range(len(a))])])
    while True:
        m=np.minimum(lab[E[:,0]],lab[E[:,1]]); l2=lab.copy(); np.minimum.at(l2,E[:,0],m); np.minimum.at(l2,E[:,1],m); l2=l2[l2]; l2=l2[l2]
        if (l2==lab).all(): break
        lab=l2
    k=np.bincount(lab).argmax(); keep=lab==k; ix=np.cumsum(keep)-1; return p[keep],[tuple(int(ix[i]) for i in a) for a in f if keep[a[0]]]

def warp(p):
    """last proportions, measured against the photographs: wider skull, longer lower face"""
    p=np.asarray(p,float).copy(); ax=np.abs(p[:,0]); z=p[:,2]; p[:,0]+=np.sign(p[:,0])*.0064*st(.036,.070,ax)*(1-st(-.11,-.165,z))*(1-.60*st(.030,.105,z)); lo=np.clip(-.004-z,0,.115); p[:,0]-=np.sign(p[:,0])*.0040*np.exp(-((z-.076)/.026)**2)*st(.018,.052,ax)
    p[:,2]=z-.055*lo+.0085*st(.030,.105,z)+.0105*st(-.074,-.112,z)*(1-st(-.140,-.225,z)); return p
