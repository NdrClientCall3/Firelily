// 打成一个能双击打开的 HTML：node tools/pack.mjs [输出文件]。代码、模型都压缩后塞进去，不联网、不用起服务
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { fileURLToPath } from 'node:url';
const W = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), OUT = path.resolve(process.argv[2] || W + '/火莉莉.html');
const gz = b => zlib.gzipSync(b, { level: 9 }).toString('base64'), rd = f => fs.readFileSync(path.join(W, f));
// 代码：按依赖顺序排好，import 的路径换成占位，打开时再接上
const mods = [], id = new Map(), RE = /(\bfrom\s*|\bimport\s*)(['"])([^'"\n]+)\2/g;
const find = (s, dir) => s === 'three' ? 'vendor/three.module.min.js' : s.startsWith('three/addons/') ? 'vendor/jsm/' + s.slice(13) : s.startsWith('.') ? path.posix.join(dir, s) : null;
(function add(f) {
  if (id.has(f)) return id.get(f); let src = rd(f).toString('utf8');
  if (f !== 'vendor/three.module.min.js') src = src.replace(RE, (m, a, q, s) => { const t = find(s, path.posix.dirname(f)); if (!t || !fs.existsSync(path.join(W, t))) return m; return `${a}'@@${add(t)}@@'`; });
  id.set(f, mods.length); mods.push(src); return id.get(f);
})('viewer.js');
// 数据：网页会取的那些文件
const files = {}, J = JSON.parse(rd('models/wear.json')), glb = ['firelily', 'firelily_low', ...Object.keys(J.items).flatMap(n => ['wear/' + n, 'wear/' + n + '_low'])];
for (const n of glb) files['models/' + n + '.glb.gz'] = [0, rd('models/' + n + '.glb.gz').toString('base64')];
for (const n of ['bones.json', 'rig.json', 'correctives.json', 'cloth_bones.json', 'wear.json', 'face_shadow.bin']) files['models/' + n] = [1, gz(rd('models/' + n))];
const boot = `const F=JSON.parse(document.getElementById('fl-files').textContent),B=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)),U=b=>new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip')));
const fail=t=>{document.getElementById('load')?.remove();const e=document.getElementById('err');e.style.display='grid';e.textContent=t};
if(typeof DecompressionStream==='undefined')fail('浏览器太旧了，请换新一点的 Chrome、Edge、Firefox 或 Safari');else try{
await new Promise(r=>{requestAnimationFrame(()=>setTimeout(r,0));setTimeout(r,150)});      // 先让加载画面显示出来，再开始解压
const net=window.fetch.bind(window);window.fetch=async(u,o)=>{const k=typeof u==='string'?u.replace(/^\\.\\//,''):'';if(!k.startsWith('models/'))return net(u,o);const f=F[k];if(!f)return new Response(null,{status:404});return f[0]?new Response(await U(B(f[1])).arrayBuffer()):new Response(B(f[1]))};
const M=JSON.parse(await U(B(document.getElementById('fl-code').textContent)).text()),L=[];for(const s of M)L.push(URL.createObjectURL(new Blob([s.replace(/@@(\\d+)@@/g,(m,i)=>L[i])],{type:'text/javascript'})));
await import(L[L.length-1])}catch(e){console.error(e);fail('打不开：'+e.message)}`;
let html = rd('index.html').toString('utf8'); const cut = (re, to) => { if (!re.test(html)) throw Error('index.html 里没找到 ' + re); html = html.replace(re, () => to); };
cut(/<script type="importmap">[\s\S]*?<\/script>\s*/, '');
cut(/<script type="module" src="\.\/viewer\.js"><\/script>/, `<!-- 含 three.js（MIT 许可）\n${rd('vendor/THREE_LICENSE').toString('utf8').trim().replace(/--/g, '- -')}\n-->\n<script type="application/json" id="fl-files">${JSON.stringify(files)}</script>\n<script type="text/plain" id="fl-code">${gz(Buffer.from(JSON.stringify(mods)))}</script>\n<script type="module">${boot}</script>`);
fs.writeFileSync(OUT, html); console.log(OUT, (html.length / 1048576).toFixed(1) + ' MB', mods.length + ' 段代码', Object.keys(files).length + ' 个数据文件');
