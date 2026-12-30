# 头、头发、身体导出成一个 glb（正式版和低面版），衣服每件单独一个 glb 放在 models/wear/。只读，不改形状；身体缺 _PN 等属性时用后备算法。
# form 材质（人台的躯干和胯）只用来算遮挡，一个面都不写进去，网页里不可能露出来。
# 同时写 models/rig.json（骨架、手指弯曲轴、手型）、models/correctives.json（修正形变）、models/bones.json（头发链加身体碰撞体）。
# D:/apps/blender/blender.exe -b --factory-startup --python web/tools/export.py -- [high] [low]
import heapq, re, bpy, sys, os, glob, json, math, struct, zlib, gzip, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(H); M = os.path.dirname(W)
while not os.path.exists(M+'/rig/rig.json'): M = os.path.dirname(M)
HAIR, BONES = M+'/hair2/火莉莉_头发.blend', M+'/hair2/bones.json'
# 身体：有 body3 绑好的就用它（骨架、形变、手势在 body3/bind/），没有就用旧的 body/。环境变量 FL_BODY（blend）、FL_RIG、FL_BIND（放 correctives.json 和 tmp/ 的文件夹）指定别的副本试导
B3 = M+'/body3/火莉莉_身体_已绑定.blend'; BODY = os.environ.get('FL_BODY', B3 if os.path.exists(B3) else M+'/body/火莉莉_素体.blend'); BD = os.environ.get('FL_BIND', M+'/body3/bind' if BODY == B3 else os.path.dirname(BODY)); RIG = os.environ.get('FL_RIG', BD+'/rig.json' if os.path.exists(BD+'/rig.json') else M+'/rig/rig.json')
HEAD = os.environ.get('FL_HEAD', BODY if BODY == B3 or os.environ.get('FL_BODY3') else M+'/head2/火莉莉_头.blend')      # 绑好的身体文件里自带接好的头（脖子段挪过、权重算好），直接用它；用旧身体时才读单独的头
# 衣服：清单 clothes/outfit.json 说每件由哪些物体组成；绑好的 blend 放下面这些路径（有哪个读哪个），骨架和身体同一套
OUTFIT = M+'/clothes/outfit.json'; WEAR_BLENDS = [p for p in (os.environ.get('FL_WEAR') or M+'/clothes/火莉莉_衣服_已绑定.blend').split(';') if os.path.exists(p)]
CLOTH = M+'/clothes/cloth_bones.json'                                       # 裙摆、飘带、领后片的骨链和手感
TIE = dict(max_angle_in=5, max_angle=34)                                       # 飘带：往里最多摆几度、总共最多摆几度，免得尾端勾到中间拧成一条
def cloth_bones(): return [x for c in json.load(open(CLOTH, encoding='utf8'))['chains'].values() for x in c['nodes']] if os.path.exists(CLOTH) else []
OUT = {'high': W+'/models/firelily.glb', 'low': W+'/models/firelily_low.glb'}
todo = [a for a in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) if a in OUT] or ['high', 'low']

# ---------------- 可调表 ----------------
LINE_FACE = 1.0                      # 脸和脖子的线粗（1 = 标准线，网页里再定毫米数）
LINE_HAIR = 1.0
LINE_INNER = .6                      # 内层垫片原来没线，发尾按原图补上
LINE_FLAT = {}                       # 贴片（眉、睫毛等）本身就是线，不再描边
PROXY_C, PROXY_R = np.array([0, 1.44, .005]), np.array([.165, .19, .155])   # 头发代理椭球（网页坐标）
AO_DIST, AO_RAYS = .014, 40
BAND_AO = .72                         # 头带两端被侧发压住的灰影范围
SKIP_BONES = ('hair', 'bang')          # 旧头发骨不要
NECK = dict(r=.060, top=1.325, z0=1.2662, z1=1.318, w0=.18)     # 头到脖子的权重：断口处 head .18 / neck .82，往上平滑变成 head 1（和 body/tools/bend.py 一致）
QO, QS = np.array([0, .8, 0]), .82     # 位置压成 16 位整数的中心和半边长（米），精度 .025 毫米
# 头发碰撞体：两端按骨头定（骨头名、沿骨头的比例、再偏多少米），粗细按衣服和皮肤的外表面量，n 是量哪个方向。sym=1 自动左右各一个
COLLIDERS = [
  dict(name='肩颈', bone='chest', a=('neck', 0, (.020, -.006, -.014)), b=('uarmL', 0, (-.028, .020, -.005)), n=(0, 1, 0), sym=1, r=(.03, .06)),
  dict(name='肩头', bone='clavL', a=('uarmL', 0, (-.040, .012, -.003)), b=('uarmL', 0, (.008, -.006, -.001)), n=(.35, .94, 0), sym=1, r=(.03, .06)),
  dict(name='上臂', bone='uarmL', a=('uarmL', .09, (0, 0, 0)), b=('uarmL', .60, (0, 0, 0)), n=(.88, .46, 0), sym=1, r=(.03, .06)),
  dict(name='背', bone='chest', a=('chest', .90, (.030, 0, .012)), b=('chest', .06, (.030, 0, -.012)), n=(0, 0, -1), sym=1, r=(.05, .10)),
  dict(name='胸', bone='chest', a=('chest', .55, (.040, 0, .044)), b=('chest', .06, (.040, 0, .046)), n=(0, 0, 1), sym=1, r=(.05, .10)),
]
CORR = {'el': ('farm', 40, 130), 'kne': ('shin', 30, 120), 'up': ('uarm', 40, 100), 'hip': ('thigh', 30, 90)}      # 身体没给 correctives.json 时用（定稿说明里的公式）
KEYS_ORDER = ['e_open', 'e_quarter', 'e_closed', 'e_smile', 'g_left', 'g_right', 'g_up', 'g_down', 'n_side']
web = lambda P: np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)

# ---------------- 取网格 ----------------
def attr(me, n, dim=1):
    a = me.attributes.get(n)
    if a is None: return np.zeros((len(me.vertices), dim) if dim > 1 else len(me.vertices), np.float32)
    x = np.zeros(len(me.vertices)*dim, np.float32); a.data.foreach_get('value' if dim == 1 else 'vector', x)
    return x if dim == 1 else x.reshape(-1, dim)
