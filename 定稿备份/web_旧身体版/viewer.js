// 看模型的页面：镜头、按钮、一点活气。渲染在 toon.js，身体动作在 motion.js，头发物理在 hair.js
// URL 参数：yaw pitch（镜头角度，度；yaw 负 = 看到她的左侧）expr=e_open… shot=1（截图模式，时间由外部推进）wind=0..1 light=度 low=1 dpr= dist= view=full|upper|face|hand act=idle|walk|… at=秒 rest=1（A 字静止姿势） wear=basetop,baseshorts（穿哪几件，空 = 不穿，身体也就不显示）
import * as THREE from 'three';
import { OrbitControls } from './vendor/jsm/controls/OrbitControls.js';
import { createToon } from './toon.js';
import { createHair } from './hair.js';
import { createBody, ACTIONS, SEAT, SIT } from './motion.js';
import { loadFirelily } from './load.js';
import { createWardrobe } from './wear.js';

const q = new URLSearchParams(location.search), num = (k, d) => q.has(k) && q.get(k) !== '' && isFinite(+q.get(k)) ? +q.get(k) : d, $ = id => document.getElementById(id);
const shot = q.get('shot') === '1', coarse = matchMedia('(pointer:coarse)').matches, low = q.has('low') ? q.get('low') === '1' : coarse && Math.min(screen.width, screen.height) < 820;
if (shot) document.body.classList.add('shot');
const fail = t => { $('err').style.display = 'grid'; $('err').textContent = t; };
const D2R = Math.PI / 180, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), smooth = t => t * t * (3 - 2 * t);

let renderer; try { renderer = new THREE.WebGLRenderer({ canvas: $('c'), antialias: true, stencil: true, preserveDrawingBuffer: shot, powerPreference: 'high-performance' }); } catch (e) { fail('这个浏览器没有打开 WebGL，看不了模型。'); throw e; }
renderer.toneMapping = THREE.NoToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.autoClear = true;
let dpr = num('dpr', low ? Math.min(devicePixelRatio, 2) : Math.max(devicePixelRatio, 2)); renderer.setPixelRatio(dpr);
const BG = new THREE.Color().setStyle('#F4F3F1'); renderer.setClearColor(BG, 1);
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(18, 1, .2, 24), target = new THREE.Vector3(0, 1.425, .01);
const toon = createToon(renderer, { preScale: low ? .75 : 1, instant: shot });
const ctl = new OrbitControls(camera, renderer.domElement);
ctl.enableDamping = true; ctl.dampingFactor = .09; ctl.enablePan = false; ctl.minDistance = .45; ctl.maxDistance = 14; ctl.minPolarAngle = .35; ctl.maxPolarAngle = 2.3; ctl.rotateSpeed = .8; ctl.autoRotateSpeed = 3.2;
function setCam(yaw, pitch, dist) { const y = -yaw * D2R, p = pitch * D2R; ctl.target.copy(target); camera.position.set(Math.sin(y) * Math.cos(p), Math.sin(p), Math.cos(y) * Math.cos(p)).multiplyScalar(dist).add(target); camera.lookAt(target); ctl.update(); }
// 镜头：中心点、要装下的半高和半宽（米）。手的镜头跟着手走
const VIEWS = { full: { c: [0, .800, .01], h: .93, w: .40, yaw: -31, pitch: 6 }, upper: { c: [0, 1.230, .01], h: .42, w: .30, yaw: -31, pitch: 6 }, face: { c: [0, 1.425, .01], h: .235, w: .245, yaw: -31, pitch: 7 }, hand: { bone: 'handL', c: [.31, .80, .05], h: .125, w: .125, yaw: -62, pitch: 8 } };
let view = VIEWS[q.get('view')] ? q.get('view') : 'full'; const viewC = (v, o) => { const V = VIEWS[v]; if (V.bone && bones[V.bone] && body) { bones.md1L.getWorldPosition(o); return o; } o.fromArray(V.c); if (body && !shot) { o.x += follow.x; o.y += follow.y; o.z += follow.z; } return o; };
const barH = () => shot || !$('bar') ? 0 : $('bar').offsetHeight * .8;                      // 底下一排按钮占的高度：画面往上让
const fitDist = (v = view) => { const a = innerWidth / innerHeight, V = VIEWS[v], pad = innerWidth < 640 ? 1.06 : 1; return Math.max(V.h * innerHeight / Math.max(200, innerHeight - barH()), V.w * pad / a) / Math.tan(camera.fov * D2R / 2); };

