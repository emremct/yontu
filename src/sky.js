// one sky for the quarry morning and the ridge evening: gradient, sun, lit clouds, stars
import * as THREE from 'three'; import {U} from './mats.js'
export const SKYF=`uniform vec3 uSun,uTop,uMid,uHor,uSunC,uCl,uClS;uniform float uCov,uStar,uDisc,uHaze;
vec3 skyBase(vec3 d){float h=max(d.y,0.);float s=max(dot(d,uSun),0.);vec3 c=mix(uHor,uMid,smoothstep(0.,.20,h));c=mix(c,uTop,smoothstep(.10,.75,h));c+=uSunC*(pow(s,6.)*.16+pow(s,42.)*.30)*uHaze;return c;}`
export function sky(o={}){ const u={noiseT:U.noise,time:U.time,uSun:{value:new THREE.Vector3(0,.3,-1).normalize()},uTop:{value:new THREE.Color()},uMid:{value:new THREE.Color()},uHor:{value:new THREE.Color()},uSunC:{value:new THREE.Color()},uCl:{value:new THREE.Color()},uClS:{value:new THREE.Color()},uCov:{value:.5},uStar:{value:0},uDisc:{value:1},uHaze:{value:1},uWind:{value:.004}}
  const m=new THREE.ShaderMaterial({uniforms:u,side:THREE.BackSide,depthWrite:false,fog:false,vertexShader:`varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}`,fragmentShader:`varying vec3 d;uniform sampler2D noiseT;uniform float time,uWind;${SKYF}
  float cl(vec2 p){vec2 w=vec2(time*uWind,time*uWind*.3);return texture2D(noiseT,p*.11+w).r*.55+texture2D(noiseT,p*.31+w*1.6).g*.30+texture2D(noiseT,p*.93+w*2.2).b*.15;}
  void main(){vec3 v=normalize(d);vec3 c=skyBase(v);float s=max(dot(v,uSun),0.);
    float up=max(v.y,0.);vec2 st=v.xz/(up+.16);st.y*=1.35;float a=cl(st);float dn=smoothstep(1.-uCov,1.-uCov+.24,a)*smoothstep(.0,.10,up);vec2 ld=normalize(uSun.xz+1e-4)*.10;float b=cl(st+ld);float lit=clamp(.55+(a-b)*5.5,0.,1.);
    vec3 cc=mix(uClS,uCl,lit)+uSunC*pow(s,9.)*.55*(1.-dn*.75);c=mix(c,cc,dn*.88);
    if(uStar>0.){vec3 g=v*190.;vec3 id=floor(g);float r=fract(sin(dot(id,vec3(12.98,78.23,37.71)))*43758.5);vec3 f=fract(g)-.5;float tw=.6+.4*sin(time*2.+r*90.);c+=vec3(.9,.95,1.1)*step(.9965,r)*smoothstep(.34,.0,length(f))*uStar*tw*smoothstep(.04,.3,v.y)*(1.-dn)*1.7;}
    float dc=smoothstep(.99986,.99994,dot(v,uSun));c+=uSunC*dc*60.*uDisc*(1.-dn*.6);gl_FragColor=vec4(c,1.);}`}); const o2=new THREE.Mesh(new THREE.SphereGeometry(1,48,24),m); o2.frustumCulled=false; o2.renderOrder=-10; o2.u=u; return o2 }
