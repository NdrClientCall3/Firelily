// 随手看图：node tools/peek.mjs 输出.png 宽 高 列数 '[["查询参数","要执行的脚本"],…]'
import fs from 'node:fs'; import { serve } from './serve.mjs'; import { browser } from './cdp.mjs';
const [out, W, H, C, js] = process.argv.slice(2), L = (0, eval)(js), w = +W, h = +H, c = +C, s = await serve(0), b = await browser(), U = `http://127.0.0.1:${s.address().port}/?shot=1&`; let p, q0 = null; const cells = [];
for (const [q, x] of L) { if (q !== q0) { p = await b.page(U + q, w, h); q0 = q; } const r = await p.ev(`(()=>{${x || ''};return fl.renderer.domElement.toDataURL('image/png')})()`); cells.push(r); }
const bd = await b.page(null, 300, 300), k = +(process.env.K || 1); await bd.ev(`window.cv=document.createElement('canvas');cv.width=${w * k * c};cv.height=${h * k * Math.ceil(L.length / c)};window.cx=cv.getContext('2d');cx.imageSmoothingQuality='high';0`);
for (let i = 0; i < cells.length; i++) await bd.ev(`(async()=>{const m=new Image();m.src=${JSON.stringify(cells[i])};await m.decode();cx.drawImage(m,${(i % c) * w * k},${(i / c | 0) * h * k},${w * k},${h * k})})()`);
fs.writeFileSync(out, Buffer.from((await bd.ev(`cv.toDataURL('image/png')`)).split(',')[1], 'base64')); if (p.logs.length) console.log(p.logs.join('\n').slice(0, 3000)); await b.close(); s.close(); process.exit(0);
