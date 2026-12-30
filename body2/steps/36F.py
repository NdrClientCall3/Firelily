# 躯干改形（照 296–312、1504–1576 秒的做法：整圈整圆，再大半径抓取，边转边看）。只挪点
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from body import *
b=Whole('36'); b.cen(); g=b.grab; ss=lambda x,a,c:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(c-a)))); OR={v[b.L].decode():np.array(v.co) for v in b.bm.verts}
TR=[['C0','C1','AC','C1o','C2o','C3o','BC','C3','C4'],['X%d'%i for i in range(9)],['W0','W1','AW','W1o','W2o','W3o','BW','W3','W4'],['P%d'%i for i in range(9)],['Q%d'%i for i in range(9)],['H0','T2','T3','T4','T5','T6','T7','T8','H4']]
YC=.57                                                                                                       # 最宽点在前后中间略靠后
def sec(z,k=1.0,nf=2.0,nb_=2.05):
    """这一高度的躯干截面：前半、后半各一段椭圆，按弧长均分成 16 段（半边 17 点）"""
    a,f,r=I_('o',z)*k,I_('f',z),I_('b',z); c=f+(r-f)*YC; bf,bb=(c-f)*k,(r-c)*k; t=np.linspace(0,math.pi/2,300); out=[]
    for bq,n,sg in((bf,nf,-1),(bb,nb_,1)):
        x=a*np.sin(t)**(2/n); y=bq*np.cos(t)**(2/n); L=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]; q=np.linspace(0,L[-1],9); out.append(np.stack([np.interp(q,L,x),c+sg*np.interp(q,L,y)],1))
    return np.r_[out[0],out[1][::-1][1:]]
def setrow(row,w,k=1.012):
    for j,n in enumerate(row):
        v=b.v(n); p=sec(v.co.z,k)[j]; q=np.array([p[0],p[1],v.co.z]); u=w[j] if np.ndim(w) else w; v.co=Vector(np.array(v.co)*(1-u)+q*u); b.clip(v)
rows=[midrow(TR[0],TR[1],False)]
for i in range(1,5): rows+=[openrow(TR[i]),midrow(TR[i],TR[i+1],False)]
for i,r in enumerate(rows[:-1]): setrow(r,1.0 if i else .92)
j=np.arange(17); wq=np.where((j<=2)|(j>=14),.75,1.0); setrow(rows[-1],wq); wt=np.interp(j,[0,2,4,8,12,14,16],[.25,.45,.85,1,.85,.45,.25]); setrow(openrow(TR[5]),wt)       # 往腿根过渡
# 胸廓上半：前后各一整片鼓面，往肩和腋下斜着过渡
AU=lambda z:float(np.interp(z,[1.06,1.10,1.15,1.20,1.24],[.100,.107,.124,.138,.120]))
arm={'%s%d'%(p,i) for p in('Aa','Ab','Ac','Ad','Ae') for i in range(16)}
for v in b.bm.verts:
    n=v[b.L].decode(); x,y,z=v.co
    if n in arm or n[:2] in('h:','f:') or not 1.085<z<1.236 or x>.105: continue
    if n in rows[0]: continue
    w=(1-ss(x,.066,.104))*(1-ss(z,1.205,1.236)); a=AU(z); f,r=I_('f',z),I_('b',z); c=f+(r-f)*YC; d=math.sqrt(max(.02,1-(x/a)**2)); ty=c-(c-f)*1.01*d if y<c else c+(r-c)*1.01*d; v.co.y=y+(ty-y)*w
