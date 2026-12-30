# 布线：36 边的前掌圈（顶 15 底 15 两侧各 3），五根趾各 12 边从上面长出，趾蹼处相邻两趾共用一条竖列；往后每趾 3 条带收成 1 条，变 16 边一直到踝口
import numpy as np,sys,rou,cc,gu
from scipy.interpolate import interp1d,PchipInterpolator as Pc
class M:
    def __init__(s): s.V=[];s.F=[];s.tag=[]                       # tag：属于哪几根趾（位掩码），0=脚身
    def v(s,p,t=31): s.V.append(np.array(p,float)); s.tag.append(t); return len(s.V)-1
    def f(s,*q): s.F.append(list(q))
def section(h,R=None):
    """放样在参数 h（圈号，可小数）处的一圈，含前掌斜退"""
    R=rou.RING if R is None else R; P,_,nc=rou.body_pts(R,nr=1+(len(R)-1)*20,nc=192); hs=section.hs
    P=rou.shear(P).reshape(-1,nc,3); i=np.interp(h,np.arange(len(hs)),hs)*(len(P)-1); a=int(min(i,len(P)-2)); return P[a]+(P[a+1]-P[a])*(i-a)
def _hs():
    r=rou.RING; h=np.r_[0,np.cumsum(np.hypot(*(np.diff(r[:,:2],axis=0).T))+.45*np.hypot(*(np.diff(r[:,2:4],axis=0).T)))]; section.hs=h/h[-1]
def arc(C,a,b,n):
    """沿折线从下标 a 到 b 均匀取 n+1 点"""
    P=C[np.arange(a,b+1)%len(C)]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; q=np.linspace(0,d[-1],n+1); return np.stack([np.interp(q,d,P[:,k]) for k in range(3)],1)
def by_s(C,s,top):
    """圈的上半/下半里 s 等于给定值的点"""
    n=len(C); q=n//4; I=np.arange(q,3*q+1) if top else np.arange(-q,q+1); P=C[I%n]; o=np.argsort(P[:,1]); P=P[o]; return np.stack([np.interp(s,P[:,1],P[:,k]) for k in range(3)],1)
def ring36(C,bt,bb,nt=3):
    """顺序：顶 16（内→外）、外侧 2、底 16（外→内）、内侧 2"""
    st=np.concatenate([np.linspace(a,b,nt+1)[:-1] for a,b in zip(bt,bt[1:])]+[[bt[-1]]]); sb=np.concatenate([np.linspace(a,b,nt+1)[:-1] for a,b in zip(bb,bb[1:])]+[[bb[-1]]])
    T=by_s(C,st,1); B=by_s(C,sb,0)[::-1]; n=len(C)
    def side(a,b,lat):
        q=n//4 if lat else 3*n//4; I=np.arange(q-n//5,q+n//5+1)%n; P=C[I]; P=P if P[0,2]>P[-1,2] else P[::-1]
        z=np.linspace(a[2],b[2],4)[1:-1]; k=np.minimum.accumulate(P[:,2]); return np.stack([np.interp(-z,-k,P[:,j]) for j in range(3)],1)
    return np.concatenate([T,side(T[-1],B[0],1),B,side(B[-1],T[0],0)[::1]] )
def ring16(C):
    n=len(C); q=n//2; Lh=C[q::-1]; Mh=C[np.arange(q,n+1)%n]                       # 顶->外->底 ; 顶->内->底
    def cut(P):
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.arange(.5,8)/8*d[-1]; return np.stack([np.interp(t,d,P[:,k]) for k in range(3)],1)
    a,b=cut(Lh),cut(Mh)                                                                 # 各 8 点：3 顶 2 侧 3 底
    return np.concatenate([b[2::-1],a[:3],a[3:5],a[5:8],b[7:4:-1],b[4:2:-1]])
