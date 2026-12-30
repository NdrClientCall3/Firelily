# 网页的骨头四元数（和 correctives.json）→ Blender 骨架。给 exec 用：需要 Matrix Vector math np Q
wq=lambda q:Q((q[3],q[0],-q[2],q[1])).to_matrix() if q else Matrix(((1,0,0),(0,1,0),(0,0,1)))
def rotvec(ar,R3,b):
    q=R3.to_quaternion()
    if b[:4] in('uarm','thig'):
        x=Vector(ar.data.bones[b].tail_local)-Vector(ar.data.bones[b].head_local); x.normalize(); d=Vector((q.x,q.y,q.z)).dot(x); t=Q((q.w,*(x*d))); 
        if t.magnitude>1e-8: t.normalize()
        q=q@t.conjugated()
    if q.w<0: q=-q
    v=Vector((q.x,q.y,q.z)); l=v.length; return Vector() if l<1e-9 else v/l*math.degrees(2*math.atan2(l,q.w))
def pose_web(ar,F,COR,H0=(0,.845,-.004)):
    """F：q 四元数，hips 骨盆世界位置，lift 抬高"""
    for b in ar.pose.bones: b.matrix_basis=Matrix()
    for n,q in F['q'].items():
        b=ar.pose.bones.get(n)
        if not b or n=='root': continue
        r=b.bone.matrix_local.to_3x3(); b.rotation_mode='QUATERNION'; b.rotation_quaternion=(r.inverted()@wq(q)@r).to_quaternion()
    h=ar.pose.bones['hips']; d=np.array(F['hips'])-np.array(H0)+(0,F.get('lift',0),0); h.location=h.bone.matrix_local.to_3x3().inverted()@Vector((d[0],-d[2],d[1])); val={}
    for k,c in COR.items():
        q=F['q'].get(c['bone']); x=np.array(c['curve']); w=c['axis']; ax=Vector((w[0],-w[2],w[1])).normalized(); val[k]=float(np.interp(rotvec(ar,wq(q),c['bone']).dot(ax),x[:,0],x[:,1])) if q else 0.
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks[1:]:
                if k.name in COR: k.value=val.get(k.name,0)
    bpy.context.view_layer.update(); return val
def posed(o): e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',v); return v.reshape(-1,3)
