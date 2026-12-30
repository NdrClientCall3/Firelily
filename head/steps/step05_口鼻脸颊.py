# 步 5（1110–1470 秒）：拉出鼻尖和嘴，脸颊鼓起来，绕眼绕嘴的环，切出嘴缝
from lib import *
n,P,F,c=cage.build(cage.Fc+cage.CAP)
P,f=solve.run(n,P,F,c,it=15,wv={'q0':.45,'q3':.45},maxd=30)
finish('step05','口鼻脸颊',n,P,F,[1170,1320,1410],['q0','q3','q1'])
