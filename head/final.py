# 总出图：python final.py [build] [gray] [color] [eye] [hair] [grid] [wire] [turn]
import sys,os,subprocess; H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H); sys.path.insert(0,'tools')
from PIL import Image, ImageDraw, ImageFont; import cams
from concurrent.futures import ThreadPoolExecutor
BL='D:/apps/blender/blender.exe'; BP='D:/apps/blender/4.5/python/bin/python.exe'; PY=sys.executable; B='火莉莉_头.blend'; env=dict(os.environ,PYTHONPATH=H+'/tools;'+H,PYTHONIOENCODING='utf8')
R='../refs/泥塑/'; ft=ImageFont.truetype('msyh.ttc',26); todo=sys.argv[1:] or 'build gray color eye hair grid wire ba blink turn'.split()
def run(*a):
    r=subprocess.run([str(x) for x in a],capture_output=True,text=True,encoding='utf8',errors='ignore',env=env); t=r.stdout+r.stderr
    if 'Error' in t or 'Traceback' in t: print(t[-1500:])
def color(pre,vs,k,src=B,bg='CECECE',par=4):
    vs=list(vs); ch=[vs[i::par] for i in range(par) if vs[i::par]]
    with ThreadPoolExecutor(par) as ex: list(ex.map(lambda c:run(BL,'-b',src,'--python','tools/color.py','--',pre,','.join(c),k,bg),ch))
def crop(img,v,k):
    c=cams.CAM[v]; x,y=c['box']; a=Image.open(R+img).convert('RGB'); b=Image.new('RGB',(400,600),a.getpixel((2,5))); b.paste(a.crop((max(x,0),y,x+400,y+600)),(max(-x,0),0)); return b.resize((int(400*k),int(600*k)),Image.LANCZOS)
def sheet(rows,out,labels=(),gap=8,bg=(255,255,255)):
    W=max(sum(i.width for i in r) for r in rows); H_=sum(r[0].height for r in rows)+gap*(len(rows)-1); o=Image.new('RGB',(W,H_),bg); y=0; d=ImageDraw.Draw(o)
    for j,r in enumerate(rows):
        x=0
        for i in r: o.paste(i,(x,y)); x+=i.width
        if j<len(labels): d.text((10,y+6),labels[j],font=ft,fill=(30,30,30))
        y+=r[0].height+gap
    o.save(out); print(out,o.size)
I=lambda p:Image.open(p).convert('RGB')
Q=['q0','q1','q2','q3']; PV=['p0','p1','p2','p3']; cut=lambda im,k:im.crop((0,0,im.width,int(585*k)))
if 'build' in todo:
    run(PY,'iris_tex.py'); run(PY,'feat.py','tmp/f.pkl'); run(BL,'-b','--factory-startup','--python','assemble.py','--','tmp/f.pkl',B,'steps/low15.npz')
if 'gray' in todo:
    k=1.6; run(BL,'-b','--factory-startup','--python','tools/rend.py','--',B,'tmp/fg',','.join(Q+PV),k,'noeye')
    run(BP,'-c',"import sys;sys.argv=['x'];from shade import *\nfor v in %r: save('tmp/fg_%%s.png'%%v,model('tmp/fg',v)[0])"%(Q+PV))
    sheet([[cut(crop('A_四视图.jpg',v,k),k) for v in Q],[cut(I('tmp/fg_%s.png'%v),k) for v in Q]],'out/对照_四视图.png',('参考','模型'))
    sheet([[cut(crop('A_俯仰.jpg',v,k),k) for v in PV],[cut(I('tmp/fg_%s.png'%v),k) for v in PV]],'out/对照_俯仰.png',('参考','模型'))
if 'color' in todo: color('tmp/fc',Q,1.6); sheet([[cut(crop('A_上色.jpg',v,1.6),1.6) for v in Q],[cut(I('tmp/fc_%s.png'%v),1.6) for v in Q]],'out/对照_上色.png',('参考','模型'))
def refrow(suf,H_):
    r=[]
    for v in ('r05','r02','r01'):
        c=cams.CAM[v+suf]; x,y=c['box']; w,h=c['wh']; a=Image.open('../../assets/ref/'+c['img']).convert('RGBA'); b=Image.new('RGBA',a.size,(255,255,255,255)); b.alpha_composite(a); r.append(b.convert('RGB').crop((x,y,x+w,y+h)).resize((int(w*H_/h),H_),Image.BICUBIC))
    return r
