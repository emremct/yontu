"""Skeleton, hands, shoes, and the clothes: a loose white tee and dark trousers, draped with Blender's cloth simulation.
Rest pose and bone names follow the CC0 clips in clips.json: every bone rests unrotated, arms hang 38 degrees from the vertical."""
import numpy as np, math
from sdf import *
from head import st
HS=.95; HEAD=np.array([0,-.006,1.668]); an=math.radians(38); AD=np.array([math.sin(an),0,-math.cos(an)])
SH=np.array([.178,.014,1.414]); EL=SH+AD*.288; WR=EL+AD*.262; HX=.100; ZH=.945; ZK=.505; ZA=.092
J=dict(hips=(0,.0,.985),spine=(0,.004,1.10),chest=(0,.010,1.25),neck=(0,.024,1.490),head=(0,.012,1.606))
PAR=dict(hips=None,spine='hips',chest='spine',neck='chest',head='neck')
for s,k in(('L',1),('R',-1)):
    m=lambda p:(k*p[0],p[1],p[2])
    J.update({'shld'+s:(k*.030,.006,1.438),'uarm'+s:m(SH),'farm'+s:m(EL),'hand'+s:m(WR),'fing'+s:m(WR+AD*.088),'fing2'+s:m(WR+AD*.128),'thumb'+s:m(WR+AD*.045+np.array([0,-.030,0])),'thigh'+s:(k*HX,.004,ZH-.01),'shin'+s:(k*HX,-.004,ZK),'foot'+s:(k*HX,.018,ZA),'toe'+s:(k*HX,-.096,.024)})
    PAR.update({'shld'+s:'chest','uarm'+s:'shld'+s,'farm'+s:'uarm'+s,'hand'+s:'farm'+s,'fing'+s:'hand'+s,'fing2'+s:'fing'+s,'thumb'+s:'hand'+s,'thigh'+s:'hips','shin'+s:'thigh'+s,'foot'+s:'shin'+s,'toe'+s:'foot'+s})
BONES=['hips','spine','chest','neck','head']+[b+s for s in 'LR' for b in('shld','uarm','farm','hand','fing','fing2','thumb','thigh','shin','foot','toe')]
def m_(P): return (np.abs(P[0]),P[1],P[2])
def torso(P,o=0.):
    """a solid man: full chest, a little belly, shoulders that slope down from a thick neck"""
    M=m_(P); d=ell(P,(0,.012,1.285),(.170+o,.124+o,.180+o)); d=smin(d,ell(P,(0,-.010,1.115),(.154+o,.130+o,.150+o)),.06); d=smin(d,ell(P,(0,.012,.985),(.170+o,.126+o,.115+o)),.05)
    d=smin(d,ell(M,(.074,-.060,1.335),(.092+o,.046+o,.070+o)),.055); d=smin(d,cap(M,(.045,.024,1.440),(.176,.014,1.404),.052+o*.6,.050+o*.6),.045); d=smin(d,ell(M,(.10,.078,1.33),(.084+o,.050+o,.115+o)),.04)
    d=smin(d,cap(M,(.028,.034,1.510),(.130,.024,1.436),.030+o*.5,.034+o*.5),.045)
    return smin(d,ecap(P,(0,.026,1.42),(0,.016,1.60),.070+o*.5,.063+o*.5,1.),.045)
def arm(P,r0,r1,r2):
    M=m_(P); d=smin(cap(M,SH,EL,r0,r1),cap(M,EL,WR,r1,r2),.02); d=smin(d,ell(M,SH+AD*.02+np.array([.006,0,.0]),(.053*r0/.050,.053*r0/.050,.068*r0/.050)),.03); d=smin(d,ell(M,SH+AD*.150+np.array([0,-.014,0]),(.040*r0/.050,.040*r0/.050,.070)),.03)
    return smin(d,cap(M,EL+AD*.02,EL+AD*.13,r1*1.16,r1*.92),.03)
def leg(P,r0,r1,r2):
    M=m_(P); return smin(cap(M,(HX,.004,ZH),(HX,-.004,ZK),r0,r1),cap(M,(HX,-.004,ZK),(HX,.018,ZA),r1,r2),.03)
