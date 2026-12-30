import fs from 'node:fs'; import { pathToFileURL } from 'node:url';
const S='D:/文件/claude_temp/claude/s/993702849128/scratchpad/facever/', M='G:/Firelily_game/model3d/';
await Promise.all([['old',M+'定稿备份/web_旧身体版'],['new',M+'web']].map(async([n,W])=>{
  const {serve}=await import(pathToFileURL(W+'/tools/serve.mjs').href), {browser}=await import(pathToFileURL(W+'/tools/cdp.mjs').href);
  const s=await serve(0), b=await browser(), p=await b.page(`http://127.0.0.1:${s.address().port}/?shot=1&dpr=2&view=face&rest=1&gaze=0,0`,600,600);
  let i=0; for(const [y,q] of [[0,0],[-30,3],[-85,3],[0,22]]){ await p.ev(`fl.setCam(${y},${q},fl.fitDist()*.9);fl.tick(0);fl.tick(0)`); const d=await p.ev(`fl.renderer.domElement.toDataURL('image/png')`); fs.writeFileSync(S+n+(i++)+'.png',Buffer.from(d.split(',')[1],'base64')); } console.log(n,p.logs.join('|').slice(0,200)); }));
process.exit(0);
