# 鞋袜.blend（shoes2/，只读）→ shoes2/feet.npz，按当前身体（BD）的左踝切面对位；补袜褶线、横带边线；把站地抬高写进 outfit.json
# 键：names、mats、subs；每件 名_P（左脚在身体上的位置，米）、名_F（四边面）；鞋另有 鞋_C（每面每角的颜色，乘在底色上）
import sys,json; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=R+'shoes2/鞋袜.blend'); D=bpy.data; dg=bpy.context.evaluated_depsgraph_get(); sh,so,ln=(D.objects[k] for k in('鞋_L','袜_L','鞋_细线_L')); c0=np.array(sh['踝中心']); lift=float(sh['鞋底离脚底'])
def ev1(o):
    """细分一档的网格：圆头不出棱角"""
    ms=[m_ for m_ in o.modifiers if m_.type=='SUBSURF']; lv=[m_.levels for m_ in ms]; [setattr(m_,'levels',1) for m_ in ms]; bpy.context.view_layer.update(); m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); [setattr(m_,'levels',l) for m_,l in zip(ms,lv)]; bpy.context.view_layer.update(); return m
def arr(m): return np.array([v.co[:] for v in m.vertices]),np.array([p.vertices[:] for p in m.polygons])
def ev(o): m=o.evaluated_get(dg).to_mesh(); return m,*arr(m)
# 对位：有 BD/foot.json 就用那只脚的转动和平移（和脚严丝合缝），没有就按踝口切面中心
b=np.load(BD+'body.npz'); v,f=b['v'],b['f']; RT=np.eye(3)
if os.path.exists(BD+'foot.json'): q=json.load(open(BD+'foot.json')); c_,s_=np.cos(q['rz']),np.sin(q['rz']); RT=np.array(((c_,-s_,0),(s_,c_,0),(0,0,1.))); mv=np.array(q['t']); print('鞋袜：跟着脚转 %.2f 度'%np.degrees(q['rz']))
else: E=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,3]],f[:,[3,0]]]; p,q=v[E[:,0]],v[E[:,1]]; k=((p[:,2]-c0[2])*(q[:,2]-c0[2])<0)&(p[:,0]>0)&(p[:,0]<.2); t=(c0[2]-p[k,2])/(q[k,2]-p[k,2]); x=p[k]+t[:,None]*(q[k]-p[k]); mv=.5*(x.min(0)+x.max(0))-c0; mv[2]=0
mvf=lambda X:X@RT.T+mv
# 袜口按这具身体的小腿放松：每个方向量出还差多少，往外让，向下渐渐收回；最外一层离腿 1.4 毫米，翻进去的一层 0.4 毫米
LG=v+0; kf=(v[f][:,:,0].min(1)>0)&(v[f][:,:,2].max(1)<.20)&(v[f][:,:,2].min(1)>.085); TL=BVHTree.FromPolygons(LG.tolist(),f[kf].tolist()); AN=np.linspace(-np.pi,np.pi,73); GR=np.zeros(73); ax=mvf(c0)
def polar(X): d_=X[:,:2]-ax[:2]; return np.arctan2(d_[:,0],-d_[:,1]),np.linalg.norm(d_,axis=1)
def loosen(X):                       # X 已搬到身体位置
    a_,r=polar(X); w=np.clip((X[:,2]-.085)/.022,0,1); w=w*w*(3-2*w); g=np.interp(a_,AN,GR)*w; Y=X.copy(); Y[:,:2]+=(X[:,:2]-ax[:2])/r[:,None]*g[:,None]; return Y
