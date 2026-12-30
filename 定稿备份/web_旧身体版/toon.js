// 二次元渲染：按材质名分配材质，亮暗两色用 mix，描边、刘海影、边缘光、眉眼透发都在这里。
// 用法：const toon = createToon(renderer); toon.apply(gltf.scene, {head}); 每帧 toon.render(scene, camera)
import * as THREE from 'three';

// ---------------- 材质表：加身体衣服时只加行 ----------------
// kind：skin 脸和耳朵 / body 身体皮肤 / hair 头发 / cloth 布料（两段明暗，有代理法线就用）/ flat 平涂贴片 / iris 贴图平涂 / nose 鼻头小竖线
// line 描边色，lineW 描边粗细倍数（0 不描）；push 朝镜头提前的米数（贴片防穿插）；through 透过刘海可见
export const MATERIALS = {
  face:     { kind: 'skin', lit: '#FEE7D8', dark: '#EDB9A7', blush: '#FBB9AE', line: '#553229', lineW: 1, lineBack: .013 },
  ear:      { kind: 'skin', lit: '#EDB3A1', dark: '#DE9785', blush: '#FBB9AE', line: '#553229', lineW: 1 },
  skin:     { kind: 'body', lit: '#FEE7D8', dark: '#EDB9A7', edge: '#F6BFA9', line: '#553229', lineW: 1, lineBack: .03 },
  basetop:  { kind: 'cloth', lit: '#FAFAF8', dark: '#CBCEDA', line: '#4F3A35', lineW: 1, lineBack: .007 },
  baseshorts:{ kind: 'cloth', lit: '#FAFAF8', dark: '#CBCEDA', line: '#4F3A35', lineW: 1, lineBack: .007 },
  nail:     { kind: 'body', lit: '#FBD5C8', dark: '#E8AFA0', edge: '#F3BFAE', line: '#553229', lineW: 1, lineBack: .03 },      // 指甲，边缘细线是导出时加的 nailline
  nailline: { kind: 'flat', color: '#C98878', push: .002, front: true },
  bodyline: { kind: 'flat', color: '#8C5C50', push: .0006, front: true, knee: true },      // 身体上的小折线（膝窝、肘窝、指节）
  seat:     { kind: 'cloth', lit: '#EFE8DF', dark: '#D9CEC4', line: '#7A6A60', lineW: .9 },
  hair:     { kind: 'hair', lit: '#EFD094', dark: '#CDA26C', deep: '#C19560', hi: '#FCE9C4', line: '#4B3026', lineW: 1 },
  band:     { kind: 'cloth', lit: '#FAFAF8', dark: '#C9CDDB', line: '#4F3A35', lineW: .9, push: .0014, linePush: .0045 },
  shirt:    { kind: 'cloth', lit: '#FAFAF8', dark: '#C6CEE4', line: '#4F3A35', lineW: 1 },
  collar:   { kind: 'cloth', lit: '#FAFAF8', dark: '#C6CEE4', line: '#4F3A35', lineW: 1 },
  bow:      { kind: 'cloth', lit: '#4F78BE', dark: '#3A5A9A', line: '#26355C', lineW: 1 },
  white:    { kind: 'flat', color: '#FBFCFE', shadow: '#D9D5E0' },
  lidshade: { kind: 'flat', color: '#C9CCD8' },
  iris:     { kind: 'iris' },
  spark:    { kind: 'flat', color: '#FFFFFF' },
  lash:     { kind: 'flat', color: '#33201E', push: .0012, through: true },
  crease:   { kind: 'flat', color: '#8A5148', push: .0008 },
  brow:     { kind: 'flat', color: '#6E4A33', push: .0012, through: true },
  mline:    { kind: 'flat', color: '#5E3A34', push: .0006 },
  mouthin:  { kind: 'flat', color: '#8E4640' },
  noseside: { kind: 'nose', color: '#5E3A34', push: .0005 },
};
// 绘制顺序；眉和睫毛先写模板，头发在模板处半透明
const ORDER = { white: 1, lidshade: 2, iris: 3, spark: 4, crease: 5, mline: 5, noseside: 5, lash: 6, brow: 6, hair: 10, band: 12 };

