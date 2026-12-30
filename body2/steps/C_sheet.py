import sys; sys.path.insert(0,'steps'); from compose import *
W=3360; N='正 内侧 外侧 后 顶 底 内侧半 外侧半'.split(); G='细正 细内 细外 细后 细顶 细底 细内半 细外半'.split()
def rowof(L,h):
    w=W//len(L); o=Image.new('RGB',(W,h),(30,30,30)); [o.paste(lab(fit(im,w,h),t),(i*w,0)) for i,(im,t) in enumerate(L)]; return o
tn=lambda i:Image.open(T+'toonF_29_%d.png'%i).convert('RGB'); c0=lambda t:cell(-10000-t)
def cg(n): im=own('29',n); return im
R=[rowof([(tn(i),'我 '+n) for i,n in enumerate(N)],456),rowof([(cg(g),'灰模 '+n) for g,n in zip(G,N)],420),
   rowof([(c0(t),'脚教程成品 %d 秒'%t) for t in(126,137,145,153,118,103)],362),rowof([(tn(6),'我 内侧半'),(cg('细内'),'我 内侧'),(tn(3),'我 后'),(tn(10),'我 前上'),(tn(5),'我 底'),(tn(9),'我 外侧半+线')],480),
   rowof([(c0(t),'脚教程成品 %d 秒'%t) for t in(185,209,225,231,240,248)],362),
   rowof([(own('29','侧全','S'),'低面对底图 侧'),(own('29','正全','F'),'低面对底图 正'),(own('29','顶全','T'),'低面对底图 顶'),(cell(1272),'教程 1272 秒'),(cell(1288),'教程 1288 秒'),(cell(1328),'教程 1328 秒')],620)]
o=Image.new('RGB',(W,sum(r.height for r in R)+10*len(R)),(20,20,20)); y=0
for r in R: o.paste(r,(0,y)); y+=r.height+10
o.save('out/C_对照.png'); print(o.size)
