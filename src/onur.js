// Onur: skeleton, recorded walks (CC0), breathing, blinking, looking around, and the slow change from stone to skin
import * as THREE from 'three'
import {flesh,life} from './mats.js'
import {glb,json,tex} from './load.js'
const {Quaternion:Q,Vector3:V}=THREE, X=new V(1,0,0),Y=new V(0,1,0),Z=new V(0,0,1), q1=new Q(),q2=new Q(),v1=new V()
export const PLACES={eyeL:[.032,1.665,.075],eyeR:[-.032,1.665,.075],handL:[.52,.94,0],handR:[-.52,.94,0],heart:[.04,1.30,.05],face:[0,1.64,.05]}
export class Onur{
  static async load(){ const o=new Onur(); const [g,cj,c,n]=await Promise.all([glb('onur'),json('clips.json'),tex('head_c',{srgb:true,rep:false,an:8}),tex('head_n',{rep:false,an:8})]); o.init(g,cj,c,n); return o }
  init(g,cj,c,n){ this.root=new THREE.Group(); this.body=g.scene; this.root.add(g.scene); this.L=life(); this.mesh={}; this.fx=cj.fps
    g.scene.traverse(m=>{ if(m.isMesh){ let k=m.name.replace(/[^a-zA-Z]/g,''); const kind={head:'head',hair:'hair',eyeL:'eye',eyeR:'eye',ring:'metal',arms:'skin',chest:'skin',tee:'tee',collar:'tee',pants:'pants',shoe:'shoe',sole:'sole'}[k]||'skin'; m.material=flesh(kind,this.L,{c,n}); m.frustumCulled=false; m.castShadow=kind!='hair'&&k!='ring'; m.receiveShadow=kind!='eye'; this.mesh[k]=m } })
    this.sk=this.mesh.head.skeleton; this.bones={}; for(const m of Object.values(this.mesh)) if(m.skeleton) m.skeleton.bones.forEach(b=>this.bones[b.name]=b)
    g.scene.updateMatrixWorld(true); const s=this.sk; this.L.uDeq.value.multiplyMatrices(s.bones[0].matrixWorld,s.boneInverses[0]).multiply(this.mesh.head.bindMatrix)
    this.deqs={}; for(const [k,m] of Object.entries(this.mesh)){ const d=new THREE.Matrix4().multiplyMatrices(m.skeleton.bones[0].matrixWorld,m.skeleton.boneInverses[0]).multiply(m.bindMatrix); const b=m.material.onBeforeCompile; m.material.onBeforeCompile=(sh,r)=>{ b(sh,r); sh.uniforms.uDeq={value:d} } }
    // clips
    const bin=Uint8Array.from(atob(cj.data),c=>c.charCodeAt(0)), raw=new Int16Array(bin.buffer); this.names=cj.bones; this.K=cj.bones.length*4+3; this.raw=raw; this.clips=cj.clips; this.rest=this.bones.hips.position.clone(); this.pose={}; this.names.forEach(b=>this.pose[b]=new Q()); this.hip=new V()
    this.lay=[{c:'idle',t:0,w:1}]; this.speed=0; this.gait=0; this.look=new V(); this.lookW=0; this.lookQ=new Q(); this.blinkT=2; this.smile=0; this.brace=0; this.breath=1; this.still=0; this.time=0; this.yaw=0; this.gz=new THREE.Vector2(); this.step=0 }
  sph(i,name,r){ const p=PLACES[name]; this.L.uSph.value[i].set(p[0],p[1],p[2],r) }
  play(c,fade=.4,o={}){ if(this.lay.at(-1).c==c) return; this.lay.push({c,t:o.at||0,w:0,f:fade,...o}); if(this.lay.length>4) this.lay.shift() }
  sample(c,t,out){ const k=this.clips[c],at=k.at/2; let f=k.loop?((t/k.len)%1+1)%1*(k.n-1):Math.min(Math.max(t/k.len,0),1)*(k.n-1); const i=Math.floor(f),j=Math.min(i+1,k.n-1),a=f-i,K=this.K,r=this.raw,S=1/32767
    this.names.forEach((b,n)=>{ const p=at+i*K+n*4,s=at+j*K+n*4; q1.set(r[p]*S,r[p+1]*S,r[p+2]*S,r[p+3]*S).normalize(); q2.set(r[s]*S,r[s+1]*S,r[s+2]*S,r[s+3]*S).normalize(); out[b].slerpQuaternions(q1,q2,a) }); const h=at+i*K+K-3,g=at+j*K+K-3; out.hip.set(0,1,2).set((r[h]+(r[g]-r[h])*a)*S*2,(r[h+1]+(r[g+1]-r[h+1])*a)*S*2,(r[h+2]+(r[g+2]-r[h+2])*a)*S*2); return out }
  tmp(){ if(!this.T){ this.T={hip:new V()}; this.names.forEach(b=>this.T[b]=new Q()) } return this.T }
  update(dt){ this.time+=dt; const P=this.pose, T=this.tmp(); let first=true
    const mix=(w)=>{ this.names.forEach(b=>first?P[b].copy(T[b]):P[b].slerp(T[b],w)); first?this.hip.copy(T.hip):this.hip.lerp(T.hip,w); first=false }
    this.lay.forEach((l,i)=>{ l.t+=dt*(l.rate??1)*(1-this.still); if(i) l.w=Math.min(1,l.w+dt/l.f); const w=l.w*l.w*(3-2*l.w); this.sample(l.c,l.t,T); mix(w) }); while(this.lay.length>1&&this.lay[1].w>=1) this.lay.shift()
    // a calm way of standing instead of the recording's fighting stance
    if(this.lay.at(-1).c=='idle'&&!this.noCalm){ const t=this.time, w=.92, R=(b,x,y,z)=>P[b].slerp(q2.setFromEuler(new THREE.Euler(x,y,z)),w), s=Math.sin(t*.53)*.012; R('hips',0,0,s);R('spine',.02,0,-s);R('chest',-.02,0,-s*.5);R('neck',.05,0,0);R('head',-.04,0,s); R('thighL',-.02,.10,.035-s);R('thighR',.03,-.12,-.035-s);R('shinL',.05,0,0);R('shinR',.04,0,0);R('footL',-.03,0,-.03);R('footR',-.07,0,.03);R('toeL',0,0,0);R('toeR',0,0,0); R('shldL',0,0,-.17);R('shldR',0,0,.17);R('uarmL',.05,.1,-.36);R('uarmR',.03,-.1,.36);R('farmL',-.24,.15,-.06);R('farmR',-.20,-.15,.06);R('handL',-.05,0,0);R('handR',-.05,0,0); for(const f of['fingL','fingR','fing2L','fing2R'])P[f].slerp(q2.identity(),.45); this.hip.multiplyScalar(.1) }
    // walking over whatever is playing
    const tg=Math.min(1,this.speed/.55); this.gait+=(tg-this.gait)*Math.min(1,dt*7); if(this.gait>.01){ const w=this.clips.walk, v=w.v*.985; this.phase=(this.phase||0)+dt*Math.min(1.85,Math.max(.55,this.speed/v)); this.sample('walk',this.phase,T); mix(this.gait); const s=Math.floor(this.phase/w.len*2+.25); if(s!=this.step){ this.step=s; if(this.gait>.5) this.onstep?.() } }
    const add=(b,ax,a)=>P[b].premultiply(q1.setFromAxisAngle(ax,a)), br=Math.sin(this.time*1.45)*this.breath*(1-this.still)
    if(!(this.lay.at(-1).c=='idle'&&!this.noCalm)||this.gait>.1){ const k=.10*(this.lay.at(-1).c=='idle'?this.gait:1); add('shldL',Z,-k); add('shldR',Z,k); add('uarmL',Z,k*.7); add('uarmR',Z,-k*.7) }
    add('chest',X,-.012*br); add('shldL',Z,.012*br); add('shldR',Z,-.012*br); add('neck',X,.008*br)
    if(this.brace>0){ const k=this.brace; add('spine',X,.26*k); add('head',X,-.10*k); add('uarmR',X,-.95*k); add('farmR',X,-1.25*k); add('uarmR',Z,.25*k); add('thighL',X,-.22*k); add('shinL',X,.25*k) }
    // arms a little closer to the body than the recording
    add('uarmL',Z,-.06*(1-this.brace)); add('uarmR',Z,.06*(1-this.brace))
    for(const b of this.names) this.bones[b].quaternion.copy(P[b]); this.bones.hips.position.set(this.rest.x+this.hip.x*.985,this.rest.y+this.hip.y*.985,this.rest.z+this.hip.z*.985)
    // look at
    this.lw=(this.lw||0)+(this.lookW-(this.lw||0))*Math.min(1,dt*3); if(this.lw>.01){ this.root.updateMatrixWorld(true); const h=this.bones.head; h.getWorldPosition(v1); const d=this.look.clone().sub(v1); d.applyQuaternion(q1.copy(this.root.quaternion).invert()); let ya=Math.atan2(d.x,d.z),pi=Math.atan2(-d.y,Math.hypot(d.x,d.z)); ya=THREE.MathUtils.clamp(ya,-1,1); pi=THREE.MathUtils.clamp(pi,-.55,.5); this.ya=(this.ya||0)+(ya-(this.ya||0))*Math.min(1,dt*3.2); this.pi=(this.pi||0)+(pi-(this.pi||0))*Math.min(1,dt*3.2)
      const par=h.parent.getWorldQuaternion(new Q()).premultiply(q1.copy(this.root.quaternion).invert()); const want=q2.setFromEuler(new THREE.Euler(this.pi*.82,this.ya*.82,0,'YXZ')); const loc=par.invert().multiply(want); h.quaternion.slerp(loc,this.lw); this.gz.set(THREE.MathUtils.clamp(ya-this.ya*.82,-.5,.5)*.55,THREE.MathUtils.clamp(-(pi-this.pi*.82),-.4,.4)*.5).multiplyScalar(this.lw) } else this.gz.multiplyScalar(.9)
    this.sac=(this.sac||0)-dt; if(this.sac<0){ this.sac=.6+Math.random()*2.2; this.sx=(Math.random()-.5)*.05; this.sy=(Math.random()-.5)*.03 } const G=this.L.uGaze.value; G.x+=(this.gz.x+this.sx-G.x)*Math.min(1,dt*18); G.y+=(this.gz.y+this.sy-G.y)*Math.min(1,dt*18)
    // face
    this.blinkT-=dt; let bl=0; if(this.blinkT<.22) bl=Math.sin(Math.max(0,this.blinkT)/.22*Math.PI); if(this.blinkT<0) this.blinkT=1.8+Math.random()*3.6; bl=Math.max(bl*(1-this.still),this.shut||0)
    for(const m of [this.mesh.head,this.mesh.hair]){ const d=m.morphTargetDictionary; m.morphTargetInfluences[d.smile]=this.smile; m.morphTargetInfluences[d.blink]=bl } }
  headPos(o=new V()){ return this.bones.head.getWorldPosition(o).add(v1.set(0,.055,0)) }
}
