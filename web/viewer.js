// 看模型的页面：镜头、按钮、一点活气。渲染在 toon.js，身体动作在 motion.js，头发物理在 hair.js
// URL 参数：yaw pitch（镜头角度，度；yaw 负 = 看到她的左侧）expr=smile…（face.js 的表情名，或单个形变名）gaze=x,y 或 cam（看镜头）blink=0..1  shot=1（截图模式，时间由外部推进）wind=0..1 light=度 low=1 dpr= dist= view=full|upper|face|hand act=idle|walk|… at=秒 rest=1（A 字静止姿势） wear=basetop,baseshorts（穿哪几件，空 = 不穿，身体也就不显示）
import * as THREE from 'three';
import { OrbitControls } from './vendor/jsm/controls/OrbitControls.js';
import { createToon } from './toon.js';
import { createHair } from './hair.js';
import { sitWeights } from './sit.js';
import { createBody, ACTIONS, SEAT, SIT } from './motion.js';
import { loadFirelily } from './load.js';
import { createWardrobe } from './wear.js';
import { createFace, FACES } from './face.js';

const q = new URLSearchParams(location.search), num = (k, d) => q.has(k) && q.get(k) !== '' && isFinite(+q.get(k)) ? +q.get(k) : d, $ = id => document.getElementById(id);
const shot = q.get('shot') === '1', coarse = matchMedia('(pointer:coarse)').matches, low = q.has('low') ? q.get('low') === '1' : coarse && Math.min(screen.width, screen.height) < 820;
if (shot) document.body.classList.add('shot');
// 加载画面：p 是 0..1 的进度，到 1 就淡出
const loading = (p, t) => { const e = $('load'); if (!e) return; e.querySelector('u').style.transform = `translateX(${(p - 1) * 100}%)`; if (t) e.querySelector('span').textContent = t; if (p >= 1) { e.classList.add('done'); setTimeout(() => e.remove(), 600); } }; loading(.2);
const fail = t => { $('load')?.remove();  $('err').style.display = 'grid'; $('err').textContent = t; };
const D2R = Math.PI / 180, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), smooth = t => t * t * (3 - 2 * t);

