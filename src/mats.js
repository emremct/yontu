// Materials: baked rooms, marble, and Onur himself, who can be stone or skin at every point of his body
import * as THREE from 'three'
export const U={time:{value:0},noise:{value:null},marbleC:{value:null},marbleN:{value:null},chiselN:{value:null},knit:{value:null},mirror:{value:null},mirrorOn:{value:0},mirrorM:{value:new THREE.Matrix4()},res:{value:new THREE.Vector2(1,1)}}
export const TRI=`
uniform sampler2D marbleC,marbleN,chiselN,knit,noiseT; uniform float time;
vec3 triW(vec3 n){vec3 w=pow(abs(n),vec3(9.));return w/(w.x+w.y+w.z);}
float tdi(){return fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));}
#define PICK(p,w) float dd=tdi();vec3 gx=dFdx(p),gy=dFdy(p);vec2 q,a,b;int ax;if(dd<w.x){q=p.zy;a=gx.zy;b=gy.zy;ax=0;}else if(dd<w.x+w.y){q=p.xz;a=gx.xz;b=gy.xz;ax=1;}else{q=p.xy;a=gx.xy;b=gy.xy;ax=2;}
vec3 triC(sampler2D t,vec3 p,vec3 w){PICK(p,w)return textureGrad(t,q,a,b).rgb;}
vec3 triN(sampler2D t,vec3 p,vec3 n,vec3 w,float k,out float rough){PICK(p,w)vec3 c=textureGrad(t,q,a,b).rgb;rough=c.b;vec2 v=(c.xy*2.-1.)*k;vec3 o=ax==0?vec3(0.,v.y,v.x):ax==1?vec3(v.x,0.,v.y):vec3(v,0.);return dot(n,n)>.1?normalize(n+o):o;}
`
const uni=s=>Object.assign(s.uniforms,{marbleC:U.marbleC,marbleN:U.marbleN,chiselN:U.chiselN,knit:U.knit,noiseT:U.noise,time:U.time,mirrorT:U.mirror,mirrorOn:U.mirrorOn,mirrorM:U.mirrorM,res:U.res})
// surfaces of the rooms -------------------------------------------------------------------
const ENV={ // tint, texture scale (1/m), chisel amount, roughness base+var, spec occlusion, mirror
  floor:{tint:[.17,.155,.14],s:.30,c:0,r:.18,rv:.5,m:1,dust:1}, wall:{tint:[.50,.455,.40],s:.22,c:.55,r:.92,rv:0,plaster:1}, marble:{tint:[.80,.78,.74],s:.42,c:.30,r:.55,rv:.4}, wood:{tint:[.27,.165,.09],s:.5,c:.35,r:.8,rv:.1,wood:1}, dark:{tint:[.05,.05,.05],s:.5,c:.1,r:.5,rv:.2},
  cut:{tint:[.80,.79,.765],s:.16,c:.42,r:.62,rv:.3,saw:1}, rock:{tint:[.53,.505,.46],s:.13,c:.9,r:.9,rv:0}}