def co(me): x = np.zeros(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', x); return x.reshape(-1, 3).astype(float)
def evalmesh(o): bpy.context.view_layer.update(); return o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
def polys(me):
    me.calc_loop_triangles(); n = len(me.loop_triangles)
    t = np.zeros(n*3, int); me.loop_triangles.foreach_get('loops', t); v = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', v)
    m = np.zeros(n, int); me.loop_triangles.foreach_get('material_index', m); return t.reshape(-1, 3), v, m
def smooth_normals(P, T):
    """合并同位置点，按夹角加权的平滑法线（描边和 NORMAL 都用）"""
    _, inv = np.unique(np.round(P/2e-6).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel()
    N = np.zeros((inv.max()+1, 3)); A = P[T]
    fn = np.cross(A[:, 1]-A[:, 0], A[:, 2]-A[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-20)
    for k in range(3):
        a, b = A[:, (k+1) % 3]-A[:, k], A[:, (k+2) % 3]-A[:, k]
        c = (a*b).sum(1)/np.maximum(np.linalg.norm(a, axis=1)*np.linalg.norm(b, axis=1), 1e-20)
        np.add.at(N, inv[T[:, k]], fn*np.arccos(np.clip(c, -1, 1))[:, None])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20); return N[inv]
def grab(o, me=None, P=None):
    me = me or evalmesh(o); P = co(me) if P is None else P; L, lv, mi = polys(me)
    d = dict(name=o.name, P=web(P), T=lv[L], mi=mi, mats=[m.name for m in o.data.materials], me=me)
    uvl = me.uv_layers[0] if len(me.uv_layers) else None
    if uvl: uv = np.zeros(len(me.loops)*2, np.float32); uvl.data.foreach_get('uv', uv); d['LT'] = L; d['luv'] = uv.reshape(-1, 2)
    d['N'] = smooth_normals(d['P'], d['T']); return d

# ---------------- 头 ----------------
def head_parts(lod):
    bpy.ops.wm.open_mainfile(filepath=HEAD); out = []
    shell = bpy.data.objects['描边壳']
    for m in shell.modifiers:
        if m.type == 'DISPLACE': m.show_viewport = False
    sm = evalmesh(shell); SP = web(co(sm)); gi = shell.vertex_groups['描边'].index
    SW = np.array([next((g.weight for g in v.groups if g.group == gi), 0.) for v in sm.vertices]); kd = {tuple(k): w for k, w in zip(np.round(SP/2e-5).astype(int).tolist(), SW)}
    from mathutils.kdtree import KDTree
    kt = KDTree(len(SP)); [kt.insert(p, i) for i, p in enumerate(SP)]; kt.balance()
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render or o is shell or o.name.startswith(('低面', '远眼')) or (HEAD == BODY and '头件' not in o): continue
        ks = o.data.shape_keys.key_blocks if o.data.shape_keys else []
        for k in ks[1:]: k.value = 0
        gn = [g.name for g in o.vertex_groups]; jw0 = None                      # 文件里有 head / neck 权重就照用（body3 接头时按脖口方向算好的）
        if 'head' in gn and 'neck' in gn: jw0 = [{gn[g.group]: g.weight for g in v.groups if gn[g.group] in ('head', 'neck') and g.weight > 1e-4} or {'head': 1.} for v in evalmesh(o).vertices]
        if o.name == '头':
            q = {}
            for a in ('_SB', 'blush', 'wb', 'line'): q[a] = None
            base = evalmesh(o); d = grab(o); full = d['P']
            for a in q: q[a] = attr(base, a)
            low = lod == 'low'
            if low:            # 低面：拓扑退回不细分的一层，点仍落在细分后的面上
                sub = next(m for m in o.modifiers if m.type == 'SUBSURF'); sub.show_viewport = False
                me0 = evalmesh(o); n0 = len(me0.vertices); d = grab(o, me0, np.stack([full[:n0, 0], -full[:n0, 2], full[:n0, 1]], 1)); q = {a: v[:n0] for a, v in q.items()}; sub.show_viewport = True
            d['keys'] = {}
            for k in ks[1:]:
                k.value = 1; d['keys'][k.name] = web(co(evalmesh(o)))[:len(d['P'])]-d['P']; k.value = 0
            ow = np.zeros(len(d['P']))
            for i, p in enumerate(d['P']):
                _, j, r = kt.find(p)
                if r < 3e-5: ow[i] = SW[j]
            mx = np.concatenate([web(co(x.data)) for x in bpy.data.objects if x.name.startswith('嘴线')]); c, h = (mx.min(0)+mx.max(0))/2, (mx.max(0)-mx.min(0))/2+.012      # 嘴周围的描边多往后推，正面不冒短线，侧脸轮廓还在
            h[1] += .012; c[1] += .008; d['bk'] = 1+3.*(np.abs(d['P']-c) < h).all(1)
            er = (q['wb'] < .5) & (ow < .5); ow[er] = .5; d['bk'][er] = 2      # 耳廓补一圈线，往后推，耳内不冒线
            d['ow'] = ow*LINE_FACE; d['sb'] = q['_SB']; d['fc'] = np.stack([q['blush'], q['line'], q['wb']], 1); d['neck'] = True
            print('描边权重命中', (ow > 0).sum(), '/', len(ow))
        else:
            d = grab(o); d['keys'] = {}
            for k in ks[1:]:
                k.value = 1; d['keys'][k.name] = web(co(evalmesh(o)))-d['P']; k.value = 0
            d['ow'] = np.zeros(len(d['P'])); d['sb'] = attr(d['me'], '_SB') if d['mats'][0] == 'ear' else np.zeros(len(d['P'])); d['fc'] = np.zeros((len(d['P']), 3))
            if o.name == '鼻线': d['mats'] = ['noseside']                                             # 鼻头小竖线：正面到半侧才有，标记 0
            elif d['mats'][0] == 'noseside': d['fc'][:, 0] = 1 if o.name.endswith('_L') else -1       # 左右标记，着色器按镜头只留一片
        if jw0: d['jw'] = jw0[:len(d['P'])]
        d['mats'] = [re.sub(r'\.\d+$', '', m) for m in d['mats']]; d.pop('me'); out.append(d)
    im = bpy.data.images['iris.png']; png = im.packed_file.data[:]
    return out, png

# ---------------- 头发 ----------------
def hair_parts(lod):
    """hair2：属性都在 blend 里算好了，这里只读。低面版在集合“头发_低面”"""
    bpy.ops.wm.open_mainfile(filepath=HAIR); out = []
    for o in (bpy.data.collections.get('头发_低面') if lod == 'low' and '头发_低面' in bpy.data.collections else bpy.data.collections['头发']).objects:
        d = grab(o, o.data); me = o.data; gn = [g.name for g in o.vertex_groups]; d['jw'] = [{gn[g.group]: g.weight for g in v.groups if g.weight > 1e-4} or {'head': 1.} for v in me.vertices]
        d['ow'] = attr(me, 'ow').copy(); d['bk'] = attr(me, '_BK').copy(); d['ao'] = attr(me, 'ao'); d['pn'] = web(attr(me, '_PN', 3).astype(float)); d['sb8'] = attr(me, '_SB'); d['keys'] = {}
        d['A'] = {k: attr(me, k) for k in ('inner', 'under', 'v', 'q', 'side', 'sw', 'bang', 'open', 'rid')}; d.pop('me'); out.append(d)
    return out

# ---------------- 身体 ----------------
def nbr_avg(n, T, X, k, it):
    """邻点平均"""
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E = np.unique(np.sort(E, 1), axis=0); E = np.concatenate([E, E[:, ::-1]])
    c = np.zeros(n); np.add.at(c, E[:, 0], 1); c = np.maximum(c, 1)[:, None]
    for _ in range(it): s = np.zeros_like(X); np.add.at(s, E[:, 0], X[E[:, 1]]); X = X*(1-k)+s/c*k; X = X/np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9)
    return X
def proxy_normals(P, N, T, jw, cloth):
    """代理法线后备算法：四肢按骨头做圆柱，躯干做椭圆柱，再抹匀。影子就是一整条，不跟着小起伏碎"""
    R_ = json.load(open(RIG, encoding='utf8')); O = np.zeros_like(P)
    for i, (p, r) in enumerate(zip(P, jw)):
        v = np.zeros(3)
        for b, w in r.items():
            k = b[:-1]
            if k in ('uarm', 'farm', 'ftw', 'thigh', 'shin'):
                k = 'farm' if k == 'ftw' else k; h, t = np.array(R_[k+b[-1]]['head']), np.array(R_[k+b[-1]]['tail']); a = (t-h)/np.linalg.norm(t-h); q = p-h; q = q-a*(q@a)
            elif b in ('hips', 'spine', 'chest', 'root') or k in ('clav',): q = np.array([p[0]/.125**2, 0, (p[2]-R_['spine']['head'][2])/.095**2])
            elif b in ('neck', 'head'): q = np.array([p[0], 0, p[2]-.006])
            else: q = N[i]
            v += w*q/max(np.linalg.norm(q), 1e-6)
        O[i] = v/max(np.linalg.norm(v), 1e-6)
    m = np.where(cloth, .30, .22)[:, None]; O = O*(1-m)+N*m; O /= np.linalg.norm(O, axis=1, keepdims=True)+1e-9; return nbr_avg(len(P), T, O, .5, 12)
BODY_ONLY = ('form', 'skin', 'nail', 'mline')
ALIAS = dict(t_white='shirt', t_whitepc='shirt', t_whites='collar', in_white='clothshade', in_shoe='shoeshade', t_line2='clothline', t_metal='buckle', t_shoe='shoe', t_sock='sock', t_bow='bow', t_skirt='skirt', t_line='')      # 做衣服时预览用的材质名 → 网页材质名；空 = 不要
WEAR_MATS = ('basetop', 'baseshorts', 'shirt', 'collar', 'bow', 'skirt', 'shorts', 'sock', 'shoe', 'buckle', 'clothshade', 'shoeshade', 'clothline')
SLOT = dict(sailor_top='top', skirt_set='bottom', footwear='feet', basetop='top', baseshorts='bottom', shirt='top', skirt='bottom', shorts='bottom', collar='extra', bow='extra', sock='feet', shoe='feet')      # 哪件穿在哪。上下都有衣服时网页才显示身体
SETS = [('sailor', '水手服', ['sailor_top', 'skirt_set', 'footwear']), ('plain', '短袖短裤', ['basetop', 'baseshorts'])]      # 页面上一套一套地换；件不全的不列
def mat_name(m):
    m = re.sub(r'\.\d+$', '', m); return 'nail' if m.startswith('nail') else ALIAS.get(m, m)
def outfit():
    """衣服清单：{物体名: 件名}, {件名: 清单里那一条}"""
    J = json.load(open(OUTFIT, encoding='utf8'))['items'] if os.path.exists(OUTFIT) else []; return {o: it['name'] for it in J for o in it['objects']}, {it['name']: it for it in J}
def take(o, lod, hi):
    """取一个物体的网格和所有属性。hi：没有现成的细分版时自己细分一档"""
    cage = o.data; ks = cage.shape_keys.key_blocks if cage.shape_keys else []; sub = next((m for m in o.modifiers if m.type == 'SUBSURF'), None) if hi else None
    if sub:
        o.hide_viewport = False; o.hide_set(False)
        for m in o.modifiers: m.show_viewport = m is sub
        sub.levels = 1
        for k in ks[1:]: k.value = 0
        me = evalmesh(o).copy(); P0 = co(me); K = {}
        for k in ks[1:]: k.value = 1; K[k.name] = co(evalmesh(o))-P0; k.value = 0
    else:
        me = cage; get = lambda D: (lambda x: (D.foreach_get('co', x), x.reshape(-1, 3).astype(float))[1])(np.zeros(len(me.vertices)*3, np.float32)); P0 = get(ks[0].data if ks else me.vertices); K = {k.name: get(k.data)-P0 for k in ks[1:]}
    d = grab(o, me, P0); n = len(P0); d['body'] = True; d['keys'] = {}
    for k, q in K.items():
        q = web(q)
        if np.abs(q).max() > 1e-5: q[np.linalg.norm(q, axis=1) < 3e-5] = 0; d['keys'][k] = q
    J = json.load(open(RIG, encoding='utf8')); J.update({x['name']: {} for x in cloth_bones()}); gn = [g.name for g in o.vertex_groups]; d['jw'] = [{gn[g.group]: g.weight for g in v.groups if gn[g.group] in J and g.weight > 1e-4} or {'chest': 1.} for v in me.vertices]
    has = lambda a: me.attributes.get(a) is not None and me.attributes[a].domain == 'POINT'; miss = [a for a in ('_ON', '_SB', '_BK', '_PN') if not has(a)]; print('网格', o.name, n, '点', '自己细分一档' if sub else '', '缺属性' if miss else '', *miss)
    on = web(attr(me, '_ON', 3).astype(float)) if has('_ON') else d['N'].copy(); d['ow'] = np.linalg.norm(on, axis=1); g_ = d['ow'] > 1e-3; d['No'] = np.where(g_[:, None], on/np.maximum(d['ow'], 1e-6)[:, None], d['N'])
    d['sb8'] = np.clip(attr(me, '_SB'), 0, 1) if has('_SB') else np.full(n, .5); d['bk'] = attr(me, '_BK').copy() if has('_BK') else np.ones(n)
    if has('part') and me.attributes['part'].data_type == 'INT': pt = np.zeros(n, np.int32); me.attributes['part'].data.foreach_get('value', pt); d['part'] = pt
    else: d['part'] = np.zeros(n, int)
    d['bl'] = np.clip(attr(me, '_BL'), 0, 1) if has('_BL') else np.zeros(n)      # 红晕
    ca = me.color_attributes.get('Col')
    if ca is not None:                                                            # 鞋底等底色：乘在材质颜色上，按 sRGB 数值存
        c = np.zeros(len(ca.data)*4, np.float32); ca.data.foreach_get('color_srgb', c); c = c.reshape(-1, 4)[:, :3].astype(float)
        if ca.domain == 'CORNER': lv = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', lv); q = np.zeros((n, 3)); k = np.zeros(n); np.add.at(q, lv, c); np.add.at(k, lv, 1); c = q/np.maximum(k, 1)[:, None]
        d['col'] = c
    d['mats'] = [mat_name(m) for m in d['mats']]; ci = [i for i, m in enumerate(d['mats']) if m not in BODY_ONLY]; cl = np.zeros(n, bool); cl[np.unique(d['T'][np.isin(d['mi'], ci)])] = True; d['cloth'] = cl; jt = lambda b, e=0: np.array(J[b]['head'])*(1-e)+np.array(J[b]['tail'])*e
    pn = web(attr(me, '_PN', 3).astype(float)) if has('_PN') else np.zeros((n, 3)); bad = np.linalg.norm(pn, axis=1) < .3
    if bad.any(): fb = proxy_normals(d['P'], d['N'], d['T'], d['jw'], cl); pn[bad] = fb[bad]
    if not cl.all():                                                              # 手指、脚趾：明暗交界跟着整只手脚走，抹匀代理法线，影子边不一格一格地抖
        hf = np.array([sum(w for b, w in r.items() if b[:2] in ('ix', 'md', 'rg', 'lt', 'th') and b[:5] != 'thigh' or b[:4] in ('hand', 'foot') or b[:3] == 'toe') for r in d['jw']]); m = (hf > .5) & ~cl; pc = nbr_avg(n, d['T'], pn.copy(), .5, HF_SMOOTH[lod]); t_ = np.clip((hf-.3)/.4, 0, 1)[:, None]*(~cl)[:, None]; pn = pn*(1-t_)+pc*t_
    pn /= np.linalg.norm(pn, axis=1, keepdims=True); ax = np.abs(d['P'][:, 0])
    if cl.any():
        m = np.isin(d['mi'], ci); pc = nbr_avg(n, d['T'][m], pn.copy(), .5, int(np.clip(24*max(1, n/3000), 5, 160))); pn[cl] = pc[cl]      # 布料的代理法线再抹匀一点，影子边缘不起波浪
        for i in np.nonzero(cl)[0]: d['jw'][i] = {('uasw'+b[-1] if b[:-1] == 'uarm' else b): w for b, w in d['jw'][i].items()}      # 袖子跟“不自转的上臂”走，胳膊内外旋时袖子不拧成麻花
        nk, sh, hp = jt('neck'), jt('uarmL'), jt('thighL')
        m = cl & (np.abs(ax-sh[0]-.030) < .052) & (np.abs(d['P'][:, 1]-sh[1]+.062) < .062); d['bk'][m] = np.maximum(d['bk'][m], 3); m = cl & (np.abs(ax-sh[0]+.008) < .030) & (np.abs(d['P'][:, 1]-sh[1]+.107) < .045); d['bk'][m] = np.maximum(d['bk'][m], 3.6)      # 腋下只留外轮廓，不冒半截短线
        m = cl & (ax < .04) & (np.abs(d['P'][:, 1]-hp[1]+.06) < .062); d['sb8'][m] = np.maximum(d['sb8'][m], .46)      # 裆部的暗渗到正面会冒出一块蓝点
        if 'baseshorts' in d['mats']: d['ow'] *= 1-np.clip((.050-ax)/.012, 0, 1)*np.clip((d['P'][:, 1]-.628)/.012, 0, 1)*cl      # 短裤裆部上下不描线（会断成几截），两条裤腿靠裤脚的分叉和浅影子区分
    for b in ('shin', 'farm'):                                                    # 膝和肘弯起来时侧面的褶会把描边壳顶出一小笔：关节附近的线多往后推，外轮廓不受影响
        for s_ in 'LR': r = np.linalg.norm(d['P']-jt(b+s_), axis=1); t_ = np.clip((JOINT_R+.02-r)/.02, 0, 1)*~cl; d['bk'] = np.maximum(d['bk'], 1+(JOINT_BK-1)*t_)
    d['pn'] = pn; d['mats'] = ['bodyline' if m == 'mline' else m for m in d['mats']]; d.pop('me'); return d
HEM_T, HEM_W = .0012, 2                                                         # 单层布的布边：往里翻多厚（米）、翻几圈面
def hem(d):
    """单层布的开口边往里翻一小条：布边有了厚度，描边壳在袖口、下摆、裤口外面才画得出线"""
    _, inv = np.unique(np.round(d['P']/2e-6).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); T = d['T']; cnt = {}
    for t in T[~np.isin(d['mi'], [i for i, m in enumerate(d['mats']) if m in ('clothline', 'clothshade', 'shoeshade')])]:      # 细线条本身就是开口的带子，不翻边
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): cnt.setdefault((min(inv[a], inv[b]), max(inv[a], inv[b])), []).append((a, b))
    E = [v[0] for v in cnt.values() if len(v) == 1]
    if not E: return d
    n = len(d['P']); O = np.zeros((inv.max()+1, 3)); edge = np.zeros(inv.max()+1, bool)
    for a, b in E: m = np.cross(d['P'][b]-d['P'][a], d['N'][a]+d['N'][b]); m /= np.linalg.norm(m)+1e-12; O[inv[a]] += m; O[inv[b]] += m; edge[inv[a]] = edge[inv[b]] = True      # 朝布外面
    O /= np.linalg.norm(O, axis=1, keepdims=True)+1e-12; near = edge.copy()
    for _ in range(HEM_W): m = near[inv[T]].any(1); near[inv[T[m]].ravel()] = True; keep = m
    F = T[keep]; use = np.unique(F); ix = {int(v): n+i for i, v in enumerate(use)}; f = np.vectorize(ix.get)
    rim = [q for a, b in E for q in ((b, a, ix[int(a)]), (b, ix[int(a)], ix[int(b)]))]; e_ = edge[inv[use]]
    add = dict(P=d['P'][use]-d['N'][use]*HEM_T, N=-d['N'][use], No=np.where(e_[:, None], O[inv[use]], -d['N'][use]), pn=d['pn'][use], ow=np.where(e_, 1., 0.), sb8=np.full(len(use), .2), bk=d['bk'][use], part=d['part'][use], bl=d['bl'][use], cloth=d['cloth'][use])
    q = edge[inv]; No = d['No'].copy(); No[q] = No[q]*.6+O[inv][q]; No[q] /= np.linalg.norm(No[q], axis=1, keepdims=True)+1e-12; d = dict(d, No=No)
    for k, v in add.items(): d[k] = np.concatenate([d[k], v])
    if 'col' in d: d['col'] = np.concatenate([d['col'], d['col'][use]])
    d['jw'] = d['jw']+[d['jw'][i] for i in use]; d['keys'] = {k: np.concatenate([v, v[use]]) for k, v in d['keys'].items()}; mi = d['mi']; d['T'] = np.concatenate([T, f(F)[:, ::-1], np.array(rim)]); d['mi'] = np.concatenate([mi, mi[keep], np.full(len(rim), mi[0])])
    for k in ('LT', 'luv'): d.pop(k, None)
    return d