let renderer; try { renderer = new THREE.WebGLRenderer({ canvas: $('c'), antialias: true, stencil: true, preserveDrawingBuffer: shot, powerPreference: 'high-performance' }); } catch (e) { fail('这个浏览器没有打开 WebGL，看不了模型。'); throw e; }
renderer && (renderer.debug.checkShaderErrors = shot || q.has('debug'));      // 逐个查着色器日志会卡住载入；要看报错加 ?debug=1
renderer.toneMapping = THREE.NoToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.autoClear = true;
let dpr = num('dpr', low ? Math.min(devicePixelRatio, 2) : Math.max(devicePixelRatio, 2)); renderer.setPixelRatio(dpr);
const BG = new THREE.Color().setStyle('#F4F3F1'); renderer.setClearColor(BG, 1);
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(18, 1, .2, 24), target = new THREE.Vector3(0, 1.425, .01);
const toon = createToon(renderer, { preScale: low ? .75 : 1, instant: shot });
const ctl = new OrbitControls(camera, renderer.domElement);
ctl.enableDamping = true; ctl.dampingFactor = .09; ctl.enablePan = true; ctl.mouseButtons = { LEFT: THREE.MOUSE.ROTATE, MIDDLE: THREE.MOUSE.PAN, RIGHT: THREE.MOUSE.PAN }; ctl.minDistance = .45; ctl.maxDistance = 14; ctl.minPolarAngle = .35; ctl.maxPolarAngle = Math.PI / 2; ctl.rotateSpeed = .8; ctl.autoRotateSpeed = 3.2;
// 全身、上半身、手的镜头不许低于平视（穿裙子）；脸的镜头离得近时可以稍微仰一点，拉远了也收回平视
// 最多能仰多少：镜头可以低到地面附近，但不贴近裙底往上看。限的是从镜头到裙摆的仰角（裙子 6 度、短裤 20 度），离得远就能低，看脸和上半身时离裙摆远也能仰
let polar = Math.PI / 2; const lowY = d => S.seat > .02 ? .50 : cloth[0]?.on ? Math.max(.06, .66 - .105 * d) : Math.max(.06, .60 - .36 * d), maxPolar = (d, ty) => clamp(Math.acos(clamp((lowY(d) - ty) / d, -1, 1)), Math.PI / 2, 2.25);
function setCam(yaw, pitch, dist) { polar = ctl.maxPolarAngle = maxPolar(dist, target.y); pitch = Math.max(90 - polar / D2R, pitch); const y = -yaw * D2R, p = pitch * D2R; ctl.target.copy(target); camera.position.set(Math.sin(y) * Math.cos(p), Math.sin(p), Math.cos(y) * Math.cos(p)).multiplyScalar(dist).add(target); camera.lookAt(target); ctl.update(); }
// 镜头：中心点、要装下的半高和半宽（米）。手的镜头跟着手走
const VIEWS = { full: { c: [0, .800, .01], h: .93, w: .40, yaw: -31, pitch: 6 }, upper: { c: [0, 1.230, .01], h: .42, w: .30, yaw: -31, pitch: 6 }, face: { c: [0, 1.425, .01], h: .235, w: .245, yaw: -31, pitch: 7 }, hand: { bone: 'handL', c: [.31, .80, .05], h: .125, w: .125, yaw: -62, pitch: 8 } };
let view = VIEWS[q.get('view')] ? q.get('view') : 'full'; const viewC = (v, o) => { const V = VIEWS[v]; if (V.bone && bones[V.bone] && body) { bones.md1L.getWorldPosition(o); return o; } o.fromArray(V.c); if (body && !shot) { o.x += follow.x; o.y += follow.y; o.z += follow.z; } return o; };
const barH = () => shot || !$('bar') ? 0 : $('bar').offsetHeight * .8;                      // 底下一排按钮占的高度：画面往上让
const fitDist = (v = view) => { const a = innerWidth / innerHeight, V = VIEWS[v], pad = innerWidth < 640 ? 1.06 : 1; return Math.max(V.h * innerHeight / Math.max(200, innerHeight - barH()), V.w * pad / a) / Math.tan(camera.fov * D2R / 2); };

const S = { expr: q.get('expr') || '', wind: num('wind', 0), look: !shot, rest: q.get('rest') === '1', light: num('light', -28), life: !shot, acts: [], t: 0, blink: 0, nextBlink: 2.2, hy: 0, hp: 0, ey: 0, ep: 0, mx: 0, my: 0, still: 9, away: 0, awayT: 4, ax: 0, ay: 0, gx: 0, gy: 0, saccT: 0, sx: 0, sy: 0 };
const pan = new THREE.Vector3(); let hair, cloth = [], body, wardrobe, seat, ground, follow = new THREE.Vector3(), H0 = new THREE.Vector3(0, .8, .036), camTo = null, bones = {}, meshes = [], morphs = {}, ready = false, face = null; const GZ = q.get('gaze'), GV = GZ && GZ !== 'cam' ? GZ.split(',').map(Number) : null;
const setMorph = (n, v) => { morphs[n] = v; for (const m of meshes) { const i = m.morphTargetDictionary[n]; if (i !== undefined) m.morphTargetInfluences[i] = v; } };

