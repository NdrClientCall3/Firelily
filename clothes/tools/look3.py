import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body3/火莉莉_身体_未绑定.blend'); o=bpy.data.objects['头身']
for m in o.modifiers:
    if m.type=='SUBSURF': m.levels=2
me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v=np.array([x.co[:] for x in me.vertices]); f=np.array([p.vertices[:] for p in me.polygons if len(p.vertices)==4]); mi=np.array([p.material_index for p in me.polygons if len(p.vertices)==4]); nm=[x.name for x in o.data.materials]
np.savez(R+'b3/raw.npz',v=v,f=f,mi=mi,nm=np.array(nm))
L=np.array([x.co[:] for x in bpy.data.objects['脚_细线_L'].data.vertices]); print('线',L.shape)
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body3/脚/脚.blend'); q=np.array([x.co[:] for x in bpy.data.objects['脚_细线'].data.vertices]); d=L-q; print('脚搬移',d.mean(0).round(5),d.std(0).round(6))
clear()
for k,(c,n) in enumerate(((.5,'form'),(.62,'skin'),(.4,'nail'),(.55,'face'))): 
    if n in nm: mesh(n,v,f[mi==nm.index(n)],col=(c,c*.95,c*.92,1))
setup(); 
for i,az in enumerate((0,35,90,180)): cam(az,0,(0,-.03,.79),1.7,520,1100,out=R+f'tmp/b3_{i}.png')
