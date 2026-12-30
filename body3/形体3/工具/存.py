# 起点.blend + 点.npz → 火莉莉_身体_未绑定.blend（头身换形、骨架集合、关节空物体、描边壳和脚细线跟着动）
import sys; sys.path[:0]=['G:/Firelily_game/model3d/body3/形体3/工具','G:/Firelily_game/model3d/body3/形体3']
import bpy,numpy as np,看形 as K,骨架 as S; from 脖子位移 import 位移
a=sys.argv[sys.argv.index('--')+1:]; d=np.load(a[0]); bpy.ops.wm.open_mainfile(filepath=K.HERE+'起点.blend'); ob=bpy.data.objects['头身']; K.setP(ob,d['P']); ob.data.polygons.foreach_set('material_index',d['mi'].astype(np.int32)); ob.data.update()
def get(o): q=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',q); return q.reshape(-1,3)
for n in('描边壳','低面_备份'): o=bpy.data.objects[n]; p=get(o); K.setP(o,p+位移(p))
if '踝' in d:
    for n,s in(('脚_细线_L',1),('脚_细线_R',-1)): o=bpy.data.objects[n]; p=get(o)*[s,1,1]; r=p+d['脚移']-d['踝']; K.setP(o,(d['踝']+r@d['脚转'].T)*[s,1,1])
J=dict(zip(d['关节名'],d['关节'])); c,O=S.make(J); jc=bpy.data.collections.new('关节'); bpy.context.scene.collection.children.link(jc)
for k,v in J.items():
    for s,m in((('_L',1),('_R',-1)) if v[0]>1e-6 else (('',1),)): e=bpy.data.objects.new('关节_'+k+s,None); e.empty_display_size=.012; e.empty_display_type='SPHERE'; e.location=v*[m,1,1]; jc.objects.link(e)
for o in O: o.hide_render=True
c.hide_viewport=False
np.savez(K.HERE+'tmp/骨点.npz',**{o.name:np.array([(o.location+v.co)[:] for v in o.data.vertices]) for o in O})
bpy.ops.wm.save_as_mainfile(filepath=K.HERE+'火莉莉_身体_未绑定.blend',compress=True)
