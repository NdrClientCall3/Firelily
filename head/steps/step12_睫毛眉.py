# 步 12（4320–5400 秒）：取上眼眶的边做成带厚度的条，内细外粗、外角一个尖；双眼皮线、眉、嘴线、鼻影同法。表在 feat.py 顶部
from lib import *
import feat, importlib.util as iu
s=iu.spec_from_file_location('s11','steps/step11_眼珠.py'); m=iu.module_from_spec(s); s.loader.exec_module(m)
h,O=feat.build(); feat.dump('tmp/f.pkl',h,O); m.show('step12','睫毛眉','tmp/f.pkl',[4410,4560,4860,5270],['q0','q1','q2','q3'])
