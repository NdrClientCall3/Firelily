// 身体动作：每个动作是一段随时间的姿势参数（角度、脚的位置、手的目标），再由这里解成骨骼旋转。
// 用法：const body = createBody(root, rigJson, correctivesJson, setMorph); body.play('walk'); 每帧 body.update(dt, 附加角度)
// 换身体不用改：手腕目标以肩关节为原点、臂长为单位，骨盆和脚的位移按腿长缩放，膝盖伸直的程度按新腿的余量自动补，坐姿尺寸现量。
// 角度都是度，相对静止姿势；x 正 = 她的左边，y 上，z 前。俯仰正 = 往前倾。左右对称的量都按左边写，右边自动镜像。
import * as THREE from 'three';
const V3 = THREE.Vector3, Qt = THREE.Quaternion, R = Math.PI / 180;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), S = (x, a = 0, b = 1) => { const t = clamp((x - a) / (b - a)); return t * t * t * (t * (6 * t - 15) + 10); }, lerp = (a, b, t) => a + (b - a) * t, TAU = Math.PI * 2, sin = x => Math.sin(x * TAU), cos = x => Math.cos(x * TAU);
const X = new V3(1, 0, 0), Y = new V3(0, 1, 0), Z = new V3(0, 0, 1);
const aq = (a, d) => new Qt().setFromAxisAngle(a, d * R), eul = (p, y, r) => new Qt().setFromEuler(new THREE.Euler(p * R, y * R, r * R, 'YXZ')), mirQ = q => new Qt(q.x, -q.y, -q.z, q.w), v3 = a => new V3(a[0], a[1], a[2]);

// ---------------- 手型：食指到小指三节的弯曲（从伸直算起），sp 张开（正 = 往小指侧收），拇指单列 ----------------
const HREST = [[12, 17, 9], [15, 20, 11], [18, 22, 12], [20, 22, 12]];
const HANDS = {
  rest: { f: HREST, sp: [0, 0, 0, 0] },
  soft: { f: [[17, 23, 12], [21, 27, 15], [25, 30, 16], [28, 31, 16]], sp: [0, 0, 0, 0], th: [4, 0, 0, 4, 4] },
  open: { f: [[0, 4, 3], [0, 4, 3], [1, 5, 3], [3, 6, 4]], sp: [-6, -1, 4, 9], thOpen: true },
  flat: { f: [[5, 7, 4], [5, 8, 4], [6, 8, 4], [8, 10, 5]], sp: [-2, 0, 1, 3] },
  half: { f: [[38, 48, 26], [42, 52, 28], [46, 54, 28], [48, 52, 28]], sp: [2, 0, -1, -4], th: [-7.5, 21.9, -25.7, 17.9, 18.9], key: '半握' },
  fist: { f: [[84, 104, 68], [86, 104, 68], [88, 104, 68], [90, 104, 68]], sp: [4, 0, -4, -9], th: [25.6, -18.5, -15.4, 56.8, 30.4], key: '握拳' },
};
const FN = ['ix', 'md', 'rg', 'lt'];

// ---------------- 动作 ----------------
// 坐下的尺寸全部由骨架和网格算（createBody 里填）：凳面高 = 膝窝高，凳面前缘在大腿正中，骨盆坐在中后部
export const SEAT = { y: .39, w: .40, d: .36, z: -.30 };
// 可调：pitch 坐着时骨盆前倾几度，edge 凳面前缘在大腿的几分之几，hand 手腕离大腿面多高，reach 手搭在大腿的几分之几；其余是现量的
export const SIT = { pitch: 5, edge: .5, hand: .030, reach: .40, y: -.30, z: -.31, hipY: .47, hipZ: -.28, kneeY: .455, kneeZ: .02, thigh: .06, hx: .08, kx: .07 };
const WALK = { T: 1.02, L: .90, duty: .58, in: -.026 };                    // 一个来回的秒数、两步的长度（米）、着地比例、脚往中线收
const base = () => ({ hip: [0, -.002, 0], hipR: [0, 0, 0], sp: [0, 0, 0], ch: [0, 0, 0], nk: [0, 0, 0], hd: [0, 0, 0],
  foot: [{ x: .004, y: 0, z: .012, p: 0, yaw: 7, r: 0 }, { x: .002, y: 0, z: -.006, p: 0, yaw: 5, r: 0 }], arm: [null, null], eyes: 0, seat: 0, up: 0 });       // foot 和 arm 的 0 是左边、1 是右边
const hang = (o = {}) => ({ a: 14, f: 1, t: 0, e: 5, ft: 0, wf: 0, wd: 0, cu: 0, cf: 0, hand: 'soft', ...o });