const col = h => { const c = new THREE.Color(); c.setStyle(h, THREE.LinearSRGBColorSpace); return c; };   // 直接当 sRGB 数值用，不做转换

const VERT = /* glsl */`
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
uniform float uPush; uniform float uHeadZ;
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
  attribute float _cv;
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
    transformed -= normal * smoothstep(.12, .7, _cv) * .009;               // 衣服里的皮肤收细一点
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
    vOw = length(_on);
    vec3 nv = normalize(mat3(viewMatrix) * vN + 1e-6);
    // 近处等屏幕宽（画面高度的固定比例），远处等世界宽
    float hh = -mv.z / projectionMatrix[1][1]; float t = max(min(uLineWorld, uLineMax * hh), min(uLineMin * hh, uLineWorld * 2.2)) * uLineW * vOw;
    nv.z = min(nv.z, .15); mv.xyz += normalize(nv) * t; mv.xyz *= 1. + (_bk * _bk * uLineBack + .0003 - uLinePush) / max(-mv.z, .05);         // 沿视线往后推，屏幕位置不变，侧脸轮廓的线才不会缩进皮肤里
  #endif
  mv.xyz *= 1. - uPush / max(-mv.z, .05);
  #ifdef K_COVER
    mv.xyz *= 1. + smoothstep(0., .3, _cv) * .035 / max(-mv.z, .05);                        // 袖管、裤管里的皮肤往后让，不从布里顶出来
  #endif
  vView = mv.xyz; vRel = -mv.z - uHeadZ;
  gl_Position = projectionMatrix * mv;
  #ifdef K_HAIR
    // 内层和压在下面的暗边在深度上往后让一点，甩动时不从外层里顶出来
    float back = .006*_ha.x + .0025*smoothstep(.62, .95, .5 + (_hb.x*2.-1.)*(uv.x-.5)) * (1.-step(.5, _hb.w)) * step(.1, abs(_hb.x-.5));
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
uniform vec3 uLh;                                                        // 头部空间的灯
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
float castOf(float dist, float id0, float id1, float lo0, float lo, float hi, float clothMore){
  if (uPreOn < .5) return 0.;
  vec2 lv = (viewMatrix * vec4(uL, 0.)).xy; lv.x *= .45; lv = lv / max(length(lv), .35);
  vec2 uv = gl_FragCoord.xy / uRes + lv * dist * uPxPerM / -vView.z / uRes;
  vec2 st = uv * uPreRes - .5; vec2 b = floor(st), f = st - b; float s = 0.;
  for (int j=-1;j<=2;j++) for (int i=-1;i<=2;i++){
    vec2 q = texelFetch(uPre, ivec2(clamp(b + vec2(i,j), vec2(0.), uPreRes-1.)), 0).rg;
    float d = vRel - q.r - clothMore * step(.7, q.g); float h = step(id0, q.g) * step(q.g, id1) * smoothstep(lo0, lo, d) * (1.-smoothstep(hi*.8, hi, d));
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
varying vec3 vFc; varying vec3 vRN; uniform float uNeckLine; uniform sampler2D uFaceMap; uniform float uAz;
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
  float nl = aas(0., uNeckLine - vRest.y - .55*uLh.x*vRest.x + 6.*vRest.x*vRest.x) * aas(-.2, dot(normalize(vec2(vRest.x, vRest.z + .006)), normalize(uLh.xz + 1e-5)));
  lit = max(lit, neck * nl);
  float s = lit * (1. - shadowOf(.0085, .003, .075, .9));
  float bl = vFc.x * vFc.z;
  vec3 c = mix(uDark * mix(vec3(1.), uBlush/uLit, bl*.45), mix(uLit, uBlush, bl), s);
  gl_FragColor = outc(c, 1.);
}`,
  // 身体皮肤：代理法线分亮暗两层，交界一窄条偏红；脖子上段和头用同一套式子，接缝看不出；袖口、裤口、下巴往皮肤上投影
  body: /* glsl */`
varying vec3 vPn; uniform float uNeckLine; uniform float uTermBody; uniform float uSeam;
void main(){
  float d = dot(normalize(vPn), uL) + (vSb-.5)*2.5 - uTermBody;
  vec2 hl = normalize(uLh.xz + 1e-5);
  float nk = min(uNeckLine - vRest.y - .55*uLh.x*vRest.x + 6.*vRest.x*vRest.x, .05*(dot(normalize(vec2(vRest.x, vRest.z + .006)), hl) + .2));
  float w = smoothstep(uSeam - .040, uSeam - .016, vRest.y) * step(abs(vRest.x), .075);      // uSeam：脖子接缝的高度
  float f = mix(d*.05, nk, w), lit = aas(0., f);
  float s = lit * (1. - shadowOf(.0085, .003, .075, .9));
  s *= 1. - castOf(.036, .7, .8, -.022, -.014, .13, 0.);
  float own = 1. - smoothstep(uSeam - .030, uSeam - .008, vRest.y);
  if (own > 0.) s *= 1. - castOf(.022, .4, .6, .020, .030, .16, 0.) * own;
  vec3 c = mix(uDark, uLit, s);
  c = mix(c, uEdge, s * (1. - smoothstep(.0, .055, d)) * (1.-w) * .8);
  gl_FragColor = outc(c, 1.);
}`,
  hair: /* glsl */`
varying vec3 vPn; varying vec3 vPr; varying vec4 vHa; varying vec4 vHb; varying vec2 vHc; varying vec2 vUv2;
uniform float uThroughNow; uniform float uHiLevel; uniform float uAo; uniform float uTerm;
float h11(float p){ p = fract(p*.1031); p *= p+33.33; p *= p+p; return fract(p); }
float h21(vec2 p){ vec3 p3 = fract(vec3(p.xyx)*.1031); p3 += dot(p3, p3.yzx+33.33); return fract((p3.x+p3.y)*p3.z); }
void main(){
  float inner = vHa.x, under = vHa.y, srow = vHa.z*1.25, hl = vHa.w; float side = vHb.x*2.-1., sw = vHb.y, ao = vHb.z, bang = vHb.w; float rid = floor(vHc.y+.5);
  vec3 pn = normalize(vPn), n = normalize(vN);
  float d = dot(normalize(pn*.82 + n*.18), uL);
  // 受光：头部代理法线点灯，明暗交界是一条贯穿所有发束的圆顺弧线；灯固定，转镜头能看到背光面
  float lit = aas(uTerm, d);
  // 画上去的影：沟里、发片一侧往发尾变宽的楔形、发片背面。亮处是第一层影，暗处再深一层
  float occ = max(aas(uAo, ao), 1.-smoothstep(mix(.12,.30,bang), mix(.16,.36,bang), srow));
  float U = vUv2.x, V = vUv2.y;
  float w = sw * (smoothstep(.42,.86,V)*.44 + smoothstep(.86,1.,V)*.10);
  float edge = .5 + side*(.5-U);
  float wedge = (1.-aas(0., edge - w)) * abs(side);
  float pa = occ * (1.-wedge) * (1.-aas(.5, under));
  float cs = shadowOf(.006, .012, .09, .9);
  float key = lit * (1.-cs), sh = key * pa;
  float deep = max(aas(.5, inner), (1.-pa) * aas(.5, under) * aas(.55, 1.-ao));
  vec3 c = mix(uDark, uLit, sh);
  c = mix(c, mix(uLit, uDark, .5)*vec3(1.03,.97,.93), pa*lit*(1.-smoothstep(uTerm, uTerm+.055, d))*.75);          // 交界处一窄条偏暖的过渡
  c = mix(c, uDark*vec3(.90,.87,.85), (1.-key)*(1.-pa));
  // 高光：一簇簇锯齿的形状和位置钉在头发上（用静止时的代理法线定高度，按发片真实宽度排），不跟镜头滑；
  // 镜头只决定哪几簇亮：视空间法线落在画面中上部的一个胶囊形窗口里才亮，靠边的缩短变细再消失
  vec3 pv = normalize(mat3(viewMatrix) * pn);
  vec2 hw_ = vec2(max(abs(pv.x) - .52, 0.), abs(pv.y - .44)); float win = (1.-smoothstep(.10, .42, length(hw_)));
  float df = vPr.y/max(length(vPr),1e-4) - uHiLevel + .17*step(.9,bang) - (h11(rid+5.)-.5)*.06, hi = 0., m = vHc.x*1000.;                 // 毫米
  float mid = U-.5-(h11(rid+1.)-.5)*.2; float big = smoothstep(.2,.5,hl)*(1.-step(.9,bang));
  float cl = 1.-smoothstep(.12, .40, abs(mid));                                                 // 一簇的中间长、两边短
  float px = max(fwidth(m), 1e-4), e = 1e3;
  for (int k=0;k<2;k++){
    float cell = k==0 ? 11. : 12.; float ix = floor(m/cell);
    for (int i=-1;i<=1;i++){
      float id = ix+float(i); vec2 s2 = vec2(id, rid+float(k)*31.); float r1 = h21(s2), r2 = h21(s2+7.7), r3 = h21(s2+3.1);
      float hw, len, on;
      if (k==0){ hw = cell*(.40+.34*r1)*big*(.35+.65*cl); len = (.05+.14*r2)*(.35+.65*cl); on = big*step(.12, r3)*step(.05,cl); }
      else { hw = mix(1.7, 1.1, big)*(.6+.8*r1); len = .035+.055*r2; on = step(.42, r3)*(1.-big*step(.05,cl)); }
      float x0 = (id+.5+(r2-.5)*.45)*cell, y = (df - (r3-.5)*.05)/len;
      len *= mix(.45, 1., win); y = (df - (r3-.5)*.05)/len; float half_ = hw*(1.-pow(abs(y), y>0. ? 2. : 1.45)) - hw*(1.-win);
      if (on > .5 && abs(y) < 1.) hi = max(hi, clamp((half_-abs(m-x0))/px+.5, 0., 1.));
    }
  }
  hi *= pa * smoothstep(.02,.06,min(U,1.-U)) * step(.02, win);
  c = mix(c, mix(mix(uDark, uLit, .55), uHi, key), hi*.95);
  c = mix(c, uDeep, deep);
  c = mix(c, uHi, rim(normalize(mat3(viewMatrix)*n), .0042) * uRim * mix(.29, 1., key) * (1.-deep));
  float a = 1.;
  #ifdef THROUGH
    if (uPreOn > .5 && vRel > texelFetch(uPre, ivec2(gl_FragCoord.xy/uRes*uPreRes), 0).r + .0018) discard;
    a = mix(1., uThroughNow, step(.5, bang));
  #endif
  gl_FragColor = outc(c, a);
}`,
  cloth: /* glsl */`
#ifdef K_PN
varying vec3 vPn; uniform float uTermBody;
#endif
void main(){
  vec3 n = normalize(vN); float lit;
  #ifdef K_PN
    lit = aas(uTermBody, dot(normalize(vPn), uL) + (vSb-.5)*7.) * (1.-shadowOf(.009, .0015, .06, .9)) * (1.-castOf(.016, .4, .8, .014, .022, .2, .022));
    if (!gl_FrontFacing) { lit = 0.; n = -n; }
  #else
    lit = aas(-.35, dot(n, uL) + (vSb-.5)*4.) * (1.-shadowOf(.009, .0015, .06, .9));
  #endif
  vec3 c = mix(uDark, uLit, lit); c = mix(c, vec3(1.), rim(normalize(mat3(viewMatrix)*n), .0042) * uRim * mix(.29, 1., lit));
  gl_FragColor = outc(c, 1.);
}`,
  flat: /* glsl */`
uniform float uTakeShadow; uniform float uMouth; uniform float uEye; uniform float uFront; uniform float uKneeLine; uniform vec2 uKnee; uniform float uKneeY;
void main(){ vec3 c = uLit;
  if (uEye > .5 && eyeBehind()) discard;
  if (uFront > .5 && !gl_FrontFacing) discard;                              // 皮肤上的细线只从正面看得见
  // 膝窝的两笔只在腿伸直时有，弯起来贴不住腿面
  if (uKneeLine > .5 && abs(vRest.y - uKneeY) < .08 && (vRest.x > 0. ? uKnee.x : uKnee.y) > 32.) discard;
  // 嘴线：转到侧面时远侧那半边往嘴中间收掉，不剩小黑点
  if (uMouth > .5 && vRest.x*uCh.x < 0. && abs(vRest.x) > mix(.017, .0, smoothstep(32., 47., abs(degrees(atan(uCh.x, uCh.z)))))) discard;
  if (uTakeShadow > .5) c = mix(c, uDark, shadowOf(.0085, .003, .075, .9)); gl_FragColor = outc(c, 1.); }`,
  iris: /* glsl */`
uniform sampler2D uMap; varying vec2 vUv2;
void main(){ vec4 t = texture2D(uMap, vUv2); if (t.a < .5 || eyeBehind()) discard; gl_FragColor = outc(t.rgb, 1.); }`,
  nose: /* glsl */`
varying float vSideFlag;
void main(){
  // 原图里鼻头那一小笔竖线：正面到半侧才有，转到侧面往中间缩短收掉（那时鼻梁有真的轮廓线）。鼻影在脸影阈值图里，不在这
  if (abs(vSideFlag) > .5) discard;
  float yaw = abs(degrees(atan(-uCh.x, uCh.z)));
  if (abs(vRest.y - 1.3718) > .0032*(1.-smoothstep(27., 38., yaw))) discard; gl_FragColor = outc(uLit, 1.);
}`,
  line: /* glsl */`
varying float vOw;
void main(){ if (vOw < .03) discard; gl_FragColor = outc(uLit, 1.); }`,
  pre: /* glsl */`
uniform float uId; void main(){ gl_FragColor = vec4(vRel, uId, 0., 1.); }`,
};