BT0=[-25.5,-7.6,8.2,20.,31.2,40.5]; BB0=[-25,-7.4,8.4,20.2,31.2,39.5]                    # 趾根圈上五趾的分界（内缘…外缘）
BT1=[-25,-9.5,.5,10.5,20,28.5]; BB1=[-22,-9,3,14,24,31]                                  # 收成 16 边那圈
H36=[12.8,12.25,11.55,10.8,9.95]; H16=[8.95,8.25,7.65,7.1,6.65,6.25,5.8,5.3,4.75,4.15,3.45,2.7,1.85,.83]
KT=[.10,.24,.38,.53,.68,.82,.93]
def toe_ring(t,k,E=None):
    P,m,nc=rou.toe_pts(t,nr=101,nc=120); P=P.reshape(m,nc,3); c=np.array(t['c'],float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; Ln=d[-1]; R=t['R']
    nb=101*3//5; a=np.linspace(0,Ln-R,nb,endpoint=False); x=np.r_[a,Ln-R+R*np.sin(np.linspace(0,np.pi/2,101-nb+1)[:-1])]/Ln
    i=np.interp(k,x,np.arange(m)); j=int(min(i,m-2)); r=P[j]+(P[j+1]-P[j])*(i-j); A=np.array([135,105,75,45,15,-15,-45,-75,-105,-135,-165,165])%360/3; return r[A.astype(int)]
def build():
    _hs(); m=M(); R=[]
    w=np.linspace(0,1,len(H36)+0)*.72
    for h,q in zip(H36,w):
        bt=np.array(BT0)*(1-q)+np.array(BT1)*q; bb=np.array(BB0)*(1-q)+np.array(BB1)*q; R.append([m.v(p) for p in ring36(section(h),bt,bb)])
    # 趾蹼竖列
    r0=R[0]; web=[]
    for i in range(1,5):
        a=m.V[r0[3*i]]; b=m.V[r0[18+15-3*i]]; g=[]
        for t in(1/3,2/3): g.append(m.v(a+(b-a)*t+np.array([2.5,0,0]),(1<<(i-1))|(1<<i)))
        web.append(g); m.tag[r0[3*i]]=m.tag[r0[33-3*i]]=(1<<(i-1))|(1<<i)
    for i in range(5):
        for j in range(3*i+1,3*i+3): m.tag[r0[j]]=1<<i; m.tag[r0[33-j]]=1<<i
    lat=[r0[16],r0[17]]; med=[r0[35],r0[34]]                                              # 由上到下
    # 36 圈之间
    for a,b in zip(R,R[1:]):
        for j in range(36): k=(j+1)%36; m.f(a[j],b[j],b[k],a[k])
    # 3 收 1
    C=[]
    for x,h in enumerate(H16):
        S=section(h); P=ring16(S)
        if x<3:
            T=by_s(S,np.array(BT1)*[1,.95,.9][x],1); B=by_s(S,np.array(BB1),0)[::-1]; z=ring36(S,BT1,BB1); Q=np.concatenate([T,z[16:18],B,z[34:36]]); g=[0,.35,.7][x]; P=Q*(1-g)+P*g
        C.append([m.v(p) for p in P])
    a,b=R[-1],C[0]
    def three(a4,b2):
        q=[(m.V[a4[k]]*.45+(m.V[b2[0]]*(1-t)+m.V[b2[1]]*t)*.55) for k,t in((1,1/3),(2,2/3))]; x,y=m.v(q[0]),m.v(q[1])
        m.f(a4[1],x,y,a4[2]); m.f(a4[0],b2[0],x,a4[1]); m.f(a4[2],y,b2[1],a4[3]); m.f(x,b2[0],b2[1],y)
    for i in range(5): three(a[3*i:3*i+4],b[i:i+2]); three(a[18+3*i:18+3*i+4],b[8+i:8+i+2])
    for j,k in((15,5),(16,6),(17,7)): m.f(a[j],b[k],b[k+1],a[j+1])
    for j,k in((33,13),(34,14),(35,15)): m.f(a[j],b[k],b[(k+1)%16],a[(j+1)%36])
    for a,b in zip(C,C[1:]):
        for j in range(16): k=(j+1)%16; m.f(a[j],b[j],b[k],a[k])
    top=C[-1]
    # 趾
    TR=[]
    for i,t in enumerate(rou.TOE.values()):
        L=lat if i==4 else web[i]; Md=med if i==0 else web[i-1]
        root=r0[3*i:3*i+4]+L+r0[18+3*(4-i):18+3*(4-i)+4]+Md[::-1]
        c=np.array(t['c'],float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; uw=np.mean([m.V[v][0] for v in root]); kw=np.interp(uw,c[:,0],d)/d[-1]
        rs=[root]
        for k in KT: rs.append([m.v(p,1<<i) for p in toe_ring(t,kw+(1-kw)*k)])
        for a,b in zip(rs,rs[1:]):
            for j in range(12): k=(j+1)%12; m.f(b[j],a[j],a[k],b[k])
        e=rs[-1]; Pm=np.mean([m.V[v] for v in e],0); g=c[-1]-c[-2]; g=np.r_[g/np.hypot(*g),0]; tip=np.r_[c[-1],Pm[2]]; I=[]
        for v in(0,11,10,9): pass
        G=[[e[0],e[1],e[2],e[3]],[e[11],None,None,e[4]],[e[10],None,None,e[5]],[e[9],e[8],e[7],e[6]]]
        for r in(1,2):
            for q in(1,2): fr=((G[0][q],r),(G[3][q],3-r)); p=(m.V[G[0][q]]*(3-r)+m.V[G[3][q]]*r)/3; p=p+g*((tip-p)@g)*.9; G[r][q]=m.v(p,1<<i)
        for r in range(3):
            for q in range(3): m.f(G[r][q],G[r][q+1],G[r+1][q+1],G[r+1][q])
        TR.append((rs,G))
    P=np.array(m.V); F=np.array(m.F); return P,F,np.array(m.tag),dict(top=top,R36=R,C16=C,toe=TR,web=web)
def vol(P,F):
    q=P[F]; return (np.einsum('ij,ij->i',q[:,0],np.cross(q[:,1],q[:,2]))+np.einsum('ij,ij->i',q[:,0],np.cross(q[:,2],q[:,3]))).sum()/6
def top_target(P0):
    """踝口：直接用新身体踝口的 16 个点（前中是一条边，正好对上）"""
    import json,os; Q=np.array(json.load(open(os.path.dirname(os.path.abspath(__file__))+'/踝口.json')))*1000; return gu.Winv(Q[[2,1,0,15,14,13,12,11,10,9,8,7,6,5,4,3]])
def fit(P,F,tag,info,foot,it=26,verbose=1,free=None):
    from scipy.sparse import csr_matrix; n=len(P); FL=F.tolist()
    S1,G1=cc.subdiv(FL,np.eye(n)); S2,G2=cc.subdiv(G1,S1); own=S2.argmax(1); mask=((tag[own][:,None]>>np.arange(5))&1).astype(bool); A=csr_matrix(S2); AT=A.T.tocsr(); nm=np.asarray(AT.sum(1)); lim=csr_matrix(S2[:n])
    E=np.array(list(cc.edges_of(FL))); from collections import Counter; ec=Counter(E.ravel().tolist())
    Nb=csr_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)); dg=np.asarray(Nb.sum(1)); tp=np.array(info['top']); T=top_target(P[tp]); P=P.copy(); P_=P.copy()   # free: 只动这些点，其余锁在传进来的位置
    for k in range(it):
        X=A@P; f=foot.part(X,mask); e=.2; G=np.stack([foot.part(X+np.eye(3)[i]*e,mask)-foot.part(X-np.eye(3)[i]*e,mask) for i in range(3)],1)/(2*e); g2=(G*G).sum(1,keepdims=True)
        r=-f[:,None]*G/np.maximum(g2,.35); r[X[:,2]>103.6]=0; lw=X[:,2]<-.05; r[lw,2]=-4*X[lw,2]; l=np.linalg.norm(r,axis=1,keepdims=True); r*=np.minimum(1,3/np.maximum(l,1e-9))
        D=(AT@r)/nm; a=1.0 if k<8 else 1.5; P=P+a*D
        if k<it-6:
            N=lim@(G/np.sqrt(np.maximum(g2,1e-6))) if 0 else G[:n]/np.sqrt(np.maximum(g2[:n],1e-6)); L=(Nb@P)/dg-P; L-=N*(L*N).sum(1,keepdims=True); P=P+(.45 if k<10 else .2)*L
        P[tp]=T
        if free is not None: P[~free]=P_[~free]
        if verbose and(k%6==0 or k==it-1): print(k,'误差 mm 均',np.abs(f).mean().round(3),'95%',np.quantile(np.abs(f),.95).round(3),'最大',np.abs(f).max().round(2))
    # 趾蹼揉顺；再把低于地面的压回去
    wb=np.zeros(n,bool); wb[sum(info['web'],[])]=True; r0=info['R36'][0]
    for i in range(1,5): wb[r0[3*i]]=wb[r0[33-3*i]]=True
    ring=np.asarray(Nb@wb.astype(float))>0; v1=np.zeros(n,bool); v1[[info['R36'][1][3*i] for i in range(1,5)]]=True; k_=np.where(wb,.5,np.where(v1,.3,np.where(ring,.2,0)))[:,None]
    for _ in range(4): P=P+k_*((Nb@P)/dg-P)
    for _ in range(30): z=np.minimum((A@P)[:,2],0); P[:,2]-=3*np.asarray(AT@z)/nm[:,0]
    P[tp]=T
    if free is not None: P[~free]=P_[~free]
    return P
