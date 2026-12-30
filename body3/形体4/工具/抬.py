# 肩胛带往上抬多少、躯干各高度跟着走多少（米）。只用 numpy，Blender 里也能用
import numpy as np
高=.037
def _s(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def 躯(z): z=np.asarray(z,float); return z+高*_s((z-.90)/.29)      # 腰以下几乎不动，往上渐渐到整个 高
def 颈(P):
    """颈段：下面跟着肩抬，往上渐渐为 0（前 1.291、后 1.334 以上不动），脖子因此变短。返回竖直方向的量"""
    P=np.asarray(P,float).reshape(-1,3); x,y,z=P.T; top=1.291+.043*np.clip((y+.055)/.075,0,1); return 高*(1-_s((z-1.205)/(top-1.205)))