b.smooth((.070,-.050,1.140),.055,.30,2); b.smooth((.070,.040,1.150),.050,.30,2)
# ---- 大半径抓取 ----
g((.040,-.075,1.095),(0,-.0016,0),.070)                                                                       # 胸廓整片鼓起，左右连着
g((.050,-.062,1.000),(-.0006,.0046,0),.036); g((.020,-.075,.985),(0,.0014,0),.028); g((.080,-.030,.995),(-.0028,.0016,0),.036)              # 肋弓下面一道浅收，两侧深一点
g((.030,-.074,.838),(0,-.0032,0),.050); g((0,-.074,.905),(0,.0010,0),.030)                                     # 小腹轻轻鼓一点
g((.058,.046,1.150),(.0010,.0052,0),.038); g((.046,.050,1.115),(0,.0028,0),.032); g((.075,.036,1.090),(0,-.0014,0),.026)        # 肩胛两片浅起伏，下缘收住
g((.058,.044,.795),(0,.0052,0),.048); g((.058,.046,.755),(.0006,.0056,.0008),.040)                              # 臀左右圆润
g((.070,.040,.695),(0,-.0016,0),.032)                                                                         # 下缘顺进大腿后侧
back=[r for r in rows]+[openrow(TR[0])]                                                                      # 脊柱两侧的长条肌肉微鼓，中线一道浅沟；到臀中间接着往下
for r in back:
    z=b.v(r[16]).co.z; k=float(np.interp(z,[.74,.78,.82,.86,.90,.96,1.05,1.12],[1.6,1.3,.7,.55,.8,1.,1.,.8])); 
    for n,d in((16,-2.6),(15,.4),(14,1.7),(13,1.2)): b.v(r[n]).co.y+=d*k/1e3
for n,d in(('C4+M4',-2.0),('#C3+C4+M3+M4',.6),('C3+M3',1.2),('M4',-1.2)): b.v(n).co.y+=d/1e3
g((0,.052,.735),(0,-.0060,0),.026); g((0,-.074,.742),(0,.0050,0),.030)                                        # 前后中间收进腿根
b.inflate((.134,-.004,1.172),.036,.0016)                                                                      # 三角肌一点圆
# ---- 大腿：截面前面圆鼓、后面略扁，对新底图 ----
def legsec(ns,w,k=1.018):
    V=[b.v(n) for n in ns]; P=np.array([v.co[:] for v in V]); zf,zb_,zo,zi=P[4,2],P[12,2],P[8,2],P[0,2]; f,r,o_,i_=I_('f',zf),I_('b',zb_),I_('o',zo),I_('i',zi); cx,cy=(o_+i_)/2,(f+r)/2; rx,ry=(o_-i_)/2*k,(r-f)/2*k
    for q,v in enumerate(V):
        t=math.radians(180+22.5*q); c,s=math.cos(t),math.sin(t); n=2.0 if s<=0 else 2.22; p=np.array([cx+rx*math.copysign(abs(c)**(2/n),c),cy+ry*math.copysign(abs(s)**(2/n),s),v.co.z]); v.co=Vector(np.array(v.co)*(1-w)+p*w)
for ns,w in((midrow(G8('T'),G8('Da')),.45),(ring16(G8('Da')),.75),(midrow(G8('Da'),G8('U')),1),(ring16(G8('U')),1),(midrow(G8('U'),G8('Va')),1),(ring16(G8('Va')),1),(midrow(G8('Va'),G8('I')),.8)): legsec(ns,w)
b.smooth((.060,.045,.735),.045,.30,2); b.smooth((.060,-.050,.735),.045,.30,2); b.smooth((.100,-.005,.735),.070,.40,5); b.smooth((.085,.045,.730),.050,.35,3); b.smooth((.085,-.050,.730),.050,.35,3); b.smooth((.010,-.066,.728),.032,.40,3)
lk=[v[b.L].decode() for v in b.bm.verts if v.co.z>1.236]
g((.118,-.008,.748),(.0055,0,0),.062); g((.114,-.008,.700),(.0016,0,0),.045)                              # 胯外侧到大腿一条顺弧，不凹
b.smooth((0,-.080,1.02),.16,.12,2,lk); 
if __name__=='__main__':
    b.save('36F')
