# 动作检查：-- 衣服.blend 输出前缀 sailor|tee 名:帧:方位:仰角 ...   姿势和骨链取 tmp/sim.json（真的 hair.js 跑出来的）
# 人台布面（form）涂成紫红：露出来就是穿了。toon=1 出上色
import sys,json; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *
a=args(); src,pre,SET=a[:3]; V=[x.split(':') for x in a[3:] if ':' in x and '=' not in x]; opt=dict(x.split('=') for x in a[3:] if '=' in x); M3='G:/Firelily_game/model3d/'; TN='toon' in opt
bpy.ops.wm.open_mainfile(filepath=src); ar=bpy.data.objects['骨架']
WR=dict(sailor=('sailor_top','skirt_set','footwear'),tee=('basetop','baseshorts','footwear'))[SET]
for o in list(bpy.data.objects):
    if o.type=='MESH' and o['wear'] not in WR: bpy.data.objects.remove(o)
CL=[o for o in bpy.data.objects if o.type=='MESH']
with bpy.data.libraries.load(M3+'body3/火莉莉_身体_已绑定.blend') as (f,t): t.objects=['身体_正式']+[n for n in f.objects if n=='头']
for o in t.objects:
    bpy.context.scene.collection.objects.link(o); o.hide_render=False; o.hide_viewport=False; o.parent=ar
    for m in o.modifiers:
        if m.type=='ARMATURE': m.object=ar
for o in list(bpy.data.objects):
    if o.type=='ARMATURE' and o is not ar: bpy.data.objects.remove(o)
bo=t.objects[0]; bo.name='身体_正式'; me=bo.data; mats=[m.name for m in me.materials]; mi=np.array([p.material_index for p in me.polygons]); BVW=np.array([v.co[:] for v in me.vertices])
COR=json.load(open(M3+'body3/bind/correctives.json',encoding='utf8'))['keys']; SIM=json.load(open(R+'tmp/sim.json')); RIG=json.load(open(M3+'body3/bind/rig.json',encoding='utf8'))
wq=lambda q:Matrix(((1,0,0),(0,1,0),(0,0,1))) if q is None else __import__('mathutils').Quaternion((q[3],q[0],-q[2],q[1])).to_matrix()      # 网页四元数 → Blender 轴
def rotvec(R3,b):
    """和网页 correct() 一样：上臂、大腿先去掉自转"""
    q=R3.to_quaternion(); 
    if b[:4] in('uarm','thig'):
        x=Vector(ar.data.bones[b].tail_local)-Vector(ar.data.bones[b].head_local); x.normalize(); Q=__import__('mathutils').Quaternion; d=Vector((q.x,q.y,q.z)).dot(x); t=Q((q.w,*(x*d))); t.normalize() if t.magnitude>1e-8 else None; q=q@t.conjugated()
    if q.w<0: q=-q
    v=Vector((q.x,q.y,q.z)); l=v.length; return Vector() if l<1e-9 else v/l*math.degrees(2*math.atan2(l,q.w))
def pose(F):
    val={}
    for b in ar.pose.bones: b.matrix_basis=Matrix()
    for n,q in F['q'].items():
        b=ar.pose.bones.get(n)
        if not b: continue
        R3=wq(q); r=b.bone.matrix_local.to_3x3(); b.rotation_mode='QUATERNION'
        if n=='root': continue
        b.rotation_quaternion=(r.inverted()@R3@r).to_quaternion()
    h=ar.pose.bones['hips']; mv=F['move']; h.location=h.bone.matrix_local.to_3x3().inverted()@Vector((mv[0],-mv[2],mv[1]))
    for k,c in COR.items():
        q=F['q'].get(c['bone']); x=np.array(c['curve']); w=c['axis']; ax=Vector((w[0],-w[2],w[1])).normalized(); val[k]=float(np.interp(rotvec(wq(q),c['bone']).dot(ax),x[:,0],x[:,1])) if q else 0.
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks[1:]: k.value=val.get(k.name,0)
    bpy.context.view_layer.update()
