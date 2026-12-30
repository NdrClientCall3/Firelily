import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import pattern as pt
P=pt.auto(); cd=np.load(BD+'col_top.npz'); T=tree(mesh('c',cd['P'],cd['F'])); V,F,S,ID=pt.build(P); W=pushout(T,pt.wrap(P,V,ID,frontsurf(T)),list(ID.values()),.0075,keep=pt.pins(P,ID),sew=S)
for k in('F','B','SFL','SBL'):
    I=ID[k]
    for nm,a,b in(('纵' if k in 'FB' else '绕',I[:-1],I[1:]),('横' if k in 'FB' else '沿',I[:,:-1],I[:,1:])):
        L=lambda X:np.linalg.norm(X[a]-X[b],axis=-1); lv,lw=L(V),L(W); ax=0 if nm in'纵绕' else 1; r=lw.sum(ax)/lv.sum(ax); print(k,nm,'整条线 3D/平片',np.round(r[::max(1,len(r)//9)],2))
print({k:v for k,v in P.items() if k[0] in 'FBWHSA'})
