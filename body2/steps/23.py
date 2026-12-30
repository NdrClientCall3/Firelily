# 第 23 步（908–964 秒）：一个脚趾。小方块拉长切三刀，前段压低、趾尖略勾；侧面再加一条横线，正面上窄下宽
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from foot import *
b=Body('22'); h=Hand('+','手'); o=Foot('+','脚'); t=Foot('+','趾'); W=TOE[1][4]*1.04; L=tl(1); SV=(-90,0,tuple(pw(-22,165,18)),.10,.06,9000); TV=(0,90,tuple(pw(-20,172,20)),.10,.06,9000)
def corner(n,s,zt,zb,wt,wb): 
    for c,w,z in(('a',-wt,zt),('b',wt,zt),('d',wb,zb),('e',-wb,zb)): t.add(tp(1,s,w,z),'1%s%s'%(n,c))
corner('0',0,22,0,W*.45,W*.45); corner('4',L*.55,22,0,W*.45,W*.45); Q='abde'
for i in range(4): t.face(['10'+Q[i],'10'+Q[(i+1)%4],'14'+Q[(i+1)%4],'14'+Q[i]])
t.face(['14'+c for c in Q]); shotsH('23',[b,o,t],{'方块':SV})                                                                    # 924 秒
for c,z in(('a',12),('b',12),('d',1),('e',1)): v=t.v('14'+c); w=-W*.40 if c in 'ae' else W*.40; v.co=Vector(tp(1,L*.985,w,z))         # 928 秒：拉长，前低
prev='0'
for n,k in(('1',.30),('2',.40),('3',.56)): t.cut([('1'+prev+c,'14'+c) for c in Q],' '.join('1'+n+c for c in Q),k); prev=n      # 932 秒：三刀
shotsH('23',[b,o,t],{'三刀':SV})
for n,(s,zt,zb,wt,wm,wb) in enumerate(SEC):                                                                               # 940 秒：前段压低，趾尖勾
    for c,w,z in(('a',-wt,zt),('b',wt,zt),('d',wb,zb),('e',-wb,zb)): t.v('1%d%s'%(n,c)).co=Vector(tp(1,s*L,w*W,z))
shotsH('23',[b,o,t],{'压低':(-28,30,tuple(pw(-20,175,12)),.10,.06,9000)})
t.knife([('1%db'%n,'1%dd'%n) for n in range(5)]+[('1%da'%n,'1%de'%n) for n in range(4,-1,-1)],' '.join('1%dc'%n for n in range(5))+' '+' '.join('1%dg'%n for n in range(4,-1,-1)))   # 948 秒：横着绕过趾尖一条线
for n,(s,zt,zb,wt,wm,wb) in enumerate(SEC):
    for c,w in(('c',wm),('g',-wm)): t.v('1%d%s'%(n,c)).co=Vector(tp(1,s*L+(1.2 if n==4 else 0),w*W,zb+(zt-zb)*.42))
saveall('23',[b,h,o,t]); shotsH('23',[b,o,t],{'正':(0,0,tuple(pw(-20,175,18)),.10,.06,9000),'顶':TV,'侧':SV,'侧全':FV()['侧全'],'顶全':FV()['顶全']}); shotsH('23',[b,o,t],{'细侧':SV},sub=2,wire=False)
