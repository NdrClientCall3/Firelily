s=open('pattern.py',encoding='utf8').read()
s=s.replace("W_HEM=.150, W_ARM=.146","W_HEM=.200, W_ARM=.184").replace("TIP=.126","TIP=.132").replace("SLA=52, SLW=.112","SLA=60, SLW=.155")
s=s.replace("if __name__","""def wrap(p,V,ID):
    \"\"\"把平的裁片摆到身体周围（接近收拢的位置），静止长度仍用平片\"\"\"
    W=V.copy(); z0=p['HEM']; zA=z0+p['SIDE']; tt=np.linspace(0,np.pi/2,400); ea=.152; YC=-.042
    ax=lambda x,xp,yp:np.interp(x,xp,yp)
    for k,eb,hn,ht in(('F',.132,p['F_NECK'],p['F_TIP']),('B',.118,p['B_NECK'],p['B_TIP'])):
        I=ID[k].ravel(); x,z=np.abs(V[I,0]),V[I,2]; sg=np.sign(V[I,0]); sy=-1 if k=='F' else 1
        cx,cy=ea*np.sin(tt),eb*np.cos(tt); L=np.r_[0,np.cumsum(np.hypot(np.diff(cx),np.diff(cy)))]
        w=np.interp(z,[z0,zA],[p['W_HEM'],p['W_ARM']]); u=np.clip(x/w,0,1)*L[-1]; ex,ey=np.interp(u,L,cx),np.interp(u,L,cy)
        top=z0+hn+(ht-hn)*(x-p['NECK'])/(p['TIP']-p['NECK']); top=np.where(x<p['NECK'],z0+hn,top); t=np.clip((z-zA)/(top-zA),0,1)
        sh=np.interp(x,[0,.055,p['TIP'],.2],[1.318,1.308,1.276,1.25]); a=t*np.pi/2
        W[I,0]=sg*(ex*(1-t)+np.minimum(x,p['TIP']+.004)*t); W[I,1]=np.cos(a)**.8*(YC+sy*ey)+(1-np.cos(a)**.8)*.002+sy*.0015; W[I,2]=np.where(z<zA,z,zA+(sh-zA)*np.sin(a)**1.15)
    d=np.array((.379,-.925)); n=np.array((.925,.379)); j=np.array((.12,1.202))
    for s,sx in(('L',1),('R',-1)):
        for k,sy in(('SF',-1),('SB',1)):
            I=ID[k+s]; m,c=I.shape; th=np.linspace(np.pi,0,m)[:,None]; e=np.linspace(0,1,c)[None]; h=(1+np.cos(th))/2
            l=(.105*(1-h)-.050*h)*(1-e)+(.145*(1-h)+.135*h)*e; r=.045+.022*h
            q=j+d*l[...,None]+n*(r*np.cos(th))[...,None]; W[I,0]=sx*q[...,0]; W[I,2]=q[...,1]; W[I,1]=-.012+sy*(.066*np.sin(th)+.0015)*np.ones_like(e)
    return W
if __name__""")
open('pattern.py','w',encoding='utf8').write(s)
s=open('sim_shirt.py',encoding='utf8').read()
s=s.replace("clear(); b=body((5,6,7,8));","clear(); b=body((4,5,6,7,8));")
s=s.replace("o=mesh('上衣布料',V,F,S)","W=pt.wrap(P,V,ID); o=mesh('上衣布料',W,F,S); o.shape_key_add(name='起始'); kk=o.shape_key_add(name='平片'); kk.data.foreach_set('co',V.ravel()); kk.value=0")
s=s.replace("s.use_sewing_springs=True;","s.rest_shape_key=kk; s.use_sewing_springs=True;").replace("V0=V,","V0=V,W=W,").replace("collision_quality=4","collision_quality=3").replace("t0=60,t1=180","t0=40,t1=140")
s=s.replace("d=np.linalg.norm(p[S","\n        d=np.linalg.norm(p[S").replace("p=P_of(o); ;","p=P_of(o)")
open('sim_shirt.py','w',encoding='utf8').write(s)
