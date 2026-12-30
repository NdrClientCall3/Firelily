import numpy as np,sys; from PIL import Image; from vk import *; import gu
A=[actor(norm(pd(gu.W(P),F)),(.88,.84,.74) if i<30 else (.6,.7,.8)) for i,(n,P,F) in enumerate(gu.allb())]
s=Stage(A,(.25,.25,.27)); d=np.degrees(gu.PHI); c=gu.W([104,3,55])
V=[s.shot(-90+d,0,c,150,800,500),s.shot(90+d,0,c,150,800,500),s.shot(d,90,c,225,420,700),s.shot(d,8,c,150,500,500)]
ref=Image.open('../参考/X光大图.jpg'); lat=ref.crop((0,20,1200,621)).rotate(-4.5,resample=3).resize((800,400)); dp=ref.crop((1200,20,1760,1300)).transpose(0).transpose(1); dp=dp.resize((306,700))
g=Image.open('../参考/骨骼图.jpg'); g1=g.crop((620,20,1240,280)).resize((800,335)); g2=g.crop((0,570,350,1120)).transpose(0).resize((440,700))
o=Image.new('RGB',(2440,1230),(255,255,255)); x=0
o.paste(Image.fromarray(V[0]),(0,0)); o.paste(lat,(0,505)); o.paste(g1,(0,905)); o.paste(Image.fromarray(V[1]),(805,0)); o.paste(Image.fromarray(V[3]),(805,505)); o.paste(Image.fromarray(V[2]),(1610,0)); o.paste(dp,(2040,0))
o.save('../steps/骨架核对.jpg',quality=90)