def measure(X,inner):
    a_,r=polar(X); need=np.zeros(len(X))
    for i,x_ in enumerate(X):
        if x_[2]<.100: continue
        u=np.array((np.sin(a_[i]),-np.cos(a_[i]),0)); h=TL.ray_cast(Vector((ax[0]+u[0]*.12,ax[1]+u[1]*.12,x_[2])),Vector(-u))
        if h[0]: need[i]=np.linalg.norm((np.array(h[0])-ax)[:2])+(.0004 if inner[i] else .0014)-r[i]
    g=np.array([max(0,need[np.abs((a_-b_+np.pi)%(2*np.pi)-np.pi)<.20].max(initial=0)) for b_ in AN]); e=np.r_[g[-7:-1],g,g[1:7]]; e=np.convolve(e,np.ones(7)/7,'same')[6:-6]; return np.maximum(e,0)
# 圆头：正面看不是方盒子。脚坐标 u=跟到尖（毫米）、s=往外侧；鞋头这段两侧的底边往上弯、鞋帮往上收、鞋尖略翘，转角都是圆的
PHI=np.radians(7); Du,Su=np.array([np.sin(PHI),-np.cos(PHI),0]),np.array([np.cos(PHI),np.sin(PHI),0]); Oo=np.array([.061435,.000483,0]); smo=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1)); SH0=arr(sh.data)[0]; us=(SH0-Oo)@Du*1000+42; ss=(SH0-Oo)@Su*1000; ub=np.arange(-8,216,4.); lo_=np.array([ss[np.abs(us-a)<5].min() if (np.abs(us-a)<5).any() else np.nan for a in ub]); hi_=np.array([ss[np.abs(us-a)<5].max() if (np.abs(us-a)<5).any() else np.nan for a in ub]); g_=~np.isnan(lo_); lo_,hi_=np.interp(ub,ub[g_],lo_[g_]),np.interp(ub,ub[g_],hi_[g_]); uend=us.max()
for _ in range(6): lo_[1:-1]=.25*lo_[:-2]+.5*lo_[1:-1]+.25*lo_[2:]; hi_[1:-1]=.25*hi_[:-2]+.5*hi_[1:-1]+.25*hi_[2:]
wb=(hi_-lo_).max()/2
def toe(X):
    u=(X-Oo)@Du*1000+42; s=(X-Oo)@Su*1000; z=X[:,2]*1000+12.3; w=smo((u-88)/62); a,b_=np.interp(u,ub,lo_),np.interp(u,ub,hi_); c=np.interp(u,ub,(lo_+hi_)/2); c=np.where(u>165,np.interp(165,ub,(lo_+hi_)/2)*(1-smo((u-165)/45)*.0)+0,c); h=wb; r=np.clip((s-c)/h,-1.05,1.05); H=np.clip(z/48,0,1)
    s2=c+(s-c)*(1-w*(.20*H**1.1*np.abs(r)**.6+.13*np.clip(1-z/11,0,1)**1.6)); rs=np.minimum(np.abs(r),.92)/.92; z2=z+w*(6.0*rs**2.7*np.clip(1-z/40,0,1)**.8)+5.0*smo((u-(uend-70))/70)**1.5*np.clip(1-z/45,.0,1)-w*3.2*H*np.clip(z/30,0,1)*0
    return X+Su*((s2-s)/1000)[:,None]+np.array((0,0,1.))*((z2-z)/1000)[:,None]
def resample(q,n): s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,s[-1],n); return np.stack([np.interp(u,s,q[:,j]) for j in range(3)],1)
def tube(q,r,ends=.15):
    """细线：四棱小管，两头收尖"""
    n=len(q); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; a=np.cross(t,[.13,.31,.94]); a/=np.linalg.norm(a,axis=1)[:,None]; c=np.cross(t,a); rr=r*np.clip(np.sin(np.linspace(0,np.pi,n))*(1.25 if ends<.5 else 9),ends,1); h=np.radians([0,90,180,270]); P=(q[:,None]+rr[:,None,None]*(a[:,None]*np.cos(h)[None,:,None]+c[:,None]*np.sin(h)[None,:,None])).reshape(-1,3); I=np.arange(n*4).reshape(n,4); J=np.roll(I,-1,1)
    return P,np.stack([I[:-1],I[1:],J[1:],J[:-1]],-1).reshape(-1,4)