const load = async () => {
  const base = './models/', js = n => fetch(base + n + '.json').then(r => r.json()); const [g, J, RJ, CJ, , CB] = await Promise.all([loadFirelily(base + (low ? 'firelily_low.glb' : 'firelily.glb')), js('bones'), js('rig'), js('correctives').catch(() => ({})), toon.loadFace(base + 'face_shadow.bin'), js('cloth_bones').catch(() => null)]);
  loading(.6, '正在穿衣服…'); const root = g.scene; scene.add(root); bones.lift = root; H0.fromArray(RJ.bones.hips.head); root.traverse(o => { if (o.isMesh && o.morphTargetInfluences) meshes.push(o); }); for (const n in RJ.bones) bones[n] = root.getObjectByName(n);
  root.updateMatrixWorld(true); toon.apply(root, { head: bones.head }); toon.uniforms.uKneeY.value = RJ.bones.shinL.head[1]; if (root.userData.seam) toon.uniforms.uSeam.value = root.userData.seam; hair = createHair(root, J); if (CB) cloth = ['hips', 'chest'].map(parent => createHair(root, CB, { parent }));      // 裙摆跟骨盆，飘带和领后片跟胸
  wardrobe = await createWardrobe({ root, meshes, toon, low, base }).init(); await wardrobe.set(q.has('wear') ? q.get('wear').split(',').filter(Boolean) : undefined);
  loading(.85, '马上就好…'); await new Promise(r => setTimeout(r, 30)); body = createBody(root, RJ, CJ, setMorph); body.measure(wardrobe.bodies, await wardrobe.clothes());
  if (wardrobe.sets.length > 1) { $('wear').innerHTML = wardrobe.sets.map(x => `<option value="${x.id}">${x.label}</option>`).join(''); $('wearbox').hidden = false; $('wear').onchange = e => dress(wardrobe.sets.find(x => x.id === e.target.value).items); }
  seat = makeSeat(); scene.add(seat); toon.apply(seat); ground = makeGround(); scene.add(ground); body.onend = n => $('act').value = n;
  resize(); const a0 = ACTIONS[q.get('act')] ? q.get('act') : 'idle'; body.play(a0, true); body.seek(num('at', 0)); $('act').value = a0; const V = VIEWS[view]; S.fit = fitDist();
  const names = new Set(); for (const m of meshes) for (const k in m.morphTargetDictionary) names.add(k); face = createFace({ setMorph, toon, names }); if (!FACES[S.expr] && !names.has(S.expr)) S.expr = ''; $('expr').value = S.expr; ready = true; pose(0); scene.updateMatrixWorld(true); dressed(); hair.reset(); for (const c of cloth) c.reset(); viewC(view, target); setCam(num('yaw', V.yaw), num('pitch', V.pitch), num('dist', fitDist())); markView(); if (S.wind) setWind(S.wind); if (!shot) await toon.precompile(scene, camera).catch(e => console.warn('没能提前编译', e)); tick(0); window.fl.ready = true; loading(1);
};
const dressed = () => { const on = wardrobe.worn.some(n => /skirt|sailor/.test(n)); for (const c of cloth) { if (on && !c.on) c.reset(); c.on = on; } };      // 没穿水手服就不算裙摆
async function dress(L) { await wardrobe.set(L); dressed(); body.measure(wardrobe.bodies, await wardrobe.clothes()); if (seat) { const n = makeSeat(); n.visible = seat.visible; seat.removeFromParent(); seat = n; scene.add(seat); toon.apply(seat); } const w = wires?.[0]?.visible; if (wires) { for (const l of wires) l.removeFromParent(); wires = null; } if (w) wire(true); }
// 坐下用的小凳：圆角方块，平时不显示
function roundBox(w, h, d, r, name, x = 0, y = 0, z = 0) {      // 圆角方块，y 是底面高度
  const g = new THREE.BufferGeometry(), P = [], N = [], I = [], hx = w / 2, hz = d / 2, ring = [], m = 5, q = 4, prof = [];
  for (const [sx, sz, a0] of [[1, 1, 0], [-1, 1, 1], [-1, -1, 2], [1, -1, 3]]) for (let k = 0; k <= m; k++) { const a = (a0 + k / m) * Math.PI / 2; ring.push([sx * (hx - r) + r * Math.cos(a), sz * (hz - r) + r * Math.sin(a), Math.cos(a), Math.sin(a)]); }
  for (let k = 0; k <= q; k++) { const a = -Math.PI / 2 * (1 - k / q); prof.push([r + r * Math.sin(a), r * (1 - Math.cos(a)), a]); } for (let k = 0; k <= q; k++) { const a = Math.PI / 2 * k / q; prof.push([h - r + r * Math.sin(a), r * (1 - Math.cos(a)), a]); }
  const n = ring.length; prof.forEach(([yy, inset, a]) => ring.forEach(([px, pz, nx, nz]) => { P.push(px - nx * inset, yy, pz - nz * inset); N.push(nx * Math.cos(a), Math.sin(a), nz * Math.cos(a)); }));
  for (let j = 0; j < prof.length - 1; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + (i + 1) % n; I.push(a, a + n, b, b, a + n, b + n); } const t = (prof.length - 1) * n; for (let i = 1; i < n - 1; i++) I.push(t, t + i + 1, t + i, 0, i, i + 1);
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('_on', new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I); g.translate(x, y, z);
  return new THREE.Mesh(g, new THREE.MeshBasicMaterial({ name }));
}
function makeSeat() {      // 小长凳：软垫、木面、四条腿、两根横撑。总高、宽、深由身体量出来（SEAT）
  const { y: H, w, d } = SEAT, o = new THREE.Group(), pad = .040, top = .030, leg = .044, lx = w / 2 - .050, lz = d / 2 - .045, y1 = H - pad, y0 = y1 - top;
  o.add(roundBox(w - .012, pad, d - .012, .017, 'seatpad', 0, y1), roundBox(w, top, d, .008, 'seat', 0, y0));
  for (const sx of [-1, 1]) { for (const sz of [-1, 1]) o.add(roundBox(leg, y0 + .004, leg, .007, 'seat', sx * lx, 0, sz * lz)); o.add(roundBox(.022, .030, lz * 2 - leg + .01, .006, 'seat', sx * lx, .095)); }
  o.add(roundBox(lx * 2 - leg + .01, .036, .022, .006, 'seat', 0, y0 - .040, -lz), roundBox(lx * 2 - leg + .01, .036, .022, .006, 'seat', 0, y0 - .040, lz));
  o.position.z = SEAT.z; o.visible = false; return o;
}
// 脚下一块很淡的圆影子
function makeGround() {
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, uniforms: { uA: { value: .13 } }, vertexShader: 'varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;uniform float uA;void main(){float r=length(u);gl_FragColor=vec4(.42,.36,.36,uA*(1.-smoothstep(.12,1.,r)));}' });
  const o = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), m); o.scale.set(.78, 1, .62); o.position.y = .0005; o.renderOrder = -5; return o;
}
function resize() { renderer.setPixelRatio(dpr); renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; const o = barH() / 2; if (o) camera.setViewOffset(innerWidth, innerHeight, 0, o, innerWidth, innerHeight); camera.updateProjectionMatrix(); toon.setSize(); }
addEventListener('resize', () => { const f0 = ctl.getDistance() / (S.fit || fitDist()); resize(); S.fit = fitDist(); camTo = null; if (ready && !shot) { camera.position.sub(ctl.target).setLength(clamp(f0 * S.fit, ctl.minDistance, ctl.maxDistance)).add(ctl.target); } });
S.fit = 1;
const markView = () => { for (const v in VIEWS) $('v_' + v).setAttribute('aria-pressed', v === view); };
function setView(v) {                                                       // 镜头平滑移过去，方向不变；点手时转到看得见手的一侧
  view = v; pan.set(0, 0, 0); markView(); S.fit = fitDist(); camTo = { t: 0, c0: ctl.target.clone(), d0: ctl.getDistance() }; }

