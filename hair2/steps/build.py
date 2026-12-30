# blender -b --factory-startup --python build.py  →  火莉莉_头发.blend、bones.json
import bpy, sys, os, json, importlib, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(H); sys.path.insert(0, H)
import core, spec; from core import *
from mathutils import Vector; from mathutils.bvhtree import BVHTree
HEAD = os.path.dirname(W)+'/body2/火莉莉_头_收脖.blend'
LOD, DENS = 'high', (1.62, {3: 4, 4: 5, 5: 7, 6: 9, 10: 14}); LOW = (1., {})      # 正式版加密行和列，低面版用表里原来的密度
rng = np.random.default_rng(7); CH = {}; MESH = []; rid = 0
# ---------------- 权重：每缕一条骨链，缝以上和左右邻居平滑地分 ----------------
def seg(f, s, P):
    if not f.get('nb'): return {'head': 1.}
    a, b = float(sz(f['zr'], P)), float(sz(f.get('cz', f['z']), P)); n = f['nb']; x = (s-a)/(b-a)*n; r = {}; nm = lambda k: 'head' if k < 0 else 'hp_%s_%d' % (f['chain'], k+1); left = 1.
    for k in range(n-1, -1, -1):                                                   # 从尖往上，每个关节前后各半节平滑过渡
        t = float(sm(x, k-.35, k+.45)); r[nm(k)] = left*t; left *= 1-t
    r['head'] = left; return {k: v for k, v in r.items() if v > 1e-3}
def make(name, d, **kw):
    global rid
    d = dict(d); fs = d['fingers']; P = d['P']
    for f in fs: rid += 1; f['rid'] = rid
    def wf(s, u, f, cl, cr, i):
        w = dict(seg(f, s, P))
        for c, u_, k in ((cl, u, i-1), (cr, 1-u, i+1)):
            if c and 0 <= k < len(fs):
                t = .5*(1-float(sm(u_, 0, .5))); o = seg(fs[k], s, P); w = {b: w.get(b, 0)*(1-t)+o.get(b, 0)*t for b in set(w)|set(o)}
        return w
    for f in fs: f['wfun'] = wf
    M, out = panel(name, P, d['bounds'], d['slits'], fs, d['z0'], d['rows'], off=d['off'], inner=d.get('inner', 0.), bang=d.get('bang', 0.), open_=d.get('open_', (True, True)), dens=DENS, tz=d.get('tz'), trim=d.get('trim'), **kw); MESH.append(M)
    for o in out:
        if o['name'] and LOD == 'high': CH[o['name']] = o
    return M
STEP = os.environ.get('STEP', 'all'); OUT = os.environ.get('HAIR_OUT', W)      # 试做时写到别的文件夹
if STEP == 'cap':
    B = [[(1.6, a)] for a in np.linspace(0, 360, 25)]; M = Mesh('发帽'); N = 20; s = np.linspace(.0, float(sz(1.30, SIG)), N+1); ids = {}
    for j in range(N+1):
        for k in range(48): ids[j, k] = M.add(surf(k*7.5, s[j], spec.S1)[0], (0, 0), {'head': 1.}) if j or not k else ids[0, 0]
    for j in range(N):
        for k in range(48): M.quad(ids[j, k], ids[j+1, k], ids[j+1, (k+1) % 48], ids[j, (k+1) % 48])
    MESH.append(M)
else:
    pass
def make_all():
    MESH.clear()
    make('头顶', spec.TOP); make('刘海', spec.BANG); make('里层', spec.INNER); make('后片', spec.BACK); make('鬓_左', spec.LOCK_L); make('鬓_右', spec.LOCK_R)
    for fn in getattr(spec, 'EXTRA', []): make(fn['name'], fn)
