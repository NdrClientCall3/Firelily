# 整身上色 / 灰模：-- 输出前缀 结果前缀 sailor|tee [toon] [save=] [near]
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import skirt as sk, bow, toon, shade, lib
a=args(); out,pre,ST=a[:3]; TN='toon' in a; L=lambda f:np.load(R+f'tmp/{pre}_{f}.npz',allow_pickle=True); clear()
def orient(o,c=(0,-.01)):
    if sum(p.normal.x*(p.center.x-c[0])+p.normal.y*(p.center.y-c[1])+(p.normal.z*.3) for p in o.data.polygons)<0: o.data.flip_normals()
def paint(o,kind,w=.0010,stripe=False,pn=False,sb=False,calc=False):
    if not TN: return
    o.data.materials.append(toon.mat(kind,stripe,pn=pn,sb=sb,calc=calc)); sm=[m for m in o.modifiers if m.type=='SOLIDIFY']
    if sm and not kind.startswith('bow'): o.data.materials.append(toon.inner(kind)); sm[0].material_offset=1
    if w: toon.outline(o,w)
def put(n,P,F,kind,th=.0012,sub=1,col=(.62,.62,.63,1),w=.0010,ori=True,off=-1,attr=(),**k):
    o=mesh(n,P,F,col=col); orient(o) if ori else None
    for nm,ty,d in attr: o.data.attributes.new(nm,'FLOAT_VECTOR' if ty else 'FLOAT','POINT').data.foreach_set('vector' if ty else 'value',np.asarray(d,'f').ravel())
    if sub: m=o.modifiers.new('细分','SUBSURF'); m.levels=m.render_levels=sub; m.boundary_smooth='PRESERVE_CORNERS'
    if th: m=o.modifiers.new('厚度','SOLIDIFY'); m.thickness=th; m.offset=off
    paint(o,kind,w,**k); return o
def cloth_body(n,M,kind='white'):
    """上衣类：代理法线大面 + 画死的影子"""
    t=mesh('t',M['P'],M['F']); orient(t); F=np.array([p.vertices[:] for p in t.data.polygons]); bpy.data.objects.remove(t); PN=shade.shirt_pn(M['P'],F,M['reg'],M['al'],M['A0'],M['AD']); PN0=PN; PN=shade.soften(PN,M['P'],F,.30) if n=='白短袖' else PN; o=put(n,M['P'],F,kind,attr=[('pn',1,PN)],pn=True,calc=True,ori=False); return o,F,PN
if TN:                                               # 脖子一段和脸一样平涂，免得接缝处影子断成锯齿
    d_=np.load(BD+'body.npz'); v_,f_,p_=d_['v'],d_['f'],d_['part']; f_=f_[~(p_[f_]==8).any(1)]; import fit; c_=v_[f_].mean(1); nk=(c_[:,2]>1.222+fit.DZ*.75)&(np.abs(c_[:,0])<.075); b=mesh('素体',v_,f_[~nk]); paint(b,'skin',.0010); q_=mesh('素体_脖子',v_,f_[nk]); q_.data.materials.append(toon.flat('亮_skin')); toon.outline(q_,.0010)
else: b=body((8,))
for f_,k_ in((('ctx_h1','hair'),('ctx_h2','skin'),('ctx_h3','white')) if TN else (('ctx_hair','hair'),)): h=np.load(R+f'tmp/{f_}.npz'); q_=mesh(f_,h['P'],h['F'],col=(.5,.48,.47,1)); (q_.data.materials.append(toon.flat('亮_'+k_)),toon.outline(q_,.0010)) if TN else None
if TN:                                               # 五官只为看整体，从头发文件里现成的那份拿
    fp=R+'tmp/ctx_face.npz'
    if os.path.exists(fp):
        d=np.load(fp,allow_pickle=True)
        for n in d['names']: q=mesh('脸_'+n,d[n+'_P'],d[n+'_F']); q.data.materials.append(toon.flat(str(d[n+'_c'])))
