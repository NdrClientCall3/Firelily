# 第 0 步：火莉莉自己的底图（正面、侧面、手臂顶面、手）。轮廓起伏取自 B_四视图，宽度逐高度换成原图宽度。单位米。
import numpy as np, os
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator as Pc
from scipy.ndimage import gaussian_filter1d as gs
MD='G:/Firelily_game/model3d/'; OUT=MD+'body2/底图/'; S=1500; RED=(196,112,100); BG=(64,64,66)
# ---- 躯干：z, 正面半宽, 侧面前 y, 侧面后 y ----
TORSO=[(1.290,.0360,-.0600,.0250),(1.266,.0372,-.0492,.0274),(1.250,.0510,-.0540,.0345),(1.240,.0690,-.0555,.0390),(1.228,.0890,-.0570,.0430),(1.215,.1070,-.0585,.0465),
 (1.200,.1010,-.0610,.0495),(1.180,.0965,-.0670,.0535),(1.150,.0960,-.0765,.0570),(1.125,.0962,-.0840,.0578),(1.100,.0960,-.0880,.0570),(1.075,.0952,-.0885,.0540),(1.050,.0940,-.0868,.0500),(1.025,.0912,-.0830,.0454),
 (1.000,.0880,-.0785,.0410),(.975,.0852,-.0742,.0368),(.950,.0840,-.0720,.0342),(.925,.0850,-.0723,.0343),(.900,.0884,-.0742,.0370),(.875,.0942,-.0765,.0420),(.850,.1010,-.0780,.0485),(.825,.1082,-.0785,.0560),(.800,.1150,-.0780,.0622),(.780,.1190,-.0765,.0658),(.760,.1215,-.0748,.0670),(.740,.1226,-.0742,.0658),(.720,.1225,-.0742,.0620)]
CROTCH=.712
# ---- 单腿：z, 宽（毫米，原图）, 内侧 x（毫米） ----
LEG=[(.710,121,2),(.660,113,9.5),(.620,105,13),(.58,98,14),(.54,92,14.5),(.50,86,15),(.47,82,15),(.43,83,16.5),(.40,84,19.5),(.37,87,22),(.34,86,23.5),(.31,82,24.8),(.28,74,28.8),(.25,66,33.4),(.22,58,37),(.20,54,38.5),(.15,49,40.5),(.10,48,41)]
# 侧面：B_四视图同高度的 (正面宽, 侧面厚, 侧面中心像素)，厚度 = B厚 × 原图宽/B宽
BLEG=[(.58,116,132,993),(.54,107,121,993),(.50,100,108,995.5),(.47,98,103,996.5),(.43,91,105,1000),(.40,88,103,1006),(.37,92,102,1010.5),(.34,94,102,1013),(.31,93,98,1014.5),(.28,85,93,1014),(.25,77,87,1013.5),(.22,69,77,1013),(.20,64,72,1012.5),(.15,57,67,1012),(.10,58,71,1010)]
w=dict((z,a) for z,a,_ in LEG); LEGS=[(.710,-.0745,.0590),(.660,-.0742,.0495),(.620,-.0710,.0450)]+[((z),(c-997)*1.707e-3-.005-d*w[z]/b/2e3,(c-997)*1.707e-3-.005+d*w[z]/b/2e3) for z,b,d,c in BLEG]
# ---- 手臂：离肩关节 s（毫米）, 上下厚（正面看）, 前后宽（顶面看） ----
ARM=[(0,66,70),(60,59,60),(130,53,54),(200,52,52),(245,52,50),(290,54,56),(330,48,51),(380,40,43),(430,32,37),(460,29,35)]
SH=(.108,1.183); AY=-.004; ALEN=.460; ADEG=32
HAND=135.; HMM=HAND/303
pc=lambda T,k:Pc(np.array([r[0] for r in T][::-1] if T[0][0]>T[-1][0] else [r[0] for r in T]),np.array([r[k] for r in T][::-1] if T[0][0]>T[-1][0] else [r[k] for r in T]))
torso_w=pc(TORSO,1); torso_f=pc(TORSO,2); torso_b=pc(TORSO,3); leg_w=pc(LEG,1); leg_i=pc(LEG,2); leg_f=pc(LEGS,1); leg_b=pc(LEGS,2); arm_v=pc(ARM,1); arm_h=pc(ARM,2)
def smooth(fn,a,b,sg=8):
    z=np.linspace(a,b,int((b-a)*1000)+1); v=gs(fn(z),sg,mode='nearest'); return lambda q:np.interp(q,z,v)