export function baked(name,lm,o={}){ const e={...ENV[name],...o}; const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.7,metalness:0}); m.name=name
  m.defines={...m.defines,USE_LMX:1}; const L={lmT:{value:lm},lmR:{value:o.range||6},lmTint:{value:o.lmTint||new THREE.Color(1,1,1)},shSun:{value:o.shSun??1.6}}; m.userData.L=L
  m.onBeforeCompile=s=>{ uni(s); Object.assign(s.uniforms,L)
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW,vG;varying vec2 vL;varying vec4 vC;').replace('#include <project_vertex>','#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;vG=normalize(mat3(modelMatrix)*objectNormal);vL=uv;vC=gl_Position;')
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 vW,vG;varying vec2 vL;varying vec4 vC;uniform sampler2D lmT,mirrorT;uniform float lmR,mirrorOn,shSun;uniform vec3 lmTint;uniform vec2 res;uniform mat4 mirrorM;${TRI}float gR,gSh=1.;vec3 gW,gN,gPt=vec3(0.);`)
    .replace('#include <map_fragment>',`vec3 G=normalize(vG);gW=triW(G);vec3 P=vW*${e.s.toFixed(3)};vec3 big=texture2D(noiseT,vW.xz*.045+vW.y*.07).rgb;vec3 T=vec3(${e.tint.join(',')});
      ${e.wood?`float gr=texture2D(noiseT,vec2(dot(vW,vec3(.9,.3,.05))*.25,dot(vW,vec3(3.1,2.7,3.7)))).g;diffuseColor.rgb=T*(.55+.9*gr);`:
        e.plaster?`vec3 pl=triC(noiseT,vW*.21,gW);float damp=smoothstep(3.2,.0,vW.y+pl.g*2.4);diffuseColor.rgb=T*(.72+.5*pl.r)*(1.-.32*damp);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.30,.20,.14),smoothstep(.60,.72,pl.r*.6+pl.g*.5)*.55);`:
        `vec3 mc=triC(marbleC,P,gW);diffuseColor.rgb=T*mix(vec3(1.),mc*1.22,.92)*(.82+.32*big.r);`}
      ${e.saw?`float sw=texture2D(noiseT,vec2(vW.y*1.7+big.g*.1,(vW.x+vW.z)*.02)).g;diffuseColor.rgb*=.84+.30*sw;diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.62,.50,.38),smoothstep(.56,.75,big.g)*(1.-G.y)*.75);float wet=smoothstep(.55,.0,vW.y)*(1.-smoothstep(.5,1.,G.y));diffuseColor.rgb*=1.-.55*wet;diffuseColor.rgb*=mix(vec3(1.),vec3(.40,.42,.50),smoothstep(-60.,-69.,vW.z)*smoothstep(.5,.0,G.y)*smoothstep(28.,14.,abs(vW.x)));`:''}
      ${e.dust?`float du=texture2D(noiseT,vW.xz*.11).r*.6+texture2D(noiseT,vW.xz*.6).g*.4;float dust=smoothstep(.42,.72,du+smoothstep(3.,7.,abs(vW.x))*.22);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.52,.49,.45),dust*.55);`:''}`)
    .replace('#include <roughnessmap_fragment>',`float r1,r2;gN=triN(marbleN,P*2.,G,gW,.35,r1);${e.c?`gN=triN(chiselN,vW*${(e.s*2.2).toFixed(3)},gN,gW,${e.c.toFixed(2)},r2);`:''}float roughnessFactor=clamp(${e.r.toFixed(2)}+${e.rv.toFixed(2)}*(r1-.45)${e.dust?'+dust*.55':''},.05,1.);gR=roughnessFactor;`)
    .replace('#include <normal_fragment_maps>','normal=normalize((viewMatrix*vec4(gN,0.)).xyz);')
    .replace('#include <lights_fragment_begin>',THREE.ShaderChunk.lights_fragment_begin.replace('directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap','gSh = ( receiveShadow ) ? getShadow( directionalShadowMap').replace('#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )','gPt=reflectedLight.directDiffuse;\n#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )'))
    .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
      vec3 lm=texture2D(lmT,vL).rgb;lm=lm*lm*lmR*lmTint;float lu=dot(lm,vec3(.3,.5,.2));float sunny=smoothstep(.12*shSun,.6*shSun,lu);lm*=mix(vec3(1.),mix(vec3(.80,.82,.86),vec3(.16,.20,.27),sunny),1.-gSh);lm*=clamp(1.+dot(gN-G,vec3(.35,.8,.1))*.9,.55,1.45);
      reflectedLight.directDiffuse=gPt;reflectedLight.indirectDiffuse=diffuseColor.rgb*lm;reflectedLight.directSpecular*=sunny*gSh;reflectedLight.indirectSpecular*=clamp(lu*2.2,.03,1.);
      ${e.m?`if(mirrorOn>.5){vec4 mq=mirrorM*vec4(vW,1.);vec2 q=mq.xy/mq.w;q+=(gN.xz)*.035;float f=pow(1.-saturate(dot(normal,normalize(vViewPosition))),4.);float ro=roughnessFactor;vec3 mr=textureLod(mirrorT,vec2(q.x,q.y),ro*5.5).rgb;reflectedLight.indirectSpecular=mr*(.05+.75*f)*smoothstep(.85,.15,ro);}`:''}`) }
  m.customProgramCacheKey=()=>'baked-'+name+JSON.stringify(o.key||0); return m }