def hand(P):
    M=m_(P); fwd=np.array([0,-1.,0]); inn=np.cross(AD,fwd); inn=inn if inn[0]<0 else -inn; at=lambda a,b,c: WR+AD*a*1.12+fwd*b*1.16+inn*c*1.06
    d=cap(M,at(-.03,0,0),at(.012,0,0),.0292,.0268); d=smin(d,ell(M,at(.050,.002,.004),(.030,.042,.040)),.012)
    for b,l in ((.026,.076),(.009,.081),(-.008,.078),(-.024,.071)): d=smin(d,cap(M,at(.018,b*.6,0),at(l,b,.001),.0155,.0118),.009)
    for b,l,L in ((.0275,.077,.064),(.0092,.082,.072),(-.0092,.079,.067),(-.0262,.072,.052)):
        p0,p1,p2,p3=at(l,b,.001),at(l+L*.46,b*1.04,.008),at(l+L*.76,b*1.02,.018),at(l+L*.96,b,.030)
        q=cap(M,p0,p1,.0106,.0094); q=smin(q,cap(M,p1,p2,.0094,.0086),.003); q=smin(q,cap(M,p2,p3,.0086,.0072),.003); q=smin(q,sph(M,p1,.0100),.003); q=smin(q,sph(M,p2,.0090),.002); d=smin(d,q,.0040); d=smin(d,sph(M,p0-inn*.004,.0098),.006)
        nl=p3+(p3-p2)/np.linalg.norm(p3-p2)*.0-inn*.0062; d=smin(d,ell(M,nl,(.0040,.0052,.0066)),.0012)
    q=cap(M,at(.018,.016,.008),at(.050,.042,.018),.0165,.0125); q=smin(q,cap(M,at(.050,.042,.018),at(.082,.050,.026),.0118,.0090),.004); d=smin(d,q,.012)
    for b in(.018,.004,-.010): d=smin(d,cap(M,at(.022,b*.7,-.0165),at(.074,b*1.4,-.0095),.0018,.0018),.004)
    return d
def forearm(P): return smin(arm(P,.056,.0465,.0292),hand(P),.014)
def shoe(P):
    M=m_(P); d=cap(M,(HX+.002,.044,.050),(HX+.006,-.070,.042),.040,.038); d=smin(d,ell(M,(HX+.009,-.128,.036),(.046,.066,.034)),.035); d=smin(d,ell(M,(HX+.001,.056,.050),(.036,.034,.046)),.02); d=smin(d,cap(M,(HX,.018,ZA),(HX,.022,ZA+.03),.044,.045),.03)
    d=np.maximum(d,-(P[2]-.022)); sm_=np.abs(P[2]-.052+.15*np.clip(-P[1]-.06,0,.1)); lace=0
    for i in range(5): y=-.028-.017*i; z=.092-.0125*i; lace=np.maximum(lace,np.exp(-((P[1]-y+.35*(M[0]-HX-.005)*(1 if i%2 else -1))/.0036)**2)*st(.026,.020,np.abs(M[0]-HX-.005))*st(.02,.04,P[2]))
    return d-.0032*lace-.0010*np.exp(-(sm_/.002)**2)
def sole(P):
    M=m_(P); e=np.minimum(np.sqrt(((M[0]-HX-.009)/.0520)**2+((P[1]+.112)/.086)**2)-1,np.sqrt(((M[0]-HX-.001)/.043)**2+((P[1]-.046)/.054)**2)-1)*.045
    br=np.maximum(np.abs(M[0]-HX-.004)-(.041+.006*np.clip(-P[1]*8,0,1)),np.abs(P[1]+.03)-.085); return np.maximum(smin(e,br,.02),np.abs(P[2]-.013)-.013)-.002
def bodyc(P): return smin(smin(torso(P),arm(P,.057,.048,.030),.035),leg(P,.094,.064,.043),.05)
# garments, before gravity
def tee0(P):
    M=m_(P); t=(M[0]-SH[0])*AD[0]+(M[2]-SH[2])*AD[2]; b=torso(P,.022); tube=np.maximum((np.sqrt((P[0]/.188)**2+((P[1]+.002)/.156)**2)-1)*.155,np.maximum(P[2]-1.22,.70-P[2])); b=smin(b,tube,.07)
    return smin(b,np.maximum(cap(M,SH+np.array([-.012,0,-.012]),EL,.066,.088),t-.255),.040)
def pants0(P):
    """wide straight legs, a little too long, so that they fold over the shoe"""
    M=m_(P); d=smin(ell(P,(0,.012,.985),(.174,.138,.130)),cap(M,(HX+.006,.004,ZH-.02),(HX+.010,-.002,ZK),.101,.087),.045); return smin(d,cap(M,(HX+.010,-.002,ZK),(HX+.010,.004,.03),.087,.081),.05)
