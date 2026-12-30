# 碰撞用的干净实心身体：素体外表面体素化（填掉领口、袖口里的空腔），抹平领口罗纹
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import bmesh
clear(); b=body(())
# 短袖的袖子收到贴近手臂（换水手服时短袖会隐藏，不该撑大新袖子）
d0=np.load(BD+'body.npz'); v=d0['v'].copy(); pt=d0['part']; F0=d0['f']; fn=np.cross(v[F0[:,2]]-v[F0[:,0]],v[F0[:,3]]-v[F0[:,1]]); N=np.zeros_like(v)
for k in range(4): np.add.at(N,F0[:,k],fn)
N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
OLD=(pt==1).any()                       # 旧素体才有短袖
if OLD:
  for sx in(1,-1):
      j=np.array((.12*sx,-.010,1.202)); ax=np.array((.379*sx,0,-.925)); q=v-j; l=q@ax; pr=q-l[:,None]*ax; r=np.linalg.norm(pr,axis=1)
      m=(pt==1)&(l>.0)&(l<.2)&(r<.08)&(((N*pr).sum(1)>.2*r)|(v[:,0]*sx>.1215))&(v[:,0]*sx>.1); w=np.clip(l/.05,0,1); t=np.minimum(r,.0425); v[m]=(v-pr*((r-t)/np.maximum(r,1e-9)*w)[:,None])[m]
b.data.vertices.foreach_set('co',v.ravel()); b.data.update()
bm=bmesh.new(); bm.from_mesh(b.data)
# 领口封口
be=[e for e in bm.edges if e.is_boundary]; print('边界',len(be)); bmesh.ops.holes_fill(bm,edges=be,sides=0)
if OLD:
  # 袖筒里填实：绕上臂一截锥体
  for sx in(1,-1):
      d=Vector((.379*sx,0,-.925)); c=Vector((.12*sx,-.011,1.202))+d*.085
      m=Matrix.Translation(c)@Vector((0,0,1)).rotation_difference(d).to_matrix().to_4x4()@Matrix.Diagonal((1.0,1.0,1,1))
      bmesh.ops.create_cone(bm,cap_ends=True,segments=32,radius1=.036,radius2=.040,depth=.12,matrix=m)
# 脖子往上接一段
nk=v[(v[:,2]>v[:,2].max()-.012)&(np.abs(v[:,0])<.07)]; rx,ry=np.ptp(nk[:,0])/2,np.ptp(nk[:,1])/2; cy=(nk[:,1].min()+nk[:,1].max())/2
if OLD: rx,ry,cy=.045,.045,-.012
import json; aj=json.load(open(BD+'arm.json')) if os.path.exists(BD+'arm.json') else {}
if aj.get('dz') and 'neck' in aj: rx,y0_,y1_=aj['neck']; ry,cy=(y1_-y0_)/2,(y0_+y1_)/2
print('脖子 半宽 %.3f 半深 %.3f'%(rx,ry)); bmesh.ops.create_cone(bm,cap_ends=True,segments=32,radius1=1,radius2=.97,depth=.09,matrix=Matrix.Translation((0,cy,1.275 if OLD else v[:,2].max()+.012))@Matrix.Diagonal((rx,ry,1,1)))
bm.to_mesh(b.data); bm.free()
r=b.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.007
s=b.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=4
dg=bpy.context.evaluated_depsgraph_get(); m=b.evaluated_get(dg).to_mesh(); P=np.array([x.co[:] for x in m.vertices]); F=np.array([p.vertices[:] for p in m.polygons])
def cut(z0,ax=.27):
    k=(P[:,2]>z0)&(np.abs(P[:,0])<ax); f=F[k[F].all(1)]; u=np.unique(f); mp=np.full(len(P),-1); mp[u]=np.arange(len(u)); return P[u],mp[f]
p,f=cut(.86); np.savez(BD+'col_top.npz',P=p,F=f); print('上身',f.shape)
p,f=cut(.40,.6); np.savez(BD+'col_all.npz',P=p,F=f)
o=mesh('c',p,f); b.hide_render=True; setup(); cam(30,10,(0,0,1.1),.5,620,620,out=R+'tmp/col0.png'); cam(180,-30,(0,0,1.1),.5,620,620,out=R+'tmp/col1.png')

import json; DZ=json.load(open(BD+'arm.json')).get('dz',0.) if os.path.exists(BD+'arm.json') else 0.
d=np.load(BD+'body.npz'); V_=d['v']; TW=max(np.abs(V_[(np.abs(V_[:,2]-z)<.008)&np.isin(d['part'],(1,2))&(np.abs(V_[:,0])<.15),0]).max() for z in(1.0,1.02,1.04)); print('躯干半宽',TW); k=np.isin(d['part'],(1,2,6))&(np.abs(d['v'][:,0])<.19); q=d['v'][k]; hq=q[(np.abs(q[:,2]-.80)<.02)]; c=np.array((0,-.038 if OLD else (hq[:,1].min()+hq[:,1].max())/2)); zz=np.arange(.56,1.24+DZ,.01); th=np.linspace(-np.pi,np.pi,361); tb=[]
for z in zz:
    s_=q[np.abs(q[:,2]-z)<.012]; 
    if z>.95: s_=s_[(np.abs(s_[:,0])<np.interp(z,[.95,1.05,1.12+DZ,1.2+DZ],[.30,TW,TW+.005,TW+.03]))]
    u=np.stack([np.sin(th),-np.cos(th)],1); h=((s_[:,:2]-c)@u.T).max(0)          # 支撑函数
    X=(h[None]/np.maximum(np.cos(th[None]-th[:,None]),1e-3)); X=np.where(np.cos(th[None]-th[:,None])>.05,X,9); tb.append(X.min(1))   # 凸包在该方向的半径
np.savez(BD+'hull.npz',z=zz,th=th,r=np.array(tb),c=c); print('胯 0.8 侧 %.3f 前 %.3f 后 %.3f'%tuple(np.array(tb)[24][[270,180,0]]))
