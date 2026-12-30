# 把改动打进 head2/web/toon.js（从 web/toon.js 原文开始，可重复跑）
import re
src=open('G:/Firelily_game/model3d/head2/tmp/before/web/toon.js','rb').read().decode('utf8'); assert '\r\n' in src; t=src.replace('\r\n','\n')
def rep(a,b,n=1):
    global t; assert t.count(a)==n,(t.count(a),a); t=t.replace(a,b)
# ---- 材质表
for n in ('face','white','lidshade','spark','lash','crease','brow'):
    a=re.search(r"\n  %s: +\{ kind: '\w+',"%n,t).group(0); rep(a,a+' warp: 1,')
rep("iris:     { kind: 'iris' }","iris:     { kind: 'iris', warp: 1 }")
rep("mline:    { kind: 'flat',","mline:    { kind: 'flat', mouth: 1,")
rep("""  mouthin:  { kind: 'flat', color: '#8E4640' },
""","""  mouthin:  { kind: 'flat', color: '#AC5F57' },
  tongue:   { kind: 'flat', color: '#D98C82' },
  teeth:    { kind: 'flat', color: '#FFFBF8' },
  lipline:  { kind: 'flat', color: '#5E3A34', push: .0008 },
""")
rep("const ORDER = { white: 1, lidshade: 2, iris: 3, spark: 4,","const ORDER = { mouthin: 1, tongue: 2, teeth: 3, lipline: 5, white: 1, lidshade: 2, iris: 3, spark: 4,")
rep("""const col = h =>""","""// 眼白露出来的地方盖章，虹膜和高光只画在章里，视线转到头也不会穿出眼眶；口腔同理，牙和舌只画在张开的口里
const STAMP = { iris: [128, 0], spark: [128, 0], mouthin: [64, 1], tongue: [64, 0], teeth: [64, 0] };

const col = h =>""")
# ---- 顶点：眼区变形
rep("""void main(){
  vec3 transformed = position; vRest = position;""","""#ifdef K_EYE
// 眼区随镜头微调（和手绘的习惯一样）：侧转时远侧眼往鼻梁方向收窄，睫毛尾不绕到轮廓后面；俯仰时把前后落差造成的倾斜去掉一部分。
// 所有东西（皮肤、眼白、虹膜、睫毛、双眼皮、眉）用同一个只跟位置有关的变形，沿脸面滑，互相不会错开。平视 35 度以内睁眼时 uWarp.x 为 0，一点不动
uniform vec4 uWarp; uniform vec4 uWarpA; uniform vec2 uGo; uniform vec3 uTilt;       // uWarp：开关, 远侧是哪边, 内角和外角滑到的方位角；uWarpA：弯曲, 睫毛尾抬放（米）, 贴脸程度, 远侧外角收扁；uTilt：倾斜补偿量, 镜头水平方向
uniform sampler2D uFaceR; float faceR(float a, float y){ return texture2D(uFaceR, vec2((clamp(a, 0., 1.35)/1.35*63. + .5)/64., (clamp((y - 1.34243)/.155841, 0., 1.)*47. + .5)/48.)).r + .14; }      // 脸面半径表（steps/face_radius.py）
vec3 eyeWarp(vec3 p){
  float m = smoothstep(1.366, 1.385, p.y) * (1. - smoothstep(1.466, 1.492, p.y)); if (uWarp.x < .5 || m <= 0. || p.z < 0.) return p;
  float s = p.x < 0. ? -1. : 1., a = atan(abs(p.x), p.z), b = a; const float A0 = .2, A1 = .762, A2 = 1.35;
  float off = length(p.xz) - faceR(a, p.y), y = p.y; if (s == uWarp.y) { float t = (a - A0)/(A1 - A0); b = a < A0 ? a*uWarp.z/A0 : a < A1 ? uWarp.z + (uWarp.w - uWarp.z)*t*(uWarpA.x + (1. - uWarpA.x)*t) : a < A2 ? uWarp.w + (A2 - uWarp.w)*(a - A1)/(A2 - A1) : a; b = mix(a, b, m * (1. - smoothstep(1.430, 1.470, p.y))); }
  vec2 cd = uTilt.yz; float c = s == uWarp.y ? (uWarp.z + uWarp.w)*.5 : .47;
  if (s == uWarp.y) { float w = m*smoothstep(.42, .74, a); y += uWarpA.y * w; off *= 1. - uWarpA.z * w;
    #ifdef K_PART
      off = mix(off, -.004, m * smoothstep(.55 - .4*min(1., uShut.x + uShut.y), .95 - .4*min(1., uShut.x + uShut.y), uGo.x));                     // 滑到鼻梁后面时顺便沉进脸里，不留一小片
    #endif
    float d = p.y - 1.4066; y -= .72 * uWarpA.w * smoothstep(.56, .72, a) * m * d * exp(-d*d/.0006); }              // 闭着的远侧眼：睫毛尾贴着脸面绕过去，末端放平，不在轮廓上打卷
  float k = m * smoothstep(.02, .16, a) * (1. - smoothstep(.85, 1.25, a));
  y += uTilt.x * k * (dot(cd, vec2(s*sin(b), cos(b)))*faceR(b, p.y) - dot(cd, vec2(s*sin(c), cos(c)))*faceR(c, 1.405));
  float r = off + faceR(b, y); return vec3(s*sin(b)*r, y, cos(b)*r);
}
#endif
#ifdef K_IRIS
uniform float uGazeX;
#endif
#if defined(OUTLINE) || defined(K_STAMP) || defined(K_MLINE)
uniform vec2 uProf;                                                    // x：鼻子自己的轮廓线出现的程度（侧转 48 到 53 度）；y：侧脸程度，中线一带的轮廓补满粗细
#endif
void main(){
  vec3 transformed = position; vRest = position;""")
