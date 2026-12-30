# body3（头身一个网格）→ BD/body.npz（分区）、BD/arm.json（上臂轴线）、foot_place.json（脚的搬移）、头和头发 ctx
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import json,os
B=os.environ.get('BODY','G:/Firelily_game/model3d/body3/火莉莉_身体_未绑定.blend'); bpy.ops.wm.open_mainfile(filepath=B); o=bpy.data.objects[os.environ.get('BODYOBJ','头身')]
for m in o.modifiers:
    if m.type=='ARMATURE': m.show_viewport=False
    if m.type=='SUBSURF': m.levels=2
me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v=np.array([x.co[:] for x in me.vertices]); F=[p.vertices[:] for p in me.polygons]; f=np.array([q for q in F if len(q)==4])
mi=np.array([p.material_index for p in me.polygons if len(p.vertices)==4]); nm_=[m.name for m in o.data.materials]; bodyf=np.isin(mi,[i for i,n in enumerate(nm_) if n in('form','skin','nail')])
J={k.name:np.array(k.matrix_world.translation) for k in bpy.data.objects if k.name.startswith('关节_')}; dz=float(J['关节_肩_L'][2]-1.166) if '关节_肩_L' in J else 0.; dz=0. if abs(dz)<.004 else dz; print('关节',{k[3:]:p.round(3).tolist() for k,p in J.items() if not k.endswith('_R')}); print('上臂：肩比形体3 高 %.1f mm'%(dz*1e3))
# 脚：脚2/脚.blend（鞋就是照它做的）搬到这具身体上的转动和平移，鞋袜跟着走
FL=[k for k in bpy.data.objects.keys() if k.startswith('脚_细线_L')]
if FL:
    L=np.array([x.co[:] for x in bpy.data.objects[FL[0]].data.vertices])
    with bpy.data.libraries.load('G:/Firelily_game/model3d/body3/脚2/脚.blend') as (a_,b_): b_.objects=['脚_细线']
    q=np.array([x.co[:] for x in b_.objects[0].data.vertices])
    if len(q)==len(L):
        a0,b0=q[:,:2].mean(0),L[:,:2].mean(0); H_=(q[:,:2]-a0).T@(L[:,:2]-b0); rz=float(np.arctan2(H_[0,1]-H_[1,0],H_[0,0]+H_[1,1])); Rz=np.array(((np.cos(rz),-np.sin(rz)),(np.sin(rz),np.cos(rz)))); t_=b0-Rz@a0; zz_=float((L-q)[:,2].mean()); er=np.linalg.norm(q[:,:2]@Rz.T+t_-L[:,:2],axis=1).max(); print('脚搬移 %s 转 %.2f 度 误差 %.2g'%(np.r_[t_,zz_].round(5),np.degrees(rz),er)); json.dump(dict(rz=rz,t=[float(t_[0]),float(t_[1]),zz_]),open(BD+'foot.json','w'))
# 头：下巴、脖子上段以上
NC=1.272 if dz==0 else 1.275                          # 身体网格在脖子上切到哪；以上归头
best=min(((np.abs(q[:,0]).max(),q[:,1].min(),q[:,1].max()) for z in np.arange(1.25,1.31,.004) if len(q:=v[(np.abs(v[:,2]-z)<.003)&(np.abs(v[:,0])<.12)&(v[:,1]>-.055)])>8),key=lambda t:t[0]); print('脖子 最细处 半宽 %.3f 前后 %.3f..%.3f'%best)
hd=((v[f][:,:,2].min(1)>NC-.010)|~bodyf); u=np.unique(f[hd]); mp=np.full(len(v),-1); mp[u]=np.arange(len(u)); np.savez(R+'tmp/ctx_h2.npz',P=v[u],F=mp[f[hd]])
fc={}; nmz=[]
for ob in bpy.data.objects:
    if ob.type=='MESH' and not ob.hide_render and ob.name not in('头身','描边壳') and not ob.name.startswith(('脚','手','低面','远眼','骨','关节')):
        mm=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); PP=np.array([x.co[:] for x in mm.vertices]); G=[list(p.vertices) for p in mm.polygons]; T3=[[g_[0],g_[i],g_[i+1]] for g_ in G for i in range(1,len(g_)-1)]; nmz.append(ob.name); fc[ob.name+'_P']=PP; fc[ob.name+'_F']=np.array(T3); fc[ob.name+'_c']=ob.data.materials[0].name.split('.')[0]
np.savez(R+'tmp/ctx_face.npz',names=np.array(nmz),**fc)
q=[dict(np.load(R+'tmp/'+k+'.npz')) for k in('ctx_h1','ctx_h2','ctx_h3')]; n=0; FF=[]
for d in q: g=d['F'].copy(); g[g>=0]+=n; FF.append(g); n+=len(d['P'])
np.savez(R+'tmp/ctx_hair.npz',P=np.concatenate([d['P'] for d in q]),F=np.concatenate(FF))
# 上臂中线
bd=(v[f][:,:,2].max(1)<NC)&bodyf; f=f[bd]; u=np.unique(f); mp=np.full(len(v),-1); mp[u]=np.arange(len(u)); v=v[u]; f=mp[f]; ax,az=np.abs(v[:,0]),v[:,2]; C=[]
d=np.array((np.sin(np.radians(30)),0,-np.cos(np.radians(30)))); arm=v[(v[:,0]>.112)&(az>.98+dz)&(az<1.13+dz)]; s_=arm@d
for t in np.arange(np.percentile(s_,30),np.percentile(s_,85),.008):
    p=arm[np.abs(s_-t)<.006]
    if len(p)>8: C.append((p.min(0)+p.max(0))/2)
C=np.array(C); _,_,w=np.linalg.svd(C-C.mean(0)); e=w[0]*np.sign(-w[0][2]); c=C.mean(0); top=1.200+dz; h_=c+e*((top-c[2])/e[2]); tl=c+e*((.985+dz-c[2])/e[2]); print('上臂 肩 %s 肘 %s 离竖直 %.1f 度'%(h_.round(4),tl.round(4),np.degrees(np.arctan2(e[0],-e[2]))))
json.dump(dict(dz=dz,neck=[float(x) for x in best],uarmL=dict(head=[h_[0],h_[2],-h_[1]]),farmL=dict(head=[tl[0],tl[2],-tl[1]])),open(BD+'arm.json','w'))
TW=max(ax[(np.abs(az-z)<.006)&(ax<.118)].max() for z in(1.02,1.05,1.08)); l=(np.c_[ax,v[:,1],az]-h_)@e; r=np.linalg.norm(np.c_[ax,v[:,1],az]-h_-l[:,None]*e,axis=1); print('躯干半宽 %.4f'%TW)
part=np.full(len(v),2); arm=(az>.60)&(((az<1.125+dz)&(ax>TW+.0035))|((az>=1.125+dz)&(l>.030)&(r<.050)))&(ax>.09)&~((az<.93)&(ax<.140)); part[arm]=3; part[arm&(az<.99+dz*.6)]=4; part[arm&(az<.84)&(ax>.24)]=5
leg=~arm&(az<.66); part[leg]=6; part[leg&(az<.455)]=7; part[leg&(az<.105)]=8; part[~arm&(az>min(1.235+dz,1.255))&(ax<.06)]=9
for k in np.unique(part): q=v[part==k]; print('分区',k,len(q),q.min(0).round(3),q.max(0).round(3))
np.savez(BD+'body.npz',v=v,f=f,part=part)
