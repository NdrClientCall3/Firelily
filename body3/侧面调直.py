# 侧面调直 + 肩线。单位米，Blender 坐标（Z 上，脸朝 -Y）。位移只由坐标决定，任何头副本、脖子段都能套。
#   from 侧面调直 import 位移, 肩线
#   位移(P)  P 是 n×3 数组 → n×3 位移（只有 y）。头、描边壳、脚细线、身体都用这个
#   肩线(P)  只给身体用：颈侧斜方抬一点、肩头角压一点；脖口（z>=1.262）以上恒为 0
# 直接用 Blender 跑本文件：从 steps/07_调直前.blend 重新生成 火莉莉_身体_未绑定.blend（可反复跑，不会叠加）
import numpy as np
身体前移=.015; 脚再前移=.012
脖根=1.215                      # 这个高度以下，整体前移满量
脖顶前,脖顶后=1.291,1.334        # 喉咙到下颌下、后颈到发际：过渡到 0 的高度，按前后位置插值
前后=(-.055,.020)
踝顶,膝=.112,.450               # 踝顶以下脚整块平移不变形，到膝过渡为 0
def _s(t): t=np.clip(t,0,1); return t*t*(3-2*t)               # 两端速度为 0，不留折痕
def 位移(P):
    P=np.asarray(P,float).reshape(-1,3); y,z=P[:,1],P[:,2]; D=np.zeros_like(P)
    top=脖顶前+(脖顶后-脖顶前)*np.clip((y-前后[0])/(前后[1]-前后[0]),0,1)
    D[:,1]=-身体前移*_s((top-z)/(top-脖根))-脚再前移*_s((膝-z)/(膝-踝顶))
    return D
def _b(d,r): return _s(1-np.abs(d)/r)
def 肩线(P):
    """P 用调直前的坐标"""
    P=np.asarray(P,float).reshape(-1,3); x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; D=np.zeros_like(P); up=_s((z-1.205)/.025)*_s((1.262-z)/.010); mid=_b(y-.006,.060)
    D[:,2]=(.0045*_b(x-.056,.030)-.0040*_b(x-.112,.034))*up*mid
    D[:,0]=np.sign(P[:,0])*(-.0020*_b(x-.125,.030))*_s((z-1.170)/.03)*_s((1.262-z)/.010)*mid
    return D
def 揉颈肩(bm,头面材质):
    """颈侧到肩头揉顺，只动身体的点（和脸、耳材质相连的点一律不动），点数点序不变"""
    fix={v for f in bm.faces if f.material_index in 头面材质 for v in f.verts}; T=[v for v in bm.verts if v not in fix and 1.212<v.co.z<1.2659 and abs(v.co.x)<.120]
    w={v:float(_s((v.co.z-1.212)/.022)*_s((.120-abs(v.co.x))/.03)) for v in T}
    for k in range(10):
        lam=.55 if k%2==0 else -.42                                 # 一正一负，揉平但不缩水
        N={}
        for v in T:
            q=[e.other_vert(v).co.copy() for e in v.link_edges]
            if abs(v.co.x)<1e-6: q+=[type(p)((-p.x,p.y,p.z)) for p in q if abs(p.x)>1e-6]
            c=sum(q,type(v.co)())/len(q); N[v]=v.co.lerp(c,lam*w[v])
        for v,c in N.items():
            x0=v.co.x; v.co=c
            if abs(x0)<1e-6: v.co.x=0
if __name__=='__main__':
    import bpy,bmesh
    R='G:/Firelily_game/model3d/body3/'; bpy.ops.wm.open_mainfile(filepath=R+'steps/07_调直前.blend')
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        me=o.data; n=len(me.vertices); P=np.empty(n*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); D=位移(P)
        if o.name=='头身': D=D+肩线(P)
        m=np.linalg.norm(D,axis=1)
        if m.max()<1e-7: continue
        print(o.name,'动了',int((m>1e-6).sum()),'/',n,'最大毫米',round(m.max()*1000,2))
        if me.shape_keys:
            for k in me.shape_keys.key_blocks:
                q=np.empty(n*3); k.data.foreach_get('co',q); k.data.foreach_set('co',(q.reshape(-1,3)+D).ravel())
        me.vertices.foreach_set('co',(P+D).ravel()); me.update()
        if o.name=='头身':
            hd={i for i,m_ in enumerate(me.materials) if m_.name in ('face','ear','mouthin','lash')}; b=bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); a=np.array([v.co[:] for v in b.verts]); 揉颈肩(b,hd)
            e=np.array([v.co[:] for v in b.verts])-a; b.free(); print('  揉颈肩 最大毫米',round(np.abs(e).max()*1000,2))
            for k in (me.shape_keys.key_blocks if me.shape_keys else []):
                q=np.empty(n*3); k.data.foreach_get('co',q); k.data.foreach_set('co',(q.reshape(-1,3)+e).ravel())
            me.vertices.foreach_set('co',(a+e).ravel()); me.update()
    bpy.ops.wm.save_as_mainfile(filepath=R+'火莉莉_身体_未绑定.blend',compress=True)