ARM_CUT, THIGH_Y = .090, .72                                                     # 手臂上离肩关节多远以外、大腿上多高以下的 form 当皮肤导出（米）：两件上衣的袖口在 117 到 133 毫米，往里留三厘米
def split_form(d):
    """袖口和裙下能看进去的那截胳膊、大腿归到皮肤；上身和胯的 form 原样留着，后面整块丢掉"""
    fi, si = d['mats'].index('form'), d['mats'].index('skin'); RG = json.load(open(RIG, encoding='utf8')); h = lambda b: np.array(RG[b]['head'], float); T = d['T']; P = d['P']; w = lambda ks: np.array([sum(x for q, x in r.items() if q[:-1] in ks) for r in d['jw']])
    a0, a1 = h('uarmL'), h('farmL'); ax = (a1-a0)/np.linalg.norm(a1-a0); Q = P*np.where(P[:, :1] < 0, [[-1, 1, 1]], [[1, 1, 1]]); arm = (w(('uarm', 'farm', 'ftw')) > .8) & ((Q-a0)@ax > ARM_CUT); leg = (w(('thigh', 'shin')) > .8) & (P[:, 1] < THIGH_Y)
    m = (d['mi'] == fi) & (arm[T].all(1) | leg[T].all(1)); d['mi'] = np.where(m, si, d['mi']); print('  form 里手臂、大腿归皮肤', int(m.sum()), '面，丢掉', int((d['mi'] == fi).sum()), '面'); return d