// 头部动作：每个动作是一条随时间的角度曲线（度）
const ACT = {
  turn: { d: 2.6, f: t => { const k = t < .32 ? smooth(t / .32) : t < 1.0 ? 1 : t < 1.42 ? 1 - 2 * smooth((t - 1.0) / .42) : t < 2.05 ? -1 : -1 + smooth((t - 2.05) / .55); return [k * 42, 0, k * -3]; } },
  nod: { d: 1.9, f: t => { const e = Math.sin(Math.min(1, t / 1.9) * Math.PI); return [0, (Math.sin(t * 6.6 - 1.57) * .5 + .5) * 22 * Math.min(1, e * 1.6), 0]; } },
  shake: { d: 1.9, f: t => { const e = Math.min(1, t / .12) * (t > 1.3 ? 1 - smooth(Math.min(1, (t - 1.3) / .6)) : 1); return [Math.sin(t * 13.2) * 30 * e, 3 * e, Math.sin(t * 13.2 + .7) * 5 * e]; } },
};
const act = n => { S.acts = S.acts.filter(a => a.n !== n); S.acts.push({ n, t: 0 }); };
const setWind = v => { S.wind = v; for (const h of [hair, ...cloth]) h?.setWind(new THREE.Vector3(1, .06, -.35), v); $('wind').setAttribute('aria-pressed', v > 0); };

