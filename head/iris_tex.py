# 画虹膜贴图：上深下浅分界清楚，竖椭圆瞳孔，下方浅反光，深色描边
import numpy as np
from PIL import Image
N=2048; y,x=np.mgrid[0:N,0:N]; x=(x+.5)/N*2-1; y=1-(y+.5)/N*2           # -1..1
C={'边':'28303f','上':'42658f','上顶':'37577f','下':'7fb2e2','反光':'a2d0f5','瞳':'2a3f68','丝':'6fa3d8'}
c=lambda k:np.array([int(C[k][i:i+2],16) for i in(0,2,4)],float)/255
im=np.zeros((N,N,3)); im[:]=c('上'); g=np.clip((y-.25)/.6,0,1)[...,None]; im=im*(1-g)+c('上顶')*g
def put(m,col,a=1.): 
    global im; im=np.where(m[...,None],im*(1-a)+col*a,im)
dome=.02-.40*np.abs(x/.86)**2.0                                             # 分界：近瞳孔高、两边低
put(y<dome,c('下'))
ang=np.degrees(np.arctan2(x,-(y-.10)))                                      # 从瞳孔往下张开的扇形
put((np.abs(ang)<47)&(y<dome),c('反光'))
for a0 in(-66,-40,43,69):                                                   # 两三笔放射的细丝
    rr=np.hypot(x,(y-.10)); put((np.abs(ang-a0)<2.6*np.clip((rr-.42)/.4,0,1))&(rr>.45)&(y<dome),c('丝'))
put((x/.245)**2+((y-.03)/.31)**2<1,c('瞳'))
xx=x/(1-.17*np.clip(-y,0,1)**1.6); r=(np.abs(xx)**2.35+np.abs(np.maximum(y,-9))**2.35)**(1/2.35); w=.085+.0*x
put((r>1-w)|(y<-.955+.075),c('边'))
Image.fromarray((im*255).astype('uint8')).resize((1024,1024),Image.LANCZOS).save('iris.png')
