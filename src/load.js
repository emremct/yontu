import * as THREE from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
const B=import.meta.env.BASE_URL, gl=new GLTFLoader(); gl.setMeshoptDecoder(MeshoptDecoder)
export const prog={n:0,of:1,cb:()=>{}}; const track=p=>{prog.of++;return p.then(x=>{prog.n++;prog.cb(prog.n/prog.of);return x})}
export const glb=n=>track(gl.loadAsync(`${B}models/${n}.glb`))
export const json=n=>track(fetch(B+n).then(r=>r.json()))
export const tex=(n,o={})=>track(new THREE.TextureLoader().loadAsync(`${B}tex/${n}.webp`)).then(t=>{ t.colorSpace=o.srgb?THREE.SRGBColorSpace:THREE.NoColorSpace; if(o.rep!==false) t.wrapS=t.wrapT=THREE.RepeatWrapping; t.flipY=!!o.flip; t.anisotropy=o.an||4; if(o.nomip){t.generateMipmaps=false;t.minFilter=THREE.LinearFilter} return t })
// undo quantisation: positions become plain metres in the mesh's own space
export function flat(m){ m.updateMatrixWorld(true); const g=m.geometry, f=(n,s)=>{const a=g.attributes[n]; if(!a) return; const o=new Float32Array(a.count*a.itemSize); for(let i=0;i<a.count;i++) for(let k=0;k<a.itemSize;k++) o[i*a.itemSize+k]=a.getComponent(i,k); g.setAttribute(n,new THREE.BufferAttribute(o,a.itemSize))}; f('position');f('normal'); g.applyMatrix4(m.matrixWorld); m.position.set(0,0,0);m.quaternion.identity();m.scale.set(1,1,1);m.removeFromParent();m.updateMatrixWorld(true); g.computeBoundingSphere(); return m }
