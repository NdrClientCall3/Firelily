// 出交付图：node tools/facesheets.mjs [名字…] → out/。改前那套网页在 head2/tmp/before/web（没有就跳过对比图）
import { spawnSync } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const W = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), H = W, OUT = W + '/out', TMP = W + '/tmp', OLD = TMP + '/before/web/tools/face.mjs', NEW = W + '/tools/face.mjs', want = process.argv.slice(2);
const run = (tool, out, c, w, h, wide, L, env = {}) => { const f = TMP + '/_' + path.basename(out) + '.json'; fs.writeFileSync(f, JSON.stringify(L)); const r = spawnSync('node', [tool, out, c, w, h, wide, '@' + f], { encoding: 'utf8', env: { ...process.env, ...env } }); if (r.stdout || r.stderr) console.log((r.stdout + r.stderr).slice(0, 800)); console.log(out); };
const F = [['', '平静'], ['smile', '微笑'], ['happy', '笑眼'], ['helpless', '无奈'], ['sleepy', '困'], ['yawn', '打哈欠'], ['surprise', '惊讶'], ['sad', '难过'], ['scorn', '嫌弃'], ['shy', '害羞'], ['focus', '专注']], C = [0, 1.392, .055];
const J = {
  表情总表() { run(NEW, OUT + '/表情总表.png', 11, 330, 350, .21, [0, -35, -60].flatMap(y => F.map(([e, t]) => ({ y, e, c: C, t: y ? t + ' ' + -y + '°' : t })))); },
  口型() { run(NEW, OUT + '/口型.png', 5, 330, 300, .15, [0, -35, -60].flatMap(y => [['sil', '闭'], ['small', '小张'], ['big', '大张'], ['round', '圆'], ['flat', '扁']].map(([v, t]) => ({ y, c: [0, 1.36, .08], js: `fl.face.say('${v}');fl.face.update(0,true);fl.face.say(null)`, t: t + (y ? ' ' + -y + '°' : '') })))); },
  视线() { const G = [[0, 0, '正前'], [1, 0, '她的左'], [-1, 0, '她的右'], [0, 1, '上'], [0, -1, '下'], [.8, .7, '左上'], [-.8, -.7, '右下'], ['cam', 0, '看镜头']]; run(NEW, OUT + '/视线.png', 8, 330, 270, .19, [0, -28, -50, 40].flatMap(y => G.map(([a, b, t]) => ({ y, c: [0, 1.40, .055], js: a === 'cam' ? 'fl.S.cam=1;fl.tick(0);fl.S.cam=0' : `fl.face.look(${a},${b});fl.face.update(0,true)`, t: t + (y ? ' / 镜头' + (y < 0 ? '左' : '右') + Math.abs(y) + '°' : '') })))); },
  眨眼过程() { run(NEW, OUT + '/眨眼过程.png', 8, 330, 230, .18, [[0, 0], [-35, 0], [-52, 0], [-40, -22], [-20, 25]].flatMap(([y, p]) => [0, .15, .3, .45, .6, .75, .9, 1].map(b => ({ y, p, c: [0, 1.405, .055], js: `fl.face.blink(${b});fl.face.update(0,true)`, t: `合 ${Math.round(b * 100)}%` + (b ? '' : `  侧${-y}° ${p < 0 ? '仰' + -p : p ? '俯' + p : ''}`) })))); },
  大角度() {
    const L = [[-35, 0, 'e_closed'], [-48, 0, 'e_closed'], [-48, 0, 'e_smile'], [-40, -22, 'e_closed'], [-45, 0, ''], [-55, 0, ''], [-60, 0, ''], [-65, 0, '']], M = [[0, 25, ''], [-20, 25, ''], [-35, 30, ''], [-30, -25, ''], [-50, -25, ''], [-62, -15, ''], [-90, 0, ''], [-90, -15, '']], t = (k, [y, p, e]) => `${k} 侧${-y}${p ? (p > 0 ? ' 俯' : ' 仰') + Math.abs(p) : ''}${e === 'e_closed' ? ' 闭眼' : e ? ' 笑眼' : ''}`, X = (k, l) => l.map(([y, p, e]) => ({ y, p, e, c: p > 0 ? [0, 1.40, .06] : p < 0 ? [0, 1.375, .07] : [0, 1.385, .06], t: t(k, [y, p, e]) }));
    [[L, 1], [M, 2]].forEach(([l, n]) => { run(OLD, `${TMP}/_o${n}.png`, 8, 330, 300, .18, X('改前', l)); run(NEW, `${TMP}/_n${n}.png`, 8, 330, 300, .18, X('改后', l)); }); py(`o=Image.new('RGB',(2640,1200));[o.paste(Image.open(T+f),(0,i*300)) for i,f in enumerate(['/_o1.png','/_n1.png','/_o2.png','/_n2.png'])];o.save(O+'/大角度.png')`);
  },
  平静脸对比() {
    const Y = [0, -10, -20, -30, -35, 20, 35], X = k => Y.map(y => ({ y, c: [0, 1.40, .04], w: .25, t: k + ' ' + Math.abs(y) + '°' + (y > 0 ? ' 另一侧' : '') })); run(OLD, TMP + '/_c0.png', 7, 370, 400, .25, X('改前')); run(NEW, TMP + '/_c1.png', 7, 370, 400, .25, X('改后'));
    py(`a,b=[Image.open(T+f).convert('RGB') for f in ('/_c0.png','/_c1.png')]
m=np.ones((400,2590),bool);m[:28]=0
d=np.abs(np.asarray(a).astype(int)-np.asarray(b)).max(2)*m;n=[int((d[:,i*370:i*370+370]>12).sum()) for i in range(7)];print('差超过 12/255 的像素',n)
e=Image.fromarray(np.clip(255-d*6,0,255).astype('uint8')).convert('RGB');g=ImageDraw.Draw(e);f=ImageFont.truetype('msyh.ttc',18);[g.text((i*370+8,6),'差别 '+str(k)+' 像素（共 148000）',font=f,fill=(40,40,40)) for i,k in enumerate(n)]
o=Image.new('RGB',(2590,1200));o.paste(a,(0,0));o.paste(b,(0,400));o.paste(e,(0,800));o.save(O+'/平静脸对比.png')`);
  },
};
const py = c => { const r = spawnSync('D:/apps/freecad/bin/python.exe', ['-c', `from PIL import Image,ImageDraw,ImageFont\nimport numpy as np\nT=${JSON.stringify(TMP)};O=${JSON.stringify(OUT)}\n` + c], { encoding: 'utf8', env: { ...process.env, PYTHONUTF8: '1' } }); console.log((r.stdout + r.stderr).slice(0, 1500)); };
fs.mkdirSync(OUT, { recursive: true }); for (const k of want.length ? want : Object.keys(J)) J[k]();
