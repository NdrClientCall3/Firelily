# 头文件的脖子段要挪到和新身体对上。头文件现在还是最早的坐标，要先过“侧面调直”、再过“脖子位移”；以后换来的头可能已经挪过。三种都试，脖口对得上的那种就是
import os,importlib.util,numpy as np
_B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _l(p,n): s=importlib.util.spec_from_file_location(n,os.path.join(_B,p)); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m.位移
_a,_b=_l('侧面调直.py','straight'),_l('形体4/脖子位移.py','neck'); _P=lambda P:np.asarray(P,float).reshape(-1,3)
def _1(P): P=_P(P); return P+_b(P)
def _2(P): P=_P(P); return _1(P+_a(P))
WAYS=[('不用挪',_P),('脖子位移',_1),('侧面调直 + 脖子位移',_2)]
def pick(head_ring,body_ring):
    """按脖口的左右、前后外框比，返回 (说明, 函数, 误差米)"""
    e=lambda A:np.array([np.abs(A[:,0]).max(),A[:,1].min(),A[:,1].max()]); b=e(_P(body_ring)); r=[(np.abs(e(f(head_ring))-b).max(),n,f) for n,f in WAYS]; m=min(r,key=lambda x:x[0]); return m[1],m[2],m[0]

def headweight(P,ring):
    """头那份跟 head 骨多少（其余跟 neck）：脖口一圈 .18，往上平滑到下巴底下 1。脖口不是平的，按方向取它的高度。P 是挪过以后的坐标，ring 是身体脖口点"""
    P,ring=_P(P),_P(ring); cy=(ring[:,1].max()+ring[:,1].min())/2; a=np.arctan2(ring[:,0],-(ring[:,1]-cy)); o=np.argsort(a); a,z=a[o],ring[o,2]; zr=np.interp(np.arctan2(P[:,0],-(P[:,1]-cy)),np.r_[a-2*np.pi,a,a+2*np.pi],np.r_[z,z,z]); t=np.clip((P[:,2]-zr)/np.maximum(1.322-zr,.02),0,1); t=t*t*(3-2*t); r=np.hypot(P[:,0],P[:,1]-cy); g=np.clip((.066-r)/.008,0,1); g=g*g*(3-2*g)*(P[:,2]<1.322); return 1-(1-.18)*(1-t)*g