rep("""  #include <morphtarget_vertex>
  #include <skinbase_vertex>""","""  #include <morphtarget_vertex>
  #ifdef K_STAMP
    float grow = position.x*uWarp.y > 0. ? uWarpA.w : uProf.x;                  // 侧转时章放大一圈，虹膜从眼角前面鼓出来的那部分也画
    transformed.xy += (transformed.xy - vec2(sign(position.x)*.054, 1.4055)) * (position.x*uWarp.y > 0. ? vec2(.22) : vec2(.22, .0)) * grow * (1. - min(1., uShut.x + uShut.y)); if (position.x*uWarp.y < 0.) transformed.z += .004*uProf.x;
  #endif
  #ifdef K_MLINE
    if (abs(position.x) < .03) { float q = uProf.y * (1. - smoothstep(.0040, .0100, abs(transformed.x))); transformed.x *= 1. - .85*q; transformed.z += .0016*q; }      // 正侧面时嘴线的里端接到轮廓上
  #endif
  #ifdef K_IRIS
    if (position.x*uWarp.y > 0. && uGazeX*uWarp.y < 0.) transformed.x -= uGazeX * .0082 * uWarpA.w;      // 远侧眼往鼻梁那边看时少走一点，不会只剩眼白
  #endif
  #ifdef K_EYE
    transformed = eyeWarp(transformed);
  #endif
  #include <skinbase_vertex>""")
