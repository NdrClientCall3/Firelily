# 第十轮 out/软化_对比.png：上排原图（没有的角度用 H_四视图补），下面改前改后和放大
import sys; sys.path.insert(0,'tools')
from sheet import *
from PIL import ImageOps
R='../../assets/ref/'
def bg(p): i=Image.open(p).convert('RGBA'); b=Image.new('RGB',i.size,(244,243,241)); b.paste(i,(0,0),i.split()[3].point(lambda v:255 if v>128 else 0)); return b
c=lambda i,b,m=0:(lambda k:ImageOps.mirror(k) if m else k)(i.crop(b).resize((480,480),Image.LANCZOS))
h=Image.open('../refs/头发/H_四视图.jpg').convert('RGB'); r1,r2,r3,r4=bg(R+'01_peek.png'),bg(R+'02_box_letter.png'),bg('tmp/r03.png'),bg(R+'04_git_box.png')
ref_=[(c(r1,(32,46,224,238)),'原图 01'),(c(r2,(242,30,498,286)),'原图 02'),(c(r4,(28,4,146,122)),'原图 04'),(c(h,(425,205,795,575),1),'补角度参考 H（镜像）'),(c(h,(425,205,795,575)),'补角度参考 H'),(c(h,(810,205,1180,575),1),'补角度参考 H（镜像）'),(c(h,(810,205,1180,575)),'补角度参考 H'),(c(r3,(430,278,566,414)),'原图 03')]
o=[row([lab(i,t,24) for i,t in ref_],0)]
for a,t in (('s9','改前（第九轮）'),('s10','改后（第十轮）'),('q9','改前 放大'),('q10','改后 放大')): o.append(lab(Image.open('tmp/%s.png'%a).convert('RGB'),t,26))
col(o,8).save('out/软化_对比.png')