leg_w,leg_i=smooth(leg_w,.10,.71),smooth(leg_i,.10,.71); torso_w=smooth(torso_w,.72,1.29,7); arm_v,arm_h=[(lambda f:(lambda q:f(np.asarray(q)/1e3)))(smooth((lambda g:lambda q:g(q*1e3))(a),0,.46,10)) for a in(arm_v,arm_h)]
def width_front(z): return 2*torso_w(z) if z>=.72 else (leg_i(z)+leg_w(z))*2e-3
def tube(p,d,wf,s0,s1):
    """沿直线的一段手臂轮廓"""
    s=np.linspace(s0,s1,120); r=wf(s)/2e3; n=np.array([-d[1],d[0]]); c=np.array(p)+np.outer(s/1e3,d)
    return np.r_[c+n*r[:,None],(c-n*r[:,None])[::-1]]
def handmask(k):
    """手.jpg 的一格：0 手背 2 侧面；返回掩膜和(指尖行,腕行)"""
    A=np.asarray(Image.open(MD+'refs/身体/手.jpg').convert('RGB')).astype(int); bx=[(60,20,320,424),None,(900,20,1090,424)][k]; a=A[bx[1]:bx[3],bx[0]:bx[2]]; b=np.median(A[:15],axis=(0,1)); from scipy import ndimage as nd
    m=np.abs(a-b).max(2)>9; m=nd.binary_closing(m,iterations=2); L,n=nd.label(m); m=L==1+np.argmax(nd.sum(m,L,range(1,n+1))); m=nd.binary_fill_holes(m)
    if k==2:
        for r in m[290:]:                                                                  # 腕部中间和背景同灰，左右边之间补满
            j=np.where(r)[0]
            if len(j): r[j[0]:j[-1]+1]=True
    m=nd.binary_erosion(m,iterations=2)                                                 # 原图手指比手.jpg 细，每边收 0.9 毫米
    return m
class Canvas:
    """世界平面坐标 (u 横, v 竖) 的画布"""
    def __init__(s,u0,u1,v0,v1): s.b=(u0,u1,v0,v1); s.im=Image.new('RGB',(round((u1-u0)*S),round((v1-v0)*S)),BG); s.d=ImageDraw.Draw(s.im)
    def px(s,q): q=np.asarray(q,float); return [((a-s.b[0])*S,(s.b[3]-b)*S) for a,b in q]
    def poly(s,q,c=RED): s.d.polygon(s.px(q),fill=c)
    def save(s,n): s.im.save(OUT+n)
FB=(-.76,.76,-.02,1.62); SB=(-.36,.36,-.02,1.62); TB=(-.10,.76,-.20,.20)
def foot_front(sx): 
    z=np.array([.10,.075,.048,.02,.0]); i=np.array([41,40,38,33,32])/1e3; o=np.array([89,90,94,104,105])/1e3; return np.r_[np.c_[i,z],np.c_[o,z][::-1]]*[sx,1]