out={}; names=[]; mats=[]; subs=[]
def put(n,P,F,mt,sb,**kw): names.append(n); mats.append(mt); subs.append(sb); P=toe(P); out[n+'_P']=loosen(mvf(P)) if '袜' in n else mvf(P); out[n+'_F']=F; out.update({n+'_'+k_:v_ for k_,v_ in kw.items()})
P,F=arr(so.data); inn=np.arange(len(P))>=19*22+22; GR=measure(mvf(P),inn); print('鞋袜：袜口按小腿让出最多 %.1f mm'%(GR.max()*1e3)); SP=P; F0_=F.copy(); P,F=arr(ev1(so)); print('鞋袜：细分后前面的点就是原来的点，最多差 %.2f mm'%(np.linalg.norm(P[:len(SP)]-SP,axis=1).max()*1e3)); put('袜',P,F,'sock',0,FL=F0_)
CP_,CF_=arr(sh.data); cmi=np.array([p_.material_index for p_ in sh.data.polygons]); CC_=np.array([c.color[:3] for c in sh.data.color_attributes['Col'].data]).reshape(-1,4,3); cpt=np.array([a_.value for a_ in sh.data.attributes['part'].data]); SM_=ev1(sh); P,F=arr(SM_); mi=np.array([p_.material_index for p_ in SM_.polygons]); F0=F.copy(); F=F.copy()
for t_ in (8,):                       # 鞋跟那一块面朝里，翻过来才有描边
    k_=np.array([a_.value for a_ in SM_.attributes['part'].data])==t_; q_=P[F[k_]]; nn=np.cross(q_[:,2]-q_[:,0],q_[:,3]-q_[:,1]); s_=(nn*(q_.mean(1)-P[np.unique(F[k_])].mean(0))).sum(); print('鞋袜：鞋跟朝向','朝里，已翻' if s_<0 else '正常'); F[k_]=F[k_][:,::-1] if s_<0 else F[k_]; ck=cpt==t_; CF_[ck]=CF_[ck][:,::-1] if s_<0 else CF_[ck]; hl_=k_&(s_<0)
C=np.array([c.color[:3] for c in SM_.color_attributes['Col'].data]).reshape(-1,4,3); C[hl_]=C[hl_][:,::-1]
for n,k_,mt in(('鞋',mi==0,'shoe'),('扣',mi==1,'buckle')):
    u=np.unique(F[k_]); mp=np.full(len(P),-1); mp[u]=np.arange(len(u)); put(n,P[u],mp[F[k_]],mt,0,FL=mp[CF_[cmi==(0 if mt=='shoe' else 1)]],**({'C':C[k_],'CL':CC_[cmi==0]} if mt=='shoe' else {}))
