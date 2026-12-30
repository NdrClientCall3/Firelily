// 衣服：每件一个 glb（models/wear/名字.glb），单独载入、单独显示，共用身体的骨架。
// 用法：const wd = createWardrobe({ root, meshes, toon, low }); await wd.set(['basetop', 'baseshorts']);  wd.list 所有衣服，wd.worn 正穿着的
// 一整套：wear.json 里的 sets（水手服、短袖短裤）；同一个位置只能穿一件，穿上装会换掉原来的上装。裙子和打底裤是同一件，没有单独脱的办法。鞋袜有 lift（鞋底厚度，米），穿着时 wd.lift 不为 0，外面把整个人抬高。
// 规则：被衣服罩住的身体面不画（导出时每件衣服带一份“身体每点罩住多深”）；上下没都穿上时整个身体都不显示，只留头。
import * as THREE from 'three';
import { loadFirelily } from './load.js';
import { widenSit } from './sit.js';

const HIDE = 42 / 50 * 255;                                               // 罩进去 42 毫米以上的面不画；更浅的留着、往后让，宽袖口宽裤口往里看不会空
export function createWardrobe({ root, meshes, toon, low = false, base = './models/' }) {
  let J = { default: [], items: {} }, worn = []; const got = {}, bodies = []; let skel = null; const names = [];
  root.traverse(o => { if (o.isSkinnedMesh && !o.userData.layer) { skel ??= o.skeleton; if (o.userData.body) bodies.push(o); } }); skel.bones.forEach((b, i) => names[i] = b.name);
  const layers = m => [m, ...m.parent.children.filter(x => x.userData.layer && x.geometry.attributes?.position === m.geometry.attributes.position)];
  async function load(n) {
    if (got[n]) return got[n]; if (!J.items[n]) throw Error('没有这件衣服 ' + n);
    return got[n] = loadFirelily(base + 'wear/' + n + (low ? '_low' : '') + '.glb').then(g => {
      const L = []; g.scene.traverse(o => { if (o.isSkinnedMesh) L.push(o); });
      for (const m of L) {                                                 // 换到身体的骨架上；骨头按名字对，次序不同就改编号
        const from = m.skeleton.bones.map(b => b.name); if (from.some((x, i) => x !== names[i])) { const a = m.geometry.attributes.skinIndex; for (let i = 0; i < a.count; i++) for (let c = 0; c < 4; c++) a.setComponent(i, c, Math.max(0, names.indexOf(from[a.getComponent(i, c)]))); }
        root.add(m); m.position.set(0, 0, 0); m.bind(skel, m.bindMatrix); if (m.morphTargetInfluences) { for (const k in m.morphTargetDictionary) { const src = meshes.find(x => x.morphTargetDictionary[k] !== undefined); m.morphTargetInfluences[m.morphTargetDictionary[k]] = src ? src.morphTargetInfluences[src.morphTargetDictionary[k]] : 0; } meshes.push(m); }
      }
      const at = n => new THREE.Vector3().setFromMatrixPosition(skel.boneInverses[names.indexOf(n)].clone().invert()), hip = at('thighL'), len = hip.distanceTo(at('shinL'));
      for (const m of L) if (/skirt|clothline/.test(m.name)) widenSit(m, hip, len);
      toon.apply(L); return { name: n, slot: g.scene.userData.wear.slot, lift: g.scene.userData.wear.lift || 0, cover: g.cover, meshes: L, all: L.flatMap(layers) };
    });
  }
  function refresh(items) {
    const slots = new Set(items.map(x => x.slot)), show = slots.has('top') && slots.has('bottom') || slots.has('full');
    for (const m of bodies) {
      const k = m.name.replace(/^m_/, ''), cv = m.geometry.attributes._cv, a = cv.array; a.fill(0); for (const x of items) { const c = x.cover[k]; if (c) { if (c.length !== a.length) { console.warn('衣服和身体不是同一次导出的', x.name, k); continue; } for (let i = 0; i < a.length; i++) if (c[i] > a[i]) a[i] = c[i]; } } cv.needsUpdate = true;
      const L = layers(m); for (const o of L) o.visible = show; for (const g of new Set(L.map(o => o.geometry))) { const f = g.userData.full ??= g.index.array, o = []; for (let i = 0; i < f.length; i += 3) if (a[f[i]] < HIDE || a[f[i + 1]] < HIDE || a[f[i + 2]] < HIDE) o.push(f[i], f[i + 1], f[i + 2]); g.setIndex(o.length ? new g.index.constructor(new f.constructor(o), 1) : []); g.setDrawRange(0, o.length); }
    }
    api.bodyShown = show; api.lift = Math.max(0, ...items.map(x => x.lift));
  }
  const api = {
    get list() { return Object.entries(J.items).map(([name, x]) => ({ name, ...x })); }, get worn() { return [...worn]; }, get sets() { return J.sets || []; }, bodies, bodyShown: false, lift: 0,
    async init() { J = await fetch(base + 'wear.json').then(r => r.json()); refresh([]); return api; },
    async set(L = J.default) {                                             // 一次换整套；都载入好了才切换，中间不会露出来
      const items = await Promise.all(L.map(load)); for (const n in got) { const x = await got[n]; for (const o of x.all) o.visible = L.includes(n); } worn = [...L]; refresh(items); return items;
    },
    wear: (n, on = true) => api.set(on ? [...worn.filter(x => x !== n && (J.items[x].slot === 'extra' || J.items[x].slot !== J.items[n]?.slot)), n] : worn.filter(x => x !== n)),
    async clothes(slot) { const o = []; for (const n of worn) { const x = await got[n]; if (!slot || x.slot === slot) o.push(...x.meshes); } return o; },
  };
  return api;
}
