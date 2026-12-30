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
C=S.load('tmp/strands6.pkl'); E7=S.load('tmp/strands8.pkl'); LIM=dict(头带='—',额=140,眉=147,眼=150,耳垂=150,嘴=147,下巴=137)
mx=lambda P,y,k:'%.0f'%max(abs(x) for x in w(P,y,1)[k]); TIP=lambda P:' / '.join('%s %.0f'%(n,abs(v[0])*1000) for n,v in ((s['name'],s['V'][s['V'][:,2].argmin()]) for _,_,s in P if s['name'] in('侧左_宽','侧右_宽','碎_左1','碎_右1')))
import numpy as np; HT=np.load('tools/headtri.npz')['T']; sk=lambda k:np.abs(S.cutz(HT[(np.abs(HT[:,:,0]).max(1)<.114)|(HT[:,:,2].mean(1)>1.44)],Z[k])[:,:,0]).max()*1000
t=['# 头发外轮廓（毫米，头的世界尺寸；身高 1.60 米，下巴底 1.295）','','这一版的标准：圆头短发自然垂落，宽度同第八轮；每条轮廓和缝线都是只朝一个方向弯的光滑曲线，内收从眼开始一点点加快。原图放在表里只作对照。模型的数字含所有发束，用网格在同一高度切片。','']
t.append(tab('正面和背面 半宽（左右取大的一边）',[('目标（允许差 2）',lambda k:LIM[k]),('原图 01',ref),('原图 03 背面，手量',lambda k:M03[k]),('第五轮',lambda k:mx(A,0,k)),('第八轮（改前）',lambda k:mx(E7,0,k)),('这一版',lambda k:mx(B,0,k)),('比改前',lambda k:'%+.0f'%(float(mx(B,0,k))-float(mx(E7,0,k))))]))
t.append('两侧发尾尖端离中轴：'+TIP(B)+'（要求 126 到 130）\n')
ZV=[1.41,1.395,1.38,1.365,1.35,1.335]
def edge(P,f,sg): return [max(x.max() for x in [S.cutz(t,z)[:,:,0]*sg for n,t,_ in P if f(n)] if len(x))*1000 for z in ZV]
rows=[(nm+('（她右）' if sg<0 else '（她左）'),edge(P,f,sg)) for ver,P in (('第八轮 ',E7),('这一版 ',B)) for nm,f in ((ver+'最外缘',lambda n:1),(ver+'鬓发外缘',lambda n:n[:1]=='鬓')) for sg in (-1,1)]
t.append('### 竖直检查：眼到嘴，正面外缘离中轴\n\n| | '+' | '.join('%.3f'%z for z in ZV)+' | 最大相差 |\n|---|'+'---|'*7+'\n'+'\n'.join('| %s | '%n+' | '.join('%.1f'%x for x in v)+' | %.1f |'%(max(v)-min(v)) for n,v in rows)+'\n')
bk=lambda P,y,s:(lambda k:s(w(P,y,1)[k]))
t.append(tab('正侧面 后脑到头中轴的深度',[('H 侧面参考',lambda k:L(h2[k])),('改前',bk(E7,90,L)),('这一版',bk(B,90,L))]))
for y in (-31,-60,-120,-150): t.append(tab('yaw %d 图右边（后侧）'%y,[('改前',bk(E7,y,Rr)),('这一版',bk(B,y,Rr))]))
import subprocess
for nm,d in (('改前（第八轮）','tmp/lc8'),('这一版','tmp/lc')): t.append('### 缝线检查 linecheck.py：'+nm+'\n\n'+subprocess.run([sys.executable,'tools/linecheck.py',d],capture_output=True,text=True,encoding='utf8').stdout)
t.append('镜头：页面默认，1157×842，pitch 3，四倍像素。每 10 像素取一点；往外弹、变号的容差 0.3 像素；斜率跳变目标 0.06 以内。最外缘量的是头发和背景的交界，跟到尖端前约 10 到 20 像素为止，再往下描边自己收细。\n')
open('out/轮廓表.md','w',encoding='utf8').write('\n'.join(t)); print('\n'.join(t))
