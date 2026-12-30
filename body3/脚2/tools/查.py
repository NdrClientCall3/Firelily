import bpy,json,numpy as np,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.open_mainfile(filepath=R+'/脚.blend'); o=bpy.data.objects['脚']; me=o.data
P=np.array([v.co for v in me.vertices]); Q=np.array(json.load(open(R+'/tools/踝口.json')))
print('踝口 16 点和身体最大差 mm',round(max(np.linalg.norm(P-q,axis=1).min() for q in Q)*1000,4))
for a in('_BL','_SB'): v=np.zeros(len(P)); me.attributes[a].data.foreach_get('value',v); print(a,me.attributes[a].domain,v.min().round(3),v.max().round(3))
print([m.name for m in me.materials],[ (x.name,[m.name for m in x.data.materials],len(x.data.polygons)) for x in bpy.data.objects if x.name=='脚_细线'],[(c.name,len(c.objects)) for c in bpy.data.collections],'面',[sum(p.material_index==i for p in me.polygons) for i in(0,1)])
E=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); X=np.array([v.co for v in E.vertices]); d=np.array([np.sin(np.radians(7)),-np.cos(np.radians(7))]); u=X[:,:2]@d; print('脚长 mm',round(np.ptp(u)*1000,1),'前掌宽 mm',round(np.ptp((X[:,:2]@np.array([-d[1],d[0]]))[u>u.max()-.09])*1000,1),'最低',X[:,2].min().round(5))
