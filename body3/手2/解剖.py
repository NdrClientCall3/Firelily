# 手的骨架数据（毫米）。坐标：x 指向指尖，y 朝小指侧（-y 是拇指侧），z 朝手背；原点在腕横纹中心。
# 平面位置取自一张正常左手 X 光（维基共享 X-ray of normal hand by dorsoplantar projection）上逐个关节的像素读数
import numpy as np
HL=154.0                                      # 手长（腕横纹到中指尖）
O=np.array([505,1640.]); U=np.array([.0857,-.9963]); R=np.array([.9963,.0857]); K=HL/1634.
def px(p): q=np.array(p,float)-O; return np.array([q@U,-(q@R)])*K
# 关节转动中心像素：掌骨底、掌指、近指间、远指间、指尖皮肤
XR={'食':[(680,1480),(805,935),(892,570),(950,355),(975,155)],
    '中':[(558,1445),(605,915),(627,492),(640,232),(645,12)],
    '无':[(465,1420),(442,955),(410,560),(375,312),(360,85)],
    '小':[(385,1440),(300,1010),(208,722),(145,552),(105,355)],
    '拇':[(760,1535),(1030,1285),(1205,1050),(1360,850)]}
PY=1.10; PL=.94                                        # 掌比 X 光那位略短：真人掌长比中指长约 1.26，画出来不显长
FK={'食':1.14,'中':1.14,'无':1.14,'小':1.17,'拇':1.07}                          # 画法：手指比 X 光那位稍长一点（女性、少年指长占比偏高的一侧）
LEN={k:[float(np.hypot(*(np.subtract(b,a))))*K for a,b in zip(v,v[1:])] for k,v in XR.items()}
LEN={k:[v[0]]+[x*FK[k] for x in v[1:]] for k,v in LEN.items()}
# 掌指关节高低（横弓）、每根手指绕自己长轴的倾侧、张合、放松时的屈曲
MZ={'食':(2.2,-.2),'中':(3.4,2.2),'无':(2.4,.4),'小':(-.4,-4.8)}      # (掌骨底 z, 掌骨头 z)
ROLL={'食':-7,'中':-1,'无':7,'小':13}
SPR={'食':.8,'中':-.4,'无':1.4,'小':8.5}
FLEX={'食':(9,13,6),'中':(12,17,8),'无':(14,21,9),'小':(15,24,11)}
def rot(ax,a):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); a=np.radians(a); K_=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K_+(1-np.cos(a))*K_@K_
def rays(flex=None,spr=None,thumb=None,roll=None):
    """每根手指：关节点、每段的 3×3 局部架（列：长轴 t、侧向 l、背向 d）"""
    flex=flex or FLEX; spr=spr or SPR; roll=roll or ROLL; out={}
    for k in '食中无小':
        q=[px(p)*[PL,PY] for p in XR[k]]; b=np.r_[q[0],MZ[k][0]]; m=np.r_[q[1],MZ[k][1]]
        F=rot([0,0,1],spr[k])@rot([1,0,0],-roll[k]); J=[b,m]; Fr=[]
        t=(m-b)/np.linalg.norm(m-b); d=F[:,2]-t*(F[:,2]@t); d/=np.linalg.norm(d); Fr.append(np.stack([t,np.cross(d,t),d],1))
        for L,a in zip(LEN[k][1:],flex[k]):
            F=F@rot([0,1,0],a); J.append(J[-1]+F[:,0]*L); Fr.append(F.copy())
        out[k]=(np.array(J),Fr)
    th=thumb or dict(yaw=-31,pit=24,nail=(-.22,-.86,.46),f=(12,12))
    c=np.r_[px(XR['拇'][0])*[PL,PY],-7.]; y,p=np.radians(th['yaw']),np.radians(th['pit'])
    t=np.array([np.cos(y)*np.cos(p),np.sin(y)*np.cos(p),-np.sin(p)]); d=np.array(th['nail'],float); d-=t*(d@t); d/=np.linalg.norm(d)
    F=np.stack([t,np.cross(d,t),d],1); J=[c,c+t*LEN['拇'][0]]; Fr=[F.copy()]
    for L,a in zip(LEN['拇'][1:],th['f']): F=F@rot([0,1,0],a); J.append(J[-1]+F[:,0]*L); Fr.append(F.copy())
    out['拇']=(np.array(J),Fr); return out
if __name__=='__main__':
    for k,v in LEN.items(): print(k,np.round(v,1))
    for k,(J,F) in rays().items(): print(k,J.round(1).tolist())
