# 步 11（4080–4320 秒）：眼白浅碗 + 虹膜微凹圆片，按眼窝朝向放进眼洞。造型表在 feat.py 顶部的 EYE、SPARK，贴图由 iris_tex.py 画
from lib import *
import feat, runpy
def show(tag,title,pkl,secs,views):
    out='steps/%s_%s.blend'%(tag,title)
    for a in (['-b','--factory-startup','--python','assemble.py','--',pkl,out],['-b',out,'--python','tools/color.py','--','tmp/'+tag,','.join(views),'1']):
        r=subprocess.run([BL]+a,capture_output=True,text=True,encoding='utf8',errors='ignore'); 
        if 'Error' in r.stdout+r.stderr: print((r.stdout+r.stderr)[-1200:])
    import tut; T=[Image.fromarray((tut.frame(s)*255).astype('uint8')) for s in secs]; T=[t.resize((int(t.width*300/t.height),300)) for t in T]; w0=T[0].width; o=Image.new('RGB',(w0+400*len(views),1200),(60,60,60))
    for i,t in enumerate(T[:4]): o.paste(t,(0,300*i))
    for i,v in enumerate(views):
        c=cams.CAM[v]; b=c['box']; o.paste(Image.open('../refs/泥塑/A_上色.jpg').convert('RGB').crop((b[0],b[1],b[0]+400,b[1]+600)),(w0+400*i,0)); o.paste(Image.open('tmp/%s_%s.png'%(tag,v)).convert('RGB'),(w0+400*i,600))
    o.save('steps/%s_%s.png'%(tag,title)); print('saved',tag)
if __name__=='__main__':
    runpy.run_path('iris_tex.py'); h,O=feat.build(only_eye=True); feat.dump('tmp/s11.pkl',h,O); show('step11','眼珠','tmp/s11.pkl',[4110,4170,4200,4260],['q0','q1','q2','q3'])
