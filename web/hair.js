// 头发实时物理：弹簧骨链。全部在头部空间里算，头的运动换成惯性，所以静止时正好回到原造型。
// 接口：const hair = createHair(root, bonesJson); hair.update(dt); hair.setWind(方向, 强度); hair.reset(); hair.enabled
import * as THREE from 'three';

const H = 1 / 60, MAX_STEPS = 6;
const limK = (i, n) => i === n - 1 ? 1 : n === 2 ? .42 : i ? .6 : .2;              // 各节分到的摆角：根部少，发尾多
export const TUNE = {
  spring: .135,        // bones.json 的 stiffness 换算成每步拉回比例的系数
  tipSoft: .35,        // 越往发尖越软
  damp: .8,            // drag 的倍数
  gravity: 5.0,        // 头歪了以后往下垂的力
  inertia: .55,        // 头动时头发留在原地的比例
  wind: 4.1,           // 强度 1 的风，米/秒²
  couple: .16,         // 相邻发束互相带动，免得裂开露底；根部那节再加 rootCouple，免得下层顶出来
  rootCouple: .22,
  lockFollow: .8,      // 短鬓贴着长鬓走的程度：短的压在长的上面，各摆各的会互相穿
  bend: 24,            // 相邻两节最多折多少度，免得尖端打折
  soft: .55,           // 摆到限位的这个比例以后开始变硬
  settle: .8,          // 被限位推回时扣掉多少速度
  maxVel: .02,         // 每步最多走多远
};
const FALLBACK = { chest: 'root', spine: 'root' };                       // 身体还没有时，肩的碰撞体挂到这里

