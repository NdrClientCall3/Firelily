# 交付图：out/绑定_姿势总表.png（灰模、上色）、绑定_线框.png、坐姿_多角度.png、手势_对照原图.png
from show import *; from poses import *; from model import Model
import sys; O=OD+'/out/'; os.makedirs(O,exist_ok=True); M=Model(); HWt=headw(); hn=vnormals(HP,np.where(HF<0,HF[:,:1],HF)); J=[]
def mk(n,p,st,vs,cloth=True,extra=(),tag=''):
    X,pn,on=M.pose(p); hp,hN=lbs(HP,HWt,p,N_=hn); f=TT+'s_%s_%s%s.npz'%(n,st,tag); lw=cloth and st!='wire'; scene(f,X,PN=pn,ON=on,SB=M.A.get('SB'),BK=M.A.get('BK'),head=(hp,hN),cloth=lw,wire=st=='wire',extra=extra); r=[]; L=[]
    for k,(yaw,pit,c,w,h,pp) in enumerate(vs): o=TT+'s_%s_%s%s_%d.png'%(n,st,tag,k); L.append(view(o,yaw,pit,c,w,h,pp)); r.append((o,n+{'gray':' 灰模','toon':' 上色','wire':' 线框'}[st] if k==0 else ''))
    J.append(dict(npz=f,style=st,views=L)); return r
def at(p,b,o=(0,0,0)): Rm,tm=fk(p); return Rm[BI[b]]@HD[b]+tm[BI[b]]+np.array(o)
FIST=grip('握拳'); PIN=grip('捏合'); OPEN=hand([[0,4,3],[0,4,3],[1,5,3],[3,6,4]],[0,-14,0,-4,-6],(-6,-1,4,9))
full=lambda p:[(0,0,(0,0,.86),1.16,1.80,200),(90,0,(0,-.10,.86),1.0,1.80,200),(-35,8,(0,-.06,.86),1.16,1.80,200)]
near=lambda b,w,o=(0,0,0),yy=((0,0),(90,0),(35,10)):lambda p:[(y,q,at(p,b,o),w,w,300/w) for y,q in yy]
LIST=[(n,P[n],full(P[n])) for n in('站','抬臂侧90','抬臂前90','抬臂上90','上举过头','坐','蹲','单腿抬')]
LIST+=[(n,P[n],near('farmL',.34)(P[n])) for n in('肘45','肘90','肘130')]+[(n,P[n],near('shinL',.36)(P[n])) for n in('膝45','膝90','膝120')]+[(n,P[n],near('handL',.24,yy=((0,0),(90,0),(180,0)))(P[n])) for n in('腕下60','腕上60')]
LIST+=[(n,h,near('md1L',.15,yy=((0,0),(90,0),(0,-80)))(h)) for n,h in(('握拳',FIST),('捏合',PIN),('张手',OPEN))]+[('踮脚',P['踮脚'],near('footL',.30,(0,-.03,-.02))(P['踮脚']))]+[(n,P[n],near('neck',.46,(0,0,.09))(P[n])) for n in('转头60','低头')]
def pack_rows(R,W=2900):
    rows=[];cur=[];w=0
    for r in R:
        n=sum(Image.open(f).width+4 for f,_ in r)
        if w+n>W and cur: rows.append(cur); cur=[]; w=0
        cur=cur+r; w+=n
    return rows+[cur]
if __name__=='__main__':
    A=[mk(n,p,'gray',v) for n,p,v in LIST]; B_=[mk(n,p,'toon',v) for n,p,v in LIST]; C=[mk(n,p,'wire',v,cloth=False) for n,p,v in LIST]
    sit=P['坐']; hc=at(sit,'thighL'); sv=[(y,q,(0,hc[1]-.12,hc[2]-.02),.62,.62,560) for y,q in((90,0),(0,0),(-35,10),(145,8),(35,-25))]; D=[mk('坐',sit,st,sv,cloth=st!='wire',tag='近') for st in('gray','toon','wire')]; lg=both(leg(90,90)); D+=[mk('坐（手臂垂开）',{**both(arm(a=60)),**lg},st,sv[:3]+[(180,0,sv[0][2],.62,.62,560),(90,0,(0,hc[1]-.02,hc[2]+.05),.34,.34,1020)],cloth=st!='wire',tag='近2') for st in('gray','wire')]
    # 原图手势
    SW=['th','ix','md','rg','lt']; ref=MD+'/../assets/ref/'
    g02=both({**arm(a=26,f=30,t=-20,e=118,ft=-30,wf=10),**grip('捏信封')}); g02.update(right({**arm(a=10,f=34,t=30,e=62,ft=55,wf=30),**grip('搭箱沿')}))      # 原图在画面左边的手是她的右手，这里先摆在左边，出图再镜像
    g03=both({**arm(a=48,f=18,t=0,e=112,ft=40,wf=-12),**OPEN}); g03.update(right({**arm(a=16,f=2,e=14,ft=0),**grip('握钥匙')})); g04=both({**arm(a=16,f=72,e=22,ft=10,wf=18),**grip('搭箱沿')}); g04.update(spine=rot(X,22),chest=rot(X,14),neck=rot(X,-6),hips=rot(X,14))
    G=[mk('手势02',g02,'toon',[(0,2,(0,-.1,1.22),.80,.72,760),(0,2,at(g02,'md1L'),.24,.24,1100),(0,2,at(g02,'md1R'),.24,.24,1100)]),mk('手势03',g03,'toon',[(180,3,(0,0,.98),.80,1.30,420),(180,3,at(g03,'md1L'),.24,.24,1100),(180,3,at(g03,'md1R'),.24,.24,1100)]),mk('手势04',g04,'toon',[(-40,6,(0,-.15,.98),.95,1.20,455),(-40,6,at(g04,'md1L'),.24,.24,1100),(-40,6,at(g04,'md1R'),.24,.24,1100)])]
    render(J); sheet(pack_rows([x for ab in zip(A,B_) for x in ab]),O+'绑定_姿势总表.png'); sheet(pack_rows(C),O+'绑定_线框.png'); sheet(D,O+'坐姿_多角度.png')
    rf=[]; 
    for n,cr in(('02_box_letter.png',None),('03_door_key.webp',None),('04_git_box.png',None)): i=Image.open(ref+n).convert('RGB'); rf.append(i.resize((round(i.width*547/i.height),547)))
    rows=[]
    for i,g in zip(rf,G): rows.append([(i,'原图')]+[(Image.open(f).convert('RGB').transpose(Image.FLIP_LEFT_RIGHT) if n0=='手势02' else Image.open(f).convert('RGB'),t) for (f,t),n0 in zip(g,[g[0][1][:4]]*3)])
    sheet(rows,O+'手势_对照原图.png')
