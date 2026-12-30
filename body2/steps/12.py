# 第 12 步（376–440 秒）：一根手指。小方块拉长，切两刀，侧面往下弯；细分一档成 8 边；指尖收圆；关节各补一圈，关节底面的点挪近
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from hand import *
b=Body('11'); h=Hand('+','手'); f=Hand('+','指'); Y=-.0067
for k,(x,z,a) in enumerate(((.6380,1.1885,.0072),(.6990,1.1760,.0050))):    # 380–388 秒：方块拉长，侧面前低
    for j,(sy,sz) in enumerate(((-1,1),(-1,-1),(1,-1),(1,1))): f.add((x,Y+sy*a,z+sz*a),'q%d%d'%(k,j))
for j in range(4): f.face(['q0%d'%j,'q0%d'%((j+1)%4),'q1%d'%((j+1)%4),'q1%d'%j])
f.face(['q10','q11','q12','q13']); shotsH('12',[b,h,f],{'方块顶':top(.62,0,.24,3500)})
f.cut([('q0%d'%j,'q1%d'%j) for j in range(4)],'c0 c1 c2 c3',.5); f.cut([('c%d'%j,'q1%d'%j) for j in range(4)],'d0 d1 d2 d3',.55)          # 392 秒
for j in range(4): f.v('c%d'%j).co.z+=.0022; f.v('d%d'%j).co.z+=.0010
shotsH('12',[b,h,f],{'两刀侧':front(.62,1.18,.24,3500)})
def nm(p,R=[]):
    k=sorted({round(q,4) for q in XS}); return 'x'
XS=[]; f.subsurf(lambda p:'?')                                             # 404 秒：细分一档，应用
V=sorted(f.bm.verts,key=lambda v:v.co.x); pole=[v for v in V if len(v.link_edges)==4 and all(len(e.link_faces)==2 for e in v.link_edges) and v.co.x>.692 and abs(v.co.y-Y)<1e-5]; pole=max(pole,key=lambda v:v.co.x-abs(v.co.z-1.176)); f.name(pole,'mC'); done={pole}; cap=[e.other_vert(pole) for e in pole.link_edges]
ring={v for q in pole.link_faces for v in q.verts}-{pole}; rings=[ring]; done|=ring
while True:
    nx={e.other_vert(v) for v in rings[-1] for e in v.link_edges}-done
    if not nx: break
    rings.append(nx); done|=nx
rings=rings[::-1]; print('INFO 细分后圈数',len(rings),[len(r) for r in rings])
for r,n in zip(rings,'BPJMDNT'[:len(rings)] if len(rings)==7 else 'BPJMDNT'):
    c=np.mean([v.co[:] for v in r],0)
    for v in r: a=math.degrees(math.atan2(-(v.co.y-c[1]),v.co.z-c[2]))%360; f.name(v,'m%s%d'%(n,int(round(a/45))%8+1))
shotsH('12',[b,h,f],{'细分顶':top(.62,0,.24,3500)})
# 408–424 秒：正面、侧面对底图，逐圈缩放；指尖收圆。每行：圈, x, z, 宽, 厚, 斜
def fit(T):
    for n,x,z,w,t,a in T: f.ring(A8('m'+n),(x,Y,z),w,t,a)
fit((('B',.6380,1.1885,.0136,.0140,0),('P',.6530,1.1886,.0126,.0130,2),('J',.6655,1.1874,.0125,.0122,6),('M',.6760,1.1857,.0109,.0106,10),('D',.6852,1.1835,.0100,.0095,14),('N',.6918,1.1816,.0089,.0084,17),('T',.7000,1.1788,.0062,.0056,22))); f.v('mC').co=(.7038,Y,1.1768)
shotsH('12',[b,h,f],{'指顶':(0,90,(.670,Y,1.18),.09,.054,9000),'指侧':(0,0,(.670,0,1.183),.09,.054,9000)},arm=False)
f.cut([('mJ%d'%i,'mM%d'%i) for i in range(1,9)],A8('mK'),.42)               # 428–432 秒：关节补一圈
for i in(4,5,6): f.v('mJ%d'%i).co.x+=.0008; f.v('mK%d'%i).co.x-=.0008                                         # 436 秒：底面的点挪近
for i in(8,1,2): f.v('mK%d'%i).co.z+=.0002; f.v('mJ%d'%i).co.z+=.0003
saveall('12',[b,h,f]); shotsH('12',[b,h,f],{'指侧2':(0,0,(.670,0,1.183),.09,.054,9000),'顶全':top(.62,0,.24,3500),'侧全':front(.62,1.18,.24,3500)})
