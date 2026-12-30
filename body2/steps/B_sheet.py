import sys; sys.path.insert(0,'steps'); from compose import *
W=3360; J=Image.open('tmp_a/toonsheet_21.png').convert('RGB'); T1=J.crop((0,0,J.width,2*456)); H=Image.open(T+'refhands.png').convert('RGB')
k=620/H.height; H=H.resize((int(H.width*k),620),1); row1=Image.new('RGB',(W,620),(60,60,60)); row1.paste(lab(H,'原图 03 举手、02 捏信封、02 扒箱沿、03 拿钥匙（刻度 10 毫米）'),(0,0)); x=H.width+20
for i in(0,4): q=fit(Image.open(T+'toon_21_%d.png'%i).convert('RGB'),570,620); row1.paste(lab(q,'我 近景'),(x,0)); x+=590
def rowof(L,h): 
    w=W//len(L); o=Image.new('RGB',(W,h),(30,30,30)); [o.paste(lab(fit(im,w,h),t),(i*w,0)) for i,(im,t) in enumerate(L)]; return o
R=[T1,row1,rowof([(own('21','顶全','t'),'低面对底图 顶'),(own('21','侧全','f'),'低面对底图 侧'),(own('21','细顶','t'),'细分两档对底图 顶'),(own('21','细侧','f'),'细分两档对底图 侧')],504),rowof([(own('21','细底'),'掌心'),(own('21','细端'),'指尖朝前'),(own('21','细指'),'指节和甲'),(own('21','细虎口'),'虎口和拇指根')],504),rowof([(cell(764),'教程 764 秒'),(own('21','顶','t'),'我'),(cell(860),'教程 860 秒'),(own('21','侧','f'),'我'),(cell(872),'教程 872 秒'),(own('21','斜2'),'我')],336)]
o=Image.new('RGB',(W,sum(r.height for r in R)+10*len(R)),(20,20,20)); y=0
for r in R: o.paste(r,(0,y)); y+=r.height+10
o.save('out/B_对照.png'); print(o.size)
