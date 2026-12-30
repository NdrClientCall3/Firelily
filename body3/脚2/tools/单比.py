# 一次只比一个部位：左=我的，右=参考（同角度同比例）。下排可选：两条轮廓叠在一起
import pickle,sys,numpy as np,cc,gu; from vk import *; from PIL import Image,ImageDraw
import vtk
REF={'提':'../../../refs/脚/脚_提炼版.jpg','实':'../../../refs/脚/脚_各角度和骨骼.jpg'}
# 名: yaw pitch 中心(u,s,z) 宽mm 高mm 参考中心px 每毫米px 翻转 参考轴向脚长用 1.70
Z={'大趾_内侧':(-90,0,(182,-17,13),62,40,(337.5,341),1.70,1),'大趾_正面':(0,3,(200,-15,13),40,36,(205,341),1.78,1),'大趾_顶面':(0,68,(188,-16,12),46,56,(1487,370),1.72,1),
'大趾_底面':(0,-90,(186,-16,0),46,50,(109,535),1.70,0),'大趾_内前':(-42,24,(186,-17,12),60,46,(372,795),1.70,1),
'小趾们_正面':(0,3,(190,16,14),62,36,(132,341),1.78,1),'小趾们_顶面':(0,68,(180,16,14),64,64,(1417,345),1.72,1),'小趾们_外侧':(90,0,(178,20,14),66,40,(1006,337),1.70,1),
'小趾们_底面':(0,-90,(182,17,0),62,64,(180,553),1.70,0),'小趾们_外前':(38,24,(180,16,14),80,56,(745,800),1.70,0),
'五趾_外侧':(90,0,(160,36,10),46,34,(972,344),1.70,1),'内踝':(-90,0,(50,-20,70),64,60,(562,244),1.70,1),'外踝':(90,0,(46,20,62),70,64,(781,256),1.70,1),'跟_后':(180,0,(10,0,34),76,72,(1196,308),1.70,1),'跟_内侧':(-90,0,(24,0,24),60,52,(606,322),1.70,1),
'前掌_底':(0,-90,(148,4,0),92,60,(160,600),1.66,0),'脚背':(-42,24,(130,-6,34),90,66,(410,735),1.70,1)}
d=pickle.load(open('../steps/成.pkl','rb')); FL=d['F'].tolist(); X,G=d['P'],FL
for _ in range(3): X,G=cc.subdiv(G,X)
A=[actor(norm(pd(gu.W(X),np.array(G))))]
for V,Fn,_ in d['nails']:
    a,g=Fn.tolist(),V
    for _ in range(3): g,a=cc.subdiv(a,g)
    A.append(actor(norm(pd(gu.W(g),a),70),(.76,.76,.76)))
s=Stage(A,(.68,.68,.68)); t=np.degrees(gu.PHI)
s.r.RemoveAllLights()
for pos,i in(((-.5,.9,1),.72),((.9,.3,.7),.34),((0,-.8,.8),.34)): l=vtk.vtkLight(); l.SetLightTypeToCameraLight(); l.SetPosition(*pos); l.SetIntensity(i); s.r.AddLight(l)
def run(n,tag,extra=None):
    y,p,c,w,h,rc,k,fl=Z[n]; W=900; H=int(W*h/w); a=Image.fromarray(s.shot(y+t,p,gu.W(np.array(c,float)),h,W*2,H*2)).resize((W,H),1); bw,bh=w*k/2,h*k/2
    P=[a]+[(lambda q:q.transpose(0) if fl else q)(Image.open(REF[r]).convert('RGB').crop((int(round(rc[0]-bw)),int(round(rc[1]-bh)),int(round(rc[0]+bw)),int(round(rc[1]+bh)))).resize((W,H),3)) for r in(extra or ['提'])]
    o=Image.new('RGB',(W*len(P)+10*(len(P)-1),H),(255,255,255)); [o.paste(q,(i*(W+10),0)) for i,q in enumerate(P)]; o.save(f'../steps/单_{n}_{tag}.png')
for n in sys.argv[2:]: run(n,sys.argv[1],['实'] if sys.argv[1].endswith('实') else None)