if __name__=='__main__':
    P,F,tag,info=build(); print('点',len(P),'面',len(F),'体积',vol(P,F).round(0)); 
    if vol(P,F)<0: F=F[:,::-1]
    from collections import Counter
    E=Counter((a,b) for f in F for a,b in zip(f,np.roll(f,-1))); print('同向重边',sum(c>1 for c in E.values()),'边界边',sum((b,a) not in E for a,b in E))
    foot=rou.Foot(); P=fit(P,F,tag,info,foot)
    import pickle; pickle.dump((P,F,tag,info),open('../steps/网.pkl','wb'))
    FL=F.tolist(); X,G=cc.subdiv(FL,P); X,G=cc.subdiv(G,X); X,G=cc.subdiv(G,X); from 看肉 import sheet; sheet(X,np.array(G),'../steps/'+sys.argv[1])
    from vk import *; from PIL import Image
    pp=[]; [pp.append(p) for p in P]; Q=gu.W(P); s=Stage([actor(norm(pd(Q,F),60),edge=(.1,.1,.1))]); d=np.degrees(gu.PHI); c=gu.W([104,3,50])
    I=[Image.fromarray(s.shot(*v)) for v in((d,90,c,225,700,1200),(d,-90,c,225,700,1200),(-90+d,0,c,125,1100,600),(90+d,0,c,125,1100,600))]; o=Image.new('RGB',(2510,1210)); o.paste(I[0],(0,0)); o.paste(I[1],(705,0)); o.paste(I[2],(1410,0)); o.paste(I[3],(1410,605)); o.save('../steps/'+sys.argv[1]+'_线.jpg',quality=90)
