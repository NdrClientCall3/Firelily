# 小修：默认上眼皮压低放平；嘴以下到下巴尖收利落；外眼角稍往前。只挪点，不动布线
from lib import *
ss=lambda t,a,b:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
DL={0:.6,1:2.8,2:4.6,3:5.5,4:5.0,5:3.7,6:2.0}         # 眼缘各点往下的像素
DD={1:1.5,2:2.2,3:2.5,4:2.3,5:1.4}                     # 双眼皮环
CHIN=[(-20,.05),(0,.07),(8,.085),(20,.08),(36,.055),(52,.02),(66,0)]   # 高度 -> 横向收的比例
def corner(q):
    """单个低面点名 -> 往下移动量"""
    if q[1:].isdigit():
        k=int(q[1:])
        if q[0] in 'lhg': return DL.get(k,0.)
        if q[0]=='d': return DD.get(k,0.)
    return 0.
def tweak(names,P):
    P=P.copy(); d=np.array([np.mean([corner(q) for q in x.replace('F:','').replace('|','/').split('/')]) for x in names]); P[:,2]-=d
    x,f,z=P[:,0].copy(),P[:,1].copy(),P[:,2].copy()
    P[:,1]+=3.6*np.exp(-((x-121)/20)**2-((z-168)/30)**2)*(f>90)                                  # 外眼角往前，俯视时眼线放平
    c=np.interp(z,[a for a,_ in CHIN],[b for _,b in CHIN])*ss(f,70,125); P[:,0]=x*(1-c)
    P[:,2]-=1.3*np.exp(-(x/20)**2)*ss(-z,-22,-2)*ss(f,140,170)                                   # 下巴尖清楚一点
    return P
if __name__=='__main__':
    n,P,F,c=load('steps/step14.npz'); finish('step15','小修',n,tweak(n,P),F,[2460,4020],['q0','q3','q1','p0'],sub=1)
    ln,lP,lF,_=load('steps/low.npz'); solve.save('steps/low15.npz',ln,tweak(ln,lP),lF,2)
