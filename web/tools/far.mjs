// tele.mjs 输出 "[角度…]" 格宽 列 h 查询 预备脚本 俯仰 横移    远机位长焦，和全身图同一个透视，画面对着鼻梁和远侧眼
import fs from 'node:fs';
import { serve } from './serve.mjs';
import { browser } from './cdp.mjs';
const [out, ang, W, C, h, q = '', pre = '0', pit = '0', shift = '.03'] = process.argv.slice(2);
const A = eval(ang), w = +W, c = +C, s = await serve(0), b = await browser(), cells = [];
const p = await b.page('http://127.0.0.1:' + s.address().port + '/?shot=1&dpr=2&rest=1&look=0&' + q, w, w);
await p.ev(pre);
for (const y of A) cells.push(await p.ev(`(() => {
  const T = fl.THREE; fl.camera.zoom = 1; fl.setCam(${y}, ${pit}, 5.4);
  const t = new T.Vector3(0, .09, .075).applyMatrix4(fl.bones.head.matrixWorld), o = fl.ctl.target.clone();
  const r = new T.Vector3(1, 0, 0).applyQuaternion(fl.camera.quaternion); t.addScaledVector(r, ${Math.sign(y) * +shift});
  fl.camera.position.add(t).sub(o); fl.camera.lookAt(t); fl.camera.zoom = 1.71 / ${h}; fl.camera.updateProjectionMatrix();
  fl.tick(0); fl.camera.lookAt(t); fl.toon.render(fl.scene, fl.camera);
  return fl.renderer.domElement.toDataURL('image/png');
})()`));
const bd = await b.page(null, 300, 300), R = Math.ceil(A.length / c);
await bd.ev(`window.cv = document.createElement('canvas'); cv.width = ${w * c}; cv.height = ${w * R}; window.cx = cv.getContext('2d'); cx.imageSmoothingQuality = 'high'; 0`);
for (let i = 0; i < cells.length; i++) await bd.ev(`(async () => {
  const m = new Image(); m.src = ${JSON.stringify(cells[i])}; await m.decode();
  const x = ${(i % c) * w}, y = ${Math.floor(i / c) * w}; cx.drawImage(m, x, y, ${w}, ${w});
  cx.fillStyle = '#555'; cx.font = '${Math.round(w / 22)}px sans-serif'; cx.fillText('${A[i]}', x + 8, y + ${Math.round(w / 18)});
})()`);
fs.writeFileSync(out, Buffer.from((await bd.ev(`cv.toDataURL('image/png')`)).split(',')[1], 'base64'));
if (p.logs.length) console.log(p.logs.join('\n').slice(0, 2500));
await b.close(); s.close(); process.exit(0);
