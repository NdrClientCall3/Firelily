# 表情形变和口腔小件：在定稿头上算出每个形变的目标形状，不改基础点。D:/apps/freecad/bin/python.exe feat2.py 输出.pkl
# 单位同 head/feat.py：正面图像素 (u,v)，u=x+207.5，v=600-z；1 像素 = .678 毫米。v 变大是往下。
import sys, os, pickle; H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else H+'/tmp/k.pkl'
os.chdir(H+'/../head'); sys.path[:0] = ['.', 'tools', 'steps']
import numpy as np, feat; from feat import LID, OUT_T, uv, tube, mir, e, plane
from scipy.interpolate import CubicSpline, PchipInterpolator
# ================= 可调表 =================
# 眼：base 从哪个眼形改起；dv 眼皮线往下（内角、1/3、2/3、外角四处），du 往外；lash 睫毛外缘再额外往下（同四处，负 = 更厚）；low 下眼皮往上；crease 双眼皮线下移；ring 双眼皮环下移；sh 眼白影
EYES = {
 'e_wide':   dict(base='e_open', dv=(-1,-3.5,-3.5,-1), low=-2.5, lash=(1.5,4,4,1.5), crease=-7, ring=(-4.5,1), sh=1.),
 'e_gentle': dict(base='默认', dv=(1,3.5,4,2.5), low=3.5, crease=4.5, ring=(1,-1.5), sh=.7),
 'e_glad':   dict(base='默认', dv=(5,5,6,8), low=11, crease=5, ring=(1.5,-6), sh=.5),
 'e_sad':    dict(base='默认', dv=(0,4,9.5,10.5), low=2, crease=6, ring=(1.5,-1), sh=.65),
 'e_scorn':  dict(base='e_quarter', dv=(6,5.5,3.5,1), low=7, crease=8, ring=(3,-4), sh=.45),
 'e_bored':  dict(base='e_quarter', dv=(2,4.5,4.5,3.5), low=1, crease=8, ring=(3,-.5), sh=.5),
 'e_mute':   dict(base='e_quarter', dv=(4,8,8,4), low=5, crease=9, ring=(3.5,-2.5), sh=.35),
 'e_dead':   dict(base='e_quarter', dv=(4,11,12,9), low=0, crease=10.5, ring=(4,0), sh=.35),
 'e_shy':    dict(base='默认', dv=(1,7,9.5,8), low=5, crease=6.5, ring=(2,-2.5), sh=.55),
 'e_peek':   dict(base='e_quarter', dv=(-1,3,3,1.5), low=0, crease=6.5, ring=(2,0), sh=.55),
 'e_weep':   dict(base='e_closed', dv=(-7,-4,-1,3), low=0, crease=8, ring=(4.5,-2), sh=.05),
 'e_cry':    dict(base='e_smile', dv=(-5,-1,4,3), low=0, crease=6, ring=(3.5,-5), sh=.05),
 'e_squeeze':dict(base='e_closed', dv=(3,-5.5,-6,-1), low=0, crease=10, ring=(5.5,-4), sh=.05),
}
# 嘴：open 张开的轮廓。w 半宽，c 嘴角 v，t 上唇中间 v，b 下唇中间 v，pt pb 轮廓方圆（2 圆，越大越方），jaw 下巴往下，up dn 上下描线宽，teeth 上牙高，tong 舌面高（占开口的比例）
MOUTHS = {
 'm_small': dict(w=11.5, c=539.6, t=536.6, b=544.2, pt=2.2, pb=2.4, jaw=.8, up=1.7, dn=.9),
 'm_big':   dict(w=18.5, c=540.5, t=533.5, b=560, pt=2.3, pb=2.2, jaw=3.5, up=2., dn=1.1, teeth=5., tong=.44),
 'm_round': dict(w=9.5, c=543, t=535.2, b=551, pt=2., pb=2., jaw=2.5, up=1.9, dn=1.2),
 'm_flat':  dict(w=19, c=538.5, t=535.8, b=545.8, pt=3., pb=2.4, jaw=1.2, up=1.9, dn=1., teeth=3.6, tong=.25),
 'm_yawn':  dict(w=14.5, c=549, t=531.5, b=573, pt=2.1, pb=2.1, jaw=6, up=2., dn=1.3, teeth=4.2, tong=.42),
 'm_happy': dict(w=20.5, c=533.8, t=537.6, b=552, pt=2., pb=2.1, jaw=2.5, up=2.1, dn=1., teeth=4.6, tong=.4),
 'm_trap':  dict(w=10.5, c=543.6, t=536.2, b=544.6, pt=1.5, pb=3., jaw=.8, up=2.2, dn=.9),
 'm_grit':  dict(w=18, c=539, t=534.8, b=544.6, pt=3.2, pb=3.2, jaw=.8, up=1.9, dn=1.2, teeth=20.),
}
# 闭着的嘴：两小段嘴线的 (离中线, v, 宽)；第二个表给她右边（图左），不写就左右一样。原样是 (5.3,537.3,0)(8,537,1.4)(12.5,537.3,1.8)(17,538.2,1.6)(21.5,539.8,0)
LINES = {
 'm_soft':  [[(5,538.6,0),(8,538.8,1.4),(12.8,538.4,1.8),(17.6,536.7,1.6),(22.5,533.8,0)]],
 'm_smirk': [[(4.6,538.2,0),(8,538.4,1.5),(13.2,537.4,1.9),(18.4,534.9,1.7),(23.5,531.2,0)], [(5.3,537.6,0),(8,537.6,1.4),(12.5,538,1.7),(16.6,538.7,1.5),(20.5,539.6,0)]],
 'm_line':  [[(0,537.6,1.5),(5,537.6,1.7),(11,537.8,1.8),(17.5,538.2,1.6),(23,538.8,0)]],
 'm_press': [[(3,538.4,0),(6,538,1.3),(9.6,538,1.7),(13.2,538.4,1.4),(16.6,539.2,0)]],
 'm_hide':  [[(1.6,538,0),(3,537.8,1.1),(5,537.8,1.4),(7,538,1.1),(9,538.5,0)]],
 'm_sad':   [[(3.6,535.8,0),(6.6,535.8,1.4),(11,536.9,1.8),(15.6,539.4,1.6),(19.6,542.9,0)]],
 'm_wave':  [[(0,538.2,1.5),(4.6,536.2,1.6),(9.6,538.4,1.7),(14.6,540,1.6),(19.6,537.4,0)], [(0,538.2,1.5),(4.6,540.1,1.6),(9.6,538.2,1.7),(14.6,536.4,1.6),(19.6,538.8,0)]],
 'm_c_up':  [[(5.3,537.7,0),(8,537.6,1.4),(12.5,537.2,1.8),(17,536.2,1.6),(21.6,534.8,0)]],
 'm_c_dn':  [[(5.3,536.6,0),(8,536.7,1.4),(12.5,537.7,1.8),(17,539.9,1.6),(21,543,0)]],
}
CLOSED_W = {'m_soft':(0,-1.6), 'm_smirk':(0,-1.4), 'm_sad':(0,1.6), 'm_c_up':(0,-1.2), 'm_c_dn':(0,1.4), 'm_press':(-2.,0), 'm_hide':(-4.,0)}      # 闭嘴时嘴角皮肤跟着动一点：(横, 竖)
# 眉：内端到外端 (s 0..1) 的 (du, dv)。b_in 正 = 眉头抬（无奈），负 = 眉头压
BROWS = {'b_up': lambda s: (0*s, -9+0*s), 'b_in': lambda s: (0*s, -9*np.clip(1-s/.75, 0, 1)**1.3+1.5*s), 'b_arc': lambda s: (0*s, -5.5*np.sin(np.pi*s)), 'b_mv': lambda s: (-7*(1-.5*s), 0*s)}
GAZE = dict(g_left=(14.,0), g_right=(-14.,0), g_up=(0,6.), g_down=(0,-9.))      # 满值时虹膜走多少像素

