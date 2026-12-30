# 鞋袜成形：-- 输出名。只用脚的外形；图里不从下往上看穿着的人，鞋底另外单独出图
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import shoe2 as sh, toon, bmesh
a=args(); n=a[0]; TN='toon' in a; clear(); d=np.load(BD+'body.npz'); v,f,p=d['v'],d['f'],d['part']; k=np.isin(p,(7,8))&(v[:,0]>0)&(v[:,2]<.30); u=np.where(k)[0]; mp=np.full(len(v),-1); mp[u]=np.arange(len(u)); ff=mp[f[k[f].all(1)]]; q=mesh('t',v[u],ff); T=tree(q); bpy.data.objects.remove(q)
ray=lambda o,d_:(lambda h:np.array(h[0]) if h[0] else None)(T.ray_cast(Vector(o),Vector(d_))); parts,m=sh.build(v[u],None,ray); print('脚 长 %.0f 宽 %.0f mm → 鞋 长 %.0f mm'%((m['y1']-m['y0'])*1e3,m['W']*1e3,(m['y1']-m['y0']+sh.G['toe']+sh.G['heel'])*1e3)); SV,SF=sh.sock(v[u],m,ray); parts['袜']=(SV,SF,'sock',1)
for k_ in('带子','扣','扣针','滚边','鞋底','鞋跟'):                    # 闭合的小件统一朝外
    V_,F_,mt_,sb_=parts[k_]; q=mesh('t',V_,F_); bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.verts.index_update(); parts[k_]=(V_,np.array([[x.index for x in f_.verts] for f_ in bm.faces]),mt_,sb_); bm.free(); bpy.data.objects.remove(q)
np.savez(R+f'tmp/{n}.npz',**{k_+'_P':x[0] for k_,x in parts.items()},**{k_+'_F':x[1] for k_,x in parts.items()},names=np.array(list(parts)),mats=np.array([x[2] for x in parts.values()]),subs=np.array([x[3] for x in parts.values()])); print('面数（单脚）',{k_:len(x[1]) for k_,x in parts.items()},sum(len(x[1]) for x in parts.values()))
def put(solo=False):
    for sx in((1,) if solo else (1,-1)):
        for k_,(V,F,mt,sb) in parts.items():
            if solo and k_=='袜': continue
            o=mesh(k_+('L' if sx>0 else 'R'),V*(sx,1,1),F if sx>0 else F[:,::-1],col={'buckle':(.40,.38,.33,1),'mline':(.35,.34,.34,1)}.get(mt,(.62,.62,.63,1))); w=o.modifiers.new('倒角','BEVEL') if k_ in('鞋跟','带子') else None
            if w: w.width=.0006; w.segments=2; w.limit_method='ANGLE'
            if sb: w=o.modifiers.new('细分','SUBSURF'); w.levels=w.render_levels=2
            if TN: o.data.materials.append(toon.line_mat(False) if mt=='mline' else toon.mat('shoe' if mt!='buckle' else 'metal',th=.40)); (toon.outline(o,.0009) if mt!='mline' else None)
b=body((8,)); 
if TN: b.data.materials.append(toon.mat('skin')); toon.outline(b,.0009)
put(); 
if TN: toon.setup(); LD.clear(); LD['key']=(-.45,.85,1)
else: setup()
c=(m['xb'],m['y0']*.5+m['y1']*.5,.062); pre=R+f'tmp/{n}{"t" if TN else "g"}_'
for i,(az,el,cc,h) in enumerate([(0,4,(0,c[1],.085),.22),(35,18,c,.21),(90,4,c,.21),(-90,4,c,.21),(192,8,(0,c[1],.085),.22),(20,55,c,.22),(205,14,c,.21)]): cam(az,el,cc,h,640,560,out=pre+f'{i}.png')
if not TN:                                                      # 鞋底：只有一只鞋，没有人
    clear(); put(True); setup(); cam(30,-50,c,.21,640,560,out=pre+'底.png')
