# 头发建模的底层：一张引导面 Σ（发帽，教程第 1 步）+ 在它上面裁片、劈缝、错层、加厚（第 2~7 步）
# 坐标 Blender：Z 上，脸朝 -Y，她的左 +X，米。方位角 th：0 正前，正数往她的左边，180 正后。s：0 发旋 → 1 圆顶结束 → 再往下是垂直落
import numpy as np
sm = lambda x, a=0., b=1.: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
D2 = np.pi/180
# a 半宽，bf0/bf1 圆顶和下垂段的前半深，bb 后半深，z0 圆顶结束的高度，c 圆顶高，n 圆顶饱满度，yp 发旋的 y，yc 下半截中心的 y
SIG = dict(a=.1535, bf0=.146, bf1=.104, bb=.139, z0=1.418, c=.1895, n=2.28, yp=.012, yc=-.012, L=.2, zf=(1.415, 1.51), belly=.012)
def zs(s, P):
    f = np.minimum(s, 1)*np.pi/2; return P['z0']+P['c']*np.cos(f)**(2/P['n'])-np.maximum(s-1, 0)*P['L']
def sz(z, P):
    z = np.asarray(z, float); u = np.clip((z-P['z0'])/P['c'], 0, 1); return np.where(z < P['z0'], 1+(P['z0']-z)/P['L'], np.arccos(u**(P['n']/2))/(np.pi/2))
def pos(th, s, P):
    th = np.asarray(th, float)*D2; f = np.minimum(s, 1)*np.pi/2; r = np.sin(f)**(2/P['n']); z = zs(s, P); fall = np.maximum(s-1, 0)*P['L']
    r = r*(1+P['belly']*np.sin(np.clip(fall/.10, 0, 1)*np.pi))                                     # 下垂段微微鼓一点，不是直线
    bf = P['bf1']+(P['bf0']-P['bf1'])*sm(z, *P['zf']); c = np.cos(th); k = P.get('sq', 2.)           # sq > 2 时截面偏方
    si = np.sign(np.sin(th))*np.abs(np.sin(th))**(2/k); co = np.sign(c)*np.abs(c)**(2/k)
    y0 = P['yp']+(P['yc']-P['yp'])*sm(r, 0, 1); return np.stack([P['a']*r*si, y0-np.where(c > 0, bf, P['bb'])*r*co, z], -1)
def surf(th, s, P, off=0.):
    """Σ 上的点沿法线挪 off"""
    th, s, off = np.broadcast_arrays(np.asarray(th, float), np.asarray(s, float), np.asarray(off, float)); s = np.maximum(s, 1e-3); e = 2e-3; off = off*sm(s, *P.get('ramp', (-.02, .36)))      # 到发旋所有片收成一张面
    if P.get('lift'):                                                             # 盖在头带上面的一段抬高，让出头带的厚度
        z_ = zs(s, P); a_ = np.abs((th+180) % 360-180); off = off+P['lift']*(1-sm(a_, 72, 100))*sm(z_, 1.435, 1.50)*sm(s, .10, .52)
    p = pos(th, s, P); du = pos(th+.4, s, P)-pos(th-.4, s, P); dv = pos(th, s+e, P)-pos(th, np.maximum(s-e, 1e-4), P)
    n = np.cross(dv, du); l = np.linalg.norm(n, axis=-1, keepdims=True); n = np.where(l > 1e-12, n/np.maximum(l, 1e-12), [0, 0, 1.]); w = sm(s, .0, .06)[..., None]; n = n*w+np.array([0, 0, 1.])*(1-w); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    q = p+n*off[..., None]; t = sm(q[..., 2], 1.565, 1.592)*(1-sm(q[..., 1], .02, .05)); q[..., 2] += t*(-.0030*np.exp(-(q[..., 0]/.016)**2)+.0012*np.exp(-((np.abs(q[..., 0])-.036)/.020)**2))      # 中缝：顶上一条浅沟，两边微微拱起
    return q, n
