# 一键：python run.py [rig 只到定关节 | fem 到软体解算 | post 只跑软体之后的 | all]。换网格先设 FL_SRC（身体 blend）、FL_HEAD（头）、FL_OUT（结果放哪）、FL_DST（成品 blend），见 说明.md
import os,sys,subprocess,time,json
H=os.path.dirname(os.path.abspath(__file__)); PY=sys.executable; BL='D:/apps/blender/blender.exe'; OD=os.environ.get('FL_OUT',H); T=OD+'/tmp/'; os.makedirs(T,exist_ok=True); stop=sys.argv[1] if len(sys.argv)>1 else 'all'; env=dict(os.environ,PYTHONUTF8='1',OMP_NUM_THREADS='3',OPENBLAS_NUM_THREADS='3')
def go(*c): 
    r=subprocess.run(c,cwd=H,env=env,capture_output=True); s=(r.stdout+r.stderr).decode('utf8','ignore'); print('\n'.join(l for l in s.splitlines() if l.strip() and not l.startswith(('Blender 4','Read blend','Info: Saved'))),flush=True)
    if r.returncode or 'Traceback' in s: sys.exit('停在 '+' '.join(c[-2:]))
bl=lambda f:go(BL,'-b','--factory-startup','--python-exit-code','1','--python',H+'/'+f)
LK=T+'占用.txt'; import atexit
if os.path.exists(LK) and time.time()-os.path.getmtime(LK)<900: sys.exit('另一份 run.py 正在跑（%s）；确定没有就删掉这个文件'%LK)
open(LK,'w').write(str(os.getpid())); atexit.register(lambda:os.path.exists(LK) and os.remove(LK))
t0=time.time()
if stop!='post':
    bl('read.py'); go(PY,'rig.py'); go(PY,'attrs.py'); go(PY,'posefit.py')
    if stop=='rig': sys.exit()
    JOB=[('hip',94),('hip',115),('hip',60),('hip',30),('hip',-20),('up',10),('up',165),('up',135),('up',90),('fwd',90),('fwd',50),('knee',135),('knee',120),('knee',90),('knee',45),('elbow',130),('elbow',90),('elbow',45)]+([] if os.environ.get('FL_NOHF') else [('ankle',40),('wrist',60),('wrist',-60)])
    for j,a in JOB:
        if os.path.exists(T+'f_%s_%d.npz'%(j,a)): os.remove(T+'f_%s_%d.npz'%(j,a))
    ps=[]; q=list(JOB); bad=[]
    while q or ps:                                       # 软体解算同时跑 6 个
        while q and len(ps)<7: j,a=q.pop(0); ps.append(((j,a),subprocess.Popen([PY,'fem.py',j,str(a)],cwd=H,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)))
        for x in list(ps):
            if x[1].poll() is not None: print(x[1].stdout.read().decode('utf8','ignore').strip()[-600:],flush=True); ps.remove(x); bad+=[x[0]] if x[1].returncode else []
        time.sleep(.3)

if stop=='post': bad=[]
if bad: sys.exit('软体没解出来 %s'%bad)
if stop=='fem': sys.exit()
go(PY,'corr.py'); go(PY,'poses.py'); go(PY,'check.py'); go(PY,'hits.py'); go(PY,'pack.py'); bl('final.py'); bl('接头.py'); go(PY,'sheets.py'); go(PY,'sit.py'); print('用时 %.0f 秒'%(time.time()-t0))
