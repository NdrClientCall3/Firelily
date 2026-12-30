# 从重塑后的身体（形体3，只读）取：腕口 16 点、手的摆放变换、去掉旧手的身体、代用短袖短裤。存 tmp/body.npz
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'G:/Firelily_game/model3d/body3/形体3/工具')
import bpy,bmesh,numpy as np,json
MD='G:/Firelily_game/model3d/body3/'; WR=np.array([571.5,-4.05,1183.])
def pts(f): bpy.ops.wm.open_mainfile(filepath=f); return np.array([v.co[:] for v in bpy.data.objects['头身'].data.vertices])*1000
# 旧手的点号：旧身体里按位置认出来，新身体点序相同
d=json.load(open(MD+'steps/手.json'))['手']; H=np.array(d['P']); e={}
for f in d['F']:
    for x,y in zip(f,f[1:]+f[:1]): k=(min(x,y),max(x,y)); e[k]=e.get(k,0)+1
r=sorted({i for k,c in e.items() if c==1 for i in k}); H=H+WR-H[r].mean(0)
q=json.load(open(MD+'手2/旧手点号.json')) if __import__('os').path.exists(MD+'手2/旧手点号.json') else None
if q is None: idx=np.load(MD+'手2/tmp/新腕.npz')['idx'].tolist(); json.dump(idx,open(MD+'手2/旧手点号.json','w'))
else: idx=q
B=pts(MD+'形体3/火莉莉_身体_未绑定.blend'); Q=B[idx]; R=Q[r]; c=R.mean(0); far=H[:,0]>600; X,Y=H[far],Q[far]; a,b=X.mean(0),Y.mean(0); U,s,Vt=np.linalg.svd((X-a).T@(Y-b)); Ro=Vt.T@np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))])@U.T
T=np.eye(4); T[:3,:3]=Ro; T[:3,3]=c-Ro@WR; ring=(R-c)@Ro; print('腕口 宽厚',np.ptp(ring[:,1]).round(2),np.ptp(ring[:,2]).round(2),'前后起伏',np.ptp(ring[:,0]).round(2),'腕心',c.round(2))
o=bpy.data.objects['头身']; me=o.data; nm=[m.name for m in me.materials]
old=set(idx); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(v.index in old for v in f.verts)],context='FACES'); bm.to_mesh(me); bm.free()
for m in o.modifiers:
    if m.type=='SUBSURF': m.levels=2
import 代衣
P,N,F,mi=代衣.grid(o); S,E,W=np.array([.10,.01,1.166]),np.array([.189,.01,.952]),c/1000; A=P*[1,1,1]; A[:,0]=np.abs(A[:,0])
def sd(p,a,b): t=((p-a)@(b-a))/((b-a)@(b-a)); return t,np.linalg.norm(p-(a+np.clip(t,0,1)[:,None]*(b-a)),axis=1)
t1,d1=sd(A,S,E); t2,d2=sd(A,E,W); arm=np.where(d2<d1,1+np.clip(t2,0,1),np.clip(t1,0,1)); arm[~((np.minimum(d1,d2)<.062)&(A[:,0]>.118)&(A[:,2]<1.19))]=-1
_,_,_,cl=代衣.make(o,arm); dg=bpy.context.evaluated_depsgraph_get(); X={}
def tri(G): return np.array([[g[0],g[i],g[i+1]] for g in G for i in range(1,len(g)-1)])
for n,q,g,u in cl: X['衣P' if '短袖' in n else '裤P'],X['衣F' if '短袖' in n else '裤F']=q*1000,tri(g)
for x in bpy.data.objects:                                       # 脸上的零件（出比例图用）
    if x.type=='MESH' and x.name!='头身' and not x.hide_render and not any(w in x.name for w in('描边','备份','脚','骨_','代衣','手')):
        e=x.evaluated_get(dg).data; e.calc_loop_triangles(); X['x_'+x.name]=np.array([(x.matrix_world@v.co)[:] for v in e.vertices])*1000; X['f_'+x.name]=np.array([t.vertices[:] for t in e.loop_triangles])
print([k for k in X if k.startswith('x_')][:40]); np.savez(MD+'手2/tmp/body.npz',P=P*1000,F=F,m=mi,mn=np.array(nm),T=T,ring=ring,**X)
json.dump({'说明':'手.blend 里是 T 姿坐标；乘这个 4x4（毫米）就落到 形体3 身体的左腕口上','矩阵_毫米':T.tolist(),'T姿腕心_毫米':WR.tolist()},open(MD+'手2/接腕.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