rep("""    vOw = length(_on);
""","""    vOw = length(_on); float bk = _bk;
    #ifdef K_EYE
      float mid = (1. - smoothstep(.019, .033, abs(position.x))) * step(.05, position.z), nose = mid * smoothstep(1.352, 1.360, position.y) * (1. - smoothstep(1.402, 1.420, position.y)), prof = mid * smoothstep(1.300, 1.312, position.y) * (1. - smoothstep(1.47, 1.48, position.y)) * uProf.y;
      bk = mix(bk, 1.2, nose * (1. - uProf.x)); vOw *= mix(1., uProf.x, nose);
      vOw *= mix(1., smoothstep(.1, .3, vOw), mid * step(1.395, position.y) * uWarpA.w);                 // 半侧时鼻子只留鼻影，不再描第二道
      if (position.x*uWarp.y > 0. && uGo.x > 0.) { float q = min(1., uGo.x*3.) * smoothstep(1.34, 1.36, position.y) * (1. - smoothstep(1.48, 1.49, position.y)) * smoothstep(.012, .020, abs(position.x)); vOw *= mix(1., smoothstep(uGo.y - .09, uGo.y - .02, atan(abs(transformed.x), transformed.z)), q); bk = mix(bk, max(bk, 1.2), q); }      // 眼睛滑走时那一带的皮肤挤在一起，不描线
      vOw = mix(vOw, max(vOw, .95), prof) * (1. + 1.4*uProf.y*mid*(1. - smoothstep(.0025, .0065, abs(position.y - 1.3365)))); bk = mix(bk, position.y < 1.352 ? 1.6 : min(bk, .9), prof);
    #endif
""")
rep("(_bk * _bk * uLineBack","(bk * bk * uLineBack")
rep("    nrm = _on;","    nrm = _on;\n    #ifdef K_EYE\n      nrm = mix(nrm, vec3(0., 0., 1.), .85*uProf.y*(1. - smoothstep(.006, .016, abs(position.x)))*smoothstep(1.3245, 1.330, position.y)*(1. - smoothstep(1.342, 1.3475, position.y)));      // 侧面看嘴唇那一小段：线朝前撑，不断开\n    #endif")
# ---- 片元
rep("bool eyeBehind(){ return uCh.z < -.5","bool eyeBehind(){ return uCh.z < -.5 || (vRest.x*uCh.x < 0. && abs(uCh.x) > 1.85*max(uCh.z, 0.))")
rep("uniform sampler2D uFaceMap; uniform float uAz;\nvoid main(){\n  // vFc","uniform sampler2D uFaceMap; uniform float uAz; uniform float uBlushK;\nvoid main(){\n  // vFc")
rep("float bl = vFc.x * vFc.z;","float bl = min(vFc.x * vFc.z * uBlushK, 1.);                                  // uBlushK：腮红深浅，平时 1")
rep("""  // 嘴线：转到侧面时远侧那半边往嘴中间收掉，不剩小黑点
""","""  // 嘴线：转到侧面时远侧那半边往嘴中间收掉，不剩小黑点
  if (uMouth > .5 && vRest.x*uCh.x < 0. && abs(degrees(atan(uCh.x, uCh.z))) > 40.) discard;
""")
rep("  mv.xyz *= 1. - uPush / max(-mv.z, .05);","  mv.xyz *= 1. - (uPush + uGazePush*uGaze + uFarPush) / max(-mv.z, .05);")
rep("""  mv.xyz *= 1. - uPush""" if 0 else "uniform float uPush;","uniform float uPush; uniform vec2 uShut; uniform float uLid; uniform float uGaze; uniform float uGazePush;                 // 视线偏得越多，虹膜越往前提，不会陷进眼白\n")
rep("uPush: { value: s.push || 0 },","uPush: { value: s.push || 0 }, uGazePush: { value: kind === 'iris' || s.spark ? .004 : 0 },")
rep("spark:    { kind: 'flat', warp: 1,","spark:    { kind: 'flat', warp: 1, spark: 1,")
rep("  if (uEye > .5 && eyeBehind()) discard;","  if (uEye > .5 && eyeBehind()) discard;\n  if (uCrease > .5 && vRest.x*uCh.x < 0. && abs(vRest.x) > mix(.075, .022, smoothstep(45., 54., abs(degrees(atan(uCh.x, uCh.z)))))) discard;      // 远侧双眼皮线跟着眼睛一起收短")
rep("uniform float uEye;","uniform float uEye; uniform float uCrease;")
rep("ex.uFront =","ex.uCrease = { value: name === 'crease' ? 1 : 0 }; ex.uFront =")
rep("  mv.xyz *= 1. - (uPush","  float uFarPush = 0.;\n  #ifdef K_BALL\n    if (position.x*uWarp.y > 0.) uFarPush = .0055*uWarpA.w*(1. - uGo.x)*(1. - min(1., uShut.x + uShut.y));                      // 侧转时远侧眼球略往前提，不被下眼皮斜着切掉一角\n  #endif\n  #ifdef K_STAMP\n    uFarPush = mix(uFarPush + .002*uProf.x, -.004, uLid);                    // 下眼皮抬起来时章不往前提，虹膜不会盖到下眼皮外面\n  #endif\n  mv.xyz *= 1. - (uPush")
for n in ('white','lidshade','spark'): rep(n+':'+' '*(9-len(n))+"{ kind: 'flat', warp: 1,",n+':'+' '*(9-len(n))+"{ kind: 'flat', warp: 1, ball: 1,")
rep("{ kind: 'iris', warp: 1 }","{ kind: 'iris', warp: 1, ball: 1 }")
rep("float yaw = abs(degrees(atan(-uCh.x, uCh.z)));","float yaw = abs(degrees(atan(-uCh.x, uCh.z))); if (yaw > 37.) discard;")
# ---- 参数
rep("uTerm: { value: opt.term ?? -.12 }","uBlushK: { value: 1 }, uGaze: { value: 0 }, uGazeX: { value: 0 }, uLid: { value: 0 }, uShut: { value: new THREE.Vector2(0, 0) }, uWarp: { value: new THREE.Vector4(0, 1, .2, .762) }, uWarpA: { value: new THREE.Vector4(1.25, 0, 0, 0) }, uGo: { value: new THREE.Vector2(0, .7) }, uFaceR: { value: null }, uTilt: { value: new THREE.Vector3(0, 0, 1) }, uProf: { value: new THREE.Vector2(1, 0) }, uTerm: { value: opt.term ?? -.12 }")
rep("const D = { ...defines };","const D = { ...defines }; if (s.warp) D.K_EYE = 1; if (s.ball) D.K_BALL = 1; if (s.warp && kind !== 'skin' && kind !== 'line' && kind !== 'pre') D.K_PART = 1; if (s.stamp) D.K_STAMP = 1; if (s.mouth) D.K_MLINE = 1; if (kind === 'iris' || s.spark) D.K_IRIS = 1;")
rep("m.morphTargetInfluences = mesh.morphTargetInfluences;","m.morphTargetInfluences = mesh.morphTargetInfluences;",1)
rep("""        if (s.kind === 'hair') {
          m.stencilWrite""","""        const sp = STAMP[name]; if (sp) { m.stencilWrite = true; m.stencilRef = m.stencilFuncMask = m.stencilWriteMask = sp[0]; if (sp[1]) { m.stencilFunc = THREE.AlwaysStencilFunc; m.stencilZPass = THREE.ReplaceStencilOp; } else { m.stencilFunc = THREE.EqualStencilFunc; if (sp[0] === 64) { m.depthFunc = THREE.AlwaysDepth; m.depthWrite = false; } } }
        if (name === 'white') { const a = make('flat', { ...s, push: .004, stamp: 1 }, ex); a.side = THREE.DoubleSide; a.colorWrite = a.depthWrite = false; a.stencilWrite = true; a.stencilRef = a.stencilFuncMask = a.stencilWriteMask = 128; a.stencilFunc = THREE.AlwaysStencilFunc; a.stencilZPass = THREE.ReplaceStencilOp; clone(mesh, g, a, .5); }      // 章用稍微靠前的一份眼白盖，虹膜下缘压在下眼皮上的那一线也留着
        if (s.kind === 'hair') {
          m.stencilWrite""")