// skin over stone ------------------------------------------------------------------------
// uSph: spheres in the rest pose (xyz, radius) inside which he is alive
export const life=()=>({uSph:{value:Array.from({length:6},()=>new THREE.Vector4(0,0,0,-1))},uAll:{value:0},uDeq:{value:new THREE.Matrix4()},uGlow:{value:1},uDust:{value:0},uGaze:{value:new THREE.Vector2()},uCrack:{value:0},uWarm:{value:1}})
const FIELD=`uniform vec4 uSph[6];uniform float uAll,uGlow,uDust,uCrack,uWarm;uniform vec2 uGaze;varying vec3 vR;varying vec3 vRN;
float alive(vec3 p,out float edge){float d=1e3;for(int i=0;i<6;i++)if(uSph[i].w>0.)d=min(d,distance(p,uSph[i].xyz)-uSph[i].w);d=min(d,distance(p,vec3(0.,1.35,0.))-uAll*1.75+.0);float n=texture2D(noiseT,p.xy*1.9+p.z*1.3).g-.5+(texture2D(noiseT,p.zy*7.+p.x*5.).g-.5)*.35;d+=n*.16;edge=exp(-abs(d)*70.);return smoothstep(.006,-.006,d);}`
export function flesh(kind,L,maps={}){ const S={head:{r:.5},skin:{r:.52},hair:{r:.62},tee:{r:.95},pants:{r:.92},shoe:{r:.6},sole:{r:.7},eye:{r:.04},metal:{r:.18,metal:1}}[kind]
  const C={head:[.6,.33,.25],skin:[.625,.385,.292],hair:[1,1,1],tee:[.80,.785,.755],pants:[.088,.088,.094],shoe:[.030,.030,.034],sole:[.70,.68,.64],eye:[.5,.46,.44],metal:[.86,.84,.80]}[kind]
  const m=new THREE.MeshPhysicalMaterial({color:0xffffff,roughness:S.r,metalness:0,vertexColors:true,side:kind=='hair'||kind=='tee'||kind=='pants'?THREE.DoubleSide:THREE.FrontSide}); m.name='on_'+kind; if(kind=='tee'||kind=='pants'){ m.sheen=.6; m.sheenRoughness=.6; m.sheenColor=new THREE.Color(kind=='tee'?0x8a8378:0x20242c) }
  const own={hC:{value:maps.c||null},hN:{value:maps.n||null}}
  m.onBeforeCompile=s=>{ uni(s); Object.assign(s.uniforms,L,own)
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vR,vRN;varying vec2 vH;uniform mat4 uDeq;').replace('#include <begin_vertex>','#include <begin_vertex>\nvR=(uDeq*vec4(position,1.)).xyz;vRN=normal;vH=uv;')
    const head=kind=='head', skin=head||kind=='skin', cloth=kind=='tee'||kind=='pants'
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec2 vH;uniform sampler2D hC,hN;${TRI}${FIELD}float gA,gE,gSkin=0.,gAO=1.;vec3 gHN;`)
    .replace('#include <color_fragment>',`gA=alive(vR,gE);gSkin=${skin?'gA':'0.'};
      ${kind=='hair'?`if(gA<.5)discard;vec3 hum=vColor.rgb*vec3(.60,.62,.66);gAO=.35+.65*vH.x;`:`gAO=vColor.r;vec3 hum=vec3(${C.join(',')});`}
      ${head?`hum=texture2D(hC,vH).rgb;gHN=texture2D(hN,vH).rgb;`:''}
      ${kind=='skin'?`float m1=texture2D(noiseT,vR.xy*9.+vR.z*5.).r,m2=texture2D(noiseT,vR.zy*31.+vR.x*17.).g;hum*=.86+.28*m1;hum=mix(hum,vec3(.60,.27,.21),.20*smoothstep(.52,.70,m2));`:''}
      ${cloth?`vec3 kn=texture2D(knit,vH*${kind=='tee'?'9.':'7.'}).rgb;hum*=${kind=='tee'?'.94+.10*kn.x':'.70+.6*kn.b'};hum*=.92+.16*texture2D(noiseT,vH*3.).r;`:''}
      ${kind=='pants'?`{vec2 lq=vec2(abs(vR.x)-.106,vR.z-.002);float lr=max(length(lq),.03),pxs=length(fwidth(vR))*.7+.0002;float d=abs(fract(atan(lq.y,lq.x)*4.13803+.5)-.5)*lr*.24166;float ln=smoothstep(.0011+pxs,max(.0011-pxs,0.),d)*min(1.,.0026/pxs);hum=mix(hum,vec3(.50,.49,.46),.62*ln*(.75+.5*texture2D(noiseT,vR.xy*14.).b));}`:''}
      ${kind=='eye'?`vec2 e=(vH-.5)*2.-uGaze;float er=length(e);float ea=atan(e.y,e.x);float fi=texture2D(noiseT,vec2(ea*1.9,er*.35)).b;float iris=smoothstep(.425,.395,er);vec3 ir=mix(vec3(.012,.007,.005),vec3(.036,.018,.010),smoothstep(.14,.32,er)*fi*1.35);ir*=1.-.75*smoothstep(.31,.41,er);ir*=smoothstep(.150,.178,er);float vein=texture2D(noiseT,vH*1.7).b;hum=mix(vec3(.440,.400,.385)*(1.-.12*vein),ir,iris);hum=mix(hum,vec3(.55,.24,.20),smoothstep(.70,.88,abs(vH.x-.5)*2.)*.6);gAO=smoothstep(.34,-.06,(vH.y-.5)*2.)*.74+.26;`:''}
      vec3 W3=triW(normalize(vRN));vec3 st=triC(marbleC,vR*1.15,W3);st=st*vec3(.80,.785,.755)*1.08;
      ${head?`float gv=dot(hum,vec3(.33));st*=mix(1.,.55+.9*smoothstep(.0,.22,gv),.42);`:''}
      ${kind=='eye'?`float er2=length((vH-.5)*2.);st*=1.-.45*smoothstep(.36,.40,er2)*smoothstep(.45,.41,er2)-.6*smoothstep(.155,.13,er2);`:''}
      ${kind=='pants'?'st*=.93;':''}
      float cr=texture2D(noiseT,vR.xy*1.3+vR.z).r;float ck=smoothstep(.030,.0,abs(cr-.5))*smoothstep(.35,.6,texture2D(noiseT,vR.zy*.9).g);st*=1.-.5*ck;
      diffuseColor.rgb=mix(st*(.55+.45*gAO),hum*mix(1.,gAO,.6),gA);`)
    .replace('#include <roughnessmap_fragment>',`float rs;vec3 oN=triN(marbleN,vR*2.6,vec3(0.),W3,.22,rs);rs=clamp(.50+(rs-.45)*.5,.25,.9);float roughnessFactor=mix(rs,${head?'clamp(gHN.b*1.02,.22,1.)':kind=='skin'?'.50+.12*(m2-.5)':S.r.toFixed(2)},gA);`)
    .replace('#include <metalnessmap_fragment>',`float metalnessFactor=${S.metal?'gA':'0.'};`)
    .replace('#include <normal_fragment_maps>',`
      ${head?`{vec3 q0=dFdx(vViewPosition),q1=dFdy(vViewPosition);vec2 s0=dFdx(vH),s1=dFdy(vH);vec3 Nn=normal;vec3 a=cross(q1,Nn),b=cross(Nn,q0);vec3 Tn=a*s0.x+b*s1.x,Bn=a*s0.y+b*s1.y;float dd=max(dot(Tn,Tn),dot(Bn,Bn));float iv=dd==0.?0.:inversesqrt(dd);vec2 h=(gHN.xy*2.-1.)*mix(1.25,.85,gA);vec3 hn=vec3(h,sqrt(max(.05,1.-dot(h,h))));normal=normalize(-Tn*iv*hn.x-Bn*iv*hn.y+Nn*hn.z);}`:''}
      ${cloth?`{vec2 k=(kn.xy*2.-1.)*${kind=='tee'?'.16':'.0'};normal=normalize(normal+vec3(k,0.)*gA);}`:''}
      normal=normalize(normal+oN*(1.-gA));`)
    .replace('#include <lights_physical_fragment>',`#include <lights_physical_fragment>`)
    .replace('#include <lights_physical_pars_fragment>',THREE.ShaderChunk.lights_physical_pars_fragment.replace('float dotNL = saturate( dot( geometryNormal, directLight.direction ) );\n\n	vec3 irradiance = dotNL * directLight.color;',`float nl0=dot(geometryNormal,directLight.direction);float dotNL=saturate(nl0);vec3 wr=vec3(.42,.14,.06)*gSkin+vec3(.10)*(1.-gA);vec3 irradiance=pow(saturate((vec3(nl0)+wr)/(1.+wr)),1.+wr)*directLight.color;`))
    .replace('#include <aomap_fragment>',`reflectedLight.indirectDiffuse*=gAO*mix(vec3(1.),vec3(1.06,.97,.94),gSkin);reflectedLight.indirectSpecular*=gAO*gAO${skin?'*mix(1.,.55,gA)':cloth?'*.6':''};reflectedLight.directSpecular*=smoothstep(.0,.5,gAO)${skin?'*mix(1.,.62,gA)':kind=='hair'?'*.35':''};
      ${skin?'{float rim=pow(1.-saturate(dot(normal,normalize(vViewPosition))),3.);reflectedLight.indirectDiffuse+=vec3(.55,.16,.09)*rim*gA*.10*irradiance*smoothstep(.03,.22,diffuseColor.g);}':''}`)
    .replace('#include <emissivemap_fragment>',`totalEmissiveRadiance+=vec3(2.6,1.35,.42)*gE*uGlow*(uAll>1.02?0.:1.)*step(.001,gE);`) }
  m.customProgramCacheKey=()=>'flesh-'+kind; return m }
