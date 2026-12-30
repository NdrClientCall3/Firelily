import numpy as np
s=np.load('tmp/sil.npz')['s']; K=503.75
def runs(r,off=0):
    d=np.diff(np.r_[0,r.astype(int),0]); return [(a+off,b+off) for a,b in zip(np.where(d==1)[0],np.where(d==-1)[0]) if b-a>2]
print('z y | front runs | side runs | back runs')
for y in list(range(214,250,4))+list(range(250,870,12)):
    print('%.3f %d'%((868-y)/K,y),runs(s[y,:420]),'|',runs(s[y,860:1120],860),'|',runs(s[y,1190:],1190),'| q',runs(s[y,450:800],450))
