# 在 Blender 里组装 脚.blend：脚（skin+nail，细分两档）、脚_细线、集合“骨架”
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import bpy,pickle,numpy as np,gu,cc
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=os.path.dirname(H); K=.001
d=pickle.load(open(R+'/steps/成.pkl','rb')); P,F,N=d['P'],d['F'],d['nails']
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,c): m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*c,1); return m
V=[P]; Fs=[F]; mi=[0]*len(F); k=len(P)
for v,f,_ in N: V.append(v); Fs.append(f+k); k+=len(v); mi+=[1]*len(f)
X=np.concatenate(V); G=np.concatenate(Fs)
# ---- 红晕和明暗（局部坐标毫米）
def nor(P,F):
    q=P[F]; n=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); o=np.zeros_like(P); [np.add.at(o,F[:,i],n) for i in range(4)]; return o/np.linalg.norm(o,axis=1,keepdims=True)
n=nor(X,G); n=n if (n[:,2]*(X[:,2]-30)).sum()>0 else -n
bl=np.zeros(len(X)); sb=np.full(len(X),.5); tag=np.r_[d['tag'],np.full(len(X)-len(P),99)]
def g(c,r): return np.exp(-(((X-np.array(c))/np.array(r))**2).sum(1)*1.4)
def red(c,r,a,m=1.): 
    global bl; bl=1-(1-bl)*(1-g(c,r)*a*m)
def dark(c,r,a,m=1.):
    global sb; sb=np.minimum(sb,.5-g(c,r)*a*m)
down=np.clip(.35-n[:,2]*1.2,0,1); upw=np.clip(n[:,2]*1.2+.3,0,1)
red((150,-19,0),(24,17,16),.72,down); red((138,27,0),(24,16,14),.62,down); red((150,6,0),(16,18,10),.35,down); red((20,1,0),(26,24,16),.66,down); red((1,1,24),(14,20,20),.38)
red((51,-26,69),(12,10,13),.34); red((40,26,57),(12,10,13),.36); red((152,-31,16),(14,10,12),.28); red((139,38,14),(13,10,12),.28)
for i,t in enumerate(d['toe'].values()):
    c=t['c'][-1]; c1=t['c'][-2]; w=max(t['w']); m=((tag==(1<<i))|(tag==99)).astype(float); a=np.array(c,float); q=np.array(c1,float); f=(a-q)/np.linalg.norm(a-q)
    p=a-f*w*.9; red((*p,1),(w*1.3,w*1.2,7),.75,m*down); red((*a,7),(w*.9,w*1.3,9),.45,m)
    e=t['k'][4]; pj=q-(q-np.array(t['c'][1],float))*.15; red((*pj,t['top'][4]),(w*1.1,w*1.1,7),.30,m*upw)
for i in d['info']['web']:
    for v in i: p=P[v]; dark(p,(8,5,9),.20); red(p,(8,6,9),.30)
for i,t in enumerate(d['toe'].values()): c=np.array(t['c'][-2],float); dark((*c,3),(7,max(t['w'])*1.1,7),.10,down)
dark((95,-16,16),(34,22,16),.12,down); dark((23,-20,80),(10,9,18),.05); dark((22,20,77),(9,9,18),.05)
nl=np.arange(len(P),len(X)); bl[nl]=0; sb[nl]=.5
E=np.array(list(cc.edges_of(G.tolist()))); dg=np.bincount(E.ravel(),minlength=len(X))[:,None].astype(float)
def sm(v): o=np.zeros(len(X)); np.add.at(o,E[:,0],v[E[:,1]]); np.add.at(o,E[:,1],v[E[:,0]]); return .65*v+.35*o/dg[:,0]
bl=sm(bl); sb=sm(sb); bl=np.clip(bl,0,1); sb=np.clip(sb,0,1)
me=bpy.data.meshes.new('脚'); me.from_pydata((gu.W(X)*K).tolist(),[],G.tolist()); me.update()
for m,c in(('skin',(.86,.74,.68)),('nail',(.86,.60,.58))): me.materials.append(mat(m,c))
me.polygons.foreach_set('material_index',np.array(mi,np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(G),bool))
for nm,v in(('_BL',bl),('_SB',sb)): a=me.attributes.new(nm,'FLOAT','POINT'); a.data.foreach_set('value',v.astype(np.float32))
ob=bpy.data.objects.new('脚',me); sc.collection.objects.link(ob); sm_=ob.modifiers.new('细分','SUBSURF'); sm_.levels=sm_.render_levels=2; sm_.boundary_smooth='ALL'
# 法线朝外
vol=sum(p.center.dot(p.normal)*p.area for p in me.polygons if p.material_index==0)
if vol<0: me.flip_normals()
# ---- 细线：贴在细分曲面上的细带
A,B=cc.subdiv(F.tolist(),P); A,B=cc.subdiv(B,A); bv=BVHTree.FromPolygons(A.tolist(),B)
LINE=[]
for i,t in enumerate(d['toe'].values()):                      # 趾肚后面的弯折，一趾一道短弧
    c=np.array(t['c'][-1],float); q=np.array(t['c'][-2],float); f=(c-q)/np.linalg.norm(c-q); l=np.array([-f[1],f[0]]); w=max(t['w']); b=c-f*(w*2.05 if i else w*1.75)
    LINE.append(('底',[tuple(b+l*w*s+f*w*z) for s,z in((-.52,.10),(0,-.06),(.52,.10))],.42 if i==0 else .34))