function pose(dt) {
  S.t += dt; let yaw = 0, pit = 0, rol = 0;
  for (const a of S.acts) { a.t += dt; const f = ACT[a.n]; if (a.t < f.d) { const r = f.f(a.t); yaw += r[0]; pit += r[1]; rol += r[2]; } } S.acts = S.acts.filter(a => a.t < ACT[a.n].d); yaw = clamp(yaw, -50, 50);
  if (S.life) { pit += Math.sin(S.t * .37) * .5; yaw += Math.sin(S.t * .29 + 1) * .9; rol += Math.sin(S.t * .23) * .5; }
  // 「看着我」打开时看人（默认开）：鼠标在动就跟鼠标，停了三秒就看着镜头，隔几秒往旁边瞟一下再回来。眼先到、头慢慢跟
  S.still += dt; const now_ = body.act, you = S.look && (S.still > 3 || now_.gaze === 'you'), ahead = now_.gaze === 'ahead'; if (you) S.mx = damp(S.mx, 0, 2, dt), S.my = damp(S.my, 0, 2, dt);
  let ty = 0, tp = 0; if (S.look && !ahead) { const cy = Math.atan2(camera.position.x - ctl.target.x, camera.position.z - ctl.target.z) / D2R, f = clamp(1 - (Math.abs(cy) - 60) / 40, 0, 1); ty = clamp(cy * .55 + S.mx * 30, -48, 48) * f; tp = clamp(-S.my * 16 - 1, -15, 15) * f; }
  S.hy = damp(S.hy, ty * .5, 2.2, dt); S.hp = damp(S.hp, tp * .5, 2.2, dt); S.ey = damp(S.ey, ty - S.hy, 9, dt); S.ep = damp(S.ep, tp - S.hp, 9, dt); yaw += S.hy; pit += S.hp;
  toon.uniforms.uKnee.value.fromArray(body.out.knee);
  // 头、脖子、胸、腰按比例分担
  const sh = k => [pit * k[0], yaw * k[1], rol * k[2]]; const P = S.rest ? (body.rest(), null) : body.update(dt, { hd: sh([.62, .54, .62]), nk: sh([.28, .26, .28]), ch: sh([.07, .13, .07]), sp: sh([.03, .07, .03]) });
  if (S.rest) { bones.head.rotation.set(pit * .7 * D2R, yaw * .7 * D2R, rol * .7 * D2R, 'YXZ'); bones.neck.rotation.set(pit * .3 * D2R, yaw * .3 * D2R, rol * .3 * D2R, 'YXZ'); }
  const st = P ? P.seat : 0; seat.visible = st > 0; S.seat = damp(S.seat || 0, st, 9, dt); if (shot && !dt) S.seat = st; seat.scale.setScalar(Math.max(.001, st ? S.seat : 0)); if (S.seat > .02 && !st) { seat.visible = true; seat.scale.setScalar(S.seat); }
  { const w = sitWeights(bones, H0.y, st > 0 || S.seat > .02); for (const k of ['half', 'lean', 'rise', 'sit']) setMorph(k, w[k]); cloth[0]?.setSit(w.on); if (toon.materials.skirt) toon.materials.skirt.uniforms.uPnMix.value = w.on; toon.uniforms.uSitBack.value = cloth[0]?.on ? w.on : 0; }      // 坐下时裙子和短裤的形变，只看骨盆降了多少、大腿抬了多少
  cloth[0]?.setFloor(st > 0 ? { y: SEAT.y, x0: -SEAT.w / 2, x1: SEAT.w / 2, z0: SEAT.z - SEAT.d / 2, z1: SEAT.z + SEAT.d / 2 } : null);      // 裙摆铺在凳面上
  bones.lift.position.y = damp(bones.lift.position.y, wardrobe.lift, 9, dt); if (shot && !dt) bones.lift.position.y = wardrobe.lift; seat.scale.y *= (SEAT.y + wardrobe.lift) / SEAT.y;      // 鞋底厚度：人抬高，凳子跟着高
  const hp = bones.hips.position; ground.position.x = hp.x * .6; ground.position.z = .02 + (hp.z - H0.z) * .55; ground.scale.set(.78, 1, .62 + Math.abs(hp.z - H0.z) * .8);
  if (S.life) { S.saccT -= dt; if (S.saccT < 0) { S.saccT = .8 + Math.random() * 2.6; S.sx = (Math.random() - .5) * 3; S.sy = (Math.random() - .5) * 2; } }
  // 视线、表情、眨眼都交给 face.js
  if (GV) face.look(GV[0], GV[1]); else if (GZ === 'cam' || S.cam) face.lookDir(toon.uniforms.uCh.value); else {
    let x = (S.ey + (S.life ? S.sx : 0)) / 30, y = -(S.ep + (S.life ? S.sy : 0)) / 20;
    if (you) {                                                              // 真的对上镜头；镜头在侧后方就不硬看
      const c = toon.uniforms.uCh.value, az = Math.atan2(c.x, c.z), k = 1 - THREE.MathUtils.smoothstep(Math.abs(az), .95, 1.35); S.awayT -= dt; if (S.life && S.awayT < 0) { if (S.away) { S.away = 0; S.awayT = 3.5 + Math.random() * 4; } else { S.away = 1; S.awayT = .6 + Math.random() * .9; S.ax = (Math.random() < .5 ? -1 : 1) * (.35 + Math.random() * .3); S.ay = -.25 + Math.random() * .45; } }
      const vx = clamp(az, -1, 1), vy = clamp(Math.asin(clamp(c.y, -1, 1)) / .6, -1, 1), a = S.away && now_.gaze !== 'you' ? 1 : 0; x = (vx + a * S.ax) * k + (S.life ? S.sx / 60 : 0); y = (vy * (1 - a) + a * S.ay) * k + (S.life ? S.sy / 50 : 0);
    } else if (ahead) { x = S.life ? S.sx / 40 : 0; y = 0; }
    S.gx = damp(S.gx, x, shot && !dt ? 1e3 : 16, dt || 1); S.gy = damp(S.gy, y, shot && !dt ? 1e3 : 16, dt || 1); face.look(clamp(S.gx, -1, 1), clamp(S.gy, -1, 1));
  }
  const af = now_.face, want = S.expr || (typeof af === 'function' ? af(body.time) : af) || ''; if (face.name !== want && face.name !== '*') face.set(want);      // 没选表情时，表情跟着动作走
  body.talk(S.talk ? 1 : 0);
  let bl = num('blink', 0); if (S.life) { S.nextBlink -= dt; if (S.nextBlink < 0) { S.blink = .001; S.nextBlink = Math.random() < .18 ? .34 : 2 + Math.random() * 4.2; } if (S.blink > 0) { S.blink += dt; const t = S.blink; bl = t < .08 ? smooth(t / .08) : t < .12 ? 1 : t < .30 ? 1 - smooth((t - .12) / .18) : 0; if (t >= .30) S.blink = 0; } }      // 合得快、睁得慢
  face.blink(Math.max(bl, P ? P.eyes : 0));
  if (S.talk) { S.talkT = (S.talkT ?? 0) - dt; if (S.talkT <= 0) { const V = ['small', 'big', 'round', 'flat', 'small', 'sil', 'flat', 'small'], n = V[Math.random() * V.length | 0]; face.say(n, n === 'big' ? .45 + Math.random() * .35 : .6 + Math.random() * .4); S.talkT = .09 + Math.random() * .1; } }
  face.update(dt, shot);
}
const L = new THREE.Vector3(), LF = new THREE.Vector3();
function light() { const v = camera.position, c = Math.atan2(v.x - ctl.target.x, v.z - ctl.target.z) / D2R, k = THREE.MathUtils.smoothstep(Math.abs(c), 25, 110), a = (S.light * (1 + .55 * k) + c * k) * D2R, e = 36 * D2R;      // 正面到半侧灯不动；再往侧后转，灯的水平方向跟着镜头走，背后也以亮面为主
  const f = S.light * D2R; LF.set(Math.sin(f) * Math.cos(e), Math.sin(e), Math.cos(f) * Math.cos(e));      // 脸的灯固定不动，鼻影和脸影不随镜头挪
  L.set(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)); toon.setLight(L, LF); }
