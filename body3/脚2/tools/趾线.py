# 量二到五趾趾背、趾腹中线的高度（局部毫米），和骨架的节高点对照
import pickle,sys,numpy as np,cc,rou,gu; from vk import *; import vtk
d=pickle.load(open('../steps/'+(sys.argv[1] if len(sys.argv)>1 else '成.pkl'),'rb')); X,G=d['P'],d['F'].tolist()
for _ in range(2): X,G=cc.subdiv(G,X)
t=vtk.vtkOBBTree(); p=pd(X,np.array(G)); tr=vtk.vtkTriangleFilter(); tr.SetInputData(p); tr.Update(); p=tr.GetOutput(); t.SetDataSet(p); t.BuildLocator()
from scipy.interpolate import CubicSpline as Cs
B={x[0]:x for x in gu.LONG}
for n,T in list(d['toe'].items())[1:]:
    c=np.array(T['c'],float); f=Cs(c[:,0],c[:,1]); L=c[-1,0]; r=[]
    for u in np.arange(L-52,L-1,4):
        q=vtk.vtkPoints(); t.IntersectWithLine((u,float(f(u)),60),(u,float(f(u)),-5),q,None); z=[q.GetPoint(i)[2] for i in range(q.GetNumberOfPoints())]; r.append((int(u-L),round(max(z),1),round(min(z),1)) if z else None)
    k={'二':'二趾','三':'三趾','四':'四趾','小':'五趾'}[n]; b=B[k+'近节']; print(n,'骨：近节头离趾尖',round(b[2][0]-L,1),'顶高',b[2][2]+b[5]); print('  离尖,背,腹',r)