dec={}; shd=lambda k='white':toon.inner(k)
if ST=='sailor':
    M=L('shirt_m'); so,SF,PN=cloth_body('上衣',M); TS=tree(so); c=L('collar')
    co=put('水手领',c['P'],c['F'],'white',0,2,w=0,stripe=(8.0,14.2)); t0=np.zeros(c['I'].size); t0[c['I'][:,-1]]=1; co.data.attributes.new('t','FLOAT','POINT').data.foreach_set('value',t0.astype('f')); me=bpy.data.meshes.new_from_object(co.evaluated_get(bpy.context.evaluated_depsgraph_get())); co.modifiers.clear(); co.data=me
    tv=np.empty(len(me.vertices)); me.attributes['t'].data.foreach_get('value',tv); X=P_of(co,False); be=np.array([e.vertices[:] for e in me.edges if tv[e.vertices[0]]>.999 and tv[e.vertices[1]]>.999]); a_,b_=X[be[:,0]],X[be[:,1]]; ab=b_-a_; ed=np.empty(len(X))
    for i in range(len(X)): q=X[i]-a_; w=np.clip((q*ab).sum(1)/((ab*ab).sum(1)+1e-12),0,1); ed[i]=np.linalg.norm(q-ab*w[:,None],axis=1).min()*1000
    me.attributes.new('edge','FLOAT','POINT').data.foreach_set('value',ed.astype('f')); m_=co.modifiers.new('厚度','SOLIDIFY'); m_.thickness=.0014; m_.offset=-1
    if TN: co.data.materials.append(shd()); m_.material_offset=1; toon.outline(co,.0010)
    d=L('collar_dk'); put('胸挡',d['P'],d['F'],'white',.0008)
    k=L('skirt_m'); ko=put('裙片',k['P'],k['F'],'white',.0008,1,attr=[('sb',0,sk.valley())],sb=True); P,F=sk.band(); wb=put('腰头',P,F,'white',0,0)
    if TN: wb.data.materials[0]=shd()
    q=L('safety_m'); so2=put('安全裤',q['P'],q['F'],'shoe',.0008,1); cl=bpy.data.collections.new('裙子套装（裙片+腰头+安全裤，不可拆）'); bpy.context.scene.collection.children.link(cl); [(cl.objects.link(x),bpy.context.scene.collection.objects.unlink(x)) for x in(ko,wb,so2)]
    sf=frontsurf(TS); BW=bow.build(lambda x,z:(lambda y:y if y is not None else -.09)(sf(x,z)))
    for n,(P,F) in BW.items(): kd='bowin' if ('翼里' in n or '领下' in n) else 'bow'; thin='带' in n; put('蝴蝶结_'+n,P,F,kd,.0010 if thin else 0,1,(.42,.46,.56,1) if kd=='bow' else (.34,.38,.48,1),0 if '翼里' in n else .0009,False,0)
    if TN:
        E_=shade.edges(SF); X0=M['P']; dp=((shade.smooth(X0,E_,34)-shade.smooth(X0,E_,3))*PN).sum(1)*1000; gw={'翼'+k_:BW['翼'+k_][0][:187].reshape(11,17,3) for k_ in 'LR'}; gt={'飘带'+k_:BW['飘带'+k_][0].reshape(17,13,3) for k_ in 'LR'}
        dec=shade.decals(X0,SF,M['reg'],TS,None,c['P'][c['I'][:,-1]],{**gw,**gt},dp)
else:
    M=L('tee_m'); so,SF,PN=cloth_body('白短袖',M); r=L('tee_rib'); rp=r['P']-np.array((0,float(r['P'][:,1].mean()),0)); rp[:,2]=.025; put('短袖领口',r['P'],r['F'],'white',0,1,attr=[('pn',1,shade.unit(rp))],pn=True,calc=True); q=q0=L('shorts_m'); t=mesh('t',q['P'],q['F']); orient(t); QF=np.array([p.vertices[:] for p in t.data.polygons]); bpy.data.objects.remove(t); s2=put('白短裤',q['P'],QF,'white',attr=[('pn',1,shade.soften(shade.shorts_pn(q['P'],QF,float(q['zc']),float(q['yc']),q['leg']),q['P'],QF,.45*np.clip(np.maximum(np.abs(q['P'][:,0])/.045,(q['P'][:,2]-float(q['zc'])-.02)/.04),0,1)))],pn=True,calc=True,ori=False); r=L('shorts_band'); wb=put('短裤腰头',r['P'],r['F'],'white',0,0)
    if TN:
        C1,C2=shade.Cast(tree(so)),shade.Cast(tree(s2)); import pattern as pt, shorts as st
        def under(P,F,pn,lines,C,tag,base):                 # 松褶下面压一笔影：线跟着布上真正凹下去的地方走
            E_=shade.edges(F); dp=((shade.smooth(P,E_,30)-shade.smooth(P,E_,2))*pn).sum(1)*1000
            for fr_,ls in((True,lines[0]),(False,lines[1])):
                m=(pn[:,1]<0) if fr_ else (pn[:,1]>0)
                for i,(g,w,h) in enumerate(ls):
                    vt=tag=='裤褶' and i%2==1                     # 裤腿上竖的那道：背面不画，正面收在裤口以内
                    if vt and not fr_: continue
                    g=np.array(g,float); xm=.84*np.abs(P[np.abs(P[:,2]-g[0,1])<.012][:,0]).max() if tag=='裤褶' else .84*pt.auto()['RA'][0]; g[:,0]=np.clip(g[:,0],-xm,xm); g[:,1]-=0 if vt else w*1.6; g[:,1]=np.maximum(g[:,1],P[:,2].min()+.030) if vt else g[:,1];      # 不画到轮廓边上，免得盖住描边
                    g=np.array(st.resample(g,8));  c=shade.valley((P[m,0],P[m,2],dp[m]),g,.013); c=c if c[0,0]<c[-1,0] else c[::-1]; dec[f'{tag}{"前" if fr_ else "后"}{i}']=shade.stroke(c,.0024 if vt else min(base*h/.0055,.0042),C,fr_)
        under(M['P'],SF,PN,pt.tee_folds(pt.auto()),C1,'衣褶',.0030); QP=q0['P']; under(QP,QF,shade.shorts_pn(QP,QF,float(q0['zc']),float(q0['yc']),q0['leg']),st.fold_lines(st.auto()),C2,'裤褶',.0028); hz=float(M['P'][:,2].min()); hw=float(np.abs(M['P'][M['P'][:,2]<hz+.02][:,0]).max()); z_=q0['P'][:,2]; hw=min(hw,float(np.abs(q0['P'][np.abs(z_-hz)<.012][:,0]).max()))-.0015
        dec['衣摆影']=shade.quad(C2.grid(np.stack(np.meshgrid(np.linspace(-hw,hw,30),np.linspace(hz-.008,hz+.005,3)),-1).transpose(1,0,2),True),True)
