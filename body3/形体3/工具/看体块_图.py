import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); a=sys.argv[sys.argv.index('--')+1:]
import 看形 as K,bpy,numpy as np
ob=K.load('-',False); me0=ob.data; d=np.load(a[0]); bpy.data.objects.remove(ob) if 'nohead' in a else None
if 'nohead' not in a:
    import bmesh; b=bmesh.new(); b.from_mesh(me0); bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index>=4],context='FACES'); b.to_mesh(me0); b.free()
for s in(1,-1):
    me=bpy.data.meshes.new('b'); me.from_pydata((d['P']*[s,1,1]).tolist(),[],(d['T'][:,::-s]).tolist()); me.polygons.foreach_set('use_smooth',np.ones(len(d['T']),bool)); me.normals_split_custom_set_from_vertices((d['N']*[s,1,1]).tolist()); o=bpy.data.objects.new('b',me); bpy.context.scene.collection.objects.link(o); me.materials.append(K.mat('b',(.5,.5,.5)))
K.greys(); sun,dv=K.stage(); z0,z1=[float(v) for v in a[2].split(',')]; h=z1-z0; fs=[]
for i,v in enumerate(a[3:]):
    if v=='nohead': continue
    y,p=([float(t) for t in v.split('/')]+[0])[:2]; f=a[1][:-4]+f'_{i}.png'; K.shoot(sun,dv,y,p,(0,-.01,(z0+z1)/2),.62,h,int(640*max(.62,h)/.62),f); fs.append(f)
K.sheet(fs,a[1],3)