if 'eye' in todo: color('tmp/fe',['r05','r02','r01'],1,par=1); a=refrow('',480); sheet([a,[I('tmp/fe_%s.png'%v).resize(i.size,Image.LANCZOS) for v,i in zip(('r05','r02','r01'),a)]],'out/眼睛特写.png',('原图 05 / 02 / 01','模型'))
if 'hair' in todo:
    run(PY,'tools/skin_npz.py'); run(BL,'-b',B,'--python','hair.py','--','tmp/skin.npz','tmp/hair.blend'); color('tmp/fh',['r05h','r02h','r01h'],1,'tmp/hair.blend','FFFFFF',1); a=refrow('h',760); sheet([a,[I('tmp/fh_%sh.png'%v).resize(i.size,Image.LANCZOS) for v,i in zip(('r05','r02','r01'),a)]],'out/带发检查.png')
if 'grid' in todo:
    Y=[0,15,30,45,60,75,90]; P=[0,25,-10]; color('tmp/fa',['y%d_%d'%(y,p) for p in P for y in Y],1.3); sheet([[I('tmp/fa_y%d_%d.png'%(y,p)).crop((8,66,512,676)).resize((400,484),Image.LANCZOS) for y in Y] for p in P],'out/各角度.png',('平视 0–90°','俯 25°','仰 10°'),gap=0)
if 'wire' in todo:
    k=1.6
    with ThreadPoolExecutor(2) as ex: list(ex.map(lambda a:run(BL,'-b','--factory-startup','--python','tools/rend.py','--',a[0],a[1],','.join(Q),k,'wire'),[('steps/low15.npz','tmp/wl'),('steps/step15.npz','tmp/wh')]))
    sheet([[cut(crop('A_布线.jpg',v,k),k) for v in Q],[cut(I('tmp/wl_%s_w.png'%v),k) for v in Q],[cut(I('tmp/wh_%s_w.png'%v),k) for v in Q]],'out/布线.png',('参考走线','低面','最终网格'))
if 'ba' in todo:
    vs=['q0','y35_0','y0_25']; k=1.5; color('tmp/f1',vs,k,'steps/定稿前.blend',par=1); color('tmp/f2',vs,k,par=1); hh=int(420*k); BX=dict(q0=(0,15),y35_0=(0,55),y0_25=(0,62)); sz=(400,420)
    c=lambda p,v:I('%s_%s.png'%(p,v)).crop((int(BX[v][0]*k),int(BX[v][1]*k),int((BX[v][0]+400)*k),int((BX[v][1]+455)*k))).resize((int(400*hh/455),hh),Image.LANCZOS)
    a=refrow('h',hh); sheet([[c('tmp/f1',v) for v in vs]+[a[2]],[c('tmp/f2',v) for v in vs]+[a[1],a[0]]],'out/小修前后.png',('改前','改后'))
if 'blink' in todo:
    N=['e_open','0','e_quarter','e_closed','e_smile']; M=['c25','c50','c75']; color('tmp/fb',[p+n for p in('f_','h_') for n in N+M],1); L=dict(zip(N+M,['睁大 e_open','默认','四分之一 e_quarter','闭合 e_closed','笑眼 e_smile','默认→闭合 25%','50%','75%'])); rows=[]
    def cell(p,n,t=1):
        i=I('tmp/fb_%s%s.png'%(p,n)); i=i.crop((0,40,680,360)) if p=='f_' else i.crop((80,60,660,360)).resize((619,320),Image.LANCZOS); i=i.resize((int(i.width*.8),256),Image.LANCZOS); j=Image.new('RGB',(556,256),(206,206,206)); j.paste(i,((556-i.width)//2,0)); 
        if t: ImageDraw.Draw(j).text((10,2),L[n],font=ft,fill=(30,30,30))
        return j
    blank=Image.new('RGB',(556,256),(255,255,255)); sheet([[cell('f_',n) for n in N],[cell('h_',n,0) for n in N],[cell('f_',n) for n in M],[cell('h_',n,0) for n in M]],'out/眨眼.png')
if 'turn' in todo:
    vs=['y%d_%d'%(((-i*3+180)%360-180),p) for p in(0,25) for i in range(120)]; color('tmp/ft',vs,1.2,par=5); os.makedirs('tmp/tf',exist_ok=True)
    for j,v in enumerate(vs): f=I('tmp/ft_%s.png'%v); g=Image.new('RGB',(720,720),(206,206,206)); g.paste(f,(120,0)); g.save('tmp/tf/%03d.png'%j)
    subprocess.run(['D:/apps/ffmpeg-7.1.1-essentials/bin/ffmpeg','-y','-loglevel','error','-framerate','24','-i','tmp/tf/%03d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','out/转圈.mp4']); print('out/转圈.mp4')
