# 加圈.blend + 点.npz → 火莉莉_身体_未绑定.blend。骨架、关节两个集合重做；描边壳只补 形体4 新加的那段脖子位移（形体3 的那段起点里已经有了）
import sys; sys.path[:0]=['G:/Firelily_game/model3d/body3/形体4/工具']
import bpy,numpy as np,看形 as K,骨架 as S
a=sys.argv[sys.argv.index('--')+1:]; d=np.load(a[0]); bpy.ops.wm.open_mainfile(filepath=K.HERE+'工具/加圈.blend'); ob=bpy.data.objects['头身']; K.setP(ob,d['P']); ob.data.update()
sys.path.insert(0,K.HERE); from 脖子位移 import _新; o=bpy.data.objects['描边壳']; q=np.array([v.co[:] for v in o.data.vertices]); K.setP(o,q+_新(q)); print('描边壳动了',(np.linalg.norm(_新(q),axis=1)>2e-5).sum(),'点')
for n in('骨架','关节'):
    c=bpy.data.collections.get(n)
    if c: [bpy.data.objects.remove(o,do_unlink=True) for o in list(c.objects)]; bpy.data.collections.remove(c)
for m in list(bpy.data.materials):
    if m.name.startswith('bone') and m.users==0: bpy.data.materials.remove(m)
J=dict(zip(d['关节名'],d['关节'])); c,O=S.make(J); jc=bpy.data.collections.new('关节'); bpy.context.scene.collection.children.link(jc)
for k,v in J.items():
    for s,m in((('_L',1),('_R',-1)) if v[0]>1e-6 else (('',1),)): e=bpy.data.objects.new('关节_'+k+s,None); e.empty_display_size=.012; e.empty_display_type='SPHERE'; e.location=v*[m,1,1]; jc.objects.link(e)
for o in O: o.hide_render=True
np.savez(K.HERE+'tmp/骨点.npz',**{o.name:np.array([(o.location+v.co)[:] for v in o.data.vertices]) for o in O})
bpy.ops.wm.save_as_mainfile(filepath=K.HERE+'火莉莉_身体_未绑定.blend',compress=True)
