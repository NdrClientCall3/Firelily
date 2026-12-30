import fs from 'node:fs'; import { browser } from 'file:///G:/Firelily_game/model3d/web/tools/cdp.mjs';
const S='D:/文件/claude_temp/claude/s/993702849128/scratchpad/pack/', b=await browser();
const U='file:///D:/%E6%96%87%E4%BB%B6/claude_temp/claude/s/993702849128/scratchpad/pack/test.html';
await Promise.all([['a',U,1200,800],['b',U+'?low=1&view=face',420,800]].map(async([n,u,w,h])=>{ const p=await b.page(u,w,h); await new Promise(r=>setTimeout(r,2500));
 console.log(n, await p.ev(`JSON.stringify({url:location.protocol,ready:fl.ready,wear:fl.wardrobe.worn,err:document.getElementById('err').style.display,fps:fl.stat})`));
 await p.ev(`(async()=>{const s=document.getElementById('wear');s.value=s.options[1].value;s.onchange({target:s});await new Promise(r=>setTimeout(r,1500));document.getElementById('act').value='sit';document.getElementById('act').onchange({target:document.getElementById('act')});if('${n}'==='a'){s.value=s.options[0].value;s.onchange({target:s});}await new Promise(r=>setTimeout(r,4000))})()`);
 console.log(n,'换装后',await p.ev(`JSON.stringify(fl.wardrobe.worn)`)); const r=await p.send('Page.captureScreenshot',{format:'png'}); fs.writeFileSync(S+n+'.png',Buffer.from(r.data,'base64')); console.log(n,'日志',p.logs.join('|').slice(0,400)||'无'); }));
await b.close(); process.exit(0);