# ---------------- 发旋下来的几条短弧：很薄的发片压在表面上，一条边露出来成线，另一边和两头沉进去 ----------------
def arcs():
    P = spec.S2; M = Mesh('发旋弧')
    for pts, w, k in spec.ARCS:
        c = curve(pts, P); a, b = float(sz(pts[0][0], P)), float(sz(pts[-1][0], P)); n = 14 if LOD == 'high' else 7; ids = np.zeros((n+1, 4), int)
        for j in range(n+1):
            t = j/n; s_ = a+(b-a)*t; up = np.sin(np.pi*t)**.6
            for i, (u, o) in enumerate(((0, .0011), (.12, .0012), (.5, .0002), (1, -.0022))):
                x = surf(float(c(s_))+w*u*(.35+.65*up), s_, P, o*up-.0016*(1-up)); ids[j, i] = M.add(x[0], (u, t), {'head': 1.}, edge=float(i == 0), ln=k*up*(i < 2), oe=1., arc=1., th=float(c(s_)), sv=s_)
        for j in range(n):
            for i in range(3): q = (ids[j, i], ids[j+1, i], ids[j+1, i+1], ids[j, i+1]); M.quad(*(q if w > 0 else q[::-1]))
            # 露出来的那条边往里折一点，描边才有背面可画
        lo = [M.add(surf(float(c(a+(b-a)*j/n))+w*.22, a+(b-a)*j/n, P, -.0006)[0], (0, j/n), {'head': 1.}, under=1., ln=k*np.sin(np.pi*j/n)**.6, oe=1., arc=1., th=0., sv=0.) for j in range(n+1)]
        for j in range(n): q = (lo[j], lo[j+1], ids[j+1, 0], ids[j, 0]); M.quad(*(q if w > 0 else q[::-1]))
    MESH.append(M)
# ---------------- 头带：等宽，斜着一圈，两端压在鬓发下面 ----------------
def band():
    M = Mesh('头带', 'band'); P = spec.TOP['P']; n, m = 56, 6; w = .0375; T = np.linspace(-72, 72, n+1); BZ = lambda y: 1.5605-.62*(y+.118)
    ctr = []
    for t in T:
        lo, hi = float(sz(1.58, P)), float(sz(1.40, P))
        for _ in range(40):
            mi = (lo+hi)/2; p = surf(t, mi, P)[0]
            if p[2] > BZ(p[1]): lo = mi
            else: hi = mi
        ctr.append(lo)
    C = np.array([surf(t, c, P)[0] for t, c in zip(T, ctr)]); tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); ids = np.zeros((n+1, 2, m+1), int)
    for i, (t, c) in enumerate(zip(T, ctr)):
        nn = surf(t, c, P)[1]; up = np.cross(tg[i], nn); up = up/np.linalg.norm(up); up = up if up[2] > 0 else -up
        for k in range(m+1):
            q = (k/m-.5)*w; x = C[i]+up*q; lo, hi = 0., 3.                              # 落回发面上：沿法线找同一张面
            th0, s0 = t, c
            for _ in range(12):
                e = 1e-2; p0 = surf(th0, s0, P)[0]; a = (surf(th0+e*20, s0, P)[0]-p0)/(e*20); b = (surf(th0, s0+e*.1, P)[0]-p0)/(e*.1); r = x-p0; A = np.array([[a@a, a@b], [a@b, b@b]]); d = np.linalg.solve(A, [a@r, b@r]); th0 += d[0]; s0 += d[1]
            p0, n0 = surf(th0, s0, P); ed = abs(k/m-.5)*2; h = .0032*(1-ed**4*.45)
            ids[i, 0, k] = M.add(p0+n0*h, (i/n, k/m), {'head': 1.}, open=1., edge=float(k in (0, m)), ln=1., dark=float(np.clip((abs(t)-(k/m-.5)*4-23.5)/20, 0, 1))); ids[i, 1, k] = M.add(p0+n0*.0002, (i/n, k/m), {'head': 1.}, under=1., ln=1.)
    for i in range(n):
        for k in range(m): M.quad(ids[i, 0, k], ids[i+1, 0, k], ids[i+1, 0, k+1], ids[i, 0, k+1]); M.F[-1] = M.F[-1][::1]
        for k in range(m): M.quad(ids[i, 1, k+1], ids[i+1, 1, k+1], ids[i+1, 1, k], ids[i, 1, k])
        M.quad(ids[i, 1, 0], ids[i+1, 1, 0], ids[i+1, 0, 0], ids[i, 0, 0]); M.quad(ids[i, 0, m], ids[i+1, 0, m], ids[i+1, 1, m], ids[i, 1, m])
    MESH.append(M)
