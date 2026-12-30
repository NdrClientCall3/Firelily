// 载入 firelily.glb 和 wear/ 里的衣服：优先取压缩包（.gz，浏览器自带解压），再把 16 位整数的位置、形变展开成米，配好描边等属性。
import * as THREE from 'three';
import { GLTFLoader } from './vendor/jsm/loaders/GLTFLoader.js';

async function fetchGlb(url) {
  if (typeof DecompressionStream !== 'undefined') try {
    const r = await fetch(url + '.gz'); if (r.ok) { const b = new Uint8Array(await r.arrayBuffer()); if (b[0] === 0x67) return b.buffer; return await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); }      // 有的服务器已经替我们解开了
  } catch (e) { console.warn('压缩包没解开，改用原文件', e); }
  const r = await fetch(url); if (!r.ok) throw Error('模型文件取不到 ' + r.status); return r.arrayBuffer();
}
export async function loadFirelily(url) {                                 // 衣服：返回的 g.cover = {身体材质名: Uint8Array}
  const g = await new GLTFLoader().parseAsync(await fetchGlb(url), ''), root = g.scene, [qx, qy, qz, S] = root.userData.q, O = [qx, qy, qz], done = new Set(), skels = new Set();
  const list = []; root.traverse(o => { if (o.isMesh) list.push(o); });
  for (const m of list) {
    if (m.skeleton && !skels.has(m.skeleton)) { skels.add(m.skeleton); const D = new THREE.Matrix4().makeScale(1 / S, 1 / S, 1 / S).multiply(new THREE.Matrix4().makeTranslation(-qx, -qy, -qz)); for (const b of m.skeleton.boneInverses) b.multiply(D); }
    const G = m.geometry; if (done.has(G)) continue; done.add(G); const A = G.attributes, n = A.position.count, full = (a, k, off) => { const o = new Float32Array(a.count * 3); for (let i = 0; i < a.count; i++) for (let c = 0; c < 3; c++) o[i * 3 + c] = a.getComponent(i, c) * k + (off ? off[c] : 0); return new THREE.BufferAttribute(o, 3); };
    G.setAttribute('position', full(A.position, S, O));
    if (G.morphAttributes.position) G.morphAttributes.position = G.morphAttributes.position.map(a => full(a, S));
    if (A._mx) {
      const x = A._mx, sb = new Uint8Array(n), bk = new Uint8Array(n), bl = new Uint8Array(n), on = new Float32Array(n * 3); let any = false;
      for (let i = 0; i < n; i++) { sb[i] = x.getX(i); bk[i] = x.getY(i); bl[i] = x.getW(i); any ||= bl[i] > 0; const w = x.getZ(i) / 127; on[i * 3] = A.normal.getX(i) * w; on[i * 3 + 1] = A.normal.getY(i) * w; on[i * 3 + 2] = A.normal.getZ(i) * w; }
      G.setAttribute('_sb', new THREE.BufferAttribute(sb, 1, true)); G.setAttribute('_bk', new THREE.BufferAttribute(bk, 1, true)); G.setAttribute('_on', new THREE.BufferAttribute(on, 3)); if (any) G.setAttribute('_bl', new THREE.BufferAttribute(bl, 1, true));                      // 红晕，没画过的不带
      if (m.userData.body) G.setAttribute('_cv', new THREE.BufferAttribute(new Uint8Array(n), 1, true));      // _cv：被衣服罩住多深，由 wear.js 填 G.deleteAttribute('_mx');
    }
    if (A._hc) { const h = A._hc, o = new Float32Array(n * 2); for (let i = 0; i < n; i++) { o[i * 2] = h.getX(i) * .25; o[i * 2 + 1] = Math.round(h.getY(i) * 128); } G.setAttribute('_hc', new THREE.BufferAttribute(o, 2)); }
    G.computeBoundingSphere();
  }
  const w = root.userData.wear; if (w) { g.cover = {}; for (const k in w.cover) g.cover[k] = new Uint8Array(await g.parser.getDependency('bufferView', w.cover[k])); }
  root.updateMatrixWorld(true); return g;
}
