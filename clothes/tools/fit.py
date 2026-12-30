# 按素体截面自动取衣服尺寸。素体一换，只要重跑 extract.py、collider.py，这里全部跟着变
import numpy as np,json
R='G:/Firelily_game/model3d/clothes/'; import os; BD=R+os.environ.get('BD','tmp')+'/'      # 素体数据目录
# ---- 原图 03 实测（米，身高 1.60）：衣服想要的外宽一半、关键高度 ----
REF=dict(arm_w=.107, hem_w=.119, hem_z=.959, band=(.936,.966), band_w=.104, skirt_w=.203, skirt_z=.606, ease_y=.010)
_c=np.load(BD+'col_top.npz')['P']; _h=np.load(BD+'hull.npz'); _rig=json.load(open(BD+'arm.json' if os.path.exists(BD+'arm.json') else 'G:/Firelily_game/model3d/rig/rig.json'))
def b2(k,e='head'): x,y,z=_rig[k][e]; return np.array((x,-z,y))
ARM0,ARM1=b2('uarmL'),b2('farmL'); AD=(ARM1-ARM0)/np.linalg.norm(ARM1-ARM0)
OLD=abs(float(_h['c'][1])+.038)<1e-6; DZ=float(_rig.get('dz',0.))      # DZ：肩比形体3 高多少，领口、领子、蝴蝶结、腋下跟着抬
if OLD: YS,YC=-.004,-.030
else:                                # 肩线的前后位置、躯干前后中点：从身体量
    _q=_c[(np.abs(np.abs(_c[:,0])-.070)<.008)&(_c[:,2]>1.2)]; YS=float(_q[_q[:,2]>_q[:,2].max()-.0025][:,1].mean()); _q=_c[(np.abs(_c[:,0])<.02)&(np.abs(_c[:,2]-1.04)<.05)]; YC=float((_q[:,1].min()+_q[:,1].max())/2)
def hull2(P):
    P=np.unique(np.round(P,6),axis=0); 
    def half(Q):
        s=[]
        for p in Q:
            while len(s)>1 and (s[-1][0]-s[-2][0])*(p[1]-s[-2][1])-(s[-1][1]-s[-2][1])*(p[0]-s[-2][0])<=0: s.pop()
            s.append(p)
        return s
    a=half(P); b=half(P[::-1]); return np.array(a[:-1]+b[:-1])
def sec(z):
    """高度 z 处躯干（不含手臂）的 半宽、前、后"""
    i=np.interp(z,_h['z'],np.arange(len(_h['z']))); k=min(int(i),len(_h['z'])-2); r=_h['r'][k]*(1-i+k)+_h['r'][k+1]*(i-k); g=lambda a:np.interp(a,_h['th'],r); c=_h['c']
    return .5*(g(np.pi/2)+g(-np.pi/2)),c[1]-g(0),c[1]+g(np.pi)
def waist():
    """腰最细处的高度"""
    z=np.arange(.92,1.04,.005); return float(z[np.argmin([sec(t)[0] for t in z])])
def top(x,y0=None,y1=None):
    y0,y1=YS-.026,YS+.024
    q=_c[(np.abs(np.abs(_c[:,0])-x)<.005)&(_c[:,1]>y0)&(_c[:,1]<y1)]; return q[:,2].max()
def back(z): q=_c[(np.abs(_c[:,0])<.012)&(np.abs(_c[:,2]-z)<.006)]; return q[:,1].max()
def path(x,front,z0,gap=.008):
    """从肩线挂到下摆的绷紧线长度（凸包），加间隙"""
    q=_c[(np.abs(np.abs(_c[:,0])-x)<.0055)&(_c[:,2]>z0-.03)&(_c[:,2]<1.30)][:,1:]; ys=YS; q=q[(q[:,0]<ys+.004) if front else (q[:,0]>ys-.004)]
    H=hull2(q); s=-1 if front else 1; H=H[np.argsort(-H[:,1])]; ex=(s*H[:,0]).argmax(); a=H[:ex+1]; a=a[np.r_[True,np.diff(s*a[:,0])>=0]]; 
    return np.linalg.norm(np.diff(a,axis=0),axis=1).sum()+H[ex,1]-z0+gap*np.pi/4
def shirt():
    d={}; g=.0075; hz=REF['hem_z']; w,f,b=sec(hz+.02); aw,af,ab=sec(1.08+DZ)
    fb=min(sec(z)[1] for z in np.arange(hz,1.16+DZ,.02)); bb=max(sec(z)[2] for z in np.arange(hz,1.16+DZ,.02))
    d['HEM']=hz; d['ring_hem']=(max(REF['hem_w'],w+g),fb-REF['ease_y'],max(b,bb-.004)+REF['ease_y']); d['ring_arm']=(max(REF['arm_w'],aw+g),af-g,ab+g)
    hs=np.abs(_c[np.abs(_c[:,2]-1.19-DZ)<.005][:,0]).max(); d['XT']=ARM0[0]+.010 if OLD else max(ARM0[0]+.010,.82*hs); d['SH']=ARM0; return d
if __name__=='__main__':
    for z in np.arange(.6,1.2,.04): print('%.2f'%z,np.round(sec(z),3))
    print(shirt()); print([(x,round(path(x,1,.955),3),round(path(x,0,.955),3),round(top(x),3)) for x in(.03,.05,.06,.08,.1,.12,.13)]); print(ARM0,ARM1,AD)
