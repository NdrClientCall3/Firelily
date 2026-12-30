# 网页物理的取样结果 -> 每个动作里头发陷进头的最深处。blender -b w.blend --python physchk.py -- strands.pkl phys.json
import bpy,sys,json,pickle,numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]; S=pickle.load(open(a[0],'rb')); R=json.load(open(a[1],encoding='utf8')); dg=bpy.context.evaluated_depsgraph_get(); bv=BVHTree.FromObject(bpy.data.objects['头'],dg)
def inside(p):
    v=0
    for d in ((.13,.21,.97),(.9,-.3,.31),(-.8,.5,.33)):
        d=Vector(d).normalized(); c=0; o=Vector(p)
        for _ in range(20):
            q=bv.ray_cast(o,d)
            if q[0] is None: break
            c+=1; o=q[0]+d*1e-5
        v+=c%2
    return v>=2
W=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1); out={}; mv={}
for r in R:
    for s in S:
        if s['name'] in('衬底','头顶底片','头带') or s['name'].startswith('发根线'): continue
        V=np.asarray(s['V'],float); Q=W(V); P=np.zeros_like(Q); X=np.c_[Q,np.ones(len(Q))]
        for b,w in s['wt'].items():
            M=np.eye(4) if b=='head' else np.array(r['m'][b]).reshape(4,4).T; P+=(X@M.T)[:,:3]*np.asarray(w)[:,None]
        B=np.stack([P[:,0],-P[:,2],P[:,1]],1); mv[r['act']]=max(mv.get(r['act'],0),np.linalg.norm(B-V,axis=1).max())
        for v in B:
            q=bv.find_nearest(Vector(v),.06)
            if q[0] is None: continue
            if inside(v):
                k=(r['act'],s['name']); out[k]=max(out.get(k,0),round(q[3]*1000,1))
for t in dict.fromkeys(r['act'] for r in R): print('PHY',t,'发尖最大位移 %.0f mm'%(mv[t]*1000),'陷入(mm)',{k[1]:v for k,v in out.items() if k[0]==t})
