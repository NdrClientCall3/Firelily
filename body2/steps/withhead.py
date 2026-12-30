# 把头副本和头发放进当前场景，名字以 keep 开头（截图时保留）。head_only=True 时不要头发
from body import *
SKIP=('描边','遮片','底片')
def load(hair=True):
    out=[]
    def add(f,ok):
        with bpy.data.libraries.load(MD+f) as (s,t): t.objects=[n for n in s.objects if ok(n)]
        for o in t.objects:
            if o.type=='MESH' and not o.hide_render: o.name='keep_'+o.name; bpy.context.scene.collection.objects.link(o); out.append(o)
    add('body2/火莉莉_头_收脖.blend',lambda n:not any(k in n for k in SKIP) and '备份' not in n)
    if hair: add('hair/火莉莉_头发.blend',lambda n:any(n.startswith(k) for k in('鬓','衬底','碎','短发','头带','后','刘海','头顶')))
    return out