export function createToon(renderer, opt = {}) {
  const G = {                                                             // 所有材质共用
    uL: { value: new THREE.Vector3(-.4, .6, .7).normalize() }, uLh: { value: new THREE.Vector3(0, .5, 1) }, uCh: { value: new THREE.Vector3(0, 0, 1) },
    uPre: { value: null }, uRes: { value: new THREE.Vector2(1, 1) }, uPreRes: { value: new THREE.Vector2(1, 1) }, uPxPerM: { value: 1 }, uPreOn: { value: 1 },
    uHeadZ: { value: 0 }, uFaceMap: { value: null }, uAz: { value: 0 }, uTerm: { value: opt.term ?? -.12 }, uTermBody: { value: opt.termBody ?? -.30 }, uRim: { value: opt.rim ?? .6 }, uHiLevel: { value: .47 }, uAo: { value: .36 }, uThrough: { value: .32 }, uThroughNow: { value: .32 }, uNeckLine: { value: 1.272 }, uKnee: { value: new THREE.Vector2(0, 0) }, uKneeY: { value: .453 }, uSeam: { value: 1.2661 },
    uLineWorld: { value: opt.lineWorld ?? .0016 },                       // 世界线宽（米），原图三张量出来都是 1.2 到 2 毫米
    uLineMax: { value: opt.lineMax ?? .0082 },                            // 线宽上限（画面半高的比例）
    uLineMin: { value: 0 }, lineMin: opt.lineMin ?? .0017,             // 远看时线宽的下限（占画面高的比例，900 高约 1.5 像素）：原图全身线宽约占图高的千分之二，不随人变小
  };
  const preScale = opt.preScale ?? 1;
  const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: true, generateMipmaps: false });
  G.uPre.value = rt.texture;
  let headBone = null; const headOff = new THREE.Vector3(0, .1, 0); const PRE = 1, headC = new THREE.Vector3(), V = new THREE.Vector3(), Q = new THREE.Quaternion();

  function make(kind, s = {}, extra = {}, defines = {}) {
    const { lineMin, ...GU } = G, uni = { ...GU, uPush: { value: s.push || 0 }, ...extra };
    for (const [k, n] of [['uLit', s.lit || s.color], ['uDark', s.dark || s.shadow], ['uDeep', s.deep], ['uHi', s.hi], ['uBlush', s.blush], ['uEdge', s.edge]]) uni[k] = { value: col(n || '#ffffff') };
    const D = { ...defines }; if (kind === 'body') D.K_PN = D.K_COVER = 1; if (s.cover) D.K_COVER = 1; if (s.asHair) { D.K_HAIR = 1; D.K_UV = 1; } if (kind === 'skin') D.K_SKIN = 1; if (kind === 'hair') { D.K_HAIR = 1; D.K_UV = 1; } if (kind === 'iris') D.K_UV = 1; if (kind === 'nose') D.K_NOSE = 1;
    return new THREE.ShaderMaterial({ name: kind, uniforms: uni, defines: D, vertexShader: VERT, fragmentShader: FRAG_COMMON + FRAG[kind], toneMapped: false });
  }
  function clone(mesh, geo, mat, order) {                                  // 同骨架同形变的附加层（描边、预通道、透发）
    const m = mesh.isSkinnedMesh ? new THREE.SkinnedMesh(geo, mat) : new THREE.Mesh(geo, mat);
    if (mesh.isSkinnedMesh) m.bind(mesh.skeleton, mesh.bindMatrix);
    m.morphTargetInfluences = mesh.morphTargetInfluences; m.morphTargetDictionary = mesh.morphTargetDictionary; m.frustumCulled = false; m.renderOrder = order; m.userData.layer = true; mesh.parent.add(m); m.position.copy(mesh.position); return m;
  }
  function lineGeo(g) {                                                    // 描边只要线宽不为零的面
    const on = g.attributes._on; if (!on) return null; const n = on.count, w = new Uint8Array(n), ix = g.index.array, o = [];
    for (let i = 0; i < n; i++) w[i] = Math.hypot(on.getX(i), on.getY(i), on.getZ(i)) > .02 ? 1 : 0;
    for (let i = 0; i < ix.length; i += 3) if (w[ix[i]] | w[ix[i + 1]] | w[ix[i + 2]]) o.push(ix[i], ix[i + 1], ix[i + 2]);
    if (!o.length) return null;
    const r = new THREE.BufferGeometry(); for (const k in g.attributes) r.setAttribute(k, g.attributes[k]); r.morphAttributes = g.morphAttributes; r.morphTargetsRelative = g.morphTargetsRelative; r.setIndex(new THREE.BufferAttribute(n > 65535 ? new Uint32Array(o) : new Uint16Array(o), 1)); return r;
  }
  const api = {
    uniforms: G, materials: {}, lines: [], target: rt,
    apply(root, { head } = {}) {
      if (head) { headBone = head; root.updateMatrixWorld(true); head.getWorldPosition(headOff); headOff.set(0 - headOff.x, 1.425 - headOff.y, .004 - headOff.z); }      // 头的参考点固定在静止时的 (0, 1.425, .004)
      const list = []; if (Array.isArray(root)) list.push(...root); else root.traverse(o => { if (o.isMesh && !o.userData.layer) list.push(o); });
      for (const mesh of list) {
        const name = mesh.material.name, s = MATERIALS[name]; if (name === 'form') { mesh.visible = false; mesh.geometry.setIndex([]); console.warn('form 不该出现在网页里，已经去掉'); continue; } if (!s) { console.warn('没有登记的材质', name); continue; }
        mesh.frustumCulled = false; mesh.renderOrder = ORDER[name] ?? 0; const g = mesh.geometry;
        for (const a of ['_sb', '_bk']) if (!g.attributes[a]) g.setAttribute(a, new THREE.BufferAttribute(new Float32Array(g.attributes.position.count).fill(a === '_sb' ? .5 : .25), 1));
        const ex = {}; if (s.kind === 'iris') { const t = mesh.material.map; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; t.needsUpdate = true; ex.uMap = { value: t }; }
        if (s.kind === 'flat') { ex.uTakeShadow = { value: s.shadow ? 1 : 0 }; ex.uMouth = { value: name === 'mline' ? 1 : 0 }; ex.uEye = { value: ['white', 'lidshade', 'spark', 'lash', 'crease', 'brow'].includes(name) ? 1 : 0 }; ex.uFront = { value: s.front ? 1 : 0 }; ex.uKneeLine = { value: s.knee ? 1 : 0 }; }
        const m = make(s.kind, s, ex, s.kind === 'cloth' && g.attributes._pn && name !== 'band' ? { K_PN: 1 } : {}); mesh.material = m; api.materials[name] = m;
        if (['flat', 'iris', 'nose'].includes(s.kind) || name === 'ear') m.side = THREE.DoubleSide;
        if (s.through) { m.stencilWrite = true; m.stencilRef = 1; m.stencilFunc = THREE.AlwaysStencilFunc; m.stencilZPass = THREE.ReplaceStencilOp; }
        if (s.kind === 'hair') {
          m.stencilWrite = true; m.stencilRef = 1; m.stencilFunc = THREE.NotEqualStencilFunc;
          const t = make('hair', s, {}, { THROUGH: 1 }); t.stencilWrite = true; t.stencilRef = 1; t.stencilFunc = THREE.EqualStencilFunc; t.stencilZPass = THREE.IncrementStencilOp;
          t.blending = THREE.CustomBlending; t.blendSrc = THREE.SrcAlphaFactor; t.blendDst = THREE.OneMinusSrcAlphaFactor; t.blendSrcAlpha = THREE.OneFactor; t.blendDstAlpha = THREE.OneFactor; clone(mesh, g, t, mesh.renderOrder + 1);
        }
        if (s.lineW) {
          const lg = lineGeo(g); if (lg) {
            const l = make('line', { color: s.line, push: s.push, asHair: s.kind === 'hair', cover: s.kind === 'body' }, { uLineW: { value: s.lineW }, uLinePush: { value: s.linePush || 0 }, uLineBack: { value: s.lineBack || .0045 } }, { OUTLINE: 1 }); l.side = THREE.BackSide; api.lines.push(l); clone(mesh, lg, l, s.kind === 'hair' || name === 'band' ? 13 : 7);
          }
        }
        if (['skin', 'body', 'hair', 'cloth'].includes(s.kind)) { const p = clone(mesh, g, make('pre', { asHair: s.kind === 'hair', cover: s.kind === 'body' }, { uId: { value: s.kind === 'hair' ? 1 : s.kind === 'cloth' && name !== 'band' ? .75 : .5 } }), 0); p.layers.set(PRE); }
      }
      return api;
    },
    async loadFace(url) {                                                  // 脸影阈值图：512×512 uint16
      const a = new Uint16Array(await (await fetch(url)).arrayBuffer()), h = new Uint16Array(a.length); for (let i = 0; i < a.length; i++) h[i] = THREE.DataUtils.toHalfFloat(a[i] / 65535);
      const t = new THREE.DataTexture(h, 512, 512, THREE.RedFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; G.uFaceMap.value = t;
    },
    setLight(v) {                                                          // 世界空间，指向灯。灯属于场景，不要跟着镜头转
      G.uL.value.copy(v).normalize(); },
    setSize() { renderer.getDrawingBufferSize(G.uRes.value); G.uPreRes.value.copy(G.uRes.value).multiplyScalar(preScale).floor(); rt.setSize(G.uPreRes.value.x, G.uPreRes.value.y); G.uLineMin.value = 2 * Math.max(G.lineMin, 1 / (renderer.getSize(new THREE.Vector2()).y || 1)); },
    render(scene, camera) {
      scene.updateMatrixWorld(); camera.updateMatrixWorld();
      if (headBone) {
        headC.copy(headOff).applyMatrix4(headBone.matrixWorld); V.copy(headC).applyMatrix4(camera.matrixWorldInverse); G.uHeadZ.value = -V.z;
        headBone.getWorldQuaternion(Q).invert(); G.uLh.value.copy(G.uL.value).applyQuaternion(Q); G.uAz.value = Math.atan2(G.uLh.value.x, G.uLh.value.z); const az = 1.3 * Math.tanh(Math.atan2(G.uLh.value.x, G.uLh.value.z) / 1.3), xz = Math.hypot(G.uLh.value.x, G.uLh.value.z); G.uLh.value.x = Math.sin(az) * xz; G.uLh.value.z = Math.cos(az) * xz;      // 灯绕到侧后方时脸影停在固定影形
        const fl = Math.hypot(G.uLh.value.x, G.uLh.value.z) || 1; G.uLh.value.x /= fl; G.uLh.value.z /= fl; G.uLh.value.y /= fl;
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
