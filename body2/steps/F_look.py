import sys; sys.path.insert(0,'steps'); import sect,numpy as np; from compose import *
def draw(npzs,cols,w=300,h=230,s=1.0):
    R=[sect.slices(n) for n in npzs]; T_=[]
    for k in R[0][0]:
        im=Image.new('RGB',(w,h),(248,248,246)); d=ImageDraw.Draw(im); C=None
        for (r,_,_),c in zip(R,cols):
            q=r[k]; p=q.reshape(-1,2); m=(p.max(0)+p.min(0))/2 if C is None else C; C=m; z=min((w-24)/max(200 if k[0]=='z' else 110,1),(h-46)/(150 if k[0]=='z' else 110))
            for a,b in q: d.line((w/2+(a[0]-m[0])*z,h/2+12-(a[1]-m[1])*z,w/2+(b[0]-m[0])*z,h/2+12-(b[1]-m[1])*z),fill=c,width=3)
        T_.append(lab(im,k))
    return T_
if __name__=='__main__':
    L=[(Image.open(T+'F_%s_%s.png'%(t,n)).convert('RGB'),t+' '+n) for t in('前','后') for n in('正','侧','背','半侧','背半侧','俯')]; w,h=426,550; o=Image.new('RGB',(6*w,2*h+2*230),(30,30,30))
    for i,(im,t) in enumerate(L): o.paste(lab(im.resize((w,h),1),t),(i%6*w,i//6*h))
    for i,im in enumerate(draw(['tmp_a/36.npz','tmp_a/36F.npz'],[(200,170,160),(30,60,160)],365,230)): o.paste(im,(i%7*365,2*h+i//7*230))
    o.save('tmp_a/F_look.png')
