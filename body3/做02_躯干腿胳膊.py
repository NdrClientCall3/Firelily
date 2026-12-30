import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
from ops import *
m=M.load('steps/01.json'); S={}
def snap(k): S[k]=m.data()
def z(names,v):
    for k in names: m.n[k].co.z=v
bot=['0','1','1l','2l','3l','3','4']
c=['c'+k for k in bot]; e=['e'+k for k in bot]; h=['h'+k for k in bot]
# 192-193：底圈选中，S Z 0 压平
z(c,1125)
# 194-197：E 到腰，E 到裆
m.extrude(c,e,(0,0,-155)); 
for k in e: v=m.n[k]; v.co.x*=.88; v.co.y=v.co.y*.86-4
m.extrude(e,h,(0,0,-215)); snap('197')
# 198-201：侧面几点往外拉到胯宽
for k in ('h1l','h2l','h3l'): m.n[k].co.x+=28
snap('201')
# 202-206：前后中片在裆下桥接，中间切一刀，中段两点收窄
m.face('h0','h1','h3','h4'); m.cut('h0','h4',lambda a,b:'K'+('0' if '0' in a+b or '4' in a+b else '1'),.5)
m.g(K0=(0,8,742),K1=(9,8,742)); snap('206')
# 215-217：Ctrl+R，从胯前经肩头到胯后切一整圈
m.cut('h1','h1l',lambda a,b:(a if len(a)<len(b) else b)+'n',.5); snap('217')
# 219-223：腿口 8 点整圆
leg=['1','1n','1l','2l','3l','3n','3','K']
def ring(row,cz,cx,cy,hw,hd,tilt=0,f=1/.905,nm=None,names=None):
    N=names or [(row+k if k!='K' else 'K1' if row=='h' else row+'K') for k in leg]
    for i,k in enumerate(N):
        t=math.radians(-135+45*i); x,y=math.cos(t),math.sin(t); m.n[k].co=Vector((cx+hw*f*x,cy+hd*f*y,cz+tilt*x))
ring('h',752,62,6,56,58); m.g(h0=(0,-50,756),h4=(0,64,756),K0=(0,8,744)); snap('223')
# 226-238：E 到大腿、E 到踝，缩小，侧视挪位
hh=[('h'+k if k!='K' else 'K1') for k in leg]
m.extrude(hh,['i'+k for k in leg],(0,0,-60),closed=True); ring('i',690,62,4,56,57)
m.extrude(['i'+k for k in leg],['o'+k for k in leg],(0,0,-500),closed=True); ring('o',100,65,20,24,29); snap('235')
# 240-247：膝盖三圈；1335/1341：小腿两圈；1410：大腿一圈
def rcut(up,dn,new,zz):
    a,b=m.n[up+'2l'].co.z,m.n[dn+'2l'].co.z; m.cut(up+'2l',dn+'2l',lambda p,q:new+(p[1:] if p[0]==up else q[1:]),(a-zz)/(a-b))
for up,dn,new,zz in (('i','o','p',465),('i','p','k',512),('p','o','q',424),('q','o','s',310),('q','s','r',368),('s','o','t',215),('t','o','u',150),('i','k','j',600)): rcut(up,dn,new,zz)
snap('247')
# 每圈 S、G 到底图
for a in (('j',600,62,3,50.5,51.5),('k',512,61.5,0,43.5,45),('p',465,61.5,-.5,41,42.5),('q',424,62.5,4,41,42.5),('r',368,63.5,12.5,43.8,43.5),('s',310,63.5,14,42,40),('t',215,65,12.5,32,30.5),('u',150,65.5,14,26,25.5)): ring(*a)
snap('269')
# 275-277、296：胯上两圈，胸下一圈
m.cut('e0','h0',lambda a,b:'f'+(a if a[0]=='e' else b)[1:],.33); m.cut('f0','h0',lambda a,b:'g'+(a if a[0]=='f' else b)[1:],.5); m.cut('c0','e0',lambda a,b:'d'+(a if a[0]=='c' else b)[1:],.45)
T=['0','1','1n','1l','2l','3l','3n','3','4']
def row(r,Z,*xy):
    Z=[Z]*9 if np.isscalar(Z) else Z
    for k,(x,y),zz in zip(T,xy,Z): m.n[r+k].co=Vector((x,y,zz))
