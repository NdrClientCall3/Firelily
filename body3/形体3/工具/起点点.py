# 起点也配上权重，好穿同一套代衣做对比
import numpy as np,骨 as G
d=np.load('起点.npz'); t=np.load('../tmp/f.npz')['tag']; P=d['P']; W,a=G.weights(P,d['F'],t); np.savez('../tmp/起点f.npz',P=P,F=d['F'],mi=d['mi'],tag=t,W=W,t=a,关节名=np.array(list(G.关节)),关节=np.array(list(G.关节.values())))