for n,(P,F) in dec.items(): q=mesh('影_'+n,P,F); q.data.materials.append(shd())
Z=np.load(feet_file(pre),allow_pickle=True)
for sx in(1,-1):
    for n,mt,sb in zip(Z['names'],Z['mats'],Z['subs']):
        V=Z[n+'_P']*(sx,1,1); F=Z[n+'_F']; o=mesh(n+('L' if sx>0 else 'R'),V,F if sx>0 else F[:,::-1],col={'buckle':(.40,.38,.33,1),'mline':(.33,.32,.32,1)}.get(str(mt),(.62,.62,.63,1)))
        if n+'_C' in Z.files: cc_=Z[n+'_C']; cc_=cc_ if sx>0 else cc_[:,::-1]; ca=o.data.color_attributes.new('Col','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.concatenate([cc_,np.ones(cc_.shape[:2]+(1,))],-1).astype('f').ravel())
        if sb: w=o.modifiers.new('细分','SUBSURF'); w.levels=w.render_levels=2
        if TN and n=='袜':                      # 袜子按圆筒分明暗
            N_=np.array([x_.normal[:] for x_ in o.data.vertices]); a_=V[V[:,2]>.11][:,:2]; q_=V-np.r_[(a_.min(0)+a_.max(0))/2,0]; q_[:,2]=0; q_/=np.linalg.norm(q_,axis=1)[:,None]+1e-9; q_=.8*q_+.2*N_; q_/=np.linalg.norm(q_,axis=1)[:,None]; o.data.attributes.new('pn','FLOAT_VECTOR','POINT').data.foreach_set('vector',q_.astype('f').ravel())
        if TN: o.data.materials.append(toon.line_mat(False) if mt=='mline' else toon.mat('shoe' if mt!='buckle' else 'metal',th=.38,pn=(n=='袜'),calc=(n=='袜'),vc=(n=='鞋'))); (toon.outline(o,.0009) if mt!='mline' else None)
for s in a:
    if s.startswith('save='): bpy.ops.wm.save_as_mainfile(filepath=s[5:],copy=True)
(toon.setup if TN else setup)()
if TN: lib.TOONLIGHT=True; LD.clear(); LD['key']=(-.45,.85,1)
for i,az in enumerate((0,35,90,192)): cam(az,0,(0,-.01,.80),1.66,620,1400,out=out+f'_{i}.png')
if 'body' in a:                                     # 裁到脖子：只看衣服
    for i,az in enumerate((0,35,90,192)): cam(az,0,(0,-.01,.640),1.33,700,1330,out=out+f'_b{i}.png')
for s in a:                                         # 单张大图：big=路径前缀
    if s.startswith('big='):
        for nm,az in(('正',0),('侧',90),('后半侧',145)): cam(az,0,(0,-.01,.640),1.33,1400,2660,out=s[4:]+nm+'.png')
if 'feet' in a:
    for i,(az,el,cx,h) in enumerate(((0,8,0,.27),(45,20,.07,.24),(90,3,.07,.24),(-90,3,.07,.24),(192,10,0,.27),(145,20,.07,.24),(205,14,0,.27))): cam(az,el,(cx,-.045,.055),h,760,640,out=out+f'_f{i}.png')
if 'near' in a:
    for i,(az,el) in enumerate(((0,0),(35,0),(90,0),(192,0),(192,25))): cam(az,el,(0,-.01,.97),.80,640,760,out=out+f'_n{i}.png')