import toon
def col(o,c): o.data.materials.clear(); o.color=c
foot=BVW[:,2]<.105
if TN:
    KD=dict(shirt='white',collar='white',skirt='white',shorts='shoe',basetop='white',baseshorts='white',sock='shoe',shoe='shoe',bow='bow',buckle='metal')
    for o in CL:
        for i,m in enumerate(o.data.materials): o.data.materials[i]=toon.line_mat(False) if m.name.startswith('mline') else toon.mat(KD[m.name.split('.')[0]],pn=True,sb=True,calc=True,stripe=False)
        m_=o.data; 
        pn=np.empty(len(m_.vertices)*3); m_.attributes['_PN'].data.foreach_get('vector',pn)
    # 代理法线要跟着蒙皮转：烘成姿势后的，见下面 bake
BM=[]
def bake(only=None):
    """把当前姿势烘成静态网格（代理法线用骨头的旋转一起转）"""
    for o in BM: bpy.data.objects.remove(o)
    BM.clear(); dg=bpy.context.evaluated_depsgraph_get(); O={}
    for o in CL+[bo]:
        for m in o.modifiers:
            if m.type=='SUBSURF': m.show_viewport=False
        e=o.evaluated_get(dg).to_mesh(); P=np.array([v.co[:] for v in e.vertices]); O[o.name]=(P,np.array([p.vertices[:] for p in o.data.polygons]))
    return O
if not TN:
    for o in CL: col(o,(.36,.40,.50,1) if '蝴蝶' in o.name else (.62,.62,.63,1))
    me.materials.clear(); 
    for c in((.75,.10,.45),(.50,.48,.47)): me.materials.append(clay(c,'b'))
    me.polygons.foreach_set('material_index',[0 if mats[i]=='form' and not(abs(c_[0])>.125 or c_[2]<.70) else 1 for i,c_ in zip(mi,BVW[[p.vertices[0] for p in me.polygons]])])
g=bo.vertex_groups.new(name='脚藏'); g.add(np.where(foot)[0].tolist(),1,'REPLACE'); m=bo.modifiers.new('藏','MASK'); m.vertex_group='脚藏'; m.invert_vertex_group=True
for o in CL:
    for m in o.modifiers:
        if m.type=='SUBSURF': m.levels=1; m.show_viewport=True
for o in bpy.data.objects:
    if o.name=='头': col(o,(.5,.48,.47,1))
    if o.name.startswith('头') is False and o.type=='EMPTY': o.hide_render=True
ar.hide_render=True; setup()
from mathutils.bvhtree import BVHTree
def pierce():
    """穿出来的身体点：布外面还能看到身体（只算被这件衣服罩着的那片）"""
    O=bake(); BP,BF=O['身体_正式']; out={}
    for o in CL:
        if o.name[:2] in('短袜','皮鞋','蝴蝶','水手'): continue
        P,F=O[o.name]; 
        if o.name=='裙子套装': n_=int(opt.get('nskirt',0)) 
        T=BVHTree.FromPolygons(P.tolist(),F.tolist()); r0=REST[o.name]; bad=0; dp=0
        for i in r0:
            c,nn,_,d=T.find_nearest(Vector(BP[i]),.05)
            if c is not None and (Vector(BP[i])-c).dot(nn)>.0005: bad+=1; dp=max(dp,d)
        out[o.name]=(bad,len(r0),round(dp*1e3,1))
    return out
pose(dict(q={},move=[0,0,0])); O=bake(); REST={}
for o in CL:
    if o.name[:2] in('短袜','皮鞋','蝴蝶','水手'): continue
    P,F=O[o.name]; T=BVHTree.FromPolygons(P.tolist(),F.tolist()); L_=[]
    for i,p in enumerate(O['身体_正式'][0]):
        c,nn,_,d=T.find_nearest(Vector(p),.05)
        if c is not None and (Vector(p)-c).dot(nn)<-.001: L_.append(i)
    REST[o.name]=L_
last=None
for k,(n,fr,az,el) in enumerate(V):
    S=SIM[n]; F=S[int(fr)] if int(fr)<len(S) else S[-1]
    if (n,fr)!=last:
        pose(F); last=(n,fr); print('姿势',n,fr,{k_:v for k_,v in pierce().items()},flush=True)
    c=ar.pose.bones['spine'].head; h=float(opt.get('h',1.05)); cam(float(az),max(float(el),4),(c.x,c.y,c.z-float(opt.get('dz',.12))),h,640,700,out=R+f'tmp/{pre}_{k}.png')
