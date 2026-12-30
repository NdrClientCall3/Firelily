# 头发用的视角表（参考像素坐标）
import json,os
S=0.29/428; ZC=1.295
D=os.path.dirname(os.path.abspath(__file__))
RF=D+'/../../refs/头发/'; RO=D+'/../../../assets/ref/'
k_=.72
CAM={
 'h0':dict(img=RF+'H_四视图.jpg',yaw=0,pitch=0,scale=k_,u0=211.5,v0=567.5,box=(10,205),wh=(400,420)),
 'h1':dict(img=RF+'H_四视图.jpg',yaw=29,pitch=0,scale=k_,u0=619,v0=567.5,box=(415,205),wh=(400,420)),
 'h2':dict(img=RF+'H_四视图.jpg',yaw=90,pitch=0,scale=k_,u0=992,v0=567.5,box=(810,205),wh=(400,420)),
 'h3':dict(img=RF+'H_四视图.jpg',yaw=180,pitch=0,scale=k_,u0=1386.5,v0=567.5,box=(1185,205),wh=(400,420)),
}
for i in range(4): CAM['s%d'%i]=dict(CAM['h%d'%i],img=RF+'H_拆分.jpg')
CAM.update({
 't0':dict(img=RF+'H_拆分_头顶俯仰.jpg',yaw=0,pitch=55,scale=k_,u0=212,v0=560,box=(10,250),wh=(400,420)),
 't1':dict(img=RF+'H_拆分_头顶俯仰.jpg',yaw=0,pitch=12,scale=k_,u0=609,v0=580,box=(409,205),wh=(400,420)),
 't2':dict(img=RF+'H_拆分_头顶俯仰.jpg',yaw=-110,pitch=0,scale=k_,u0=1010,v0=567.5,box=(810,205),wh=(400,420)),
 't3':dict(img=RF+'H_拆分_头顶俯仰.jpg',yaw=-32,pitch=-10,scale=k_,u0=1400,v0=560,box=(1195,205),wh=(400,420)),
})
R=json.load(open(D+'/cams_ref.json'))
R['r05']['box']=(70,50); R['r05']['wh']=(640,500)
R['r02']['box']=(235,25); R['r02']['wh']=(270,255)
R['r01']['box']=(36,50); R['r01']['wh']=(182,170)
for k,v in R.items(): CAM[k]=dict(v,img=RO+v['img'])
CAM['r04']=dict(img=RO+'04_git_box.png',yaw=30,pitch=8,roll=0,scale=.225,u0=86,v0=98,box=(30,5),wh=(110,110))
CAM['r03']=dict(img=RO+'03_door_key.webp',yaw=170,pitch=0,roll=0,scale=.2,u0=500,v0=385,box=(440,280),wh=(115,125))
f=D+'/cams_h.json'
if os.path.exists(f):
    for k,v in json.load(open(f)).items(): CAM[k].update(v)
def turn(y,p,w=480,h=460,s=.72):
    from math import sin,cos,radians
    t,q=radians(y),radians(p); f_,Z=0,205
    return dict(img='',yaw=y,pitch=p,scale=s,box=(0,0),wh=(w,h),u0=w/2,v0=h/2+s*Z*cos(q))
def get(v):
    if v[0]=='e': y,p_=[float(t) for t in v[1:].split('_')]; return dict(turn(y,p_),box=(120,195),wh=(260,230))      # 耳后近景
    if v=='n0': return turn(0,28,600,480)
    if v=='n90': return dict(turn(90,0,600,480),roll=28,u0=235,v0=395)
    if v[0]=='w': return turn(float(v[1:]),0,600,480)
    if v[0]=='y': y,p=[float(t) for t in v[1:].split('_')]; return turn(y,p)
    return CAM[v]
CAM['zt']=dict(CAM['r01'],box=(95,55),wh=(70,45),yaw=0,pitch=20)
CAM['zs']=dict(turn(60,10),box=(150,60),wh=(200,200)); CAM['zb']=dict(CAM['r01'],box=(70,70),wh=(60,60))
CAM['zg']=dict(turn(20,25),box=(30,190),wh=(90,110)); CAM['zc']=dict(turn(0,0),box=(130,10),wh=(160,70))
