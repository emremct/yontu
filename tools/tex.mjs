// png -> webp for the web: node tools/tex.mjs
import sharp from 'sharp'; import fs from 'fs'; const C='art/cache/',O='public/tex/'
const L=[['head_c',2048,88],['head_n',2048,90],['marble_c',1024,80],['marble_n',1024,86],['chisel_n',1024,84],['noise',512,82],['knit',512,82]]
await Promise.all(L.map(async([n,s,q])=>{if(!fs.existsSync(C+n+'.png'))return; await sharp(C+n+'.png').removeAlpha().resize(s).webp({quality:q,smartSubsample:true}).toFile(O+n+'.webp'); console.log(n,(fs.statSync(O+n+'.webp').size/1e3|0)+' KB')}))
