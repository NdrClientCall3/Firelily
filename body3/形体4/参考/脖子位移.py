# 脖子段的位移，只由坐标决定（米，Blender 坐标：Z 上，脸朝 -Y）。别的头文件（头、描边壳）套同一个：
#   import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/形体3'); from 脖子位移 import 位移
#   新坐标 = 旧坐标 + 位移(旧坐标)        # n×3。输入是 起点.blend / 现在头文件那套坐标，只能套一次；有形变的把同一个位移加到每个形变上
# 下巴、下颌、脸、耳朵、后脑位移恒为 0
import numpy as np
def _s(t): t=np.clip(t,0,1); return t*t*t*(t*(6*t-15)+10)
后移=.009; 放宽=.05               # 脖根往后移（脖子从背上斜着往前上方长，而不是一根直管子），并略放宽
顶前,顶后=1.291,1.334             # 喉咙侧、后颈侧：这个高度以上位移为 0
根=1.215; 前后=(-.055,.020)
def 位移(P):
    P=np.asarray(P,float).reshape(-1,3); x,y,z=P.T; D=np.zeros_like(P)
    top=顶前+(顶后-顶前)*np.clip((y-前后[0])/(前后[1]-前后[0]),0,1); k=_s((top-z)/(top-根))
    D[:,1]=后移*k; D[:,0]=放宽*x*k
    return D