// 一段动作里时间可以是负的（还没开始），所有曲线都从 0 起算
export const ACTIONS = {
  idle: { name: '站立', f(t) {
    // 十二秒一轮换重心，两头各停一阵。先后：骨盆移过去 → 不受力的腿膝盖松、脚跟轻轻离地 → 腰和肩反着倾 → 头最后跟上
    const P = base(), W = d => { const s = sin((t - d) / 12.4); return clamp(s * 1.75, -1, 1) * (1.5 - .5 * Math.min(1, s * s * 3.06)); }, w = W(0), wl = W(.18), ws = W(.32), wh = W(.6), b = sin(t / 3.9), bs = sin(t / 3.9 - .07), ba = sin(t / 3.9 - .13), n = sin(t / 7.3 + .2);
    P.hip = [.020 * w, -.0030 - .0032 * w * w + .0008 * b, .002]; P.hipR = [.4, 2.2 * w, 3.0 * w]; P.sp = [-.6 - .4 * b, -1.0 * ws, -2.9 * ws]; P.ch = [.5 - 1.1 * b, -1.3 * ws, -2.2 * ws]; P.nk = [.7 * bs, 0, .9 * wh]; P.hd = [.4 * bs + 1, .9 * n, 1.5 * wh];
    for (const i of [0, 1]) { const g = i ? -1 : 1, free = clamp(-g * wl), F = P.foot[i]; F.p = 9 * free; F.kn = -5 * free; F.toe = 1;
      P.arm[i] = hang({ a: 12.5 + g * 2.2 * ws + .7 * ba, f: 1.5 + g * 1.2 * n + 1.5 * free, e: 11 + g * 1.5 * n + 3 * free, cu: 1.9 * bs, cf: -.8 * bs, wf: 2.5 * sin(t / 6.1 + i * .3), hand: ['soft', 'half', .10 + .09 * sin(t / 5.3 + i * .4)] }); } return P;
  } },
  wave: { name: '挥手', dur: 3.9, blend: .5, f(t) {
    const P = ACTIONS.idle.f(t * .8), k = S(t, 0, .62) * (1 - S(t, 3.05, 3.8)), wv = S(t, .5, .8) * (1 - S(t, 2.7, 3.1)), o = Math.sin((t - .55) * 8.6), o2 = Math.sin((t - .55) * 8.6 - .7);
    P.hip[0] = lerp(P.hip[0], -.016, k); P.hip[1] = lerp(P.hip[1], -.0045, k); P.hipR = [0, 2 * k, -2 * k]; P.sp = [-.5, 1 * k, 2.2 * k]; P.ch = [0, 2 * k, 2.2 * k]; P.nk = [0, 0, -1.5 * k]; P.hd = [1, 2 * k, -5 * k + .8 * o2 * wv];
    const up = { a: 52, f: 34, t: -8, e: 5, hand: 'open', to: [.425 + .077 * o * wv, .252, .304], pole: [.42, -1, -.05], al: [.12 + .34 * o2 * wv, 1, .10], bk: [.1, .1, -1], cu: 4 };
    P.arm[0] = { mix: k, A: P.arm[0], B: up }; return P;
  } },
  walk: { name: '走路', loop: true, blend: .6, f(t) {
    const P = base(), W = WALK, ph = (t / W.T + .06) % 1, st = W.L * W.duty, z0 = st * .5 + .012, OFF = 42, PK = 50;
    for (const i of [0, 1]) {
      const p = (ph + i * .5) % 1, F = P.foot[i]; F.x = W.in; F.yaw = 5; F.y = 0; F.r = 0;
      // 着地：脚跟先落、放平、脚跟再抬起，最后脚尖蹬离
      if (p < W.duty) { F.z = z0 - W.L * p; F.p = p < .09 ? -17 * (1 - S(p, 0, .09)) : p > .32 ? OFF * Math.pow(clamp((p - .32) / (W.duty - .32)), 1.9) : 0; F.toe = 1; }
      // 摆动：小腿先往后甩起来（膝弯到六十度上下），再伸出去，脚尖翘着准备落地
      else { const s = (p - W.duty) / (1 - W.duty), d = 1 - W.duty, m0 = -W.L * d, h = s * s, c = h * s; F.z = (2 * c - 3 * h + 1) * (z0 - st) + (c - 2 * h + s) * m0 + (3 * h - 2 * c) * z0 + (c - h) * m0; F.y = .050 * Math.pow(Math.sin(Math.PI * Math.pow(s, .70)), 2 - .95 * s) * (1 - .30 * s);
        F.p = s < .24 ? OFF + (PK - OFF) * Math.sin(s / .24 * Math.PI / 2) : lerp(PK, -17, S(s, .24, .90)); F.toe = 1 - S(s, .15, .55); }
    }
    const c = cos(ph), c3 = cos(ph - .31), l = cos(ph - .045), b2 = Math.cos(2 * TAU * (ph - .045));
    P.hip = [.017 * c3, -.0188 - .0108 * b2, .006 * Math.cos(2 * TAU * (ph - .2))]; P.hipR = [2.0, -7 * c, 3.0 * c3]; P.sp = [.6, 5.5 * c, -2.4 * c3]; P.ch = [.8 + .8 * Math.cos(2 * TAU * (ph - .1)), 9 * l, -1.8 * c3]; P.nk = [-1, -3.4 * l, .6 * c3]; P.hd = [-1.0 - 1.1 * Math.cos(2 * TAU * (ph - .15)), -4.0 * l, .5 * c3];
    for (const i of [0, 1]) { const g = i ? 1 : -1, a = g * cos(ph - .03), b = g * cos(ph - .09), h = g * cos(ph - .15); P.arm[i] = hang({ a: 11.5, f: 1 + 23 * a, e: 17 + 10 * b, t: 3, cf: 4 * a, wf: -5 * h, ft: 3 * h, hand: ['soft', 'half', .30] }); }
    return P;
  } },
  sit: { name: '坐下', loop: true, blend: .45, out: 1.75, f(t, u) {
    // u 是站起来的进度（秒），没有就是坐下或坐着
    const P = base(), up = u !== undefined, b = sin(t / 4.1), bs = sin(t / 4.1 - .08), n = sin(t / 9), n2 = sin(t / 9 - .1);
    // 坐下：先弯腰屈髋、屁股往后，上身前倾压在脚上；快碰到凳面时最慢；坐实以后身子才直起来，头最后落下
    // 站起：先收腰前倾把重心送到脚上，屁股离凳，再往上伸直
    const back = up ? 1 - S(u, .48, 1.42) : S(t, .26, 1.36), d = up ? 1 - S(u, .42, 1.50) : S(t, .28, 1.42), lean = up ? S(u, 0, .58) * (1 - S(u, .66, 1.62)) : S(t, .05, .92) * (1 - S(t, 1.26, 2.15)), sat = up ? 1 - S(u, 0, .5) : S(t, 1.30, 2.25), hs = up ? 1 - S(u, 0, .7) : S(t, 1.45, 2.6), q = t - 1.42, soft = !up && q > 0 ? Math.exp(-q * 6) * Math.sin(q * 15) * .005 : 0;
    P.hip = [.002 * n * sat, lerp(-.0035, SIT.y, d) - soft, lerp(0, SIT.z, back)]; P.hipR = [39 * lean + SIT.pitch * sat, .8 * n * sat, .5 * n * sat]; P.sp = [13 * lean - 3.5 * sat - .5 * b * sat, 0, -.5 * n2 * sat]; P.ch = [6 * lean + 4 * sat - 1.0 * b * sat, 0, 0]; P.nk = [-17 * lean + 2 * hs + .5 * bs, 0, 0]; P.hd = [-24 * lean + 4.5 * hs, 1.5 * n2 * hs, 1.6 * n2 * hs]; P.seat = 1;
    for (const i of [0, 1]) P.foot[i] = { x: -.010, y: 0, z: 0, p: 0, yaw: 3, r: 0, kn: -2 };
    const k = up ? 1 - S(u, .30, 1.15) : S(t, .75, 2.05);
    for (const i of [0, 1]) { const e = SIT.reach + .03 * i + .13 * lean, tz = lerp(SIT.hipZ, SIT.kneeZ, e), ty = lerp(SIT.hipY, SIT.kneeY, e) + SIT.thigh + SIT.hand, tx = lerp(SIT.hx, SIT.kx, e) + .014;
      P.arm[i] = { mix: k, A: hang({ a: 12 + 7 * lean, f: 44 * lean, e: 11 + 26 * lean }), B: { to: [tx, ty, tz], pole: [.62, .45, -.62], al: [-.20, -.03, 1], bk: [.18, 1, .04], space: 'root', hand: ['soft', 'flat', .55], cu: 1.6 * bs * sat - 1.5 * sat } }; } return P;
  } },
  stretch: { name: '伸懒腰', dur: 6.6, blend: .5, f(t) {
    const P = ACTIONS.idle.f(t * .5), k = S(t, .1, 1.7) * (1 - S(t, 4.1, 5.7)), hold = S(t, 1.3, 2.3) * (1 - S(t, 3.7, 4.4)), sw = Math.sin((t - 1.6) * 1.5) * hold, tr = Math.sin(t * 23) * .25 * S(t, 2.3, 2.8) * (1 - S(t, 3.3, 3.7)), pre = S(t, 0, .4) * (1 - S(t, .5, 1.2)), out = S(t, 4.0, 4.8) * (1 - S(t, 5.0, 6.3));
    P.hip = [P.hip[0] * (1 - k) + .010 * sw, -.002 - .012 * pre - .008 * out, .040 * hold + .010 * k]; P.hipR = [2.5 * hold + 2 * pre, 0, 2 * sw]; P.sp = [-6.5 * hold + 3 * pre + 2 * out, 0, -4 * sw]; P.ch = [-8.5 * hold + 3 * pre + 3 * out + tr, 0, -4.5 * sw]; P.nk = [-5 * hold + 3 * out, 0, -1 * sw]; P.hd = [-7 * hold + 5 * out + 2 * pre, 0, 4 * sw + tr]; P.up = .065 * k; P.eyes = S(t, .9, 1.5) * (1 - S(t, 4.6, 5.0));
    const h = 11 * S(t, 1.5, 2.3) * (1 - S(t, 3.7, 4.3)); P.foot[0].p = P.foot[1].p = h; P.foot[0].toe = P.foot[1].toe = 1; P.hip[1] += .0155 * h / 11;
    const up = S(t, .15, 1.55), dn = S(t, 4.1, 5.6);
    for (const i of [0, 1]) { const g = i ? -1 : 1, far = i ? 1 : .82; P.arm[i] = { mix: 1, A: P.arm[i], B: 0, fk: { a: lerp(lerp(15, (i ? 146 : 141), up), 15, dn) + 3 * g * sw, f: Math.sin(up * Math.PI) * 34 * (1 - dn), t: lerp(0, -30, up) * (1 - dn), e: lerp(lerp(8, i ? 10 : 30, up), 8, dn) + Math.sin(up * Math.PI) * 62 * (1 - dn) + Math.sin(dn * Math.PI) * 14, ft: 20 * up * (1 - dn), wf: -14 * hold * far + tr * 3, wd: 0, cu: 0, hand: ['soft', 'half', .8 * up * (1 - dn)] } }; } return P;
  } },
  back: { name: '背手', loop: true, blend: .75, f(t) {
    const P = base(), b = sin(t / 4), n = sin(t / 6.4), n2 = sin(t / 6.4 - .08), k = 1;
    P.hip = [.012 * n - .004, -.003, .010]; P.hipR = [-1.5, 3 * n, 1.2 * n]; P.sp = [-2 - .2 * b, -1 * n2, -1.2 * n2]; P.ch = [-2.5 - .6 * b, -1 * n2, -.8 * n2]; P.nk = [2, 0, 0]; P.hd = [2 + .3 * b, 1 * n2, 4 + 2 * n2];
    P.foot[0] = { x: -.018, y: 0, z: .030, p: 0, yaw: 4, r: 0 }; P.foot[1] = { x: -.018, y: 0, z: -.004, p: 0, yaw: 8, r: 0 };
    P.arm[0] = { to: [-.165, -.798, -.260], pole: [1, 0, -.42], al: [-.72, -.66, -.10], bk: [.10, .05, .98], hand: ['soft', 'half', .55], cf: -15, cu: .8 * b }; P.arm[1] = { to: [-.196, -.839, -.322], pole: [1, 0, -.42], al: [-.80, -.52, -.05], bk: [.05, .10, .98], hand: 'half', cf: -15, cu: .8 * b }; return P;
  } },
  fist: { name: '握拳', loop: true, blend: .5, f(t) {
    const P = ACTIONS.idle.f(t), p = Math.pow(Math.max(0, Math.sin(t * 4.2)), 3) * S(t, .5, .8) * (1 - S(t, 3.2, 3.8)), k = S(t, 0, .7), b = sin(t / 3.6);
    P.hip[1] -= .001 + .006 * p; P.sp[0] += 1; P.ch[0] += 1.5; P.hd[0] += 1;
    for (const i of [0, 1]) P.arm[i] = { to: [.077, -.378 + .041 * p + .005 * b, .497 + .010 * p], pole: [.55, -.8, -.35], al: [-.38, .80, .45], bk: [.55, -.20, .80], hand: ['soft', 'fist', S(t, .15, .75)], cu: 3 * p }; return P;
  } },
  open: { name: '张手', loop: true, blend: .5, f(t) {
    const P = ACTIONS.idle.f(t), b = sin(t / 3.6), k = S(t, .2, .8), w = .5 + .5 * Math.sin(t * 2.1);
    P.hd[2] += 2; P.sp[0] -= .5;
    for (const i of [0, 1]) P.arm[i] = { to: [.322, -.237 + .008 * b, .471], pole: [.65, -.8, -.25], al: [.26, 1, .18], bk: [.12, .16, -1], hand: ['half', 'open', k * (.93 + .07 * w)], cu: 1 }; return P;
  } },
};

