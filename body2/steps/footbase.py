# 脚的底图：正、侧（内侧轮廓，带足弓）、顶。脚的局部坐标（毫米）：u 往外侧为正，f 从脚跟最后往前，z 高
import numpy as np, math; from PIL import Image,ImageDraw; from scipy.interpolate import splprep,splev,PchipInterpolator as Pc
OUT='G:/Firelily_game/model3d/body2/底图/'; S=5000; RED=(196,112,100); BG=(64,64,66); TH=math.radians(7); C=(65.,19.)
def W(u,f): u,f=np.asarray(u,float),np.asarray(f,float); return np.stack([C[0]+u*math.cos(TH)+(f-43)*math.sin(TH),C[1]+u*math.sin(TH)-(f-43)*math.cos(TH)],-1)/1e3
#  趾: 趾尖 u,f  趾根 u,f  最宽
TOE=[(-20.5,198,-22,157,23.5),(-2,195.5,-3.5,161,14.5),(11,188,9.5,157,13.6),(23,178.5,21.5,150,13.0),(32.0,167,31.5,142,12.6)]
SOLE=[(0,0),(-14,5),(-22,22),(-22.5,45),(-21,75),(-23,100),(-30,125),(-34,142),(-33,158),(30,152),(37.5,135),(37,115),(31.5,85),(27,55),(23.5,25),(14,5)]
SIDE_TOP=[(72,100),(80,90),(90,80),(107,66),(126,51),(143,39.5),(157,30),(168,25.5),(178,23.5),(187,20),(194,14),(198,8),(196.5,2)]
SIDE_BOT=[(188,0),(174,1),(163,4),(152,1),(138,0),(125,3),(108,10),(88,14),(70,10.5),(54,2.5),(42,0),(18,0),(7,4)]
SIDE_BACK=[(1.5,14),(0,26),(2,42),(7,60),(11.5,78),(13.5,100)]
def closed(q,n=400): q=np.array(q,float); q=np.r_[q,q[:1]]; t,_=splprep(q.T,s=0,per=True,k=3); return np.stack(splev(np.linspace(0,1,n),t),1)
def canvas(b): im=Image.new('RGB',(round((b[1]-b[0])*S),round((b[3]-b[2])*S)),BG); return im,ImageDraw.Draw(im),lambda q:[((a-b[0])*S,(b[3]-c)*S) for a,c in np.asarray(q)]
FB=(.015,.125,-.012,.150); SB=(-.150,.080,-.012,.150); TB=(.015,.125,-.150,.080)
if __name__=='__main__':
    im,d,px=canvas(TB); q=closed(SOLE); d.polygon(px(W(q[:,0],q[:,1])),fill=RED)                    # 顶面
    for tu,tf,ru,rf,w in TOE:
        a=np.array([ru,rf-6.]); b=np.array([tu,tf]); L=np.linalg.norm(b-a); e=(b-a)/L; n=np.array([e[1],-e[0]]); s=np.linspace(0,1,60); h=w/2*Pc([0,.30,.62,.85,.95,1],[.92,.92,1.,.80,.50,0])(s); m=a+np.outer(s*L,e); q=np.r_[m+n*h[:,None],(m-n*h[:,None])[::-1]]; d.polygon(px(W(q[:,0],q[:,1])),fill=RED)
    im.save(OUT+'脚_顶.png')
    im,d,px=canvas(SB); q=np.array(SIDE_TOP+SIDE_BOT+SIDE_BACK,float); t,_=splprep(q.T,s=6); q=np.stack(splev(np.linspace(0,1,500),t),1); q=np.r_[q,[[14,150],[72,150]]]; y=C[1]-(q[:,0]-43)*math.cos(TH); d.polygon(px(np.c_[y,q[:,1]]/1e3),fill=RED); im.save(OUT+'脚_侧.png')
    im,d,px=canvas(FB)                                                                     # 正面：内踝高外踝低
    I=[(150,41.5),(120,41),(100,41),(84,39.5),(68,37.5),(56,39),(40,40),(25,40),(12,38.5),(3,40),(0,44)]; O=[(0,103),(4,111),(12,112.5),(22,109),(34,102),(46,96.5),(57,93.5),(68,91.5),(84,89.5),(100,89),(120,88.5),(150,88.5)]
    q=np.array([(x,z) for z,x in I]+[(x,z) for z,x in O],float); d.polygon(px(q/1e3),fill=RED); im.save(OUT+'脚_正.png')
    o=Image.new('RGB',(550+1150+550+20,1150),BG); x=0
    for n in('脚_正.png','脚_侧.png','脚_顶.png'): i=Image.open(OUT+n); o.paste(i,(x,0)); x+=i.width+10
    o.save('G:/Firelily_game/model3d/body2/tmp_a/footbase.png')
