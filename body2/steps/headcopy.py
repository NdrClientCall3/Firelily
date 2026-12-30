# 第 36 步用的头副本：只收脖子段。原文件 head/火莉莉_头.blend 只读，另存 body2/火莉莉_头_收脖.blend
import bpy,numpy as np,json,hashlib
SRC='G:/Firelily_game/model3d/head/火莉莉_头.blend'; DST='G:/Firelily_game/model3d/body2/火莉莉_头_收脖.blend'; T='G:/Firelily_game/model3d/body2/tmp_a/'
Z0,Z1=1.2662,1.2925; AX=np.array([0,-.0109]); K=.0375/.0411                                    # 断口（z=Z0）收到 K，往上平滑过渡，到 Z1（下颌底下，颏尖最低点 1.2939 以下）为 0
bpy.ops.wm.open_mainfile(filepath=SRC); rep={}
for n in('头','描边壳','低面_备份'):
    me=bpy.data.objects[n].data; P=np.array([v.co[:] for v in me.vertices]); t=np.clip((Z1-P[:,2])/(Z1-Z0),0,1); w=t*t*(3-2*t); D=np.zeros_like(P); D[:,:2]=(P[:,:2]-AX)*(K-1)*w[:,None]; D[np.abs(P[:,0])<1e-7,0]=0; mv=np.where(np.abs(D).max(1)>1e-9)[0]
    kb=[me.vertices]+([k.data for k in me.shape_keys.key_blocks] if me.shape_keys else [])
    for d in kb:
        for i in mv: d[i].co=[float(q) for q in np.array(d[i].co[:])+D[i]]
    rep[n]={'改动点数':len(mv),'总点数':len(P),'改动点最高 z':round(float(P[mv,2].max()),5),'最大移动毫米':round(float(np.linalg.norm(D,axis=1).max()*1e3),2),'点序号':mv.tolist()}; me.update(); print('INFO',n,{k:v for k,v in rep[n].items() if k!='点序号'})
bpy.ops.wm.save_as_mainfile(filepath=DST,compress=True)
o=bpy.data.objects['头']; o.modifiers['细分'].levels=1; me=o.data; X=np.array([v.co[:] for v in me.vertices]); E={}
for p in me.polygons:
    for e in p.edge_keys: E[e]=E.get(e,0)+1
nb={}
for a,b in E: nb.setdefault(a,set()).add(b); nb.setdefault(b,set()).add(a)
bd=[v for v in {v for e,c in E.items() if c==1 for v in e} if X[v,2]<1.268]; bd.sort(key=lambda v:np.arctan2(X[v,0],-(X[v,1]+.0109))); up=[[q for q in nb[v] if q not in bd][0] for v in bd]
m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); Q=np.array([v.co[:] for v in m.vertices]); QN=np.array([v.normal[:] for v in m.vertices]); q4=[list(p.vertices) for p in m.polygons if len(p.vertices)==4]; np.savez(T+'head_n.npz',V=Q,F=np.array(q4)); np.savez(T+'headring.npz',B=X[bd],U=X[up],idx=np.array(bd),Q=Q[Q[:,2]<1.268],QN=QN[Q[:,2]<1.268])
json.dump({'原文件':SRC,'副本':DST,'原文件 md5':hashlib.md5(open(SRC,'rb').read()).hexdigest(),'公式':'z<%.4f 的点，xy 朝轴 (0,%.4f) 收，断口系数 %.5f，smoothstep 过渡，z 不动；五个形变同样平移'%(Z1,AX[1],K),'物体':rep},open('G:/Firelily_game/model3d/body2/火莉莉_头_收脖_改动.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
