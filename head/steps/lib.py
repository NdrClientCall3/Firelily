# 各步公用：存 npz -> Blender 存 .blend 并出图 -> 拼对照（教程画面 | 参考头 | 我的模型）
import sys,os,subprocess; H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); os.chdir(H); sys.path[:0]=[os.path.join(H,'tools'),H]
import numpy as np, cage, cams, fit, solve, cc
from PIL import Image, ImageDraw, ImageFont
BL='D:/apps/blender/blender.exe'
def load(p):
    d=np.load(p); n=[str(x) for x in d['names']]; P=d['P']; F=[[int(v) for v in f if v>=0] for f in d['F']]; return n,P,F,[i for i in range(len(n)) if abs(P[i,0])<1e-9]
def finish(tag,title,names,P,F,secs,views,sub=2,wire=True):
    """tag 如 step03；secs 教程秒；views 视角（和参考头同名）"""
    solve.save('steps/%s.npz'%tag,names,P,F,sub)
    r=subprocess.run([BL,'-b','--factory-startup','--python','tools/step_bl.py','--','steps/%s.npz'%tag,'steps/%s_%s.blend'%(tag,title),'tmp/%s'%tag,','.join(views)],capture_output=True,text=True,encoding='utf8',errors='ignore')
    if 'Error' in r.stdout+r.stderr: print((r.stdout+r.stderr)[-1500:])
    ft=ImageFont.truetype('msyh.ttc',18); h=600; rows=[]
    import tut; T=[]
    for s in secs:
        a=tut.frame(s); i=Image.fromarray((a*255).astype('uint8')); T.append(i.resize((int(i.width*300/i.height),300)))
    w0=max(t.width for t in T); W=w0+400*len(views); o=Image.new('RGB',(W,1200),(60,60,60)); y=0
    for t in T[:4]: o.paste(t,(0,y)); y+=300
    for i,v in enumerate(views):
        c=cams.CAM[v]; im=Image.open('refs/'+c['img'] if 0 else os.path.join(H,'..','refs','泥塑',c['img'])).convert('RGB'); b=Image.new('RGB',(400,600),(168,168,168)); b.paste(im.crop((c['box'][0],c['box'][1],c['box'][0]+400,c['box'][1]+600)),(0,0)); o.paste(b,(w0+i*400,0))
        o.paste(Image.open('tmp/%s_%s.png'%(tag,v)).convert('RGB').resize((400,600)),(w0+i*400,600))
    d=ImageDraw.Draw(o); d.text((w0+6,4),'参考',font=ft,fill=(0,0,0)); d.text((w0+6,604),'我的：%s %s  半边 %d 面'%(tag,title,len(F)),font=ft,fill=(0,0,0)); o.save('steps/%s_%s.png'%(tag,title)); print('saved',tag,len(F))
def densify(n,P,F,c):
    """整头细分一次后取回半边；原点保留名字，新边点叫 a|b，面点叫 fN"""
    idx,sg,G,mp=cc.mirror(len(n),F,c); X=P[idx].copy(); X[:,0]*=np.where(sg==0,0,sg)
    E=list(cc.edges_of(G)); X2,G2=cc.subdiv(G,X); N=len(X); nm=[n[i] for i in idx]
    names=nm+['|'.join(sorted((nm[a],nm[b]))) for a,b in E]+['F:'+'/'.join(sorted(nm[i] for i in f)) for f in G]
    H=G2[:sum(len(f) for f in F)]; u=sorted({i for f in H for i in f}); m={i:k for k,i in enumerate(u)}
    Q=X2[u]; Q[np.abs(Q[:,0])<1e-6,0]=0
    return [names[i] for i in u],Q,[[m[i] for i in f] for f in H],[i for i in range(len(u)) if Q[i,0]==0]
WVD={'q0':.45,'q3':.45,'q1':.4,'q2':.35,'p0':.12,'p1':.15,'p2':.15,'p3':.12}
