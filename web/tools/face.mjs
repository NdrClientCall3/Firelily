// 近看脸出图：node tools/face.mjs 输出.png 列数 格宽 格高 画面宽米 '[{"y":-31,"p":0,"e":"e_smile","m":{"g_left":1},"js":"…","t":"标签","c":[x,高,z],"w":.2}]'（或 @文件.json）
// y p 镜头角度，e 表情，m 直接给形变值，js 额外脚本，c 对准的点。环境变量 BALD=1 不显示头发，Q=额外网址参数，SS=超采样倍数
import fs from 'node:fs'; import { serve } from './serve.mjs'; import { browser } from './cdp.mjs';
const [out, C, W, H, wide, js] = process.argv.slice(2), L = JSON.parse(js[0] === '@' ? fs.readFileSync(js.slice(1), 'utf8') : js), w = +W, h = +H, c = +C, SS = +(process.env.SS || 2), R = Math.ceil(L.length / c);
const s = await serve(0), b = await browser(), p = await b.page(`http://127.0.0.1:${s.address().port}/?shot=1&dpr=${SS}&view=face&rest=1&${process.env.Q || ''}`, w, h);
await p.ev(`window.cv=document.createElement('canvas');cv.width=${w * c};cv.height=${h * R};window.cx=cv.getContext('2d');cx.imageSmoothingQuality='high';${process.env.BALD ? "fl.scene.traverse(o=>{if(o.isMesh&&/hair|band/.test(o.name)||o.material?.uniforms?._x){o.visible=false}});" : ''}
window.shot1=(q,i)=>{const T=fl.THREE,cam=fl.camera;fl.S.expr=q.e||'';if(fl.S.look2)fl.S.look2=null;fl.tick(0);if(q.m)for(const k in q.m)fl.setMorph(k,q.m[k]);if(q.js)(0,eval)(q.js);
const Y=-(q.y||0)*Math.PI/180,P=(q.p||0)*Math.PI/180,t=new T.Vector3(...(q.c||[0,1.405,.06])),D=1.5,wd=q.w||${wide};cam.position.set(Math.sin(Y)*Math.cos(P),Math.sin(P),Math.cos(Y)*Math.cos(P)).multiplyScalar(D).add(t);cam.fov=2*Math.atan(wd*${h / w}/2/D)*180/Math.PI;cam.updateProjectionMatrix();cam.lookAt(t);
${process.env.BALD ? "fl.scene.traverse(o=>{if(o.isMesh&&(o.renderOrder>=10&&o.renderOrder<=13||o.material.name==='hair'||(o.material.defines&&o.material.defines.K_HAIR)))o.visible=false});" : ''}
fl.toon.render(fl.scene,cam);const X=i%${c}*${w},Z=(i/${c}|0)*${h};cx.drawImage(fl.renderer.domElement,X,Z,${w},${h});cx.font='18px Microsoft YaHei';cx.fillStyle='#333';cx.fillText(q.t??((q.e||'')+' '+(q.y||0)+'/'+(q.p||0)),X+6,Z+20)};0`);
for (let i = 0; i < L.length; i++) await p.ev(`shot1(${JSON.stringify(L[i])},${i});0`);
fs.writeFileSync(out, Buffer.from((await p.ev(`cv.toDataURL('image/png')`)).split(',')[1], 'base64')); if (p.logs.length) console.log(p.logs.join('\n').slice(0, 3000)); await b.close(); s.close(); process.exit(0);