const S = { expr: q.get('expr') || '', wind: num('wind', 0), look: !shot, rest: q.get('rest') === '1', light: num('light', -28), life: !shot, acts: [], t: 0, blink: 0, nextBlink: 2.2, hy: 0, hp: 0, ey: 0, ep: 0, mx: 0, my: 0, saccT: 0, sx: 0, sy: 0 };
let hair, body, wardrobe, seat, ground, follow = new THREE.Vector3(), H0 = new THREE.Vector3(0, .8, .036), camTo = null, bones = {}, meshes = [], morphs = {}, ready = false; const w = { e_open: 0, e_quarter: 0, e_closed: 0, e_smile: 0 };
const setMorph = (n, v) => { morphs[n] = v; for (const m of meshes) { const i = m.morphTargetDictionary[n]; if (i !== undefined) m.morphTargetInfluences[i] = v; } };

const load = async () => {
  const base = './models/', js = n => fetch(base + n + '.json').then(r => r.json()); const [g, J, RJ, CJ] = await Promise.all([loadFirelily(base + (low ? 'firelily_low.glb' : 'firelily.glb')), js('bones'), js('rig'), js('correctives').catch(() => ({})), toon.loadFace(base + 'face_shadow.bin')]);
  const root = g.scene; scene.add(root); H0.fromArray(RJ.bones.hips.head); root.traverse(o => { if (o.isMesh && o.morphTargetInfluences) meshes.push(o); }); for (const n in RJ.bones) bones[n] = root.getObjectByName(n);
  root.updateMatrixWorld(true); toon.apply(root, { head: bones.head }); toon.uniforms.uKneeY.value = RJ.bones.shinL.head[1]; hair = createHair(root, J);
  wardrobe = await createWardrobe({ root, meshes, toon, low, base }).init(); await wardrobe.set(q.has('wear') ? q.get('wear').split(',').filter(Boolean) : undefined);
  body = createBody(root, RJ, CJ, setMorph); body.measure(wardrobe.bodies, await wardrobe.clothes());
  seat = makeSeat(); scene.add(seat); toon.apply(seat); ground = makeGround(); scene.add(ground); body.onend = n => $('act').value = n;
  resize(); const a0 = ACTIONS[q.get('act')] ? q.get('act') : 'idle'; body.play(a0, true); body.seek(num('at', 0)); $('act').value = a0; const V = VIEWS[view]; S.fit = fitDist();
  if (S.expr && !(S.expr in w)) S.expr = ''; if (S.expr) w[S.expr] = 1; $('expr').value = S.expr; ready = true; pose(0); scene.updateMatrixWorld(true); hair.reset(); viewC(view, target); setCam(num('yaw', V.yaw), num('pitch', V.pitch), num('dist', fitDist())); markView(); if (S.wind) setWind(S.wind); tick(0); window.fl.ready = true;
};
// 坐下用的小凳：圆角方块，平时不显示
function makeSeat() {
  const g = new THREE.BufferGeometry(), P = [], N = [], I = [], r = .022, h = SEAT.y, hx = SEAT.w / 2, hz = SEAT.d / 2, ring = []; const m = 6;
  for (const [sx, sz, a0] of [[1, 1, 0], [-1, 1, 1], [-1, -1, 2], [1, -1, 3]]) for (let k = 0; k <= m; k++) { const a = (a0 + k / m) * Math.PI / 2; ring.push([sx * (hx - r) + r * Math.cos(a), sz * (hz - r) + r * Math.sin(a), Math.cos(a), Math.sin(a)]); }
  const n = ring.length, prof = [[0, 0, 0], [h - r, 0, 0]]; for (let k = 1; k <= 4; k++) { const a = k / 4 * Math.PI / 2; prof.push([h - r + r * Math.sin(a), r * (1 - Math.cos(a)), a]); }
  prof.forEach(([y, inset, a]) => ring.forEach(([x, z, nx, nz]) => { P.push(x - nx * inset, y, z - nz * inset); N.push(nx * Math.cos(a), Math.sin(a), nz * Math.cos(a)); }));
  for (let j = 0; j < prof.length - 1; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + (i + 1) % n; I.push(a, a + n, b, b, a + n, b + n); } const t = (prof.length - 1) * n; for (let i = 1; i < n - 1; i++) I.push(t, t + i + 1, t + i);
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('_on', new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I);
  const o = new THREE.Group(), M = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ name: 'seat' })); o.add(M); o.position.z = SEAT.z; o.visible = false; return o;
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
  view = v; markView(); S.fit = fitDist(); camTo = { t: 0, c0: ctl.target.clone(), d0: ctl.getDistance() }; }

