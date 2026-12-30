# 拼对照图：compose.py 步号 "教程秒:自己的图名[:底图]" ... -- 额外行的图名...   底图 f 正 s 侧 t 顶
import sys,json,glob,os; from PIL import Image,ImageDraw,ImageFont,ImageFilter
MD='G:/Firelily_game/model3d/'; T=MD+'body2/tmp_a/'; D=MD+'study/身体/主线/'
F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20); BASE={'f':('正面.png',(-.76,1.62)),'s':('侧面.png',(-.36,1.62)),'t':('手臂顶面.png',(-.10,.20)),'F':('脚_正.png',(.015,.150)),'S':('脚_侧.png',(-.150,.150)),'T':('脚_顶.png',(.015,.080))}; S=1500; BG=(64,64,66)
YT={}
for _f,_t,_c in(('YT手_1_掌块_0345-0705.jpg','345 353 363 377 385 398 406 415 425 472 482 494 505 515 528 543 555 565 577 588 600 622 632 640 665 674 680 686 692 698 705',6),('YT手_2_手指甲和接合_0717-1034.jpg','717 727 734 741 752 760 768 778 785 792 800 808 816 824 835 842 850 860 870 880 890 900 908 918 930 940 948 965 975 985 995 1003 1012 1018 1024 1034',6),('脚_0_成品分析_0063-0297.jpg',' '.join(str(10000+int(q)) for q in '67 76 84 95 103 111 118 126 137 145 153 161 170 177 185 193 200 209 217 225 231 240 248 258 266 275 282 289 298'.split()),6),('脚_1_脚掌_0302-0600.jpg',' '.join(str(10000+int(q)) for q in '307 316 324 327 335 342 351 359 367 375 384 393 401 410 414 423 431 439 447 452 459 466 475 478 485 494 502 514 519 526 534 542 553 561 565 568 572 581 590 597'.split()),6),('脚_2_脚趾和指甲_0603-0920.jpg',' '.join(str(10000+int(q)) for q in '608 613 620 625 632 641 650 657 664 671 683 688 695 703 714 719 726 731 738 746 755 764 767 775 783 791 801 808 812 820 829 837 851 859 868 876 885 891 898 905 915 917 925'.split()),6),('YT手_3_指节和调形_1046-1358.jpg','1046 1058 1066 1076 1083 1096 1112 1126 1136 1145 1155 1162 1300 1310 1322 1333 1345 1358',6)):
    for _i,_s in enumerate(_t.split()): YT[int(_s)]=(_f,_i)
def cell(t):
    if t<=-20000: i={1732:16,1774:17,1816:18,1858:19,1942:21,1984:22,2068:24}[-t-20000]; I=Image.open(MD+'study/身体/A_1060-2070.jpg'); w,h=I.width/5,I.height/5; return I.crop((int(i%5*w),int(i//5*h)+6,int(i%5*w+w*.82),int((i//5+1)*h)-14))
    if t<0: f,i=YT[-t]; return Image.open(MD+'study/手脚/'+f).crop((i%6*400,i//6*225+8,i%6*400+330,i//6*225+222))
    for f in sorted(glob.glob(D+'*.jpg')):
        a,b=[int(x) for x in os.path.basename(f)[3:12].split('-')]
        if a<=t<=b: I=Image.open(f); W,H=I.size; w,h=W/6,H/round(H/270); n=(t-a)//4; return I.crop((int(n%6*w),int(n//6*h)+10,int(n%6*w+w*.822),int((n//6+1)*h)-22))
def own(step,name,base=None,outline=True):
    V=json.load(open(T+step+'_views.json'))[name]; m=Image.open(T+step+'_'+name+'.png').convert('RGBA'); bg=Image.new('RGBA',m.size,BG+(255,))
    if base:
        n,(u0,v1)=BASE[base]; B=Image.open(MD+'body2/底图/'+n).convert('RGB'); yaw,pit,c,w,h,pp=V; cu,cv={'f':(c[0],c[2]),'s':(c[1],c[2]),'t':(c[0],c[1])}[base.lower()]; S=5000 if base in 'FST' else 1500
        x0,y0=(cu-w/2-u0)*S,(v1-(cv+h/2))*S; b=B.transform(m.size,Image.AFFINE,(S/pp,0,x0,0,S/pp,y0),Image.BICUBIC,fillcolor=BG); bg.paste(b,(0,0))
    bg.alpha_composite(m)
    if base and outline:
        r=b.split()[0].point(lambda q:255 if q>125 else 0); e=r.filter(ImageFilter.FIND_EDGES); bg.paste((255,190,60,255),(0,0),e)
    return bg.convert('RGB')
def fit(im,w,h): k=min(w/im.width,h/im.height); im=im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),1 if k<1 else 3); o=Image.new('RGB',(w,h),(30,30,30)); o.paste(im,((w-im.width)//2,(h-im.height)//2)); return o
def lab(im,t): d=ImageDraw.Draw(im); d.rectangle((0,0,8+11*len(t)+10*sum(ord(c)>255 for c in t),28),fill=(0,0,0)); d.text((5,1),t,font=F,fill=(255,235,90)); return im
if __name__=='__main__':
    st=sys.argv[1]; a=sys.argv[2:]; k=a.index('--') if '--' in a else len(a); pairs=[p.split(':') for p in a[:k]]; ex=[p.split(':') for p in a[k+1:]]; W,H=560,336; n=max(len(pairs),1); tw=max(n*W,1680); X=[own(st,p[0],p[1] if len(p)>1 else None) for p in ex]; w=tw//max(len(ex),1); EH=min(1000,max([int(x.height*w/x.width) for x in X] or [0])); o=Image.new('RGB',(tw,2*H+EH),(30,30,30))
    for i,p in enumerate(pairs):
        o.paste(lab(fit(cell(int(p[0])),W,H),('教程 %s 秒'%p[0]).replace('教程 -2','B 站版 ').replace('教程 -10','脚教程 ').replace('教程 -','YT手 ')),(i*W,0)); o.paste(lab(fit(own(st,p[1],p[2] if len(p)>2 else None),W,H),'我 '+p[1]),(i*W,H))
    for i,p in enumerate(ex): o.paste(lab(fit(X[i],w,EH),('底图 ' if len(p)>1 else '')+p[0]),(i*w,2*H))
    o.save(MD+'body2/steps/%s_对照.png'%st); print(o.size)