rep("{ color: s.line, push: s.push,","{ color: s.line, push: s.push, warp: s.warp,")
rep("make('pre', { asHair:","make('pre', { warp: s.warp, asHair:")
rep("""        G.uThroughNow.value =""","""        viewWarp();
        G.uThroughNow.value =""")
rep("""  const api = {
""","""  // 眼区、鼻子轮廓随镜头角度的量。只看镜头在头部空间的方位，连续变化，不跳
  const LIMB = [[0, 60], [20, 48.6], [30, 44], [35, 41.8], [40, 39.7], [45, 37.6], [50, 35.4], [55, 33.2], [60, 30.8], [65, 28.2], [90, 16]], ss = THREE.MathUtils.smoothstep, mix = THREE.MathUtils.lerp, D2R = Math.PI / 180;      // 各侧转角度下远侧轮廓在脸上的方位角
  function viewWarp() {
    const c = G.uCh.value, yaw = Math.atan2(c.x, c.z) / D2R, ay = Math.abs(yaw), pit = Math.asin(THREE.MathUtils.clamp(c.y, -1, 1)), pd = pit / D2R, sh = G.uShut.value, shut = Math.min(1, sh.x + sh.y);
    let i = 1; while (i < LIMB.length - 1 && LIMB[i][0] < ay) i++; const [a0, l0] = LIMB[i - 1], [a1, l1] = LIMB[i], limb = mix(l0, l1, Math.min(1, (ay - a0) / (a1 - a0)));
    const on = mix(ss(ay, 36, 44), ss(ay, 12, 30), shut), go = ss(ay + 3 * ss(-pd, 8, 22), 48.5, 59), out = mix(43.66, Math.min(43.66, limb + mix(2.2, 3, shut)), on);      // on：外角贴着轮廓收；go：整只眼往鼻梁后面滑进去
    const zi = mix(11.46 + 4.5 * shut * on * ss(-pd, 8, 22), 4, go), zo = mix(out, 4.4, go), tilt = Math.tan(pit) * (pd > 0 ? .76 * ss(pd, 7, 20) : .5 * ss(-pd, 9, 24)), k = Math.hypot(c.x, c.z) || 1;
    G.uWarp.value.set(on > 0 || go > 0 || tilt ? 1 : 0, c.x > 0 ? -1 : 1, zi * D2R, zo * D2R); G.uWarpA.value.set(mix(1, 1.22, Math.max(on, go)), on * (sh.y * .0045 - sh.x * .0035), mix(.55, .8, shut) * on, on); G.uGo.value.set(go, limb * D2R); G.uTilt.value.set(tilt, c.x / k, c.z / k);
    G.uProf.value.set(Math.max(ss(ay, 48, 53), ss(ay, 42, 45) * ss(-pd, 10, 20)), ss(ay, 60, 67) * (1 - ss(ay, 118, 135)));
  }
  const api = {
""")
rep("G.uFaceMap.value = t;","G.uFaceMap.value = t;\n      const r = new THREE.DataTexture(Uint16Array.from(new Float32Array(await (await fetch(url.replace('face_shadow', 'face_radius'))).arrayBuffer()), x => THREE.DataUtils.toHalfFloat(x - .14)), 64, 48, THREE.RedFormat, THREE.HalfFloatType); r.minFilter = r.magFilter = THREE.LinearFilter; r.needsUpdate = true; G.uFaceR.value = r;")
open('G:/Firelily_game/model3d/head2/web/toon.js','wb').write(t.replace('\n','\r\n').encode('utf8')); print('ok')
