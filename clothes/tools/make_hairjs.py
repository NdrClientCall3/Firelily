# web/hair.js（只读）+ 衣服要的几处小改 → clothes/web/hair.js。头发的行为一点不变：新开关都从 cloth_bones.json 的 tune 来，头发的 json 里没有
import re
s=open('G:/Firelily_game/model3d/web/hair.js',encoding='utf8').read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("export function createHair(root, J, { parent = 'head' } = {}) {\n","export function createHair(root, J, { parent = 'head' } = {}) {\n  const TU = { ...TUNE, ...(J.tune?.[parent] || {}) }, lk = (i, n) => TU.lim_k ? TU.lim_k[Math.min(i, TU.lim_k.length - 1)] : limK(i, n);      // 衣服的骨链带自己的手感\n")
k=s.index("  const get = n =>"); s=s[:k]+s[k:].replace("TUNE.","TU.")
r("lim = c.lim * limK(i, c.n)","lim = c.lim * lk(i, c.n)")
r("kind: /bang/.test(nm)","kind: c.group ? c.group : /bang/.test(nm)")
r("ring(chains.filter(c => c.kind === 'main'),","if (TU.ring) ring(chains.filter(c => c.kind === 'skirt'), c => Math.atan2(c.root[0], -c.root[2]), true);\n  ring(chains.filter(c => c.kind === 'main'),")
# 节的中点也碰撞（裙片一节长，光看端点腿会从中间顶出来）
r("a[i] = Math.min(k.r + c.r, dist(k, c.rest[i * 3], c.rest[i * 3 + 1], c.rest[i * 3 + 2])); return a; }); }","a[i] = Math.min(k.r + c.r, dist(k, c.rest[i * 3], c.rest[i * 3 + 1], c.rest[i * 3 + 2])); return a; });\n    if (TU.mid) c.cm = cols.map(k => { const a = new Float64Array(c.n); for (let i = 0; i < c.n; i++) { const h = j => i ? c.rest[i * 3 - 3 + j] : c.root[j]; a[i] = Math.min(k.r + c.r, dist(k, (c.rest[i * 3] + h(0)) / 2, (c.rest[i * 3 + 1] + h(1)) / 2, (c.rest[i * 3 + 2] + h(2)) / 2)); } return a; }); }")
r("          ux = nx - hx; uy = ny - hy; uz = nz - hz; let l = Math.hypot(ux, uy, uz) || 1;","          if (c.cm) for (let k = 0; k < cols.length; k++) { const r = c.cm[k][i] + (cols[k].ex || 0), mx = (nx + hx) / 2, my = (ny + hy) / 2, mz = (nz + hz) / 2, e = dist(cols[k], mx, my, mz); if (e < r - 1e-7 && e > 1e-6) { const s = (r / e - 1) * 2; nx += (mx - cx) * s; ny += (my - cy) * s; nz += (mz - cz) * s; } }\n          ux = nx - hx; uy = ny - hy; uz = nz - hz; let l = Math.hypot(ux, uy, uz) || 1;")
r("{ const r = c.cr[k][i]; const e","{ const r = c.cr[k][i] + (cols[k].ex || 0); const e")
# 布会自己垂下去：下一节的目标不全跟着上一节的方向，往原来的垂向靠
r("const gx = hx + tx * L, gy = hy + ty * L, gz = hz + tz * L,","let mx = tx, my = ty, mz = tz; if (c.F) { FV.set(dx, dy, dz).applyQuaternion(c.F); if (TU.droop) { const s = TU.droop * Math.min(1, 1 - FV.x * dx - FV.y * dy - FV.z * dz); FV.addScaledVector(gd, s).normalize(); } const k = i ? TU.hang || 0 : 1; mx += (FV.x - tx) * k; my += (FV.y - ty) * k; mz += (FV.z - tz) * k; const l = Math.hypot(mx, my, mz) || 1; mx /= l; my /= l; mz /= l; }\n        const gx = hx + mx * L, gy = hy + my * L, gz = hz + mz * L,")
# 裙片前面跟着大腿走：lead 里写跟哪根大腿、跟几成；dir 1 只在往前抬时跟，-1 只在往后伸时跟
r("  const gRest = new THREE.Vector3(0, -1, 0)","  const gd = new THREE.Vector3(0, -1, 0), FV = new THREE.Vector3(), FQ = new THREE.Quaternion(), FI = new THREE.Quaternion(), LD = names.length && TU.hang ? chains.map(c => { c.F = new THREE.Quaternion(); return [c, (J.chains[c.name].lead || []).map(x => ({ ...x, b: get(x.bone) })).filter(x => x.b)]; }) : [];\n  function lead() { if (TU.deep) for (const k of cols) if (/^thigh/.test(k.bone.name)) { FV.set(0, -1, 0).applyQuaternion(k.bone.quaternion); k.ex = TU.deep * Math.max(0, Math.min(1, (Math.acos(Math.max(-1, Math.min(1, -FV.y))) * 57.3 - 100) / 16)); }      // 深蹲时大腿碰撞体加粗一点，链和链之间不露腿\n    for (const [c, L] of LD) { c.F.identity(); for (const x of L) { FV.set(0, -1, 0).applyQuaternion(x.b.quaternion); const s = Math.max(0, Math.min(1, FV.z * x.dir * 6)); FQ.copy(FI).slerp(x.b.quaternion, x.k * s); c.F.premultiply(FQ); } } }\n  const gRest = new THREE.Vector3(0, -1, 0)")
r("      if (n > 0) {\n","      if (n > 0) {\n        if (LD.length) { lead(); gd.set(0, -1, 0).transformDirection(Mi); }\n")
# 坐面
r("  const gRest = new THREE.Vector3(0, -1, 0)","  let floor = null, floorK = 0; const fl = new THREE.Plane(), Fm = new THREE.Matrix4(), fe = Fm.elements;      // 坐面：角色根节点空间里的一块 { y, x0, x1, z0, z1 }\n  const gRest = new THREE.Vector3(0, -1, 0)")
r("          nx = hx + ux * L; ny = hy + uy * L; nz = hz + uz * L;\n","""          if (floor) {                                                          // 低于坐面的部分改成顺着坐面往外铺，长度不变；出了凳边就照常垂下去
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
""")
r("        wl.copy(windDir)","        if (floor) { floorK = Math.min(1, floorK + n * H / .35); fl.normal.set(0, 1, 0); fl.constant = -floor.y + .30 * (1 - floorK) ** 2; Fm.copy(root.matrixWorld).invert().multiply(M1); fl.applyMatrix4(T.copy(Fm).invert()); }\n        wl.copy(windDir)")
r("    reset() { reset(); acc = 0;","    setFloor(f) { if (!f) { floor = null; floorK = 0; return; } floor = f; asleep = false; },      // 坐下：{ y, x0, x1, z0, z1 }（凳面，根节点空间），站起来给 null\n    reset() { reset(); acc = 0;")
# 坐：形变接管裙形，骨链只留一点点摆动。setSit(0..1)
r("  let floor = null, floorK = 0;","  const FI0 = new THREE.Quaternion(); let sit = 0, floor = null, floorK = 0;")
r("    setFloor(f) {","    setSit(p) { sit = Math.max(0, Math.min(1, p)); if (sit) asleep = false; },      // 坐的形变混入多少（0..1）：越大骨链越收，坐稳时只剩一成的摆动，也不再跟腿碰撞\n    setFloor(f) {")
r("const r = c.cr[k][i] + (cols[k].ex || 0);","const r = (c.cr[k][i] + (cols[k].ex || 0)) * (1 - sit);")
r("const r = c.cm[k][i] + (cols[k].ex || 0), mx","const r = (c.cm[k][i] + (cols[k].ex || 0)) * (1 - sit), mx")
r("FQ.copy(FI).slerp(x.b.quaternion, x.k * s);","FQ.copy(FI).slerp(x.b.quaternion, x.k * s * (1 - sit));")
r("          if (floor) {  ","          if (floor && sit < .5) {  ")
k=s.index("  const api = {"); m=s.rindex("  }\n",0,k); s=s[:m]+"    if (sit > 0 && !asleep) for (const c of chains) for (let i = 0; i < c.n; i++) c.nodes[i].bone.quaternion.slerp(FI0, .9 * sit);\n"+s[m:]
open('G:/Firelily_game/model3d/clothes/web/hair.js','w',encoding='utf8').write(s); print('web/hair.js 好了')
