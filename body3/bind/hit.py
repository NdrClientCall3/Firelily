# 真互穿检查：摆好姿势的三角形两两相交，离得近的邻居不算。blender 里跑，读 tmp/hit.npz
import bpy,sys,os,numpy as np; from mathutils.bvhtree import BVHTree
H=os.path.dirname(os.path.abspath(__file__)); z=np.load(os.environ.get('FL_OUT',H)+'/tmp/hit.npz'); F=z['F']; T=np.r_[F[:,[0,1,2]],F[:,[0,2,3]]]; P0=z['rest']; C0=P0[T].mean(1); part=z['part']
for n in z['names']:
    X=z['X_'+str(n)]; b=BVHTree.FromPolygons(X.tolist(),T.tolist(),epsilon=0); o=np.array([p for p in b.overlap(b) if p[0]<p[1]] or np.zeros((0,2),int)); 
    if len(o): o=o[(np.linalg.norm(C0[o[:,0]]-C0[o[:,1]],axis=1)>.022)&(X[T[o[:,0]]].mean(1)[:,0]>-.02)]
    if not len(o): print('HIT',n,'没有互穿'); continue
    c=X[T[o]].mean((1,2)); pr={}; 
    for i,j in o: k=tuple(sorted((int(part[T[i][0]]),int(part[T[j][0]])))); pr[k]=pr.get(k,0)+1
    dp=[]                                                 # 深度：甲区的点到乙区最近面的背面有多远
    for a_,b_ in pr:
        for A_,B_ in((a_,b_),(b_,a_)):
            tb=T[(part[T]==B_).all(1)&(X[T].mean(1)[:,0]>-.02)]; va=np.unique(T[o[:,0]]); va=np.unique(np.r_[va,np.unique(T[o[:,1]])]); va=va[part[va]==A_]
            if a_==b_ or not len(tb) or not len(va): continue
            t2=BVHTree.FromPolygons(X.tolist(),tb.tolist())
            for v in va:
                l,nn,i,d=t2.find_nearest(X[v].tolist())
                if l is None or np.linalg.norm(P0[v]-P0[tb[i]].mean(0))<.02: continue
                s=(X[v]-np.array(l))@np.array(nn)
                if s<0 and abs(s)>.6*d: dp.append(-s*1e3)
    print('HIT',n,'最深 mm %.1f'%max(dp or [0]),'中位 %.1f'%np.median(dp or [0]),len(o),'对，分区',pr,'中心',c.mean(0).round(3),'范围 mm',(np.ptp(c,axis=0)*1e3).round(0))
