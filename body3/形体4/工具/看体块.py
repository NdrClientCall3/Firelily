# python 看体块.py 输出.npz z0 z1 步长 → 体块等值面网格（只为看形）
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, 体块 as B, vtk
from vtk.util import numpy_support as ns
z0,z1,h=[float(v) for v in sys.argv[2:5]]; x=np.arange(-h*2,.36,h); y=np.arange(-.12,.10,h); z=np.arange(z0,z1,h); Z,Y,X=np.meshgrid(z,y,x,indexing='ij'); G=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1)
V=np.concatenate([B.f(g) for g in np.array_split(G,len(G)//20000+1)]); im=vtk.vtkImageData(); im.SetDimensions(len(x),len(y),len(z)); im.SetSpacing(h,h,h); im.SetOrigin(x[0],y[0],z[0]); im.GetPointData().SetScalars(ns.numpy_to_vtk(V,deep=1))
fe=vtk.vtkFlyingEdges3D(); fe.SetInputData(im); fe.SetValue(0,0); fe.Update(); o=fe.GetOutput(); P=ns.vtk_to_numpy(o.GetPoints().GetData()).astype(float); T=ns.vtk_to_numpy(o.GetPolys().GetData()).reshape(-1,4)[:,1:]
k=(P[T][:,:,0].mean(1)>-1e-4); T=T[k]; g=B.grad(P); g/=np.linalg.norm(g,axis=1)[:,None]; np.savez(sys.argv[1],P=P,T=T,N=g); print(len(P))
