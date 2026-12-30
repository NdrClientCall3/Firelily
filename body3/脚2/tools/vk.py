# VTK 快速出图
import vtk,numpy as np
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy,numpy_to_vtkIdTypeArray
def pd(P,F):
    o=vtk.vtkPolyData(); pt=vtk.vtkPoints(); pt.SetData(numpy_to_vtk(np.ascontiguousarray(P,float),deep=1)); o.SetPoints(pt)
    F=np.asarray(F); c=vtk.vtkCellArray(); a=np.c_[np.full(len(F),F.shape[1]),F].ravel().astype(np.int64); c.SetCells(len(F),numpy_to_vtkIdTypeArray(a,deep=1)); o.SetPolys(c); return o
def norm(p,fa=180,flip=False):
    n=vtk.vtkPolyDataNormals(); n.SetInputData(p); n.SetFeatureAngle(fa); n.SplittingOff(); n.ConsistencyOn(); n.AutoOrientNormalsOn(); n.Update(); return n.GetOutput()
def actor(p,col=(.72,.72,.72),op=1,edge=None):
    m=vtk.vtkPolyDataMapper(); m.SetInputData(p); m.ScalarVisibilityOff(); a=vtk.vtkActor(); a.SetMapper(m); q=a.GetProperty(); q.SetColor(col); q.SetOpacity(op); q.SetInterpolationToPhong(); q.SetAmbient(.12); q.SetDiffuse(.88); q.SetSpecular(.14); q.SetSpecularPower(18)
    if edge: q.EdgeVisibilityOn(); q.SetEdgeColor(edge)
    return a
class Stage:
    """世界坐标 mm。视线用 yaw/pitch：yaw 0 正面（从脚尖看），90 从 +X（外侧），pitch 90 顶面"""
    def __init__(s,acts,bg=(.60,.60,.60)):
        s.r=vtk.vtkRenderer(); s.r.SetBackground(bg); s.w=vtk.vtkRenderWindow(); s.w.SetOffScreenRendering(1); s.w.SetMultiSamples(8); s.w.AddRenderer(s.r)
        for a in acts: s.r.AddActor(a)
        s.r.RemoveAllLights()
        for pos,i in(((-.75,1.0,.62),1.02),((.9,.1,.7),.26),((0,-1,.5),.14)):
            l=vtk.vtkLight(); l.SetLightTypeToCameraLight(); l.SetPosition(*pos); l.SetFocalPoint(0,0,0); l.SetIntensity(i); s.r.AddLight(l)
        try:
            ss=vtk.vtkSSAOPass(); b=vtk.vtkRenderStepsPass(); ss.SetRadius(14); ss.SetBias(.4); ss.SetKernelSize(128); ss.BlurOn(); ss.SetDelegatePass(b); s.r.SetPass(ss)
        except Exception as e: print('ssao',e)
    def shot(s,yaw,pit,c,h,W=520,H=520):
        t,p=np.radians(yaw),np.radians(pit); back=np.array([np.sin(t)*np.cos(p),-np.cos(t)*np.cos(p),np.sin(p)]); right=np.array([np.cos(t),np.sin(t),0]); up=np.cross(back,right)
        k=s.r.GetActiveCamera(); k.ParallelProjectionOn(); k.SetFocalPoint(*c); k.SetPosition(*(np.array(c)+back*600)); k.SetViewUp(*up); k.SetParallelScale(h/2); s.r.ResetCameraClippingRange(); s.w.SetSize(W,H); s.w.Render()
        f=vtk.vtkWindowToImageFilter(); f.SetInput(s.w); f.ReadFrontBufferOff(); f.Update(); o=f.GetOutput(); d=o.GetDimensions(); return vtk_to_numpy(o.GetPointData().GetScalars()).reshape(d[1],d[0],-1)[::-1,:,:3].copy()