LINE+=[('底',[(130,-19),(125.5,-11),(127,-2)],.36),('内',[(41,60),(49,56.5),(58,59)],.44),('外',[(31,47),(39,43),(48,46.5)],.44)]
LV=[];LF=[]
for side,pts,w in LINE:
    q=np.array(pts,float); t=np.linspace(0,1,19)[:,None]; c=q[0]*(1-t)**2+2*(2*q[1]-.5*(q[0]+q[2]))*t*(1-t)+q[2]*t**2; hit=[]
    for a,b in c:
        o,dv=dict(底=((a,b,-20),(0,0,1)),内=((a,-80,b),(0,1,0)),外=((a,80,b),(0,-1,0)))[side]; p,nn,_,_=bv.ray_cast(Vector(o),Vector(dv)); hit.append((np.array(p),np.array(nn) if Vector(nn).dot(Vector(dv))<0 else -np.array(nn)))
    p=np.array([h[0] for h in hit]); nn=np.array([h[1] for h in hit]); tg=np.gradient(p,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); sd=np.cross(nn,tg); hw=w*.5*np.sin(np.pi*np.linspace(.02,.98,19))**.8; k0=len(LV)
    for i in range(19): LV+=[p[i]+nn[i]*.10-sd[i]*hw[i],p[i]+nn[i]*.10+sd[i]*hw[i]]
    LF+=[(k0+2*i,k0+2*i+1,k0+2*i+3,k0+2*i+2) for i in range(18)]
ml=bpy.data.meshes.new('脚_细线'); ml.from_pydata((gu.W(np.array(LV))*K).tolist(),[],LF); ml.materials.append(mat('mline',(.62,.36,.31))); lo=bpy.data.objects.new('脚_细线',ml); sc.collection.objects.link(lo)
# ---- 骨架
bc=bpy.data.collections.new('骨架'); sc.collection.children.link(bc); lc=bpy.data.collections.new('骨架_小腿端'); bc.children.link(lc); bm=mat('bone',(.88,.84,.74)); lm=mat('bone_leg',(.6,.7,.8)); cnt=0; legn={x[0] for x in gu.LEG}
for nm,p,f in gu.allb():
    m=bpy.data.meshes.new(nm); q=gu.W(p)*K; c=q.mean(0); m.from_pydata((q-c).tolist(),[],[tuple(x) for x in f]); m.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); m.materials.append(lm if nm in legn else bm); o=bpy.data.objects.new(nm,m); o.location=c; (lc if nm in legn else bc).objects.link(o)
bc.hide_render=True; sc.unit_settings.system='METRIC'
bpy.ops.wm.save_as_mainfile(filepath=R+'/脚.blend',compress=True)
# ---- 报告
from collections import Counter
ec=Counter(); [ec.update([tuple(sorted(e)) for e in zip(p.vertices,list(p.vertices)[1:]+[p.vertices[0]])]) for p in me.polygons if p.material_index==0]
rim={v for e,c in ec.items() if c==1 for v in e}; W=np.array([me.vertices[v].co for v in rim]); print('皮肤边界点',len(rim),'z',W[:,2].min().round(5),W[:,2].max().round(5),'宽厚',np.ptp(W[:,:2],axis=0).round(4),'中心',((W.max(0)+W.min(0))/2).round(4))
dgp=bpy.context.evaluated_depsgraph_get(); em=ob.evaluated_get(dgp).to_mesh(); Q=np.array([v.co for v in em.vertices]); print('面',len(me.polygons),'全四边',all(len(p.vertices)==4 for p in me.polygons),'细分后 最低',Q[:,2].min().round(5),'外框',np.ptp(Q,axis=0).round(4),'脚长(沿轴)',np.ptp(gu.Winv(Q/K)[:,0]).round(1),'一圈共用超过两面的边',sum(c>2 for c in ec.values()),'骨架物体',len(bc.objects),'+',len(lc.objects))
