// 用真的 hair.js（clothes/web/hair.js）跑衣服骨链：node sim.mjs [输出.json]。姿势取身体的 待机姿势.json
import fs from 'node:fs'; import { registerHooks } from 'node:module';
const M = 'G:/Firelily_game/model3d', V = 'file:///' + M + '/web/vendor/three.module.min.js';
registerHooks({ resolve: (s, c, n) => s === 'three' ? { url: V, shortCircuit: true } : n(s, c) });
const THREE = await import(V); let src = fs.readFileSync(M + '/clothes/web/hair.js', 'utf8'); fs.writeFileSync(M + '/clothes/tmp/_hair.mjs', src);
const { createHair } = await import('file:///' + M + '/clothes/tmp/_hair.mjs');
const RIG = JSON.parse(fs.readFileSync(M + '/body3/bind/rig.json')), J = JSON.parse(fs.readFileSync(M + '/clothes/cloth_bones.json')), PO = JSON.parse(fs.readFileSync(M + '/body3/bind/待机姿势.json'));
function skeleton() {
  const root = new THREE.Object3D(), B = {}, H = {}; const add = (n, p, h) => { const b = new THREE.Bone(); b.name = n; B[n] = b; H[n] = new THREE.Vector3(...h); (p ? B[p] : root).add(b); b.position.copy(H[n]); if (p) b.position.sub(H[p]); };
  for (const [n, x] of Object.entries(RIG)) add(n, x.parent, x.head); for (const c of Object.values(J.chains)) for (const x of c.nodes) add(x.name, x.parent, x.web.head); root.updateMatrixWorld(true); return { root, B, H };
}
const mir = P => { const o = { move: [-P.move[0], P.move[1], P.move[2]], bones: {} }; for (const [k, q] of Object.entries(P.bones)) { const n = /L$/.test(k) ? k.slice(0, -1) + 'R' : /R$/.test(k) ? k.slice(0, -1) + 'L' : k; o.bones[n] = [q[0], -q[1], -q[2], q[3]]; } return o; };
const ID = { move: [0, 0, 0], bones: {} }, st = PO['待机1 安静站着'], a = PO['迈步'], b = PO['过步'];
const Q = (x, y, z) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x * Math.PI / 180, y * Math.PI / 180, z * Math.PI / 180)).toArray();
const arm = (o) => ({ move: [0, 0, 0], bones: { ...st.bones, ...o } });
// 每段：[秒数, 目标姿势, 选项]
const T = {
  静止: [[2, ID]], 坐: [[.5, st], [.9, PO['坐'], { seat: 1 }], [2.5, PO['坐'], { seat: 1 }]], 蹲: [[.5, st], [.8, PO['蹲']], [2, PO['蹲']]], 弯腰: [[.5, st], [.7, PO['弯腰']], [2, PO['弯腰']]],
  走: [[.3, st], ...Array.from({ length: 6 }, () => [[.26, a, { walk: 1 }], [.26, b, { walk: 1 }], [.26, mir(a), { walk: 1 }], [.26, mir(b), { walk: 1 }]]).flat()],
  站起: [[.8, PO['坐'], { seat: 1 }], [1.2, PO['坐'], { seat: 1 }], [.7, st], [2.5, st]], 转身: [[.4, st], [.5, st, { yaw: 180 }], [2, st, { yaw: 180 }]], 风: [[3.5, st, { wind: 1 }]], 大风: [[3.5, st, { wind: 2.2 }]],
  抬臂90: [[.4, st], [.6, arm({ uarmL: Q(0, 0, 66), uarmR: Q(0, 0, -66), farmL: [0, 0, 0, 1], farmR: [0, 0, 0, 1] })], [.6, null]], 抬臂150: [[.4, st], [.6, arm({ clavL: Q(0, 0, 20), clavR: Q(0, 0, -20), uarmL: Q(0, 0, 106), uarmR: Q(0, 0, -106), farmL: [0, 0, 0, 1], farmR: [0, 0, 0, 1] })], [.6, null]],
  前伸90: [[.4, st], [.6, arm({ uarmL: Q(-84, 0, -8), uarmR: Q(-84, 0, 8), farmL: [0, 0, 0, 1], farmR: [0, 0, 0, 1] })], [.6, null]], 抬腿60: [[.4, st], [.6, { move: [0, 0, 0], bones: { ...st.bones, thighL: Q(-60, 0, 0), shinL: Q(55, 0, 0) } }], [1.5, null]], 背手: [[.4, st], [.6, PO['背手']], [.8, null]],
};
const only = process.argv.slice(3), OUT = {}; const log = [];
for (const [name, segs] of Object.entries(T)) {
  if (only.length && !only.includes(name)) continue;
  const { root, B, H } = skeleton(); const hips = createHair(root, J, { parent: 'hips' }), chest = createHair(root, J, { parent: 'chest' }); const cur = { move: [0, 0, 0], q: {}, yaw: 0 }; for (const n in RIG) cur.q[n] = new THREE.Quaternion(); const F = []; let worst = 0, last = 0, t0 = 0, z = 0, prevP = null;
  let prev = ID;
  for (let [sec, P, o = {}] of segs) {
    P ??= prev; prev = P; const from = { move: [...cur.move], yaw: cur.yaw, q: {} }; for (const n in RIG) from.q[n] = cur.q[n].clone(); const N = Math.round(sec * 60);
    for (let i = 1; i <= N; i++) {
      let s = i / N; if (!o.walk) s = s * s * (3 - 2 * s); for (const n in RIG) { const q = P.bones[n]; cur.q[n].copy(from.q[n]); cur.q[n].slerp(q ? new THREE.Quaternion(...q) : new THREE.Quaternion(), s); B[n].quaternion.copy(cur.q[n]); }
      for (let k = 0; k < 3; k++) cur.move[k] = from.move[k] + (P.move[k] - from.move[k]) * s; if (o.walk) z += 1.0 / 60; cur.yaw = from.yaw + ((o.yaw ?? from.yaw) - from.yaw) * s;
      B.hips.position.copy(H.hips).add(new THREE.Vector3(...cur.move)); B.root.position.set(0, 0, z); B.root.rotation.y = cur.yaw * Math.PI / 180; root.updateMatrixWorld(true);
      for (const h of [hips, chest]) h.setWind(new THREE.Vector3(1, 0, .35), o.wind || 0);
      const hl = new THREE.Vector3().setFromMatrixPosition(B.thighL.matrixWorld).y, hr = new THREE.Vector3().setFromMatrixPosition(B.thighR.matrixWorld).y; const hz = new THREE.Vector3().setFromMatrixPosition(B.hips.matrixWorld).z; hips.setFloor(o.seat && s > .55 ? { y: (hl + hr) / 2 - .069, x0: -.20, x1: .20, z0: hz - .165, z1: hz + .20 } : null);
      hips.update(1 / 60); chest.update(1 / 60); root.updateMatrixWorld(true);
      // 裙链节点离大腿胶囊最近多少、每帧动多少
      const pts = []; for (const c of hips.chains) for (let k = 0; k < c.n; k++) pts.push(c.p[k * 3], c.p[k * 3 + 1], c.p[k * 3 + 2]); last = prevP ? Math.max(...pts.map((x, j) => Math.abs(x - prevP[j]))) : 0; prevP = pts; worst = Math.max(worst, last); if (pts.some(x => !(Math.abs(x) < 3))) { console.log(name, '炸了'); process.exit(1); }
      const fr = { move: [...cur.move], z, yaw: cur.yaw, q: {} }; for (const n in B) { const q = B[n].quaternion; if (Math.abs(q.w) < 1 - 1e-9) fr.q[n] = q.toArray().map(x => +x.toFixed(5)); } F.push(fr);
    }
  }
  // 静止偏差
  let dev = 0; for (const h of [hips, chest]) for (const c of h.chains) for (let k = 0; k < c.n * 3; k++) dev = Math.max(dev, Math.abs(c.p[k] - c.rest[k]));
  if (process.env.DBG === name) for (const c of hips.chains) { const f = (a) => [a.x, a.y, a.z].map(x => x.toFixed(3)).join(' '); const v = new THREE.Vector3(); console.log(c.name, [0, 1, 2].map(k => f(v.set(c.p[k * 3], c.p[k * 3 + 1], c.p[k * 3 + 2]).applyMatrix4(B.hips.matrixWorld))).join(' | ')); }
  console.log(name.padEnd(6), F.length + ' 帧', '每帧最多动 ' + (worst * 1000).toFixed(1) + ' mm', '最后一帧还在动 ' + (last * 1000).toFixed(2) + ' mm', '离静止形 ' + (dev * 1000).toFixed(1) + ' mm', '每步 ' + (hips.ms + chest.ms).toFixed(3) + ' ms'); OUT[name] = F;
}
fs.writeFileSync(process.argv[2] || M + '/clothes/tmp/sim.json', JSON.stringify(OUT));
