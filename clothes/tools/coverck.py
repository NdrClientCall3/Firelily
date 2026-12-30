import json,struct,numpy as np,sys
def ld(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n]),b[28+n:]
J,B=ld('webtest/models/firelily.glb'); q=J['scenes'][0]['extras']['q']
for it in('basetop','sailor_top'):
    W,BW=ld('webtest/models/wear/%s.glb'%it); cv=W['scenes'][0]['extras']['wear']['cover']
    for m in J['meshes']:
        k0=m['name'].replace('m_','')
        if k0 not in cv: continue
        A=J['accessors'][m['primitives'][0]['attributes']['POSITION']]; V=J['bufferViews'][A['bufferView']]; st=V.get('byteStride',8); s=V.get('byteOffset',0)+A.get('byteOffset',0); P=np.stack([np.frombuffer(B,'<i2',1,s+i*st+2*a)[0] for i in range(A['count']) for a in range(3)]).reshape(-1,3)/32767*q[3]+np.array(q[:3]); v=W['bufferViews'][cv[k0]]; c=np.frombuffer(BW,'u1',v['byteLength'],v.get('byteOffset',0))[:len(P)]/255*50
        for g in(1,-1):
            k=(P[:,0]*g>.11)&(P[:,0]*g<.21)&(P[:,1]>1.0)&(P[:,1]<1.17); z=np.where(k&(c<3)&(P[:,1]>1.085))[0]; print(it,'侧',g,'点',k.sum(),'z>1.085 且没罩住',len(z)); print(np.unique(np.c_[P[z]*1e3,c[z]].round(0),axis=0)[:20].tolist())
        # 袖子里面孤立的“没罩住”点：沿胳膊方向比同一圈的边界更靠肩
        a=np.array((.106,1.203,-.007)); e=np.array((.195,.988,-.013)); d=(e-a)/np.linalg.norm(e-a)
        for g in(1,-1):
            Q=P*np.array((g,1,1)); l=(Q-a)@d; r=np.linalg.norm(Q-a-l[:,None]*d,axis=1); k=(r<.05)&(l>.03)&(l<.17); u=np.unique(np.c_[(Q[k]*1e3).round(0),(l[k]*1e3).round(0),c[k].round(0)],axis=0); bad=u[(u[:,4]<3)&(u[:,3]<118)]; print('孤立',it,g,bad[np.argsort(bad[:,3])][:14].tolist())