// things that break: shards fly apart on the GPU --------------------------------------------
export function shardMat(o={}){ const m=new THREE.MeshStandardMaterial({roughness:.55,side:THREE.DoubleSide}); const L={uLo:{value:new THREE.Vector3()},uHi:{value:new THREE.Vector3()},uT:{value:new Float32Array(6).fill(0)},uCr:{value:0},uFloor:{value:0},uTint:{value:new THREE.Color(o.tint||0xffffff)},uGold:{value:0},uDq:{value:new THREE.Matrix4()}}; m.userData.L=L
  m.onBeforeCompile=s=>{ uni(s); Object.assign(s.uniforms,L)
    s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
      attribute vec4 color;uniform vec3 uLo,uHi;uniform float uT[6];uniform float uFloor;varying vec3 vR,vRN;varying float vD,vTm;
      mat3 rotA(vec3 a,float t){float c=cos(t),s=sin(t),k=1.-c;return mat3(c+a.x*a.x*k,a.y*a.x*k+a.z*s,a.z*a.x*k-a.y*s,a.x*a.y*k-a.z*s,c+a.y*a.y*k,a.z*a.y*k+a.x*s,a.x*a.z*k+a.y*s,a.y*a.z*k-a.x*s,c+a.z*a.z*k);}
      vec3 h3(float n){return fract(sin(vec3(n,n+1.7,n+3.1)*vec3(43.7,71.3,113.9))*4373.1)*2.-1.;}`)
    .replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
      vec3 cB=vec3(color.r,color.g,color.b);vec3 lo=vec3(uLo.x,uLo.z,-uHi.y),hi=vec3(uHi.x,uHi.z,-uLo.y);vec3 cen=vec3(mix(uLo.x,uHi.x,cB.x),mix(uLo.z,uHi.z,cB.z),-mix(uLo.y,uHi.y,cB.y));int gi=int(1.5-uv.y);float T=uT[gi];float rn=uv.x;float t=max(0.,T-rn*.28);vTm=t;vec3 h=h3(rn*91.+uv.y);mat3 RR=rotA(normalize(h+.01),t*(2.+5.*rn));vRN=objectNormal;objectNormal=RR*objectNormal;`)
    .replace('#include <begin_vertex>',`vec3 transformed=position;vR=position;vec3 dir=normalize(vec3(cen.x,.15,cen.z)+h*.35);vec3 vel=dir*(1.1+1.9*rn)+vec3(0.,1.2*rn,0.);vec3 pc=cen+vel*t*(1.-.18*min(t,2.))+vec3(0.,-4.9*t*t,0.);float fl=uFloor+.03;float land=step(pc.y,fl);float sh=1.-smoothstep(2.2,3.6,t);pc.y=max(pc.y,fl);transformed=pc+RR*(position-cen)*sh;vD=T;`)
    .replace('#include <defaultnormal_vertex>','#include <defaultnormal_vertex>')
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 vR,vRN;varying float vD,vTm;uniform float uCr,uGold;uniform vec3 uTint;${TRI}`)
    .replace('#include <map_fragment>',`vec3 W3=triW(normalize(vRN));vec3 st=triC(marbleC,vR*${o.rough?'.53+.31':'1.15'},W3)*vec3(.80,.785,.755)*1.06;${o.rough?`st*=.78+.4*triC(noiseT,vR*1.1,W3).g;`:''}diffuseColor.rgb=st*uTint;if(!gl_FrontFacing)diffuseColor.rgb*=vec3(.42,.36,.30);float cr=texture2D(noiseT,vR.xy*.9+vR.z*.7).r;float ck=smoothstep(.022+.03*uCr,.0,abs(cr-.5));float cz=ck*uCr;diffuseColor.rgb*=1.-.75*cz;`)
    .replace('#include <roughnessmap_fragment>',`float rs;vec3 oN=triN(${o.rough?'chiselN':'marbleN'},vR*${o.rough?'1.5':'2.6'},vec3(0.),W3,${o.rough?'.75':'.22'},rs);float roughnessFactor=${o.rough?'.85':'clamp(.46+(rs-.45)*.5,.2,.9)'};`)
    .replace('#include <normal_fragment_maps>','normal=normalize(normal+oN*(gl_FrontFacing?1.:.2));')
    .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=vec3(3.4,1.6,.45)*cz*(.55+.45*sin(time*2.2+vR.y*3.))*uGold;') }
  m.customProgramCacheKey=()=>'shard'+(o.rough?1:0); return m }
// giant marble pieces: every piece is stretched along the lines of sight of one point uE ---------
export function pieceMat(n){ const m=new THREE.MeshStandardMaterial({roughness:.5}); const L={uE:{value:new THREE.Vector3()},uK:{value:new Float32Array(32).fill(1)},uC:{value:new THREE.Vector3()},uM:{value:new THREE.Matrix3()},uSeam:{value:0},uSc:{value:n||.16}}; m.userData.L=L
  m.onBeforeCompile=s=>{ uni(s); Object.assign(s.uniforms,L)
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float pid;uniform vec3 uE,uC;uniform mat3 uM;uniform float uK[32];varying vec3 vR,vRN,vWp;').replace('#include <beginnormal_vertex>','vec3 objectNormal=uM*normal;vRN=normal;').replace('#include <begin_vertex>','int pi=int(pid+.5);vR=position;vec3 wp=uC+uM*position;vec3 transformed=uE+(wp-uE)*uK[pi];vWp=transformed;')
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 vR,vRN,vWp;uniform float uSeam,uSc;${TRI}`)
    .replace('#include <map_fragment>',`vec3 W3=triW(normalize(vRN));vec3 st=triC(marbleC,vR*uSc,W3)*vec3(.84,.82,.785);float gr=triC(noiseT,vR*uSc*.7,W3).g;st*=.80+.38*gr;st*=mix(.55,1.,smoothstep(-.1,1.3,vWp.y));diffuseColor.rgb=st;`)
    .replace('#include <roughnessmap_fragment>','float rs;vec3 oN=triN(marbleN,vR*uSc*2.4,vec3(0.),W3,.26,rs);vec3 oC=triN(chiselN,vR*uSc*1.7,vec3(0.),W3,.22,rs);float roughnessFactor=clamp(.52+(gr-.5)*.5,.25,.9);')
    .replace('#include <normal_fragment_maps>','normal=normalize(normal+(viewMatrix*vec4(oN+oC,0.)).xyz);')
    .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=vec3(3.2,1.5,.42)*uSeam*smoothstep(.035,.0,abs(texture2D(noiseT,vR.xy*uSc*.5+vR.z*uSc*.4).r-.5)*2.);') }
  m.customProgramCacheKey=()=>'piece'; return m }
