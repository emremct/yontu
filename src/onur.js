// Onur: skeleton, recorded walks (CC0), breathing, blinking, looking around, and the slow change from stone to skin
import * as THREE from 'three'
import {flesh,life} from './mats.js'
import {glb,json,tex} from './load.js'
import {damp,curve,aim,HAND,ACTS} from './moves.js'
const {Quaternion:Q,Vector3:V}=THREE, X=new V(1,0,0),Y=new V(0,1,0),Z=new V(0,0,1), q1=new Q(),q2=new Q(),v1=new V()
export const PLACES={eyeL:[.031,1.676,.073],eyeR:[-.031,1.676,.073],handL:[.56,.92,0],handR:[-.56,.92,0],heart:[.04,1.30,.05],face:[0,1.652,.05]}
export class Onur{
  static async load(){ const o=new Onur(); const [g,cj,c,n]=await Promise.all([glb('onur'),json('clips.json'),tex('head_c',{srgb:true,rep:false,an:8}),tex('head_n',{rep:false,an:8})]); o.init(g,cj,c,n); return o }
  init(g,cj,c,n){ this.root=new THREE.Group(); this.body=g.scene; this.root.add(g.scene); this.L=life(); this.mesh={}; this.fx=cj.fps
    g.scene.traverse(m=>{ if(m.isMesh){ let k=m.name.replace(/[^a-zA-Z]/g,''); const kind={head:'head',hair:'hair',eyeL:'eye',eyeR:'eye',ring:'metal',arms:'skin',chest:'skin',armhair:'hair',tee:'tee',collar:'tee',hem:'tee',pants:'pants',cuff:'pants',shoe:'shoe',sole:'sole'}[k]||'skin'; m.material=flesh(kind,this.L,{c,n}); m.frustumCulled=false; m.castShadow=kind!='hair'&&k!='ring'; m.receiveShadow=kind!='eye'; this.mesh[k]=m } })
    this.sk=this.mesh.head.skeleton; this.bones={}; for(const m of Object.values(this.mesh)) if(m.skeleton) m.skeleton.bones.forEach(b=>this.bones[b.name]=b)
    g.scene.updateMatrixWorld(true); const s=this.sk; this.L.uDeq.value.multiplyMatrices(s.bones[0].matrixWorld,s.boneInverses[0]).multiply(this.mesh.head.bindMatrix)
    this.deqs={}; for(const [k,m] of Object.entries(this.mesh)){ const d=new THREE.Matrix4().multiplyMatrices(m.skeleton.bones[0].matrixWorld,m.skeleton.boneInverses[0]).multiply(m.bindMatrix); const b=m.material.onBeforeCompile; m.material.onBeforeCompile=(sh,r)=>{ b(sh,r); sh.uniforms.uDeq={value:d} } }
    // clips
    const bin=Uint8Array.from(atob(cj.data),c=>c.charCodeAt(0)), raw=new Int16Array(bin.buffer); this.names=cj.bones; this.K=cj.bones.length*4+3; this.raw=raw; this.clips=cj.clips; this.rest=this.bones.hips.position.clone(); this.pose={}; this.names.forEach(b=>this.pose[b]=new Q()); this.hip=new V()
    this.lay=[{c:'idle',t:0,w:1}]; this.speed=0; this.gait=0; this.look=new V(); this.lookW=0; this.lookQ=new Q(); this.blinkT=2; this.smile=0; this.brace=0; this.breath=1; this.still=0; this.time=0; this.yaw=0; this.gz=new THREE.Vector2(); this.step=0; this.acts=[]; this.braceTo=0; this.yawV=0; this.spr={}
    this.par={}; for(const b of this.names) this.par[b]=this.bones[b].parent?.isBone?this.bones[b].parent.name:null }
  // every value that chases another one goes through a spring
  sp(k,to,w,dt){ return damp(this.spr[k]??={x:to,v:0},to,w,dt) }
  reset(){ this.acts=[]; this.spr={}; this.braceTo=0; this.brace=0; this.yawV=0; this.back=false; this.gait=0; this.hold=null }
  act(n,o={}){ const a={n,t:0,...ACTS[n],...o}; this.acts.push(a); return new Promise(R=>a.R=R) }
  // place and turn of a bone in his own space, from the pose being built
  fk(b,q,v){ const p=this.par[b]; if(!p){ q.copy(this.pose[b]); v.copy(this.rest).add(this.hip); return } this.fk(p,q,v); v.add(new V().copy(this.bones[b].position).applyQuaternion(q)); q.multiply(this.pose[b]) }
  // shoulder-elbow-wrist or hip-knee-ankle: put the end at `to`, bend towards `pole`
  ik(a,b,c,to,pole,w,end){ if(w<=0) return; const P=this.pose, Qp=new Q(), A=new V(), t=new V(); this.fk(this.par[a],Qp,A); A.add(t.copy(this.bones[a].position).applyQuaternion(Qp)); const B=this.bones[b].position,C=this.bones[c].position,l1=B.length(),l2=C.length(), arm=a[0]=='u'
    const D=to.clone().sub(A), n=D.clone().normalize(), m=l1+l2, r=D.length(), d=Math.max(Math.abs(l1-l2)+.02,r<m*.94?r:m*(.94+.058*(1-Math.exp(-(r/m-.94)/.058)))); const pl=pole.clone().addScaledVector(n,-n.dot(pole)).normalize(), ca=THREE.MathUtils.clamp((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1), sa=Math.sqrt(1-ca*ca)
    const u=n.clone().multiplyScalar(ca).addScaledVector(pl,sa), f=A.clone().addScaledVector(n,d).sub(A).addScaledVector(u,-l1).normalize(), h=new V().crossVectors(pl,u).normalize(), bend=new V(0,0,arm?1:-1), d1=B.clone().normalize(), d2=C.clone().normalize()
    const q1w=aim(d1,new V().crossVectors(d1,bend),u,h), q2w=aim(d2,new V().crossVectors(d2,bend),f,h); P[a].slerp(Qp.clone().invert().multiply(q1w),w); P[b].slerp(q1w.clone().invert().multiply(q2w),w); if(end){ const Qe=new Q(),e=new V(); this.fk(b,Qe,e); P[c].slerp(Qe.invert().multiply(end),w) } }
  sph(i,name,r){ const p=PLACES[name]; this.L.uSph.value[i].set(p[0],p[1],p[2],r) }
  play(c,fade=.4,o={}){ if(this.lay.at(-1).c==c) return; this.lay.push({c,t:o.at||0,w:0,f:fade,...o}) }
  // a calm way of standing instead of the recording's fighting stance
  calm(P){ const t=this.time, w=.92, e=new THREE.Euler(), R=(b,x,y,z)=>P[b].slerp(q2.setFromEuler(e.set(x,y,z)),w), s=Math.sin(t*.53)*.012; R('hips',0,0,s);R('spine',.02,0,-s);R('chest',-.02,0,-s*.5);R('neck',.05,0,0);R('head',-.04,0,s); R('thighL',-.02,.10,.045-s);R('thighR',.03,-.12,-.045-s);R('shinL',.05,0,0);R('shinR',.04,0,0);R('footL',-.03,0,-.04);R('footR',-.07,0,.04);R('toeL',0,0,0);R('toeR',0,0,0); R('shldL',0,0,-.09);R('shldR',0,0,.09);R('uarmL',.05,.1,-.36);R('uarmR',.03,-.1,.36);R('farmL',-.24,.15,-.06);R('farmR',-.20,-.15,.06);R('handL',-.05,0,0);R('handR',-.05,0,0); for(const f of['fingL','fingR','fing2L','fing2R'])P[f].slerp(q2.identity(),.62); P.hip.multiplyScalar(.1) }
  sample(c,t,out){ const k=this.clips[c],at=k.at/2; let f=k.loop?((t/k.len)%1+1)%1*(k.n-1):Math.min(Math.max(t/k.len,0),1)*(k.n-1); const i=Math.floor(f),j=Math.min(i+1,k.n-1),a=f-i,K=this.K,r=this.raw,S=1/32767
    this.names.forEach((b,n)=>{ const p=at+i*K+n*4,s=at+j*K+n*4; q1.set(r[p]*S,r[p+1]*S,r[p+2]*S,r[p+3]*S).normalize(); q2.set(r[s]*S,r[s+1]*S,r[s+2]*S,r[s+3]*S).normalize(); out[b].slerpQuaternions(q1,q2,a) }); const h=at+i*K+K-3,g=at+j*K+K-3; out.hip.set(0,1,2).set((r[h]+(r[g]-r[h])*a)*S*2,(r[h+1]+(r[g+1]-r[h+1])*a)*S*2,(r[h+2]+(r[g+2]-r[h+2])*a)*S*2); return out }
  tmp(){ if(!this.T){ this.T={hip:new V()}; this.names.forEach(b=>this.T[b]=new Q()) } return this.T }
  update(dt){ this.time+=dt; const P=this.pose, T=this.tmp(); let first=true
    let cm=0; const mix=(w,c=0)=>{ this.names.forEach(b=>first?P[b].copy(T[b]):P[b].slerp(T[b],w)); first?this.hip.copy(T.hip):this.hip.lerp(T.hip,w); cm=first?c:cm+(c-cm)*w; first=false }
    this.lay.forEach((l,i)=>{ l.t+=dt*(l.rate??1)*(1-this.still); if(i) l.w=Math.min(1,l.w+dt/l.f); const w=l.w*l.w*(3-2*l.w); this.sample(l.c,l.t,T); const c=l.c=='idle'&&!this.noCalm; if(c) this.calm(T); mix(w,c?1:0) }); while(this.lay.length>1&&this.lay[1].w>=1) this.lay.shift()
    // walking over whatever is playing; turning on the spot takes small steps too
    const tr=Math.abs(this.yawV), sp_=Math.abs(this.speed); this.gait=Math.min(1,Math.max(0,this.sp('gait',Math.max(Math.min(1,sp_/.62),Math.min(.5,Math.max(0,tr-.35)*.32)),11,dt))); if(this.gait>.004){ const w=this.clips.walk, v=w.v*.985; this.phase=(this.phase||0)+dt*Math.min(1.85,Math.max(.62,sp_/v,Math.min(.9,tr*.4)))*(this.speed<0?-1:1); this.sample('walk',this.phase,T); mix(this.gait); const s=Math.floor(this.phase/w.len*2+.25); if(s!=this.step){ this.step=s; if(this.gait>.35) this.onstep?.() } }
    const add=(b,ax,a)=>P[b].premultiply(q1.setFromAxisAngle(ax,a)), br=Math.sin(this.time*1.45)*this.breath*(1-this.still)
    { const k=.05*(1-cm); add('shldL',Z,-k); add('shldR',Z,k); add('uarmL',Z,k*.7); add('uarmR',Z,-k*.7) }
    add('chest',X,-.012*br); add('shldL',Z,.012*br); add('shldR',Z,-.012*br); add('neck',X,.008*br)
    this.brace=Math.max(0,this.sp('brace',this.braceTo,7,dt)); if(this.brace>.001){ const k=this.brace; add('spine',X,.26*k); add('head',X,-.10*k); add('uarmR',X,-.95*k); add('farmR',X,-1.25*k); add('uarmR',Z,.25*k); add('thighL',X,-.22*k); add('shinL',X,.25*k) }
    this.gesture(dt,add)
    for(const b of this.names) this.bones[b].quaternion.copy(P[b]); this.bones.hips.position.set(this.rest.x+this.hip.x*.985,this.rest.y+this.hip.y*.985,this.rest.z+this.hip.z*.985)
    // look at
    this.lw=Math.min(1,Math.max(0,this.sp('look',this.lookW,4.5,dt))); if(this.lw>.002){ this.root.updateMatrixWorld(true); const h=this.bones.head; h.getWorldPosition(v1); const d=this.look.clone().sub(v1); d.applyQuaternion(q1.copy(this.root.quaternion).invert()); let ya=Math.atan2(d.x,d.z),pi=Math.atan2(-d.y,Math.hypot(d.x,d.z)); ya=THREE.MathUtils.clamp(ya,-1,1); pi=THREE.MathUtils.clamp(pi,-.55,.5); this.ya=this.sp('ya',ya,5.5,dt); this.pi=this.sp('pi',pi,5.5,dt)
      const par=h.parent.getWorldQuaternion(new Q()).premultiply(q1.copy(this.root.quaternion).invert()); const want=q2.setFromEuler(new THREE.Euler(this.pi*.82,this.ya*.82,0,'YXZ')); const loc=par.invert().multiply(want); h.quaternion.slerp(loc,this.lw); this.gz.set(THREE.MathUtils.clamp(ya-this.ya*.82,-.5,.5)*.55,THREE.MathUtils.clamp(-(pi-this.pi*.82),-.4,.4)*.5).multiplyScalar(this.lw) } else this.gz.multiplyScalar(.9)
    this.sac=(this.sac||0)-dt; if(this.sac<0){ this.sac=.6+Math.random()*2.2; this.sx=(Math.random()-.5)*.05; this.sy=(Math.random()-.5)*.03 } const G=this.L.uGaze.value; G.x+=(this.gz.x+this.sx-G.x)*Math.min(1,dt*18); G.y+=(this.gz.y+this.sy-G.y)*Math.min(1,dt*18)
    // face
    this.blinkT-=dt; let bl=0; if(this.blinkT<.22) bl=Math.sin(Math.max(0,this.blinkT)/.22*Math.PI); if(this.blinkT<0) this.blinkT=1.8+Math.random()*3.6; bl=Math.max(bl*(1-this.still),this.shut||0)
    for(const m of [this.mesh.head,this.mesh.hair]){ const d=m.morphTargetDictionary; m.morphTargetInfluences[d.smile]=this.smile; m.morphTargetInfluences[d.blink]=bl } }
  gesture(dt,add){ if(!this.acts.length) return; const P=this.pose, o={yaw:0,lean:0,nod:0,hx:0,hy:0,hz:0,feet:0,fL:[0,0,0,0],fR:[0,0,0,0],arm:{L:[],R:[]}}, q=new Q(); for(const a of this.acts){ const t0=a.t; a.t+=dt; a.f(Math.min(a.t,a.len),a,o); if(t0<a.hit&&a.t>=a.hit) a.on?.(); if(a.t>=a.len) a.R?.() } this.acts=this.acts.filter(a=>a.t<a.len)
    const ft={}; if(o.feet>0) for(const k of['L','R']){ const p=new V(),e=new Q(); this.fk('foot'+k,e,p); ft[k]={p,e:e.clone()} }
    this.hip.x+=o.hx; this.hip.y+=o.hy; this.hip.z+=o.hz; add('hips',Y,o.yaw*.30); add('spine',Y,o.yaw*.30); add('chest',Y,o.yaw*.40); add('neck',Y,-o.yaw*.40); add('head',Y,-o.yaw*.35); add('spine',X,o.lean*.5); add('chest',X,o.lean*.5); add('neck',X,-o.lean*.35+o.nod*.4); add('head',X,-o.lean*.35+o.nod*.6)
    for(const k in ft){ const d=o['f'+k], p=ft[k].p; p.x+=d[0]; p.y+=d[1]; p.z+=d[2]; this.ik('thigh'+k,'shin'+k,'foot'+k,p,new V(k=='L'?.12:-.12,0,1),o.feet,ft[k].e.premultiply(q.setFromAxisAngle(X,d[3]))) }
    for(const k of['L','R']) for(const m of o.arm[k]){ const x=k=='L'?1:-1; this.ik('uarm'+k,'farm'+k,'hand'+k,m.p,m.pole,m.w,aim(HAND[k].ax,HAND[k].palm,m.ax,m.palm)); q.setFromAxisAngle(Z,-x*m.curl); P['fing'+k].slerp(q,m.w); P['fing2'+k].slerp(q,m.w) } }
  headPos(o=new V()){ return this.bones.head.getWorldPosition(o).add(v1.set(0,.055,0)) }
}