// 头部动作：每个动作是一条随时间的角度曲线（度）
const ACT = {
  turn: { d: 2.6, f: t => { const k = t < .32 ? smooth(t / .32) : t < 1.0 ? 1 : t < 1.42 ? 1 - 2 * smooth((t - 1.0) / .42) : t < 2.05 ? -1 : -1 + smooth((t - 2.05) / .55); return [k * 42, 0, k * -3]; } },
  nod: { d: 1.9, f: t => { const e = Math.sin(Math.min(1, t / 1.9) * Math.PI); return [0, (Math.sin(t * 6.6 - 1.57) * .5 + .5) * 22 * Math.min(1, e * 1.6), 0]; } },
  shake: { d: 1.9, f: t => { const e = Math.min(1, t / .12) * (t > 1.3 ? 1 - smooth(Math.min(1, (t - 1.3) / .6)) : 1); return [Math.sin(t * 13.2) * 30 * e, 3 * e, Math.sin(t * 13.2 + .7) * 5 * e]; } },
};
const act = n => { S.acts = S.acts.filter(a => a.n !== n); S.acts.push({ n, t: 0 }); };
const setWind = v => { S.wind = v; hair && hair.setWind(new THREE.Vector3(1, .06, -.35), v); $('wind').setAttribute('aria-pressed', v > 0); };

