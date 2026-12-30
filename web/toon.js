// 二次元渲染：按材质名分配材质，亮暗两色用 mix，描边、刘海影、边缘光、眉眼透发都在这里。
// 用法：const toon = createToon(renderer); toon.apply(gltf.scene, {head}); 每帧 toon.render(scene, camera)
import * as THREE from 'three';

// ---------------- 材质表：加身体衣服时只加行 ----------------
// kind：skin 脸和耳朵 / body 身体皮肤 / hair 头发 / cloth 布料（两段明暗，有代理法线就用）/ flat 平涂贴片 / iris 贴图平涂 / nose 鼻头小竖线
// lineBack 描边壳往后让多少米，再乘 _BK 的平方；裙褶一层贴一层，线要细一档，粗了会被下一片挡断
// line 描边色，lineW 描边粗细倍数（0 不描）；push 朝镜头提前的米数（贴片防穿插）；through 透过刘海可见
export const MATERIALS = {
  face:     { kind: 'skin', warp: 1, lit: '#FEE7D8', dark: '#F1C5B4', blush: '#FBB9AE', line: '#553229', lineW: 1, lineBack: .013 },
  ear:      { kind: 'skin', lit: '#EDB3A1', dark: '#DE9785', blush: '#FBB9AE', line: '#553229', lineW: 1 },
  skin:     { kind: 'body', lit: '#FEE7D8', dark: '#F1C5B4', edge: '#F6C6B3', blush: '#FCC3B4', line: '#553229', lineW: 1, lineBack: .03 },
  basetop:  { kind: 'cloth', lit: '#FAFAF8', dark: '#CBCEDA', line: '#4F3A35', lineW: 1, lineBack: .03 },
  baseshorts:{ kind: 'cloth', lit: '#FAFAF8', dark: '#CBCEDA', line: '#4F3A35', lineW: 1, lineBack: .03, rim: false },
  nail:     { kind: 'body', lit: '#FBD5C8', dark: '#ECBBAD', edge: '#F3C4B4', line: '#553229', lineW: 1, lineBack: .03 },      // 指甲，边缘细线是导出时加的 nailline
  nailline: { kind: 'flat', color: '#C98878', push: .002, front: true },
  bodyline: { kind: 'flat', color: '#8C5C50', push: .0006, front: true, knee: true },      // 身体上的小折线（膝窝、肘窝、指节）
  skirt:    { kind: 'cloth', lit: '#FAFAF8', dark: '#CBCEDA', line: '#4F3A35', lineW: .72, lineBack: .007 },
  shorts:   { kind: 'cloth', lit: '#FAFAF8', dark: '#CBCEDA', line: '#4F3A35', lineW: 1, lineBack: .007 },      // 裙子里的打底裤，和裙子是一件
  sock:     { kind: 'cloth', lit: '#FAFAF8', dark: '#CBCEDA', line: '#4F3A35', lineW: .8, lineBack: .002, rim: 0 },
  shoe:     { kind: 'cloth', lit: '#FBFAF8', dark: '#D0D1DC', line: '#4F3A35', lineW: .8, lineBack: .001, rim: 0 },      // 鞋底的底色在属性 _cl 里，乘上去
  buckle:   { kind: 'cloth', lit: '#E9E6E2', dark: '#B9B6BE', line: '#4F3A35', lineW: .6, lineBack: .004, rim: 0 },
  clothshade: { kind: 'flat', color: '#CBCEDA', push: .0006, front: true },      // 画死的褶影、衣服内侧
  shoeshade:  { kind: 'flat', color: '#D0D1DC', push: .0006, front: true },
  clothline:  { kind: 'flat', color: '#4F3A35', push: .0018, front: true },      // 缝线、褶线
  seat:     { kind: 'cloth', lit: '#E8CFAA', dark: '#CDA97F', line: '#6B4A36', lineW: .9, rim: 0 },      // 凳子的木头、软垫
  seatpad:  { kind: 'cloth', lit: '#CBD8EC', dark: '#A9BAD8', line: '#4A5876', lineW: .9, rim: 0 },
  hair:     { kind: 'hair', lit: '#EFD094', dark: '#CDA26C', deep: '#C19560', hi: '#FCE9C4', line: '#4B3026', lineW: 1 },
  band:     { kind: 'cloth', lit: '#FAFAF8', dark: '#C9CDDB', line: '#4F3A35', lineW: .9, push: .0014, linePush: .0014 },
  shirt:    { kind: 'cloth', lit: '#FAFAF8', dark: '#CBCEDA', line: '#4F3A35', lineW: 1, lineBack: .03 },
  collar:   { kind: 'cloth', lit: '#FAFAF8', dark: '#CBCEDA', line: '#4F3A35', lineW: 1, rim: 0 },
  bow:      { kind: 'cloth', lit: '#4F78BE', dark: '#3A5A9A', line: '#26355C', lineW: 1, rim: 0 },
  white:    { kind: 'flat', color: '#FBFCFE', shadow: '#D9D5E0' },
  lidshade: { kind: 'flat', color: '#C9CCD8' },
  iris:     { kind: 'iris' },
  spark:    { kind: 'flat', spark: 1, color: '#FFFFFF' },
  lash:     { kind: 'flat', color: '#33201E', push: .0012, through: true },
  crease:   { kind: 'flat', color: '#8A5148', push: .0008 },
  brow:     { kind: 'flat', color: '#6E4A33', push: .0012, through: true },
  mline:    { kind: 'flat', front: true, color: '#5E3A34', push: .0006 },
  mouthin:  { kind: 'flat', color: '#AC5F57' },
  tongue:   { kind: 'flat', color: '#D98C82' },
  teeth:    { kind: 'flat', color: '#FFFBF8' },
  lipline:  { kind: 'flat', color: '#5E3A34', push: .0008 },
  noseside: { kind: 'nose', color: '#5E3A34', push: .0005 },
};
// 绘制顺序；眉和睫毛先写模板，头发在模板处半透明
const ORDER = { mouthin: 1, tongue: 2, teeth: 3, lipline: 5, white: 1, lidshade: 2, iris: 3, spark: 4, crease: 5, mline: 5, noseside: 5, lash: 6, brow: 6, hair: 10, band: 12 };

