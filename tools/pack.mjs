// compress a raw glb: node tools/pack.mjs in.glb out.glb
import {NodeIO} from '@gltf-transform/core'; import {ALL_EXTENSIONS} from '@gltf-transform/extensions'; import {weld,dedup,prune,reorder,quantize,meshopt} from '@gltf-transform/functions'; import {MeshoptEncoder} from 'meshoptimizer'; import fs from 'fs'
await MeshoptEncoder.ready; const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder})
const [i,o]=process.argv.slice(2); const d=await io.read(i); await d.transform(dedup(),prune({keepAttributes:true}),weld(),meshopt({encoder:MeshoptEncoder,level:'medium',quantizePosition:14,quantizeNormal:10,quantizeTexcoord:14,quantizeColor:8,quantizeWeight:8})); await io.write(o,d)
let t=0; for(const m of d.getRoot().listMeshes()) for(const p of m.listPrimitives()) t+=p.getIndices().getCount()/3; console.log(o,(fs.statSync(o).size/1e6).toFixed(2)+' MB',t+' tris')
