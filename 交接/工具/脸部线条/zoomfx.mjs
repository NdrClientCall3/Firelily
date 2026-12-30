// node seq.mjs 名字 网页目录 俯仰 [附加参数] [符号]
import fs from 'node:fs'; import { pathToFileURL } from 'node:url';
const [,,n,W,pt,q='',sg='-1',mul='.62']=process.argv, S='D:/文件/claude_temp/claude/s/993702849128/scratchpad/facever/';
const {serve}=await import(pathToFileURL(W+'/tools/serve.mjs').href), {browser}=await import(pathToFileURL(W+'/tools/cdp.mjs').href);
const s=await serve(0), b=await browser(), p=await b.page(`http://127.0.0.1:${s.address().port}/?shot=1&dpr=2&view=face&rest=1&gaze=0,0${q}`,360,360); let i=0;
for(const y of (process.env.Y?JSON.parse(process.env.Y):[20,32,40,46,50,54,58,62,68,80])){ if(i==0)await p.ev(`window.FX=${process.env.FX||0};0`);await p.ev(`(()=>{const T=fl.THREE;fl.setCam(${sg*y},${pt},fl.fitDist()*.36);const o=fl.ctl.target.clone(),t=new T.Vector3(0,1.372,.06);fl.camera.position.add(t).sub(o);fl.camera.lookAt(t);fl.camera.updateMatrixWorld()})();fl.tick(0);fl.tick(0)`); const d=await p.ev(`fl.renderer.domElement.toDataURL('image/png')`); fs.writeFileSync(`${S}${n}_${i++}.png`,Buffer.from(d.split(',')[1],'base64')); }
if(p.logs.length)console.log(n,p.logs.join('|').slice(0,600)); process.exit(0);