const C1 = new THREE.Vector3(), F1 = new THREE.Vector3();
function track(dt) {                                                       // 镜头跟着人：坐下时降下去，手的镜头跟手
  F1.copy(bones.hips.position); F1.x = 0; F1.z = (F1.z - H0.z) * .8; F1.y = Math.min(0, F1.y - H0.y + .03) * (view === 'full' ? .45 : 1) + (view === 'hand' ? 0 : (body.pose?.up || 0) * (view === 'full' ? 1 : 1.6)); follow.set(damp(follow.x, F1.x, 5, dt), damp(follow.y, F1.y, 5, dt), damp(follow.z, F1.z, 5, dt)); viewC(view, C1); C1.add(pan); const old = ctl.target;
  let nx = C1; if (camTo) { camTo.t = Math.min(1, camTo.t + dt / .7); const k = smooth(camTo.t), d = camTo.d0 + (S.fit - camTo.d0) * k; nx = camTo.c0.clone().lerp(C1, k); const v = camera.position.clone().sub(old).setLength(d); if (camTo.a) { const A = camTo.a, yy = A[0] + A[2] * k, pp = A[1] + A[3] * k; v.set(Math.sin(yy) * Math.cos(pp), Math.sin(pp), Math.cos(yy) * Math.cos(pp)).multiplyScalar(d); } camera.position.copy(nx).add(v); ctl.target.copy(nx); if (camTo.t >= 1) camTo = null; return; }
  if (view === 'hand') nx = old.clone().lerp(C1, 1 - Math.exp(-10 * dt)); camera.position.add(nx).sub(old); old.copy(nx);
}
function tick(dt) { pose(dt); if (!shot) { track(dt); polar = damp(polar, maxPolar(ctl.getDistance(), ctl.target.y), 9, dt); ctl.maxPolarAngle = polar; } hair.update(dt); for (const c of cloth) if (c.on) c.update(dt); light(); toon.render(scene, camera); }

