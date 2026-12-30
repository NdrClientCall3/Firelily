# 轮廓和缝线的光滑化（第九轮）：正面看到的最外缘 O、鬓发外缘 E、鬓发内缘 I，侧面看到的后脑 B、鬓发前后缘 F R，
# 每条都是一个只朝一个方向弯的函数；网格按高度贴上去。X 是页面正面镜头里的横坐标（毫米，已算透视）
import numpy as np
from scipy.ndimage import gaussian_filter1d as gf
DC=1483.7                                              # 正面镜头到头中心 (0,-10) 的距离
fx=lambda y:DC/(DC+y+10.)                              # 透视系数：离镜头近的点显得更靠外
def arch(z,A,z0,h,p): return A*np.maximum(0,1-np.clip((z-z0)/h,0,1)**p)**(1/p)
def drop(z,z0,d,L,p): return d*np.clip((z0-z)/L,0,None)**p                     # 从 z0 往下，到 z0-L 处一共收 d
# 名字: 上半拱 (A,z0,h,p)，下半内收 (z0,d,L,p)
CUR=dict(O=((146.4,1425.,186.,2.30),(1425.,4.2,90.,3.0)),E=((137.0,1428.,173.,2.35),(1428.,33.,158.,3.2)),
    U=((152.3,1455.,157.,2.2),(1455.,18.,165.,1.8)),B=((143.6,1410.,201.6,2.25),(1410.,3.4,75.,3.0)))      # U 半侧 31 度时远侧鬓发的外轮廓，B 后脑
def curve(n,z):
    a,b=CUR[n]; return arch(z,*a)-drop(z,*b)
