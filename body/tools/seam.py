import bpy,bmesh,numpy as np
def ring(f,n):
    bpy.ops.wm.open_mainfile(filepath=f); o=bpy.data.objects[n]; bm=bmesh.new(); bm.from_object(o,bpy.context.evaluated_depsgraph_get()); bm.normal_update()
    V=[v for v in bm.verts if v.is_boundary and 1.2650<v.co.z<1.2668 and np.hypot(v.co.x,v.co.y+.01)<.06]
    T=[(v.co-[e.other_vert(v) for e in v.link_edges if not e.is_boundary][0].co).normalized() for v in V]
    return np.array([v.co[:] for v in V]),np.array(T),np.array([v.normal[:] for v in V])
B='G:/Firelily_game/model3d/'
a,ta,na=ring(B+'head/火莉莉_头.blend','头'); b,tb,nb=ring(B+'body/tmp/step04_now.blend','素体')
D=np.linalg.norm(a[:,None]-b[None],axis=2); j=D.argmin(1); ang=np.degrees(np.arccos(np.clip(-(ta*tb[j]).sum(1),-1,1))); an=np.degrees(np.arccos(np.clip((na*nb[j]).sum(1),-1,1)))
print('点数',len(a),len(b),'最大间距 mm',D.min(1).max()*1e3,'切线夹角 平均/最大',ang.mean(),ang.max(),'法线夹角',an.mean(),an.max())