// 线框：在成品上叠一层细线
let wires = null; function wire(on) {
  if (on && !wires) { wires = []; const src = []; scene.traverse(o => { if (o.isSkinnedMesh && !o.userData.layer && o.visible) src.push(o); }); for (const m of src) { const g = m.geometry; const l = new THREE.SkinnedMesh(g, new THREE.MeshBasicMaterial({ color: 0x3b5d8f, wireframe: true, transparent: true, opacity: .55, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -1 })); l.bind(m.skeleton, m.bindMatrix); l.morphTargetInfluences = m.morphTargetInfluences; l.morphTargetDictionary = m.morphTargetDictionary; l.frustumCulled = false; l.renderOrder = 30; l.userData.layer = true; m.parent.add(l); wires.push(l); } }
  if (wires) for (const l of wires) l.visible = on; $('wire').setAttribute('aria-pressed', on);
}
const tog = (id, f) => $(id).onclick = () => { const v = $(id).getAttribute('aria-pressed') !== 'true'; $(id).setAttribute('aria-pressed', v); f(v); };
for (const n of ['turn', 'nod', 'shake']) $(n).onclick = () => act(n);
// 中键（或右键、双指）拖动平移：记成相对镜头中心的偏移，人走动时照样跟着
const PT = new THREE.Vector3(); function ctlStep(dt) { PT.copy(ctl.target); ctl.update(dt); pan.add(PT.subVectors(ctl.target, PT)); const c = VIEWS[view].c; pan.set(clamp(pan.x, -.9, .9), clamp(pan.y, .25 - c[1], 1.75 - c[1]), clamp(pan.z, -.9, .9)); }
// 复位：回到当前镜头（全身、上半身、脸、手）的默认位置、角度和远近
function resetCam() { const V = VIEWS[view], v = camera.position.clone().sub(ctl.target), y0 = Math.atan2(v.x, v.z), p0 = Math.asin(clamp(v.y / v.length(), -1, 1)), dy = -V.yaw * D2R - y0; setView(view); if ($('spin').getAttribute('aria-pressed') === 'true') $('spin').click(); camTo.a = [y0, p0, Math.atan2(Math.sin(dy), Math.cos(dy)), V.pitch * D2R - p0]; }
$('reset').onclick = resetCam; renderer.domElement.addEventListener('mousedown', e => { if (e.button === 1) e.preventDefault(); });
tog('wind', v => setWind(v ? 1 : 0)); tog('look', v => S.look = v); tog('spin', v => ctl.autoRotate = v); tog('wire', wire);
for (const v in VIEWS) $('v_' + v).onclick = () => setView(v); $('act').onchange = e => body.play(e.target.value); $('more').onclick = () => { const v = document.body.classList.toggle('more'); $('more').setAttribute('aria-expanded', v); dispatchEvent(new Event('resize')); };
$('expr').innerHTML = Object.entries(FACES).map(([k, f]) => `<option value="${k}">${f.label}</option>`).join('') + '<option value="e_closed">闭眼</option>'; $('expr').onchange = e => { S.expr = e.target.value; if (face.name === '*') face.set(S.expr); }; tog('talk', v => { S.talk = v; if (!v) face.say(null); }); $('light').value = S.light; $('light').oninput = e => S.light = +e.target.value;
addEventListener('pointermove', e => { S.mx = e.clientX / innerWidth * 2 - 1; S.my = 1 - e.clientY / innerHeight * 2; S.still = 0; }); document.addEventListener('pointerleave', () => { S.mx = S.my = 0; });