def pick(d, mats): m = np.isin(d['mi'], [i for i, x in enumerate(d['mats']) if x in mats]); return dict(d, T=d['T'][m], mi=d['mi'][m], **({'LT': d['LT'][m]} if 'LT' in d else {}))
def body_parts(lod):
    """返回 身体各块、{衣服名: 各块}、身体各块每点被每件衣服罩住多深"""
    body, wear = [], {}; OBJ, ITEM = outfit()
    for path in [BODY]+[p for p in WEAR_BLENDS if p != BODY]:
        bpy.ops.wm.open_mainfile(filepath=path); mesh = {}
        for o in bpy.data.objects:                                                # 身体文件里自带的头（自定义属性“头件”）跳过，头另有文件
            if o.type != 'MESH' or '头件' in o or o.name.startswith(('骨_', 'ctx_', '脸_')): continue
            ms = {mat_name(m.name) for m in o.data.materials if m}
            if ms & set(BODY_ONLY) and path == BODY or ms & set(WEAR_MATS): mesh[o.name] = o
        for nm, o in mesh.items():
            fin = nm.endswith('_正式'); base = nm[:-3] if fin else nm; twin = base if fin else nm+'_正式'
            if twin in mesh:
                if fin != (lod == 'high'): continue
            elif o.hide_render: continue
            d = take(o, lod, lod == 'high' and not fin and twin not in mesh)
            if path == BODY and 'form' in d['mats']: d = split_form(d)
            if path != BODY: d['mats'] = ['clothline' if m == 'bodyline' else m for m in d['mats']]      # 鞋袜上的细线
            if path != BODY and d['cloth'].any(): d = hem(d)
            if 'baseshorts' in d['mats'] and 'clothline' in d['mats']:           # 裆部自带的缝线条也不要
                C = d['P'][d['T']].mean(1); x = (d['mi'] == d['mats'].index('clothline')) & (np.abs(C[:, 0]) < .045) & (C[:, 1] > .612) & (C[:, 1] < .84); print('  短裤裆部线条去掉', int(x.sum()), '面'); d['T'], d['mi'] = d['T'][~x], d['mi'][~x]
                for k in ('LT', 'luv'): d.pop(k, None)
            used = [m for i, m in enumerate(d['mats']) if (d['mi'] == i).any()]; own = [m for m in used if m in BODY_ONLY+('bodyline',)]; cl = [m for m in used if m in WEAR_MATS]
            if own and path == BODY: b = pick(d, own); body.append(b); body += nail_rings(b)
            if cl:
                names = [o['wear']] if 'wear' in o else [OBJ[base]] if base in OBJ else ([cl[0]] if not own else cl)      # 归哪件：物体自定义属性 wear > 清单 outfit.json > 第一种布料的名字；和身体混在一起的旧网格按材质拆
                for w in names:
                    if path != BODY and any(x.get('from') == BODY for x in wear.get(w, [])): wear[w] = []      # 衣服文件里有的，以衣服文件为准
                    wear.setdefault(w, []).append(dict(pick(d, cl if len(names) == 1 else [w]), **{'from': path}))
    cover = {w: [covered(b, L) for b in body] for w, L in wear.items()}
    RG = json.load(open(RIG, encoding='utf8'))
    for w in cover:                                                               # 上臂在袖子里会自转：罩住多深按离肩的距离整圈取平均，转到哪都一样
        for k, b in enumerate(body):
            for s_ in 'LR':
                a0, a1 = (np.array(RG[q+s_]['head'], float) for q in ('uarm', 'farm')); ax = a1-a0; L_ = np.linalg.norm(ax); q = np.array([sum(x for n_, x in r.items() if n_[:-1] in ('uarm', 'uasw', 'farm', 'ftw') and n_[-1] == s_) for r in b['jw']]); t = (b['P']-a0)@ax/L_; m = (q > .6) & (t > .02) & (t < L_*.95)
                if m.sum() < 20 or cover[w][k][m].max() <= 0: continue
                e = np.arange(.02, L_+.004, .004); c = np.array([cover[w][k][m & (np.abs(t-x) < .005)].mean() if (m & (np.abs(t-x) < .005)).any() else np.nan for x in e]); g = ~np.isnan(c); c = np.interp(e, e[g], c[g]); c = np.minimum.accumulate(c); c[c < .0008] = 0
                cover[w][k][m] = np.interp(t[m], e, c)
    for w, it in ITEM.items():
        if w in cover and 'foot' in it.get('hides_body', []):                     # 鞋袜：脚整只算罩住（射线从趾缝里可能漏）
            top = max(d['P'][np.unique(d['T'])][:, 1].max() for d in wear[w])-.018
            for k, b in enumerate(body): ft = np.array([sum(x for q, x in r.items() if q[:4] == 'foot' or q[:3] == 'toe') for r in b['jw']]) > .6; ft &= b['P'][:, 1] < top; cover[w][k] = np.where(ft, .05, cover[w][k])
    for k, b in enumerate(body):                                                  # form 没被罩住的地方：网页里会是个洞，报出来
        if 'form' in b['mats']:
            v = np.unique(b['T'][b['mi'] == b['mats'].index('form')]); a = np.max([cover[w][k][v] for w in wear], 0) if wear else np.zeros(len(v)); print('form', len(v), '点，不导出；没被衣服罩住的', int((a <= 0).sum()), '点')
    body = [pick(b, [m for m in b['mats'] if m != 'form']) for b in body]
    return [b for b in body if len(b['T'])], wear, {w: [c for c, b in zip(L, body) if len(b['T'])] for w, L in cover.items()}
