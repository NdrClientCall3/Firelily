// 环境变量：N 名字 W 目录 JOBS=[[yaw,pitch,x,y,z,画面高(米)],…] Q 附加参数 PRE 预备脚本
import fs from 'node:fs'; import { pathToFileURL } from 'node:url';
const {N,JOBS,Q='',PRE='0',W='G:/Firelily_game/model3d/web/dev'}=process.env, S='D:/文件/claude_temp/claude/s/993702849128/scratchpad/facever/';
const {serve}=await import(pathToFileURL(W+'/tools/serve.mjs').href), {browser}=await import(pathToFileURL(W+'/tools/cdp.mjs').href);
const s=await serve(0), b=await browser(), p=await b.page(`http://127.0.0.1:${s.address().port}/?shot=1&dpr=2&view=face&rest=1&gaze=0,0${Q}`,300,300); await p.ev(PRE+';0'); let i=0;
for(const [y,q,x,Y,z,h] of JSON.parse(JOBS)){ await p.ev(`(()=>{const T=fl.THREE,c=fl.camera,R=Math.PI/180,D=1.35;fl.setCam(${y},${q},D);const t=new T.Vector3(${x},${Y},${z}),a=${-y}*R,e=${q}*R;c.position.set(Math.sin(a)*Math.cos(e),Math.sin(e),Math.cos(a)*Math.cos(e)).multiplyScalar(D).add(t);c.lookAt(t);const f0=c.fov;c.zoom=2*Math.tan(f0*R/2)*D/${h};c.updateProjectionMatrix();c.updateMatrixWorld();fl.tick(0);c.zoom=1;c.updateProjectionMatrix()})()`);
 const d=await p.ev(`fl.renderer.domElement.toDataURL('image/png')`); fs.writeFileSync(`${S}m_${N}_${String(i++).padStart(2,'0')}.png`,Buffer.from(d.split(',')[1],'base64')); }
if(p.logs.length)console.log(N,p.logs.join('|').slice(0,800)); process.exit(0);