ZT=1270.                                               # 鬓发尖的高度
IN=lambda z:112.6-11.6*np.clip((1455-z)/(1455-ZT),0,None)**2.6                    # 鬓发内缘：几乎竖直，尖端跟着外缘一起往里弯
KR=lambda z,k,x:127.5-(127.5-x)*np.clip((1462-z)/(1462-k),0,None)**1.7
F=lambda z:-108.+10.5*np.sin(np.pi*.78*np.clip((1465-z)/(1465-ZT),0,1.1))                   # 鬓发前缘、后缘的前后位置
R=lambda z:-62.-39.*np.clip((1425-z)/(1425-ZT),0,None)**2.5
C31,S31=np.cos(np.radians(31)),np.sin(np.radians(31)); SL=.60                        # 半侧横坐标（含透视）对前后移动的斜率
u31=lambda x,y:(x*C31-(y+10)*S31)*DC/(DC+x*S31+(y+10)*C31)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def tri(s): 
    o=[]
    for f in s['F']: o+=[(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]
    return np.array(o)
def env(V,T,Z,fn):
    """每个高度截面上 fn(x,y) 的最小、最大；没切到为 nan"""
    lo=np.full(len(Z),np.nan); hi=lo.copy(); P=V[T]
    a=np.concatenate([P[:,[0,1]],P[:,[1,2]],P[:,[2,0]]]); za,zb=a[:,0,2],a[:,1,2]
    for i,z in enumerate(Z):
        m=(za-z)*(zb-z)<0
        if not m.any(): continue
        t=((z-za[m])/(zb[m]-za[m]))[:,None]; q=a[m,0]+(a[m,1]-a[m,0])*t; v=fn(q[:,0],q[:,1]); lo[i]=v.min(); hi[i]=v.max()
    return lo,hi
def fill(v):
    i=np.arange(len(v)); ok=~np.isnan(v); return np.interp(i,i[ok],v[ok])
def ahead(T,x,z):
    """从正前方看过去，(x,z) 处最靠前的面的 y（米）"""
    m=(T[:,:,0].min(1)<=x)&(T[:,:,0].max(1)>=x)&(T[:,:,2].min(1)<=z)&(T[:,:,2].max(1)>=z); best=None
    for a,b,c in T[m]:
        d=(b[0]-a[0])*(c[2]-a[2])-(c[0]-a[0])*(b[2]-a[2])
        if abs(d)<1e-14: continue
        u=((x-a[0])*(c[2]-a[2])-(c[0]-a[0])*(z-a[2]))/d; v=((b[0]-a[0])*(z-a[2])-(x-a[0])*(b[2]-a[2]))/d
        if u>=-1e-6 and v>=-1e-6 and u+v<=1+1e-6: y=a[1]+u*(b[1]-a[1])+v*(c[1]-a[1]); best=y if best is None or y<best else best
    return best
def refine(S):
    D={s['name']:s for s in S}; Z=np.arange(1262.,1604.,2.); X=lambda sg:(lambda x,y:sg*x*fx(y))
    outer=[s for s in S if s.get('step') in(5,6,7) and s['name'][0] in '侧后碎']; inner=[s for s in S if s['name'].startswith('短发_') and '耳' not in s['name']]
    def pts(s): return [s['V']]+([s['CP']] if 'CP' in s else [])
    def put(s,q): s['V']=q[0]; s.__setitem__('CP',q[1]) if len(q)>1 else None
    # 1 最外缘和后脑：整圈头发按高度缩放
    for it in range(3):
        kx=[]
        for sg,nm in ((-1,'侧右_宽'),(1,'侧左_宽')):
            e=np.nanmax([env(s['V']*1000,tri(s),Z,X(sg))[1] for s in outer if s['name'][0]=='侧' or (s['name'][0]=='碎')]+[np.zeros(len(Z))],axis=0); tip=D[nm]['V'][:,2].min()*1000
            k=curve('O',Z)/np.maximum(e,1); k[(Z<tip+3)]=np.nan; k[Z>1575]=np.nan; k=fill(k); kx.append(gf(k,1.2)*(1-sm(1540,1572,Z))+sm(1540,1572,Z))
        bk=[s for s in outer if s['name'][0]=='后' and '飘' not in s['name']]; e0_,e=[np.nanmax([env(s['V']*1000,tri(s),Z,f)[1] for s in bk]+[np.zeros(len(Z))],axis=0) for f in (lambda x,y:y,lambda x,y:(y+10)*DC/(DC-np.abs(x))-10)]      # 正侧面看，离镜头近的发束会探出来一点，按透视后的最外缘算
        m=(Z>1330)&(Z<1500); rt=np.median(e[m]/e0_[m]) if it==0 else rt; ky=curve('B',Z)*rt/np.maximum(e,1); ky[(Z<1279)|(Z>1570)]=np.nan; ky=gf(fill(ky),1.5); ky=1+(ky-1)*(1-sm(1550,1580,Z))
        for s in outer+inner:
            q=[]
            for P in pts(s):
                P=P.copy(); z=P[:,2]*1000; w=sm(-40,20,P[:,1]*1000); kk=np.where(P[:,0]<0,np.interp(z,Z,kx[0]),np.interp(z,Z,kx[1])); c=sm(0,60,np.abs(P[:,0])*1000)
                P[:,0]*=1+(kk-1)*c; P[:,1]=np.where(P[:,1]>0,P[:,1]*(1+(np.interp(z,Z,ky)-1)*sm(20,80,P[:,1]*1000)),P[:,1]); q.append(P)
            put(s,q)
    TB=np.concatenate([s['V'][tri(s)] for s in outer if s['name'][0]=='后' and '飘' not in s['name']]); TB=TB[(TB[:,:,1].min(1)>.05)]
    for s in outer:                                   # 后面两条弯线：贴着后脑的表面，只高出一点点，两头沉进去；侧面看不出台阶
        if '飘' not in s['name']: continue
        V=s['V']; z=V[:,2]*1000; a,b=z.min(),z.max(); w=sm(a-2,a+14,z)*(1-sm(b-30,b,z)); u=s['uv'][:,0]; back=np.arange(len(V))%s['K']>=s['no']; MR=TB*np.array([1,-1,1]); k=sm(0,.6,u if '右' in s['name'] else 1-u); s['ow']=s['ow']*sm(.3,.7,k)      # 只有靠外的一边是那条弯线，靠里的一边沉下去
        for i in range(len(V)):
            y=ahead(MR,V[i,0],V[i,2])
            if y is not None: V[i,1]=-y+(-1.5 if back[i] else -1.6+w[i]*(3.0*k[i]+.6*(1-(2*u[i]-1)**2)))/1000
        put(s,[V]+([s['CP']] if 'CP' in s else []))
    # 2 鬓发：长片从头带下方到尖端是完整的一片，外缘 E、内缘 IN、前后缘 F R、半侧外轮廓 Us 都由它给；短片只是浮在它上面的一个小尖
    for sg,c in ((-1,'右'),(1,'左')):
        L,K=D['鬓%s_长'%c],D['鬓%s_短'%c]; E=curve('E',Z); T=tri(L); mu=(Z>1500)&(Z<1552)
        def fitx(s,Eo,Ei,w,top):
            lo,hi=map(fill,env(s['V']*1000,tri(s),Z,X(sg))); ei=lo*(1-w)+Ei*w; q=[]
            for P in pts(s):                          # 正面的横坐标：按离内外缘的比例贴到两条曲线之间
                P=P.copy(); z=P[:,2]*1000; x=P[:,0]*sg*1000*fx(P[:,1]*1000); l,h=np.interp(z,Z,lo),np.interp(z,Z,hi); t=np.clip((x-l)/np.maximum(h-l,.5),0,1)
                a,b=np.interp(z,Z,ei),np.interp(z,Z,Eo); g=1-sm(top-25,top,z); P[:,0]=sg*(x+(a+t*(b-a)-x)*g)/fx(P[:,1]*1000)/1000; q.append(P)
            put(s,q)
        def mvy(s,dy): put(s,[np.c_[P[:,0],P[:,1]+np.interp(P[:,2]*1000,Z,dy)/1000,P[:,2]] for P in pts(s)])
        e0=fill(env(L['V']*1000,T,Z,lambda x,y:u31(sg*x,y))[1])
        for it in range(6):
            fitx(L,E,np.minimum(IN(Z),E),1-sm(1445,1475,Z),1580)
            if it==5: break
            yl,yh=map(fill,env(L['V']*1000,T,Z,lambda x,y:y)); yf0=yl if it==0 else yf0; yr0=yh if it==0 else yr0; fr=-3.*np.log(np.exp(-yf0/3.)+np.exp(-F(Z)/3.)); fr=gf(np.where(Z<1425,F(Z),fr),4); wr=1-sm(1430,1500,Z); rr=yr0*(1-wr)+R(Z)*wr; q=[]
            for P in pts(L):
                P=P.copy(); z=P[:,2]*1000; y=P[:,1]*1000; a,b=np.interp(z,Z,yl),np.interp(z,Z,yh); t=np.clip((y-a)/np.maximum(b-a,.5),0,1); f_=np.interp(z,Z,fr); n=f_+t*np.maximum(np.interp(z,Z,rr)-f_,0); X0=P[:,0]*fx(y); P[:,1]=(y+(n-y)*(1-sm(1530,1565,z)))/1000; P[:,0]=X0/fx(P[:,1]*1000); q.append(P)
            put(L,q); eL=fill(env(L['V']*1000,T,Z,lambda x,y:u31(sg*x,y))[1]); m=(Z>1288)&(Z<1430)
            best=min(((np.abs(eL[m]-(A-drop(Z[m],1455.,d,165.,p))).max(),A,d,p) for A in np.arange(148,153.6,.25) for d in np.arange(10,24,.5) for p in np.arange(1.7,3.8,.1)),key=lambda r:r[0])
            hp=min(((np.abs(e0[mu]-arch(Z[mu],best[1],1455.,h,p)).max(),h,p) for h in np.arange(135,190,1.) for p in np.arange(1.8,3.4,.05)),key=lambda r:r[0]); Us=arch(Z,best[1],1455.,hp[1],hp[2])-drop(Z,1455.,best[2],165.,best[3])
            dy=-(Us-eL)/SL; dy=np.where(Z<1288,np.interp(1288,Z,dy),dy); mvy(L,gf(dy,3)*(1-sm(1515,1550,Z)))
        print('半侧外轮廓 A %.1f 误差 %.2f mm，上段误差 %.2f'%(best[1],best[0],hp[0]))
        # 短片：横向按 KF KR，前后贴着长片的表面，根部沉在里面，慢慢浮出来
        kt=K['V'][:,2].min()*1000; kf=lambda z:IN(z)+1.8+3.2*np.clip((1440-z)/(1440-kt),0,1)**2; Eo=np.maximum(KR(Z,kt,kf(kt)),kf(Z)); Eo=np.minimum(Eo,E-9.); fitx(K,Eo,np.minimum(kf(Z),Eo-3*(Z>kt+5)),np.ones(len(Z)),1700); V=K['V']; z=V[:,2]*1000; TL=L['V'][T]; back=np.arange(len(V))%K['K']>=K['no']; uu=K['uv'][:,0]
        for i in range(len(V)):
            y=ahead(TL,V[i,0],V[i,2])
            if y is None: continue
            r=np.clip((1462-z[i])/(1462-kt),0,1); lens=2.4*(1-r)**.6*(1-(2*uu[i]-1)**2); up=1.1*(1-sm(1436,1462,z[i]))*(1-.7*sm(.7,1,r))-3.*sm(1440,1475,z[i]); yn=y*1000+(1.2 if back[i] else -up-lens*(1-sm(1440,1470,z[i])))
            x_=sg*V[i,0]*1000; lm=np.interp(z[i],Z,Us)-.3-1.*(1-sm(1395,1425,z[i])); yy=yn
            for _ in range(5): yy+=(u31(x_,yy)-lm)/SL
            V[i,1]=max(yn,yy)/1000
        put(K,[V]+([K['CP']] if 'CP' in K else [])); K['ow']=np.interp(uu,[0,.5,.75],[1,1,0])*(1-sm(1402,1432,z))*sm(kt-2,kt+18,z)
    return S