def curve(pts, P):
    """边界线：[(z, th)…] 从上到下，平滑（pchip），返回 th(s)"""
    x = sz(np.array([p[0] for p in pts]), P); y = np.array([p[1] for p in pts], float); o = np.argsort(x); x, y = x[o], y[o]
    if len(x) == 1: return lambda s: np.full(np.shape(s), y[0])
    h = np.diff(x); d = np.diff(y)/h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x)-1):
        if d[i-1]*d[i] > 0: w1, w2 = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (w1+w2)/(w1/d[i-1]+w2/d[i])
    def f(s):
        s = np.asarray(s, float); i = np.clip(np.searchsorted(x, s)-1, 0, len(h)-1); t = (s-x[i])/h[i]; t_ = np.clip(t, 0, 1); a, b = y[i], y[i+1]; H = h[i]
        v = (1+2*t_)*(1-t_)**2*a+t_*(1-t_)**2*H*m[i]+t_*t_*(3-2*t_)*b+t_*t_*(t_-1)*H*m[i+1]; return v+np.where(t > 1, (s-x[-1])*m[-1], 0)+np.where(t < 0, (s-x[0])*m[0], 0)
    X = np.linspace(-.4, 2.4, 2801); Y = f(X); k = np.exp(-.5*(np.arange(-150, 151)/48.)**2); k /= k.sum(); Y = np.convolve(np.pad(Y, 150, mode='reflect', reflect_type='odd'), k, 'valid')      # 控制点之间拐得急的地方抹顺，近看不是折线
    return lambda s: np.interp(s, X, Y)
class Mesh:
    def __init__(s, name, mat='hair'): s.name, s.mat, s.V, s.F, s.A, s.UV, s.J = name, mat, [], [], {}, [], []
    def add(s, p, uv, w, **a):
        for k in set(s.A)|set(a): s.A.setdefault(k, [0.]*len(s.V)).append(float(a.get(k, 0.)))
        s.V.append(np.asarray(p, float)); s.UV.append(uv); s.J.append(w); return len(s.V)-1
    def quad(s, a, b, c, d):
        q = [a, b, c, d]; o = [x for i, x in enumerate(q) if x != q[i-1]]
        if len(set(o)) >= 3: s.F.append(o)