def covered(d, L):
    """身体每点被这件衣服罩住多深（米）：往外能碰到衣服外层的里面才算，再从露出来的皮肤沿网格量过去"""
    V, F, off = [], [], 0
    for w in L: V.append(w['P']); F.append(w['T']+off); off += len(w['P'])
    bv = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist()); use = np.unique(d['T']); n = len(d['P']); hit = np.zeros(n, bool)
    lo, hi = np.concatenate([x[np.unique(w['T'])] for x, w in zip(V, L)]).min(0)-.03, np.concatenate([x[np.unique(w['T'])] for x, w in zip(V, L)]).max(0)+.03
    def ray(p, u, dist):
        o = Vector(p); u = Vector(u); left = dist
        for _ in range(4):
            q = bv.ray_cast(o, u, left)
            if q[0] is None: return False
            if q[1].dot(u) > .15: return True                                     # 从里面碰到外层
            left -= q[3]+1e-4; o = q[0]+u*1e-4
        return False
    for i in use:
        p, nn = d['P'][i], d['N'][i]
        if (p < lo).any() or (p > hi).any(): continue
        if ray(p+nn*1e-4, nn, .055): hit[i] = True; continue
        t = np.cross(nn, [0, 0, 1.] if abs(nn[2]) < .9 else [1., 0, 0]); t /= np.linalg.norm(t); b = np.cross(nn, t); hit[i] = sum(ray(p+nn*1e-4, (nn+t*np.cos(a)+b*np.sin(a))/1.4142, .10) for a in np.arange(6)*np.pi/3) >= 4
    _, inv = np.unique(np.round(d['P']/2e-6).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); T = d['T']; E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); G = {}
    for a, b in E: a_, b_ = inv[a], inv[b]; l = float(np.linalg.norm(d['P'][a]-d['P'][b])); G.setdefault(a_, {})[b_] = l; G.setdefault(b_, {})[a_] = l
    D = np.full(inv.max()+1, 9.); Q = []; op = np.zeros(inv.max()+1, bool); np.logical_or.at(op, inv[use], ~hit[use])
    for a in np.nonzero(op)[0]: D[a] = 0; Q.append((0., int(a)))
    heapq.heapify(Q)
    while Q:
        x, a = heapq.heappop(Q)
        if x > D[a] or x > .05: continue
        for b, l in G.get(a, {}).items():
            if x+l < D[b]: D[b] = x+l; heapq.heappush(Q, (x+l, int(b)))
    r = np.zeros(n); r[use] = D[inv[use]]; return np.where(hit, np.maximum(r, 1e-4), 0)
NAIL_W, NAIL_UP = .00050, .00018                                                # 指甲边线的宽、离甲面的高（米）
def nail_rings(d):
    """指甲边缘一圈细线：沿 nail 材质的边界往里做一条窄带，跟甲面一起动。模型自己在甲边画了 mline 就不再加"""
    if 'nail' not in d['mats']: return []
    T = d['T'][d['mi'] == d['mats'].index('nail')]
    if not len(T): return []
    _, inv = np.unique(np.round(d['P']/2e-6).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); cnt = {}
    for t in T:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): k = tuple(sorted((inv[a], inv[b]))); cnt.setdefault(k, []).append((a, b))
    E = [v[0] for v in cnt.values() if len(v) == 1]; vs = sorted({x for e in E for x in e}); ix = {v: i for i, v in enumerate(vs)}; rep = {}
    for v in vs: ix[v] = ix[rep.setdefault(inv[v], v)]
    if 'bodyline' in d['mats']:
        L = d['P'][np.unique(d['T'][d['mi'] == d['mats'].index('bodyline')])]
        if len(L) and np.median([np.linalg.norm(L-d['P'][v], axis=1).min() for v in vs]) < .001: print('甲边已有 mline，不加线'); return []
    I = np.zeros((len(vs), 3)); nb = [[] for _ in vs]
    for a, b in E: nb[ix[a]].append(d['P'][b]-d['P'][a]); nb[ix[b]].append(d['P'][a]-d['P'][b]); m = np.cross(d['N'][a]+d['N'][b], d['P'][b]-d['P'][a]); m /= np.linalg.norm(m)+1e-12; I[ix[a]] += m; I[ix[b]] += m      # 三角形逆时针，边的左边就是里面
    I /= np.linalg.norm(I, axis=1, keepdims=True)+1e-12; v = np.array(vs); up = d['P'][v]+d['N'][v]*NAIL_UP; n = len(v)
    F = [f for a, b in E for f in ((ix[a], ix[b], n+ix[b]), (ix[a], n+ix[b], n+ix[a]))]; two = lambda x: np.concatenate([x[v], x[v]])
    print('指甲边线', len(E), '段'); return [dict(name='甲边', body=True, P=np.concatenate([up, up+I*NAIL_W]), T=np.array(F), mi=np.zeros(len(F), int), mats=['nailline'], cloth=np.zeros(2*n, bool), N=two(d['N']), No=two(d['No']), pn=two(d['pn']), ow=np.zeros(2*n), sb8=np.full(2*n, .5), bk=np.ones(2*n), part=two(d['part']), bl=np.zeros(2*n), keys={k: two(q) for k, q in d['keys'].items()}, jw=[d['jw'][x] for x in vs]*2)]
JOINT_R, JOINT_BK = .062, 2.6
HF_SMOOTH = dict(high=14, low=4)
def top_loop(P, E, sg):
    """开口边连成一圈圈，取绕着脖子、最高（sg=1，身体）或最低（sg=-1，头）的那一圈"""
    par = {}
    def f(a):
        while par.setdefault(a, a) != a: a = par[a]
        return a
    for a, b in E: par[f(int(a))] = f(int(b))
    G = {}
    for a in list(par): G.setdefault(f(a), []).append(a)
    L = [np.array(sorted(v)) for v in G.values() if len(v) > 12]; L = [v for v in L if np.abs(P[v][:, 0].mean()) < .01 and np.ptp(P[v][:, 0]) < .13 and P[v][:, 1].mean() > 1.1]; return max(L, key=lambda v: sg*P[v][:, 1].mean())
