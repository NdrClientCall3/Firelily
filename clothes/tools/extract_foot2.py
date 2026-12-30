# 新脚（脚2，已在身体位置、外撇 7 度）＋身体的小腿 → foot3/foot.npz（脚自己的坐标：脚尖朝 -Y），同时写 foot_place.json
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import json
FT=os.environ.get('FOOT','G:/Firelily_game/model3d/body3/脚2/脚.blend'); AK=np.array((.0615,.0005,0)); RZ=float(os.environ.get('FOOTRZ','7')); O0=np.array((.05,0,0))
bpy.ops.wm.open_mainfile(filepath=FT); o=bpy.data.objects['脚']; [setattr(m,'levels',2) for m in o.modifiers if m.type=='SUBSURF']; [setattr(m,'show_viewport',False) for m in o.modifiers if m.type=='ARMATURE']
me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V=np.array([o.matrix_world@x.co for x in me.vertices]); F=[list(p.vertices) for p in me.polygons]; F=np.array([(f+[-1])[:4] if len(f)==3 else f for f in F if len(f)<=4]); L=bpy.data.objects['脚_细线']; lm=L.data; LV=np.array([L.matrix_world@x.co for x in lm.vertices])
d=np.load(BD+'body.npz'); v,f=d['v'],d['f']; k=(v[f][:,:,0].min(1)>0)&(v[f][:,:,2].max(1)>.1035)&(v[f][:,:,2].max(1)<.30)&np.isin(d['part'][f],(7,8)).all(1); u=np.unique(f[k]); mp=np.full(len(v),-1); mp[u]=np.arange(len(u)); lf=mp[f[k]]+len(V); W=np.r_[V,v[u]]
c,s=np.cos(np.radians(RZ)),np.sin(np.radians(RZ)); Y=W-AK; Y=np.c_[Y[:,0]*c+Y[:,1]*s,-Y[:,0]*s+Y[:,1]*c,Y[:,2]]+O0; np.savez(R+'foot3/foot.npz',v=Y,f=np.r_[F,lf],nfoot=len(V),V=V,F=F)
pl=dict(说明='脚自己的坐标到身体的搬移，左脚；右脚自动镜像（extract_foot2.py 自动写）',dx=float(AK[0]-O0[0]),dy=float(AK[1]),dz=0.,rz=RZ); json.dump(pl,open(R+'foot_place.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
q=Y[:len(V)]; print('脚 长 %.1f 宽 %.1f'%(np.ptp(q[:,1])*1e3,np.ptp(q[:,0])*1e3),q.min(0).round(4),q.max(0).round(4)); a,b=V[V[:,2]>.100],v[u][v[u][:,2]<.110]; print('踝口 新脚',a.min(0).round(4),a.max(0).round(4),'身体',b.min(0).round(4),b.max(0).round(4))
