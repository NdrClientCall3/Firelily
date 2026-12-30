# 第 19 步（720–760 秒）：手指再加关节圈，每处三圈，内侧散开、指背收拢略鼓；一节一节转弯，每根弯得不一样
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from hand import *
b=Body('18'); h=Hand('+','手')
rg=lambda p:[h.v(p+str(i)) for i in range(1,9)]
def ring_cut(a,c,n,t): h.cut([(a+str(i),c+str(i)) for i in range(1,9)],A8(n),t)
def fr(p): V=[vv(v.co) for v in rg(p)]; u=V[0]-V[4]; s=V[6]-V[2]; return np.mean(V,0),u/np.linalg.norm(u),s/np.linalg.norm(s)
for k in 'imrp': ring_cut(k+'J',k+'K',k+'c',.5); ring_cut(k+'M',k+'D',k+'x',.62); ring_cut(k+'D',k+'N',k+'y',.42)          # 720 秒 Ctrl+R
ring_cut('tK','tM','tx',.55); ring_cut('tM','tD','ty',.45); shotsH('19',[b,h],{'加圈':top(.66,-.004,.12,7000)})
def shape(k,r3,sz,side=.058):
    """r3 三圈：前、中、后。指背鼓、内侧散开并凹一条折"""
    a,m,c=r3; o,u,s=fr(k+m); ax=np.cross(s,u); ax/=np.linalg.norm(ax); ax=ax if ax@(fr(k+c)[0]-fr(k+a)[0])>0 else -ax
    for i in range(1,9):
        d=math.cos(math.radians(45*(i-1)))                                    # 1 指背，-1 指腹
        for r,q in((a,-1),(c,1)): v=h.v(k+r+str(i)); v.co+=Vector(ax*q*(-.0004*max(d,0)+.0011*max(-d,0))*sz+u*.0002*max(d,0)*sz)
        v=h.v(k+m+str(i)); p=vv(v.co)-o; v.co+=Vector(s*(p@s)*side+u*(.0013*max(d,0)**2+.0010*max(-d,0)**2)*sz)
def seg(k,r,wk,pad,sz):
    """指节中段：左右收一点，指腹鼓一点"""
    o,u,s=fr(k+r)
    for i in range(1,9): v=h.v(k+r+str(i)); d=math.cos(math.radians(45*(i-1))); p=vv(v.co)-o; v.co+=Vector(s*(p@s)*wk-u*pad*max(-d,0)*sz-u*.0003*max(d,0)*sz)
ORD='BPJcKMxDyN'
def bend(k,axrow,ws,deg,extra=''):
    """R：以关节圈为轴，后面整段跟着转，中圈转一半"""
    if axrow=='B': o,u,s=fr(k+'P'); q=fr(k+'J')[0]-o; o=o-q/np.linalg.norm(q)*.0115*sz                  # 掌指关节：指根的点已并缝，轴心从近节往回推
    else: o,u,s=fr(k+axrow)

    nm={v:v[h.L].decode() for v in h.bm.verts}
    for v,n in nm.items():
        if n[0]!=k or n[1]=='B': continue
        r=n[1]; w=ws.get(r,1 if (r not in ORD and r not in 's') or (r in ORD and ORD.index(r)>max(ORD.index(q) for q in ws)) else 0)
        if w: h.rot([v],o,s,deg*w)
#      大小  掌指 近节 远节
A={'i':(1,4,8,5),'m':(1,6,13,7),'r':(.95,7,16,9),'p':(.82,8,13,11)}
for k,(sz,a,p,d) in A.items():
    shape(k,'JcK',sz,.030 if k=='p' else .058); shape(k,'xDy',sz*.8); seg(k,'P',-.045,.0007,sz); seg(k,'M',-.075,.0007,sz)
    bend(k,'B',{'P':1},a); bend(k,'c',{'J':.14,'c':.5,'K':.86},p); bend(k,'D',{'x':.12,'D':.5,'y':.88},d)
ORD='BPJKxMyDN'; shape('t','xMy',.55,.022); seg('t','J',-.05,.0006,1); bend('t','M',{'x':.14,'M':.5,'y':.86},-9)
for k,r in [(a,c) for a in 'imrp' for c in 'cD']+[('t','M')]: h.smooth(fr(k+r)[0],.0085,.16,1,[n for n in (v[h.L].decode() for v in h.bm.verts) if n[1] in 'geLTN'])      # 关节轻轻平滑一下，去掉硬棱
bmesh.ops.recalc_face_normals(h.bm,faces=h.bm.faces)
if __name__=='__main__':
    saveall('19',[b,h]); shotsH('19',[b,h],{'侧近':front(.66,1.176,.12,7000),'斜背':(38,40,(.66,-.004,1.178),.13,.078,6500),'斜背2':(150,30,(.65,0,1.178),.15,.09,5500),'顶全':top(.62,-.004,.20,4200),'侧全':front(.62,1.18,.20,4200)})
    shotsH('19',[b,h],{'细顶':top(.62,-.004,.20,4200),'细底':(0,-90,(.62,-.004,1.18),.20,.12,4200),'细侧':front(.62,1.18,.20,4200),'细端':(90,0,(.62,-.008,1.17),.13,.078,6400)},sub=2,wire=False); shotsH('19',[b,h],{'细指':(38,40,(.665,-.004,1.178),.10,.06,8400),'细掌侧':(-25,-35,(.62,-.004,1.18),.18,.108,4700)},sub=2,wire=False,arm=False)
