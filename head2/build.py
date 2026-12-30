# 在收脖的定稿头上加形变和口腔小件，基础点一个不动。blender -b --factory-startup --python build.py -- tmp/k.pkl 火莉莉_头.blend
import bpy, sys, os, pickle, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [H+'/tmp/k.pkl', H+'/火莉莉_头.blend']
bpy.ops.wm.open_mainfile(filepath=H+'/../body2/火莉莉_头_收脖.blend'); D = pickle.load(open(a[0], 'rb')); S = .29/428; B = bpy.data.objects
W = lambda P: np.stack([P[:, 0]*S, -P[:, 1]*S, 1.295+P[:, 2]*S], 1); dW = lambda P: np.stack([P[:, 0]*S, -P[:, 1]*S, P[:, 2]*S], 1)
def get(d): x = np.zeros(len(d)*3, np.float32); d.foreach_get('co', x); return x.reshape(-1, 3)
def put(o, k, X):
    if not o.data.shape_keys: o.shape_key_add(name='Basis', from_mix=False)
    kb = o.data.shape_keys.key_blocks.get(k) or o.shape_key_add(name=k, from_mix=False); kb.data.foreach_set('co', np.asarray(X, np.float32).ravel()); kb.value = 0; kb.slider_min = -1 if k.startswith('b_') else 0
base = {o.name: get(o.data.vertices) for o in B if o.type == 'MESH'}
hd, sh = B['头'], B['描边壳']; b0 = get(hd.data.vertices); s0 = get(sh.data.vertices); from mathutils.kdtree import KDTree
kt = KDTree(len(b0)); [kt.insert(p, i) for i, p in enumerate(b0)]; kt.balance(); m = [kt.find(p)[1:] for p in s0]; assert max(x[1] for x in m) < 1e-5; ix = [x[0] for x in m]
for k, P in D['keys'].items():
    d = dW(P-D['P']); d[np.abs(d).max(1) < 2e-6] = 0; put(hd, k, b0+d); put(sh, k, s0+d[ix])
names = D['names']; isp = np.array([all(q[:2] in ('p1', 'p2') and q[2:] in tuple('u0123456w') for q in x.replace('F:', '').replace('|', '/').split('/')) for x in names]); c = 0
for f in hd.data.polygons:                                                     # 嘴缘往里第一圈改成口腔色，斜看张开的嘴不露一条肤色
    if f.material_index == 0 and all(isp[v] for v in f.vertices): f.material_index = 1; c += 1
print('形变：改成口腔色的面', c)
for n, K in D['NK'].items():
    for k, V in K.items(): put(B[n], k, W(V))
hx = lambda s: tuple((lambda v: v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4)(int(s[i:i+2], 16)/255) for i in (0, 2, 4))+(1,)
for n, (V, F, mt, K) in D['O'].items():
    me = bpy.data.meshes.new(n); me.from_pydata(W(V).tolist(), [], [[int(v) for v in f][::-1] for f in F]); me.update(); o = B.new(n, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    mat = bpy.data.materials.get(mt)
    if not mat: mat = bpy.data.materials.new(mt); mat.use_nodes = True; t = mat.node_tree; t.nodes.clear(); em = t.nodes.new('ShaderNodeEmission'); ou = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(em.outputs[0], ou.inputs[0]); c = dict(lipline='5E3A34', teeth='FFFBF8', tongue='D8807A')[mt]; em.inputs[0].default_value = hx(c); mat.diffuse_color = hx(c)
    me.materials.append(mat); put(o, 'Basis', W(V))
    for k, X in K.items(): put(o, k, W(X))
for n, x in base.items(): assert np.array_equal(x, get(B[n].data.vertices)), n      # 基础点没动
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[1]), compress=True); print('形变', len(hd.data.shape_keys.key_blocks)-1, '新物体', list(D['O']))