# ================= 眼 =================
q4 = lambda t: PchipInterpolator([0, 2, 4, 6], t)
def lids(h):
    s = np.arange(7.); L = h.lid(s); LID['默认']['upper'] = [(a+207.5, 600-c) for a, _, c in L]
    for st, T in EYES.items():
        B = LID[T['base']]; f = q4(T['dv']); g = lambda s_: float(f(np.clip(s_, 0, 6))); fl = q4(T.get('lash', (0, 0, 0, 0))); k = 'line' if 'line' in B else 'upper'
        N = {k: [(u, v+g(i)) for i, (u, v) in enumerate(B[k])], 'inn': (B['inn'][0], B['inn'][1]+g(.4)), 'up': [(a, u, v+g(a)+float(fl(a))) for a, u, v in B['up']], 'tail': [(a, u, v+g(6)) for a, u, v in B['tail']], 'fork': B['fork'], 'dv': T['crease'], 'd': T['ring'], 'sh': T['sh']}
        if k == 'upper': N['lower_up'] = T['low']
        LID[st] = N
def lift_shade(E, V, F):                                                   # 睁大时眼白影往前提，不越过虹膜（同 feat.eye_parts 里的 e_open）
    O_ = E.c+E.n*E.D; r = np.hypot((V[:, 0]-O_[0])/E.E['a'], (V[:, 2]-O_[2])/E.E['b']); V = V.copy(); V[:, 1] = np.where(r < 1.12, np.minimum(V[:, 1]+1.8, plane(E, V[:, 0], V[:, 2])-E.E['conc']-.8), V[:, 1]+1.8); return V
