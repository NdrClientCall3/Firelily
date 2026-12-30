from core import *
w=np.load(TP+'/w.npz'); a=np.load(TP+'/a.npz'); k=np.load(TP+'/k.npz'); K=k['KC'].astype(float)
np.savez(TP+'/pack.npz',P0=P0,F0=np.array(FC),m0=MATC,W0=w['WC'],K0=K,P1=HI0,F1=FQ,m1=MATQ,W1=w['WH'],K1=np.array([S@q for q in K]),names=k['names'],part=a['part'],_SB=a['SB'],_BK=a['BK'],_ON=a['ON'],_PN=a['PN'],bones=np.array(BN))
