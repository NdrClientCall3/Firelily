import numpy as np
S='D:/文件/claude_temp/claude/s/993702849128/scratchpad/torso/'
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=np.load(S+'sec.npz'); f,ax=plt.subplots(1,8,figsize=(26,7)); zs=sorted(d.files,key=float); pr=[]
for z in zs:
    q=d[z]; c=q[np.abs(q[:,0])<.012]; 
    t=q[np.abs(q[:,0])<.125] if float(z)>1.0 else q
    if len(c): pr.append((float(z),c[:,1].min(),c[:,1].max(),t[:,0].max()))
pr=np.array(pr); a=ax[0]; a.plot(pr[:,1]*1e3,pr[:,0]*1e3); a.plot(pr[:,2]*1e3,pr[:,0]*1e3); a.set_aspect('equal'); a.set_title('mid profile (front left)')
a=ax[1]; a.plot(pr[:,3]*1e3,pr[:,0]*1e3); a.plot(-pr[:,3]*1e3,pr[:,0]*1e3); a.set_aspect('equal'); a.set_title('front width')
for a,z in zip(ax[2:],('1.16','1.08','1.00','0.94','0.86','0.76')):
    q=d[z]*1e3; a.scatter(q[:,0],q[:,1],s=8); a.set_xlim(-140,140); a.set_ylim(110,-110); a.set_aspect('equal'); a.set_title('z '+z)
plt.tight_layout(); plt.savefig(S+'sec.png',dpi=75)
for r in pr[::4]: print('z%.2f front %.0f back %.0f depth %.0f halfw %.0f'%(r[0],r[1]*1e3,r[2]*1e3,(r[2]-r[1])*1e3,r[3]*1e3))
