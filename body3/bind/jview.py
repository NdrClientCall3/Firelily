# 关节位置检查图：线框上叠骨架
from show import *
def proj(p,v,): 
    t,q=np.radians(v['yaw']),np.radians(v['pit']); back=np.array([np.sin(t)*np.cos(q),-np.cos(t)*np.cos(q),np.sin(q)]); r=np.array([np.cos(t),np.sin(t),0]); u=np.cross(back,r); d=p-np.array(v['c']); return ((d@r+v['w']/2)*v['pp'],(v['h']/2-d@u)*v['pp'])
scene(TT+'j.npz',HI0,cloth=False,wire=True); V=[view(TT+'j0.png',0,0,(.17,0,.95),.44,.70,1250),view(TT+'j1.png',90,0,(0,0,.95),.30,.70,1250),view(TT+'j2.png',90,0,(0,-.03,.30),.30,.66,1250),view(TT+'j3.png',0,0,(.06,0,.30),.20,.66,1250)]
render([dict(npz=TT+'j.npz',style='wire',views=V)]); r=[]
for v in V:
    i=Image.open(v['out']).convert('RGB'); d=ImageDraw.Draw(i)
    for b in BN:
        if b[-1]=='R' or b.startswith(('skirt','root','bow','ftw')) or (v['yaw']==90 and v is V[1] and 0): continue
        a,c=proj(HD[b],v),proj(TL[b],v); d.line([a,c],fill=(255,190,40),width=2); d.ellipse([a[0]-5,a[1]-5,a[0]+5,a[1]+5],fill=(255,40,40))
    r.append((i,''))
sheet([r],TT+'j.png')