# ================= 嘴 =================
R9 = 'u0123456w'; ring = [r for k in range(8) for r in ((R9[k],), (R9[k], R9[k+1]))]+[('w',)]      # 17 个：上中 → 嘴角 → 下中
nm = lambda L, r: L+r[0] if len(r) == 1 else e(L+r[0], L+r[1])
def contour(M, a):
    """a 0..1：上中 → 嘴角 → 下中"""
    a = np.asarray(a, float); t = np.where(a <= .5, a*2, 2-a*2); x = np.sin(t*np.pi/2); up = a <= .5; p = np.where(up, M['pt'], M['pb']); y = np.clip(1-np.clip(x, 0, 1)**p, 0, 1)**(1/p)
    return M['w']*x, M['c']+(np.where(up, M['t'], M['b'])-M['c'])*y
toks = lambda x: x.replace('F:', '').replace('|', '/').split('/')
class Mouth:
    def __init__(s, h):
        s.h = h; n = len(h.n); s.V0 = h.V[:n].copy(); X, f, Z = s.V0.T; v = 600-Z; s.inner = np.array([any(q[0] == 'p' and (q[1:2].isdigit() or q[1:2] == 'c') for q in toks(x)) for x in h.n]) & (X < 40) & (v > 500)
        out = ~s.inner; s.free = np.nonzero(out & (X < 100) & (v > 506) & (v < 612) & (f > 60))[0]
        nb = [set() for _ in range(n)]
        for q in h.F:
            for a, b in zip(q, q[1:]+q[:1]):
                if out[a] and out[b]: nb[a].add(b); nb[b].add(a)
        s.near = np.nonzero([any(j in set(s.free) for j in nb[i]) for i in range(n)])[0]; s.near = np.union1d(s.near, s.free); s.all = np.unique(np.concatenate([s.near]+[list(nb[i]) for i in s.near])).astype(int); I = {a: i for i, a in enumerate(s.all)}
        L = np.zeros((len(s.near), len(s.all))); Lx = L.copy()
        for r, i in enumerate(s.near):
            w = {j: (2. if X[i] < 1e-6 and X[j] > 1e-6 else 1.) for j in nb[i]}; t = sum(w.values()); L[r, I[i]] = Lx[r, I[i]] = -1
            for j, c in w.items(): L[r, I[j]] += c/t; Lx[r, I[j]] += (0 if X[i] < 1e-6 else c/t)
        s.L, s.Lx, s.I = L, Lx, I; s.r0 = [h.I[nm('m0', r)] for r in ring]
    def solve(s, fix):
        """fix: {点: (dx, dz)}；其余自由点取最平滑"""
        fr = [i for i in s.free if i not in fix]; a = [s.I[i] for i in fr]; b = [s.I[i] for i in fix if i in s.I]; D = np.zeros((len(s.h.n), 2)); 
        for i, d in fix.items(): D[i] = d
        for c, L in ((0, s.Lx), (1, s.L)):
            k = np.array([fix[i][c] for i in fix if i in s.I]); y = np.linalg.lstsq(np.vstack([L[:, a], 1e-3*np.eye(len(a))]), np.r_[-L[:, b]@k, np.zeros(len(a))], rcond=None)[0]; D[fr, c] = y
        D[s.V0[:, 0] < 1e-6, 0] = 0; return D
    def pose(s, tgt0, jaw=0., open_=None):
        """tgt0：嘴缘 17 点的新 (x,z)"""
        h, V0 = s.h, s.V0; fix = {i: (x-V0[i, 0], z-V0[i, 2]) for i, (x, z) in zip(s.r0, tgt0)}
        if jaw:
            for i in np.nonzero(~s.inner & (V0[:, 1] > 60))[0]:
                x, f, z = V0[i]; w = np.clip((44-z)/40, 0, 1); w = w*w*(3-2*w)*np.exp(-(x/52)**2)*np.clip((f-60)/60, 0, 1)*np.clip((z+16)/12, 0, 1)      # 下巴尖往下，往两腮和脖子淡出
                if w > .02 and z < 14: fix[i] = (0., -jaw*w)
                elif z < 14 and i in s.I and i not in fix: fix[i] = (0., 0.)
        D = s.solve(fix); Y = V0.copy(); mv = np.nonzero(np.abs(D).max(1) > .01)[0]; Y[mv, 0] += D[mv, 0]; Y[mv, 2] += D[mv, 1]
        sk = lambda P: h.skin(P[:, 0], P[:, 2]); 
        up = mv[(V0[mv, 2] > 6)]; d = sk(Y[up])-sk(V0[up]); d[~np.isfinite(d)] = 0; Y[up, 1] += np.clip(d, -14, 14)*np.clip((V0[up, 2]-20)/22, 0, 1); r0 = set(s.r0)
        if open_:                                                          # 张开时嘴缘贴回平滑的脸面，不留噘嘴
            for i in s.r0: Y[i, 1] = s.face(Y[i, 0], Y[i, 2])-.4
        # 口腔
        T0 = {nm('m0', r): Y[i] for r, i in zip(ring, s.r0)}; P = {}
        for r in ring:
            k = np.array(T0[nm('m0', r)]); g = R9.index(r[0])+(.5 if len(r) == 2 else 0); u = np.clip((4-g)/2, -1, 1); o = 1. if open_ else 0.; n_ = nm('p1', r); P[n_] = k+np.array([0, -.5 if open_ else -3., 0]); P[nm('p2', r)] = k+np.array([k[0]*.05, -9., 1.5*u*(1+o)]); P[nm('p3', r)] = k+np.array([k[0]*.1, -26., 7*u])
        base = {**{x: T0[x] for x in T0}, **P}; pc = P['p33'].copy()
        for a, b in (('pcm', 0.), ('pc0', P['p30'][0]), ('pc1', P['p31'][0])): base[a] = np.array([b, P['p3u'][1]-3 if a == 'pcm' else P['p3'+a[2]][1]-3, pc[2]])
        ch = list(mv)
        for i in np.nonzero(s.inner)[0]:
            x = h.n[i]
            if x in base: Y[i] = base[x]; ch.append(i); continue
            tk = toks(x)
            if all(q in base for q in tk): Y[i] = np.mean([base[q] for q in tk], 0); ch.append(i)
        if not open_: ch = [i for i in ch if not s.inner[i]]+[i for i in ch if s.inner[i]]
        if not open_:                                                      # 闭嘴：口腔跟着嘴缘平移就行
            for i in np.nonzero(s.inner)[0]: Y[i] = V0[i]
            for r, i in zip(ring, s.r0):
                for L in ('p1', 'p2'): j = h.I[nm(L, r)]; Y[j] = V0[j]+(Y[i]-V0[i])*[1, 1, 1]
        ix = np.unique(ch).astype(int); Q = h.P.copy()
        for _ in range(12): Q[ix] += .8*(Y[ix]-h.S.pos(Q)[ix])
        return h.variant(Q)
    def face(s, x, z):
        """没有嘴缝的平滑脸面：拿嘴周围一圈以外的点做二次面"""
        if not hasattr(s, 'q'):
            V = s.h.V; m = (np.abs(V[:, 0]) < 44) & (V[:, 2] > 18) & (V[:, 2] < 84) & (V[:, 1] > 150); m &= ~((np.abs(V[:, 0]) < 27) & (np.abs(V[:, 2]-61) < 10)); W = V[m]; B = s.B(W[:, 0], W[:, 2]); s.q = np.linalg.lstsq(B, W[:, 1], rcond=None)[0]; print('嘴周平滑面残差', np.abs(B@s.q-W[:, 1]).mean().round(2), np.abs(B@s.q-W[:, 1]).max().round(2))
        return (s.B(np.atleast_1d(x), np.atleast_1d(z))@s.q)[0]
    @staticmethod
    def B(x, z): x, z = np.asarray(x)/40, (np.asarray(z)-55)/30; return np.stack([1+0*x, x*x, x**4, z, z*z, z**3, x*x*z, x*x*z*z], 1)
