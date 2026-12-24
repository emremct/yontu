// Film look: HDR scene -> bloom, sun rays, depth of field, tone curve, grade, grain
import * as THREE from 'three'
const V=`varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`
const quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2)); quad.frustumCulled=false
const cam=new THREE.OrthographicCamera(-1,1,1,-1,0,1), sc=new THREE.Scene(); sc.add(quad)
const mat=(f,un)=>new THREE.ShaderMaterial({vertexShader:V,fragmentShader:'varying vec2 u;\n'+f,uniforms:un,depthTest:false,depthWrite:false,toneMapped:false})
export class Post{
  constructor(r,q){ this.r=r; this.q=q; const t={value:null}, px={value:new THREE.Vector2()}
    this.look={exposure:1,bloom:.5,rays:0,sun:new THREE.Vector2(.5,.5),raysCol:new THREE.Color(1,.8,.6),vig:.9,grain:.035,sat:1,contrast:1.04,lift:new THREE.Color(0,0,0),gain:new THREE.Color(1,1,1),fade:0,fadeCol:new THREE.Color(0,0,0),focus:3,dof:0,flash:0}
    this.down=mat(`uniform sampler2D t;uniform vec2 px;uniform float first;void main(){vec3 a=vec3(0.);float w=0.;for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,mod(float(i),2.)<.5?-1.:1.);vec3 c=texture2D(t,u+o*px).rgb;c=min(c,vec3(24.));float k=first>.5?1./(1.+max(c.r,max(c.g,c.b))):1.;a+=c*k;w+=k;}vec3 m=min(texture2D(t,u).rgb,vec3(24.));float k=first>.5?1./(1.+max(m.r,max(m.g,m.b))):1.;a+=m*k;w+=k;a/=w;if(first>.5){float l=max(a.r,max(a.g,a.b));a*=smoothstep(.55,1.9,l);}gl_FragColor=vec4(a,1.);}`,{t,px,first:{value:0}})
    this.up=mat(`uniform sampler2D t,b;uniform vec2 px;uniform float k;void main(){vec3 a=vec3(0.);for(int x=-1;x<2;x++)for(int y=-1;y<2;y++){float w=(x==0?2.:1.)*(y==0?2.:1.);a+=texture2D(t,u+vec2(x,y)*px).rgb*w;}gl_FragColor=vec4(texture2D(b,u).rgb+a/16.*k,1.);}`,{t:{value:null},b:{value:null},px:{value:new THREE.Vector2()},k:{value:.85}})
    this.ray=mat(`uniform sampler2D t;uniform vec2 s;void main(){vec2 d=(s-u)/24.;vec2 p=u;vec3 a=vec3(0.);float w=1.;for(int i=0;i<24;i++){a+=texture2D(t,p).rgb*w;w*=.955;p+=d;}gl_FragColor=vec4(a/16.,1.);}`,{t:{value:null},s:{value:this.look.sun}})
    this.fin=mat(`uniform sampler2D t,bl,ry,dp;uniform vec2 px,nf;uniform float exposure,bloom,rays,vig,grain,sat,contrast,fade,time,focus,dof,flash;uniform vec3 raysCol,lift,gain,fadeCol;
      float z(vec2 p){float d=texture2D(dp,p).r;return nf.x*nf.y/(nf.y-d*(nf.y-nf.x));}
      vec3 agx(vec3 v){const mat3 m=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104);v=m*v;v=clamp(log2(max(v,1e-6)),-12.47393,4.026069);v=(v+12.47393)/16.5;vec3 x2=v*v,x4=x2*x2;v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232;
        float l=dot(v,vec3(.2126,.7152,.0722));v=pow(max(v,0.),vec3(1.16));v=l*.0+mix(vec3(dot(v,vec3(.2126,.7152,.0722))),v,1.24);const mat3 n=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116);return n*v;}
      void main(){vec3 c;
      #ifdef DOF
        float d=z(u);float r=clamp(abs(d-focus)/max(d,.1)*dof-.02,0.,1.)*7.;vec3 a=texture2D(t,u).rgb;float w=1.;if(dof>0.){for(int i=0;i<22;i++){float f=float(i)+.5;float q=sqrt(f/22.);float an=f*2.39996;vec2 o=vec2(cos(an),sin(an))*q;vec2 p=u+o*px*r*1.6;float e=z(p);float k=clamp(abs(e-focus)/max(e,.1)*dof-.02,0.,1.)*7.;float s=e>d?min(k,r+.6):k;float g=smoothstep(q*r-1.,q*r+.2,s)*step(.01,r)+.0001;a+=min(texture2D(t,p).rgb,vec3(14.))*g;w+=g;}}c=a/w;
      #else
        c=texture2D(t,u).rgb;
      #endif
        c+=texture2D(bl,u).rgb*bloom*.16; c+=texture2D(ry,u).rgb*raysCol*rays; vec2 v=u-.5;c*=1.-vig*dot(v,v)*1.15; c=c*exposure*gain+lift; c=agx(max(c,0.)); c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,sat); c=(c-.5)*contrast+.5;
        float g=fract(sin(dot(gl_FragCoord.xy+fract(time)*vec2(91.7,37.3),vec2(12.9898,78.233)))*43758.5453); c+=(g-.5)*grain*(1.-.5*c); c=mix(c,fadeCol,fade); c+=flash; gl_FragColor=vec4(c,1.);}`,{t:{value:null},bl:{value:null},ry:{value:null},dp:{value:null},px:{value:new THREE.Vector2()},nf:{value:new THREE.Vector2(.1,500)},time:{value:0}})
    for(const k in this.look) if(!this.fin.uniforms[k]) this.fin.uniforms[k]={value:this.look[k]}
    if(q.dof) this.fin.defines={DOF:1}
    this.mips=[]; this.ups=[] }
  size(w,h){ const T=THREE, o={type:T.HalfFloatType,minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:false}
    this.main?.dispose(); this.mips.concat(this.ups).forEach(x=>x.dispose()); this.rays?.dispose()
    this.main=new T.WebGLRenderTarget(w,h,{...o,depthBuffer:true,samples:this.q.msaa}); if(this.q.dof){ this.main.depthTexture=new T.DepthTexture(w,h,T.UnsignedIntType) }
    this.mips=[];this.ups=[]; let a=w,b=h; for(let i=0;i<6;i++){ a=Math.max(2,a>>1);b=Math.max(2,b>>1); this.mips.push(new T.WebGLRenderTarget(a,b,o)); if(i<5) this.ups.push(new T.WebGLRenderTarget(a,b,o)) }
    this.rays=new T.WebGLRenderTarget(w>>2,h>>2,o); this.w=w;this.h=h }
  pass(m,to){ quad.material=m; this.r.setRenderTarget(to); this.r.render(sc,cam) }
  render(scene,camera,time){ const r=this.r,L=this.look; r.setRenderTarget(this.main); r.clear(); r.render(scene,camera); const info=r.info.render.triangles
    let src=this.main; const D=this.down.uniforms; this.mips.forEach((m,i)=>{ D.t.value=src.texture; D.px.value.set(1/src.width,1/src.height); D.first.value=i?0:1; this.pass(this.down,m); src=m })
    if(L.rays>0){ this.ray.uniforms.t.value=this.mips[1].texture; this.pass(this.ray,this.rays) }
    const U=this.up.uniforms; let t=this.mips[5]; for(let i=4;i>=0;i--){ U.t.value=t.texture; U.b.value=this.mips[i].texture; U.px.value.set(1/t.width,1/t.height); this.pass(this.up,this.ups[i]); t=this.ups[i] }
    const F=this.fin.uniforms; const d0=F.dof.value; for(const k in L) F[k].value=L[k]; F.dof.value=Math.abs(L.dof-d0)<.004?L.dof:d0+(L.dof-d0)*.07; F.t.value=this.main.texture; F.bl.value=t.texture; F.ry.value=this.rays.texture; F.dp.value=this.main.depthTexture; F.px.value.set(1/this.w*this.h/900,1/this.h*this.h/900); F.nf.value.set(camera.near,camera.far); F.time.value=time%10
    this.pass(this.fin,null); return info }
}