function pose(dt) {
  S.t += dt; let yaw = 0, pit = 0, rol = 0;
  for (const a of S.acts) { a.t += dt; const f = ACT[a.n]; if (a.t < f.d) { const r = f.f(a.t); yaw += r[0]; pit += r[1]; rol += r[2]; } } S.acts = S.acts.filter(a => a.t < ACT[a.n].d); yaw = clamp(yaw, -50, 50);
  if (S.life) { pit += Math.sin(S.t * .37) * .5; yaw += Math.sin(S.t * .29 + 1) * .9; rol += Math.sin(S.t * .23) * .5; }
  // 看向鼠标：眼先到、头慢慢跟；相对镜头的方向
  let ty = 0, tp = 0; if (S.look) { const cy = Math.atan2(camera.position.x - ctl.target.x, camera.position.z - ctl.target.z) / D2R, f = clamp(1 - (Math.abs(cy) - 60) / 40, 0, 1); ty = clamp(cy * .55 + S.mx * 30, -48, 48) * f; tp = clamp(-S.my * 16 - 1, -15, 15) * f; }
  S.hy = damp(S.hy, ty * .5, 2.2, dt); S.hp = damp(S.hp, tp * .5, 2.2, dt); S.ey = damp(S.ey, ty - S.hy, 9, dt); S.ep = damp(S.ep, tp - S.hp, 9, dt); yaw += S.hy; pit += S.hp;
  toon.uniforms.uKnee.value.fromArray(body.out.knee);
  // 头、脖子、胸、腰按比例分担
  const sh = k => [pit * k[0], yaw * k[1], rol * k[2]]; const P = S.rest ? (body.rest(), null) : body.update(dt, { hd: sh([.62, .54, .62]), nk: sh([.28, .26, .28]), ch: sh([.07, .13, .07]), sp: sh([.03, .07, .03]) });
  if (S.rest) { bones.head.rotation.set(pit * .7 * D2R, yaw * .7 * D2R, rol * .7 * D2R, 'YXZ'); bones.neck.rotation.set(pit * .3 * D2R, yaw * .3 * D2R, rol * .3 * D2R, 'YXZ'); }
  const st = P ? P.seat : 0; seat.visible = st > 0; S.seat = damp(S.seat || 0, st, 9, dt); if (shot && !dt) S.seat = st; seat.scale.setScalar(Math.max(.001, st ? S.seat : 0)); if (S.seat > .02 && !st) { seat.visible = true; seat.scale.setScalar(S.seat); }
  const hp = bones.hips.position; ground.position.x = hp.x * .6; ground.position.z = .02 + (hp.z - H0.z) * .55; ground.scale.set(.78, 1, .62 + Math.abs(hp.z - H0.z) * .8);
  if (S.life) { S.saccT -= dt; if (S.saccT < 0) { S.saccT = .8 + Math.random() * 2.6; S.sx = (Math.random() - .5) * 3; S.sy = (Math.random() - .5) * 2; } }
  const gx = clamp((S.ey + (S.life ? S.sx : 0)) / 26, -1, 1), gy = clamp((S.ep + (S.life ? S.sy : 0)) / 18, -1, 1);
  setMorph('g_left', Math.max(0, gx)); setMorph('g_right', Math.max(0, -gx)); setMorph('g_down', Math.max(0, gy)); setMorph('g_up', Math.max(0, -gy));
  // 表情过渡和眨眼
  for (const k in w) w[k] = shot ? +(k === S.expr) : damp(w[k], +(k === S.expr), 14, dt);
  let bl = 0; if (S.life) { S.nextBlink -= dt; if (S.nextBlink < 0) { S.blink = .001; S.nextBlink = Math.random() < .18 ? .32 : 2 + Math.random() * 4.2; } if (S.blink > 0) { S.blink += dt; const t = S.blink; bl = t < .07 ? t / .07 : t < .11 ? 1 : t < .25 ? 1 - smooth((t - .11) / .14) : 0; if (t >= .25) S.blink = 0; } }
  const ec = P ? P.eyes : 0; bl = Math.max(bl, ec); const open = 1 - bl * (1 - w.e_closed - w.e_smile); for (const k in w) setMorph(k, w[k] * (k === 'e_smile' || k === 'e_closed' ? 1 : open)); setMorph('e_closed', clamp(w.e_closed + (1 - open), 0, 1));
}
const L = new THREE.Vector3();
function light() { const a = S.light * D2R, e = 36 * D2R;            // 灯固定在场景里，不跟镜头
  L.set(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)); toon.setLight(L); }
const C1 = new THREE.Vector3(), F1 = new THREE.Vector3();
function track(dt) {                                                       // 镜头跟着人：坐下时降下去，手的镜头跟手
  F1.copy(bones.hips.position); F1.x = 0; F1.z = (F1.z - H0.z) * .8; F1.y = Math.min(0, F1.y - H0.y + .03) * (view === 'full' ? .45 : 1) + (view === 'hand' ? 0 : (body.pose?.up || 0) * (view === 'full' ? 1 : 1.6)); follow.set(damp(follow.x, F1.x, 5, dt), damp(follow.y, F1.y, 5, dt), damp(follow.z, F1.z, 5, dt)); viewC(view, C1); const old = ctl.target;
  let nx = C1; if (camTo) { camTo.t = Math.min(1, camTo.t + dt / .7); const k = smooth(camTo.t), d = camTo.d0 + (S.fit - camTo.d0) * k; nx = camTo.c0.clone().lerp(C1, k); const v = camera.position.clone().sub(old).setLength(d); camera.position.copy(nx).add(v); ctl.target.copy(nx); if (camTo.t >= 1) camTo = null; return; }
  if (view === 'hand') nx = old.clone().lerp(C1, 1 - Math.exp(-10 * dt)); camera.position.add(nx).sub(old); old.copy(nx);
}
function tick(dt) { pose(dt); if (!shot) track(dt); hair.update(dt); light(); toon.render(scene, camera); }

