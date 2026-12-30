import fs from 'node:fs'; import { browser } from 'file:///G:/Firelily_game/model3d/web/tools/cdp.mjs';
const S='D:/文件/claude_temp/claude/s/993702849128/scratchpad/pack/', b=await browser(), p=await b.page(null,900,640), go=p.go('file:///G:/Firelily_game/model3d/%E7%81%AB%E8%8E%89%E8%8E%89.html'); const shot=async n=>{const r=await p.send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(S+n+'.png',Buffer.from(r.data,'base64'))};
await new Promise(r=>setTimeout(r,1100)); await shot('l1'); await go; await new Promise(r=>setTimeout(r,1500)); await shot('l2');
console.log(await p.ev(`JSON.stringify({load:!!document.getElementById('load'),err:document.getElementById('err').style.display,wear:fl.wardrobe.worn})`),p.logs.join('|').slice(0,300)||'无报错'); await b.close(); process.exit(0);
