# 缝线和轮廓检查：python linecheck.py 图目录 [--csv]。图由 tmp/web/tools/linecam.mjs 出（页面默认镜头 1157×842，四倍像素）
# 逐行跟踪深色线的中心，每 10 像素取一点（上下 4 像素内取平均），算一阶差（每 10 像素横移 / 10 = 斜率）和二阶差
import sys,numpy as np; from PIL import Image
D=sys.argv[1]; TOL=.3
# 视角: [(名字, 起点 x, 起点 y, 上界 y, 下界 y, 里侧方向 +1 往右为里 -1 往左为里)]
L={'y0':[('左 最外缘',None,440,200,660,1),('左 缝',334,440,190,700,1),('左 鬓发内缘',385,520,440,690,1),('右 最外缘',None,440,200,660,-1),('右 缝',822.5,440,190,700,-1),('右 鬓发内缘',770,520,440,690,-1)],
 'y-31':[('左 最外缘',None,440,200,660,1),('右 最外缘',None,440,200,660,-1)],'y31':[('左 最外缘',None,440,200,660,1),('右 最外缘',None,440,200,660,-1)],'y180':[('左 最外缘',None,440,200,680,1),('右 最外缘',None,440,200,680,-1)],
 'y90':[('左 后脑',None,440,200,650,1)],'y-90':[('右 后脑',None,440,200,650,-1)]}
S=4
def runs(a,y):
    r=a[y]; m=r<115; i=np.where(np.diff(np.r_[0,m.astype(int),0]))[0]; o=[]
    for s,e in zip(i[::2],i[1::2]):
        s2,e2=max(0,s-3),min(len(r),e+3); w=np.clip(175-r[s2:e2],0,None); o.append(((np.arange(s2,e2)*w).sum()/w.sum()+.5,e-s))
    return o
def edge(a,bg,y,side):
    d=np.where(np.abs(a[y].astype(int)-bg)>40)[0]; return (d[0] if side>0 else d[-1]) if len(d) else None
def track(a,x0,y0,ya,yb,side,seed):
    out={}
    if seed is None:                                  # 最外缘：每行取头发和背景的交界
        bg=int(a[5,5])
        for y in range(ya*S-16,yb*S+17):
            r=np.abs(a[y]-bg); d=np.where(r>75)[0]    # 背景到线的边界，按灰度插值到不足一个像素
            if not len(d): continue
            i=d[0] if side>0 else d[-1]; q=r[i-side]; out[y]=i+.5-side*(r[i]-75)/max(r[i]-q,1)
        return out
    for dr in (1,-1):
        px=None; v=0.; y=y0*S; miss=0
        while ya*S<=y<=yb*S:
            R=runs(a,y)
            if px is None:
                if seed is None: e=edge(a,int(a[5,5]),y,side); R=[r for r in R if abs(r[0]-e)<20]; x=R[0 if side>0 else -1][0] if R else None
                else: R=[r for r in R if abs(r[0]-seed*S)<28]; x=min(R,key=lambda r:abs(r[0]-seed*S))[0] if R else None
                if x is None: raise SystemExit('起点没有线 %s %s'%(seed,y0))
            else:
                g=px+v; R=[r for r in R if abs(r[0]-g)<4.5 and r[1]<34]; x=min(R,key=lambda r:abs(r[0]-g))[0] if R else None
            if x is None:
                miss+=1; px+=v
                if miss>10: break
            else:
                if px is not None: v=.93*v+.07*(x-px)
                px=x; miss=0; out[y]=x
            y+=dr
    return out
def check(P,side,ya,yb):
    ys=[y for y in range(ya,yb+1,10)]; X=[];Y=[]
    for y in ys:
        k=[P[q] for q in range(y*S-16,y*S+17) if q in P]
        if len(k)>=20: t=np.array([q for q in range(y*S-16,y*S+17) if q in P])-y*S; X.append(np.polyfit(t,k,1)[1]/S); Y.append(y)
    X=np.array(X)*side; Y=np.array(Y); d=np.diff(X); d2=np.diff(d); w=int(np.argmin(X))            # X 越大越靠里
    out=np.where(d[w:]<-TOL)[0]; tot=max([max(0,(np.maximum.accumulate(X[w:])-X[w:]).max())]) ; sg=[np.sign(v) for v in d2 if abs(v)>TOL]; flips=int(sum(a!=b for a,b in zip(sg,sg[1:]))); neg=int(sum(v<-TOL for v in d2))
    j=np.abs(d2)/10; th=np.degrees(np.arctan(d/10)); low=Y[1:-1]>=Y[w]-60
    return dict(Y=Y,X=X*side,wide=int(Y[w]),out=len(out),back=tot,flips=flips,neg=neg,jump=float(j[low].max()) if low.any() else 0,jy=int(Y[1:-1][low][j[low].argmax()]) if low.any() else 0,jall=float(j.max()),turn=float(np.abs(np.diff(th)).max()),end=int(Y[-1]),start=int(Y[0]))
if __name__=='__main__':
    bad=0; print('| 视角 | 线 | 跟到的范围 y | 最宽处 y | 往外弹 次 / 最多回弹 px | 曲率变号 | 斜率跳变/10px（最宽处上方 60 往下）| 含头顶的最大转角/10px |'); print('|---|---|---|---|---|---|---|---|')
    for v in L:
        a=np.asarray(Image.open('%s/%s.png'%(D,v)).convert('L')).astype(float)
        for nm,x,y,ya,yb,sd in L[v]:
            P=track(a,x,y,ya,yb,sd,x); r=check(P,sd,ya,yb); print('| %s | %s | %d–%d | %d | %d / %.2f | %d | %.3f @%d | %.1f° |'%(v[1:],nm,r['start'],r['end'],r['wide'],r['out'],r['back'],r['flips'],r['jump'],r['jy'],r['turn'])); bad+=r['out']+r['flips']+(r['jump']>.06)
            if '--csv' in sys.argv: print('   ',' '.join('%d:%.1f'%(p,q) for p,q in zip(r['Y'],r['X'])))
    print('不合格项',bad)