// 眼白露出来的地方盖章，虹膜和高光只画在章里，视线转到头也不会穿出眼眶；口腔同理，牙和舌只画在张开的口里
const STAMP = { iris: [128, 0], spark: [128, 0], mouthin: [64, 1], tongue: [64, 0], teeth: [64, 0] };

const col = h => { const c = new THREE.Color(); c.setStyle(h, THREE.LinearSRGBColorSpace); return c; };   // 直接当 sRGB 数值用，不做转换

const VERT = /* glsl */`

#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
uniform float uPush; uniform float uLid; uniform float uGaze; uniform float uGazePush;                 // 视线偏得越多，虹膜越往前提，不会陷进眼白
 uniform float uHeadZ;
varying vec3 vN; varying vec3 vView; varying vec3 vRest; varying float vRel;
attribute float _sb; varying float vSb;
#ifdef K_SKIN
  attribute vec3 _fc; varying vec3 vFc; varying vec3 vRN;
#endif
#ifdef K_NOSE
  attribute vec3 _fc; varying float vSideFlag; uniform float uAz;
#endif
#ifdef K_UV
  varying vec2 vUv2;
#endif
#ifdef K_PN
  attribute vec3 _pn; varying vec3 vPn;
#endif
#ifdef K_COVER
  attribute float _cv; varying float vCv; uniform float uSitBack;
#endif
#ifdef K_BL
  attribute float _bl; varying float vBl;
#endif
#ifdef K_CL
  attribute vec4 _cl; varying vec3 vCl;
#endif
#ifdef K_HAIR
  attribute vec3 _pn; attribute vec4 _ha; attribute vec4 _hb; attribute vec2 _hc;
  varying vec3 vPn; varying vec3 vPr; varying vec4 vHa; varying vec4 vHb; varying vec2 vHc;
#endif
#ifdef OUTLINE
  attribute vec3 _on; attribute float _bk; uniform float uLineMax; uniform float uLineWorld; uniform float uLineMin; uniform float uLineW; uniform float uLinePush; uniform float uLineBack; varying float vOw;
#endif
void main(){
  vec3 transformed = position; vRest = position;
  #ifdef K_COVER
    vCv = _cv; transformed -= normal * smoothstep(.12, .7, _cv) * .009;               // 衣服里的皮肤收细一点
  #endif
  #ifdef K_NOSE
    if (abs(_fc.x) < .5) transformed.x += uAz < 0. ? .0015 : -.0015;            // 短竖线靠到背光侧，接在鼻影的内下角
  #endif
  vec3 nrm = normal;
  #ifdef OUTLINE
    nrm = _on;
  #endif
  #include <morphtarget_vertex>
  #include <skinbase_vertex>
  mat3 sm = mat3(1.);
  #ifdef USE_SKINNING
    mat4 skinM = bindMatrixInverse * (skinWeight.x*boneMatX + skinWeight.y*boneMatY + skinWeight.z*boneMatZ + skinWeight.w*boneMatW) * bindMatrix;
    transformed = (skinM * vec4(transformed, 1.)).xyz; sm = mat3(skinM);
  #endif
  vN = mat3(modelMatrix) * (sm * nrm); vSb = _sb;
  vec4 mv = modelViewMatrix * vec4(transformed, 1.);
  #ifdef OUTLINE
    vOw = length(_on); float bk = _bk;
    #ifdef K_EYE
      float mid = (1. - smoothstep(.019, .033, abs(position.x))) * step(.05, position.z); vOw *= mix(1., smoothstep(.1, .3, vOw), mid * step(1.395, position.y));      // 鼻梁上很细的线不画
    #endif
    vec3 nv = normalize(mat3(viewMatrix) * vN + 1e-6);
    // 近处等屏幕宽（画面高度的固定比例），远处等世界宽
    float hh = -mv.z / projectionMatrix[1][1]; float t = max(min(uLineWorld, uLineMax * hh), min(uLineMin * hh, uLineWorld * 2.2)) * uLineW * vOw;
    nv.z = min(nv.z, .15); mv.xyz += normalize(nv) * t; mv.xyz *= 1. + (bk * bk * uLineBack + .0003 - uLinePush) / max(-mv.z, .05);         // 沿视线往后推，屏幕位置不变，侧脸轮廓的线才不会缩进皮肤里
  #endif
  #ifdef K_STAMP
    float lidPush = -.004*uLid;                                              // 下眼皮抬起来时章往里收，虹膜不会盖到下眼皮外面
  #else
    float lidPush = 0.;
  #endif
  mv.xyz *= 1. - (uPush + uGazePush*uGaze + lidPush) / max(-mv.z, .05);
  #ifdef K_COVER
    mv.xyz *= 1. + max(smoothstep(0., .3, _cv) * .035, uSitBack * smoothstep(.41, .45, position.y) * step(position.y, .9) * step(abs(position.x), .135) * .014) / max(-mv.z, .05);      // uSitBack：穿裙子坐着时大腿也往后让
                           // 袖管、裤管里的皮肤往后让，不从布里顶出来
  #endif
  vView = mv.xyz; vRel = -mv.z - uHeadZ;
  gl_Position = projectionMatrix * mv;
  #ifdef K_HAIR
    // 内层和压在下面的暗边在深度上往后让一点，甩动时不从外层里顶出来
    float back = .004*_ha.x + .0006*_ha.y;
    vec4 far_ = projectionMatrix * vec4(mv.xy, mv.z - back, 1.); gl_Position.z = far_.z / far_.w * gl_Position.w; vRel += back;
  #endif
  #ifdef K_SKIN
    vFc = _fc; vRN = normal;
  #endif
  #ifdef K_NOSE
    vSideFlag = _fc.x;
  #endif
  #ifdef K_UV
    vUv2 = uv;
  #endif
  #ifdef K_BL
    vBl = _bl;
  #endif
  #ifdef K_CL
    vCl = _cl.rgb;
  #endif
  #ifdef K_PN
    vPn = mat3(modelMatrix) * (sm * _pn);
  #endif
  #ifdef K_HAIR
    vPr = _pn; vPn = mat3(modelMatrix) * (sm * _pn); vHa = _ha; vHb = _hb; vHc = _hc;
  #endif
}`;