def make():
    os.makedirs(OUT,exist_ok=True); C=Canvas(*FB); z=np.linspace(.712,1.29,400); zl=np.linspace(.10,.712,400)
    C.poly(np.r_[np.c_[-torso_w(z),z],np.c_[torso_w(z),z][::-1]])
    for s in(1,-1): C.poly(np.r_[np.c_[s*leg_i(zl)/1e3,zl],np.c_[s*(leg_i(zl)+leg_w(zl))/1e3,zl][::-1]]); C.poly(foot_front(s))
    # 画面右 = 她左边 +X：平伸；画面左：A 字
    C.poly(tube((SH[0]-.012,SH[1]),(1,0),lambda s:arm_v(np.maximum(s-12,0)),0,ALEN*1e3+12))
    a=np.radians(ADEG); d=np.array([-np.sin(a),-np.cos(a)]); C.poly(tube((-SH[0],SH[1]),d,arm_v,0,ALEN*1e3)); r=.033; t=np.linspace(0,2*np.pi,60); C.poly(np.c_[-SH[0]+r*np.cos(t),SH[1]+r*np.sin(t)])
    hb,hs=handmask(0),handmask(2)
    def paste(cv,m,wristrow,origin,ang,flip,kw=1.):
        k=HMM*S/1e3; h=m[:wristrow]; im=Image.fromarray((h*255).astype(np.uint8)); im=im.resize((max(1,round(im.width*k*kw)),round(im.height*k)),1)
        if flip: im=im.transpose(0)
        cx=np.where(np.asarray(im)[-2]>127)[0].mean(); q=Image.new('L',(900,900)); q.paste(im,(round(450-cx),450-im.height)); q=q.rotate(ang,3,center=(450,450)); u,v=cv.px([origin])[0]; cv.im.paste(Image.new('RGB',q.size,RED),(round(u-450),round(v-450)),q)
    paste(C,hs,318,(SH[0]+ALEN,SH[1]),-90,False); e=np.array([-SH[0],SH[1]])+d*ALEN; paste(C,hs,318,tuple(e),180-ADEG,False); C.save('正面.png')
    C=Canvas(*SB); z=np.linspace(.66,1.29,400); zl=np.linspace(.10,.66,400)
    zz=np.linspace(.10,1.29,1191); T=[r for r in LEGS if r[0]<=.66]; Z=np.array([r[0] for r in T]+[r[0] for r in TORSO if r[0]>=.75]); o=np.argsort(Z); g=lambda k,j:gs(Pc(Z[o],np.array([r[k] for r in T]+[r[j] for r in TORSO if r[0]>=.75])[o])(zz),9,mode='nearest'); f,b=g(1,2),g(2,3)
    np.savez(MD+'body2/底图/侧面轮廓.npz',z=zz,f=f,b=b); C.poly(np.r_[np.c_[f,zz],np.c_[b,zz][::-1]])
    C.poly([(-.0105,.10),(-.030,.075),(-.072,.048),(-.118,.022),(-.124,.010),(-.118,0),(.058,0),(.066,.012),(.063,.040),(.054,.075),(float(leg_b(.10)),.10)])
    t=np.linspace(0,2*np.pi,60); C.poly(np.c_[AY+.035*np.cos(t),SH[1]+.033*np.sin(t)],(168,86,78)); C.save('侧面.png')
    C=Canvas(*TB); C.poly(tube((SH[0]-.012,AY),(1,0),lambda s:arm_h(np.maximum(s-12,0)),0,ALEN*1e3+12)); paste(C,hb,318,(SH[0]+ALEN,AY),-90,True,.92); C.save('手臂顶面.png')
    for n,k in(('手_顶面.png',0),('手_侧面.png',2)):
        m=handmask(k); im=Image.fromarray(np.where(m[...,None],np.uint8(RED),np.uint8(BG)).astype(np.uint8)); f=HMM*S*2/1e3; im.resize((round(im.width*f),round(im.height*f)),3).save(OUT+n)
if __name__=='__main__':
    make()
    a=Image.open(OUT+'正面.png'); b=Image.open(OUT+'侧面.png'); c=Image.open(OUT+'手臂顶面.png'); o=Image.new('RGB',(a.width+b.width,a.height+c.height),BG); o.paste(a,(0,0)); o.paste(b,(a.width,0)); o.paste(c,(FB[1]>0 and round((TB[0]-FB[0])*S),a.height)); x=o.width-700
    for n in('手_顶面.png','手_侧面.png'): h=Image.open(OUT+n); o.paste(h,(x,a.height)); x+=h.width+10
    o.resize((o.width//2,o.height//2),1).save(MD+'body2/tmp_a/base.png')