SEAM = 1.2661
def weld_neck(parts, body):
    """头的断口和身体脖子上口：位置、法线、描边、权重全部对成一样"""
    from mathutils.kdtree import KDTree
    h = next(d for d in parts if d.get('neck')); T = np.sort(np.concatenate([h['T'][:, [0, 1]], h['T'][:, [1, 2]], h['T'][:, [2, 0]]]), 1); u, c = np.unique(T, axis=0, return_counts=True); eg = top_loop(h['P'], u[c == 1][h['P'][u[c == 1]][:, :, 1].max(1) < 1.31], -1)
    b = max(body, key=lambda d: len(d['T'])); T = np.sort(np.concatenate([b['T'][:, [0, 1]], b['T'][:, [1, 2]], b['T'][:, [2, 0]]]), 1); u, c = np.unique(T, axis=0, return_counts=True); bg = top_loop(b['P'], u[c == 1], 1)
    kt = KDTree(len(eg)); [kt.insert(h['P'][i], int(i)) for i in eg]; kt.balance(); far = hit = 0
    if len(bg) and np.median([kt.find(b['P'][i])[2] for i in bg]) > 1e-3 and len(eg) == len(bg):      # 头和身体不是同一版脖子：按绕脖子的角度把身体脖口往头上凑，往下 30 毫米渐变到零
        an = lambda P, c: np.arctan2(P[:, 0]-c[0], P[:, 2]-c[2]); ch, cb = h['P'][eg].mean(0), b['P'][bg].mean(0); A = an(h['P'][eg], ch); o = np.argsort(A); A = A[o]; H_ = h['P'][eg][o]
        per = lambda q, a_, v_: np.stack([np.interp(q, np.r_[a_[-1]-2*np.pi, a_, a_[0]+2*np.pi], np.r_[v_[-1, k], v_[:, k], v_[0, k]]) for k in range(3)], 1); qb = an(b['P'][bg], cb); ob = np.argsort(qb); D_ = per(qb[ob], A, H_)-b['P'][bg][ob]
        y1 = b['P'][bg][:, 1].min(); m = (np.hypot(b['P'][:, 0], b['P'][:, 2]-cb[2]) < .075) & (b['P'][:, 1] > y1-.03) & (b['P'][:, 1] < y1+.02) & ~b['cloth']; t = np.clip((b['P'][m][:, 1]-(y1-.03))/.03, 0, 1); b['P'][m] += per(an(b['P'][m], cb), qb[ob], D_)*(t*t*(3-2*t))[:, None]
        used = set()                                                              # 再逐点对上（两圈点数一样，按角度一一对应）
        for i, k in zip(bg[ob], [int(eg[o][np.argmin(np.abs(np.angle(np.exp(1j*(A-x)))))]) for x in qb[ob]]): b['P'][i] = h['P'][k]; used.add(k)
        print('脖子不是同一版：身体脖口凑到头上，最多挪 %.1f 毫米，对上 %d/%d' % (np.linalg.norm(D_, axis=1).max()*1000, len(used), len(eg)))
    for i in bg:
        _, k, r = kt.find(b['P'][i])
        if r > 1e-3: continue
        hit += 1; far = max(far, r); n = h['N'][k]*.5+b['No'][i]*.5; n /= np.linalg.norm(n)
        for q in np.nonzero(np.abs(h['P']-h['P'][k]).max(1) < 1e-6)[0]: h['N'][q] = n
        b['P'][i] = h['P'][k]; b['N'][i] = b['No'][i] = n; b['ow'][i] = h['ow'][k]; b['bk'][i] = h['bk'][k]; b['jw'][i] = dict(h['jw'][k]) if 'jw' in h else {'head': NECK['w0'], 'neck': 1-NECK['w0']}
        for q in b['keys'].values(): q[i] = 0
    global SEAM; SEAM = float(h['P'][eg][:, 1].min())+.008                       # 脖口最低处往上一点：着色器从这里往上，身体和头用同一套脖子影
    print('脖子接缝 头 %d 点 身体 %d 点，最大偏差 %.3f 毫米' % (len(eg), hit, far*1000))

# ---------------- 骨架 ----------------
def skeleton():
    J = json.load(open(BONES, encoding='utf8')); R_ = json.load(open(RIG, encoding='utf8')); B = [dict(name=n, parent=x['parent'], head=np.array(x['head'], float)) for n, x in R_.items() if not n.startswith(SKIP_BONES)]
    B += [dict(name='uasw'+s_, parent='clav'+s_, head=np.array(R_['uarm'+s_]['head'], float)) for s_ in 'LR']      # 袖子骨：上臂去掉大部分自转
    for c in J['chains'].values():
        for x in c['nodes']: B.append(dict(name=x['name'], parent=x['parent'], head=np.array(x['web']['head'], float)))
    for x in cloth_bones(): B.append(dict(name=x['name'], parent=x['parent'], head=np.array(x['web']['head'], float)))
    return B, {b['name']: i for i, b in enumerate(B)}

# ---------------- 合并并写 glb ----------------
def weights_head(P, neck, BI):
    J = np.zeros((len(P), 4), np.uint8); Wt = np.zeros((len(P), 4), np.float32); J[:, 0] = BI['head']; Wt[:, 0] = 1
    if neck:
        t = np.clip((P[:, 1]-NECK['z0'])/(NECK['z1']-NECK['z0']), 0, 1); t = t*t*(3-2*t); w = np.where((np.hypot(P[:, 0], P[:, 2]-.01) < NECK['r']) & (P[:, 1] < NECK['top']), NECK['w0']+(1-NECK['w0'])*t, 1)
        J[:, 1] = BI['neck']; Wt[:, 0] = w; Wt[:, 1] = 1-w
    return J, Wt
def weights_jw(jw, BI):
    J = np.zeros((len(jw), 4), np.uint8); Wt = np.zeros((len(jw), 4), np.float32)
    for a, r in enumerate(jw):
        r = sorted(r.items(), key=lambda x: -x[1])[:4]; s_ = sum(x[1] for x in r)
        for b_, (nm, x) in enumerate(r): J[a, b_] = BI[nm]; Wt[a, b_] = x/s_
    return J, Wt
