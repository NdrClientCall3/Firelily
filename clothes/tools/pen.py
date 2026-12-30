# 起始位置和素体的最小距离（负=穿）
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import pattern as pt
from mathutils.bvhtree import BVHTree
clear(); cd=np.load(BD+'col_top.npz'); import skirt as sk; Pb,Fb=sk.band(inset=.0055); n0=len(cd['P']); b=mesh('碰撞体',np.r_[cd['P'],Pb],[list(f) for f in cd['F']]+[[n0+i for i in f] for f in Fb],col=(.5,.48,.47,1)); T=BVHTree.FromObject(b,bpy.context.evaluated_depsgraph_get()); PR=pt.auto(**{k.split('=')[0]:float(k.split('=')[1]) for k in args()}); V,F,S,ID=pt.build(PR); W=pushout(T,pt.wrap(PR,V,ID,frontsurf(T)),list(ID.values()),.0075,keep=pt.pins(PR,ID),sew=S); W=isorelax(T,W,V,F,S,pt.pins(PR,ID),.0072,smooth=float(os.environ.get('SM','.12')),grav=float(os.environ.get('GR','0')),it=int(os.environ.get('IT','1500')))
for k,I in ID.items():
    D=[]
    for i in I.ravel():
        c,n,_,d=T.find_nearest(Vector(W[i])); D.append(d*(1 if (Vector(W[i])-c).dot(n)>0 else -1))
    D=np.array(D); j=D.argmin(); print(k,'min %.1f mm'%(D.min()*1e3),'穿 %d'%(D<0).sum(),W[I.ravel()[j]].round(3))
d=np.linalg.norm(W[S[:,0]]-W[S[:,1]],axis=1); print('缝',d.mean(),d.max())
# 起始边长 / 平片边长
e=np.r_[F[:,[0,1]],F[:,[1,2]]]; r=np.linalg.norm(W[e[:,0]]-W[e[:,1]],axis=1)/np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1); print('边长比',np.percentile(r,[1,10,50,90,99]))

rt=merge_map(S,len(W)); FF=[f for f in rt[F] if len(set(f))==4]; o=mesh('上衣',W,FF); setup()
for i,(az,el) in enumerate(((0,0),(35,0),(90,0),(180,0),(0,25),(35,-10))): cam(az,el,(0,-.03,1.1),.5,620,620,out=R+f'tmp/v_w0_{i}.png')
