import sys,numpy as np; from PIL import Image,ImageDraw; from vk import *; import gu,rou
def sheet(P,F,out,ref=True,flip=False,extra=None):
    """P 是脚局部坐标 mm"""
    s=Stage([actor(norm(pd(gu.W(P),F)))]+(extra or []),(.66,.66,.66)); d=np.degrees(gu.PHI); c=gu.W([104,3,50]); k=1/1.70
    R=Image.open('G:/Firelily_game/model3d/refs/脚/脚_提炼版.jpg').convert('RGB')
    V=[('正',d,0,c,130,440,430,(70,110,245,380),1),('内',-90+d,0,c,130,740,430,(280,110,660,380),1),('外',90+d,0,c,130,740,430,(690,110,1070,380),1),('后',180+d,0,c,130,440,430,(1110,110,1285,380),1),
       ('顶',d,90,c,225,400,740,(1350,40,1530,420),1),('底',d,-90,c,225,400,740,(70,485,245,865),1),('内前',d-42,24,c,175,620,480,(290,500,610,845),1),('外前',d+38,24,c,175,620,480,(620,500,960,845),1),('外后',d+135,22,c,175,620,480,(1000,540,1310,840),1)]
    I=[]
    for n,y,p,cc,h,W,H,b,fl in V:
        a=Image.fromarray(s.shot(y,p,cc,h,W,H)); r=R.crop(b).transpose(0); f=min(W/r.width,H/r.height); f=f if n not in('正','后','内','外') else 430/270; r=r.resize((int(r.width*f),int(r.height*f)))
        o=Image.new('RGB',(W,H+int(430*r.height/r.width*.0)+r.height),(170,170,170)); o.paste(a,(0,0)); o.paste(r,((W-r.width)//2,H)); ImageDraw.Draw(o).text((6,6),n,fill=(120,0,0)); I.append(o)
    def row(L): 
        o=Image.new('RGB',(sum(i.width for i in L)+6*len(L),max(i.height for i in L)),(255,255,255)); x=0
        for i in L: o.paste(i,(x,0)); x+=i.width+6
        return o
    A,B,C=row(I[:4]),row(I[4:6]),row(I[6:]); 
    A.save(out+'_1.jpg',quality=90); B.save(out+'_2.jpg',quality=90); C.save(out+'_3.jpg',quality=90)
if __name__=='__main__':
    f=rou.Foot(); P,F=f.mesh(float(sys.argv[2]) if len(sys.argv)>2 else 1.); print(P.min(0).round(1),P.max(0).round(1),len(P)); sheet(P,F,'../steps/'+sys.argv[1])