# 原有四条细线：按连通片拆开
P,F=arr(ln.data); par=np.arange(len(P))
def fd(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
for a in F: [par.__setitem__(fd(int(a[j])),fd(int(a[0]))) for j in(1,2,3)]
r_=np.array([fd(i) for i in range(len(P))]); back=[]
for u in np.unique(r_):
    k_=r_==u; z=P[k_]; nm='线_袜口' if z[:,2].min()>.10 else '线_底' if z[:,2].max()<.02 else '线_后缝' if np.ptp(z[:,0])<.004 else '线_鞋口'; mp=np.full(len(P),-1); mp[k_]=np.arange(k_.sum()); (back.append(z.reshape(-1,4,3).mean(1)) if nm=='线_后缝' else put(nm,z,mp[F[k_[F[:,0]]]],'mline',0,FL=(lambda q:np.concatenate([np.stack([q[:,h],q[:,(h+1)%4],np.roll(q,-1,0)[:,(h+1)%4],np.roll(q,-1,0)[:,h]],1) for h in range(4)]))(np.arange(len(z)).reshape(-1,4)[::3])))
# 横带一圈边：带面（part 2）和包边（part 3）的交界，落在细分后的真实面上
m,P,F=ev(sh); N=np.array([a.normal[:] for a in m.vertices]); pt=np.array([a.value for a in m.attributes['part'].data]); eg={}
for fi,a in enumerate(F):
    for j in range(4): eg.setdefault(tuple(sorted((int(a[j]),int(a[(j+1)%4])))),[]).append(pt[fi])
nb={}
for (a,c),s in eg.items():
    if sorted(s)==[2,3]: nb.setdefault(a,[]).append(c); nb.setdefault(c,[]).append(a)
en=[a for a in nb if len(nb[a])==1]; L=[en[0]]; pr=None
while True:
    w=[a for a in nb[L[-1]] if a!=pr]; pr=L[-1]
    if not w: break
    L.append(w[0])
q=P[L]+N[L]*.00012; q=resample(q,90)
for _ in range(2): q[1:-1]=.25*q[:-2]+.5*q[1:-1]+.25*q[2:]
import lines as ln; NQ=np.array([N[np.argmin(np.linalg.norm(P-a,axis=1))] for a in q]); p_,f_,_=ln.ribbon(q,NQ,.0011,taper=.06,lift=.0005,n=90); put('线_横带',p_,f_,'mline',0)
for q_ in back:                       # 后缝：扁条，两头渐细
    NQ=np.array([N[np.argmin(np.linalg.norm(P-a,axis=1))] for a in q_]); p_,f_,_=ln.ribbon(q_,NQ,.0010,taper=.25,lift=.0004,n=26); put('线_后缝',p_,f_,'mline',0)
# 袜褶：两道松褶下面凹进去的那条线（褶的位置照 几何.py 的 FOLD，圈×列 = 19×22）
G=SP[:19*22].reshape(19,22,3); m,P,F=ev(so); T=BVHTree.FromPolygons(P.tolist(),F.tolist())
for nm,r0,cc,sk,d0,d1 in(('前',6.9,11.8,.16,-1.9,3.3),('后',8.6,.4,-.13,-2.6,2.2)):
    q=[]
    for d_ in np.linspace(d0,d1,26):
        r=r0+sk*d_+1.45; c=(cc+d_)%22; i,j=int(r),int(c); a,e=r-i,c-j; q.append((G[i,j]*(1-a)+G[i+1,j]*a)*(1-e)+(G[i,(j+1)%22]*(1-a)+G[i+1,(j+1)%22]*a)*e)
    q=np.array(q); s=[]
    for a in q: h=T.find_nearest(Vector(a)); n_=np.array(h[1]); n_=n_ if n_@(a-G.mean((0,1))*(1,1,0)-np.array((0,0,a[2])))>0 else -n_; s.append(np.array(h[0])+n_*.00012)
    s=resample(np.array(s),26); s[1:-1]=.25*s[:-2]+.5*s[1:-1]+.25*s[2:]; NS_=np.array([np.array(T.find_nearest(Vector(a))[1]) for a in s]); NS_*=np.sign((NS_*(s-G.mean((0,1)))*(1,1,0)).sum(1))[:,None]; p_,f_,_=ln.ribbon(s,NS_,.0011,taper=.5,lift=.0004,n=26); put('线_袜褶'+nm,p_,f_,'mline',0)
np.savez(R+'shoes2/feet.npz',names=np.array(names),mats=np.array(mats),subs=np.array(subs),lift=lift,**out)
J=json.load(open(R+'outfit.json',encoding='utf8'))
for it in J['items']:
    if it['name']=='footwear': it['lift_m']=round(lift,5); it['lift_note']='鞋底比脚底低这么多（米）：穿着时整个人（骨架根）抬高 lift_m，脱掉时放回 0'
json.dump(J,open(R+'outfit.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
lo=min(out[n+'_P'][:,2].min() for n in names); print('鞋袜：对位搬动 %s mm，抬高 %.2f mm，最低点 %.2f mm'%((mv*1e3).round(2),lift*1e3,lo*1e3)); print('鞋袜面数（单脚）',{n:len(out[n+'_F']) for n in names})
