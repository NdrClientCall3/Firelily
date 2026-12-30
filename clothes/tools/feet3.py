# 鞋袜（新脚）：-- 输出名 [toon]。成形在脚自己的坐标里；搬到身上只改 clothes/foot_place.json（dx dy dz 米，rz 度，左脚；右脚镜像），place() 是唯一入口
import sys,json; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import shoe3 as sh, toon, bmesh
a=args(); n=a[0]; TN='toon' in a; clear(); d=np.load(R+'foot3/foot.npz'); v,f,NF=d['v'],d['f'],int(d['nfoot']); q=mesh('t',v,f); T=tree(q); bpy.data.objects.remove(q)
PJ=R+'foot_place.json'
if not os.path.exists(PJ): json.dump(dict(说明='脚自己的坐标到身体的搬移，左脚；右脚自动镜像。脚的左右位置定了只改这里',dx=0.,dy=0.,dz=0.,rz=0.),open(PJ,'w',encoding='utf8'),ensure_ascii=False,indent=1)
pl=json.load(open(PJ,encoding='utf8')); c_,s_=math.cos(math.radians(pl['rz'])),math.sin(math.radians(pl['rz'])); O0=np.array((.05,0,0))
def place(X,sx=1): Y=X-O0; Y=np.c_[Y[:,0]*c_-Y[:,1]*s_,Y[:,0]*s_+Y[:,1]*c_,Y[:,2]]+O0+(pl['dx'],pl['dy'],pl['dz']); return Y*(sx,1,1)
ray=lambda o,d_:(lambda h:np.array(h[0]) if h[0] else None)(T.ray_cast(Vector(o),Vector(d_))); parts,m=sh.build(v,ray); SV,SF=sh.sock(v,m,ray); parts['袜']=(SV,SF,'sock',1)
for k_ in('带子','扣','扣针','滚边','鞋底','鞋跟'):
    V_,F_,mt_,sb_=parts[k_]; q=mesh('t',V_,F_); bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.verts.index_update(); parts[k_]=(V_,np.array([[x.index for x in f_.verts] for f_ in bm.faces]),mt_,sb_); bm.free(); bpy.data.objects.remove(q)
np.savez(R+f'tmp/{n}.npz',**{k_+'_P':place(x[0]) for k_,x in parts.items()},**{k_+'_F':x[1] for k_,x in parts.items()},names=np.array(list(parts)),mats=np.array([x[2] for x in parts.values()]),subs=np.array([x[3] for x in parts.values()]))
if not TN:
    D,_=sdist(T,parts['鞋面'][0][:sh.G['n']*(sh.G['k']+1)]); S,_=sdist(T,m['M']); st=parts['带子'][0]; B,_=sdist(T,st); print('鞋长 %.0f mm；鞋面离脚最近 %.1f；鞋口离脚 %.1f–%.1f（袜厚 2.0）；带子离脚 %.1f–%.1f；袜 z 到 %.3f'%(m['L']*1e3,D.min()*1e3,S.min()*1e3,S.max()*1e3,B.min()*1e3,B.max()*1e3,SV[:,2].max())); print('面数（单脚）',{k_:len(x[1]) for k_,x in parts.items()},sum(len(x[1]) for x in parts.values()))
def put(solo=False):
    for sx in((1,) if solo else (1,-1)):
        for k_,(V,F,mt,sb) in parts.items():
            if solo and k_=='袜': continue
            o=mesh(k_+('L' if sx>0 else 'R'),place(V,sx),F if sx>0 else F[:,::-1],col={'buckle':(.40,.38,.33,1),'mline':(.33,.32,.32,1)}.get(mt,(.62,.62,.63,1)))
            if k_ in('鞋跟','带子'): w=o.modifiers.new('倒角','BEVEL'); w.width=.0005; w.segments=2; w.limit_method='ANGLE'
            if sb: w=o.modifiers.new('细分','SUBSURF'); w.levels=w.render_levels=2
            if TN and k_=='袜':                      # 袜子按圆筒分明暗，松褶只留一点
                N_=np.array([x_.normal[:] for x_ in o.data.vertices]); X_=place(V,sx); c_0=place(np.array([[m['cx'],m['cy'],0]]),sx)[0]; q_=X_-c_0; q_[:,2]=0; q_/=np.linalg.norm(q_,axis=1)[:,None]+1e-9; q_=.8*q_+.2*N_; q_/=np.linalg.norm(q_,axis=1)[:,None]; o.data.attributes.new('pn','FLOAT_VECTOR','POINT').data.foreach_set('vector',q_.astype('f').ravel())
            if TN: o.data.materials.append(toon.line_mat(False) if mt=='mline' else toon.mat('shoe' if mt!='buckle' else 'metal',th=.38,pn=(k_=='袜'),calc=(k_=='袜'))); (toon.outline(o,.0008) if mt!='mline' else None)
if 'foot' in a: 
    pass
leg=f[(f<0).sum(1)==0]; leg=leg[(v[leg][:,:,2].min(1)>.095)]                                             # 只露小腿示意；脚整只藏在鞋袜里
for sx in(1,-1):
    b=mesh('素体_小腿示意'+str(sx),place(v,sx),leg if sx>0 else leg[:,::-1],col=(.5,.48,.47,1))
    if TN: b.data.materials.append(toon.mat('skin')); toon.outline(b,.0008)
put()
if TN: toon.setup(); LD.clear(); LD['key']=(-.45,.85,1); import lib; lib.TOONLIGHT=True
else: setup()
ce=place(np.array([[m['cx'],-.052,.072]]))[0]; pre=R+f'tmp/{n}{"t" if TN else "g"}_'
for i,(az,el,cc,h) in enumerate([(0,6,(0,-.05,.078),.245),(35,20,ce,.215),(90,3,ce,.215),(-90,3,ce,.215),(192,10,(0,-.05,.078),.245),(8,58,ce,.225),(212,16,ce,.21),(10,12,ce,.19)]): cam(az,el,cc,h,640,600,out=pre+f'{i}.png')
if 'zoom' in a:
    for i,(az,el,cc,h) in enumerate([(35,20,(ce[0],.03,.055),.08),(150,25,(ce[0],.03,.055),.09),(20,25,(ce[0],-.075,.05),.09),(60,10,(ce[0],-.06,.05),.09)]): cam(az,el,cc,h,640,600,out=pre+f'z{i}.png')
if not TN: clear(); put(True); setup(); cam(30,-50,(ce[0],ce[1],.02),.24,640,600,out=pre+'底.png')
