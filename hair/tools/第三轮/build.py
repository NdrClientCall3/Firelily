# blender -b 头.blend --python build.py -- strands.pkl 输出.blend [步数]
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,pickle,numpy as np,colorsys; from mathutils import Vector; from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]; D=pickle.load(open(a[0],'rb')); out=a[1]
co=bpy.data.collections.new('头发'); bpy.context.scene.collection.children.link(co)
def mat(n,c):
    m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); return m
MH=mat('hair',(.80,.55,.18)); MB=mat('band',(.95,.95,.93))
h=next(o for o in bpy.data.objects if o.name=='头'); dg=bpy.context.evaluated_depsgraph_get(); bv=BVHTree.FromObject(h,dg)
def add(s,m):
    V=np.asarray(s['V'],float)
    if s.get('cap'):
        W=[]
        for p in V:
            q,n,_,_=bv.find_nearest(Vector(p)); 
            W.append(q+(Vector(p)-q).normalized()*.0035)
        V=np.array(W)
    if s.get('proj'):                                 # 投到已建好的头发表面上，抬高一点点
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); W=[]
        for p in V:
            z=max([o.ray_cast(Vector((p[0],p[1],1.8)),Vector((0,0,-1)))[1].z for o in co.objects if o.ray_cast(Vector((p[0],p[1],1.8)),Vector((0,0,-1)))[0]],default=1.6); W.append((p[0],p[1],z+.0009))
        V=np.array(W)
    me=bpy.data.meshes.new(s['name']); me.from_pydata(V.tolist(),[],[list(map(int,f)) for f in s['F']]); me.update()
    for p in me.polygons: p.use_smooth=True
    ob=bpy.data.objects.new(s['name'],me); co.objects.link(ob); me.materials.append(m)
    u=me.uv_layers.new(name='UVMap'); li=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',li); u.data.foreach_set('uv',s['uv'][li].ravel())
    n=len(V)
    for k,v in (('inner',np.full(n,float(s['inner']))),('under',s['under']),('shade',s.get('shd',np.ones(n))),('hl',s.get('hl',np.zeros(n))),('side',np.full(n,float(s.get('sd',0)))),('sw',np.full(n,float(s.get('sw',1.))))): x=me.attributes.new(k,'FLOAT','POINT'); x.data.foreach_set('value',np.asarray(v,np.float32))
    x=me.attributes.new('srow','FLOAT','POINT'); x.data.foreach_set('value',np.asarray(s['s'],np.float32))
    g=ob.vertex_groups.new(name='ow'); 
    for i,w in enumerate(s['ow']): g.add([i],float(w),'REPLACE')
    for b,W in s.get('wt',{}).items():
        g=ob.vertex_groups.new(name=b)
        for i,w in enumerate(W):
            if w>1e-4: g.add([i],float(w),'REPLACE')
    ob['step']=s['step']; ob['chain']=next((k[:-2] for k in s.get('wt',{}) if k!='head'),'head'); ob['W']=float(s.get('W',.03)); ob.color=(*[v**2.2 for v in s.get('col',(.6,.6,.6))],1); return ob
for i,s in enumerate(D):
    if 'col' not in s: s['col']=colorsys.hsv_to_rgb((i*.381966)%1,.75 if i%2 else .95,.9 if i%3 else .65)
    if s['inner']>.5 and s['name'][:2]=='内_' and '耳' not in s['name']: s['col']=(.2,.2,.2) if i%2 else (.1,.2,.7)
    add(s,MB if s['name'].startswith('头带') else MH)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out),compress=True)
