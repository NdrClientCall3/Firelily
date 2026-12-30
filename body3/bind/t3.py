# 近看关节：t3.py 输出名 样式 姿势 "yaw,pit,骨,偏y,偏z,宽" …
from show import *; from poses import P,both,leg,arm,hand,rot; import poses; from model import Model
M=Model('nocorr' not in sys.argv); M0=Model(False); HWt=headw(); hn=vnormals(HP,np.where(HF<0,HF[:,:1],HF))
JV={'knee':('shinL',[(90,0),(35,8),(150,5)],.34),'elbow':('farmL',[(0,0),(60,10),(180,0)],.26),'hip':('thighL',[(90,0),(35,12),(145,8)],.52),'up':('uarmL',[(0,0),(40,10),(180,0)],.44),'hand':('handL',[(0,0),(90,5),(180,5),(270,5)],.22),'foot':('footL',[(90,0),(30,15),(150,5)],.30)}
def run(out,items,styles=('gray','wire'),both_=False,cloth=True,px=360):
    jobs=[];rows=[]
    for jn,name,p in items:
        for st in styles:
            for tag,m in ((('无修正',M0),) if both_ else ())+(('',M),):
                X,pn,on=m.pose(p); hp,hN=lbs(HP,HWt,p,N_=hn); f=TT+'t3_%s_%s%s%s.npz'%(jn,name,st,tag); scene(f,X,PN=pn,ON=on,SB=m.A.get('SB'),BK=m.A.get('BK'),head=(hp,hN),hair=(lambda RT:(RT[0][BI['head']],RT[1][BI['head']]))(fk(p)),cloth=cloth and st!='wire',wire=st=='wire'); Rm,tm=fk(p); b,V,w=JV[jn]; c=Rm[BI[b]]@HD[b]+tm[BI[b]]
                if jn=='hip': c=c+np.array([-.02,-.09,.02])
                r=[]; vs=[]
                for k,(y,pt) in enumerate(V): o=TT+'t3_%s_%s%s%s%d.png'%(jn,name,st,tag,k); vs.append(view(o,y,pt,c,w,w,px/w)); r.append((o,'%s %s %s'%(name,tag,st) if k==0 else ''))
                jobs.append(dict(npz=f,style=st,views=vs)); rows.append(r)
    render(jobs); n=max(1,1920//(px*len(rows[0]))); rows=[sum(rows[i:i+n],[]) for i in range(0,len(rows),n)]; sheet(rows,out)
if __name__=='__main__':
    run(TT+'t3.png',[('knee','膝90',leg(k=90)),('elbow','肘130',P['肘130']),('up','上90',P['抬臂上90']),('hip','坐',both(leg(90,90)))],both_=True,styles=('gray',),cloth=False)
