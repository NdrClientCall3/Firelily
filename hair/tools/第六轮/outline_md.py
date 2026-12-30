# 轮廓表：原图、H_四视图、改前、改后 -> out/轮廓表.md
import sys,json; sys.path.insert(0,'tools'); import slices as S
R=json.load(open('tmp/outline_ref.json',encoding='utf8')); A=S.load('tmp/strands0.pkl'); B=S.load('tmp/strands.pkl'); K=['头带','额','眉','眼','耳垂','嘴','下巴']; Z=S.Z
w=lambda P,y,fly: S.widths(P,(y,),() if fly else ('碎',))[y]
av=lambda t:'—' if not t else '%.0f'%((abs(t[0])+abs(t[1]))/2)
L=lambda t:'—' if not t else '%.0f'%abs(t[0])
Rr=lambda t:'—' if not t else '%.0f'%abs(t[1])
def tab(head,cols): 
    o=['| 高度 |'+' | '.join(c[0] for c in cols)+' |','|---|'+'---|'*len(cols)]
    for k in K: o.append('| %s %.3f | '%(k,Z[k])+' | '.join(str(c[1](k)) for c in cols)+' |')
    return '### '+head+'\n\n'+'\n'.join(o)+'\n'
d=lambda r,P,y,f,s:(lambda k:(lambda t:'—' if not t[k] else s(t[k]))(w(P,y,f)))
M03=dict(头带='104',额='142',眉='150（含翘尖 156）',眼='152',耳垂='152（含 159）',嘴='152（含 161）',下巴='136（含 147）')
H1=dict(头带='—',额='159',眉='164',眼='175',耳垂='178',嘴='168',下巴='138')
def diff(P,y,f): return w(P,y,f)
a0,b0=w(A,0,0),w(B,0,0); a0f,b0f=w(A,0,1),w(B,0,1); a9,b9=w(A,90,0),w(B,90,0)
r01,r02=R['r01'],R['r02']; h0,h0b,h2=R['h0'],R['h3_主体'],R['h2_主体']
def ref(k): return '—' if k=='下巴' else av(r01[k])
t=['# 头发外轮廓（毫米，头的世界尺寸；身高 1.60 米，下巴底 1.295）','','量法：原图按头部对位得到的相机，在每个高度取轮廓到头中轴的距离；模型直接用网格在同一高度切片。"主体"不含 4 缕碎发，"含碎"含碎发。原图 01、02、04 分辨率低，1 像素约 2 到 3.5 毫米；03 的相机是估的，取左右总宽的一半，手量。01 的下巴高度被木板挡住。05 头歪 18 度、发丝被风吹开，自动轮廓在耳垂以下只抓到一部分，那几格偏小，只作参考。','']
t.append(tab('正面、背面 半宽',[('原图 01',ref),('原图 02（偏 14 度）',lambda k:av(r02[k])),('原图 03 背面',lambda k:M03[k]),('H 正面含翘尖',lambda k:av(h0[k])),('H 背面主体',lambda k:av(h0b[k])),('改前主体',lambda k:av(a0[k])),('改后主体',lambda k:av(b0[k])),('改前含碎',lambda k:av(a0f[k])),('改后含碎',lambda k:av(b0f[k])),('主体改了',lambda k:'%+.0f'%((abs(b0[k][0])+abs(b0[k][1])-abs(a0[k][0])-abs(a0[k][1]))/2)),('改前比 03 多',lambda k:'%+.0f'%((abs(a0[k][0])+abs(a0[k][1]))/2-int(M03[k][:3]))),('改后比 03 多',lambda k:'%+.0f'%((abs(b0[k][0])+abs(b0[k][1]))/2-int(M03[k][:3])))]))
t.append(tab('正侧面 后脑到头中轴的深度',[('H 侧面',lambda k:L(h2[k])),('改前',lambda k:L(a9[k])),('改后',lambda k:L(b9[k]))]))
t.append('原图没有正侧面。前面的刘海和脸没有动。\n')
for y,nm,cols in ((-31,'她左后侧（yaw -31，用户截图的角度，图右边）',[('原图 05（yaw -28，有风）',lambda k:Rr(R['r05_主体'][k]))]),(30,'她右后侧（yaw 30，图左边）',[('原图 04（低头，估）',lambda k:L(R['r04'][k])),('H 半侧，手量，含翘尖',lambda k:H1[k])])):
    s=Rr if y<0 else L; t.append(tab(nm,cols+[('改前主体',d(0,A,y,0,s)),('改后主体',d(0,B,y,0,s)),('改前含碎',d(0,A,y,1,s)),('改后含碎',d(0,B,y,1,s))]))
for y,s,nm in ((-60,Rr,'yaw -60 图右边（侧后）'),(-120,Rr,'yaw -120 图右边（侧后）')): t.append(tab(nm,[('改前主体',d(0,A,y,0,s)),('改后主体',d(0,B,y,0,s)),('改前含碎',d(0,A,y,1,s)),('改后含碎',d(0,B,y,1,s))]))
open('out/轮廓表.md','w',encoding='utf8').write('\n'.join(t)); print('\n'.join(t))