def ribbon(C, W, dep, lift=.6, hgt=.5, flat=False):
    """细条：C (n,2) 是 (x,z)，W 宽，dep(x,z) 脸面深度。宽为 0 的地方整个收成一条线，侧面看不到薄片"""
    D = np.gradient(C, axis=0); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9); N = np.stack([-D[:, 1], D[:, 0]], 1); k = np.minimum(1, W/.8); r = []
    for o, l in ((.5, lift*k), (0, (lift+hgt)*k), (-.5, lift*k), (0, -1.*k)): Q = C+N*(W*o)[:, None]; r.append(np.stack([Q[:, 0], np.array([dep(x, z) for x, z in C])+l, Q[:, 1]], 1))
    return tube(*r)
def dashes(h, tab, side):
    t = np.array(tab, float); t[:, 0] += 207.5; n = (len(t)-1)*6+1; d = np.r_[0, np.cumsum(np.hypot(*np.diff(t[:, :2], axis=0).T))]; q = np.linspace(0, d[-1], n); C = CubicSpline(d, t[:, :2])(q); W = np.clip(PchipInterpolator(d, t[:, 2])(q), 0, None)
    D = np.gradient(C, axis=0); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9); N = np.stack([-D[:, 1], D[:, 0]], 1); r = []
    if t[0, 2] > 0: W[0] = t[0, 2]
    for o, l in ((.5, 1.1), (0, 1.5), (-.5, 1.1), (0, -1.)): x, z = uv(*(C+N*W[:, None]*o).T); r.append(np.stack([x, h.skin(np.maximum(x, .05), z)+l*np.minimum(1, .4+W/2), z], 1))
    V, F = tube(*r); return V if side > 0 else mir(V)