// 线框：在成品上叠一层细线
let wires = null; function wire(on) {
  if (on && !wires) { wires = []; const src = []; scene.traverse(o => { if (o.isSkinnedMesh && !o.userData.layer && o.visible) src.push(o); }); for (const m of src) { const g = m.geometry; const l = new THREE.SkinnedMesh(g, new THREE.MeshBasicMaterial({ color: 0x3b5d8f, wireframe: true, transparent: true, opacity: .55, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -1 })); l.bind(m.skeleton, m.bindMatrix); l.morphTargetInfluences = m.morphTargetInfluences; l.morphTargetDictionary = m.morphTargetDictionary; l.frustumCulled = false; l.renderOrder = 30; l.userData.layer = true; m.parent.add(l); wires.push(l); } }
  if (wires) for (const l of wires) l.visible = on; $('wire').setAttribute('aria-pressed', on);
}
const tog = (id, f) => $(id).onclick = () => { const v = $(id).getAttribute('aria-pressed') !== 'true'; $(id).setAttribute('aria-pressed', v); f(v); };
for (const n of ['turn', 'nod', 'shake']) $(n).onclick = () => act(n);
tog('wind', v => setWind(v ? 1 : 0)); tog('look', v => S.look = v); tog('spin', v => ctl.autoRotate = v); tog('wire', wire);
for (const v in VIEWS) $('v_' + v).onclick = () => setView(v); $('act').onchange = e => body.play(e.target.value); $('more').onclick = () => { const v = document.body.classList.toggle('more'); $('more').setAttribute('aria-expanded', v); dispatchEvent(new Event('resize')); };
$('expr').onchange = e => S.expr = e.target.value; $('light').value = S.light; $('light').oninput = e => S.light = +e.target.value;
addEventListener('pointermove', e => { S.mx = e.clientX / innerWidth * 2 - 1; S.my = 1 - e.clientY / innerHeight * 2; }); document.addEventListener('pointerleave', () => { S.mx = S.my = 0; });

// 画质自适应：连续偏慢就降像素倍数，不改模型
let last = 0, slow = 0, stat = { cpu: 0 }; const loop = now => {
  const raw = last ? (now - last) / 1000 : 0; last = now; if (ready) { const t = performance.now(); tick(raw > .25 ? raw : Math.min(raw, .1)); ctl.update(raw > .1 ? .016 : raw); stat.cpu += (performance.now() - t - stat.cpu) * .05;
    if (!q.has('dpr') && raw > .024 && raw < .2) { if (++slow > 45 && dpr > 1) { dpr = Math.max(1, dpr - .5); slow = 0; resize(); } } else if (raw < .2) slow = Math.max(0, slow - 1); }
  requestAnimationFrame(loop);
};
window.fl = { THREE, S, scene, camera, renderer, toon, ctl, bones, get hair() { return hair; }, get body() { return body; }, get wardrobe() { return wardrobe; }, get seat() { return seat; }, setView, viewC, SIT, get walkSpeed() { return body.walkSpeed; }, get walkT() { return body.walkT; }, VIEWS, ACTIONS, get meshes() { return meshes; }, act, setWind, setCam, setMorph, tick, wire, fitDist, stat, low, ready: false, damp };
load().then(() => { if (!shot) requestAnimationFrame(loop); }).catch(e => { console.error(e); fail('模型没有载入。请用启动命令打开页面，不要直接双击 index.html。'); });
