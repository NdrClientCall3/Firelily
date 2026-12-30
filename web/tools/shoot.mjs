// 无头截图、拼图、录像。node tools/shoot.mjs [名字…] ；不带参数做全身那几样，all 全做
// 全身：body refbody poses walk bodyspin page perf　头：ref angles spin shake shakeback wind
import fs from 'node:fs'; import path from 'node:path'; import { spawnSync, spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
import { serve } from './serve.mjs'; import { browser } from './cdp.mjs';
const W = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), OUT = W + '/out', TMP = W + '/tmp', REF = ['../../assets/ref', '../../../assets/ref'].map(p => path.resolve(W, p)).find(p => fs.existsSync(p)), FF = ['D:/apps/ffmpeg-7.1.1-essentials/bin/ffmpeg.exe'].find(p => fs.existsSync(p)) || 'ffmpeg';
fs.mkdirSync(OUT, { recursive: true }); fs.mkdirSync(TMP, { recursive: true });
const args = process.argv.slice(2), BODY = ['body', 'refbody', 'poses', 'walk', 'bodyspin', 'page', 'perf', 'set', 'clips'], todo = !args.length ? BODY : args[0] === 'all' ? [...BODY, 'ref', 'angles', 'spin', 'shake', 'wind'] : args;
const S0 = .29 / 428, ZC = 1.295;
// 三张原图的相机（由头部对位反推，正交），box 是取图框
const CAMS = {      // 03、04 是按头顶、下巴、发尾估的，够看像不像
  '01': { img: '01_peek.png', yaw: -.862, pitch: 1.287, roll: .1346, scale: .32242, u0: 128.499, v0: 213.021, box: [36, 50, 182, 170], expr: 'e_quarter', light: 25, gaze: {} },
  '02': { img: '02_box_letter.png', yaw: -14.039, pitch: -3.514, roll: -3.608, scale: .4835, u0: 378.229, v0: 260.834, box: [235, 25, 270, 255], light: 25, gaze: {} },
  '03': { img: '03_door_key.webp', yaw: 157, pitch: 6, roll: 0, scale: .204, u0: 497, v0: 389.5, box: [436, 283, 124, 120], light: 160, gaze: {} },
  '04': { img: '04_git_box.png', yaw: 27, pitch: 10, roll: 7, scale: .186, u0: 81, v0: 94, box: [33, 6, 106, 101], expr: 'e_quarter', light: -40, gaze: {} },
  '05': { img: '05_hoodie_avatar.png', yaw: -27.557, pitch: -.813, roll: 17.576, scale: .92004, u0: 302.457, v0: 497.017, box: [70, 50, 640, 500], light: -20, gaze: {} },
};
const s = await serve(0), b = await browser(), U = `http://127.0.0.1:${s.address().port}/`; const EXTRA = process.env.Q || '';
const uri = f => `data:image/${f.endsWith('.webp') ? 'webp' : f.endsWith('.jpg') ? 'jpeg' : 'png'};base64,` + fs.readFileSync(f).toString('base64');
let board; async function sheet(cells, W_, H_, file, bg = '#e6e4e1') {      // cells: {f 或 d, x,y,w,h, crop:[x,y,w,h], label}
  board ??= await b.page(null, 400, 300);
  await board.ev(`window.cv=document.createElement('canvas');cv.width=${W_};cv.height=${H_};window.cx=cv.getContext('2d');cx.fillStyle='${bg}';cx.fillRect(0,0,${W_},${H_});cx.imageSmoothingQuality='high'`);
  for (const c of cells) await board.ev(`(async()=>{const i=new Image();i.src=${JSON.stringify(c.d || uri(c.f))};await i.decode();const c=${JSON.stringify(c.crop || null)}||[0,0,i.width,i.height];cx.fillStyle='${c.bg || bg}';cx.fillRect(${c.x},${c.y},${c.w},${c.h});cx.save();cx.beginPath();cx.rect(${c.x},${c.y},${c.w},${c.h});cx.clip();const k=${c.w}/c[2];cx.drawImage(i,${c.x}-c[0]*k,${c.y}-c[1]*k,i.width*k,i.height*k);cx.restore();${c.label ? `cx.font='26px Microsoft YaHei';cx.fillStyle='#333';cx.fillText('${c.label}',${c.x}+12,${c.y}+34);` : ''}})()`);
  const d = await board.ev(`cv.toDataURL('image/png')`); fs.writeFileSync(file, Buffer.from(d.split(',')[1], 'base64')); console.log(file);
}
const grab = p => p.ev(`fl.renderer.domElement.toDataURL('image/png')`);
// 按原图的相机摆：很长的镜头当正交用
const refCam = c => `(()=>{const T=fl.THREE,c=${JSON.stringify(c)},R=Math.PI/180,t=c.yaw*R,p=c.pitch*R,q=c.roll*R,w=c.box[2],h=c.box[3],px=${S0}/c.scale;
 const W=(x,y,z)=>new T.Vector3(x,z,-y);let r=W(Math.cos(t),-Math.sin(t),0),bk=W(-Math.sin(t)*Math.cos(p),-Math.cos(t)*Math.cos(p),Math.sin(p)),u=bk.clone().cross(r);const r2=r.clone().multiplyScalar(Math.cos(q)).addScaledVector(u,Math.sin(q)),u2=u.clone().multiplyScalar(Math.cos(q)).addScaledVector(r,-Math.sin(q));
 const cx=(c.box[0]+w/2-c.u0)*px,cy=-(c.box[1]+h/2-c.v0)*px,tg=new T.Vector3(0,${ZC},0).addScaledVector(r2,cx).addScaledVector(u2,cy),cam=fl.camera;cam.fov=1.5;const D=h*px/2/Math.tan(.75*R);cam.near=D-1;cam.far=D+1;cam.position.copy(tg).addScaledVector(bk,D);cam.up.copy(u2);cam.lookAt(tg);cam.updateProjectionMatrix();fl.S.light=c.light;fl.S.expr=c.expr||'';fl.ctl.target.copy(tg);for(const k in c.gaze)0;fl.tick(0);for(const k in c.gaze)fl.setMorph(k,c.gaze[k]);fl.toon.render(fl.scene,cam);cam.up.set(0,1,0)})()`;
