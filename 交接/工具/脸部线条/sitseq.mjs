import fs from 'node:fs'; import { pathToFileURL } from 'node:url'; const W='G:/Firelily_game/model3d/web/dev', OUT='D:/文件/claude_temp/claude/s/993702849128/scratchpad/facever/sit/';
const {serve}=await import(pathToFileURL(W+'/tools/serve.mjs').href), {browser}=await import(pathToFileURL(W+'/tools/cdp.mjs').href); const s=await serve(0), b=await browser();
await Promise.all([[0,6],[-50,10],[60,15]].map(async([y,q],n)=>{ const p=await b.page(`http://127.0.0.1:${s.address().port}/?shot=1&dpr=2&view=full&gaze=0,0`,260,330);
 await p.ev(`fl.S.life=true;for(let i=0;i<60;i++)fl.tick(1/60);fl.body.play('sit');0`); let f=0,k=0;
 const go=async F=>{ await p.ev(`(()=>{for(let i=${f};i<${F};i++)fl.tick(1/60)})()`); f=F; await p.ev(`fl.setCam(${y},${q},fl.fitDist()*.8);fl.tick(1e-4)`); const d=await p.ev(`fl.renderer.domElement.toDataURL('image/png')`); fs.writeFileSync(`${OUT}q${n}_${k++}.png`,Buffer.from(d.split(',')[1],'base64')); };
 for(const F of [40,58,72,84,100,130]) await go(F); await go(240); await p.ev(`fl.body.play('idle');0`); for(const F of [262,282,300,318,336]) await go(F); if(p.logs.length)console.log(p.logs.join('|').slice(0,300)); }));
process.exit(0);
