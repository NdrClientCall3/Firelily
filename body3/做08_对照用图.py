import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
from ops import *
show(M.load('steps/04T.json'),[('背',(0,0,1130),760)],'tmp/k_1506',W=640,H=381,ref=False,lw=.5)
show(M.load('steps/06.json'),[('侧',(62,10,360),560)],'tmp/k_1449',W=640,H=381,ref=False,lw=.45,head=False)
show(M.load('steps/06.json'),[('背',(0,0,1110),760)],'tmp/k_1612',W=640,H=381,ref=False,lw=.5)
for n in ('01','02','03','04T','04','05','06'):
    m=M.load(f'steps/{n}.json'); P,F=m.data(); bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('素体'); me.from_pydata((P/1000).tolist(),[],F); o=bpy.data.objects.new('素体',me); bpy.context.scene.collection.objects.link(o); x=o.modifiers.new('镜像','MIRROR'); x.use_clip=True; o.modifiers.new('细分','SUBSURF').levels=1; bpy.ops.wm.save_as_mainfile(filepath=R3+f'steps/{n}.blend',compress=True)
