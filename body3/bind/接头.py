# 把头接到绑好的身体上。头换了只跑这一条：
#   FL_HEAD=新头.blend D:/apps/blender/blender.exe -b --factory-startup --python G:/Firelily_game/model3d/body3/bind/接头.py
# 读 FL_DST（默认 body3/火莉莉_身体_已绑定.blend），删掉里面旧的头，把 FL_HEAD 里的物体全部接进来：脖口点逐一对到身体脖口、骨骼权重、接缝法线取平均
import bpy,os,sys,importlib.util,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); B=os.path.dirname(H); OD=os.environ.get('FL_OUT',H); DST=os.environ.get('FL_DST',B+'/火莉莉_身体_已绑定.blend'); HEAD=os.environ.get('FL_HEAD',os.path.dirname(B)+'/head2/火莉莉_头.blend')
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1)); co=lambda D:(lambda x:(D.foreach_get('co',x),x.reshape(-1,3).astype(float))[1])(np.zeros(len(D)*3,np.float32))
bpy.ops.wm.open_mainfile(filepath=DST); A=bpy.data.objects['骨架']; bodies=[bpy.data.objects[n] for n in('身体','身体_正式')]
for o in [o for o in bpy.data.objects if o.get('头件')]: bpy.data.objects.remove(o)
bpy.data.orphans_purge(do_recursive=True)
with bpy.data.libraries.load(HEAD) as (s,t): t.objects=list(s.objects)
L=[o for o in t.objects if o and o.type=='MESH']; [bpy.context.scene.collection.objects.link(o) for o in L]
def blocks(o): return [k.data for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else [o.data.vertices]
def setall(o,fn):                                    # 基形和每个形变同样挪
    P=co(blocks(o)[0]); D=fn(P)-P
    for d in blocks(o): d.foreach_set('co',(co(d)+D).astype(np.float32).ravel())
    if o.data.shape_keys: o.data.vertices.foreach_set('co',(co(blocks(o)[0])).astype(np.float32).ravel())
    o.data.update(); return np.abs(D).max()
from neckshift import pick
hd=next(o for o in L if o.name.split('.')[0]=='头')
def ring(o,z):                                       # 半边网格的脖口点
    c={}
    for p in o.data.polygons:
        for e in p.edge_keys: c[e]=c.get(e,0)+1
    P=co(blocks(o)[0]); return np.array(sorted({v for e,k in c.items() if k==1 for v in e if abs(P[v,2]-z)<.004 and np.hypot(P[v,0],P[v,1])<.075}))
bp=co(bodies[0].data.vertices); zt=np.load(OD+'/tmp/w.npz')['seamz']; bs=np.load(OD+'/tmp/w.npz')['seam']; S=bp[bs]; r=ring(hd,co(blocks(hd)[0])[:,2].min()); P=co(blocks(hd)[0])[r]
nm_,fn_,er_=pick(P,S); print('头的脖子段：',nm_,'脖口差 mm %.3f'%(er_*1e3))
if nm_!='不用挪':
    for o in L: setall(o,fn_)
    P=co(blocks(hd)[0])[r]
d=np.linalg.norm(P[:,None]-S[None],axis=2); j=d.argmin(1); print('接头 脖口 头半边 %d 点，身体整圈 %d 点，最大差 %.4f mm'%(len(r),len(S),d.min(1).max()*1e3)); assert d.min(1).max()<.002,'头的脖口和身体对不上'
fix=S[j]-P
for K in blocks(hd): q=co(K); q[r]+=fix; K.foreach_set('co',q.astype(np.float32).ravel())
hd.data.vertices.foreach_set('co',co(blocks(hd)[0]).astype(np.float32).ravel()); hd.data.update()
from neckshift import headweight      # 接缝 head .18 / neck .82，往上平滑到 head 1
for o in L:
    P=co(blocks(o)[0]); w=np.ones(len(P))
    if o.name.split('.')[0] in('头','描边壳','低面_备份'): w=headweight(P,S)
    for n,x in(('head',w),('neck',1-w)):
        if not (x>1e-4).any(): continue
        g=o.vertex_groups.get(n) or o.vertex_groups.new(name=n); u=np.round(x,4)
        for v in np.unique(u[u>1e-4]): g.add(np.nonzero(u==v)[0].tolist(),float(v),'REPLACE')
    m=o.modifiers.new('骨架','ARMATURE'); m.object=A; o.modifiers.move(len(o.modifiers)-1,next((i for i,q in enumerate(o.modifiers) if q.type=='DISPLACE'),len(o.modifiers)-1)); o.parent=A; o['头件']=1
# 接缝法线：两边细分后的法线取平均。身体_正式 写进自定义法线和 _ON、_PN；头写成点属性 _SN（头的外观不动，网页导出时两边本来就再平均一次）
bpy.context.view_layer.update(); mods=[(m,m.show_viewport) for m in hd.modifiers]; [setattr(m,'show_viewport',m.type in('MIRROR','SUBSURF')) for m in hd.modifiers]; sub=next(m for m in hd.modifiers if m.type=='SUBSURF'); lv=sub.levels; sub.levels=1; bpy.context.view_layer.update()
ev=hd.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; EP=co(ev.vertices); EN=np.array([v.vector[:] for v in ev.vertex_normals]); sub.levels=lv; [setattr(m,'show_viewport',s) for m,s in mods]
hi=bodies[1].data; HP=co(hi.vertices); HN=np.array([v.vector[:] for v in hi.vertex_normals]); sh=np.load(OD+'/tmp/w.npz')['seamh']; dd=np.linalg.norm(HP[sh][:,None]-EP[None],axis=2); k=dd.argmin(1); a=HN[sh]; b=EN[k]; av=a+b; av/=np.linalg.norm(av,axis=1,keepdims=True); print('细分后接缝 %d 点，最大差 %.4f mm，法线夹角 最大 %.1f 度'%(len(sh),dd.min(1).max()*1e3,np.degrees(np.arccos(np.clip((a*b).sum(1),-1,1))).max()))
NN=HN.copy(); NN[sh]=av; hi.normals_split_custom_set_from_vertices(NN.tolist())
for at in('_ON','_PN'):
    x=np.zeros(len(HP)*3,np.float32); hi.attributes[at].data.foreach_get('vector',x); x=x.reshape(-1,3); x[sh]=av*(np.linalg.norm(x[sh],axis=1,keepdims=True) if at=='_ON' else 1); hi.attributes[at].data.foreach_set('vector',x.ravel())
q=hd.data.attributes.get('_SN') or hd.data.attributes.new('_SN','FLOAT_VECTOR','POINT'); x=np.zeros((len(hd.data.vertices),3),np.float32); hp=co(blocks(hd)[0])[r]; x[r]=av[np.linalg.norm(hp[:,None]-HP[sh][None],axis=2).argmin(1)]; q.data.foreach_set('vector',x.ravel())
bpy.context.scene['头']=HEAD; bpy.ops.wm.save_as_mainfile(filepath=DST,compress=True); print('接好',DST,'头件',len(L),'头的形变',len(hd.data.shape_keys.key_blocks)-1 if hd.data.shape_keys else 0)