export function createBody(root, J, corr, setMorph) {
  const B = {}, H = {}, T = {}; for (const n of ['uaswL', 'uaswR']) B[n] = root.getObjectByName(n);
  for (const n in J.bones) { B[n] = root.getObjectByName(n); H[n] = v3(J.bones[n].head); T[n] = v3(J.bones[n].tail); }
  const LA = H.farmL.distanceTo(H.uarmL) + H.handL.distanceTo(H.farmL), KL = (H.shinL.distanceTo(H.thighL) + H.footL.distanceTo(H.shinL)) / .6922, SLACK = H.shinL.distanceTo(H.thighL) + H.footL.distanceTo(H.shinL) - H.footL.distanceTo(H.thighL) - .00135 * KL;      // 臂长；腿长比；腿比定动作时多出来的余量
  WALK.in = .053 - H.footL.x / KL;
  const pos0 = B.hips.position.clone(), dir = n => T[n].clone().sub(H[n]).normalize();
  const along = J.hand.along ? v3(J.hand.along).normalize() : T.md1L.clone().sub(H.handL).normalize(), backN = J.hand.back ? v3(J.hand.back) : new V3(.91, .41, 0); backN.addScaledVector(along, -backN.dot(along)).normalize(); const thumbW = J.hand.thumb ? v3(J.hand.thumb).normalize() : new V3().crossVectors(along, backN);
  const s2 = Math.sign(new V3().crossVectors(backN, thumbW).dot(along)) || 1, wfAx = new V3().crossVectors(along, backN).normalize().negate(), farmAx = dir('farmL'), uarmAx = dir('uarmL'), elAx = new V3().crossVectors(uarmAx, Z).normalize();
  const armA0 = Math.atan2(uarmAx.x, -uarmAx.y) / R, V1 = H.farmL.clone().sub(H.uarmL), V2 = H.handL.clone().sub(H.farmL);
  // ---- 手型 → 15 根骨头的旋转（左手） ----
  const handQ = {}; for (const n in HANDS) {
    const h = { ...HANDS[n] }, jp = J.poses?.[h.key], o = []; if (jp) { h.f = FN.map(k => jp.f[k].slice(1)); h.sp = FN.map(k => jp.f[k][0]); h.th = jp.th; } h.f.forEach((a, i) => { for (let j = 0; j < 3; j++) { const x = aq(v3(J.axes[FN[i] + (j + 1) + 'L']), a[j] - HREST[i][j]); o.push(j === 0 && h.sp[i] ? aq(backN, s2 * h.sp[i]).multiply(x) : x); } });
    const x = h.th; if (h.thOpen) o.push(aq(backN, -14 * s2).multiply(aq(along, -8 * (Math.sign(new V3().crossVectors(along, thumbW).dot(backN.clone().negate())) || 1))), aq(v3(J.axes.th2L), -4), aq(v3(J.axes.th3L), -6));
    else if (x) o.push(aq(along, x[0]).multiply(aq(backN, x[1])).multiply(aq(thumbW, x[2])), aq(v3(J.axes.th2L), x[3]), aq(v3(J.axes.th3L), x[4])); else o.push(new Qt(), new Qt(), new Qt());
    handQ[n] = o;
  }
  const HB = [...FN, 'th'].flatMap(f => [1, 2, 3].map(k => f + k));
  const handOf = h => Array.isArray(h) ? handQ[h[0]].map((q, i) => q.clone().slerp(handQ[h[1]][i], clamp(h[2]))) : handQ[h || 'soft'];
  // ---- 两节 IK：u 静止时根到末端，绕 E 弯 k，再转到目标方向；肘或膝朝 pole ----
  const fr = (a, b) => { const x = a.clone().normalize(), y = b.clone().addScaledVector(x, -b.dot(x)).normalize(), z = new V3().crossVectors(x, y); return new Qt().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)); };
  function ik(v1, v2, E, w, pole) {
    const ce = v1.dot(E) * v2.dot(E), A = v1.dot(v2) - ce, Bk = v1.dot(new V3().crossVectors(E, v2)), hy = Math.hypot(A, Bk), k0 = Math.atan2(Bk, A), M = (w.lengthSq() - v1.lengthSq() - v2.lengthSq()) / 2 - ce, r = clamp(M / hy, -1, .99995), k = k0 + Math.acos(r), q2 = new Qt().setFromAxisAngle(E, k);
    const u = v2.clone().applyQuaternion(q2).add(v1), ax = new V3().crossVectors(pole, w); return { q1: fr(w, ax).multiply(fr(u, E).invert()), q2, flex: (k - k0) / R, over: M / hy > 1 };
  }
  const legV1 = H.shinL.clone().sub(H.thighL), legV2 = H.footL.clone().sub(H.shinL);
  // ---- 手臂：FK（a 外展 f 前抬 t 上臂自转 e 肘 ft 前臂转 wf 腕弯 wd 腕侧）或 IK（to 手腕目标，离肩关节几个臂长；space 写 chest / root 时是米 pole 肘朝向 al 手指朝向 bk 手背朝向） ----
  function arm(s, C, side) {
    if (s.fk) return arm(s.fk, C, side);
    if (s.mix !== undefined) { if (s.mix <= 0) return arm(s.A, C, side); if (s.mix >= 1) return arm(s.B, C, side); return s.B.to ? blendTo(arm(s.A, C, side), s.B, C, side, s.mix) : mixArm(arm(s.A, C, side), arm(s.B, C, side), s.mix); }
    let c = eul(0, -(s.cf || 0), s.cu || 0), u, f, h, pole = null;
    if (s.to) {
      const inC = (v, pt) => { const x = v3(v); if (pt && !s.space) x.multiplyScalar(LA).add(H.uarmL); if (s.space === 'root') { if (side) x.x *= -1; if (pt) x.sub(C.p); x.applyQuaternion(C.qi); if (side) x.x *= -1; if (pt) x.add(H.chest); } return x; };
      const ci = c.clone().invert(), w = inC(s.to, true).sub(H.clavL).applyQuaternion(ci).add(H.clavL).sub(H.uarmL), r = ik(V1, V2, elAx, w, pole = inC(s.pole).applyQuaternion(ci)); u = r.q1; f = r.q2;
      const want = fr(inC(s.al), inC(s.bk)).multiply(fr(along, backN).invert()); h = c.clone().multiply(u).multiply(f).invert().multiply(want);
    } else {
      const el = s.a, up = Math.max(0, Math.max(s.a, s.f) - 60) * .25; c = c.multiply(eul(0, 0, s.a > s.f ? up : up * .5));
      const Q = aq(X, -s.f).multiply(aq(Z, el - armA0)).multiply(aq(uarmAx, s.t || 0)); u = c.clone().invert().multiply(Q); f = aq(elAx, s.e); h = aq(farmAx, s.ft || 0).multiply(aq(wfAx, s.wf || 0)).multiply(aq(backN, s.wd || 0));
    }
    return { c, u, f, h, g: handOf(s.hand), pole };
  }
  // 角度摆的手臂过渡到手腕目标：在手腕位置和肘朝向上插值再解，不在旋转上插，手走弧线也不会翻
  function blendTo(a, s, C, side, k) {
    const b = arm(s, C, side), wr = q => { const e = V1.clone().applyQuaternion(q.u), w = e.clone().add(V2.clone().applyQuaternion(q.u.clone().multiply(q.f))); return [w, e.addScaledVector(w, -e.dot(w) / w.lengthSq())]; }, [wa, ea] = wr(a), [wb] = wr(b), eb = b.pole.clone().addScaledVector(wb, -b.pole.dot(wb) / wb.lengthSq()), L = lerp(wa.length(), wb.length(), k), w = wa.clone().lerp(wb, k).setLength(L), r = ik(V1, V2, elAx, w, ea.normalize().multiplyScalar(1 - k).addScaledVector(eb.normalize(), k));
    const c = a.c.clone().slerp(b.c, k), ha = a.u.clone().multiply(a.f).multiply(a.h), hb = b.u.clone().multiply(b.f).multiply(b.h); return { c, u: r.q1, f: r.q2, h: r.q1.clone().multiply(r.q2).invert().multiply(ha.slerp(hb, k)), g: a.g.map((q, i) => q.clone().slerp(b.g[i], k)) };
  }
  const mixArm = (a, b, k) => ({ c: a.c.clone().slerp(b.c, k), u: a.u.clone().slerp(b.u, k), f: a.f.clone().slerp(b.f, k), h: a.h.clone().slerp(b.h, k), g: a.g.map((q, i) => q.clone().slerp(b.g[i], k)) });
  const hipAt = P => pos0.clone().addScaledVector(v3(P.hip), KL).add(new V3(0, SLACK, 0));
  // ---- 躯干位置（算手目标用） ----
  function chest(P) {
    const q = eul(...P.hipR), p = hipAt(P); p.add(H.spine.clone().sub(H.hips).applyQuaternion(q)); q.multiply(eul(...P.sp)); p.add(H.chest.clone().sub(H.spine).applyQuaternion(q)); q.multiply(eul(...P.ch)); return { p, q, qi: q.clone().invert() };
  }
  const solve = P => { const C = chest(P); return { ...P, arm: [arm(P.arm[0], C, 0), arm(P.arm[1], C, 1)] }; };
  const la = (a, b, k) => a.map((x, i) => lerp(x, b[i], k));
  function mix(A, Bp, w, dt) {
    const k = S(w), o = {}; for (const n of ['hip', 'hipR', 'sp', 'ch', 'nk', 'hd']) o[n] = la(A[n], Bp[n], k); o.eyes = lerp(A.eyes, Bp.eyes, k); o.up = lerp(A.up, Bp.up, k); o.seat = Math.max(A.seat, Bp.seat);
    o.foot = [0, 1].map(i => { const a = A.foot[i], b = Bp.foot[i], f = S(w, i ? .35 : 0, i ? 1 : .65), r = {}; for (const n of ['x', 'y', 'z', 'p', 'yaw', 'r', 'toe', 'kn']) r[n] = lerp(a[n] || 0, b[n] || 0, f); r.y += .028 * Math.sin(Math.PI * f) * clamp(Math.hypot(a.x - b.x, a.z - b.z) / .05); return r; });
    o.arm = [0, 1].map(i => mixArm(A.arm[i], Bp.arm[i], S(w, .04 + i * .05, .95 + i * .05))); return o;
  }
  const noTwist = q => { const d = q.x * uarmAx.x + q.y * uarmAx.y + q.z * uarmAx.z, t = new Qt(uarmAx.x * d, uarmAx.y * d, uarmAx.z * d, q.w); return t.lengthSq() < 1e-8 ? q.clone() : q.clone().multiply(t.normalize().invert().slerp(new Qt(), .2)); };      // 袖子只留两成自转
  // ---- 写进骨骼 ----
  const ball = H.toeL, heel = new V3(H.footL.x, 0, -.040), out = { ankle: [new V3(), new V3()], over: false, knee: [0, 0] };
  function apply(P, add) {
    const hq = eul(...P.hipR); B.hips.position.copy(hipAt(P)); B.hips.quaternion.copy(hq);
    const e = (n, a, b) => B[n].quaternion.copy(eul(a[0] + b[0], a[1] + b[1], a[2] + b[2])); e('spine', P.sp, add.sp); e('chest', P.ch, add.ch); e('neck', P.nk, add.nk); e('head', P.hd, add.hd);
    out.over = false;
    for (const i of [0, 1]) {
      const sd = i ? 'R' : 'L', g = i ? -1 : 1, F = P.foot[i], m = q => i ? mirQ(q) : q, mv = v => i ? new V3(-v.x, v.y, v.z) : v;
      // 腿：脚的位置先定（抬脚跟绕脚掌转，抬脚尖绕脚跟转），再解膝和髋
      const fq = eul(F.p, F.yaw, F.r), yq = eul(0, F.yaw, 0), pv = F.p >= 0 ? ball : heel, an = H.footL.clone().sub(pv).applyQuaternion(fq).add(pv.clone().sub(H.footL).applyQuaternion(yq)).add(H.footL).add(new V3(F.x, F.y, F.z).multiplyScalar(KL)); out.ankle[i].copy(mv(an.clone()));
      const hm = m(hq.clone()), hi = hm.clone().invert(), hp = mv(B.hips.position.clone()), w = an.sub(hp).applyQuaternion(hi).add(H.hips).sub(H.thighL), pole = new V3(Math.sin((F.yaw * .8 + (F.kn || 0)) * R), 0, Math.cos((F.yaw * .8 + (F.kn || 0)) * R)).applyQuaternion(hi);
      const L = ik(legV1, legV2, X, w, pole); out.over ||= L.over; out.knee[i] = L.flex; B['thigh' + sd].quaternion.copy(m(L.q1)); B['shin' + sd].quaternion.copy(m(L.q2)); B['foot' + sd].quaternion.copy(m(hm.clone().multiply(L.q1).multiply(L.q2).invert().multiply(fq))); B['toe' + sd].quaternion.copy(m(aq(X, -Math.max(0, F.p) * (F.toe ?? 1))));
      // 手臂
      const a = P.arm[i]; B['clav' + sd].quaternion.copy(m(a.c)); B['uarm' + sd].quaternion.copy(m(a.u)); B['farm' + sd].quaternion.copy(m(a.f)); if (B['uasw' + sd]) B['uasw' + sd].quaternion.copy(m(noTwist(a.u))); B['hand' + sd].quaternion.copy(m(a.h));
      const d = a.h.x * farmAx.x + a.h.y * farmAx.y + a.h.z * farmAx.z, tw = new Qt(farmAx.x * d, farmAx.y * d, farmAx.z * d, a.h.w); if (tw.lengthSq() < 1e-8) tw.identity(); tw.normalize(); B['ftw' + sd].quaternion.copy(m(tw));      // 前臂扭转跟手腕走
      HB.forEach((b, j) => B[b + sd].quaternion.copy(m(a.g[j])));
    }
    correct();
  }
  // ---- 修正形变：骨头局部转动化成轴角，点乘给定的轴，再查 curve 折线 [[角度, 值]…]（也认 start/end、a0/a1 的线性写法）；上臂和大腿先去掉绕自己轴的自转 ----
  const CK = Object.entries(corr.keys || corr).filter(([, c]) => c && c.bone && B[c.bone]).map(([k, c]) => ({ k, b: B[c.bone], d: T[c.bone].clone().sub(H[c.bone]).normalize(), ax: c.axis && v3(c.axis).normalize(), cv: c.curve || [[c.start ?? c.a0, 0], [c.end ?? c.a1, 1]], sw: /^(uarm|thigh)/.test(c.bone) })).filter(c => c.cv.length > 1 && c.cv.flat().every(Number.isFinite) || console.warn('修正形变看不懂', c.k)), tmp = new V3(), sq = new Qt(), tq = new Qt();
  function correct() {
    for (const c of CK) {
      sq.copy(c.b.quaternion); if (c.sw) { const d = sq.x * c.d.x + sq.y * c.d.y + sq.z * c.d.z; tq.set(c.d.x * d, c.d.y * d, c.d.z * d, sq.w); if (tq.lengthSq() > 1e-8) sq.multiply(tq.normalize().invert()); } if (sq.w < 0) sq.set(-sq.x, -sq.y, -sq.z, -sq.w);
      const l = Math.hypot(sq.x, sq.y, sq.z), an = l < 1e-9 ? 0 : 2 * Math.atan2(l, sq.w) / R, a = !c.ax ? an : l < 1e-9 ? 0 : (sq.x * c.ax.x + sq.y * c.ax.y + sq.z * c.ax.z) / l * an; const Q = c.cv, m = Q.length - 1; let v = a <= Q[0][0] ? Q[0][1] : Q[m][1]; for (let i = 0; i < m; i++) if (a > Q[i][0] && a <= Q[i + 1][0]) { v = lerp(Q[i][1], Q[i + 1][1], (a - Q[i][0]) / (Q[i + 1][0] - Q[i][0])); break; } setMorph(c.k, v);
    }
  }

  // ---- 播放和过渡 ----
  // 状态 = 正在播的动作 + 它从哪个状态过渡来。过渡中途再换动作时整串接着走，速度不会突然断掉
  let cur = { n: 'idle', t: 0, w: 1, dur: .5, from: null }, last = null; const zero = { sp: [0, 0, 0], ch: [0, 0, 0], nk: [0, 0, 0], hd: [0, 0, 0] };
  const depth = s => s ? 1 + depth(s.from) : 0;
  const start = (n, dur, t = 0) => { if (depth(cur) > 3) cur.from = null, cur.w = 1; cur = { n, t, w: 0, dur, from: cur }; };
  function evalState(s, dt) {
    s.t += dt; if (s.u !== undefined) s.u += dt; const P = solve(ACTIONS[s.n].f(s.t, s.u)); if (!s.from) return P;
    s.w = Math.min(1, s.w + dt / s.dur); const A = evalState(s.from, dt); if (s.w >= 1) { s.from = null; return P; } return mix(A, P, s.w);
  }
  // 坐姿尺寸现量：小腿竖直、脚放平时膝的高度减去膝窝的厚度就是凳面高；骨盆高度按臀部（含裤子）厚度，坐下压扁三成。换衣服后可以再调一次
  function measure(bodies = [], clothes = []) {
    const pts = L => L.map(m => m.geometry.attributes.position), skin = pts(bodies.filter(m => /skin/.test(m.name))), all = [...skin, ...pts(clothes)];
    const back = (L, y, dy, z0, sg = 1) => { let m = 0; for (const P of L) for (let i = 0; i < P.count; i++) if (P.getX(i) > .02 && P.getX(i) < .2 && Math.abs(P.getY(i) - y) < dy) m = Math.max(m, sg * (z0 - P.getZ(i))); return m; };
    const hj = H.thighL, kn = H.shinL, an = H.footL, thigh = Math.hypot(hj.y - kn.y, hj.z - kn.z), shin = Math.hypot(kn.y - an.y, kn.z - an.z), kz = .016, rk = back(skin, kn.y + .035 * KL, .015, kn.z) || .058, rb = back(all, hj.y - .05 * KL, .04, hj.z) || .095, rt = back(skin, kn.y + .12 * KL, .015, kn.z, -1) || .06;
    SIT.kneeZ = an.z + kz; SIT.kneeY = an.y + Math.sqrt(shin * shin - kz * kz); SEAT.y = SIT.kneeY - rk; SIT.hipY = SEAT.y + Math.max(rt, rb * .68); const dy = SIT.hipY - SIT.kneeY; SIT.hipZ = SIT.kneeZ - Math.sqrt(thigh * thigh - dy * dy);
    const o = H.thighL.clone().sub(H.hips).applyAxisAngle(X, SIT.pitch * R); SIT.y = (SIT.hipY - o.y - H.hips.y - SLACK) / KL; SIT.z = (SIT.hipZ - o.z - H.hips.z) / KL; SIT.thigh = rt; SIT.hx = hj.x; SIT.kx = kn.x;
    const front = SIT.hipZ + thigh * SIT.edge, rear = SIT.hipZ - rb - .075; SEAT.d = front - rear; SEAT.z = (front + rear) / 2; SEAT.w = Math.max(.36, hj.x * 2 + .24);
    let hz = 0; for (const P of skin) for (let i = 0; i < P.count; i++) if (P.getY(i) < .01 && P.getX(i) > 0) hz = Math.min(hz, P.getZ(i)); if (hz < 0) heel.z = hz + .006;      // 脚跟着地点
    return { SEAT, SIT };
  }
  const api = {
    measure, walkSpeed: WALK.L * KL / WALK.T, walkT: WALK.T, bones: B, out, get name() { return cur.n; }, get time() { return cur.t; }, get pose() { return last; }, onend: null,
    play(n, instant) {
      const a = ACTIONS[n], o = ACTIONS[cur.n]; if (!a) return; if (instant || !last) { cur = { n, t: 0, w: 1, dur: .5, from: null }; return; }
      if (cur.n === n && cur.u === undefined) return;
      if (o.out && cur.n !== n && (cur.u !== undefined || cur.t > .75)) { cur.next = n; cur.u ??= 0; return; }                   // 坐着的先站起来，再接下一个动作
      const walking = cur.n === 'walk'; start(n, Math.max(a.blend ?? .6, cur.n === 'back' ? .7 : 0, walking ? .75 : 0), a.out && walking ? -.45 : 0);      // 走着要坐：先收住脚
    },
    seek(t) { cur.t = t; },
    update(dt, add = zero) {
      const a = ACTIONS[cur.n]; if (cur.u !== undefined && cur.u >= a.out) start(cur.next, Math.max(.45, ACTIONS[cur.next].blend ?? .5)); else if (a.dur && cur.t >= a.dur) { api.play('idle'); api.onend?.('idle'); }
      const P = evalState(cur, dt); last = P; apply(P, add); return P;
    },
    rest() { for (const n in B) if (n !== 'root' && B[n]) B[n].quaternion.identity(); B.hips.position.copy(pos0); correct(); },
  };
  return api;
}
