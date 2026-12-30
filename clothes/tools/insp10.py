import bpy,numpy as np,sys
sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); import shade
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/clothes/shoes2/鞋袜.blend'); print('踝',bpy.data.objects['鞋_L']['踝中心'][:],bpy.data.objects['鞋_L']['鞋底离脚底'])
dg=bpy.context.evaluated_depsgraph_get(); m=bpy.data.objects['袜_L'].evaluated_get(dg).to_mesh(); P=np.array([v.co[:] for v in m.vertices]); N=np.array([v.normal[:] for v in m.vertices]); F=np.array([p.vertices[:] for p in m.polygons]); E=shade.edges(F); d=((shade.smooth(P,E,60)-shade.smooth(P,E,4))*N).sum(1)*1e3
c=np.array(bpy.data.objects['鞋_L']['踝中心']); fr=np.radians(7); q=P-c; an=np.degrees(np.arctan2(q[:,0],-q[:,1]))-7      # 0 前，90 外侧
zs=np.arange(.045,.118,.004); aa=np.arange(-180,180,20); print('z\\角 '+' '.join('%5d'%a for a in aa))
for z in zs[::-1]: print('%.3f '%z+' '.join('%5.2f'%(d[k].max() if (k:=(np.abs(P[:,2]-z)<.0025)&(np.abs((an-a+180)%360-180)<10)).any() else 9) for a in aa))