const FRAG_COMMON = /* glsl */`
#include <common>
uniform vec3 uLit, uDark, uDeep, uHi, uBlush, uEdge; uniform vec3 uL;          // uL：世界空间指向灯
uniform vec3 uLn; uniform vec3 uLh;                                                        // 头部空间的灯
uniform vec3 uCh;                                                        // 头部空间的镜头方向
uniform sampler2D uPre; uniform vec2 uRes; uniform vec2 uPreRes; uniform float uPxPerM; uniform float uPreOn; uniform float uRim;
varying vec3 vN; varying vec3 vView; varying vec3 vRest; varying float vRel; varying float vSb;
float aas(float e, float x){ float w = max(fwidth(x)*.75, 1e-5); return smoothstep(e-w, e+w, x); }
vec4 outc(vec3 c, float a){ c = clamp(c, 0., 1.); return linearToOutputTexel(vec4(mix(pow((c+.055)/1.055, vec3(2.4)), c/12.92, vec3(lessThanEqual(c, vec3(.04045)))), a)); }
// 眼睛、睫毛、眉：镜头转到脑后（头部空间，离正前超过 120 度）就不画，远侧那只转过侧面一点就不画，免得从鬓发和脸的细缝里漏出一点黑
bool eyeBehind(){ return uCh.z < -.5 || dot(uCh.xz, vec2(sign(vRest.x)*.35, .94)) < -.45; }
// 屏幕空间投影：把自己往灯的方向挪一段，看那里有没有更靠前的头发
float shadowOf(float dist, float lo, float hi, float wantHair){
  if (uPreOn < .5) return 0.;
  vec2 lv = (viewMatrix * vec4(uL, 0.)).xy; lv = lv / max(length(lv), .35);
  vec2 uv = gl_FragCoord.xy / uRes + lv * dist * uPxPerM / -vView.z / uRes;
  vec2 st = uv * uPreRes - .5; vec2 b = floor(st), f = st - b; float s = 0.;
  for (int j=-1;j<=2;j++) for (int i=-1;i<=2;i++){
    vec2 q = texelFetch(uPre, ivec2(clamp(b + vec2(i,j), vec2(0.), uPreRes-1.)), 0).rg;
    float d = vRel - q.r; float h = step(wantHair, q.g) * smoothstep(lo*.6, lo, d) * (1.-smoothstep(hi*.8, hi, d));
    float wx = i==-1 ? 1.-f.x : i==2 ? f.x : 1.; float wy = j==-1 ? 1.-f.y : j==2 ? f.y : 1.; s += h*wx*wy;
  }
  return smoothstep(.25, .75, s/9.);
}
// 同样的投影，指定谁投（编号范围）：头发 1、布料 .75、皮肤 .5；方向以竖直为主，免得影子在胳膊腿的受光边缺一角
float castOf(float dist, float id0, float id1, float lo0, float lo, float hi, float clothMore, float skinMore){
  if (uPreOn < .5) return 0.;
  vec2 lv = (viewMatrix * vec4(uL, 0.)).xy; lv.x *= .45; lv = lv / max(length(lv), .35);
  vec2 uv = gl_FragCoord.xy / uRes + lv * dist * uPxPerM / -vView.z / uRes;
  vec2 st = uv * uPreRes - .5; vec2 b = floor(st), f = st - b; float s = 0.;
  for (int j=-1;j<=2;j++) for (int i=-1;i<=2;i++){
    vec2 q = texelFetch(uPre, ivec2(clamp(b + vec2(i,j), vec2(0.), uPreRes-1.)), 0).rg;
    float d = vRel - q.r - clothMore * step(.7, q.g) - skinMore * step(q.g, .6); float h = step(id0, q.g) * step(q.g, id1) * smoothstep(lo0, lo, d) * (1.-smoothstep(hi*.8, hi, d));
    float wx = i==-1 ? 1.-f.x : i==2 ? f.x : 1.; float wy = j==-1 ? 1.-f.y : j==2 ? f.y : 1.; s += h*wx*wy;
  }
  return smoothstep(.25, .75, s/9.);
}
// 等宽边缘光：沿视空间法线往外挪固定像素，深度跳变处就是边
float rim(vec3 nv, float px){
  if (uPreOn < .5) return 0.;
  float l = length(nv.xy); if (l < .25) return 0.;
  vec2 uv = (gl_FragCoord.xy + nv.xy/l * px * uRes.y) / uRes;
  float d = texelFetch(uPre, ivec2(clamp(uv, 0., .9999) * uPreRes), 0).r - vRel;
  return smoothstep(.018, .03, d);
}`;

