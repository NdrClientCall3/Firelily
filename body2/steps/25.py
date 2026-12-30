# 第 25 步（968–1024 秒）：复制成五个，大趾宽，其余递减，朝内转，前端成弧，底面都贴地
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from foot import *
b=Body('24'); h=Hand('+','手'); o=Foot('+','脚'); t=Foot('+','趾'); W1=TOE[1][4]*1.04; L1=tl(1); M=np.array([[*(tp(1,1,0,0)-tp(1,0,0,0))],[*(tp(1,0,1,0)-tp(1,0,0,0))],[0,0,.001]])*1e3
SRC=[(v[t.L].decode()[1:],np.linalg.solve(M.T,(vv(v.co)-tp(1,0,0,0))*1e3)) for v in t.bm.verts]; FC=[([v[t.L].decode()[1:] for v in q.verts],q.material_index) for q in t.bm.faces]
#     趾高比  拱起  压下  绕自己的轴往内转
K={2:(.84,3.4,1.2,-3),3:(.80,3.4,1.4,-6),4:(.76,3.0,1.4,-10),5:(.72,2.2,1.0,-17)}
for k,(H,arch,curl,roll) in K.items():
    Lk=tl(k); Wk=TOE[k][4]*1.05; c,s_=math.cos(math.radians(roll)),math.sin(math.radians(roll))
    for n,(s,w,z) in SRC:
        q=s/L1; w2=w*Wk/W1; z2=z*H; B=arch*math.exp(-((q-.40)/.24)**2)-curl*max(0,(q-.72)/.28); z2=max(z2+B*(.35+.65*z2/20),.0 if n[0] in '34' else z2*0-1)          # 中节拱起、趾尖往下勾
        w3,z3=w2*c+(z2-9)*s_,-w2*s_+(z2-9)*c+9; t.add(tp(k,q*Lk,w3,z3),str(k)+n)
    for ns,m in FC: t.face([str(k)+n for n in ns]).material_index=m
for k in range(1,6):                                                                                                       # 1016–1024 秒：趾肚贴地
    lo=min(v.co.z for v in t.names(str(k)) if v[t.L].decode()[1] in '34'); 
    for v in t.names(str(k)): q=loc(v.co); v.co.z-=lo*min(1,max(0,(q[1]-TOE[k][3])/20))
saveall('25',[b,h,o,t]); TV=(0,90,tuple(pw(3,172,20)),.13,.078,7000); shotsH('25',[b,o,t],{'顶':TV,'正':(0,0,tuple(pw(4,175,18)),.12,.072,7500),'斜':(150,30,tuple(pw(4,172,12)),.12,.072,7500),'侧':(-90,0,tuple(pw(4,170,14)),.10,.06,9000),'顶全':FV()['顶全'],'侧全':FV()['侧全']}); shotsH('25',[b,o,t],{'细顶':TV,'细正':(0,14,tuple(pw(4,175,14)),.12,.072,7500)},sub=2,wire=False,arm=False)
