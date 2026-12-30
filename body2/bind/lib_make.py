# 只跑过一次：从 body2 那份网格（点有名字）取出手的权重、手和脚的关节，存成 手脚库.npz。新网格靠它，不再靠点名点序。以后不用再跑
from core import *
w=np.load(H+'/tmp/w_named.npz'); W=w['WC'][:NH]; r=np.load(H+'/tmp/rig_named.npz'); bn=[str(b) for b in r['bones']]; hd={b:p for b,p in zip(bn,r['head'])}; tl={b:p for b,p in zip(bn,r['tail'])}
hand=np.array([n.startswith('h:') for n in NAME]); foot=np.array([n.startswith('f:') for n in NAME]); fb=[b for b in BN if b[-1]=='L' and b[:3] in('ix1','ix2','ix3','md1','md2','md3','rg1','rg2','rg3','lt1','lt2','lt3','th1','th2','th3')]
def loc(m): q=np.full(NH,-1); q[m]=np.arange(m.sum()); return q[np.array([f for f,k in zip(FH,MATC) if k==2 and all(m[i] for i in f)])]      # 甲片的面
nl=set(i for f,m in zip(FH,MATC) if m==2 for i in f)
np.savez(H+'/手脚库.npz',hP=PH[hand],hW=W[hand][:,[BI[b] for b in fb]],hB=np.array(fb),hname=np.array([n[2:] for n in NAME])[hand],hnail=np.array([i in nl for i in range(NH)])[hand],hF=loc(hand),hidx=np.nonzero(hand)[0],
 jB=np.array(fb+['handL']),jh=np.array([hd[b] for b in fb+['handL']]),jt=np.array([tl[b] for b in fb+['handL']]),axn=r['axn'],axv=r['axv'],along=r['hand'][1],thumb=r['hand'][2],back=r['hand'][3],
 fP=PH[foot],fname=np.array([n[2:] for n in NAME])[foot],fnail=np.array([i in nl for i in range(NH)])[foot],fF=loc(foot),fidx=np.nonzero(foot)[0],ankle=hd['footL'],ball=hd['toeL'],toe=tl['toeL'])
print('手',hand.sum(),'脚',foot.sum(),'指骨',len(fb))
