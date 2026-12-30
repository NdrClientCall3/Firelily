# 新身体（人台版，没有 part 分区）→ BD/body.npz：按材质、高度、手臂方向自己分区；顺带量上臂轴线写 BD/arm.json，头烘成 ctx
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import json,os
B=os.environ.get('BODY','G:/Firelily_game/model3d/body2/火莉莉_身体_未绑定.blend'); bpy.ops.wm.open_mainfile(filepath=B); o=bpy.data.objects[os.environ.get('BODYOBJ','身体')]
for m in o.modifiers:
    if m.type=='ARMATURE': m.show_viewport=False
    if m.type=='SUBSURF': m.levels=2
m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v=np.array([x.co[:] for x in m.vertices]); f=np.array([p.vertices[:] for p in m.polygons if len(p.vertices)==4]); mi=np.array([p.material_index for p in m.polygons if len(p.vertices)==4]); nm=[x.name for x in o.data.materials]
form=np.zeros(len(v),bool); form[f[mi==nm.index('form')].ravel()]=True; q=v[form]; print('form 范围',q.min(0).round(3),q.max(0).round(3)); sk=np.zeros(len(v),bool); sk[f[mi!=nm.index('form')].ravel()]=True
# 上臂中线：斜切面在上臂中段取中心，拟合一条直线
ax,az=np.abs(v[:,0]),v[:,2]; d=np.array((np.sin(np.radians(32)),0,-np.cos(np.radians(32)))); arm=v[(v[:,0]>.12)&(v[:,2]>.95)&(v[:,2]<1.15)]; s_=arm@d; C=[]
for t in np.arange(np.percentile(s_,35),np.percentile(s_,88),.008):
    p=arm[np.abs(s_-t)<.006]
    if len(p)>8 and np.ptp(p[:,0])<.056: C.append((p.min(0)+p.max(0))/2)
C=np.array(C); u,_,w=np.linalg.svd(C-C.mean(0)); e=w[0]*np.sign(-w[0][2]); c=C.mean(0); hd=c+e*((1.200-c[2])/e[2]); tl=c+e*((.985-c[2])/e[2]); print('上臂 肩 %s 肘 %s 离竖直 %.1f 度'%(hd.round(4),tl.round(4),np.degrees(np.arctan2(e[0],-e[2]))))
json.dump(dict(uarmL=dict(head=[hd[0],hd[2],-hd[1]]),farmL=dict(head=[tl[0],tl[2],-tl[1]])),open(BD+'arm.json','w'))
part=np.full(len(v),2); l=(np.c_[ax,v[:,1],az]-hd)@e; isarm=(ax>.10)&(az>.69)&((ax>.135)|(sk&(l>.02))); part[isarm]=3; part[isarm&(az<.985)]=4; hand=(ax>.29)&(az<.875)&(az>.60); part[hand]=5
leg=~form&~isarm&~hand&(az<.75); part[leg]=6; part[leg&(az<.455)]=7; part[leg&(az<.105)]=8; part[~form&~isarm&(az>1.2)]=9
for k in np.unique(part): q=v[part==k]; print('分区',k,len(q),q.min(0).round(3),q.max(0).round(3))
np.savez(BD+'body.npz',v=v,f=f,part=part)
