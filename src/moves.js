// movements made by hand: springs, two-bone reaching, and the gestures (strike, hand on heart, looking at his palms)
import * as THREE from 'three'
const {Quaternion:Q,Vector3:V,Matrix4:M}=THREE
// critically damped spring: starts and stops without a jerk
export const damp=(s,to,w,dt)=>{ const e=Math.exp(-w*dt), d=s.x-to, t=(s.v+w*d)*dt; s.x=to+(d+t)*e; s.v=(s.v-w*t)*e; return s.x }
export const wrap=a=>((a+Math.PI)%6.283185307+6.283185307)%6.283185307-Math.PI
// smooth curve through [time,value] keys, never overshoots (pchip)
export const curve=(t,k)=>{ const n=k.length; if(t<=k[0][0]) return k[0][1]; if(t>=k[n-1][0]) return k[n-1][1]; let i=0; while(t>k[i+1][0]) i++; const sl=j=>(k[j+1][1]-k[j][1])/(k[j+1][0]-k[j][0]), tan=j=>{ if(j==0||j==n-1) return 0; const a=sl(j-1),b=sl(j); return a*b<=0?0:2*a*b/(a+b) }; const h=k[i+1][0]-k[i][0],u=(t-k[i][0])/h,u2=u*u,u3=u2*u; return (2*u3-3*u2+1)*k[i][1]+(u3-2*u2+u)*h*tan(i)+(3*u2-2*u3)*k[i+1][1]+(u3-u2)*h*tan(i+1) }
const m1=new M(),m2=new M(),X_=new V(),Y_=new V(),Z_=new V(); const basis=(m,a,b)=>{ X_.copy(a).normalize(); Y_.copy(b).addScaledVector(X_,-X_.dot(b)).normalize(); Z_.crossVectors(X_,Y_); return m.makeBasis(X_,Y_,Z_) }
// the turn that takes the directions (a0,b0) to (a1,b1)
export const aim=(a0,b0,a1,b1)=>{ basis(m1,a0,b0); basis(m2,a1,b1); return new Q().setFromRotationMatrix(m2.multiply(m1.transpose())) }
const S=.6157,C=.788; export const HAND={L:{ax:new V(S,-C,0),palm:new V(-C,-S,0)},R:{ax:new V(-S,-C,0),palm:new V(C,-S,0)}}
const v3=(t,k)=>new V(curve(t,k.map(q=>[q[0],q[1]])),curve(t,k.map(q=>[q[0],q[2]])),curve(t,k.map(q=>[q[0],q[3]])))
/* every gesture: len seconds, optional hit moment, f(t,a,out). out collects what overlapping gestures ask for:
   yaw/lean/tilt of the trunk, hip shift, foot shifts, and per arm {w,p,ax,palm,pole,curl} */
export const ACTS={
  strike:{len:1.35,hit:.50,f(t,a,o){ const two=a.side==0, sides=two?['L','R']:[a.side>0?'L':'R'], s=a.side, H=a.at
    o.feet=Math.max(o.feet,curve(t,[[0,0],[.12,1],[1.18,1],[1.35,0]]))
    o.yaw+=s*curve(t,[[0,0],[.30,.50],[.50,-.42],[.64,-.44],[1.30,0]]); o.lean+=curve(t,[[0,0],[.28,two?-.13:-.07],[.50,.24],[.64,.27],[1.30,0]]); o.hz+=curve(t,[[0,0],[.28,-.075],[.50,.075],[.64,.085],[1.25,0]]); o.hy+=curve(t,[[0,0],[.26,-.030],[.50,-.070],[.70,-.060],[1.28,0]])
    const bz=curve(t,[[0,0],[.06,0],[.30,-.26],[.86,-.26],[1.18,0]]), up=curve(t,[[0,0],[.06,0],[.18,.06],[.30,0],[.86,0],[1.02,.05],[1.18,0]]); const f=s>0?o.fL:o.fR; f[2]+=bz; f[1]+=up; if(up>0) f[3]+=curve(t,[[.06,0],[.2,.25],[.30,.0],[.86,.0],[1.0,.25],[1.18,0]])
    for(const k of sides){ const x=k=='L'?1:-1, h=H.clone(); h.x+=x*(two?.10:.03); const w=curve(t,[[0,0],[.24,1],[.74,1],[1.32,0]]); const p=v3(t,[[0,x*.30,.98,.06],[.30,x*.29,1.26,.02],[.50,h.x,h.y,h.z],[.62,h.x,h.y,h.z],[.90,x*.24,1.12,.26],[1.32,x*.27,.90,.10]])
      const g=curve(t,[[0,0],[.28,.8],[.48,1],[.66,1],[1.2,0]]); o.arm[k].push({w,p,ax:new V(x*.35*(1-g),-1+1.92*g,.25+.15*g),palm:new V(-x*(1-g),0,.05+g),pole:new V(x*.75,-.55,-.55),curl:.35*curve(t,[[0,0],[.28,1],[.46,0],[.7,0],[1,.6],[1.3,0]])}) } }},
  heart:{len:3.4,hit:1.0,f(t,a,o){ const w=curve(t,[[0,0],[.75,1],[2.4,1],[3.4,0]]), p=v3(t,[[0,-.30,.95,.12],[.45,-.26,1.12,.32],[1.0,-.075,1.265,.205],[2.4,-.075,1.265,.205],[3.4,-.28,.96,.14]]); const g=curve(t,[[0,0],[.95,1],[2.4,1],[3.3,0]])
    o.arm.R.push({w,p,ax:new V(-.5+1.45*g,-1+1.28*g,.25),palm:new V(.8*(1-g),0,-g-.02),pole:new V(-.8,-.75,.1),curl:.25}); o.lean+=.05*w; o.nod+=.16*curve(t,[[0,0],[1.1,1],[2.2,1],[3.3,0]]); o.yaw+=.06*w }},
  palms:{len:6.2,hit:1.2,f(t,a,o){ const w=curve(t,[[0,0],[1.1,1],[4.9,1],[6.2,0]]), g=curve(t,[[0,0],[1.3,1],[4.8,1],[6.1,0]]), b=Math.sin(t*1.7)*.006; for(const k of['L','R']){ const x=k=='L'?1:-1; const turn=curve(t,[[1.6,0],[2.6,1],[3.6,1],[4.4,0]])*(x>0?.25:.15); o.arm[k].push({w,p:new V(x*(.30-.15*g),.93+.20*g+b,.10+.22*g),ax:new V(x*(.45-.55*g),-1+1.18*g,.15+.85*g),palm:new V(-x*(1-g)-x*turn,.05+g,-.12),pole:new V(x*.55,-1,-.35),curl:.42-.2*turn}) } o.nod+=.30*g; o.lean+=.03*g }} }
