import sharp from 'sharp'; import fs from 'fs'
await sharp('art/cache/dag_n.png').removeAlpha().webp({quality:92,smartSubsample:true}).toFile('public/tex/dag_n.webp').catch(()=>{})
for(const n of ['atolye','ocak','tepe_a','tepe_b']){ const f=`art/cache/${n}${n.startsWith('tepe')?'':'_lm'}.png`; if(!fs.existsSync(f))continue; const o=`public/tex/${n}${n.startsWith('tepe')?'':'_lm'}.webp`; await sharp(f).removeAlpha().webp({quality:88,smartSubsample:true}).toFile(o); console.log(o,(fs.statSync(o).size/1e3|0)+' KB') }