# ---------------- 头和头皮底子 ----------------
bpy.ops.wm.open_mainfile(filepath=HEAD); dg = bpy.context.evaluated_depsgraph_get(); ho = bpy.data.objects['头']; sub = next(m for m in ho.modifiers if m.type == 'SUBSURF'); lv = sub.levels
hv, hf = [], []
for o in bpy.data.objects:
    if o.type == 'MESH' and (o.name == '头' or o.name.startswith('耳影')):
        me = o.evaluated_get(dg).data; b = sum(len(x) for x in hv); hv.append(np.array([v.co for v in me.vertices])); hf += [[i+b for i in p.vertices] for p in me.polygons]
hv = np.concatenate(hv); hbv = BVHTree.FromPolygons(hv.tolist(), hf)
def scalp():
    me = ho.evaluated_get(dg).data; P = np.array([v.co for v in me.vertices]); Nn = np.array([v.normal for v in me.vertices]); M = Mesh('头皮')
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; ear = (x > .092) & (z < 1.437) & (y > -.034) & (y < .024)
    keep = ((z > 1.535-.0*x) | ((z > 1.44) & (y > -.075)) | ((y > .012) & (z > 1.335))) & ~ear; mp = {}
    for p in me.polygons:
        if all(keep[v] for v in p.vertices):
            for v in p.vertices:
                if v not in mp: mp[v] = M.add(P[v]+Nn[v]*.0016, (0, 0), {'head': 1.}, inner=1., scalp=1., ln=0.)
            M.F.append([mp[v] for v in p.vertices])
    MESH.append(M)
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o.hide_render or o.name in ('描边壳',) or o.name.startswith('远眼'): bpy.data.objects.remove(o)
mats = {n: bpy.data.materials.new(n) for n in ('hair', 'band')}; mats['hair'].diffuse_color = (.87, .67, .33, 1)
for lod in (['high', 'low'] if STEP != 'cap' else ['high']):
    LOD, sfx = lod, '' if lod == 'high' else '_低面'
    if lod == 'low': DENS = LOW
    if STEP != 'cap': make_all(); arcs(); band(); scalp()
    # ---------------- 属性 ----------------
    allV = np.concatenate([np.array(m.V) for m in MESH]); off = np.cumsum([0]+[len(m.V) for m in MESH]); allF = [[i+o for i in f] for m, o in zip(MESH, off) for f in m.F]
    bv = BVHTree.FromPolygons(allV.tolist()+hv.tolist(), allF+[[i+len(allV) for i in f] for f in hf]); k_ = np.arange(32)+.5; ph = k_*2.399963; uu = k_/32; D0 = np.stack([np.sqrt(uu)*np.cos(ph), np.sqrt(uu)*np.sin(ph), np.sqrt(1-uu)], 1)
    PC, PR = np.array([0, .003, 1.44]), np.array([.156, .152, .17]); DIST = .016; bad = 0
    col = bpy.data.collections.new('头发' if lod == 'high' else '头发_低面'); bpy.context.scene.collection.children.link(col); ntri = {}
    for M in MESH:
        P = np.array(M.V); n = len(P); me = bpy.data.meshes.new(M.name+sfx); me.from_pydata(P.tolist(), [], M.F); me.materials.append(mats[M.mat]); me.update()
        for p in me.polygons: p.use_smooth = True
        N = normals(P, M.F); inv = weld(P); A = {k: np.array(v) for k, v in M.A.items()}; g = lambda k, d=0.: A.get(k, np.full(n, d))
        ntri[M.name] = sum(len(f)-2 for f in M.F)
        pn = (P-PC)/PR**2; pn /= np.linalg.norm(pn, axis=1, keepdims=True); ao = np.ones(n)
        if M.name != '头皮':
            for i in range(n):
                nn = N[i]*.5+pn[i]*(.5 if not g('under')[i] else 0); nn /= np.linalg.norm(nn)+1e-9; t = np.cross(nn, [0, 0, 1.] if abs(nn[2]) < .9 else [1., 0, 0]); t /= np.linalg.norm(t); D = D0 @ np.stack([t, np.cross(nn, t), nn]); o = Vector(P[i]+nn*7e-4)
                ao[i] = np.mean([1. if (h := bv.ray_cast(o, Vector(x), DIST))[0] is None else h[3]/DIST*.6 for x in D])
        E = np.array([(f[a], f[a-1]) for f in M.F for a in range(len(f))]); E = np.concatenate([E, E[:, ::-1]])
        for _ in range(2): s = np.zeros(n); c = np.zeros(n); np.add.at(s, E[:, 0], ao[E[:, 1]]); np.add.at(c, E[:, 0], 1); ao = .5*ao+.5*s/np.maximum(c, 1); s = np.bincount(inv, ao); ao = (s/np.bincount(inv))[inv]; ao = np.maximum(ao, 1-sm(np.hypot(P[:, 0], P[:, 1]-SIG['yp']), .012, .03))
        # 穿模检查：和头的距离
        if M.name != '头皮':
            dm = []
            for i in range(n):
                loc, nr, _, d = hbv.find_nearest(Vector(P[i])); dm.append(d if (Vector(P[i])-loc).dot(nr) > 0 else -d)
            dm = np.array(dm); print('%s 点 %d 面 %d，离头最近 %.1f 毫米，压进头里 %d 点' % (M.name, n, ntri[M.name], dm.min()*1000, (dm < 0).sum()), [tuple(np.round(P[i], 3)) for i in np.argsort(dm)[:3]] if dm.min() < 0 else '')
        v, q, ed = g('v'), g('q'), g('edge'); ow = g('ln', 1.)*np.ones(n)
        eq = np.where(g('u') < .5, g('ql'), g('qr'))
        if M.mat == 'hair' and M.name != '头皮': near = np.where((ed > 0) | (g('under') > 0), 0., sm(np.minimum(g('u'), 1-g('u')), 0, .45)); rp = np.maximum(np.maximum(sm(eq, .02, .42), g('oe')), sm(g('ab'), .0, .14)); ow *= near+(1-near)*rp*(1-.55*sm(q, .8, 1))
        if M.name.startswith('鬓'): top = sm(P[:, 2], 1.572, 1.590); ow = np.where((ed > 0) & (g('oe') > 0), ow*(1-top), ow)
        if M.name == '后片': ow = np.where((ed > 0) & (g('oe') > 0) & (P[:, 2] > 1.50), 0, ow)
        bk = np.full(n, {'里层': 4., '耳上_左': 4., '耳上_右': 4., '头顶': 4., '刘海': 2., '头皮': 4.}.get(M.name, 1.)); bk = np.maximum(bk, 1+1.2*sm(P[:, 2], 1.572, 1.590)) if M.mat == 'hair' else bk      # 发旋附近几张片叠在一起，线往后推，只留外轮廓
        if M.name.startswith('飘'): ow = ow*np.where(g('u') < .5, sm(v, .45, .85), sm(v, .12, .6))      # 细飘发的两条边不在同一处冒出来
        if M.name == '发旋弧': bk[:] = 1.
        az = np.abs((g('th')+180) % 360-180)
        if M.name == '后片':                                                        # 压在鬓发片底下的那几列不描，免得头顶冒细碎的线
            eL, eR = curve(spec.LOCK_L['bounds'][-1], spec.S1)(g('sv')), -curve(spec.LOCK_R['bounds'][0], spec.S1)(g('sv')); e_ = np.where((g('th')+180) % 360-180 > 0, eL, eR); ow = np.where((az < e_-1) & (P[:, 2] > 1.455), 0, ow)
        if M.name not in ('发旋弧', '头带'): ow = ow*np.where(g('under') > 0, sm(g('sv'), .55, .75), 1)      # 发旋附近上下两面几乎贴着，底面不描，免得冒细碎的黑线
        if M.name.startswith('鬓'): ow = ow*sm(g('sv'), .14, .25)                    # 鬓发片的根贴在发旋外圈，那里的外轮廓由中片和后片描
        if M.name == '头顶': bk = bk*(1-sm(P[:, 2], 1.586, 1.596))+1.6*sm(P[:, 2], 1.586, 1.596)
        if M.name == '头顶': ow = ow*np.maximum(1-sm(az, 7, 13), sm(P[:, 2], 1.588, 1.598))
        at = {'ow': ow, '_SB': .5-.5*g('dark'), '_BK': bk, 'ao': ao, 'inner': g('inner'), 'under': g('under'), 'v': v, 'q': q, 'side': g('side'), 'sw': g('sw'), 'bang': g('bang'), 'rid': g('rid'), 'open': g('open')}
        for k, x in at.items(): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', x.astype(np.float32))
        for k, x in (('_PN', pn), ('_ON', N*ow[:, None])): me.attributes.new(k, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', x.astype(np.float32).ravel())
        uv = me.uv_layers.new(name='UV'); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', np.array(M.UV)[li].astype(np.float32).ravel())
        ob = bpy.data.objects.new(M.name+sfx, me); col.objects.link(ob); vg = {}
        for i, w in enumerate(M.J):
            for b, x in w.items(): (vg.get(b) or vg.setdefault(b, ob.vertex_groups.new(name=b))).add([i], x, 'REPLACE')
    print('三角面', sum(ntri.values()), ntri)
    if lod == 'low': bpy.context.view_layer.layer_collection.children[col.name].exclude = True
# ---------------- 骨链 ----------------
if STEP != 'cap':
    J = dict(说明='blender 为 Blender 世界坐标（Z 上，脸朝 -Y，米），web 为网页坐标 (x,z,-y)。每束一条链，参数每束不同；读它的是 web/hair.js', 骨数=0, chains={}, colliders=json.load(open(os.path.dirname(W)+'/hair/bones.json', encoding='utf8'))['colliders'])
    KP = dict(bang=(.60, .30, .10, .007, 15), lock=(.50, .26, .30, .008, 26), side=(.40, .22, .35, .008, 30), back=(.42, .24, .35, .009, 28), short=(.60, .32, .25, .008, 16), fly=(.24, .16, .4, .004, 42))
    R3 = lambda p: [round(float(x), 5) for x in p]
    for nm in sorted(CH):
        o = CH[nm]; f = o['f']; P = o['P']; a, b = float(sz(f['zr'], P)), float(sz(f.get('cz', f['z']), P)); n = f['nb']; k = nm.split('_')[0].rstrip('LR'); st, dr, gr, ra, mx = KP[k]; J_ = [np.array([np.interp(s, o['s'], o['cen'][:, c]) for c in range(3)]) for s in np.linspace(a, b, n+1)]; r = lambda q: 1+q*(rng.random()*2-1); L = b-a
        thin = f.get('T', .0022) <= .003 and k != 'bang'; lx = (.88 if thin else 1.)
        J['chains']['hp_'+nm] = dict(parent='head', main=nm, follow=[], stiffness=round(st*r(.16)*lx, 3), drag=round(dr*r(.18), 3), gravity=round(gr*r(.2), 3), radius=ra, max_angle=round(mx*r(.15)*(1.15 if thin else 1), 1), max_angle_in={'lock': 7, 'side': 12}.get(k),
            nodes=[dict(name='hp_%s_%d' % (nm, i+1), parent='head' if i == 0 else 'hp_%s_%d' % (nm, i), blender=dict(head=R3(J_[i]), tail=R3(J_[i+1])), web=dict(head=R3((J_[i][0], J_[i][2], -J_[i][1])), tail=R3((J_[i+1][0], J_[i+1][2], -J_[i+1][1])))) for i in range(n)]); J['骨数'] += n
    json.dump(J, open(OUT+'/bones.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print('链', len(J['chains']), '骨', J['骨数'])
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/火莉莉_头发.blend', compress=True)
