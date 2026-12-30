# 手的六个姿势，从手背、掌心、拇指侧看。角度从伸直算；静止已有的弯曲在 fist() 里减掉
import sys,json,numpy as np; sys.path.insert(0,'tools'); from pose import *
s1=np.sign(np.dot(np.cross(D,Wr),-Nn)); opp=lambda a:(D*s1,a)                       # 拇指转向掌心
s2=np.sign(np.dot(np.cross(Nn,Wr),D)); add=lambda a:(Nn*s2,a)                        # 拇指向食指收
spr=lambda a:(Nn*s2,a)                                                              # 手指：正=朝小指侧收
tf=lambda k,a:flex('th%dL'%k,a)
def F_(ix,md,rg,lt,sp=(0,0,0,0),th=((),0,0)):
    rest=dict(ix=(12,17,9),md=(15,20,11),rg=(18,22,12),lt=(20,22,12)); p={}
    for f,a,s in zip(('ix','md','rg','lt'),(ix,md,rg,lt),sp):
        for j in range(3): x=flex(f+'%dL'%(j+1),a[j]-rest[f][j]); p[f+'%dL'%(j+1)]=[spr(s),x] if j==0 and s else x
    p['th1L']=list(th[0]) or [(D,0)]; p['th2L']=tf(2,th[1]); p['th3L']=tf(3,th[2]); return p
rs=[(12,17,9),(15,20,11),(18,22,12),(20,22,12)]
POSE={'自然垂手':F_(*rs),'张开':F_((0,4,3),(0,4,3),(1,5,3),(3,6,4),(-6,-1,4,9),((add(-14),opp(-8)),-4,-6)),
 '半握':F_((38,48,26),(42,52,28),(46,54,28),(48,52,28),(2,0,-1,-4),((opp(26),add(6)),12,16)),
 '握拳':F_((84,104,68),(86,104,68),(88,104,68),(90,104,68),(4,0,-4,-9),((opp(46),add(16)),35,38)),
 '捏合':F_((48,46,24),(36,42,22),(28,34,18),(22,28,16),(3,0,-1,0),((opp(40),add(10)),14,20)),
 '比食指':F_((4,6,4),(86,104,68),(88,104,68),(90,104,68),(2,0,-4,-9),((opp(48),add(14)),32,36))}
import os,glob
import corrective as C
for q in glob.glob('tmp/pose_*.json'):
    n=os.path.basename(q)[5:-5]; j_=json.load(open(q,encoding='utf8')); a=[j_['f'][f][1:] for f in('ix','md','rg','lt')]; p=F_(*a,sp=[j_['f'][f][0] for f in('ix','md','rg','lt')]); x=j_['th']
    p['th1L']=[(D,x[0]),(Nn,x[1]),(Wr,x[2])]; p['th2L']=flex('th2L',x[3]); p['th3L']=flex('th3L',x[4]); POSE[n]=p
SHOW=['自然垂手','张开','半握','握拳','捏合','比食指']
if __name__=='__main__':
    P0=R['P']; f=R['F']; keep=np.isin(R['part'],(4,5))&(P0[f][:,:,0].min(1)>0); o=dict(F=f[keep],part=R['part'][keep],mat=R['mat'][keep]); V=[]
    O=hd[0]
    for n in SHOW:
        p=POSE[n]; o['P_'+n]=C.corr(n,p,lbs(p))
        for k,B in enumerate((Nn,-Nn,Wr)):
            U=D; Rr=np.cross(U,B); V.append(dict(pose=n,axes=[list(map(float,Rr)),list(map(float,U)),list(map(float,B))],c=list(map(float,O+D*(.062 if n in('自然垂手','张开','比食指') else .045)+Nn*-.01*(k==2))),wh=[.22,.22],pp=1900,out=f'tmp/hp_{n}_{k}.png'))
    np.savez('tmp/hp.npz',**o)
    for k in(0,1): json.dump([v for i,v in enumerate(V) if i//3%2==k],open(f'tmp/hp{k}.json','w',encoding='utf8'))
