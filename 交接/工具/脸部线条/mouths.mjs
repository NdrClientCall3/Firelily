import fs from 'node:fs'; import { pathToFileURL } from 'node:url'; const {W,N}=process.env, S='D:/文件/claude_temp/claude/s/993702849128/scratchpad/facever/';
const {serve}=await import(pathToFileURL(W+'/tools/serve.mjs').href), {browser}=await import(pathToFileURL(W+'/tools/cdp.mjs').href);
const s=await serve(0), b=await browser(); const p0=await b.page(`http://127.0.0.1:${s.address().port}/?shot=1&view=face&rest=1&gaze=0,0`,150,150);
const names=JSON.parse(await p0.ev(`(()=>{const s=new Set();fl.scene.traverse(m=>{if(m.isMesh)for(const k in m.morphTargetDictionary||{})if(k.startsWith('m_'))s.add(k)});return JSON.stringify([...s])})()`)); console.log(N,names.join(' '));
const out=[]; const p=await b.page(`http://127.0.0.1:${s.address().port}/?shot=1&dpr=2&view=face&rest=1&gaze=0,0`,150,110);
await p.ev(`window.cv=document.createElement('canvas');cv.width=300*${names.length};cv.height=220*3;window.cx=cv.getContext('2d');0`);
for(let i=0;i<names.length;i++) for(let j=0;j<3;j++){ const [y,q]=[[0,3],[0,22],[-45,20]][j];
 await p.ev(`(()=>{fl.S.expr='${names[i]}';const T=fl.THREE,c=fl.camera,R=Math.PI/180,D=1.35;fl.setCam(${y},${q},D);const t=new T.Vector3(0,1.336,.14),a=${-y}*R,e=${q}*R;c.position.set(Math.sin(a)*Math.cos(e),Math.sin(e),Math.cos(a)*Math.cos(e)).multiplyScalar(D).add(t);c.lookAt(t);const f0=c.fov;c.zoom=2*Math.tan(f0*R/2)*D/.035;c.updateProjectionMatrix();c.updateMatrixWorld();fl.tick(0);fl.tick(0);cx.drawImage(fl.renderer.domElement,${i*300},${j*220});c.zoom=1;c.updateProjectionMatrix()})()`); }
const d=await p.ev(`cv.toDataURL('image/png')`); fs.writeFileSync(S+'mouth_'+N+'.png',Buffer.from(d.split(',')[1],'base64')); if(p.logs.length)console.log(p.logs.join('|').slice(0,300)); process.exit(0);