const FRAG = {
  skin: /* glsl */`
varying vec3 vFc; varying vec3 vRN; uniform float uNeckLine; uniform sampler2D uFaceMap; uniform float uAz; uniform float uBlushK;
void main(){
  // vFc = 脸红, 下颌线（用设计线，下巴底面和脖子一直在影里）, 是不是脸（耳朵为 0）
  float sb = (vSb - .5) * 4.;
  // 脸影：手画的阈值图（tools/facemap.py），只跟灯的水平方位走，和镜头无关。灯在她左边时整张镜像
  float sg = uAz < 0. ? 1. : -1., x = vRest.x * sg, ux = abs(x) + .6*max(0., .075 - vRest.z);
  float u = sign(x) * 1.4*ux/(ux + .06), v = (vRest.y - 1.27)/.22;
  float T = texture2D(uFaceMap, vec2(u*.5+.5, v)).r;
  float face = 1. - aas(0., abs(uAz)/PI - T);
  // 耳朵：耳窝的形是固定的；灯转到另一侧时整只在影里
  // 耳朵：耳窝的形是固定的；灯转到另一侧时整只一起进影（按整只耳朵的朝向算，不按每个面，免得碎）
  float earL = dot(normalize(vec2(sign(vRest.x), .25)), normalize(uLh.xz + 1e-5));
  float ear = aas(0., dot(normalize(vRN), vec3(-.04, .932, .36)) + sb) * aas(-.42, earL);
  float lit = mix(ear, min(face, aas(0., vFc.y)), step(.5, vFc.z));
  // 脖子：下颌投影，下缘斜着放出一块亮面，随灯左右倾
  float neck = smoothstep(-.55, -.75, vFc.y) * vFc.z;
  float nl = aas(0., uNeckLine - vRest.y - .55*uLn.x*vRest.x + 6.*vRest.x*vRest.x) * aas(-.2, dot(normalize(vec2(vRest.x, vRest.z + .006)), normalize(uLn.xz + 1e-5)));
  lit = max(lit, neck * nl);
  float s = lit * (1. - shadowOf(.0085, .003, .075, .9));
  float bl = min(vFc.x * vFc.z * uBlushK, 1.);                                 // uBlushK：腮红深浅，平时 1
  vec3 c = mix(uDark * mix(vec3(1.), uBlush/uLit, bl*.45), mix(uLit, uBlush, bl), s);
  gl_FragColor = outc(c, 1.);
}`,
  // 身体皮肤：代理法线分亮暗两层，交界一窄条偏红；脖子上段和头用同一套式子，接缝看不出；袖口、裤口、下巴往皮肤上投影
  body: /* glsl */`
varying vec3 vPn; varying float vCv; uniform float uNeckLine; uniform float uTermBody; uniform float uSeam;
#ifdef K_BL
varying float vBl;
#endif
void main(){
  float d = dot(normalize(vPn), uL) + (vSb-.5)*2.5 - uTermBody;
  vec2 hl = normalize(uLn.xz + 1e-5);
  float nk = min(uNeckLine - vRest.y - .55*uLn.x*vRest.x + 6.*vRest.x*vRest.x, .05*(dot(normalize(vec2(vRest.x, vRest.z + .006)), hl) + .2));
  float w = smoothstep(uSeam - .040, uSeam - .016, vRest.y) * step(abs(vRest.x), .075);      // uSeam：脖子接缝的高度
  float f = mix(d*.05, nk, w), lit = aas(0., f);
  float s = lit * (1. - shadowOf(.0085, .003, .075, .9));
  // 衣边在胳膊腿上的影：中间深、往两侧收浅，下缘是一道弧；衣服里面整片是影
  float rd = clamp((mat3(viewMatrix)*normalize(vPn)).z, 0., 1.);
  s *= 1. - castOf(mix(.006, .034, rd*rd*(1.6-.6*rd)), .4, .8, -.022, -.014, .13, 0., mix(.055, 9., w)); s *= 1. - smoothstep(.03, .10, vCv) * step(.085, max(abs(vRest.x), .9 - vRest.y));
  float own = 1. - smoothstep(uSeam - .030, uSeam - .008, vRest.y);
  if (own > 0.) s *= 1. - castOf(.022, .4, .6, .020, .030, .16, 0., 0.) * own;
  vec3 lt = uLit, dk = uDark;
  #ifdef K_BL
    float bl = smoothstep(0., 1., vBl)*.8; lt = mix(lt, uBlush, bl); dk = mix(dk, dk*vec3(.985,.90,.885), bl);      // 手指、关节、脚趾、脚掌的红晕，亮处偏粉，影里只深一点点
  #endif
  vec3 c = mix(dk, lt, s);
  c = mix(c, uEdge, s * (1. - smoothstep(.0, .055, d)) * (1.-w) * .8);
  gl_FragColor = outc(c, 1.);
}`,
  // 头发（hair2 版）。_HA = 里层, 背面, 沿发缕 0~1, 缝以下 0~1；_HB = 影子靠哪边, 影子宽, 遮蔽, 刘海；_HC = 是否已散开, 发缕编号
  hair: /* glsl */`
varying vec3 vPn; varying vec3 vPr; varying vec4 vHa; varying vec4 vHb; varying vec2 vHc; varying vec2 vUv2;
uniform float uThroughNow; uniform float uAo; uniform float uTermHair; uniform float uHiY;
float h11(float p){ p = fract(p*.1031); p *= p+33.33; p *= p+p; return fract(p); }
// 一片竖的高光：上宽下尖，上缘斜；m 横向毫米、y 高度毫米（0 在片的中间）
float shard(float m, float y, float w, float h){ float t = (y + .22*m)/h; return (1.-smoothstep(.55, 1., t))*w*clamp((t + 1.)/1.35, 0., 1.) - abs(m + .10*(y - h)); }
// 一组：一大片、旁边一中片，再各带一根细的
float group(float m, float y, float k, float q){ m /= k; y /= k; float o = shard(m, y, 10.5 - 2.*q, 29. - 5.*q);
  o = max(o, shard(m - 20.5 - 3.*q, y - 6. + 13.*q, 3. + 5.5*(1.-q), 15. + 6.*(1.-q))); if (q < .7) o = max(o, shard(m + 16., y + 4., 1.6, 15.)); o = max(o, shard(m - 33. + 52.*q, y + 2. - 6.*q, 1.4, 11.)); return o*k; }
void main(){
  float inner = vHa.x, under = vHa.y, V = vHa.z, Q = vHa.w, side = vHb.x*2.-1., sw = vHb.y, ao = vHb.z, bang = vHb.w, U = vUv2.x;
  vec3 pn = normalize(vPn), n = normalize(vN); float d = dot(pn, uL);
  float lit = aas(uTermHair, d), dim = 1.-smoothstep(-.75, .0, d);         // 不整片劈开；背光时顺发缕的影子变宽
  // 顺着发缕的影：从缝口一个尖开始，往发尾变宽，贴着一侧
  float e = side > 0. ? 1.-U : U, w = (sw + dim*.22)*smoothstep(.02, .8, Q)*step(.1, abs(side)); float wedge = (1.-aas(0., e - w))*step(.004, w);
  float occ = aas(uAo, ao), cs; { vec3 nv = normalize(mat3(viewMatrix)*n); cs = shadowOf(.0055, .0045 + .0055*length(nv.xy)/max(nv.z, .1), .09, .9)*smoothstep(.40, .66, nv.z); }      // 斜着看的面放宽深度差，免得自己投自己
  float pa = occ*(1.-wedge)*(1.-aas(.5, under))*(1.-aas(.5, inner)), key = lit*(1.-cs), sh = key*pa;
  vec3 c = mix(uDark, uLit, sh);
  c = mix(c, uDark*vec3(.90,.87,.85), (1.-lit)*(1.-pa)*.8);                 // 背光处里层再深一点
  c = mix(c, uDeep, aas(.5, inner)*(1.-aas(.30, ao))*.55);
  // 高光：钉在头发上的一圈，每隔一段一块光斑带两三根细线，不跟镜头滑
  float az = atan(vRest.x, vRest.z - .008), y = (vRest.y - uHiY)*1000., hi = -9.;
  // 几组竖片，大小拉开、中间留空：两侧各一大组，后面一大一小，刘海中间一小撮（参考原图 01、05）
  float m = az*150.;
  if (bang > .5) { hi = max(hi, group(m - 6., y + 6., .60, .35)); hi = max(hi, shard(m + 47., y + 2., 1.7, 11.)); hi = max(hi, shard(m + 53., y - 1., 1.1, 7.)); hi = max(hi, shard(m - 58., y + 1., 2.6, 13.)); }
  else for (int i=0;i<6;i++){ vec4 g = i==0 ? vec4(-150., 2., 1.18, 0.) : i==1 ? vec4(160., 5., 1.05, .3) : i==2 ? vec4(-268., -9., .50, 1.) : i==3 ? vec4(272., -5., .58, .8) : i==4 ? vec4(-392., 6., 1.12, .2) : vec4(415., -6., .60, 1.);      // 位置、高低、大小、片形
    float sd = i==1 || i==2 || i==5 ? -1. : 1.; hi = max(hi, group((m - g.x)*sd, y - g.y, g.z, g.w)); }
  float hv = clamp(hi/max(length(fwidth(vRest))*1000., 1e-3)+.5, 0., 1.)*pa*(1.-cs)*step(abs(y), 60.);
  c = mix(c, mix(mix(uDark, uLit, .55), uHi, key), hv*.95);
  c = mix(c, uHi, rim(normalize(mat3(viewMatrix)*n), .0042) * uRim * mix(.2, 1., key) * (1.-aas(.5, inner)) * (1.-smoothstep(.0, .25, Q)) * smoothstep(1.42, 1.47, vRest.y));      // 边光只留在圆顶上
  float a = 1.;
  #ifdef THROUGH
    if (uPreOn > .5 && vRel > texelFetch(uPre, ivec2(gl_FragCoord.xy/uRes*uPreRes), 0).r + .0018) discard;
    a = mix(1., uThroughNow, step(.5, bang));
  #endif
  gl_FragColor = outc(c, a);
}`,
  cloth: /* glsl */`
#ifdef K_PN
varying vec3 vPn; uniform float uTermBody; uniform float uPnMix;           // uPnMix：坐下时裙褶撑开，明暗改按布面实际朝向算
#endif
#ifdef K_CL
varying vec3 vCl;
#endif
void main(){
  vec3 n = normalize(vN); float lit;
  #ifdef K_PN
    lit = aas(uTermBody, dot(normalize(mix(normalize(vPn), n, uPnMix)), uL) + (vSb-.5)*7.*(1.-.75*uPnMix)) * (1.-shadowOf(.009, .0015, .06, .9));
    #ifndef NO_CAST
      lit *= 1.-castOf(.016, .4, .8, .014, .022, .2, .022, 0.);                  // 小件不接胳膊和别的布投来的影，鞋口、领边不出小灰斑
    #endif
    if (!gl_FrontFacing) { lit = 0.; n = -n; }
  #else
    lit = min(aas(-1., (vSb-.5)*4.), aas(-.35, dot(n, uL)));                              // 头带、凳子：头带两端被鬓发压着的灰影烘在 _SB 里，边是直的
  #endif
  vec3 c = mix(uDark, uLit, lit);
  #ifdef K_CL
    c *= vCl;
  #endif
  #ifndef NO_RIM
    c = mix(c, vec3(1.), rim(normalize(mat3(viewMatrix)*n), .0042) * uRim * mix(.29, 1., lit));      // 小件布料（蝴蝶结、领子、鞋袜）不加，窄面上会碎成一格一格
  #endif
  gl_FragColor = outc(c, 1.);
}`,
  flat: /* glsl */`
uniform float uTakeShadow; uniform float uEye; uniform float uFront; uniform float uKneeLine; uniform vec2 uKnee; uniform float uKneeY;
void main(){ vec3 c = uLit;
  if (uEye > .5 && eyeBehind()) discard;
  if (uFront > .5 && !gl_FrontFacing) discard;                              // 皮肤上的细线只从正面看得见
  // 膝窝的两笔只在腿伸直时有，弯起来贴不住腿面
  if (uKneeLine > .5 && abs(vRest.y - uKneeY) < .08 && (vRest.x > 0. ? uKnee.x : uKnee.y) > 32.) discard;
  if (uTakeShadow > .5) c = mix(c, uDark, shadowOf(.0085, .003, .075, .9)); gl_FragColor = outc(c, 1.); }`,
  iris: /* glsl */`
uniform sampler2D uMap; varying vec2 vUv2;
void main(){ vec4 t = texture2D(uMap, vUv2); if (t.a < .5 || eyeBehind()) discard; gl_FragColor = outc(t.rgb, 1.); }`,
  nose: /* glsl */`
varying float vSideFlag;
void main(){
  // 原图里鼻头那一小笔竖线，固定在鼻头上。鼻影在脸影阈值图里，不在这
  if (abs(vSideFlag) > .5 || abs(vRest.y - 1.3718) > .0032) discard; gl_FragColor = outc(uLit, 1.);
}`,
  line: /* glsl */`
varying float vOw;
void main(){
  if (vOw < .03) discard; gl_FragColor = outc(uLit, 1.); }`,
  pre: /* glsl */`
uniform float uId; void main(){ gl_FragColor = vec4(vRel, uId, 0., 1.); }`,
};

