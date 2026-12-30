# step.py 步号：出对照图（教程画面 / 参考 / 模型同视角）
import sys,glob; sys.path.insert(0,'tools'); from sheet import *
I={2: ('发帽', [(480, 540), (480, 720), (480, 1080)], 'h0,h1,h2,h3', 'gray', 2), 3: ('分区', [(1200, 1320), (1200, 1380), (1200, 1500)], 's0,s1,s2,s3,t0', 'split', 3), 4: ('刘海', [(1200, 1680), (1920, 2340), (1920, 2520)], 's0,s1,s2', 'split', 4), 5: ('侧面和鬓发', [(3360, 3780), (3360, 4020), (4080, 4200)], 's0,s1,s2,t3', 'split', 5), 6: ('后脑和外层', [(4080, 4740), ('hair_steps', 4), ('hair_steps', 5)], 's2,s3,t2,t0', 'split', 6), 7: ('碎发', [('hair_steps', 8), ('hair_steps', 9)], 'h0,h1,h2,h3', 'gray', 7), 8: ('头带', [(4080, 4380)], 'h0,h1,h2,h3', 'gray', 8)}
n=int(sys.argv[1]); name,tu,vs,mode,_=I[n]; H=520
def cell(a,b):
    if a=='hair_steps': im=Image.open('../study/hair_steps.jpg'); r,c=divmod(b,4); w=im.width/4; h=im.height/3
    else: im=Image.open(glob.glob('../study/头发/%04d-*.jpg'%a)[-1]); r,c=divmod((b-a)//60,3); w=im.width/3; h=im.height/4
    i=im.crop((int(c*w),int(r*h),int((c+1)*w),int((r+1)*h))).convert('RGB'); return i.resize((int(i.width*H/i.height),H),Image.LANCZOS)
f=lambda i:i.resize((int(i.width*H/i.height),H),Image.LANCZOS)
v=vs.split(','); col([lab(row([cell(*t) for t in tu],4),'教程'),lab(row([f(ref(x,3)) for x in v]),'参考'),lab(row([f(Image.open('tmp/%s_%s.png'%(mode,x)).convert('RGB')) for x in v]),'模型')],6).save('steps/step%02d_%s.png'%(n,name))
