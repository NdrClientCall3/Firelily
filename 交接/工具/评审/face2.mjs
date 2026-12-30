import fs from 'node:fs'; const W=process.argv[2],O=process.argv[3],T=process.argv[4]; const {serve}=await import('file:///'+W+'/tools/serve.mjs'),{browser}=await import('file:///'+W+'/tools/cdp.mjs');
const s=await serve(0),b=await browser(),p=await b.page(`http://127.0.0.1:${s.address().port}/?shot=1&dpr=2&view=face&rest=1`,520,460);
for(const [y,q] of [[-35,6],[0,0]]){await p.ev(`fl.setCam(${y},${q},fl.fitDist()*.9);fl.tick(0)`);const d=await p.ev(`fl.renderer.domElement.toDataURL('image/png')`);fs.writeFileSync(`${O}/${T}_${y}.png`,Buffer.from(d.split(',')[1],'base64'))} process.exit(0)