// still water ------------------------------------------------------------------------------
export function waterMat(o={}){ return new THREE.ShaderMaterial({uniforms:{noiseT:U.noise,time:U.time,mirrorT:U.mirror,mirrorOn:U.mirrorOn,mirrorM:U.mirrorM,deep:{value:new THREE.Color(...(o.deep||[.012,.045,.048]))},hor:{value:new THREE.Color(...(o.hor||[.8,.6,.5]))},sun:{value:o.sun},sunC:{value:o.sunC},fogC:{value:new THREE.Color(...(o.fog||[.8,.6,.5]))},fogD:{value:o.fogD||.01},rip:{value:Array.from({length:4},()=>new THREE.Vector4(0,0,-99,0))}},
  vertexShader:`varying vec3 w;void main(){w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,
  fragmentShader:`varying vec3 w;uniform sampler2D noiseT,mirrorT;uniform mat4 mirrorM;uniform float time,mirrorOn,fogD;uniform vec3 deep,hor,sun,sunC,fogC;uniform vec4 rip[4];
  void main(){vec3 V=cameraPosition-w;float D=length(V);V/=D;vec2 p=w.xz;float t=time;vec2 n=(texture2D(noiseT,p*.055+vec2(t*.010,t*.006)).rg+texture2D(noiseT,p*.13-vec2(t*.013,-t*.009)).gb+.6*texture2D(noiseT,p*.47+vec2(-t*.02,t*.017)).br-1.3)*.16;
    for(int i=0;i<4;i++){vec2 q=p-rip[i].xy;float r=length(q),a=t-rip[i].z;if(a>0.&&a<9.){float k=r-a*2.1;n+=q/max(r,.1)*sin(k*5.)*exp(-k*k*.7)*exp(-a*.55)*rip[i].w;}}
    n*=1./(1.+D*.035);vec3 N=normalize(vec3(n.x,1.,n.y));float f=.02+.98*pow(1.-max(dot(N,V),0.),5.);f=clamp(f*1.15+.06,0.,1.);
    vec4 mq=mirrorM*vec4(w,1.);vec3 r=mirrorOn>.5?textureLod(mirrorT,mq.xy/mq.w+n*vec2(.55,.9)*(.35+2.2/(D+3.)),1.1).rgb:hor;
    vec3 c=mix(deep*(1.+.9*texture2D(noiseT,p*.02).r),r,f);vec3 H=normalize(V+sun);c+=sunC*pow(max(dot(N,H),0.),420.)*5.;c=mix(c,fogC,1.-exp(-D*D*fogD*fogD));gl_FragColor=vec4(c,1.);}`}) }
// plain stone with world-fixed grain, also for instances -------------------------------------
export function stoneMat(o={}){ const m=new THREE.MeshStandardMaterial({roughness:.7}); m.onBeforeCompile=s=>{ uni(s); Object.assign(s.uniforms,o.uniforms||{}); s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vR,vRN,vW;').replace('#include <begin_vertex>','#include <begin_vertex>\nvR=position;vRN=normal;\n#ifdef USE_INSTANCING\nvR+=instanceMatrix[3].xyz*3.7;vW=(instanceMatrix*vec4(position,1.)).xyz;\n#else\nvW=(modelMatrix*vec4(position,1.)).xyz;\n#endif')
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 vR,vRN,vW;${TRI}${o.glsl||''}`).replace('#include <map_fragment>',`vec3 W3=triW(normalize(vRN));vec3 st=triC(marbleC,vR*1.1,W3)*vec3(.80,.78,.74);float gr=triC(noiseT,vR*1.6,W3).g;st*=.62+.7*gr;diffuseColor.rgb=mix(st,vec3(.30,.27,.17),smoothstep(.50,.70,gr)*.55);`).replace('#include <roughnessmap_fragment>','float rs;vec3 oN=triN(chiselN,vR*2.2,vec3(0.),W3,.55,rs);float roughnessFactor=.82;').replace('#include <normal_fragment_maps>','normal=normalize(normal+(viewMatrix*vec4(oN,0.)).xyz);').replace('#include <emissivemap_fragment>',o.emis||'') }; m.customProgramCacheKey=()=>'stone'+(o.key||''); return m }
