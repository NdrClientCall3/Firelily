# 第 36 步（B 站版 2068 秒）：和头合并：脖子口从 16 点转成 32 点，逐个对上头副本的断口；接缝上下的方向顺着头走
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from body import *
b=Whole('35'); b.cen(); hr=np.load(TMP+'headring.npz'); B,U=hr['B'],hr['U']; assert len(B)==17
R5=['R%d'%i for i in range(5)]; N5=['N%d'%i for i in range(5)]; R9=openrow(R5); M9=midrow(R5,N5,False); N9=openrow(N5); top=[]
for k in range(0,8,2):                                                                                       # 转弯切刀：每两个面上口多两点，全四边
    a,c,d=R9[k:k+3]; b.knife([(a,c),(c,M9[k+1]),(c,d)],'u%d v%d u%d s%d t%d'%(k,k,k+1,k,k)); top+=[a,'u%d'%k,c,'u%d'%(k+1)]
top.append(R9[8]); assert len(top)==17 and all(b.edge(x,y) for x,y in zip(top,top[1:]))
for n,p in zip(top,B): b.v(n).co=Vector(p); b.clip(b.v(n))                                                    # 32 点（半边 17）逐个重合
Dn=B-U; Dn/=np.linalg.norm(Dn,axis=1,keepdims=True)                                                          # 头那边最后一排的走向，身体第一排接着走
bd=b.cen()
def put(n,p): b.v(n).co=Vector(p); b.clip(b.v(n))
H=.0060
for j in range(9): put(M9[j],B[2*j]+Dn[2*j]*(H*1.0))                                                          # 下一排
for k in range(0,8,2):
    j=2*k+2; put('v%d'%k,B[j]+Dn[j]*H*.5); put(M9[k+1],B[j]+Dn[j]*H*1.05)
    for n,q in(('s%d'%k,2*k+1),('t%d'%k,2*k+3)): put(n,B[q]+Dn[q]*H*.62)
b.cut(list(zip(M9,N9)),' '.join('e%d'%i for i in range(9)),.5)                                                # 脖根再补一圈，弯分三圈走，不在接缝下面突然拐平
for ns,z,rx,f,bk in((['e%d'%i for i in range(9)],1.2530,.0412,-.0520,.0312),(N9,1.2425,.0515,-.0560,.0380)):
    for i,n in enumerate(ns): a=math.pi*i/8; put(n,(rx*math.sin(a) if 0<i<8 else 0,(f+bk)/2-(bk-f)/2*math.cos(a),z+(.0020 if ns is N9 else .0005)*math.sin(a)-(.0030 if ns is N9 else 0)*max(0,math.cos(a))))
lk=top+M9+['%s%d'%(c,k) for c in 'vst' for k in range(0,8,2)]
b.smooth((0,-.010,1.232),.075,.40,3,lk+['e%d'%i for i in range(9)]); b.smooth((0,-.010,1.240),.075,.30,2,lk)           # 脖根到肩一条顺坡
def seam():
    """细分一档后，断口每一列的法线和头那边比；返回沿走向的偏差"""
    b.bm.verts.index_update(); P=np.array([v.co[:] for v in b.bm.verts]); F=[[v.index for v in f.verts] for f in b.bm.faces]; keep=[f for f in F if P[f,2].min()>1.20]; C=b.cen(); ce=[i for i,v in enumerate(b.bm.verts) if v[b.L].decode() in C]; ix,sg,G,mp=cc.mirror(len(P),keep,ce); Y=P[ix]; Y[:,0]*=np.where(sg==0,0,sg)
    Y,G=cc.subdiv(G,np.nan_to_num(Y)); G=np.array(G); N=np.zeros_like(Y); q=Y[G]
    for k in range(4):                                                                                       # 和 Blender 一样按夹角加权
        a=q[:,(k+1)%4]-q[:,k]; c=q[:,k-1]-q[:,k]; n=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; w=np.arccos(np.clip((a*c).sum(1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(c,axis=1)+1e-12),-1,1)); np.add.at(N,G[:,k],n*w[:,None])
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; out=[]
    for j,n in enumerate(top):
        i=b.v(n).index; hq=np.linalg.norm(hr['Q']-Y[i],axis=1).argmin(); hn=hr['QN'][hq]; t=Dn[j]-hn*(Dn[j]@hn); t/=np.linalg.norm(t); nb=N[i]*(1 if N[i]@hn>0 else -1); out.append((nb@t,hn,math.degrees(math.acos(min(1,nb@hn)))))
    return out
row2=lambda j:[M9[j//2]] if j%4==0 else ['v%d'%((j-2)//2),M9[j//2]] if j%4==2 else ['s%d'%(j//4*2)] if j%4==1 else ['t%d'%(j//4*2)]
for it in range(12):                                                                                         # 第二排沿法线微推，让接缝两边法线一致
    E=seam()
    if it in(0,11): print('INFO 接缝列法线差（度） 平均 %.2f 最大 %.2f'%(np.mean([e[2] for e in E]),max(e[2] for e in E)))
    for j,(e,hn,_) in enumerate(E):
        for n in row2(j): v=b.v(n); v.co+=Vector(hn*float(e)*H*1.3); b.clip(v)
for f in b.bm.faces:
    if any(v[b.L].decode() in top for v in f.verts) or all(v.co.z>1.2500 for v in f.verts): f.material_index=1
b.save('36'); import shutil; shutil.copy(TMP+'head_n.npz',TMP+'head_use.npz')
print('INFO 断口重合 最大差 mm',max((vv(b.v(n).co)-p).__abs__().max() for n,p in zip(top,B))*1e3)
