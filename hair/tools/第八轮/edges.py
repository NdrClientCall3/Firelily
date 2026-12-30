# 正面投影的外缘：每个高度里最外层、鬓发外缘的 |x|，看眼到嘴是不是竖直。python edges.py [pkl]
import sys,numpy as np; sys.path.insert(0,'tools'); import slices as S
P=S.load(sys.argv[1] if len(sys.argv)>1 else 'tmp/strands.pkl'); Z=[1.5,1.45,1.43,1.41,1.395,1.38,1.365,1.35,1.335,1.32,1.31,1.30,1.29,1.28]
def mx(z,f,sg,ax=0):
    q=[S.cutz(t,z)[:,:,ax]*sg for n,t,_ in P if f(n)]; q=[x.max() for x in q if len(x)]; return max(q)*1000 if q else float('nan')
for nm,f,ax,sgs in (('最外缘',lambda n:1,0,(-1,1)),('鬓发外缘',lambda n:n[:1]=='鬓',0,(-1,1)),('鬓发内缘',lambda n:n[:1]=='鬓',0,(-2,2)),('后脑',lambda n:n[:1]!='刘',1,(1,))):
    for sg in sgs:
        if abs(sg)==2: v=[min([1000*np.abs(S.cutz(t,z)[:,:,0]).min() for n,t,_ in P if n[:2]==('鬓右' if sg<0 else '鬓左') and len(S.cutz(t,z))],default=float('nan')) for z in Z]
        else: v=[mx(z,f,sg,ax) for z in Z]
        e=[x for x,z in zip(v,Z) if 1.335<=z<=1.41]; print(nm,'右' if sg<0 else '左',' '.join('%.0f'%x for x in v),'| 眼到嘴相差 %.1f'%(max(e)-min(e)))
