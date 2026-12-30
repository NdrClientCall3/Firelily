# 坐下（髋弯曲）时的形变规则。只用 numpy，绑骨架的人可以照抄成校正形变。单位米，Z 上，脸朝 -Y
# 1 权重：骨盆和大腿的分界是一条斜面——前面在腹股沟 z≈.83，后面低到臀下 z≈.76；坐下时臀后面那块跟着骨盆留在后面，不被大腿带走。中线归骨盆
# 2 髋补：普通蒙皮在 90 度时会把臀往关节里缩到 0.7 倍。绕髋关节、在前后上下这个平面里除回这个倍数（后侧全补，前侧只补四分之一，那里本来就该折）。等于 Blender 骨架修改器的"保持体积"只用在臀后侧
#   另外弯到 90 度时臀和大腿根后侧再放大 胀（14%）：肉被折在一起会鼓起来
# 3 压凳：髋关节比凳面高 坐高。低于凳面的软软地压平；压掉的体积往后、往两侧挤出去（离凳面 4 厘米处最多，贴凳面只有三成，往上渐渐减完，所以底边是圆的），挤多少按"总体积不变"来定
import numpy as np
坐高=.069; 软=.022; 层=.040; 胀=.14
def _s(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def 腿权重(P):
    """站姿坐标 → 大腿占多少（其余归骨盆），只给 z .60–.92 这一段用"""
    P=np.asarray(P); zb=.797-.50*np.clip(P[:,1],-.08,.08); return (1-_s((P[:,2]-zb+.050)/.100))*_s(np.abs(P[:,0])/.028)
def 髋补(Q,P,wl,wp,J,Rp,Rl):
    """Q 蒙皮后的点，P 站姿的点，wl/wp 腿和骨盆的权重，J 髋关节现在的位置，Rp/Rl 骨盆和大腿的转动"""
    R=Rp.T@Rl; c=np.clip((np.trace(R)-1)/2,-1,1); s2=(1-c)/2; t=wl+wp; w=np.where(t>1e-6,wl/np.maximum(t,1e-6),0); g=1/np.sqrt(np.maximum(1-4*w*(1-w)*s2,.3)); k=.25+.75*_s((P[:,1]+.030)/.050)
    k=k*t; v=(Q-J)@Rp; f=1+(g-1)*k; f=f*(1+胀*2*s2*_s((P[:,1]+.005)/.050)*_s((.13-np.linalg.norm(P[:,1:]-[-.004,.800],axis=1))/.05)*np.minimum(t,1)); v[:,1]*=f; v[:,2]*=f; return J+v@Rp.T
def 折补(Q,wa,wb,J,Ra,Rb,多少):
    """肘、膝同一个道理：两根骨交界处绕弯曲轴补回半径。wa/wb 上一节和下一节的权重"""
    R=Ra.T@Rb; ax=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]); L=np.linalg.norm(ax)
    if L<1e-6: return Q
    ax/=L; s2=(1-np.clip((np.trace(R)-1)/2,-1,1))/2; t=wa+wb; w=np.where(t>1e-6,wb/np.maximum(t,1e-6),0); g=1/np.sqrt(np.maximum(1-4*w*(1-w)*s2,.3)); v=(Q-J)@Ra; p=v-np.outer(v@ax,ax); return J+(v+p*((g-1)*多少*t)[:,None])@Ra.T
def 体积(P,F):
    a,b,c,d=(P[F[:,i]] for i in range(4)); return (np.einsum('ij,ij->i',a,np.cross(b,c)).sum()+np.einsum('ij,ij->i',a,np.cross(c,d)).sum())/6
def 压凳(Q,F,区,凳,前沿=None,量=None):
    """区：每点参与多少（臀和大腿后侧 1）；前沿：凳子前边的 y，前面悬空不压。返回 (新点, 挤出量)"""
    k=np.asarray(区,float)*(1 if 前沿 is None else _s((Q[:,1]-前沿+.010)/.030)); d=Q[:,2]-凳; dn=.5*(d+np.sqrt(d*d+软*软)); up=np.where(d<.05,dn-d,0)*_s((.05-d)/.03)
    q=Q[F]; n=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); N=np.zeros_like(Q)
    for i in range(4): np.add.at(N,F[:,i],n)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    t=np.clip((d-.012)/.034,0,1); 贴=np.where(d>.046,d,.034*(2*t**2-t**3)+.012*(3*t**2-2*t**3)); wn=_s(-N[:,2]/.6)      # 朝下的肉：离凳面 1.2 厘米以内整个坐平贴住，再往上渐渐放开；侧面只软软地压
    A=Q.copy(); A[:,2]+=np.where(d<.05,wn*(贴-d)+(1-wn)*up,0)*k
    h=N.copy(); h[:,2]=0; h[:,1]=np.where(h[:,1]<0,h[:,1]*.2,h[:,1]); a=np.maximum(A[:,2]-凳,0)/层; D=h*((.30+.70*np.minimum(a,1))*np.exp(1-np.maximum(a,1))*k*_s((.15-(A[:,2]-凳))/.07))[:,None]      # 往后、往两侧，不往前
    if 量 is None: v0=体积(Q,F); v1=体积(A,F); e=1e-3; 量=np.clip((v0-v1)/((体积(A+D*e,F)-v1)/e),0,.015)
    return A+D*量,量
