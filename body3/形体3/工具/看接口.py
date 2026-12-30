# blender -b --factory-startup --python 看接口.py -- 文件.blend 输出.png   接口近景：腕（正侧背、线框）、踝（同）、两只手脚
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/形体3/工具')
import bpy,numpy as np,看形 as K
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); ob=bpy.data.objects['头身']
for m in ob.modifiers:
    if m.type=='SUBSURF': m.levels=m.render_levels=2
for p in ob.data.polygons: p.use_smooth=True
for o in list(bpy.data.objects):
    if '描边' in o.name or '低面' in o.name or '遮片' in o.name: o.hide_render=True
q=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',q); K.faceattr(ob,q.reshape(-1,3)); K.greys(); sun,dv=K.stage(); W=K.mat('wire',(.03,.03,.03),True)
o2=ob.copy(); o2.data=ob.data.copy(); bpy.context.scene.collection.objects.link(o2); o2.modifiers[-1].levels=o2.modifiers[-1].render_levels=1; w=o2.modifiers.new('w','WIREFRAME'); w.thickness=.0005; w.offset=.6; o2.data.materials.clear(); o2.data.materials.append(W); fs=[]
for i,(y,p,c,w,h,wi) in enumerate([(0,0,(.30,-.04,.75),.22,.30,0),(90,0,(.30,-.04,.75),.22,.30,0),(180,0,(.30,-.04,.75),.22,.30,0),(90,0,(.30,-.04,.75),.22,.30,1),(0,0,(.075,-.05,.13),.22,.30,0),(90,0,(.075,-.05,.13),.30,.30,0),(180,0,(.075,-.05,.13),.22,.30,0),(90,0,(.075,-.05,.13),.30,.30,1)]):
    o2.hide_render=not wi; f=a[1][:-4]+f'_{i}.png'; K.shoot(sun,dv,y,p,c,w,h,900,f); fs.append(f)
K.sheet(fs,a[1],4)
