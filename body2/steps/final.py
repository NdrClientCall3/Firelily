# 成品：body2/火莉莉_身体_未绑定.blend：身体半边 + 镜像 + 细分一档；并检查和头副本的接缝
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from body import *
b=Whole('36'); o=b.ob; o.name='身体'; o.data.name='身体'; m=o.modifiers.new('细分','SUBSURF'); m.levels=m.render_levels=1; m.boundary_smooth='ALL'; o.modifiers['镜像'].merge_threshold=1e-5
o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); o.data.update()
for q in list(bpy.data.objects):
    if q is not o: bpy.data.objects.remove(q)
o.hide_render=False; o.hide_viewport=False; o.hide_set(False); bpy.context.scene.render.film_transparent=False; bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=MD+'body2/火莉莉_身体_未绑定.blend',compress=True)
with bpy.data.libraries.load(MD+'body2/火莉莉_头_收脖.blend') as (a,t): t.objects=['头']
hd=t.objects[0]; bpy.context.scene.collection.objects.link(hd); dg=bpy.context.evaluated_depsgraph_get(); R=[]
for q in(o,hd):
    me=q.evaluated_get(dg).to_mesh(); X=np.array([v.co[:] for v in me.vertices]); Nn=np.array([v.normal[:] for v in me.vertices]); E={}
    for p in me.polygons:
        for e in p.edge_keys: E[e]=E.get(e,0)+1
    bd=sorted({v for e,c in E.items() if c==1 for v in e if abs(X[v,2]-1.266)<.002}); R.append((X[bd],Nn[bd])); print('CHK',q.name,'面',len(me.polygons),'非四边',sum(len(p.vertices)!=4 for p in me.polygons),'断口点',len(bd),'其他开口边',sum(c==1 and abs(X[e[0],2]-1.266)>.002 for e,c in E.items()),'三面共边',sum(c>2 for c in E.values()),'材质',[mm.name for mm in q.data.materials] if q is o else '')
(A,NA),(B,NB)=R; d=np.linalg.norm(A[:,None]-B[None],axis=2); i=d.argmin(1); ang=np.degrees(np.arccos(np.clip((NA*NB[i]).sum(1),-1,1))); print('INFO 接缝：身体断口点到头断口点最大距离 %.5f mm，法线夹角 平均 %.2f 最大 %.2f 度，断口宽 %.1f 厚 %.1f'%(d.min(1).max()*1e3,ang.mean(),ang.max(),np.ptp(A[:,0])*1e3,np.ptp(A[:,1])*1e3))
