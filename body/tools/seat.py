# 坐姿检查：python tools/seat.py data → 姿势数据、灰模视角、截面面积；python tools/seat.py sheet → out/坐姿_检查.png
import sys,json,numpy as np; sys.path.insert(0,'tools'); from pose import *; import corrective as C
X,Y,Z=np.eye(3); ANG=[0,30,60,90,110]; KN={0:0,30:30,60:60,90:90,110:100}
def pose(h,two=True,arms=False):
    p={'thighL':(-X,h),'shinL':(X,KN.get(h,h))}
    if two: p.update({'thighR':(-X,h),'shinR':(X,KN.get(h,h))})
    if arms: t=np.array([.46,0,-.888]); p.update(mirror({'uarmL':[(np.cross(t,-Y),22),(-Y,-8)],'farmL':(np.cross(t,-Y),38),'handL':(-np.cross(D,Nn),-14)}))
    return p
VS=[('正侧',90,0),('背侧',140,12),('半侧',35,10),('正面',0,0),('背面',180,0)]; W=.86; H_=1.10; CZ=1.08; CY=-.13; SEAT=None
def section(P):                                                  # 过髋关节附近的前后剖面：前面第 4 列、后面第 10 列，从裤腰到裤口
    SH,SL=R['SHR'],R['SLR']; f=[P[r[4],1:] for r in SH[3:]]+[P[r[3],1:] for r in SL[:4]]; b=[P[r[10],1:] for r in SH[3:]]+[P[r[9],1:] for r in SL[:4]]; q=np.array(f+b[::-1]); a=q[:,0]; z=q[:,1]; return abs(np.dot(a,np.roll(z,-1))-np.dot(z,np.roll(a,-1)))/2*1e4
if sys.argv[1]=='data':
    d=np.load(H+'tmp/final.npz'); o=dict(F=R['F'],part=R['part'],mat=R['mat']); V=[]; h=np.load(H+'tmp/head.npz'); o['HF']=h['F']; info={}
    for a in ANG+[45]:
        p=pose(a); Q=C.corr('',p,lbs(p)); info[a]=dict(area=section(Q)); SH=R['SHR']; J=R['head'][BN.index('thighL')]
        sel=np.isin(np.arange(len(Q)),np.unique(R['F'][R['part']==2])); info[a].update(back=float(Q[sel,1].max()),waist=float(Q[SH[2][11],1]),low=float(Q[sel,2].min()),hz=float(J[2]))
        if a in ANG: o[f'P_g{a}']=Q; o[f'H_g{a}']=h['P']; V.append(dict(pose=f'g{a}',yaw=90,pit=0,c=[0,CY,.80],wh=[.80,1.00],pp=600,out=f'tmp/st_g{a}.png'))
    ps=pose(90,arms=True); o['P_sit']=C.corr('',ps,lbs(ps)); o['H_sit']=h['P']
    for i,(n,y,pt) in enumerate(VS): V.append(dict(pose='sit',yaw=y,pit=pt,c=[0,CY,CZ],wh=[W,H_],pp=600,out=f'tmp/st_s{i}.png'))
    np.savez(H+'tmp/seat.npz',**o); json.dump(V,open('tmp/seat.json','w')); json.dump(info,open('tmp/seat_info.json','w'))
    v=C.auto(ps); P1=d['P1']+sum(w*d['K1_'+k] for k,w in v.items()); M=mats(ps); f=lambda A,Wt,w: np.einsum('vb,bij,vj->vi',Wt,M,np.c_[A,np.full(len(A),w)])[:,:3]
    pn=f(d['PN1'],d['W1'],0); pn/=np.linalg.norm(pn,axis=1,keepdims=True)+1e-9; np.savez(H+'tmp/seat_toon.npz',P=f(P1,d['W1'],1),PN=pn,ON=f(d['ON1'],d['W1'],0),K=f(d['Pk'],d['Wk'],1))
    a0=info[0]['area']; print('髋角  剖面积cm2  和站立比  腰后y  最后y  后弧mm  髋到坐面mm')
    for a in(0,30,45,60,90,110): q=info[a]; print('%4d %9.1f %+8.1f%% %7.1f %6.1f %6.1f %9s'%(a,q['area'],(q['area']/a0-1)*100,q['waist']*1e3,q['back']*1e3,(q['back']-q['waist'])*1e3,'%.1f'%((q['hz']-q['low'])*1e3) if a==90 else '-'))
else:
    from PIL import Image,ImageDraw,ImageFont
    F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24); info={int(k):v for k,v in json.load(open('tmp/seat_info.json')).items()}; low=info[90]['low']; w,h=516,660; O=Image.new('RGB',(5*w,3*(h+36)),(250,250,250)); d=ImageDraw.Draw(O); PP=600
    for i,(n,y,pt) in enumerate(VS):
        for r,s in enumerate(('st_s','sttoon_')):
            im=Image.open(f'tmp/{s}{i}.png').convert('RGB').resize((w,h),3)
            q=ImageDraw.Draw(im)
            if pt==0: yy=h/2-(low-CZ)*PP; q.line([(0,yy),(w,yy)],fill=(220,60,50),width=2); q.text((6,yy+4),'坐面',(220,60,50),F)
            O.paste(im,(i*w,r*(h+36)+36)); d.text((i*w+6,r*(h+36)+3),('灰模 ' if r==0 else '上色 ')+n,(0,0,0),F)
    a0=info[0]['area']
    for i,a in enumerate(ANG): im=Image.open(f'tmp/st_g{a}.png').convert('RGB'); im=im.resize((int(im.width*h/im.height),h),3); O.paste(im,(i*w,2*(h+36)+36)); d.text((i*w+6,2*(h+36)+3),'髋屈 %d 度  剖面积 %+.0f%%'%(a,(info[a]['area']/a0-1)*100),(0,0,0),F)
    O.save('out/坐姿_检查.png')
