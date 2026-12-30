# 逐高度量：模型（整身镜像，细分 n 档）对底图。measure.py 步号 [档数]
import sys,numpy as np; sys.path.insert(0,'tools'); import cc; from PIL import Image,ImageDraw
st=sys.argv[1]; lv=int(sys.argv[2]) if len(sys.argv)>2 else 1; T=len(sys.argv)>3
d=np.load('tmp_a/%s.npz'%st,allow_pickle=True); X=d['P'].astype(float); F=[list(map(int,f)) for f in d['F']]; cen=[i for i in range(len(X)) if abs(X[i,0])<1e-7]; ix,sg,G,mp=cc.mirror(len(X),F,cen); Y=X[ix]; Y[:,0]*=np.where(sg==0,0,sg); nm=[str(q) for q in d['n']] if 'n' in d else None
for _ in range(lv): Y,G=cc.subdiv(G,Y)
S=2500; pr=np.load('tmp_a/prof.npz'); I=lambda k,z:float(np.interp(z,pr['z'],pr[k])); G=np.array(G); q=Y[G]; arm=(np.abs(q[:,:,0]).min(1)>.127)
def sil(ax,sel):
    im=Image.new('1',(3600,3400)); D=ImageDraw.Draw(im)
    for f in q[sel]: D.polygon([(1800+p[ax]*S,3350-p[2]*S) for p in f],fill=1)
    return np.asarray(im)
A=sil(0,~arm); B=sil(1,~arm); C=sil(0,(~arm)&(q[:,:,0].min(1)>1e-9))
def at(M,z,mid=False):
    r=M[int(round(3350-z*S))]; w=np.where(r)[0]
    if not len(w): return 0
    if mid: a=b=1800; 
    if mid:
        while r[a-1]: a-=1
        while r[b]: b+=1
        return (b-a)/S*1e3
    return (w[-1]-w[0]+1)/S*1e3
bad=0; print('z      宽目标 实际 差%% | 厚目标 实际 差%%  (细分 %d 档)'%lv)
for z in(1.10,1.08,1.05,1.02,.98,.94,.90,.86,.82,.79,.75,.72): 
    a,t,c,u=at(A,z,True),2e3*I('o',z),at(B,z),1e3*(I('b',z)-I('f',z)); bad+=(abs(a/t-1)>.03)+(abs(c/u-1)>.03); print('%.2f 躯干 %4.0f %4.0f %+5.1f | %4.0f %4.0f %+5.1f'%(z,t,a,(a/t-1)*100,u,c,(c/u-1)*100))
for z in(.66,.62,.58,.54,.50,.47,.43,.40,.37,.34,.31,.28,.25,.22,.20,.15,.11):
    a,t,c,u=at(C,z),1e3*(I('o',z)-I('i',z)),at(B,z),1e3*(I('b',z)-I('f',z)); bad+=(abs(a/t-1)>.03)+(abs(c/u-1)>.03); print('%.2f 单腿 %4.0f %4.0f %+5.1f | %4.0f %4.0f %+5.1f'%(z,t,a,(a/t-1)*100,u,c,(c/u-1)*100))
print('超 3% 的项',bad,'膝间空隙 %.0f'%(at(A,.47)-2*at(C,.47)),'整体面',len(G))
if not T:
    e=np.array(list(cc.edges_of(G.tolist()))); o=[]
    for x in(.15,.20,.25,.30,.353,.40,.44,.49,.54):
        u,v=Y[e[:,0]],Y[e[:,1]]; k=((u[:,0]-x)*(v[:,0]-x)<=0)&(np.abs(u[:,0]-v[:,0])>1e-9); t=((x-u[k,0])/(v[k,0]-u[k,0]))[:,None]; p=u[k]+(v[k]-u[k])*t; ii=lambda n:float(np.interp(x-.108,pr['s'],pr[n]))*1e3; o.append('x%.2f %.0f/%.0f（%.0f/%.0f）'%(x,np.ptp(p[:,2])*1e3,np.ptp(p[:,1])*1e3,ii('av'),ii('ah')))
    print('手臂 上下/前后（目标） ',' '.join(o))
