# 原图三个手势并排：02 捏信封（图左的手）、02 搭箱沿（图右的手）、01 扒箱沿
import sys,json,os,numpy as np; sys.path.insert(0,'tools'); from pose import *; import handpose as H, corrective as C
from PIL import Image,ImageOps,ImageDraw,ImageFont
nz=lambda v:np.array(v)/np.linalg.norm(v); O=hd[0]
def ax(R_,U,B0):                                                # 给画面右、上的大概方向和朝镜头的一侧
    B=nz(B0); U=nz(U-B*(U@B)); return [list(map(float,np.cross(U,B))),list(map(float,U)),list(map(float,B))]
def roll(a,g): g=np.radians(g); r_,u,b=map(np.array,a); return [list(map(float,r_*np.cos(g)+u*np.sin(g))),list(map(float,u*np.cos(g)-r_*np.sin(g))),list(map(float,b))]
VW=dict(原图捏信封=(roll(ax(0,Wr*.75+D*.65,Nn*-.10+D*.55-Wr*.35),14),.050,True),原图搭箱沿=(ax(0,Nn*.80-D*.30+Wr*.45,Nn*.50+D*.55-Wr*.52),.058,False),原图扒箱沿=(roll(ax(0,Nn,D*.96-Nn*.22-Wr*.12),10),.085,False))
WRI=dict(原图捏信封=0,原图搭箱沿=-8,原图扒箱沿=0); wfl=-np.cross(D,Nn)
def box(n,a,p,o,T_):                                            # 箱板：正面贴着手指里侧，上沿在中节之间
    if n=='原图捏信封': return
    M=mats(p); q=lambda b,e:((M[BN.index(b)]@np.r_[R['head'][BN.index(b)]*(1-e)+R['tail'][BN.index(b)]*e,1])[:3]-T_[:3,3])@T_[:3,:3]; r_,u,b=map(np.array,a); J=[q(f+'2L',e) for f in('ix','md','rg','lt') for e in(.35,.9)]+[q(f+'3L',.8) for f in('ix','md','rg')]
    up=np.array([0,0,0.])+u; b0=min(x@b for x in J)-.0085; u0=np.mean([q(f+'2L',.42)@u for f in('ix','md','rg','lt')])-.002; c=q('md2L',.5)@r_; V=[]
    for db,du,dr in((0,0,-.2),(0,0,.2),(0,-.3,.2),(0,-.3,-.2),(-.006,0,-.2),(-.006,0,.2)): V.append(r_*(c+dr)+u*(u0+du)+b*(b0+db))
    o['H_'+n]=np.array(V); o['HF']=np.array([[0,3,2,1],[4,0,1,5]])
if sys.argv[1]=='pose':
    f=R['F']; P0=R['P']; keep=np.isin(R['part'],(4,5))&(P0[f][:,:,0].min(1)>0); o=dict(F=f[keep],part=R['part'][keep],mat=R['mat'][keep]); V=[]
    for n,(a,c,_) in VW.items():
        p=dict(H.POSE[n]); q=C.auto(p); M0=rot(wfl,WRI[n]); p['farmL']=(wfl,-WRI[n]); p['handL']=(wfl,WRI[n]); Q=lbs(p,C.shape(q)); T_=mats(p)[BN.index('handL')]; o['P_'+n]=(Q-T_[:3,3])@T_[:3,:3]; box(n,a,p,o,T_); V.append(dict(pose=n,axes=a,c=list(map(float,O+D*c-Nn*.018)),wh=[.14,.14] if n!='原图扒箱沿' else [.115,.115],pp=3600,out=f'tmp/or_{n}.png'))
    np.savez('tmp/or.npz',**o); json.dump(V,open('tmp/or.json','w',encoding='utf8'))
else:
    F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',26); a=Image.open('../../assets/ref/02_box_letter.png').convert('RGBA'); w=Image.new('RGBA',a.size,(255,255,255,255)); w.alpha_composite(a); w=w.convert('RGB'); b=Image.open('../../assets/ref/01_peek.png').convert('RGBA'); z=Image.new('RGBA',b.size,(255,255,255,255)); z.alpha_composite(b); z=z.convert('RGB')
    RF=[('原图 02 捏信封',w.crop((128,290,228,390))),('原图 02 搭箱沿',w.crop((385,418,485,518))),('原图 01 扒箱沿',z.crop((202,180,250,228)))]
    O_=Image.new('RGB',(3*510,2*548),(250,250,250)); d=ImageDraw.Draw(O_)
    for i,((t,im),(n,(_,_,fl))) in enumerate(zip(RF,VW.items())):
        m=Image.open(f'tmp/or_{n}.png').convert('RGB'); m=ImageOps.mirror(m) if fl else m; O_.paste(im.resize((500,500),3),(i*510,38)); O_.paste(m.resize((500,500),3),(i*510,548+38)); d.text((i*510+6,2),t,(0,0,0),F); d.text((i*510+6,550),'模型',(0,0,0),F)
    O_.save(sys.argv[2])
