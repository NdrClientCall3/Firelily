# frame(秒)：取教程那一刻的画面
import os,glob
from img import load
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")
def frame(sec):   # 教程画面
    s0=30+((sec-30)//360)*360; 
    for f in glob.glob(os.path.join(ROOT,'study/头/*.jpg')):
        a,b=[int(x) for x in os.path.basename(f)[:-4].split('-')]
        if a<=sec<=b:
            im=load(f); h,w=im.shape[0]//4,im.shape[1]//3; i=round((sec-a)/((b-a)/11)); return im[(i//3)*h:(i//3+1)*h,(i%3)*w:(i%3+1)*w]