def build():
    h = feat.Head(); E = feat.Eye(h); lids(h); O = {}; NK = {}      # O 新物体，NK 已有物体的新形变
    def two(n, k, V): NK.setdefault(n+'_L', {})[k] = np.array(V); NK.setdefault(n+'_R', {})[k] = mir(V)
    keys = {}; HH = {}
    for st in EYES:
        HH[st] = q = feat.pose(h, E, st); keys[st] = q.P
        for a, (V, F, m, x) in feat.eye_parts(q, E, st).items(): two(a, st, lift_shade(E, V, F) if st == 'e_wide' and a == '眼白影' else V)
        if st == 'e_wide':
            V, F = E.bowl(); d = CubicSpline(np.arange(25), np.vstack([q.rim-h.rim, (q.rim-h.rim)[:1]]), bc_type='periodic')(np.arange(36)/36*24); W = V.copy()
            for i in range(3): W[i*36:(i+1)*36] += d*(1, .45, .1)[i]
            two('眼白', st, W)
        print(st, end=' ')
    # 视线：贴着眼睛的平面平移，靠边时略收窄；网页里虹膜只画在露出来的眼白上，所以不会穿出眼眶
    r_ = np.array([np.cos(np.radians(26)), -np.sin(np.radians(26)), 0]); O_ = E.c+E.n*E.D
    for base in ('虹膜', '高光0', '高光1'):
        for sd, s_ in ((1, 'L'), (-1, 'R')):
            if base == '虹膜': V = E.iris()[0]
            else: x, y, a, b, r = feat.SPARK[int(base[2])]; V = E.spot(x*sd, y, a, b, r*sd)[0]
            for g, (dx, dz) in GAZE.items():
                dx = dx*sd; rx = (V-O_)@E.r; W = V+r_*dx+np.array([0, 0, dz]); W = W-E.r*(rx*(.07 if dx else 0))[:, None]
                if dz: W[:, 2] -= (V[:, 2]-O_[2])*.05
                NK.setdefault(base+'_'+s_, {})[g] = W if sd > 0 else mir(W)
    # 嘴
    M = Mouth(h); V0 = M.V0; rest = [(V0[i, 0], V0[i, 2]) for i in M.r0]; dep0 = lambda x, z: float(h.skin(abs(x)+1e-3, z)); a17 = np.linspace(0, 1, 17); K = 33; zero = lambda n: np.zeros(n)
    rx = CubicSpline(a17, np.array(rest)); half = lambda a, up: (a/2 if up else 1-a/2)
    def curve(T, up, a0=1.):                                               # 从她左嘴角到右嘴角
        t = np.linspace(a0, 0, K//2+1); C = np.array([T(half(x, up)) for x in t]); return np.vstack([C, (C*[-1, 1])[::-1][1:]])
    def parts(T, S_=None, dep=None):
        o = {}; dep = dep or dep0; t = np.linspace(-1, 1, K); s2 = np.sqrt(np.clip(1-t*t, 0, 1)); up_, dn_ = curve(T, True), curve(T, False); rs = S_ is None; sp = S_ or {}
        o['口线上'] = ribbon(up_, zero(K) if rs else sp['up']*np.clip(s2*1.25, 0, 1), dep); lo = curve(T, False, .62); o['口线下'] = ribbon(lo, zero(K) if rs else sp['dn']*np.clip(s2*1.6, 0, 1), dep)
        top, bot = up_[:, 1].max(), dn_[:, 1].min(); hh = top-bot; th = min(sp.get('teeth', 0), hh+2); V = []; F = []; wT = .97
        for j, z_ in enumerate((2., -.0, -th*.8, -th)):                    # 上牙：跟着上唇弯的一条白边，两头收
            for i in range(K):
                x, z = up_[i]; zz = z+(z_ if j < 2 else z_*np.clip(1.15*(1-abs(t[i])**5), 0, 1)) if not sp.get('teeth') or sp['c'] <= sp['t'] else (z+z_ if z > top-th else z) if j < 2 else min(z, max(top+z_-.8*t[i]**2, z+z_*1.6)); V.append((x*wT, dep(x, z)-5., zz))
        V = np.array(V); F = [[a*K+i, a*K+i+1, (a+1)*K+i+1, (a+1)*K+i] for a in range(3) for i in range(K-1)]
        if rs or not sp.get('teeth'): V = np.repeat(np.array([[0, dep(0, up_[K//2, 1])-9, up_[K//2, 1]]]), 4*K, 0)
        o['上牙'] = (V, F); w = abs(up_[0, 0]); tg = sp.get('tong', 0); V = []; cz = bot-hh*.12; R = 5      # 舌：从下唇里鼓起来，中间一点凹
        th_ = np.linspace(0, np.pi, K)
        for j in range(R):
            k = 1-j/(R-1)
            for a in th_: x = np.cos(a)*w*.66*k; V.append((x, dep(0, bot+2)-7., cz+(np.sin(a)**.85*(hh*(tg+.12))-1.1*np.exp(-(x/(w*.14+1e-6))**2))*k))
        V = np.array(V); F = [[a*K+i, (a+1)*K+i, (a+1)*K+i+1, a*K+i+1] for a in range(R-1) for i in range(K-1)]
        if rs or not tg: V = np.repeat(np.array([[0, dep(0, bot)-9, bot]]), R*K, 0)
        o['舌'] = (V, F); V = []                                             # 中线上一片口腔色：从正侧面看张开的嘴里是暗的，不会透到对面
        for j in range(7):
            zz = top-.3+(bot-top+.6)*j/6; f0 = dep(0, top)*(1-j/6)+dep(0, bot)*j/6-.9
            for k in range(3): V.append((0, f0-k*9., zz))
        V = np.array(V); F = [[a*3+i, a*3+i+1, a*3+i+4, a*3+i+3] for a in range(6) for i in range(2)]
        if rs: V = np.repeat(np.array([[0, dep(0, bot)-9, bot]]), 21, 0)
        o['口腔隔片'] = (V, F); return o
    P0 = parts(lambda a: rx(a)); OM = dict(口线上='lipline', 口线下='lipline', 上牙='teeth', 舌='tongue', 口腔隔片='mouthin')
    for k, (V, F) in P0.items(): O[k] = [V, F, OM[k], {}]
    for k, T in MOUTHS.items():
        x, v = contour(T, a17); q = M.pose(np.stack([x, 600-v], 1), T['jaw'], True); HH[k] = q; keys[k] = q.P; W = q.V[:len(h.n)][M.r0]; Cs = CubicSpline(a17, W); dd = lambda x_, z_: float(M.face(abs(x_), z_))
        for a, (V, F) in parts(lambda a: Cs(a)[[0, 2]], T, dd).items(): O[a][3][k] = V
        for sd, s_ in ((1, 'L'), (-1, 'R')):                                # 原来那两小段收到嘴角里
            c = W[8]; n = NK_N; NK.setdefault('嘴线_'+s_, {})[k] = np.repeat(np.array([[c[0]*sd*.97, c[1]-1., c[2]]]), n, 0)
        print(k, '嘴缘误差 %.2f' % np.abs(W[:, [0, 2]]-np.stack([x, 600-v], 1)).max(), end=' ')
    for k, t in LINES.items():
        dx, dv = CLOSED_W.get(k, (0, 0)); T = [(x*(1+dx/21.2), z-dv*np.clip((x-6)/14, 0, 1)) for x, z in rest]
        if dx or dv: q = M.pose(T); keys[k] = q.P; HH[k] = q
        else: q = h
        NK.setdefault('嘴线_L', {})[k] = dashes(q, t[0], 1); NK.setdefault('嘴线_R', {})[k] = dashes(q, t[-1], -1)
    # 眉
    B = np.array(feat.BROW, float); s = (B[:, 0]-B[0, 0])/(B[-1, 0]-B[0, 0])
    for k, f in BROWS.items():
        du, dv = f(s); T = B.copy(); T[:, 0] += du; T[:, 1] += dv; V = feat.strip(h, T, .6, .9)[0]; NK.setdefault('眉_L', {})[k+'L'] = V; NK.setdefault('眉_R', {})[k+'R'] = mir(V)
    print(); return h, E, HH, keys, O, NK
NK_N = 94
if __name__ == '__main__':
    h, E, HH, keys, O, NK = build(); S0 = np.load(H+'/tmp/src.npz')
    for n, K in NK.items():
        for k, V in K.items(): assert np.isfinite(V).all() and len(V) == len(S0[n+'|']), (n, k, len(V), len(S0[n+'|']), int((~np.isfinite(V)).any(1).sum()))
    for k, P in keys.items(): assert np.isfinite(P).all(), k
    for n, (V, F, m, K) in O.items():
        for k, W in K.items(): assert np.isfinite(W).all() and len(W) == len(V), (n, k)
    pickle.dump(dict(P=h.P, names=h.n, keys=keys, O=O, NK=NK), open(OUT, 'wb')); print(OUT, len(keys))
