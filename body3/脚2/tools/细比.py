# 分部位放大：上=我的，中=提炼版同比例，下=写实版/真人
import pickle,sys,numpy as np,cc,gu; from vk import *; from PIL import Image,ImageFilter
d=pickle.load(open('../steps/成.pkl','rb')); FL=d['F'].tolist(); X,G=d['P'],FL
for _ in range(3): X,G=cc.subdiv(G,X)
A=[actor(norm(pd(gu.W(X),np.array(G))))]
for V,Fn,_ in d['nails']:
    a,g=Fn.tolist(),V
    for _ in range(2): g,a=cc.subdiv(a,g)
    A.append(actor(norm(pd(gu.W(g),a),70),(.78,.78,.78)))
s=Stage(A,(.68,.68,.68)); t=np.degrees(gu.PHI); T1=Image.open('../../../refs/脚/脚_提炼版.jpg').convert('RGB'); T2=Image.open('../../../refs/脚/脚_各角度和骨骼.jpg').convert('RGB')
r1=Image.open('../参考/真人1.jpg').convert('RGB'); r2=Image.open('../参考/真人2.jpg').convert('RGB')
# 名 yaw pitch 我的中心(u,s,z) 视野高mm 宽mm | 参考框(中心px, 视野同毫米, 每毫米px) 翻转
Z=[('内_趾',-90,0,(168,0,20),58,100,(361,329),1.70,1,(r2,(20,180,250,330),1)),
('外_趾',90,0,(168,0,20),58,100,(990,327),1.70,1,(r1,(1500,240,1840,440),0)),
('正_趾',0,4,(180,3,18),50,100,(157,335),1.75,1,(r2,(20,1280,480,1640),0)),
('内_踝跟',-90,0,(48,0,52),110,110,(566,274),1.70,1,(r1,(2080,30,2480,540),1)),
('外_踝跟',90,0,(48,0,52),110,110,(785,272),1.70,1,(r1,(740,570,1080,1000),1)),
('后_跟',180,0,(20,0,50),104,90,(1196,278),1.70,1,None),
('顶_趾',0,74,(172,3,12),90,100,(1438,355),1.72,1,(r2,(1920,860,2240,1255),1)),
('底_掌',0,-90,(165,3,0),100,100,(162,560),1.62,0,(r1,(320,580,600,1100),0))]
C=[]
for n,y,p,c,h,w,rc,k,fl,ex in Z:
    W=600; H=int(W*h/w); a=Image.fromarray(s.shot(y+t,p,gu.W(np.array(c,float)),h,W*2,H*2)).resize((W,H),1); bw,bh=w*k/2,h*k/2; L=[a]
    for T in(T1,T2): q=T.crop((int(rc[0]-bw),int(rc[1]-bh),int(rc[0]+bw),int(rc[1]+bh))).resize((W,H),3); L.append(q.transpose(0) if fl else q)
    if ex: q=ex[0].crop(ex[1]); q=q.transpose(0) if ex[2] else q; f=min(W/q.width,430/q.height); L.append(q.resize((int(q.width*f),int(q.height*f)),3))
    o=Image.new('RGB',(W,sum(i.height+4 for i in L)),(255,255,255)); yy=0
    for i in L: o.paste(i,(0,yy)); yy+=i.height+4
    C.append(o)
for j in(0,1):
    I=C[j*4:j*4+4]; o=Image.new('RGB',(sum(i.width+8 for i in I),max(i.height for i in I)),(255,255,255)); x=0
    for i in I: o.paste(i,(x,0)); x+=i.width+8
    o.save(f'../steps/细比_{sys.argv[1]}_{j+1}.jpg',quality=90)
