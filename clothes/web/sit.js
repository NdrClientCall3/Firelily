// 坐下时衣服的形变。形变名：half（往下坐到一半，还没碰到凳子）、lean（刚坐到凳上、身子还前倾）、rise（正在坐直）、sit（坐直）；裙子套装和白短裤都有。
// 每帧在 body 摆好姿势之后、cloth.update 之前调用：
//   const w = sitWeights(bones, H0y);                       // H0y = rig.json 里 hips 的静止高度
//   setMorph('half', w.half); setMorph('lean', w.lean); setMorph('rise', w.rise); setMorph('sit', w.sit);       // 只对穿着的衣服设
//   cloth[0].setSit(w.on);                                  // 裙摆骨链收掉，只留一成摆动；setFloor 照旧
// 不按时间算，只看骨盆降了多少、大腿抬了多少，所以坐下、站起、中途打断都对。蹲、弯腰不触发（seat 传 false）。
const S = (x, a, b) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const flex = b => Math.acos(Math.max(-1, Math.min(1, 1 - 2 * (b.quaternion.x ** 2 + b.quaternion.z ** 2)))) * 57.2958;      // 大腿相对骨盆抬了几度
export const SIT_DROP = .364, FLEX = { half: 101.8, lean: 125.5, rise: 105, sit: 91.4 };      // 坐实时骨盆比站着低多少（米）；四个形变各是大腿抬到几度时做的
const D = Math.PI / 180, mix = (f, a, b) => { const A = Math.abs(b - a), x = Math.max(0, Math.min(A, (f - a) * Math.sign(b - a))), p = Math.sin(x * D), q = Math.sin((A - x) * D); return p + q > 1e-6 ? p / (p + q) : 0; };      // 两个形变直线混合时，混出来的裙面正好对上大腿现在的角度
export function sitWeights(bones, H0y, seat = true) {
  if (!seat) return { on: 0, half: 0, lean: 0, rise: 0, sit: 0 };
  const h = (H0y - bones.hips.position.y) / SIT_DROP, f = (flex(bones.thighL) + flex(bones.thighR)) / 2, s = S(h, .90, .99);      // s：坐实了没有
  const on = Math.max(mix(f, 0, FLEX.half), s), g = mix(f, FLEX.half, FLEX.lean), l = mix(f, FLEX.rise, FLEX.lean), r = mix(f, FLEX.sit, FLEX.rise);
  return { on, half: on * (1 - s) * (1 - g), lean: on * ((1 - s) * g + s * l), rise: on * s * (1 - l) * r, sit: on * s * (1 - l) * (1 - r) };
}
