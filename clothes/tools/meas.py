# 在原图 03 放大图上量衣服宽度：每行找白衣服的左右外缘
import numpy as np
from PIL import Image
I=Image.open(r'D:/文件/claude_temp/claude/s/993702849128/scratchpad/cmp/o3c.png').convert('RGB'); print(I.size); a=np.asarray(I).astype(int); K=1.406
lum=a.sum(2)/3; sat=a.max(2)-a.min(2); w=(lum>170)&(sat<32)     # 白布和灰蓝影
for y in list(range(240,560,14))+list(range(560,760,14)):
    r=w[y]; e=np.where(np.diff(np.r_[0,r.astype(int),0]))[0]; seg=[(p,q) for p,q in zip(e[::2],e[1::2]) if q-p>5]
    print(y,'z %.3f'%((1168-y)*K/1000),[(p,q,round((q-p)*K)) for p,q in seg])