// parent：链挂在哪根骨头上。头发是 head；裙摆用 hips、蝴蝶结用 chest 各建一个实例
export function createHair(root, J, { parent = 'head' } = {}) {
  const TU = { ...TUNE, ...(J.tune?.[parent] || {}) }, lk = (i, n) => TU.lim_k ? TU.lim_k[Math.min(i, TU.lim_k.length - 1)] : limK(i, n);      // 衣服的骨链带自己的手感
  const get = n => root.getObjectByName(n); const headB = get(parent); root.updateMatrixWorld(true);
  const restHeadInv = headB.matrixWorld.clone().invert();                 // 静止时世界 → 头部空间
  const loc = a => new THREE.Vector3(...a).applyMatrix4(root.matrixWorld).applyMatrix4(restHeadInv);
  const chains = [], names = Object.keys(J.chains); let total = 0;
  names.forEach((nm, ci) => {
    const c = J.chains[nm], nodes = []; if (c.parent !== parent) return;
    for (const x of c.nodes) { const b = get(x.name); if (!b) continue; nodes.push({ bone: b, head: loc(x.web.head), tail: loc(x.web.tail) }); }
    if (!nodes.length) return;
    const n = nodes.length, F = () => new Float64Array(n * 3), Fq = () => { const a = new Float64Array(n * 4); for (let i = 0; i < n; i++) a[i * 4 + 3] = 1; return a; };
    const ch = { name: nm, n, nodes, p: F(), q: F(), rest: F(), dir: F(), len: new Float64Array(n), off: F(), Q0: Fq(), Q1: Fq(), root: nodes[0].head.toArray(), k: new Float64Array(n), drag: Math.min(.9, c.drag * TU.damp), g: c.gravity, r: c.radius,
      lim: c.max_angle * Math.PI / 180, limIn: c.max_angle_in == null ? null : Math.sin(c.max_angle_in * Math.PI / 180), sgn: Math.sign(nodes[0].head.x) || 1, phase: ci * 1.7 % 6.283, rate: .85 + .3 * ((ci * .618) % 1), nb: [], kind: c.group ? c.group : /bang/.test(nm) ? 'bang' : /lock/.test(nm) ? 'lock' : /fly/.test(nm) ? 'fly' : 'main', wk: /bang/.test(nm) ? .55 : /lock/.test(nm) ? .7 : /fly/.test(nm) ? .7 : 1 };
    nodes.forEach((x, i) => {
      const d = x.tail.clone().sub(x.head); ch.len[i] = d.length(); d.normalize(); ch.dir.set(d.toArray(), i * 3); ch.rest.set(x.tail.toArray(), i * 3); ch.p.set(x.tail.toArray(), i * 3); ch.q.set(x.tail.toArray(), i * 3);
      ch.k[i] = c.stiffness * TU.spring * (1 - TU.tipSoft * (n > 1 ? i / (n - 1) : 0));
    });
    total += n; chains.push(ch);
  });
  // 相邻：侧面和后面按方位角排一圈，刘海按左右排
  const ring = (L, key, close) => { L.sort((a, b) => key(a) - key(b)); L.forEach((c, i) => { if (i > 0 || close) c.nb.push(L[(i + L.length - 1) % L.length]); if (i < L.length - 1 || close) c.nb.push(L[(i + 1) % L.length]); }); };
  if (TU.ring) ring(chains.filter(c => c.kind === 'skirt'), c => Math.atan2(c.root[0], -c.root[2]), true);
  ring(chains.filter(c => c.kind === 'main'), c => Math.atan2(c.root[0], -c.root[2]), false); ring(chains.filter(c => c.kind === 'bang'), c => c.root[0], false);
  for (const c of chains) if (c.kind === 'lock') for (const b of chains) if (b !== c && b.sgn === c.sgn && (b.kind === 'lock' || (/side/.test(b.name) && /02$/.test(c.name)))) c.nb.push(b);
  // 短鬓（lock 01）跟同侧长鬓（lock 02）：按高度在长鬓的骨节之间插值，记下每节该跟谁
  for (const c of chains) if (c.kind === 'lock' && /01$/.test(c.name)) {
    const L = chains.find(b => b.kind === 'lock' && b.sgn === c.sgn && /02$/.test(b.name)); if (!L) continue; const y = i => i < 0 ? L.root[1] : L.rest[i * 3 + 1];
    c.nb = []; c.lim = Math.max(c.lim, L.lim); c.limIn = L.limIn; c.lead = { ch: L, at: Array.from(c.len, (_, i) => { const h = c.rest[i * 3 + 1]; let k = 0; while (k < L.n - 1 && y(k) > h) k++; return [k, Math.min(1, Math.max(0, (y(k - 1) - h) / (y(k - 1) - y(k) || 1)))]; }) };
  }
  chains.sort((a, b) => !!a.lead - !!b.lead);
  // 碰撞体，换到各自骨头的空间；静止时本来就贴得更近的点，按静止距离放行
  const cols = J.colliders.map(c => {
    let b = get(c.bone), nm = c.bone; while (!b && FALLBACK[nm]) { nm = FALLBACK[nm]; b = get(nm); } b = b || root; const inv = b.matrixWorld.clone().invert();
    const w = a => new THREE.Vector3(...a).applyMatrix4(root.matrixWorld); const a = w(c.web.center || c.web.a), e = w(c.web.center || c.web.b);
    return { bone: b, own: b === headB, r: c.radius, a0: a.clone().applyMatrix4(inv), b0: e.clone().applyMatrix4(inv), a: a.applyMatrix4(restHeadInv), b: e.applyMatrix4(restHeadInv) };
  });
  const dist = (c, x, y, z) => { const ax = c.a.x, ay = c.a.y, az = c.a.z, bx = c.b.x - ax, by = c.b.y - ay, bz = c.b.z - az, L = bx * bx + by * by + bz * bz; let t = L > 0 ? ((x - ax) * bx + (y - ay) * by + (z - az) * bz) / L : 0; t = t < 0 ? 0 : t > 1 ? 1 : t; cx = ax + bx * t; cy = ay + by * t; cz = az + bz * t; return Math.hypot(x - cx, y - cy, z - cz); };
  let cx = 0, cy = 0, cz = 0;
  for (const c of chains) { c.cr = cols.map(k => { const a = new Float64Array(c.n); for (let i = 0; i < c.n; i++) a[i] = Math.min(k.r + c.r, dist(k, c.rest[i * 3], c.rest[i * 3 + 1], c.rest[i * 3 + 2])); return a; });
    if (TU.mid) c.cm = cols.map(k => { const a = new Float64Array(c.n); for (let i = 0; i < c.n; i++) { const h = j => i ? c.rest[i * 3 - 3 + j] : c.root[j]; a[i] = Math.min(k.r + c.r, dist(k, (c.rest[i * 3] + h(0)) / 2, (c.rest[i * 3 + 1] + h(1)) / 2, (c.rest[i * 3 + 2] + h(2)) / 2)); } return a; }); }

  const M0 = new THREE.Matrix4(), Mi = new THREE.Matrix4(), D = new THREE.Matrix4(), T = new THREE.Matrix4(), dq = new THREE.Quaternion(), dp = new THREE.Vector3(), sc = new THREE.Vector3(), I = new THREE.Quaternion(), P0 = new THREE.Vector3(), q1 = new THREE.Quaternion();
  const gd = new THREE.Vector3(0, -1, 0), FV = new THREE.Vector3(), FQ = new THREE.Quaternion(), FI = new THREE.Quaternion(), LD = names.length && TU.hang ? chains.map(c => { c.F = new THREE.Quaternion(); return [c, (J.chains[c.name].lead || []).map(x => ({ ...x, b: get(x.bone) })).filter(x => x.b)]; }) : [];
  function lead() { if (TU.deep) for (const k of cols) if (/^thigh/.test(k.bone.name)) { FV.set(0, -1, 0).applyQuaternion(k.bone.quaternion); k.ex = TU.deep * Math.max(0, Math.min(1, (Math.acos(Math.max(-1, Math.min(1, -FV.y))) * 57.3 - 100) / 16)); }      // 深蹲时大腿碰撞体加粗一点，链和链之间不露腿
    for (const [c, L] of LD) { c.F.identity(); for (const x of L) { FV.set(0, -1, 0).applyQuaternion(x.b.quaternion); const s = Math.max(0, Math.min(1, FV.z * x.dir * 6)); FQ.copy(FI).slerp(x.b.quaternion, x.k * s * (1 - sit)); c.F.premultiply(FQ); } } }
  const FI0 = new THREE.Quaternion(); let sit = 0, floor = null, floorK = 0; const fl = new THREE.Plane(), Fm = new THREE.Matrix4(), fe = Fm.elements;      // 坐面：角色根节点空间里的一块 { y, x0, x1, z0, z1 }
  const gRest = new THREE.Vector3(0, -1, 0), gv = new THREE.Vector3(), wv = new THREE.Vector3(), wl = new THREE.Vector3(), ws = new THREE.Vector3(), windDir = new THREE.Vector3(1, 0, 0);
  let acc = 0, time = 0, windTo = 0, wind = 0, asleep = true; M0.copy(headB.matrixWorld);

  function step(rot, tr, still) {
    // rot/tr：这一小步里头部空间的反向位移（头转了，头发留在原地）
    time += H; wind += (windTo - wind) * .02; if (Math.abs(windTo - wind) < 1e-4) wind = windTo;
    const { x: qx, y: qy, z: qz, w: qw } = rot; let move = 0;
    for (const c of chains) {
      c.Q0.set(c.Q1); const p = c.p, q = c.q, dir = c.dir;
      // 惯性
      if (!still) for (const a of [p, q]) for (let i = 0; i < c.n; i++) { const o = i * 3; const x = a[o], y = a[o + 1], z = a[o + 2]; const ix = qw * x + qy * z - qz * y, iy = qw * y + qz * x - qx * z, iz = qw * z + qx * y - qy * x, iw = -qx * x - qy * y - qz * z; a[o] = ix * qw + iw * -qx + iy * -qz - iz * -qy + tr.x; a[o + 1] = iy * qw + iw * -qy + iz * -qx - ix * -qz + tr.y; a[o + 2] = iz * qw + iw * -qz + ix * -qy - iy * -qx + tr.z; }
      // 风：整体阵风加每束自己的抖动
      let fx = gv.x * c.g * TU.gravity, fy = gv.y * c.g * TU.gravity, fz = gv.z * c.g * TU.gravity;
      if (wind > 0) {
        const s = time * c.rate, along = (c.root[0] * wl.x + c.root[1] * wl.y + c.root[2] * wl.z) * 9;
        const gust = .5 + .4 * Math.sin(time * 1.05 - along) + .24 * Math.sin(time * 2.3 - along * 1.6 + 1.3) + .14 * Math.sin(s * 4.1 + c.phase); const fl = .24 * Math.sin(s * 5.3 + c.phase * 2.1) + .16 * Math.sin(s * 8.7 + c.phase * 3.3);
        const a = wind * TU.wind * c.wk; fx += a * (wl.x * gust + ws.x * fl); fy += a * (wl.y * gust + ws.y * fl + .18 * Math.max(0, gust)); fz += a * (wl.z * gust + ws.z * fl);
      }
      fx *= H * H; fy *= H * H; fz *= H * H;
      let hx = c.root[0], hy = c.root[1], hz = c.root[2], Rx = 0, Ry = 0, Rz = 0, Rw = 1;
      for (let i = 0; i < c.n; i++) {
        const o = i * 3, L = c.len[i], dx = dir[o], dy = dir[o + 1], dz = dir[o + 2];
        // 父节带着走的目标方向
        let ix = Rw * dx + Ry * dz - Rz * dy, iy = Rw * dy + Rz * dx - Rx * dz, iz = Rw * dz + Rx * dy - Ry * dx, iw = -Rx * dx - Ry * dy - Rz * dz;
        const tx = ix * Rw - iw * Rx - iy * Rz + iz * Ry, ty = iy * Rw - iw * Ry - iz * Rx + ix * Rz, tz = iz * Rw - iw * Rz - ix * Ry + iy * Rx;
        let vx = (p[o] - q[o]) * (1 - c.drag), vy = (p[o + 1] - q[o + 1]) * (1 - c.drag), vz = (p[o + 2] - q[o + 2]) * (1 - c.drag); const vl = Math.hypot(vx, vy, vz); if (vl > TU.maxVel) { const s = TU.maxVel / vl; vx *= s; vy *= s; vz *= s; }
        let mx = tx, my = ty, mz = tz; if (c.F) { FV.set(dx, dy, dz).applyQuaternion(c.F); if (TU.droop) { const s = TU.droop * Math.min(1, 1 - FV.x * dx - FV.y * dy - FV.z * dz); FV.addScaledVector(gd, s).normalize(); } const k = i ? TU.hang || 0 : 1; mx += (FV.x - tx) * k; my += (FV.y - ty) * k; mz += (FV.z - tz) * k; const l = Math.hypot(mx, my, mz) || 1; mx /= l; my /= l; mz /= l; }
        const gx = hx + mx * L, gy = hy + my * L, gz = hz + mz * L, soft = 1 + i * .35; q[o] = p[o]; q[o + 1] = p[o + 1]; q[o + 2] = p[o + 2];
        let nx = p[o] + vx + (gx - p[o]) * c.k[i] + fx * soft, ny = p[o + 1] + vy + (gy - p[o + 1]) * c.k[i] + fy * soft, nz = p[o + 2] + vz + (gz - p[o + 2]) * c.k[i] + fz * soft;
        if (c.nb.length) { let ax = 0, ay = 0, az = 0; for (const b of c.nb) { const e = Math.min(i, b.n - 1) * 3; ax += b.off[e]; ay += b.off[e + 1]; az += b.off[e + 2]; } const m = c.nb.length, K = TU.couple + (i ? 0 : TU.rootCouple); nx += (ax / m - (nx - gx)) * K; ny += (ay / m - (ny - gy)) * K; nz += (az / m - (nz - gz)) * K; }
        if (c.lead) { const [k, t] = c.lead.at[i], A = c.lead.ch.p, B = c.lead.ch.rest, e = (j, a) => j < 0 ? 0 : A[j * 3 + a] - B[j * 3 + a], K = TU.lockFollow; nx += (c.rest[o] + e(k - 1, 0) * (1 - t) + e(k, 0) * t - nx) * K; ny += (c.rest[o + 1] + e(k - 1, 1) * (1 - t) + e(k, 1) * t - ny) * K; nz += (c.rest[o + 2] + e(k - 1, 2) * (1 - t) + e(k, 2) * t - nz) * K; }
        // 两遍：碰撞、限位、定长
        let ux = 0, uy = 0, uz = 0; const fx0 = nx, fy0 = ny, fz0 = nz;
        for (let it = 0; it < 2; it++) {
          for (let k = 0; k < cols.length; k++) { const r = (c.cr[k][i] + (cols[k].ex || 0)) * (1 - sit); const e = dist(cols[k], nx, ny, nz); if (e < r - 1e-7 && e > 1e-6) { const s = r / e; nx = cx + (nx - cx) * s; ny = cy + (ny - cy) * s; nz = cz + (nz - cz) * s; } }
          if (c.cm) for (let k = 0; k < cols.length; k++) { const r = (c.cm[k][i] + (cols[k].ex || 0)) * (1 - sit), mx = (nx + hx) / 2, my = (ny + hy) / 2, mz = (nz + hz) / 2, e = dist(cols[k], mx, my, mz); if (e < r - 1e-7 && e > 1e-6) { const s = (r / e - 1) * 2; nx += (mx - cx) * s; ny += (my - cy) * s; nz += (mz - cz) * s; } }
          ux = nx - hx; uy = ny - hy; uz = nz - hz; let l = Math.hypot(ux, uy, uz) || 1; ux /= l; uy /= l; uz /= l;
          if (c.limIn !== null) { const over = (dx - ux) * c.sgn - c.limIn * (.4 + .6 * (i + 1) / c.n); if (over > 0) { ux += over * c.sgn; l = Math.hypot(ux, uy, uz); ux /= l; uy /= l; uz /= l; } }
          // 相对原造型的总摆角，靠近上限渐渐变硬
          const lim = c.lim * lk(i, c.n), cs = Math.max(-1, Math.min(1, ux * dx + uy * dy + uz * dz)), an = Math.acos(cs), s0 = TU.soft * lim;
          if (an > s0) { const w = lim - s0, a2 = s0 + w * Math.tanh((an - s0) / w), sn = Math.sin(an); if (sn > 1e-6) { const A = Math.sin(an - a2) / sn, B = Math.sin(a2) / sn; ux = dx * A + ux * B; uy = dy * A + uy * B; uz = dz * A + uz * B; } }
          if (i > 0) { const cb = Math.max(-1, Math.min(1, ux * tx + uy * ty + uz * tz)), ab = Math.acos(cb), mb = TU.bend * Math.PI / 180, b0 = mb * .5; if (ab > b0) { const a2 = b0 + (mb - b0) * Math.tanh((ab - b0) / (mb - b0)), sn = Math.sin(ab); if (sn > 1e-6) { const A = Math.sin(ab - a2) / sn, B = Math.sin(a2) / sn; ux = tx * A + ux * B; uy = ty * A + uy * B; uz = tz * A + uz * B; } } }
          if (floor && sit < .5) {                                                          // 低于坐面的部分改成顺着坐面往外铺，长度不变；出了凳边就照常垂下去
            const n = fl.normal, h0 = n.x * hx + n.y * hy + n.z * hz + fl.constant - c.r, un = ux * n.x + uy * n.y + uz * n.z, X = fe[0] * hx + fe[4] * hy + fe[8] * hz + fe[12], Z = fe[2] * hx + fe[6] * hy + fe[10] * hz + fe[14];
            if (X > floor.x0 && X < floor.x1 && Z > floor.z0 && Z < floor.z1) {
              let ox = ux - un * n.x, oy = uy - un * n.y, oz = uz - un * n.z, m = Math.hypot(ox, oy, oz);
              if (m < .25) { const k = (.25 - m) * 4, ax = c.root[0], az = c.root[2], q = Math.hypot(ax, az) || 1; ox += ax / q * k; oz += az / q * k; m = Math.hypot(ox, oy, oz) || 1; }
              ox /= m; oy /= m; oz /= m; const wx = fe[0] * ox + fe[4] * oy + fe[8] * oz, wz = fe[2] * ox + fe[6] * oy + fe[10] * oz, h = Math.max(h0, 0);      // 往外走多远到凳边：到得了就从凳边搭下去
              const e = Math.min(wx > 1e-4 ? (floor.x1 - X) / wx : wx < -1e-4 ? (floor.x0 - X) / wx : 9, wz > 1e-4 ? (floor.z1 - Z) / wz : wz < -1e-4 ? (floor.z0 - Z) / wz : 9);
              const q = h + Math.max(0, L - e), v = -(e < L ? q / Math.hypot(q, e) : Math.min(1, h / L));      // 长出凳边的那截算成往下折
              if (un < v) { const g = Math.sqrt(1 - v * v); ux = n.x * v + ox * g; uy = n.y * v + oy * g; uz = n.z * v + oz * g; }
            }
          }
          nx = hx + ux * L; ny = hy + uy * L; nz = hz + uz * L;
        }
        q[o] += (nx - fx0) * TU.settle; q[o + 1] += (ny - fy0) * TU.settle; q[o + 2] += (nz - fz0) * TU.settle;      // 限位和碰撞推开的量不算进速度，免得来回弹
        p[o] = nx; p[o + 1] = ny; p[o + 2] = nz; c.off[o] = nx - gx; c.off[o + 1] = ny - gy; c.off[o + 2] = nz - gz; move = Math.max(move, Math.abs(nx - c.rest[o]), Math.abs(ny - c.rest[o + 1]), Math.abs(nz - c.rest[o + 2]), Math.abs(nx - q[o]), Math.abs(ny - q[o + 1]), Math.abs(nz - q[o + 2]));
        // 目标方向转到实际方向的最小旋转，存成相对父节的局部旋转
        let ax = ty * uz - tz * uy, ay = tz * ux - tx * uz, az = tx * uy - ty * ux, aw = 1 + tx * ux + ty * uy + tz * uz, l = Math.hypot(ax, ay, az, aw) || 1; ax /= l; ay /= l; az /= l; aw /= l;
        const Nx = aw * Rx + ax * Rw + ay * Rz - az * Ry, Ny = aw * Ry - ax * Rz + ay * Rw + az * Rx, Nz = aw * Rz + ax * Ry - ay * Rx + az * Rw, Nw = aw * Rw - ax * Rx - ay * Ry - az * Rz;
        const O = i * 4, Q = c.Q1, px = -Rx, py = -Ry, pz = -Rz, pw = Rw;
        Q[O] = pw * Nx + px * Nw + py * Nz - pz * Ny; Q[O + 1] = pw * Ny - px * Nz + py * Nw + pz * Nx; Q[O + 2] = pw * Nz + px * Ny - py * Nx + pz * Nw; Q[O + 3] = pw * Nw - px * Nx - py * Ny - pz * Nz;
        Rx = Nx; Ry = Ny; Rz = Nz; Rw = Nw; hx = nx; hy = ny; hz = nz;
      }
    }
    if (!(move < 1)) reset();                                             // 出现 NaN 或飞走，直接归位
    else if (still && wind === 0 && move < 2e-5 && gv.lengthSq() < 1e-8) reset();
  }
  function reset() {
    for (const c of chains) { c.p.set(c.rest); c.q.set(c.rest); c.off.fill(0); for (let i = 0; i < c.n; i++) for (const Q of [c.Q0, c.Q1]) { Q[i * 4] = Q[i * 4 + 1] = Q[i * 4 + 2] = 0; Q[i * 4 + 3] = 1; } }
    asleep = true;
  }
  function write(a) {
    for (const c of chains) for (let i = 0; i < c.n; i++) { const O = i * 4, A = c.Q0, B = c.Q1; if (asleep) c.nodes[i].bone.quaternion.set(0, 0, 0, 1); else c.nodes[i].bone.quaternion.set(A[O] + (B[O] - A[O]) * a, A[O + 1] + (B[O + 1] - A[O + 1]) * a, A[O + 2] + (B[O + 2] - A[O + 2]) * a, A[O + 3] + (B[O + 3] - A[O + 3]) * a).normalize(); }
    if (sit > 0 && !asleep) for (const c of chains) for (let i = 0; i < c.n; i++) c.nodes[i].bone.quaternion.slerp(FI0, .9 * sit);
  }
  const api = {
    enabled: true, chains, cols, ms: 0, count: total,
    setWind(dir, strength) { if (dir) windDir.set(dir.x, dir.y, dir.z).normalize(); windTo = Math.max(0, strength); },
    setSit(p) { sit = Math.max(0, Math.min(1, p)); if (sit) asleep = false; },      // 坐的形变混入多少（0..1）：越大骨链越收，坐稳时只剩一成的摆动，也不再跟腿碰撞
    setFloor(f) { if (!f) { floor = null; floorK = 0; return; } floor = f; asleep = false; },      // 坐下：{ y, x0, x1, z0, z1 }（凳面，根节点空间），站起来给 null
    reset() { reset(); acc = 0; wind = windTo; headB.updateWorldMatrix(true, false); M0.copy(headB.matrixWorld); write(1); },
    get asleep() { return asleep; },
    update(dt) {
      const t0 = performance.now(); headB.updateWorldMatrix(true, false); const M1 = headB.matrixWorld;
      if (!api.enabled) { if (!asleep) reset(); write(1); M0.copy(M1); acc = 0; return; }
      if (!(dt >= 0)) dt = 0;
      Mi.copy(M1).invert(); D.multiplyMatrices(Mi, M0); D.decompose(dp, dq, sc); const ang = 2 * Math.acos(Math.min(1, Math.abs(dq.w)));
      // 切后台回来、瞬移：头发跟着头整体搬过去，不算惯性
      if (dt > .25 || dp.length() > .4 || ang > 1.9) { M0.copy(M1); D.identity(); dp.set(0, 0, 0); dq.identity(); dt = Math.min(dt, H); }
      acc += dt; let n = Math.floor(acc / H + 1e-6); acc -= n * H; if (n > MAX_STEPS) { n = MAX_STEPS; }
      if (n > 0) {
        if (LD.length) { lead(); gd.set(0, -1, 0).transformDirection(Mi); }
        const still = ang < 1e-6 && dp.lengthSq() < 1e-14;
        gv.copy(gRest).transformDirection(Mi).sub(gRest); if (gv.lengthSq() < 1e-10) gv.set(0, 0, 0);
        if (floor) { floorK = Math.min(1, floorK + n * H / .35); fl.normal.set(0, 1, 0); fl.constant = -floor.y + .30 * (1 - floorK) ** 2; Fm.copy(root.matrixWorld).invert().multiply(M1); fl.applyMatrix4(T.copy(Fm).invert()); }
        wl.copy(windDir).transformDirection(Mi); ws.set(-wl.z, .35, wl.x).normalize();
        for (const c of cols) if (!c.own) { T.multiplyMatrices(Mi, c.bone.matrixWorld); c.a.copy(c.a0).applyMatrix4(T); c.b.copy(c.b0).applyMatrix4(T); }
        q1.copy(I).slerp(dq, TU.inertia / n); P0.copy(dp).multiplyScalar(TU.inertia / n);
        if (!(asleep && still && gv.lengthSq() === 0 && wind === 0 && windTo === 0)) { asleep = false; for (let i = 0; i < n; i++) { step(q1, P0, still); if (asleep) break; } }
        M0.copy(M1);
      }
      write(Math.min(1, acc / H)); api.ms += (performance.now() - t0 - api.ms) * .05;
    },
  };
  return api;
}
