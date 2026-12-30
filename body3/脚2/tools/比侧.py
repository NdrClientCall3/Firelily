import pickle,sys,numpy as np,cc,gu; from vk import *; from PIL import Image
d=pickle.load(open('../steps/成.pkl','rb')); FL=d['F'].tolist(); X,G=d['P'],FL
for _ in range(3): X,G=cc.subdiv(G,X)
NA=[]
for V,Fn,_ in d['nails']:
    a,g=Fn.tolist(),V; 
    for _ in range(2): g,a=cc.subdiv(a,g)
    NA.append(actor(norm(pd(gu.W(g),a),70),(.8,.8,.8)))
s=Stage([actor(norm(pd(gu.W(X),np.array(G))))]+NA,(.66,.66,.66)); t=np.degrees(gu.PHI)
a=Image.fromarray(s.shot(-90+t,0,gu.W([160,0,22]),60,1200,600)); b=Image.fromarray(s.shot(-60+t,18,gu.W([165,0,18]),75,1000,600))
R=Image.open('../../../refs/脚/脚_提炼版.jpg').convert('RGB').crop((285,270,475,372)).transpose(0); R2=Image.open('../../../refs/脚/脚_各角度和骨骼.jpg').convert('RGB').crop((285,270,475,372)).transpose(0)
r1=Image.open('../参考/真人1.jpg').convert('RGB'); r2=Image.open('../参考/真人2.jpg').convert('RGB'); x=Image.open('../参考/X光大图.jpg').convert('RGB').crop((0,20,1200,621)).rotate(-4.5,resample=3).crop((0,330,560,620)).transpose(0).point(lambda v:min(255,int((v/255)**.5*255)))
med=r1.crop((1860,360,2200,540)).transpose(0); ins=r2.crop((20,180,250,330)).transpose(0); boy=r2.crop((965,50,1180,175)).transpose(0)
L=[a,b,R,R2,x,med,ins,boy]; o=Image.new('RGB',(2400,1500),(255,255,255)); pos=[(0,0,1200,600),(1210,0,1000,600),(0,610,790,425),(800,610,790,425),(1600,610,790,425),(0,1045,790,425),(800,1045,650,425),(1460,1045,730,425)]
for im,(X0,Y0,w,h) in zip(L,pos): f=min(w/im.width,h/im.height); o.paste(im.resize((int(im.width*f),int(im.height*f)),3),(X0,Y0))
o.save('../steps/比侧_'+sys.argv[1]+'.jpg',quality=90)