# 仰视、侧视逐点挪（187-190、300-313 秒）
row('c',[1122,1123,1126,1132,1130,1138,1140,1140,1140],(0,-78),(36,-77),(68,-66),(92,-45),(107,3),(97,48),(70,68),(37,76),(0,73))
row('d',[1058]*9,(0,-80),(37,-78),(69,-66),(94,-40),(106,-2),(97,38),(70,62),(37,71),(0,67))
row('e',[972]*9,(0,-71),(35,-69),(63,-58),(85,-35),(94,-6),(85,24),(62,46),(35,55),(0,53))
row('f',[902]*9,(0,-73),(36,-71),(68,-60),(93,-36),(104,-2),(95,34),(71,60),(39,71),(0,66))
row('g',[836,836,838,842,846,842,836,834,834],(0,-65),(35,-64),(72,-58),(103,-36),(118,3),(108,44),(79,76),(43,85),(0,77))
for k,p in {'h1':(24,-53,764),'h1n':(66,-57,778),'h1l':(102,-37,796),'h2l':(122,5,806),'h3l':(112,49,786),'h3n':(77,77,762),'h3':(35,76,748),'K1':(9,10,740),'h0':(0,-52,762),'K0':(0,10,742),'h4':(0,66,756)}.items(): m.n[k].co=Vector(p)
snap('313')
# 324-332、1383-1389：袖口 E 到手腕，切圈，每圈 S、G
arm=['b2h','b3h','m3h','c3h','c2h','c1h','m1h','b1h']
def aring(pre,x,cz,cy,hz,hy,tilt=0,f=1/.905):
    for i,k in enumerate(arm):
        t=math.radians(90-45*i); m.n[pre+k].co=Vector((x+tilt*math.sin(t),cy+hy*f*math.cos(t),cz+hz*f*math.sin(t)))
m.extrude(arm,['Z'+k for k in arm],(465,0,0),closed=True); aring('Z',571.5,1183,-4,14.3,17.5); snap('328')
prev=''; X=[(135,1193,9,37,33,5),(168,1194,9,32,31,3),(215,1192,9,29,28.5,0),(265,1189,9,27.2,28,0),(310,1185.5,11,25.7,26,0),(345,1182,12.5,25.8,26.5,0),(385,1180.5,9,27.6,29.5,0),(425,1180.5,5.5,26,28.5,0),(478,1181,1,20.8,24,0),(530,1182.3,-2.5,16,19.5,0)]
for i,(x,cz,cy,hz,hy,tl) in enumerate(X):
    p='ABCDEFGHIJ'[i]; q=prev; x0=m.n[q+'b2h'].co.x
    m.cut(q+'m1h','Zm1h',lambda a,b,p=p:p+(a if a[0]=='Z' else b)[1:],max(.02,(x-x0)/(571.5-x0))); aring(p,x,cz,cy,hz,hy,tl); prev=p
snap('1389'); print(m.check()); m.save('steps/02.json')
sh={'197':[('正',(0,0,1000),620)],'201':[('正',(0,0,860),620)],'206':[((0,-55),(0,0,860),620)],'217':[('正',(0,0,1000),620)],'223':[('仰',(0,0,800),520)],'235':[('正',(0,0,560),1200)],'247':[('侧',(0,0,450),460)],'313':[('侧',(0,0,1000),620)],'328':[('正',(150,0,1150),900)]}
for k,v in sh.items(): show(S[k],v,f'tmp/s02_{k}',W=560,H=400)
C=(0,0,680)
show(m,[('正',(150,0,680),1500),('侧',C,1500),('背',(-150,0,680),1500)],'tmp/02a',W=860,H=960,lw=.9)
show(m,[('正',(150,0,680),1500),('侧',C,1500),('背',(-150,0,680),1500)],'tmp/02b',W=860,H=960,sub=2,wire=False)
