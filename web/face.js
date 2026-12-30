// 表情、视线、眨眼、口型。只算形变权重，不碰骨骼。用法见 createFace 底下的返回值；表情表 FACES 可以直接改数字
// 形变：e_ 眼（睁、闭各有一套皮肤和睫毛）、m_ 嘴、b_ 眉（分 L/R，可给负数）、g_ 视线。blush 腮红倍数（平时 1）
const two = (k, v) => ({ [k + 'L']: v, [k + 'R']: v });
export const FACES = {
  '':       { label: '平静', m: {} },
  smile:    { label: '微笑', m: { e_gentle: .9, m_soft: 1, ...two('b_arc', .35), ...two('b_up', .1) }, blush: 1.15 },
  happy:    { label: '笑眼', m: { e_smile: 1, m_happy: .85, ...two('b_up', .35), ...two('b_arc', .45) }, blush: 1.35 },
  helpless: { label: '无奈', m: { e_sad: .45, e_bored: .55, m_trap: 1, ...two('b_in', .75), ...two('b_mv', .3) }, blush: 1, gaze: [0, -.12] },
  sleepy:   { label: '困', m: { e_dead: .8, m_small: .3, m_c_dn: .3, ...two('b_up', -.3), ...two('b_in', .3) }, blush: 1.05, gaze: [0, -.25] },
  yawn:     { label: '打哈欠', m: { e_squeeze: 1, m_yawn: 1, ...two('b_in', .55), ...two('b_up', .15) }, blush: 1.2 },
  surprise: { label: '惊讶', m: { e_wide: .85, m_round: .62, ...two('b_up', .8), ...two('b_arc', .5) }, blush: .9 },
  sad:      { label: '难过', m: { e_sad: 1, m_sad: 1, ...two('b_in', 1), ...two('b_mv', .5) }, blush: .9, gaze: [0, -.35] },
  scorn:    { label: '嫌弃', m: { e_scorn: 1, m_wave: .8, ...two('b_in', -.45), ...two('b_mv', .5), b_upL: .1, b_upR: -.25 }, blush: .8, gaze: [-.45, .05] },
  shy:      { label: '害羞', m: { e_shy: .9, m_hide: .8, ...two('b_in', .6), ...two('b_up', .1) }, blush: 2., gaze: [.75, -.4] },
  focus:    { label: '专注', m: { e_quarter: .4, e_scorn: .35, m_press: 1, ...two('b_in', -.6), ...two('b_up', -.55), ...two('b_mv', .8) }, blush: .9 },
};
export const VISEMES = { sil: 'm_press', small: 'm_small', big: 'm_big', round: 'm_round', flat: 'm_flat' };      // 说话：闭 小张 大张 圆 扁
const DOWN = ['e_closed', 'e_weep', 'e_squeeze'], UP = ['e_smile', 'e_cry'], SHUT = new Set([...DOWN, ...UP]);        // 完全闭上的眼形：弧朝下的、朝上的
const LOW = { e_gentle: .6, e_glad: 1, e_scorn: 1, e_mute: 1, e_shy: 1, e_sad: .7, e_dead: .3 };                    // 下眼皮抬起的程度
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));

export function createFace({ setMorph, toon, names }) {                   // names：模型里有哪些形变
  const cur = {}, tgt = {}, out = {}; let blush = 1, blushT = 1, eg = [0, 0], egT = [0, 0], gx = 0, gy = 0, close = 0, vis = null, visA = 0, visT = 0; for (const n of names) if (/^[emb]_/.test(n)) cur[n] = tgt[n] = 0;
  const api = {
    names: Object.keys(cur), name: '', cur,
    /** 换表情：FACES 里的名字，或单个形变名；k 强度 */
    set(name, k = 1) { const f = FACES[name] || (name in cur ? { m: { [name]: 1 } } : FACES['']); api.name = name; for (const n in tgt) tgt[n] = (f.m[n] || 0) * k; blushT = 1 + ((f.blush ?? 1) - 1) * k; egT = (f.gaze || [0, 0]).map(x => x * k); },
    /** 直接混几个形变 */
    mix(m, b = 1, g = [0, 0]) { api.name = '*'; for (const n in tgt) tgt[n] = m[n] || 0; blushT = b; egT = g; },
    /** 视线：x 正 = 看向她的左边，y 正 = 看上面，范围 -1..1 */
    look(x, y) { gx = x; gy = y; },
    /** 看向头部空间里的一个方向（比如 toon.uniforms.uCh.value 就是镜头） */
    lookDir(v) { gx = clamp(Math.atan2(v.x, Math.max(v.z, .05)) / 1.0, -1, 1); gy = clamp(Math.asin(clamp(v.y, -1, 1)) / .6, -1, 1); },
    /** 眨眼、闭眼程度 0..1，由外面推进 */
    blink(v) { close = clamp(v, 0, 1); },
    /** 口型：VISEMES 的名字，a 张开程度；null 放开，回到表情自己的嘴 */
    say(v, a = 1) { vis = v == null ? null : VISEMES[v] || v; visT = v == null ? 0 : a; },
    update(dt, now) {
      const k = now ? 1 : 1 - Math.exp(-13 * dt), kv = now ? 1 : 1 - Math.exp(-26 * dt); blush += (blushT - blush) * k; visA += ((vis ? 1 : 0) - visA) * kv; for (let i = 0; i < 2; i++) eg[i] += (egT[i] - eg[i]) * k;
      for (const n in cur) { const mouth = n[0] === 'm', t = mouth && vis ? (n === vis ? visT : 0) : tgt[n]; cur[n] += (t - cur[n]) * (mouth && (vis || visA > .02) ? kv : k); }
      let shut = 0; for (const n of SHUT) shut += cur[n] || 0; shut = clamp(shut, 0, 1); const open = 1 - close * (1 - shut), live = (1 - shut) * open;
      const x = clamp(gx + eg[0], -1, 1), y = clamp(gy + eg[1], -1, 1);
      for (const n in cur) out[n] = n[0] === 'e' && !SHUT.has(n) ? cur[n] * open : cur[n];
      out.e_closed = clamp((cur.e_closed || 0) + close * (1 - shut), 0, 1);
      // 眼皮跟着视线：往上看抬一点，往下看垂一点，不露出一圈眼白
      let e = 0; for (const n in cur) if (n[0] === 'e' && !SHUT.has(n)) e += cur[n]; const room = clamp(1 - e, .25, 1) * live; out.e_open = (out.e_open || 0) + .45 * Math.max(0, y) * room; out.e_quarter = (out.e_quarter || 0) + .8 * Math.max(0, -y) * room;
      out.b_upL += .12 * y * live - .1 * close; out.b_upR += .12 * y * live - .1 * close;
      for (const n in out) setMorph(n, out[n]);
      setMorph('g_left', Math.max(0, x)); setMorph('g_right', Math.max(0, -x)); setMorph('g_up', Math.max(0, y)); setMorph('g_down', Math.max(0, -y));
      const G = toon.uniforms; G.uBlushK.value = blush; G.uGaze.value = Math.max(Math.abs(x), Math.abs(y)); let lo = Math.max(0, -y) * .6; for (const n in LOW) lo += LOW[n] * (cur[n] || 0); G.uLid.value = clamp(lo * 1.6, 0, 1);
    },
  };
  return api;
}
