# 逐高度宽度：低面和细分两档后的正面、侧面投影，对底图
import sys,numpy as np; sys.path.insert(0,'tools'); sys.path.insert(0,'steps'); import cc; from PIL import Image,ImageDraw
d=np.load('tmp_a/10.npz',allow_pickle=True); P=d['P'].astype(float); F=[list(map(int,f)) for f in d['F']]; cen=[i for i in range(len(P)) if abs(P[i,0])<1e-7]; ix,sg,G,mp=cc.mirror(len(P),F,cen); X=P[ix]; X[:,0]*=np.where(sg==0,0,sg)
S=2000; pr=np.load('tmp_a/prof.npz'); I=lambda k,z:float(np.interp(z,pr['z'],pr[k]))
def sil(X,G,ax,side=0):
    im=Image.new('1',(2700,2700)); D=ImageDraw.Draw(im)
    for f in G:
        q=X[f]
        if np.abs(q[:,0]).max()>.128 and q[:,2].min()>1.1: continue                # 去掉手臂
        if side and q[:,0].mean()<0: continue
        D.polygon([(1350+p[ax]*S,2650-p[2]*S) for p in q],fill=1)
    return np.asarray(im)
def at(M,z): r=np.where(M[int(round(2650-z*S))])[0]; return (r[-1]-r[0]+1)/S*1e3 if len(r) else 0
Y,H=X,G
for _ in range(2): Y,H=cc.subdiv(H,Y)
A=[(sil(a,g,0),sil(a,g,1),sil(a,g,0,1)) for a,g in((X,G),(Y,H))]
print('z      宽目标 低面 细分 | 厚目标 低面 细分')
for z in(1.10,1.08,1.05,1.02,.98,.94,.90,.86,.82,.79,.75,.72): print('%.2f 躯干 %4.0f %4.0f %4.0f | %4.0f %4.0f %4.0f'%(z,2e3*I('o',z),at(A[0][0],z),at(A[1][0],z),1e3*(I('b',z)-I('f',z)),at(A[0][1],z),at(A[1][1],z)))
for z in(.66,.62,.58,.54,.50,.47,.43,.40,.37,.34,.31,.28,.25,.22,.20,.15,.105): print('%.2f 单腿 %4.0f %4.0f %4.0f | %4.0f %4.0f %4.0f'%(z,1e3*(I('o',z)-I('i',z)),at(A[0][2],z),at(A[1][2],z),1e3*(I('b',z)-I('f',z)),at(A[0][1],z),at(A[1][1],z)))
print('腿外侧总宽 z.66 低面 %.0f；膝间空隙 z.47 低面 %.0f 细分 %.0f'%(at(A[0][0],.66),at(A[0][0],.47)-2*at(A[0][2],.47),at(A[1][0],.47)-2*at(A[1][2],.47)))
E2=lambda X,G,x:[q for q in [0]]
for nm,a,g in(('低面',X,G),('细分',Y,H)):
    e=np.array(list(cc.edges_of(g))); o=[]
    for x in(.15,.20,.25,.30,.353,.40,.44,.49,.54,.56): u,v=a[e[:,0]],a[e[:,1]]; k=(u[:,0]-x)*(v[:,0]-x)<=0; k&=np.abs(u[:,0]-v[:,0])>1e-9; t=((x-u[k,0])/(v[k,0]-u[k,0]))[:,None]; q=u[k]+(v[k]-u[k])*t; o.append('x%.2f %.0f/%.0f'%(x,np.ptp(q[:,2])*1e3,np.ptp(q[:,1])*1e3))
    print('手臂 上下/前后',nm,' '.join(o))
from base import arm_v,arm_h; print('手臂 底图     ',' '.join('x%.2f %.0f/%.0f'%(x,arm_v((x-.108)*1e3),arm_h((x-.108)*1e3)) for x in(.15,.20,.25,.30,.353,.40,.44,.49,.54,.56)))