def panel(name, P, bounds, slits, fingers, z0, rows, off=0., T=.0022, chains=None, inner=0., cols=6, dens=(1., {}), open_=(True, True), under=True, vpow=.76, bang=0., tz=None, trim=None):
    """一张片：bounds K+1 条边界线，slits 中间 K-1 条缝开始的高度，fingers K 缕。缝以上是连着的整面，缝以下各自收成尖。
    finger 字段：z 尖的高度，th 尖的方位，off 缝以下往外抬多少（负 = 压在下面），bend 末端往里带多少，p 收尖的快慢，T 厚，H 鼓面，
    tl/tr 往左右邻居下面多伸几度，blunt 齐口宽度比例，cols 横向格数，side/sw 画影子的一侧和宽，chain 骨链名"""
    M = Mesh(name); K = len(fingers); B = [curve(b, P) for b in bounds]; s0 = float(sz(z0, P))*(z0 < 1.6059); N = int(round(rows*dens[0])); zmax = min(f['z'] for f in fingers); send = sz(zmax, P)
    # 行按真实弧长布：圆顶和下垂段交界处 s 走一点高度就掉很多，按 s 均分会折；发旋一圈和发尾再密一些
    g_ = 1-np.cos(np.linspace(0, np.pi/2, 3000)); g_ = np.concatenate([1-g_[::-1], np.linspace(1, 2.4, 4000)[1:]]); q_ = pos(100., g_, P); AL = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q_, axis=0), axis=1))]); toL = lambda x: np.interp(x, g_, AL); toS = lambda l: np.interp(l, AL, g_)
    l_ = np.linspace(toL(s0), toL(send), 4000); w_ = (.45+.55*sm(l_, 0, .06))*(1-.40*sm((l_-l_[0])/(l_[-1]-l_[0]), .45, .92)); c_ = np.concatenate([[0], np.cumsum(1/w_[1:])]); S = toS(np.interp(np.linspace(0, c_[-1], N+1), c_, l_)); S[0] = s0; S[-1] = send
    sl = np.array([-1. if open_[0] else 9.]+[float(sz(z, P)) for z in slits]+[-1. if open_[1] else 9.])
    top_id, und_id = {}, {}                                                      # 共用边：(缝号, 行) → 点
    out = []
    for i, f in enumerate(fingers):
        st = float(sz(f['z'], P)); a, b = max(sl[i], s0), max(sl[i+1], s0); a = min(a, st-1e-3) if sl[i] < 9 else 9.; b = min(b, st-1e-3) if sl[i+1] < 9 else 9.
        sh = [x for x in (a, b) if x < 9 and x > s0+1e-6]; js = max([int(np.searchsorted(S, x, 'right'))-1 for x in sh], default=0)      # 共用到第几行
        js = min(js, N-4); s = S.copy(); n_ = N-js; s[js:] = toS(toL(S[js])+(toL(st)-toL(S[js]))*np.linspace(0, 1, n_+1)); s[js] = S[js]; s[-1] = st
        jl = int(np.searchsorted(S, a, 'right'))-1 if sl[i] > 0 else -1; jr = int(np.searchsorted(S, b, 'right'))-1 if sl[i+1] > 0 else -1; jl, jr = min(jl, js), min(jr, js)
        if sl[i] >= 9: jl = N
        if sl[i+1] >= 9: jr = N
        a_ = S[jl] if 0 <= jl < N else a; b_ = S[jr] if 0 <= jr < N else b
        qa = np.clip((s-a_)/(st-a_), 0, 1) if sl[i] < 9 else np.zeros(N+1); qb = np.clip((s-b_)/(st-b_), 0, 1) if sl[i+1] < 9 else np.zeros(N+1); p = f.get('p', 2.4)
        # 敞开的外边：从根到尖一路是边，收尖只从 fz 往下算
        for q_, k in ((qa, i), (qb, i+1)):
            if sl[k] < 0: zf_ = f.get('fz', P['z0']+.02); s1 = float(sz(zf_, P)); q_[:] = np.clip((s-s1)/(st-s1), 0, 1)
        # tz：缝可以从很高处就开始（一条长发丝线），两边还贴着，到 tz 以下才各自收尖
        qA, qB = qa, qb
        if tz:
            t0 = float(sz(tz, P)); qA = np.clip((s-max(a_, t0))/(st-max(a_, t0)), 0, 1) if 0 < sl[i] < 9 else qa; qB = np.clip((s-max(b_, t0))/(st-max(b_, t0)), 0, 1) if 0 < sl[i+1] < 9 else qb
        tl, tr = f.get('tl', 0.), f.get('tr', 0.); bl = f.get('blunt', 0.); ra = np.sqrt(np.clip(qa*3.2, 0, 1)); rb = np.sqrt(np.clip(qb*3.2, 0, 1)); L0, R0 = B[i](s), B[i+1](s); thc = f['th']; wd = np.abs(R0-L0)
        m_ = (L0+R0)/2; dl = thc-m_[-1]; pc = f.get('pc', 2.4); pl, pr = f.get('pl', p), f.get('pr', p); hl = (m_-L0); hr = (R0-m_)      # 中线先直后弯，两边绕着中线收：弯月形的尖
        L = m_+dl*qA**pc-hl*((1-qA**pl)*(1-bl)+bl)-tl*sm(qA, 0, .35)*(1-qA**2); R = m_+dl*qB**pc+hr*((1-qB**pr)*(1-bl)+bl)+tr*sm(qB, 0, .35)*(1-qB**2)
        mL, mR = L[-1], R[-1]; L = L+((mL+mR)/2-mL)*qA**6*(bl == 0); R = R+((mL+mR)/2-mR)*qB**6*(bl == 0)
        openL = np.ones(N+1) if sl[i] < 0 else sm(qa, 0, .16); openR = np.ones(N+1) if sl[i+1] < 0 else sm(qb, 0, .16)
        dep = lambda q: f.get('off', 0.)*sm(q, 0, f.get('od', .45)); q = np.maximum(qa, qb); oL = off+(dep(qa) if sl[i] > 0 else dep(np.maximum(qb, sm(s, float(sz(1.47, P)), st)))); oR = off+(dep(qb) if sl[i+1] > 0 else dep(np.maximum(qa, sm(s, float(sz(1.47, P)), st))))
        if f.get('sink'): k_s = 1-sm(s, s0, s0+(st-s0)*.45); oL = oL-(off+f['sink'])*k_s; oR = oR-(off+f['sink'])*k_s; k_s = f.get('lift', 0.)*sm(s, s0+(st-s0)*.4, st); oL = oL+k_s; oR = oR+k_s      # 单独的细缕：根沉到外层表面下面
        low = sm(s, st-f.get('bl', .055)/P['L'], st)**1.5; inb = -f.get('bend', .010)*low                 # 末端往里带
        nu = f.get('cols', cols); nu = dens[1].get(nu, nu); e = np.linspace(0, 1, nu+1); U = .5-.5*np.cos(e*np.pi) if nu > 3 else e; U = U*.55+e*.45
        TT, HH = f.get('T', T), f.get('H', .002); UU = np.array([0, .5, 1.]); mu = 2; idt = np.zeros((N+1, nu+1), int); idu = np.zeros((N+1, mu+1), int); cen = []
        ju0 = 0 if not trim or not trim[0] <= i < K-trim[0] else max(0, min(jl, jr)-2)          # 底面只做缝附近往下，上面被压在里头看不见
        def at_(j, u, k0, k1, top):                                                # 一个点：正面 top=1 或底面
            shl, shr = k0 and j <= jl, k1 and j <= jr; key = (i if shl else i+1, j) if (shl or shr) else None
            opn = openL[j]*(1-u)+openR[j]*u; pr = np.sqrt(max(0., 1-(2*u-1)**2)); base = oL[j]*(1-u)+oR[j]*u+inb[j]; fat = (1-.75*sm(max(qa[j], qb[j]), .55, 1))      # 尖端变薄
            h = base+HH*pr*opn*fat if top else base-TT*(1-opn)-TT*pr*opn*fat; th = L[j]*(1-u)+R[j]*u; D = top_id if top else und_id
            w = f['wfun'](s[j], u, f, sl[i] > 0 and qa[j] <= 0, sl[i+1] > 0 and qb[j] <= 0, i)
            at = dict(oe=float((u < .5 and sl[i] < 0) or (u > .5 and sl[i+1] < 0)), u=u, v=(s[j]-s0)/(st-s0), open=opn, q=max(qa[j], qb[j]), side=f.get('side', 0.), sw=f.get('sw', 0.), inner=f.get('inner', inner), bang=bang, rid=f['rid'], ql=qa[j], qr=qb[j], edge=float(k0 or k1), eu=min(u, 1-u), ln=f.get('ln', 1.), th=th, sv=s[j], ab=float(max(0, (a_ if u < .5 else b_)-s[j])) if (sl[i] if u < .5 else sl[i+1]) < 9 else 9.)
            x = D[key] if key and key in D else surf(th, s[j], P, h)[0]                 # 缝以上左右两缕的边点位置相同，各有各的 UV
            if key: D[key] = x
            return M.add(x, (u, at['v']), w, under=0. if top else 1., **at)
        for j in range(N+1):
            tip = j == N and bl == 0
            for k_, u in enumerate(U): idt[j, k_] = idt[j, 0] if tip and k_ else at_(j, u, k_ == 0, k_ == nu, True)
            if under and j >= ju0:
                for k_, u in enumerate(UU):
                    e0, e1 = k_ == 0, k_ == mu; solid = tip or j == N or (e0 and (jl < j)) or (e1 and (jr < j))      # 敞开的边：上下共用一个点
                    idu[j, k_] = (idt[j, 0] if e0 or tip else idt[j, nu] if e1 else at_(j, u, False, False, True) if j == N else 0) if solid else at_(j, u, e0, e1, False)
            cen.append(surf((L[j]+R[j])/2, s[j], P, (oL[j]+oR[j])/2+inb[j])[0])
        for j in range(N):
            for k_ in range(nu): M.quad(idt[j, k_], idt[j+1, k_], idt[j+1, k_+1], idt[j, k_+1])
            if under and j >= ju0:
                for k_ in range(mu): M.quad(idu[j, k_+1], idu[j+1, k_+1], idu[j+1, k_], idu[j, k_])
                if jl == j and idt[j, 0] != idu[j, 0]: M.quad(idu[j, 0], idt[j+1, 0], idt[j, 0], idt[j, 0])      # 缝口的小三角
                if jr == j and idt[j, nu] != idu[j, mu]: M.quad(idt[j, nu], idt[j+1, nu], idu[j, mu], idu[j, mu])
        if not f.get('aux'): out.append(dict(name=f['chain'], s=s, cen=np.array(cen), P=P, f=f))
    return M, out

def weld(P): return np.unique(np.round(P/2e-6).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
def normals(P, F):
    """合并同位置点，按夹角加权的平滑法线"""
    inv = weld(P); T = np.array([(f[0], f[i], f[i+1]) for f in F for i in range(1, len(f)-1)]); A = P[T]; N = np.zeros((inv.max()+1, 3)); fn = np.cross(A[:, 1]-A[:, 0], A[:, 2]-A[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-20)
    for k in range(3):
        a, b = A[:, (k+1) % 3]-A[:, k], A[:, (k+2) % 3]-A[:, k]; c = (a*b).sum(1)/np.maximum(np.linalg.norm(a, axis=1)*np.linalg.norm(b, axis=1), 1e-20); np.add.at(N, inv[T[:, k]], fn*np.arccos(np.clip(c, -1, 1))[:, None])
    return (N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20))[inv]