// 全身对照：pose 改站立姿势的参数（见 motion.js），at 画面中心，h 画面高度（米）
const REFB = [
  { k: '03', img: '03_door_key.webp', box: [375, 282, 210, 550], yaw: -158, pitch: 3, at: [0, .795, 0], h: 1.67, light: -28, bg: '#1b171d', pose: `P=>{P.hip=[-.014,-.004,0];P.hipR=[0,0,-1.5];P.sp=[0,0,1];P.ch=[0,0,1];P.nk=[0,-4,0];P.hd=[3,-12,0];P.foot[0]={x:.004,y:0,z:.035,p:0,yaw:0,r:0};P.foot[1]={x:-.012,y:0,z:-.03,p:0,yaw:-6,r:0};P.arm[0]={to:[.235,1.175,.125],pole:[.5,-1,-.35],al:[.12,1,.1],bk:[.1,.1,-1],hand:'open',space:'chest'};P.arm[1]={a:13,f:-2,t:0,e:12,hand:'half'}}` },
  { k: '02', img: '02_box_letter.png', box: [130, 30, 385, 435], yaw: -10, pitch: 0, at: [-.05, 1.265, 0], h: .77, light: 20, bg: '#000', pose: `P=>{P.hip=[0,-.002,0];P.hipR=P.sp=P.ch=P.nk=[0,0,0];P.hd=[0,-4,3];P.arm[1]={to:[.225,1.150,.160],pole:[.05,-1,-.35],al:[-.05,1,.15],bk:[-.1,.2,-1],hand:'half',space:'chest'};P.arm[0]={to:[.165,.965,.190],pole:[.25,-.8,-.7],al:[-.6,.1,.8],bk:[0,1,.1],hand:'soft',space:'chest'}}` },
  { k: '04', img: '04_git_box.png', box: [8, 10, 160, 210], yaw: 40, pitch: 3, at: [.0, 1.18, .05], h: .98, light: -40, bg: '#fff', expr: 'e_quarter', pose: `P=>{P.hip=[0,-.03,-.06];P.hipR=[13,0,0];P.sp=[5,0,0];P.ch=[4,0,0];P.nk=[-4,-3,0];P.hd=[-6,-9,-4];for(const i of[0,1])P.arm[i]={a:14,f:44,t:0,e:14,ft:10,hand:'soft'}}` },
];
// 重心：各段按常见体重比例加权；落在脚底范围（坐着时加上凳面）里算稳
const COM = `(()=>{const T=fl.THREE,g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([0,.001,0,0,1.0,0],3));window.cl=new T.Line(g,new T.LineBasicMaterial({color:0,depthTest:false}));cl.renderOrder=50;fl.scene.add(cl);const W=[['hips','spine',.15],['spine','chest',.14],['chest','neck',.17],['head','head',.12,.1],['thighL','shinL',.10],['thighR','shinR',.10],['shinL','footL',.045],['shinR','footR',.045],['footL','toeL',.015],['footR','toeR',.015],['uarmL','farmL',.028],['uarmR','farmR',.028],['farmL','handL',.022],['farmR','handR',.022]],A=new T.Vector3(),B=new T.Vector3();
window.com=()=>{fl.scene.updateMatrixWorld(true);const c=new T.Vector3();let m=0;for(const [a,b,w,up] of W){fl.bones[a].getWorldPosition(A);fl.bones[b].getWorldPosition(B);if(up)A.y+=up,B.y+=up;c.addScaledVector(A.add(B).multiplyScalar(.5),w);m+=w}c.multiplyScalar(1/m);let z0=9,z1=-9,x0=9,x1=-9;for(const s of 'LR'){fl.bones['toe'+s].getWorldPosition(A);fl.bones['foot'+s].getWorldPosition(B);if(A.y<.05){z1=Math.max(z1,A.z+.045);z0=Math.min(z0,B.y<.11?B.z-.04:A.z);x0=Math.min(x0,A.x-.03);x1=Math.max(x1,A.x+.03)}}if(fl.seat.visible&&fl.body.bones.hips.position.y<.62)z0=Math.min(z0,fl.seat.position.z);c.ok=c.z>z0-.01&&c.z<z1&&c.x>x0-.02&&c.x<x1+.02;c.z0=z0;return c}})()`;
const jobs = {
  async ref() {
    const cells = []; let x = 0; const H = 900, G = 8;
    for (const k in CAMS) { const c = CAMS[k], w = Math.round(H * c.box[2] / c.box[3]); const p = await b.page(U + '?shot=1&dpr=2&view=face&rest=1&' + EXTRA, w, H); await p.ev(refCam(c)); cells.push({ f: REF + '/' + c.img, crop: c.box, x, y: 0, w, h: H, bg: '#fff', label: '原图 ' + k }, { d: await grab(p), x, y: H + G, w, h: H, label: '网页' }); fs.writeFileSync(`${TMP}/ref_${k}.png`, Buffer.from(cells.at(-1).d.split(',')[1], 'base64')); if (p.logs.length) console.log(p.logs.join('\n').slice(0, 1500)); x += w + G; }
    await sheet(cells, x - G, H * 2 + G, OUT + '/对照_原图.png');
  },
  async angles() {
    const N = 480, p = await b.page(U + '?shot=1&dpr=2&view=face&rest=1&' + EXTRA, N, N), cells = [], P = [0, 25, -10];
    for (let j = 0; j < 3; j++) for (let i = 0; i < 12; i++) { await p.ev(`fl.setCam(${i * 30},${P[j]},fl.fitDist());fl.tick(0)`); cells.push({ d: await grab(p), x: i * N, y: j * N, w: N, h: N, label: i ? '' : ['平视', '俯 25', '仰 10'][j] }); }
    await sheet(cells, 12 * N, 3 * N, OUT + '/各角度.png');
  },
  async video(file, n, fps, setup, frame, w = 900, h = 900, q = 'view=face&rest=1') {
    const p = await b.page(U + '?shot=1&dpr=2&' + q + '&' + EXTRA, w, h); await p.ev(setup || '0'); const f = spawn(FF, ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-vf', `scale=${w}:${h}:flags=area`, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '15', '-movflags', '+faststart', file], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < n; i++) { const d = await p.ev(`(()=>{${frame(i)};return fl.renderer.domElement.toDataURL('image/jpeg',.96)})()`); if (!f.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise(r => f.stdin.once('drain', r)); }
    f.stdin.end(); await new Promise(r => f.on('close', r)); if (p.logs.length) console.log(p.logs.join('\n').slice(0, 1500)); console.log(file);
  },
  async spin() { const n = 240; await jobs.video(OUT + '/转圈.mp4', n, 30, '', i => `fl.setCam(${-31 + i * 360 / n},${4 + 6 * Math.sin(i / n * Math.PI * 2)},fl.fitDist()*.98);fl.tick(1/30)`); },
  // 甩头：左右急转头，再点头，再甩头；左边正侧前方看，右边背后看
  async shake() { await jobs.video(OUT + '/甩头.mp4', 420, 60, `fl.setCam(-22,5,fl.fitDist()*1.16)`, i => `${{ 20: "fl.act('turn');", 190: "fl.act('nod');", 310: "fl.act('shake');" }[i] || ''}fl.tick(1/60)`); },
  async shakeback() { await jobs.video(TMP + '/甩头_背.mp4', 420, 60, `fl.setCam(150,5,fl.fitDist()*1.16)`, i => `${{ 20: "fl.act('turn');", 190: "fl.act('nod');", 310: "fl.act('shake');" }[i] || ''}fl.tick(1/60)`); },
  async wind() { await jobs.video(OUT + '/起风.mp4', 540, 60, `fl.setCam(-22,5,fl.fitDist()*1.16)`, i => `${{ 30: 'fl.setWind(1);', 400: 'fl.setWind(0);' }[i] || ''}fl.tick(1/60)`); },
  // ---------------- 全身 ----------------
  async body() {
    const w = 330, h = 660, p = await b.page(U + '?shot=1&dpr=2&act=idle&at=2&' + EXTRA, w, h), cells = [], P = [0, 25];
    for (let j = 0; j < 2; j++) for (let i = 0; i < 12; i++) { await p.ev(`fl.setCam(${-i * 30},${P[j]},fl.fitDist()*.98);fl.tick(0)`); cells.push({ d: await grab(p), x: i * w, y: j * h, w, h, label: i ? '' : ['平视', '俯 25'][j] }); }
    await sheet(cells, 12 * w, 2 * h, OUT + '/全身_各角度.png'); if (p.logs.length) console.log(p.logs.join('\n').slice(0, 1500));
  },
  // 和原图同角度、同姿势并排
  async refbody() {
    const cells = [], G = 8, H = 1000; let x = 0;
    for (const r of REFB) { const w = Math.round(H * r.box[2] / r.box[3]), p = await b.page(U + '?shot=1&dpr=2&act=idle&at=2&' + EXTRA, w, H);
      await p.ev(`(()=>{fl.ACTIONS.ref={blend:0,f:t=>{const P=fl.ACTIONS.idle.f(2);(${r.pose})(P);return P}};fl.body.play('ref',true);fl.S.light=${r.light};fl.S.expr='${r.expr || ''}';const T=fl.THREE,t=new T.Vector3(${r.at}),d=${r.h}/2/Math.tan(9*Math.PI/180),y=${-r.yaw}*Math.PI/180,q=${r.pitch}*Math.PI/180;fl.tick(0);fl.scene.updateMatrixWorld(true);fl.hair.reset();const c=fl.camera;c.position.set(Math.sin(y)*Math.cos(q),Math.sin(q),Math.cos(y)*Math.cos(q)).multiplyScalar(d).add(t);c.lookAt(t);fl.tick(0)})()`);
      const d = await grab(p); fs.writeFileSync(`${TMP}/refbody_${r.k}.png`, Buffer.from(d.split(',')[1], 'base64')); cells.push({ f: REF + '/' + r.img, crop: r.box, x, y: 0, w, h: H, bg: r.bg, label: '原图 ' + r.k }, { d, x: x + w + 2, y: 0, w, h: H, label: '网页' }); if (p.logs.length) console.log(p.logs.join('\n').slice(0, 1500)); x += w * 2 + 2 + G; }
    await sheet(cells, x - G, H, OUT + '/全身_对照原图.png');
  },
  async poses() {
    const L = [['idle', '站立', [0, 3, 6, 9]], ['wave', '挥手', [.3, .9, 1.35, 1.75]], ['walk', '走路', [0, .13, .27, .4]], ['sit', '坐下', [.45, .8, 1.15, 3]], ['stretch', '伸懒腰', [.7, 1.2, 2.8, 4.8]], ['back', '背手', [1, 1, 1, 1]], ['fist', '握拳', [.2, .5, 1.5, 1.5]], ['open', '张手', [.2, .5, 1.5, 1.5]]], w = 300, h = 560, cells = []; const p = await b.page(U + '?shot=1&dpr=2&' + EXTRA, w, h);
    for (let j = 0; j < L.length; j++) { const [n, zh, T] = L[j]; for (let i = 0; i < 4; i++) { const yaw = { back: [-31, -100, -160, 180], walk: [-70, -70, -70, -70], sit: [-55, -55, -55, -35], fist: [-31, -31, -31, -80], open: [-31, -31, -31, 0] }[n]?.[i] ?? -31;
      await p.ev(`(()=>{fl.body.play('idle',true);fl.body.seek(1);fl.tick(0);fl.scene.updateMatrixWorld(true);fl.hair.reset();fl.body.play('${n}',${n === 'idle' || n === 'walk'});for(let k=0;k<${Math.round(T[i] * 60)};k++)fl.tick(1/60);fl.setCam(${yaw},5,fl.fitDist());if('${n}'==='stretch'){fl.camera.position.y+=.05}fl.tick(0)})()`);
      const r = j >> 1, c = (j & 1) * 4 + i; cells.push({ d: await grab(p), x: c * w + (j & 1) * 10, y: r * (h + 10), w, h, label: i ? '' : zh }); } }
    await sheet(cells, 8 * w + 10, 4 * (h + 10) - 10, OUT + '/动作.png'); if (p.logs.length) console.log(p.logs.join('\n').slice(0, 1500));
  },
  // 逐动作看重心和先后：每个动作正面、侧面各 6 帧，侧面画一条竖线标出重心，绿 = 落在脚或凳面上
  async frames() {
    const L = { idle: [2, 7.7, 10, 16.9, 19, 26], wave: [.2, .5, .9, 1.4, 1.8, 3.5], walk: [0, .17, .34, .51, .68, .85], sit: [.4, .7, .95, 1.2, 1.5, 3.2], stand: [.25, .5, .75, 1.0, 1.3, 1.7], stretch: [.3, .8, 1.3, 2.8, 4.6, 5.6], back: [.2, .5, .8, 2, 4, 6], fist: [.15, .35, .6, .9, 1.4, 1.8], open: [.15, .35, .6, .9, 1.5, 2.5] }, w = 330, h = 560;
    for (const n of (process.env.A || Object.keys(L).join(',')).split(',')) { const p = await b.page(U + '?shot=1&dpr=2&' + EXTRA, w, h), cells = []; await p.ev(COM);
      for (const [r, yaw] of [[0, 0], [1, -90]]) for (let i = 0; i < 6; i++) { const T = L[n][i];
        const lab = await p.ev(`(()=>{fl.body.play('idle',true);fl.body.seek(1);fl.tick(0);fl.scene.updateMatrixWorld(true);fl.hair.reset();const go=t=>{for(let k=0;k<Math.round(t*60);k++)fl.tick(1/60)};${n === 'stand' ? `fl.body.play('sit',true);go(4);fl.body.play('idle');` : `fl.body.play('${n}',${n === 'idle' || n === 'walk'});`}go(${T});fl.setCam(${yaw},3,fl.fitDist());const c=com();cl.position.set(c.x,0,c.z);cl.material.color.set(c.ok?0x35a060:0xd04030);fl.tick(0);return '膝 '+fl.body.out.knee.map(x=>x.toFixed(0)).join('/')})()`); cells.push({ d: await grab(p), x: i * w, y: r * h, w, h, label: T + ' 秒 ' + (r ? '' : lab) }); }
      await sheet(cells, 6 * w, 2 * h, `${TMP}/f_${n}.png`); if (p.logs.length) console.log(p.logs.join('\n').slice(0, 1500)); }
  },
  // 走路：左半侧面、右半半侧，脚下画随地面后退的刻度，看脚滑不滑
  // 四段连续画面（水手服）：待机转一圈、走路、挥手、坐下再站起。眨眼、呼吸、看镜头都开着
  async clips() {
    const S = "fl.S.life=true;fl.S.look=true;for(let i=0;i<90;i++)fl.tick(1/60);", V = (n, sec, act, setup, frame) => jobs.video(OUT + '/录像_' + n + '.mp4', Math.round(sec * 60), 60, S + setup, frame, 900, 1100, 'wear=sailor_top,skirt_set,footwear&at=0&act=' + act);
    await V('待机转圈', 12, 'idle', 'fl.setCam(0,4,fl.fitDist());', i => `fl.setCam(${-i * 360 / 720},4,fl.fitDist());fl.tick(1/60)`);
    await V('走路', 8, 'walk', '', i => `fl.setCam(${-75 + 60 * (.5 - .5 * Math.cos(i / 480 * Math.PI * 2))},3,fl.fitDist());fl.tick(1/60)`);
    await V('挥手', 6, 'idle', 'fl.setCam(-14,3,fl.fitDist());', i => `${i === 45 ? "fl.body.play('wave');" : ''}fl.tick(1/60)`);
    await V('坐下站起', 11, 'idle', 'fl.setCam(-38,4,fl.fitDist());', i => `${{ 45: "fl.body.play('sit');", 390: "fl.body.play('idle');" }[i] || ''}fl.tick(1/60)`);
  },
  // 整套单张大图：两套衣服 × 正、侧、后半侧、坐、走、挥手，再加头部近景。先跑一段物理，裙摆和头发落稳了才拍
  async set() {
    const SETS = [['水手服', 'sailor_top,skirt_set,footwear'], ['短袖短裤', 'basetop,baseshorts']], L = [['正', 'idle', 0, 2.5, 0], ['侧', 'idle', 0, 2.5, -80], ['后半侧', 'idle', 0, 2.5, -145], ['坐', 'sit', 0, 5, -35], ['坐_正', 'sit', 0, 5, 0], ['走', 'walk', 0, 2.04, -55], ['走_侧', 'walk', 0, 2.30, -90], ['挥手', 'wave', 0, 1.62, -15]];
    const cam = (y, h, cy, p = 0) => `{fl.setCam(${y},${p},${h}/2/Math.tan(9*Math.PI/180));const t=new fl.THREE.Vector3(0,${cy},0),o=fl.ctl.target.clone();fl.camera.position.add(t).sub(o);fl.camera.lookAt(t);fl.tick(0)}`, save = async (p, n) => { fs.writeFileSync(OUT + '/' + n + '.png', Buffer.from((await grab(p)).split(',')[1], 'base64')); console.log(OUT + '/' + n + '.png'); };
    for (const [sn, w] of SETS) for (const [n, a, at, t, y] of L) { const p = await b.page(U + `?shot=1&dpr=2&act=${a}&at=${at}&wear=${w}&` + EXTRA, 900, 1200); await p.ev(`for(let i=0;i<${Math.round(t * 60)};i++)fl.tick(1/60);` + cam(y, a === 'sit' ? 1.42 : 1.72, a === 'sit' ? .63 : .80)); await save(p, sn + '_' + n); }
    const H = [['正', 0, 0], ['半侧', -35, 0], ['侧', -80, 0], ['后半侧', -145, 0], ['俯半侧', -30, 22]], p = await b.page(U + `?shot=1&dpr=2&act=idle&at=0&wear=${SETS[0][1]}&` + EXTRA, 1000, 1000); await p.ev('for(let i=0;i<150;i++)fl.tick(1/60)');
    for (const [n, y, q] of H) { await p.ev(cam(y, .46, 1.40, q)); await save(p, '头部_' + n); }
  },
  async walk() { const n = 270; await jobs.video(OUT + '/走路.mp4', n, 60, `(()=>{const T=fl.THREE,g=new T.Group();for(let i=-6;i<=6;i++){const m=new T.Mesh(new T.PlaneGeometry(.5,.006).rotateX(-Math.PI/2),new T.MeshBasicMaterial({color:0xd8d2cb}));m.position.set(0,.0002,i*.16);g.add(m)}fl.scene.add(g);window.gr=g;fl.setCam(-88,5,fl.fitDist()*.98)})()`, i => `const a=${i};if(a===135)fl.setCam(-30,8,fl.fitDist()*.98);fl.tick(1/60);gr.position.z=-((a/60*fl.walkSpeed)%.16)`, 720, 960, 'act=walk'); },
  async bodyspin() { const n = 300; await jobs.video(OUT + '/全身转圈.mp4', n, 30, '', i => `fl.setCam(${-31 + i * 360 / n},${5 + 5 * Math.sin(i / n * Math.PI * 2)},fl.fitDist()*.98);fl.tick(1/30)`, 720, 1080, 'act=idle'); },
  async page() {
    const cells = []; let x = 0; for (const [w, h, sc, mob, k] of [[1440, 900, 1, false, 1], [390, 844, 3, true, 900 / 844]]) { const p = await b.page(U + '?' + EXTRA, w, h, sc, mob); await p.ev(`fl.S.nextBlink=99`); await new Promise(r => setTimeout(r, 2200)); const f = `${TMP}/page_${w}.png`; await p.png(f); const W1 = Math.round(w * k); cells.push({ f, x, y: 0, w: W1, h: 900 }); x += W1 + 16; if (p.logs.length) console.log(p.logs.join('\n').slice(0, 1500)); await p.go('about:blank').catch(() => { }); }
    await sheet(cells, x - 16, 900, OUT + '/页面截图.png', '#bbb');
  },
  // 帧时间：真的等显卡画完。单帧 = 画一帧就读回一个像素（含等待和显卡降频，偏高）；连续 = 连画 10 帧再读回，除以 10（和实际连续播放接近）
  async perf() {
    for (const [nm, q, w, h] of [['正式版 全身 1600×1000 两倍像素', 'low=0&dpr=2', 1600, 1000], ['低面版 全身 390×844 两倍像素', 'low=1&dpr=2', 390, 844], ['正式版 脸 1600×1000 两倍像素', 'low=0&dpr=2&view=face', 1600, 1000]]) {
      const p = await b.page(U + '?shot=1&act=walk&' + q, w, h); const r = await p.ev(`(()=>{const g=fl.renderer.getContext(),px=new Uint8Array(4),rd=()=>g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px),A=[],B=[],C=[];fl.setWind(1);fl.renderer.info.autoReset=false;for(let i=0;i<120;i++){fl.tick(1/60);rd()}
 for(let i=0;i<300;i++){fl.renderer.info.reset();const t=performance.now();fl.tick(1/60);A.push(performance.now()-t);rd();B.push(performance.now()-t)}const tri=fl.renderer.info.render.triangles,calls=fl.renderer.info.render.calls;
 for(let i=0;i<60;i++){const t=performance.now();for(let k=0;k<10;k++)fl.tick(1/60);rd();C.push((performance.now()-t)/10)}
 const m=a=>{a=[...a].sort((x,y)=>x-y);return[a[a.length>>1].toFixed(2),a[Math.floor(a.length*.95)].toFixed(2)]};let h=0;const t=performance.now();for(let i=0;i<1000;i++)fl.hair.update(1/60);h=(performance.now()-t)/1000;return{cpu:m(A),one:m(B),many:m(C),hair:h.toFixed(3),tri,calls}})()`);
      console.log(nm, `连续 中位 ${r.many[0]} / 95% ${r.many[1]} ms，单帧等显卡 ${r.one[0]} / ${r.one[1]} ms，脚本 ${r.cpu[0]} ms，头发物理 ${r.hair} ms，每帧提交 ${r.tri} 面 ${r.calls} 次`);
    }
  },
};
let code = 0; try { for (const t of todo) if (jobs[t]) await jobs[t](); else console.log('没有这一项', t); } catch (e) { console.error(e); code = 1; } await b.close(); s.close(); process.exit(code);
