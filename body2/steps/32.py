# 第 32 步（1416–1468 秒）：身体细分一档；收缩整圈抓回底图；手脚并入；接脚：两圈 16 边桥接，抓取平滑过渡；分材质
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from body import *
b=Whole('31'); h=Hand('+','手'); o=Foot('+','脚')
ARM={n+str(i) for n in('Fa','Ea','E','Eb','Fb','Fc','Y') for i in range(1,9)}; LEG={n+str(i) for n in('I','J','L','Ca','Cb','Z') for i in range(1,9)}; NK={'R%d'%i for i in range(5)}
for f in b.bm.faces: ns={v[b.L].decode() for v in f.verts}; f.material_index=1 if ns&(ARM|LEG|NK) else 0                          # form 躯干和胯到大腿中段；skin 其余
b.submirror(); shotsH('32',[b],{'细分':(0,0,(0,0,.30),.62,.372,1800)})                                                                  # 1416 秒
LR=['T','Da','U','Va','I','J','L','Ca','Cb','Z']; legs=[]
for i,r in enumerate(LR):
    if r!='T': legs.append(ring16(G8(r)))
    if i+1<len(LR): legs.append(midrow(G8(r),G8(LR[i+1])))
TR=[['X%d'%i for i in range(9)],['W0','W1','AW','W1o','W2o','W3o','BW','W3','W4'],['P%d'%i for i in range(9)],['Q%d'%i for i in range(9)],['H0','T2','T3','T4','T5','T6','T7','T8','H4']]; tor=[]
for i,r in enumerate(TR):
    tor.append(openrow(r)); 
    if i+1<len(TR): tor.append(midrow(r,TR[i+1],False))
z16=ring16(G8('Z'))
for r in z16: b.v(r).co.z=.124                                                                                                      # 踝口往上收一截，留出接脚的位置
b.submids=1
for r in tor: b.fit(r,1.012,leg=False)                                                                                              # 1420 秒：对着底图把收缩抓回来
for r in legs: b.fit(r,1.018)
cb,cz=ring16(G8('Cb')),midrow(G8('Cb'),G8('Z')); b.cut(list(zip(cb,cz)),' '.join('n%d'%i for i in range(16)),.5); b.fit(['n%d'%i for i in range(16)],1.018)      # 小腿下段再补一圈
ar=['Fa','Ea','E','Eb','Fb','Fc','Y']
for i,r in enumerate(ar):
    b.afit(ring16(G8(r)),1.018)
    if i+1<len(ar): b.afit(midrow(G8(r),G8(ar[i+1])),1.018)
# ---- 脚：踝口放宽到 48，内踝抬高、外踝压低 ----
for v in o.bm.verts:
    q=loc(v.co)
    if q[2]>62: w=min(1,(q[2]-62)/30); w=w*w*(3-2*w); d=dw(q[0]*.085*w,(q[1]-43)*.05*w,0); v.co+=Vector(d)
g=o.gr; g((-28,57,75),(-3.2,0,1),12); g((-28,57,57),(2.4,0,0),10); g((28,49,53),(3.0,0,-1),12); g((28,50,68),(-2.6,0,0),11); g((0,79,93),(0,2.5,0),12,'u')
for x in(o,h):
    for f in x.bm.faces: f.material_index=2 if f.material_index==2 else 1                                   # 手脚是 skin，甲是 nail
b.absorb(o,'f:'); b.absorb(h,'h:'); 
for x in(o,h): bpy.data.objects.remove(x.ob)
shotsH('32',[b],{'断口':(0,0,(.0,0,.10),.30,.18,3600)})                                                                                 # 1424 秒
fr=['f:'+n for n in ring16(G8('R'))]; b.bridge(z16,fr)
b.cut(list(zip(z16,fr)),' '.join('g%d'%i for i in range(16)),.5); b.fit(['g%d'%i for i in range(16)],1.018,y=False)                    # 1428 秒：桥接后加一圈
nail=[v[b.L].decode() for f in b.bm.faces if f.material_index==2 for v in f.verts]
for _ in range(3): b.smooth((.065,.012,.100),.042,.30,1,nail)                                                                          # 1432–1436 秒：Shift 平滑过渡
b.gr((0,74,100),(0,2.2,-1),17,'u'); b.gr((0,79,92),(0,1.5,1.0),13,'u'); b.smooth((.063,-.014,.096),.026,.30,2,nail)                          # 踝前的小折抹平
b.fit(['g%d'%i for i in range(16)],1.03,y=False); b.fit(z16,1.02)
b.grab((.105,.018,.350),(.0010,0,0),.045); b.grab((.030,.018,.300),(-.0008,0,0),.040); b.grab((.056,-.050,.482),(0,-.0018,0),.030); b.grab((.056,.036,.462),(0,-.0016,0),.024)      # 1440–1468 秒：小腿肚、膝头、膝窝
pass                                                                                                # 小腿下段收一点
b.gr((-29,57,70),(0,0,0),1); b.smooth(pw(-29,57,72),.012,.25,1); b.smooth(pw(29,49,53),.012,.25,1)                                       # 踝骨尖角磨圆
if __name__=='__main__':
    b.save('32'); K=(90,0,(.06,0,.30),.62,.372,1800); shotsH('32',[b],{'接脚':(0,0,(0,0,.14),.30,.18,3600),'侧踝':(90,0,(.06,-.02,.13),.36,.216,3000),'侧膝':(90,0,(.06,0,.40),.40,.24,2600),'背腿':(180,0,(0,0,.24),.62,.372,1800),'正全':FULL['正全'],'侧全':FULL['侧全']}); shotsH('32',[b],{'细正':FULL['正全'],'细侧':FULL['侧全'],'细踝内':(-90,0,(.065,-.03,.09),.26,.20,4000),'细踝半':(-40,14,(.065,-.03,.09),.26,.20,4000)},sub=1,wire=False)
