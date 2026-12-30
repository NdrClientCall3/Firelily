import pickle,numpy as np
d=pickle.load(open('tmp/s11.pkl','rb')); O,D,w,n=d['J']['frame']; V=np.array(d['V']); T=d['TAG']['hand']; m=T['掌']; N=lambda R:[None if i is None else round(float((V[i]-O)@n)*1e3,1) for i in R]; L=lambda R:[None if i is None else (round(float((V[i]-O)@D)*1e3),round(float((V[i]-O)@w)*1e3)) for i in R]
for k in('A1','A2'): print(k,'P8..P0',N(m[k][7:15]))
for k in('RC','RD','RE'): print(k,N(m[k][10:19]))
for k in('RF','RG','RR'): 
    if k in m: print(k,N(m[k][18:35]))
print(L(m['RD'][10:19]))
