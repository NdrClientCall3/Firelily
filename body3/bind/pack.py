from core import *
w=np.load(TP+'/w.npz'); a=np.load(TP+'/a.npz'); k=np.load(TP+'/k.npz'); K=k['KC'].astype(float)
from scipy.spatial import cKDTree; lz=np.load(TP+'/lines.npz'); LN={}; KH=k['KH'].astype(float)
for q in [n[:-2] for n in lz.files if n.endswith('_P')]: d,i=cKDTree(HI0).query(lz[q+'_P'],k=3); v=1/(d+1e-5); v/=v.sum(1,keepdims=True); W_=np.einsum('nk,nkb->nb',v,w['WH'][i]); o_=np.argsort(-W_,1)[:,4:]; np.put_along_axis(W_,o_,0,1); W_[W_<.004]=0; LN['LW_'+q]=W_/W_.sum(1,keepdims=True); LN['LK_'+q]=np.einsum('nk,mnkc->mnc',v,KH[:,i]); print('细线',q,'离皮肤最远 mm %.2f'%(d[:,0].max()*1e3))
np.savez(TP+'/pack.npz',_BL=a['BL'],**LN,P0=P0,F0=np.array(FC),m0=MATC,W0=w['WC'],K0=K,P1=HI0,F1=FQ,m1=MATQ,W1=w['WH'],K1=KH,names=k['names'],part=a['part'],_SB=a['SB'],_BK=a['BK'],_ON=a['ON'],_PN=a['PN'],bones=np.array(BN))
