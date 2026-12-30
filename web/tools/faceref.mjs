// 和原图同角度并排：node tools/faceref.mjs 输出.png。相机同 shoot.mjs 的 CAMS；04 的角度是目测
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { serve } from './serve.mjs'; import { browser } from './cdp.mjs';
const W = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), REF = ['../../assets/ref', '../../../assets/ref'].map(p => path.resolve(W, p)).find(p => fs.existsSync(p)), S0 = .29 / 428, ZC = 1.295, H = 620;
const L = [
  { img: '01_peek.png', yaw: -.862, pitch: 1.287, roll: .1346, scale: .32242, u0: 128.499, v0: 213.021, box: [60, 90, 134, 130], light: 25, m: { e_peek: 1, m_soft: 0 } },
  { img: '02_box_letter.png', yaw: -14.039, pitch: -3.514, roll: -3.608, scale: .4835, u0: 378.229, v0: 260.834, box: [275, 90, 190, 185], light: 25, m: {} },
  { img: '04_git_box.png', yaw: 34, pitch: 9, roll: -3, scale: .20, u0: 87, v0: 112, box: [36, 38, 100, 78], light: -40, expr: 'helpless', g: [.35, -.35] },
  { img: '05_hoodie_avatar.png', yaw: -27.557, pitch: -.813, roll: 17.576, scale: .92004, u0: 302.457, v0: 497.017, box: [170, 230, 360, 330], light: -20, m: {}, g: [.42, .12] },
];
const s = await serve(0), b = await browser(), bd = await b.page(null, 300, 300); await bd.ev(`window.cv=document.createElement('canvas');cv.width=${L.reduce((a, c) => a + Math.round(H * c.box[2] / c.box[3]), 0)};cv.height=${H * 2};window.cx=cv.getContext('2d');cx.imageSmoothingQuality='high';cx.fillStyle='#fff';cx.fillRect(0,0,9999,9999);0`);
let x = 0; for (const c of L) {
  const w = Math.round(H * c.box[2] / c.box[3]), p = await b.page(`http://127.0.0.1:${s.address().port}/?shot=1&dpr=2&view=face&rest=1`, w, H);
  const d = await p.ev(`(()=>{const T=fl.THREE,c=${JSON.stringify(c)},R=Math.PI/180,t=c.yaw*R,p=c.pitch*R,q=c.roll*R,w=c.box[2],h=c.box[3],px=${S0}/c.scale,W=(x,y,z)=>new T.Vector3(x,z,-y);let r=W(Math.cos(t),-Math.sin(t),0),bk=W(-Math.sin(t)*Math.cos(p),-Math.cos(t)*Math.cos(p),Math.sin(p)),u=bk.clone().cross(r);const r2=r.clone().multiplyScalar(Math.cos(q)).addScaledVector(u,Math.sin(q)),u2=u.clone().multiplyScalar(Math.cos(q)).addScaledVector(r,-Math.sin(q));
  const X=(c.box[0]+w/2-c.u0)*px,Y=-(c.box[1]+h/2-c.v0)*px,tg=new T.Vector3(0,${ZC},0).addScaledVector(r2,X).addScaledVector(u2,Y),cam=fl.camera;cam.fov=1.5;const D=h*px/2/Math.tan(.75*R);cam.near=D-1;cam.far=D+1;cam.position.copy(tg).addScaledVector(bk,D);cam.up.copy(u2);cam.lookAt(tg);cam.updateProjectionMatrix();fl.S.light=c.light;fl.S.expr=c.expr||'';fl.tick(0);if(c.m){fl.face.mix(c.m)}if(c.g)fl.face.look(...c.g);fl.face.update(0,true);cam.up.copy(u2);cam.position.copy(tg).addScaledVector(bk,D);cam.lookAt(tg);fl.toon.render(fl.scene,cam);return fl.renderer.domElement.toDataURL('image/png')})()`);
  const ref = 'data:image/png;base64,' + fs.readFileSync(REF + '/' + c.img).toString('base64');
  await bd.ev(`(async()=>{const i=new Image();i.src=${JSON.stringify(ref)};await i.decode();cx.drawImage(i,${c.box.join(',')},${x},0,${w},${H});const j=new Image();j.src=${JSON.stringify(d)};await j.decode();cx.drawImage(j,${x},${H},${w},${H})})()`); if (p.logs.length) console.log(p.logs.join('\n').slice(0, 500)); x += w;
}
fs.writeFileSync(process.argv[2], Buffer.from((await bd.ev(`cv.toDataURL('image/png')`)).split(',')[1], 'base64')); await b.close(); s.close(); process.exit(0);
