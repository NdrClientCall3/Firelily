# 逐高度量宽度，和原图 03 并排打印。模型按和原图同一角度（背面偏 12 度）正交投影，量法同 ref03.py：腿逐行、手臂垂直中线。
# 用法 python tools/widthcheck.py [npz] [收窄前npz]；尺寸毫米。原图量的是描边以内的皮肤，目标值已补上被线盖住的部分
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cc
from PIL import Image,ImageDraw
import ref03 as Q
S=1500.                                                          # 像素每米
def load(p):
    d=np.load(p); P,F=d['P'],[list(map(int,f)) for f in d['F']]; cen=[i for i in range(len(P)) if abs(P[i,0])<1e-7]; ix,sg,G,mp=cc.mirror(len(P),F,cen); X=P[ix]; X[:,0]*=np.where(sg==0,0,sg); pt=np.tile(d['part'],2)
    for _ in range(2): X,G=cc.subdiv(G,X); pt=np.repeat(pt,4)
    return X,np.array(G),pt
def mask(m,parts,yaw,side=0):
    X,F,pt=m; t=np.radians(yaw); u=X[:,0]*np.cos(t)+X[:,1]*np.sin(t); k=np.isin(pt,parts); c=X[F[:,0],0]
    if side: k&=(c*side>0)
    im=Image.new('1',(900,2500)); d=ImageDraw.Draw(im); p=np.stack([450+u*S,2450-X[:,2]*S],1)
    for f in F[k]: d.polygon([tuple(q) for q in p[f]],fill=1)
    return np.asarray(im)
row=lambda M,z:(lambda r:(r[0],r[-1]+1) if len(r) else (0,0))(np.where(M[int(round(2450-z*S))])[0])
REF_LEG={.57:93,.51:83,.48:78,.43:80,.37:83,.31:78,.26:62,.20:50}                                          # 原图两腿平均（皮肤可见）
TGT={.58:98,.54:92,.50:86,.47:82,.43:83,.40:84,.37:87,.34:86,.31:82,.28:74,.25:66,.22:58,.20:54,.15:49,.10:48}
ARM=[('上臂',.18,50.5,53),('肘上',.33,52,54.5),('前臂最宽',.52,54.5,56),('前臂中',.72,44.5,47),('前臂下',.86,36,38.5),('腕',.97,31,34)]   # 原图可见、目标；分数沿 袖口→腕
def measure(m):
    o={}; L=[mask(m,(6,7,8),0,s) for s in(1,-1)]
    for z in TGT: o['腿',z]=np.mean([(b-a)/S*1e3 for a,b in(row(l,z) for l in L)])
    B=[mask(m,(6,7,8),192,s) for s in(1,-1)]
    for z in REF_LEG: o['腿斜',z]=np.mean([(b-a)/S*1e3 for a,b in(row(l,z) for l in B)])
    T=mask(m,(1,2),0); 
    def body(z):                                                    # 躯干：只取含中线的一段，去掉袖子
        r=T[int(round(2450-z*S))]; a=b=450
        while r[a-1]: a-=1
        while r[b]: b+=1
        return (b-a)/S*1e3
    for n,z in(('衣身腋下',1.055),('衣身中',1.01),('腰',.94),('胯',.80)): o[n]=body(z)
    hz=[z for z in np.arange(.60,.72,.001) if T[int(round(2450-z*S))].any()][0]; a,b=row(T,hz+.004); o['裤口']=(b-a)/S*1e3; o['裤口高']=hz*1e3
    X,F,pt=m; k=np.isin(pt,(1,)); a,b=row(mask(m,(1,),0),1.24); o['肩 z1.24']=(b-a)/S*1e3
    A=mask(m,(3,4,5),192,-1); V=np.unique(F[np.isin(pt,(3,4))]); V=V[X[V,0]<0]; t=np.radians(192); pr=lambda q:(450+(q[...,0]*np.cos(t)+q[...,1]*np.sin(t))*S,2450-q[...,2]*S)
    R=np.load(os.path.dirname(os.path.abspath(__file__))+'/../tmp/'+('bak14_axis.npy' if m is OLD else 'axis.npy')) if False else None
    C=[]                                                            # 手臂中线：皮肤点按高度分段取平均
    z=X[V,2]; zs=np.linspace(np.percentile(z,30)*0+z.min()+.004,1.05,14)[::-1]
    for q in zs: s=V[np.abs(X[V,2]-q)<.012]; C.append(X[s].mean(0))
    C=np.array(C); c=np.stack(pr(C),1); w=[]
    import scipy.ndimage as nd
    d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); s=np.arange(-90,90,.25); f=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; f/=f[-1]
    for q,e in zip(c,d):
        u=np.array([-e[1],e[0]]); p=q+u*s[:,None]; v=nd.map_coordinates(A.astype(float),[p[:,1],p[:,0]],order=1)>.5; i=j=len(s)//2
        while v[i-1] and i>1: i-=1
        while j<len(s)-1 and v[j]: j+=1
        w.append((s[j]-s[i])/S*1e3)
    for n,fr,_,_ in ARM: o['臂',n]=np.interp(fr,f,w)
    return o
OLD=None
if __name__=='__main__':
    root=os.path.dirname(os.path.abspath(__file__))+'/../tmp/'; a=sys.argv[1] if len(sys.argv)>1 else root+'s11.npz'; b=sys.argv[2] if len(sys.argv)>2 else root+'bak14/s11.npz'
    N,O=measure(load(a)),measure(load(b)); bad=0
    print('单腿宽（正面几何）  目标  收窄前  收窄后  差'); 
    for z,t in TGT.items(): e=N['腿',z]-t; bad+=abs(e)>3; print('  z %.2f %14d %7.0f %7.0f %+6.1f %s'%(z,t,O['腿',z],N['腿',z],e,'' if abs(e)<=3 else '超'))
    print('单腿宽（同原图角度）原图可见  收窄前  收窄后'); 
    for z,t in REF_LEG.items(): print('  z %.2f %14d %7.0f %7.0f %+6.1f'%(z,t,O['腿斜',z],N['腿斜',z],N['腿斜',z]-t))
    print('躯干、短裤          目标      收窄前  收窄后')
    for n,lo,hi in(('肩 z1.24',250,270),('衣身腋下',190,198),('衣身中',190,198),('腰',188,196),('胯',246,254),('裤口',264,272),('裤口高',656,664)): v=N[n]; ok=lo-1<=v<=hi+1; bad+=not ok; print('  %-8s %5d–%d %7.0f %7.0f %s'%(n,lo,hi,O[n],v,'' if ok else '超'))
    print('手臂（垂直中线，同原图角度） 原图可见 目标 收窄前 收窄后')
    for n,_,r,t in ARM: v=N['臂',n]; bad+=abs(v-t)>4; print('  %-6s %8.1f %6.1f %7.1f %7.1f %+5.1f %s'%(n,r,t,O['臂',n],v,v-t,'' if abs(v-t)<=4 else '超'))
    print('超出的项数',bad)