class Glb:
    def __init__(s): s.bin = bytearray(); s.j = dict(asset=dict(version='2.0', generator='model3d/web/tools/export.py'), scene=0, scenes=[{}], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], skins=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987)], extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'])
    def view(s, b, target=None):
        while len(s.bin) % 4: s.bin.append(0)
        v = dict(buffer=0, byteOffset=len(s.bin), byteLength=len(b)); s.bin += b
        if target: v['target'] = target
        s.j['bufferViews'].append(v); return len(s.j['bufferViews'])-1
    def acc(s, a, typ, norm=False, target=34962, mm=False):
        a = np.ascontiguousarray(a); ct = {'f4': 5126, 'u1': 5121, 'i1': 5120, 'u2': 5123, 'i2': 5122, 'u4': 5125}[a.dtype.str[1:]]; w = 1 if a.ndim == 1 else a.shape[1]
        pad = -(a.itemsize*w) % 4 if target == 34962 else 0; raw = a.tobytes(); st = None
        if pad: q = np.zeros((len(a), a.itemsize*w+pad), np.uint8); q[:, :a.itemsize*w] = np.frombuffer(raw, np.uint8).reshape(len(a), -1); raw = q.tobytes(); st = a.itemsize*w+pad
        v = s.view(raw, target)
        if st: s.j['bufferViews'][v]['byteStride'] = st
        d = dict(bufferView=v, componentType=ct, count=len(a), type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        s.j['accessors'].append(d); return len(s.j['accessors'])-1
    def sparse(s, a):
        a = i16(a/QS); idx = np.nonzero(np.abs(a).max(1) > 0)[0]
        d = dict(componentType=5122, normalized=True, count=len(a), type='VEC3', min=a.min(0).tolist(), max=a.max(0).tolist()); big = len(a) > 65535
        if len(idx): d['sparse'] = dict(count=len(idx), indices=dict(bufferView=s.view(idx.astype('<u4' if big else '<u2').tobytes()), componentType=5125 if big else 5123), values=dict(bufferView=s.view(a[idx].tobytes())))
        s.j['accessors'].append(d); return len(s.j['accessors'])-1
    def save(s, p):
        s.j['buffers'] = [dict(byteLength=len(s.bin))]; j = json.dumps(s.j, ensure_ascii=False, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); s.bin += b'\0'*(-len(s.bin) % 4)
        b = struct.pack('<III', 0x46546C67, 2, 28+len(j)+len(s.bin))+struct.pack('<II', len(j), 0x4E4F534A)+j+struct.pack('<II', len(s.bin), 0x004E4942)+bytes(s.bin); open(p, 'wb').write(b); open(p+'.gz', 'wb').write(gzip.compress(b, 9, mtime=0))
i16 = lambda a: np.clip(np.round(np.asarray(a)*32767), -32767, 32767).astype('<i2'); i8 = lambda a: np.clip(np.round(np.asarray(a)*127), -127, 127).astype('i1'); u8 = lambda a, k=255: np.clip(np.round(np.asarray(a)*k), 0, 255).astype(np.uint8)
def open_glb(B, BI):
    g = Glb(); j = g.j                                                            # 节点 0..n-1 是骨骼
    for b in B:
        o = b['head']-(B[BI[b['parent']]]['head'] if b['parent'] else 0); j['nodes'].append(dict(name=b['name'], translation=[round(float(v), 6) for v in o]))
    for i, b in enumerate(B):
        if b['parent']: j['nodes'][BI[b['parent']]].setdefault('children', []).append(i)
    ibm = np.stack([np.array([QS, 0, 0, 0, 0, QS, 0, 0, 0, 0, QS, 0, *(QO-b['head']), 1]) for b in B]).astype('<f4')      # 含位置的解压，别的软件直接打开也对
    j['skins'].append(dict(joints=list(range(len(B))), skeleton=0, inverseBindMatrices=g.acc(ibm, 'MAT4', target=None))); return g
def build(lod):
    parts, iris = head_parts(lod); hair = hair_parts(lod); body, wear, cover = body_parts(lod); weld_neck(parts, body); B, BI = skeleton()
    if lod == todo[0]: side_files(body, wear)
    g = open_glb(B, BI); g.j['images'].append(dict(bufferView=g.view(iris), mimeType='image/png', name='iris')); g.j['textures'].append(dict(source=0, sampler=0))
    od = write(g, parts+hair+body, BI, OUT[lod], {}); os.makedirs(W+'/models/wear', exist_ok=True)
    ITEM = outfit()[1]; slot = lambda w: SLOT.get(w, 'extra'); lift = lambda w: float(ITEM.get(w, {}).get('lift_m', 0))
    for w, L in wear.items():
        g = open_glb(B, BI); g.j.pop('images'); g.j.pop('textures'); g.j.pop('samplers'); cv = {}
        for mat, seq in od.items():                                               # 身体每点被这件衣服罩住多深，次序和身体 glb 里的点一样；255 = 50 毫米以上
            a = [cover[w][k][v] for x, v in seq for k in [next((k for k, b in enumerate(body) if b is x), None)] if k is not None]
            if a and max(q.max() for q in a) > 0: cv[mat] = g.view(u8(np.concatenate(a)/.050).tobytes())
        write(g, L, BI, W+'/models/wear/'+w+('_low' if lod == 'low' else '')+'.glb', dict(wear=dict(name=w, slot=slot(w), lift=lift(w), cover=cv)))
    sets = [dict(id=i, label=n, items=x) for i, n, x in SETS if all(w in wear for w in x)]
    json.dump(dict(default=sets[0]['items'] if sets else list(wear), sets=sets, items={w: dict(slot=slot(w), lift=lift(w)) for w in wear}), open(W+'/models/wear.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
def write(g, things, BI, path, extra):
    j = g.j; roots = [0]; stat = {}; order = {}
    # 按材质归堆
    groups = {}
    for d in things:
        for m, mat in enumerate(d['mats']):
            t = d['T'][d['mi'] == m] if len(d['mats']) > 1 else d['T']
            if len(t): groups.setdefault(mat, []).append((d, t, (d['mi'] == m) if len(d['mats']) > 1 else None))
    for mat, L in groups.items():
        assert mat != 'form', 'form 不许写进网页'; order[mat] = []; cols = {k: [] for k in 'P N ow SB BK J W uv pn ha hb hc fc pt col'.split()}; I = []; base = 0; names = [k for k in KEYS_ORDER+sorted({k for d, _, _ in L for k in d['keys']}-set(KEYS_ORDER)) if any(k in d['keys'] and np.abs(d['keys'][k][np.unique(t)]).max() > 3e-5 for d, t, _ in L)]; keys = {k: [] for k in names}; ishair = mat in ('hair', 'band'); isbody = 'body' in L[0][0]
        for d, t, sel in L:
            if 'luv' in d:                                  # UV 接缝处拆点
                lt = d['LT'] if sel is None else d['LT'][sel]; key = np.stack([t.ravel(), *np.round(d['luv'][lt.ravel()]*8192).astype(int).T], 1)
                _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); v = t.ravel()[fi]; uv = d['luv'][lt.ravel()[fi]]; t2 = inv.reshape(-1, 3)
            else: v, inv = np.unique(t, return_inverse=True); t2 = inv.reshape(-1, 3); uv = np.zeros((len(v), 2), np.float32)
            n = len(v); order[mat].append((d, v)); cols['P'].append(d['P'][v]); cols['N'].append(d['No' if isbody else 'N'][v]); cols['ow'].append(d['ow'][v]); cols['pt'].append(np.round(d['bl'][v]*255).astype(int) if isbody else np.zeros(n, int)); cols['col'].append(d['col'][v] if 'col' in d else np.ones((n, 3))); cols['uv'].append(np.stack([uv[:, 0], 1-uv[:, 1]], 1) if mat == 'iris' else uv); cols['BK'].append(d['bk'][v]/4 if 'bk' in d else np.full(n, .25)); I.append(t2+base); base += n
            if ishair:
                A = d['A']; jj, ww = weights_jw([d['jw'][x] for x in v], BI)
                cols['J'].append(jj); cols['W'].append(ww); cols['SB'].append(d['sb8'][v]); cols['pn'].append(d['pn'][v])
                cols['ha'].append(np.stack([A['inner'][v], A['under'][v], A['v'][v], A['q'][v]], 1)); cols['hb'].append(np.stack([A['side'][v]*.5+.5, A['sw'][v], d['ao'][v], A['bang'][v]], 1)); cols['hc'].append(np.stack([A['open'][v], (A['rid'][v] % 128)/128], 1))
            elif isbody: jj, ww = weights_jw([d['jw'][x] for x in v], BI); cols['J'].append(jj); cols['W'].append(ww); cols['SB'].append(d['sb8'][v]); cols['pn'].append(d['pn'][v])
            else:
                jj, ww = weights_jw([d['jw'][x] for x in v], BI) if 'jw' in d else weights_head(d['P'][v], d.get('neck'), BI); cols['J'].append(jj); cols['W'].append(ww); cols['SB'].append(np.clip(.5+d['sb'][v]*.25, 0, 1)); cols['fc'].append(d['fc'][v])
            for k in names: keys[k].append(d['keys'][k][v] if k in d['keys'] else np.zeros((n, 3)))
        C = {k: np.concatenate(v) if v else None for k, v in cols.items()}; I = np.concatenate(I)
        w = np.round(C['W']*255).astype(int); w[:, 0] += 255-w.sum(1)
        at = dict(POSITION=g.acc(i16((C['P']-QO)/QS), 'VEC3', True, mm=True), NORMAL=g.acc(i8(C['N']) if mat == 'hair' or isbody else i16(C['N']), 'VEC3', True), JOINTS_0=g.acc(C['J'], 'VEC4'), WEIGHTS_0=g.acc(w.astype(np.uint8), 'VEC4', True))
        if ishair or mat == 'iris': at['TEXCOORD_0'] = g.acc(np.round(np.clip(C['uv'], 0, 1)*65535).astype('<u2'), 'VEC2', True)
        if ishair or isbody or mat in ('face', 'ear'): at['_MX'] = g.acc(np.stack([u8(C['SB']), u8(C['BK']), u8(C['ow'], 127), C['pt'].astype(np.uint8)], 1), 'VEC4')      # 明暗偏置、描边后推、描边粗细（127 = 1）、红晕
        if isbody and any('col' in d for d, _, _ in L): at['_CL'] = g.acc(u8(np.c_[C['col'], np.ones(len(C['col']))]), 'VEC4', True)      # 底色
        if isbody and mat not in ('bodyline', 'nailline', 'clothline', 'clothshade', 'shoeshade'): at['_PN'] = g.acc(i16(C['pn']), 'VEC3', True)
        if ishair: at.update(_PN=g.acc(i16(C['pn']), 'VEC3', True), _HA=g.acc(np.round(np.clip(C['ha'], 0, 1)*65535).astype('<u2'), 'VEC4', True), _HB=g.acc(np.round(np.clip(C['hb'], 0, 1)*65535).astype('<u2'), 'VEC4', True), _HC=g.acc(np.round(np.clip(C['hc'], 0, 1)*65535).astype('<u2'), 'VEC2', True))
        elif mat in ('face', 'ear', 'noseside'): at['_FC'] = g.acc(C['fc'].astype('<f4'), 'VEC3')
        pr = dict(attributes=at, indices=g.acc(I.ravel().astype('<u2' if base < 65535 else '<u4'), 'SCALAR', target=34963), material=len(j['materials']))
        me = dict(name=mat, primitives=[pr])
        if names: pr['targets'] = [dict(POSITION=g.sparse(np.concatenate(keys[k]).astype('<f4'))) for k in names]; me['weights'] = [0]*len(names); me['extras'] = dict(targetNames=names)
        if isbody and not extra: me.setdefault('extras', {})['body'] = True
        mm = dict(name=mat, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1))
        if mat == 'iris': mm['pbrMetallicRoughness']['baseColorTexture'] = dict(index=0)
        j['materials'].append(mm); j['meshes'].append(me); roots.append(len(j['nodes'])); j['nodes'].append(dict(name='m_'+mat, mesh=len(j['meshes'])-1, skin=0)); stat[mat] = (base, len(I))
    j['scenes'][0]['nodes'] = roots; j['scenes'][0]['extras'] = dict(q=[*QO.tolist(), QS], seam=SEAM, **extra); g.save(path); print('GLB', os.path.basename(path), '%.0f KB，压缩后 %.0f KB' % (os.path.getsize(path)/1024, os.path.getsize(path+'.gz')/1024), '三角面', sum(v[1] for v in stat.values()), stat); return order
# ---------------- 旁边几个 json ----------------
def fit_colliders(body, wear):
    R_ = json.load(open(RIG, encoding='utf8')); P = np.concatenate([d['P'][np.unique(d['T'])] for d in body+[x for L in wear.values() for x in L]]); P = P*np.where(P[:, :1] < 0, [[-1, 1, 1]], [[1, 1, 1]]); cs = []
    for c in COLLIDERS:
        pt = lambda e: np.array(R_[e[0]]['head'])*(1-e[1])+np.array(R_[e[0]]['tail'])*e[1]+np.array(e[2]); a, b = pt(c['a']), pt(c['b']); n = np.array(c['n'], float); n /= np.linalg.norm(n); ab = b-a; t = (P-a)@ab/(ab@ab); q = P-a-np.clip(t, 0, 1)[:, None]*ab; r = np.linalg.norm(q, axis=1)
        m = (t > -.1) & (t < 1.1) & (r < .13) & (r > .02) & ((q@n) > .86*r); rad = float(np.clip(np.percentile(r[m], 45) if m.sum() > 5 else c['r'][0], *c['r'])); print('碰撞体', c['name'], '半径 %.1f 毫米' % (rad*1000), int(m.sum()), '点')
        for sg, s_ in ((1, 'L'), (-1, 'R')) if c['sym'] else ((1, '')):
            f = lambda p: [round(float(p[0])*sg, 5), round(float(p[1]), 5), round(float(p[2]), 5)]; k = c['bone']; cs.append(dict(name=('左' if sg > 0 else '右')+c['name'], bone=k[:-1]+s_ if k[-1] in 'LR' else k, type='capsule', radius=round(rad, 4), web=dict(a=f(a), b=f(b))))
    return cs
def side_files(body, wear):
    R_ = json.load(open(RIG, encoding='utf8')); V = lambda b: np.array(R_[b]['tail'])-np.array(R_[b]['head']); ax = {}; un = lambda v: v/np.linalg.norm(v)
    for f in ('ix', 'md', 'rg', 'lt', 'th'):                                  # 手指弯曲轴：静止时本来就微弯，相邻两节叉乘就是轴
        for sd in 'LR':
            a = un(np.cross(V(f+'2'+sd), V(f+'3'+sd))) if f == 'th' else un(un(np.cross(V(f+'1'+sd), V(f+'2'+sd)))+un(np.cross(V(f+'2'+sd), V(f+'3'+sd))))
            for k in '123': ax[f+k+sd] = [round(float(x), 5) for x in a]
    hand = {}; rz = BD+'/tmp/rig.npz'; z = np.load(rz) if os.path.exists(rz) else {}
    if all(k in z for k in ('hand', 'axn', 'axv')) and np.allclose(web(np.array(z['head']))[[str(b) for b in z['bones']].index('md1L')], R_['md1L']['head'], atol=1e-3):      # 有中间文件而且和这副骨架是同一套才用；没有就按骨头算
        h = web(z['hand'])
        for b, a in zip(z['axn'], web(z['axv'])):
            a = un(a); b = str(b)
            if b in ax: ax[b] = [round(float(x), 5) for x in a]; ax[b[:-1]+'R'] = [round(float(a[0]), 5), round(float(-a[1]), 5), round(float(-a[2]), 5)]
        hand = dict(origin=h[0].tolist(), along=h[1].tolist(), thumb=h[2].tolist(), back=h[3].tolist())
    J = {os.path.basename(p)[5:-5]: json.load(open(p, encoding='utf8')) for p in sorted((glob.glob(BD+'/tmp/pose_*.json') or glob.glob(M+'/body/tmp/pose_*.json')))}      # 手型：四指 [张开, 三节弯曲]、拇指五个角
    hr = None; pp = BD+'/poses.py'                                                 # 新手静止时四指三节的弯曲（手势角度从伸直算起，要减掉它）
    if os.path.exists(pp): m = re.search(r'HREST=dict\((.*?)\)\s', open(pp, encoding='utf8').read()); hr = [json.loads(x) for x in re.findall(r'=(\[[\d.,\s]+\])', m.group(1))] if m else None
    si = BD+'/待机姿势.json'; sit = json.load(open(si, encoding='utf8')).get('坐', {}).get('bones', {}) if os.path.exists(si) else {}; sit = {b: q for b, q in sit.items() if b[:-1] in ('clav', 'uarm', 'farm', 'hand') or b[:-2] in ('ix', 'md', 'rg', 'lt', 'th')}      # 坐着时手放哪，直接用绑定那边调好的
    if os.path.exists(CLOTH):
        CJ = {k: v for k, v in json.load(open(CLOTH, encoding='utf8')).items() if k in ('chains', 'colliders', 'tune')}
        for n, c in CJ['chains'].items():
            if n.startswith('tie'): c.update(TIE)
        json.dump(CJ, open(W+'/models/cloth_bones.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(dict(sit=sit, bones={b: x for b, x in R_.items() if not b.startswith(SKIP_BONES)}, axes=ax, hand=hand, poses=J, **({'handRest': hr} if hr else {})), open(W+'/models/rig.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    c = BD+'/correctives.json'
    if os.path.exists(c): open(W+'/models/correctives.json', 'wb').write(open(c, 'rb').read())
    else: json.dump({k+s_: dict(bone=b+s_, a0=a, a1=e, max=1.1) for k, (b, a, e) in CORR.items() for s_ in 'LR'}, open(W+'/models/correctives.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    H_ = json.load(open(BONES, encoding='utf8')); cs = [c for c in H_['colliders'] if '肩' not in c['name']]
    cs += fit_colliders(body, wear)
    H_['colliders'] = cs; json.dump(H_, open(W+'/models/bones.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('修正形变', '用身体给的 correctives.json' if os.path.exists(BD+'/correctives.json') else '用定稿说明的公式', '碰撞体', len(cs))
print('身体', BODY, '骨架', RIG)
for l in todo: build(l)
