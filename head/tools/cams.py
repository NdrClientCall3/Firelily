# 8 个参考头的相机：yaw 头转向图右的角度（从她右侧看），pitch 俯为正；u0,v0 = 模型原点(下巴底高度、x=0,f=0)在图中的位置
import json,os
W,H=400,600
class _C(dict):
    def __missing__(s,k):      # 'y30_25' = 偏转 30 俯 25，头居中，用于转圈
        from math import sin,cos,radians
        y,p=[float(t) for t in k[1:].split('_')]; t,q=radians(y),radians(p); f,Z=30,165
        c=dict(img='',yaw=y,pitch=p,scale=.86,box=(0,0)); c['u0']=200-.86*f*sin(t); c['v0']=300+.86*(Z*cos(q)-f*cos(t)*sin(q)); return c
CAM=_C({
 'q0':dict(img='A_四视图.jpg',yaw=0,pitch=0,scale=1,u0=207.5,v0=600),
 'q1':dict(img='A_四视图.jpg',yaw=23.5,pitch=0,scale=1,u0=588,v0=600),
 'q2':dict(img='A_四视图.jpg',yaw=33,pitch=0,scale=1,u0=975,v0=600),
 'q3':dict(img='A_四视图.jpg',yaw=90,pitch=0,scale=1,u0=1345,v0=600),
 'p0':dict(img='A_俯仰.jpg',yaw=0,pitch=15,scale=1,u0=207.5,v0=605),
 'p1':dict(img='A_俯仰.jpg',yaw=25,pitch=12,scale=1,u0=588,v0=605),
 'p2':dict(img='A_俯仰.jpg',yaw=0,pitch=-15,scale=1,u0=990,v0=600),
 'p3':dict(img='A_俯仰.jpg',yaw=108,pitch=0,scale=1,u0=1345,v0=600)})
CX=[207,597,987,1389]
for i,k in enumerate(CAM): CAM[k]['box']=(CX[i%4]-200,150)
f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cams.json')
if os.path.exists(f):
    for k,v in json.load(open(f)).items(): CAM[k].update(v)
g=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cams_ref.json')
if os.path.exists(g):
    R=json.load(open(g)); K=dict(r05=((182,268,412,384),5,dict(g_left=1.)),r02=((286,147,424,200),9,{}),r01=((78,133,178,175),12,{}))      # 特写框、倍数、视线
    K2=dict(r05=((95,65,685,530),2,dict(g_left=1.)),r02=((235,30,500,290),4.4,{}),r01=((36,50,218,214),6.4,{}))
    for k,v in R.items():
        for n,(b,s,gz) in ((k,K[k]),(k+'h',K2[k])): CAM[n]=dict(v,box=b[:2],wh=(b[2]-b[0],b[3]-b[1]),k=s,gaze=gz)
CAM['zm']=dict(CAM['q0'],box=(172,515),wh=(70,45),k=12); CAM['ze']=dict(CAM['q0'],box=(235,385),wh=(120,95),k=9); CAM['zs']=dict(CAM['q3'],box=(1440,380),wh=(150,180),k=6)
for k,g_ in dict(gl=dict(g_left=1.),gr=dict(g_right=1.),gu=dict(g_up=1.,g_left=.6),gd=dict(g_down=1.,g_right=.6)).items():
    CAM[k]=dict(CAM['q0'],box=(60,380),wh=(300,110),k=3,gaze=g_); CAM[k+'q']=dict(CAM['q2'],box=(920,380),wh=(260,110),k=3,gaze=g_)
def _z(n,b,x0,y0,w,h,k,**g): CAM[n]=dict(CAM[b],box=(x0,y0),wh=(w,h),k=k,gaze=g)
_z('zear','q3',1310,395,100,130,6); _z('zear1','q1',412,395,100,130,6); _z('zjaw','q1',470,490,110,130,6); _z('zjaw2','q2',870,490,110,130,6); _z('zjaw0','q0',330-200,560,160,80,5)

for _k in ('e_open','e_quarter','e_closed','e_smile'):
    CAM['f_'+_k]=dict(CAM['q0'],box=(38,340),wh=(340,190),k=2,gaze={_k:1.}); CAM['h_'+_k]=dict(CAM['y35_0'],box=(35,195),wh=(330,190),k=2,gaze={_k:1.})
CAM['f_0']=dict(CAM['f_e_open'],gaze={}); CAM['h_0']=dict(CAM['h_e_open'],gaze={})
for _t in (25,50,75):
    CAM['f_c%d'%_t]=dict(CAM['f_e_open'],gaze=dict(e_closed=_t/100)); CAM['h_c%d'%_t]=dict(CAM['h_e_open'],gaze=dict(e_closed=_t/100)); CAM['f_s%d'%_t]=dict(CAM['f_e_open'],gaze=dict(e_smile=_t/100))

for _k in ('e_open','e_quarter','e_closed','e_smile'): CAM['ze_'+_k]=dict(CAM['q0'],box=(235,385),wh=(120,95),k=6,gaze={_k:1.})
CAM['ze_h']=dict(CAM['ze_e_open'],gaze=dict(e_closed=.5))