export function createToon(renderer, opt = {}) {
  const G = {                                                             // 所有材质共用
    uL: { value: new THREE.Vector3(-.4, .6, .7).normalize() }, uLh: { value: new THREE.Vector3(0, .5, 1) }, uLn: { value: new THREE.Vector3(0, .5, 1) }, uCh: { value: new THREE.Vector3(0, 0, 1) },
    uPre: { value: null }, uRes: { value: new THREE.Vector2(1, 1) }, uPreRes: { value: new THREE.Vector2(1, 1) }, uPxPerM: { value: 1 }, uPreOn: { value: 1 },
    uHeadZ: { value: 0 }, uFaceMap: { value: null }, uAz: { value: 0 }, uSitBack: { value: 0 }, uBlushK: { value: 1 }, uGaze: { value: 0 }, uLid: { value: 0 }, uTerm: { value: opt.term ?? -.12 }, uTermBody: { value: opt.termBody ?? -.30 }, uTermHair: { value: opt.termHair ?? -1.5 }, uHiY: { value: 1.512 }, uRim: { value: opt.rim ?? .6 }, uHiLevel: { value: .47 }, uAo: { value: .30 }, uThrough: { value: .32 }, uThroughNow: { value: .32 }, uNeckLine: { value: 1.272 }, uKnee: { value: new THREE.Vector2(0, 0) }, uKneeY: { value: .453 }, uSeam: { value: 1.2661 },
    uLineWorld: { value: opt.lineWorld ?? .0016 },                       // 世界线宽（米），原图三张量出来都是 1.2 到 2 毫米
    uLineMax: { value: opt.lineMax ?? .0082 },                            // 线宽上限（画面半高的比例）
    uLineMin: { value: 0 }, lineMin: opt.lineMin ?? .0017,             // 远看时线宽的下限（占画面高的比例，900 高约 1.5 像素）：原图全身线宽约占图高的千分之二，不随人变小
  };
  const preScale = opt.preScale ?? 1;
  const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: true, generateMipmaps: false });
  G.uPre.value = rt.texture;
  let headBone = null; const headOff = new THREE.Vector3(0, .1, 0); const PRE = 1, headC = new THREE.Vector3(), V = new THREE.Vector3(), Q = new THREE.Quaternion();

  function make(kind, s = {}, extra = {}, defines = {}) {
    const { lineMin, ...GU } = G, uni = { ...GU, uPush: { value: s.push || 0 }, uGazePush: { value: kind === 'iris' || s.spark ? .004 : 0 }, ...extra };
    for (const [k, n] of [['uLit', s.lit || s.color], ['uDark', s.dark || s.shadow], ['uDeep', s.deep], ['uHi', s.hi], ['uBlush', s.blush], ['uEdge', s.edge]]) uni[k] = { value: col(n || '#ffffff') };
    const D = { ...defines }; if (s.warp) D.K_EYE = 1; if (s.stamp) D.K_STAMP = 1; if (kind === 'body') D.K_PN = D.K_COVER = 1; if (s.cover) D.K_COVER = 1; if (s.asHair) { D.K_HAIR = 1; D.K_UV = 1; } if (kind === 'skin') D.K_SKIN = 1; if (s.rim === 0) D.NO_RIM = D.NO_CAST = 1; if (s.rim === false) D.NO_RIM = 1; if (kind === 'hair') { D.K_HAIR = 1; D.K_UV = 1; } if (kind === 'iris') D.K_UV = 1; if (kind === 'nose') D.K_NOSE = 1;
    return new THREE.ShaderMaterial({ name: kind, uniforms: uni, defines: D, vertexShader: VERT, fragmentShader: FRAG_COMMON + FRAG[kind], toneMapped: false });
  }
  function clone(mesh, geo, mat, order) {                                  // 同骨架同形变的附加层（描边、预通道、透发）
    const m = mesh.isSkinnedMesh ? new THREE.SkinnedMesh(geo, mat) : new THREE.Mesh(geo, mat);
    if (mesh.isSkinnedMesh) m.bind(mesh.skeleton, mesh.bindMatrix);
    m.morphTargetInfluences = mesh.morphTargetInfluences; m.morphTargetDictionary = mesh.morphTargetDictionary; m.frustumCulled = false; m.renderOrder = order; m.userData.layer = true; mesh.parent.add(m); m.position.copy(mesh.position); return m;
  }
  function lineGeo(g) {                                                    // 描边只要线宽不为零的面
    const on = g.attributes._on, ps = g.attributes.position; if (!on) return null; const n = on.count, w = new Uint8Array(n), ix = g.index.array, o = [];
    for (let i = 0; i < n; i++) w[i] = Math.hypot(on.getX(i), on.getY(i), on.getZ(i)) > .02 || Math.abs(ps.getX(i)) < .006 && Math.abs(ps.getY(i) - 1.3365) < .008 && ps.getZ(i) > .05 ? 1 : 0;      // 唇缝处平时不描，正侧面要用，面得留着
    for (let i = 0; i < ix.length; i += 3) if (w[ix[i]] | w[ix[i + 1]] | w[ix[i + 2]]) o.push(ix[i], ix[i + 1], ix[i + 2]);
    if (!o.length) return null;
    const r = new THREE.BufferGeometry(); for (const k in g.attributes) r.setAttribute(k, g.attributes[k]); r.morphAttributes = g.morphAttributes; r.morphTargetsRelative = g.morphTargetsRelative; r.setIndex(new THREE.BufferAttribute(n > 65535 ? new Uint32Array(o) : new Uint16Array(o), 1)); return r;
  }
  // 五官没有任何跟镜头走的变形、藏线、收短：都长死在脸上，侧脸靠鼻梁自然挡（用户 2026-12-30 定；预设也是这样）
  // 载入时对脸部零件做一次的固定修整，只跟模型位置有关，和镜头无关
  const sst = THREE.MathUtils.smoothstep, FIT = {
    // 睫毛外梢原来飘在皮肤外 3 毫米多，侧脸时会从鼻梁后面露出一撮：沿前后方向贴到离皮肤 0.8 毫米，正面看不变
    lash(g, skin) {
      if (!skin) return; const S = skin.attributes.position, I = skin.index.array, tri = [], v = [0, 1, 2].map(() => new THREE.Vector3()), n = new THREE.Vector3();
      for (let i = 0; i < I.length; i += 3) { v.forEach((q, k) => { q.fromBufferAttribute(S, I[i + k]); q.x = Math.abs(q.x); }); if (v.every(q => q.x > .056 && q.x < .104 && q.y > 1.388 && q.y < 1.434 && q.z > .05)) { n.subVectors(v[1], v[0]).cross(v[2].clone().sub(v[0])).normalize(); if (Math.abs(n.z) > .05) tri.push([v[0].clone(), n.clone()], v.map(q => q.clone())); } }
      const P = g.attributes.position; for (let i = 0; i < P.count; i++) {
        const x = Math.abs(P.getX(i)), y = P.getY(i), z = P.getZ(i), k = sst(x, .064, .074); if (k <= 0) continue; let top = -1;
        for (let t = 0; t < tri.length; t += 2) {
          const [a, b, c] = tri[t + 1], d = (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y), u = ((x - a.x) * (c.y - a.y) - (c.x - a.x) * (y - a.y)) / d, w = ((b.x - a.x) * (y - a.y) - (x - a.x) * (b.y - a.y)) / d; if (u < -.01 || w < -.01 || u + w > 1.01) continue;
          const [o, m] = tri[t], sz = o.z - ((x - o.x) * m.x + (y - o.y) * m.y) / m.z; top = Math.max(top, sz + .0004 / Math.max(Math.abs(m.z), .15));
        }
        if (top > 0 && z > top) P.setZ(i, z + (top - z) * k);
      }
    },
    // 嘴线往唇缝里收：正面看不变，侧过去远处那半边由嘴唇自然挡住，不剩一小坨。抿嘴、撅嘴、波浪嘴的线本来就细，收少一点，俯视才不会没了
    mline(g, skin, names = {}) {
      const P = g.attributes.position, idx = []; for (let i = 0; i < P.count; i++) { const x = Math.abs(P.getX(i)); if (x < .03 && P.getY(i) < 1.352) { P.setZ(i, P.getZ(i) - (.0008 + .0004 * sst(x, .005, .010))); idx.push(i); } }
      for (const [k, d] of [['m_hide', .0008], ['m_press', .0006], ['m_wave', .0005], ['m_line', .0004]]) { const M = (g.morphAttributes.position || [])[names[k]]; if (M) for (const i of idx) M.setZ(i, M.getZ(i) + d); }
    },
    // 描边：唇缝那 3 毫米原来没有线宽，补上；鼻子到嘴的中线往后推，只有真成了外轮廓才看得见，不在脸里多描一道
    face(g) {
      const P = g.attributes.position, O = g.attributes._on; if (!O) return; const b0 = g.attributes._bk, B = new THREE.BufferAttribute(new Float32Array(P.count), 1); for (let i = 0; i < P.count; i++) B.setX(i, b0.getX(i)); g.setAttribute('_bk', B);      // 原来是 0–1 的字节，存不下更大的值
      for (let i = 0; i < P.count; i++) {
        const x = Math.abs(P.getX(i)), y = P.getY(i); if (x > .034 || P.getZ(i) < .1 || y < 1.300 || y > 1.43) continue;
        const mid = 1 - sst(x, .019, .033), lip = (1 - sst(x, .008, .017)) * sst(y, 1.3245, 1.330) * (1 - sst(y, 1.342, 1.3475));
        if (lip > 0) { const n = new THREE.Vector3(O.getX(i), O.getY(i), O.getZ(i)), w = n.length(); if (w > 1e-4) n.divideScalar(w); n.lerp(new THREE.Vector3(0, 0, 1), w > 1e-4 ? .85 * lip : 1).normalize().multiplyScalar(Math.max(w, lip)); O.setXYZ(i, n.x, n.y, n.z); }
        B.setX(i, Math.max(B.getX(i), 2.4 * mid * sst(y, 1.300, 1.314) * (1 - sst(y, 1.402, 1.425))));
      }
    },
  };
  const headLight = (o, w) => {                                             // 灯转到头部空间；绕到侧后方时停在固定影形。返回没限制过的方位角
    o.copy(w).applyQuaternion(Q); const a = Math.atan2(o.x, o.z), b = 1.3 * Math.tanh(a / 1.3), r = Math.hypot(o.x, o.z) || 1; return o.set(Math.sin(b), o.y / r, Math.cos(b)), a; };
  const faceL = { value: new THREE.Vector3(-.4, .6, .7).normalize() };
  const api = {
    uniforms: G, materials: {}, lines: [], target: rt,
    apply(root, { head } = {}) {
      if (head) { headBone = head; root.updateMatrixWorld(true); head.getWorldPosition(headOff); headOff.set(0 - headOff.x, 1.425 - headOff.y, .004 - headOff.z); }      // 头的参考点固定在静止时的 (0, 1.425, .004)
      const list = []; if (Array.isArray(root)) list.push(...root); else root.traverse(o => { if (o.isMesh && !o.userData.layer) list.push(o); });
      const skinG = list.find(m => m.material.name === 'face')?.geometry;
      for (const mesh of list) {
        const name = mesh.material.name, s = MATERIALS[name]; if (name === 'form') { mesh.visible = false; mesh.geometry.setIndex([]); console.warn('form 不该出现在网页里，已经去掉'); continue; } if (!s) { console.warn('没有登记的材质', name); continue; }
        mesh.frustumCulled = false; mesh.renderOrder = ORDER[name] ?? 0; const g = mesh.geometry; FIT[name]?.(g, skinG, mesh.morphTargetDictionary);
        for (const a of ['_sb', '_bk']) if (!g.attributes[a]) g.setAttribute(a, new THREE.BufferAttribute(new Float32Array(g.attributes.position.count).fill(a === '_sb' ? .5 : .25), 1));
        const ex = s.kind === 'skin' ? { uL: faceL } : {}; if (s.kind === 'iris') { const t = mesh.material.map; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; t.needsUpdate = true; ex.uMap = { value: t }; }
        if (s.kind === 'flat') { ex.uTakeShadow = { value: s.shadow ? 1 : 0 }; ex.uEye = { value: ['white', 'lidshade', 'spark', 'lash', 'crease', 'brow'].includes(name) ? 1 : 0 }; ex.uFront = { value: s.front ? 1 : 0 }; ex.uKneeLine = { value: s.knee ? 1 : 0 }; }
        if (s.kind === 'cloth') ex.uPnMix = { value: 0 };
        const m = make(s.kind, s, ex, { ...(s.kind === 'cloth' && g.attributes._pn && name !== 'band' ? { K_PN: 1 } : {}), ...(s.kind === 'body' && g.attributes._bl ? { K_BL: 1 } : {}), ...(s.kind === 'cloth' && g.attributes._cl ? { K_CL: 1 } : {}) }); mesh.material = m; api.materials[name] = m;
        if (['flat', 'iris', 'nose'].includes(s.kind) || name === 'ear' || (s.kind === 'cloth' && name !== 'band' && !name.startsWith('seat'))) m.side = THREE.DoubleSide;      // 单层的布，从袖口裤口往里看是暗面
        if (s.through) { m.stencilWrite = true; m.stencilRef = 1; m.stencilFunc = THREE.AlwaysStencilFunc; m.stencilZPass = THREE.ReplaceStencilOp; }
        const sp = STAMP[name]; if (sp) { m.stencilWrite = true; m.stencilRef = m.stencilFuncMask = m.stencilWriteMask = sp[0]; if (sp[1]) { m.stencilFunc = THREE.AlwaysStencilFunc; m.stencilZPass = THREE.ReplaceStencilOp; } else { m.stencilFunc = THREE.EqualStencilFunc; if (sp[0] === 64) { m.depthFunc = THREE.AlwaysDepth; m.depthWrite = false; } } }
        if (name === 'white') { const a = make('flat', { ...s, push: .004, stamp: 1 }, ex); a.side = THREE.DoubleSide; a.colorWrite = a.depthWrite = false; a.stencilWrite = true; a.stencilRef = a.stencilFuncMask = a.stencilWriteMask = 128; a.stencilFunc = THREE.AlwaysStencilFunc; a.stencilZPass = THREE.ReplaceStencilOp; clone(mesh, g, a, .5); }      // 章用稍微靠前的一份眼白盖，虹膜下缘压在下眼皮上的那一线也留着
        if (s.kind === 'hair') {
          m.stencilWrite = true; m.stencilRef = 1; m.stencilFunc = THREE.NotEqualStencilFunc;
          const t = make('hair', s, {}, { THROUGH: 1 }); t.stencilWrite = true; t.stencilRef = 1; t.stencilFunc = THREE.EqualStencilFunc; t.stencilZPass = THREE.IncrementStencilOp;
          t.blending = THREE.CustomBlending; t.blendSrc = THREE.SrcAlphaFactor; t.blendDst = THREE.OneMinusSrcAlphaFactor; t.blendSrcAlpha = THREE.OneFactor; t.blendDstAlpha = THREE.OneFactor; clone(mesh, g, t, mesh.renderOrder + 1);
        }
        if (s.lineW) {
          const lg = lineGeo(g); if (lg) {
            const l = make('line', { color: s.line, push: s.push, warp: s.warp, asHair: s.kind === 'hair', cover: s.kind === 'body' }, { uLineW: { value: s.lineW }, uLinePush: { value: s.linePush || 0 }, uLineBack: { value: s.lineBack ?? .0045 } }, { OUTLINE: 1 }); l.side = THREE.BackSide; api.lines.push(l); clone(mesh, lg, l, s.kind === 'hair' || name === 'band' ? 13 : 7);
          }
        }
        if (['skin', 'body', 'hair', 'cloth'].includes(s.kind)) { const p = clone(mesh, g, make('pre', { warp: s.warp, asHair: s.kind === 'hair', cover: s.kind === 'body' }, { uId: { value: s.kind === 'hair' ? 1 : s.kind === 'cloth' && name !== 'band' ? .75 : .5 } }), 0); p.layers.set(PRE); }
      }
      return api;
    },
    // 开头把所有着色器一起交给显卡并行编，不等第一帧一个个排队编（占载入时间的大头）。预通道画到贴图上，要在那个目标下编
    async precompile(scene, camera) {
      const pre = [], main = []; scene.traverse(o => { if (o.isMesh) (o.layers.isEnabled(PRE) ? pre : main).push(o); }); const wait = [], go = L => { for (const o of L) { const kids = o.children; o.children = []; try { wait.push(renderer.compileAsync(o, camera, scene)); } finally { o.children = kids; } } };
      go(main); renderer.setRenderTarget(rt); go(pre); renderer.setRenderTarget(null); await Promise.race([Promise.all(wait), new Promise(r => setTimeout(r, 15000))]);
    },
    async loadFace(url) {                                                  // 脸影阈值图：512×512 uint16
      const a = new Uint16Array(await (await fetch(url)).arrayBuffer()), h = new Uint16Array(a.length); for (let i = 0; i < a.length; i++) h[i] = THREE.DataUtils.toHalfFloat(a[i] / 65535);
      const t = new THREE.DataTexture(h, 512, 512, THREE.RedFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; G.uFaceMap.value = t;
    },
    setLight(v, face = v) {                                                // 世界空间，指向灯。face：脸单独用的灯，不要跟着镜头转，不然鼻影和脸影会在脸上挪
      G.uL.value.copy(v).normalize(); faceL.value.copy(face).normalize(); },
    setSize() { renderer.getDrawingBufferSize(G.uRes.value); G.uPreRes.value.copy(G.uRes.value).multiplyScalar(preScale).floor(); rt.setSize(G.uPreRes.value.x, G.uPreRes.value.y); G.uLineMin.value = 2 * Math.max(G.lineMin, 1 / (renderer.getSize(new THREE.Vector2()).y || 1)); },
    render(scene, camera) {
      scene.updateMatrixWorld(); camera.updateMatrixWorld();
      if (headBone) {
        headC.copy(headOff).applyMatrix4(headBone.matrixWorld); V.copy(headC).applyMatrix4(camera.matrixWorldInverse); G.uHeadZ.value = -V.z;
        headBone.getWorldQuaternion(Q).invert(); G.uAz.value = headLight(G.uLh.value, faceL.value); headLight(G.uLn.value, G.uL.value);      // uLh：脸和耳朵；uLn：脖子，跟身体同一盏灯
        G.uCh.value.setFromMatrixPosition(camera.matrixWorld).sub(headC).applyQuaternion(Q).normalize();
        G.uThroughNow.value = 1 - (1 - G.uThrough.value) * THREE.MathUtils.smoothstep(G.uCh.value.z, .25, .62);      // 转到侧面时头发恢复不透明
      }
      G.uPxPerM.value = G.uRes.value.y * .5 * camera.projectionMatrix.elements[5];
      if (G.uPreOn.value > .5) {
        const bg = scene.background; scene.background = null; const c0 = renderer.getClearColor(new THREE.Color()), a0 = renderer.getClearAlpha();
        G.uPre.value = null; camera.layers.set(PRE); renderer.setRenderTarget(rt); renderer.setClearColor(new THREE.Color(9, 0, 0), 1); renderer.clear(); renderer.render(scene, camera);
        renderer.setRenderTarget(null); camera.layers.set(0); renderer.setClearColor(c0, a0); scene.background = bg; G.uPre.value = rt.texture;
      }
      renderer.render(scene, camera);
    },
    dispose() { rt.dispose(); },
  };
  return api;
}
