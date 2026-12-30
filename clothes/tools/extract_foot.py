# 新脚 → foot3/foot.npz（脚自己的坐标）。脚只到踝口 z=.10，往上按踝口形状顺着接一段小腿示意，给袜口用；新身体来了换成真的
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import bmesh
bpy.ops.wm.open_mainfile(filepath=os.environ.get('FOOT','G:/Firelily_game/model3d/body3/脚/脚.blend')); o=bpy.data.objects['脚']
for m in o.modifiers:
    if m.type=='SUBSURF': m.levels=2; m.show_viewport=True
me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm=bmesh.new(); bm.from_mesh(me); P0=np.array([v.co[:] for v in bm.verts]); F0=[[v.index for v in f.verts] for f in bm.faces]
be=[e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts)>.09]; nb={}
for e in be: a,b=e.verts[0].index,e.verts[1].index; nb.setdefault(a,[]).append(b); nb.setdefault(b,[]).append(a)
s=next(iter(nb)); L=[s]; p=None
while True:
    q=[x for x in nb[L[-1]] if x!=p][0]; p=L[-1]
    if q==s: break
    L.append(q)
C=P0[L]; c=C.mean(0); n=len(L); V=[P0]; F=list(F0); prev=np.array(L); b=len(P0)
for k,z in enumerate(np.arange(.106,.2201,.006)):
    t=z-.100; g=1+1.15*t+5.5*t*t; R_=c+(C-c)*(g,g*1.03,0)+np.array((0,.10*t,0)); R_[:,2]=z; V.append(R_); I=np.arange(b,b+n); b+=n; F+=[[prev[i],prev[(i+1)%n],I[(i+1)%n],I[i]] for i in range(n)]; prev=I
P=np.concatenate(V); bm.free(); nt=max(map(len,F)); FF=np.array([f+[-1]*(4-len(f)) for f in F if len(f)<=4]); N=len(P0); os.makedirs(R+'foot3',exist_ok=True); np.savez(R+'foot3/foot.npz',v=P,f=FF,nfoot=N)
for y in np.arange(-.15,.05,.02): q=P0[np.abs(P0[:,1]-y)<.004]; print('y%.2f 顶 %.3f 宽 %.3f..%.3f'%(y,q[:,2].max(),q[:,0].min(),q[:,0].max()))
for z in(.03,.04,.05,.06,.07): q=P0[np.abs(P0[:,2]-z)<.003]; print('z%.2f 后跟 y %.3f'%(z,q[:,1].max()))
