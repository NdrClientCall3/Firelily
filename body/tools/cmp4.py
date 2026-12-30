# 四视图对照：参考、模型、轮廓叠图。 前缀需有 f q s b 四张，像素每米=503.75*K，每张对应参考图同一窗口
import sys,numpy as np
from PIL import Image,ImageDraw
pre,out=sys.argv[1:3]; K=float(sys.argv[3]) if len(sys.argv)>3 else 1.5
BX=dict(f=(31,221),q=(429,619),s=(825,1005),b=(1189,1379)); im=Image.open('../refs/身体/B_四视图.jpg').convert('RGB'); s=np.load('tmp/sil.npz')['s']
R=[[],[],[]]
for v,(x0,cx) in BX.items():
    w=380; b=(x0,45,x0+w,885); r=im.crop(b).resize((int(w*K),int(840*K)),3); m=Image.open(pre+v+'.png').convert('RGB').resize(r.size)
    a=np.asarray(m).astype(float); bg=a[2,2]; mk=np.abs(a-bg).max(2)>10
    sm=np.asarray(Image.fromarray((s[45:885,x0:x0+w]*255).astype(np.uint8)).resize(r.size,2))>127
    o=np.full(a.shape,255.); o[sm&mk]=(205,205,205); o[sm&~mk]=(90,130,255); o[mk&~sm]=(255,110,90)
    R[0].append(np.asarray(r));R[1].append(np.asarray(m));R[2].append(o.astype(np.uint8))
Image.fromarray(np.concatenate([np.concatenate(x,1) for x in R[:2]],0)).save(out); Image.fromarray(np.concatenate(R[2],1)).save(out.replace('.png','_叠.png'))
if '找偏移' in sys.argv:
    a=np.asarray(Image.open(pre+'q.png').convert('RGB')).astype(float); mk=np.abs(a-a[2,2]).max(2)>10; mk=np.asarray(Image.fromarray(mk).resize((380,840)))
    t=s[45:885,429:809]; lo,hi=250,760
    for d in range(-25,26):
        m2=np.roll(mk,d,1); print(d,int((m2[lo:hi]^t[lo:hi]).sum()),end=' ')