// 画质自适应：连续偏慢就降像素倍数，不改模型
let last = 0, slow = 0, stat = { cpu: 0 }; const loop = now => {
  const raw = last ? (now - last) / 1000 : 0; last = now; if (ready) { const t = performance.now(); tick(raw > .25 ? raw : Math.min(raw, .1)); ctlStep(raw > .1 ? .016 : raw); stat.cpu += (performance.now() - t - stat.cpu) * .05;
    if (!q.has('dpr') && raw > .024 && raw < .2) { if (++slow > 45 && dpr > 1) { dpr = Math.max(1, dpr - .5); slow = 0; resize(); } } else if (raw < .2) slow = Math.max(0, slow - 1); }
  requestAnimationFrame(loop);
};
window.fl = { THREE, S, scene, camera, renderer, toon, ctl, bones, get hair() { return hair; }, get cloth() { return cloth; }, get body() { return body; }, get wardrobe() { return wardrobe; }, get seat() { return seat; }, get face() { return face; }, FACES, setView, dress, viewC, SIT, get walkSpeed() { return body.walkSpeed; }, get walkT() { return body.walkT; }, VIEWS, ACTIONS, get meshes() { return meshes; }, act, setWind, setCam, setMorph, tick, wire, fitDist, stat, low, ready: false, damp };
load().then(() => { if (!shot) requestAnimationFrame(loop); }).catch(e => { console.error(e); fail('模型没有载入。请用启动命令打开页面，不要直接双击 index.html。'); });
