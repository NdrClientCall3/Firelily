# 把改动打进 head2/web/viewer.js 和 index.html（从原文开始，可重复跑）
B='G:/Firelily_game/model3d/head2/tmp/before/web/'; O='G:/Firelily_game/model3d/head2/web/'
t=open(B+'viewer.js','rb').read().decode('utf8').replace('\r\n','\n')
def rep(a,b,n=1):
    global t; assert t.count(a)==n,(t.count(a),a); t=t.replace(a,b)
rep("import { createWardrobe } from './wear.js';","import { createWardrobe } from './wear.js';\nimport { createFace, FACES } from './face.js';")
rep("expr=e_open…","expr=smile…（face.js 的表情名，或单个形变名）gaze=x,y 或 cam（看镜头）blink=0..1 ")
rep("ready = false; const w = { e_open: 0, e_quarter: 0, e_closed: 0, e_smile: 0 };","ready = false, face = null; const GZ = q.get('gaze'), GV = GZ && GZ !== 'cam' ? GZ.split(',').map(Number) : null;")
rep("if (S.expr && !(S.expr in w)) S.expr = ''; if (S.expr) w[S.expr] = 1; $('expr').value","const names = new Set(); for (const m of meshes) for (const k in m.morphTargetDictionary) names.add(k); face = createFace({ setMorph, toon, names }); if (!FACES[S.expr] && !names.has(S.expr)) S.expr = ''; $('expr').value")
i=t.index("  const gx = clamp((S.ey"); j=t.index("const L = new THREE.Vector3();\nfunction light()")
t=t[:i]+"""  // 视线、表情、眨眼都交给 face.js
  if (GV) face.look(GV[0], GV[1]); else if (GZ === 'cam' || S.cam) face.lookDir(toon.uniforms.uCh.value); else face.look(clamp((S.ey + (S.life ? S.sx : 0)) / 30, -1, 1), clamp(-(S.ep + (S.life ? S.sy : 0)) / 20, -1, 1));
  if (face.name !== S.expr && face.name !== '*') face.set(S.expr);
  let bl = num('blink', 0); if (S.life) { S.nextBlink -= dt; if (S.nextBlink < 0) { S.blink = .001; S.nextBlink = Math.random() < .18 ? .34 : 2 + Math.random() * 4.2; } if (S.blink > 0) { S.blink += dt; const t = S.blink; bl = t < .08 ? smooth(t / .08) : t < .12 ? 1 : t < .30 ? 1 - smooth((t - .12) / .18) : 0; if (t >= .30) S.blink = 0; } }      // 合得快、睁得慢
  face.blink(Math.max(bl, P ? P.eyes : 0));
  if (S.talk) { S.talkT = (S.talkT ?? 0) - dt; if (S.talkT <= 0) { const V = ['small', 'big', 'round', 'flat', 'small', 'sil', 'flat', 'small'], n = V[Math.random() * V.length | 0]; face.say(n, n === 'big' ? .45 + Math.random() * .35 : .6 + Math.random() * .4); S.talkT = .09 + Math.random() * .1; } }
  face.update(dt, shot);
}
"""+t[j:]
rep("get seat() { return seat; }, setView","get seat() { return seat; }, get face() { return face; }, FACES, setView")
rep("$('expr').onchange = e => S.expr = e.target.value;","$('expr').innerHTML = Object.entries(FACES).map(([k, f]) => `<option value=\"${k}\">${f.label}</option>`).join('') + '<option value=\"e_closed\">闭眼</option>'; $('expr').onchange = e => { S.expr = e.target.value; face.set(S.expr); }; tog('talk', v => { S.talk = v; if (!v) face.say(null); });")
open(O+'viewer.js','wb').write(t.replace('\n','\r\n').encode('utf8'))
t=open(B+'index.html','rb').read().decode('utf8')
rep('<option value="">默认</option><option value="e_open">睁大</option><option value="e_quarter">半眯</option><option value="e_closed">闭眼</option><option value="e_smile">笑</option>','')
rep('<button id="look" aria-pressed="true">看向鼠标</button>','<button id="look" aria-pressed="true">看向鼠标</button><button id="talk" aria-pressed="false">说话</button>')
open(O+'index.html','wb').write(t.encode('utf8')); print('ok')
