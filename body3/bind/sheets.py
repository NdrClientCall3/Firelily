# 交付图：out/绑定_姿势总表.png（灰模、上色）、绑定_线框.png、坐姿_多角度.png、手势_对照原图.png
from show import *; from poses import *; from model import Model
import sys; O=OD+'/out/定稿/'; os.makedirs(O,exist_ok=True); M=Model(); HWt=headw(); hn=vnormals(HP,np.where(HF<0,HF[:,:1],HF)); J=[]
def mk(n,p,st,vs,cloth=True,extra=(),tag=''):
    X,pn,on=M.pose(p); hp,hN=lbs(HP,HWt,p,N_=hn); f=TT+'s_%s_%s%s.npz'%(n,st,tag); lw=cloth and st!='wire'; scene(f,X,PN=pn,ON=on,SB=M.A.get('SB'),BK=M.A.get('BK'),head=(hp,hN),hair=(lambda RT:(RT[0][BI['head']],RT[1][BI['head']]))(fk(p)),cloth=lw,wire=st=='wire',extra=extra); r=[]; L=[]
    for k,(yaw,pit,c,w,h,pp) in enumerate(vs): o=TT+'s_%s_%s%s_%d.png'%(n,st,tag,k); L.append(view(o,yaw,pit,c,w,h,pp)); r.append((o,n+{'gray':' 灰模','toon':' 上色','wire':' 线框'}[st] if k==0 else ''))
    J.append(dict(npz=f,style=st,views=L)); return r
def at(p,b,o=(0,0,0)): Rm,tm=fk(p); return Rm[BI[b]]@HD[b]+tm[BI[b]]+np.array(o)
OPEN=grip('挥手')
full=lambda p,pp=420:[(y,q,(0,-.05,.80),w_,1.66,pp) for y,q,w_ in((0,0,.86),(-40,6,.90),(90,0,.92),(180,0,.86))]
near=lambda b,w,o=(0,0,0),yy=((0,0),(90,0),(35,10)),px=520:lambda p:[(y,q,at(p,b,o),w,w,px/w) for y,q in yy]
un_=lambda v:v/np.linalg.norm(v); _an=lambda v:(float(np.degrees(np.arctan2(v[0],-v[1]))),float(np.degrees(np.arcsin(np.clip(v[2],-1,1)))))
HV=tuple(_an(v) for v in(BK,TH,un_(TH-BK*.9)))
GROUP={'姿势1_站走':[(n,P[n],full(P[n])) for n in('待机1 安静站着','待机2 重心在左腿','待机3 重心在右腿','迈步','过步','踮脚')],
 '姿势2_弯蹲背手抬腿':[(n,P[n],full(P[n])) for n in('弯腰','蹲','背手','单腿抬')],
 '姿势3_抬臂':[(n,P[n],full(P[n])) for n in('抬臂前90','抬臂侧90','抬臂上90','上举过头')],
 '近看1_肩':[(n,P[n],near('uarmL',.40,(-.02,0,.02),((0,0),(-40,10),(90,0),(180,0)))(P[n])) for n in('站','抬臂前90','抬臂侧90','上举过头')],
 '近看2_肘膝':[(n,P[n],near('farmL',.34,yy=((90,0),(-35,10),(150,10)))(P[n])) for n in('肘45','肘90','肘130')]+[(n,P[n],near('shinL',.36,yy=((90,0),(35,8),(150,5)))(P[n])) for n in('膝45','膝90','膝120')],
 '近看3_手势':[(n,grip(n),[(y,q,HD['md1L']+np.array([0,0,-.012]),.17,.17,460/.17) for y,q in HV]) for n in('握拳','捏合','捏信封','握钥匙','搭箱沿','扒箱沿','挥手','握手腕')],
 '近看4_腕踝颈':[(n,P[n],near('handL',.24,yy=((0,0),(90,0),(180,0)))(P[n])) for n in('腕下60','腕上60')]+[(n,P[n],near('footL',.30,(0,-.03,-.02),((90,0),(20,12),(150,8)))(P[n])) for n in('踮脚','迈步')]+[(n,P[n],near('neck',.46,(0,0,.09))(P[n])) for n in('转头60','低头')]}
def pack_rows(R,W=2900):
    rows=[];cur=[];w=0
    for r in R:
        n=sum(Image.open(f).width+4 for f,_ in r)
        if w+n>W and cur: rows.append(cur); cur=[]; w=0
        cur=cur+r; w+=n
    return rows+[cur]
def quad(P0_,u,v,n,t=.0012):
    """薄板：四角加厚度"""
    c=[P0_+a*u+b_*v for a,b_ in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]; V=np.array([q+n*t for q in c]+[q-n*t for q in c]); return V,np.array([[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]])
def torus(c,a,n,R_,r,k=20,m=8):
    a=un(a); b=np.cross(n,a); V=[]; F=[]
    for i in range(k):
        t=2*np.pi*i/k; d=a*np.cos(t)+b*np.sin(t)
        for j in range(m): s_=2*np.pi*j/m; V.append(c+d*(R_+r*np.cos(s_))+n*r*np.sin(s_)); F.append([i*m+j,((i+1)%k)*m+j,((i+1)%k)*m+(j+1)%m,i*m+(j+1)%m])
    return np.array(V),np.array(F)
def box(c,s_,yaw=0):
    """开口纸箱：四面加底"""
    Rz=rot(Z,yaw); x,y,z=s_; V=[];F=[]
    for q,u,v,n in(((0,-y/2,0),(x,0,0),(0,0,z),(0,-1,0)),((0,y/2,0),(x,0,0),(0,0,z),(0,1,0)),((-x/2,0,0),(0,y,0),(0,0,z),(-1,0,0)),((x/2,0,0),(0,y,0),(0,0,z),(1,0,0)),((0,0,-z/2),(x,0,0),(0,y,0),(0,0,-1))):
        P_,f=quad(np.array(q,float),np.array(u,float),np.array(v,float),np.array(n,float),.002); F+=[g+len(V)*1 for g in (f+len(V))*1]if 0 else [list(g+len(V)) for g in f]; V+=list(P_@Rz.T+np.array(c))
    return np.array(V),np.array(F)
PROP=MATS.index('prop'); CHAIR=MATS.index('chair')
def tips(p,sd='L'):
    """拇指腹、食指腹的位置"""
    import posefit_pts as pp; q=pp.pts(p,sd); return q['th3e'],q['ix3e'],q
def gest():
    """三张原图的手势，带道具。左右照原图：02 信封在她右手，03 钥匙在她右手"""
    HL=.0; SH=HD['uarmL']; mirv=lambda v:np.asarray(v,float)*[-1,1,1]
    env=reach(SH+[.105,-.155,-.075],(.55,.10,-1),(-.10,-.12,1),(.80,-.60,.12)); env.update(grip('捏信封')); g02=right(env); lp=reach([.098,-.205,1.040],(.45,.35,-1),(-.80,-.40,-.42),(-.28,-.55,.80)); lp.update(grip('搭箱沿')); g02.update(lp)
    a,b_,_=tips(g02,'R'); m=(a+b_)/2; n=un(b_-a); n=un(n*[1,1,.0]); v_=un(np.cross(n,[1,0,0.])); v_*=np.sign(v_[2]); v_=rot(n,18 if n[1]<0 else -18)@v_; u_=np.cross(v_,n); u_*=np.sign(-u_[0]) if 0 else 1; e02=quad(m+v_*.040-u_*np.sign(u_[0])*-.026*1,u_*.118,v_*.078,n)
    wl=fk(g02); tip=wl[0][BI['md1L']]@HD['md2L']+wl[1][BI['md1L']]; bx=box((0,tip[1]+.018+.11,tip[2]-.012-.10),(.34,.22,.20))
    op=reach(SH+[.150,-.010,-.010],(.75,.25,-1),(.30,.02,1),(.12,1,.0)); op.update(OPEN); g03=dict(op); ky={**arm(a=17,f=4,e=12,ft=-25),**grip('握钥匙')}; g03.update(right(ky)); a,b_,_=tips(g03,'R'); m=(a+b_)/2; kn_=un(np.cross(b_-a,[0,0,1.])); kn_=un(kn_); d_=np.array([0,0,-1.]); R1=torus(m+d_*.016,d_,kn_,.016,.0011); n2=un(np.cross(kn_,d_)); R2=torus(m+d_*.044,d_,n2,.013,.0022); sh_=quad(m+d_*.085,n2*0+kn_*.0045,d_*.058,n2,.002); bt=quad(m+d_*.105+kn_*.008,kn_*.013,d_*.012,n2,.002)
    T_={'hips':rot(X,9),'spine':rot(X,16),'chest':rot(X,12)}; g04=both(HANG()); 
    for sd,(w,al) in dict(L=((.115,-.405,.900),(-.10,-.72,-.70)),R=((-.060,-.430,.875),(.10,-.75,-.66))).items():
        q=reach(w if sd=='L' else w*np.array([-1,1,1]) if 0 else mirv(w),(1,.25,-.35),al if sd=='L' else mirv(al),(.45,-.45,.75),T_); q.update(grip('搭箱沿')); g04.update(q if sd=='L' else right(q))
    g04.update(T_,neck=rot(X,-14),head=rot(X,-2)@rot(Z,-6)); b4=box((.04,-.500,.800),(.36,.26,.24),8)
    c2=at(g02,'md1R'); c2l=at(g02,'md1L'); c3=at(g03,'md1L'); c3r=at(g03,'md1R',(0,0,-.05))
    return [mk('手势02',g02,'toon',[(0,2,(0,-.1,1.20),.62,.72,760),(0,2,c2+[0,0,.03],.22,.22,1240),(0,8,c2l,.22,.22,1240)],extra=[(*e02,PROP),(*bx,CHAIR)]),
            mk('手势03',g03,'toon',[(180,3,(0,0,1.00),.62,1.24,440),(180,3,c3,.22,.22,1240),(180,3,c3r,.22,.22,1240),(90,3,c3r,.22,.22,1240)],extra=[(*R1,CHAIR),(*R2,CHAIR),(*sh_,CHAIR),(*bt,CHAIR)]),
            mk('手势04',g04,'toon',[(-38,8,(0,-.20,1.05),.90,.95,570),(-40,18,at(g04,'md1L'),.26,.26,1040),(90,5,(0,-.20,1.05),.70,.95,570)],extra=[(*b4,CHAIR)])]
def gsheet(G):
    R_=MD+'/../assets/ref/'; a=Image.open(R_+'02_box_letter.png').convert('RGBA'); w,h=a.size; b=Image.new('RGB',a.size,(150,160,165)); b.paste(a,mask=a.split()[3]); c=Image.open(R_+'03_door_key.webp').convert('RGB'); W,Hh=c.size; e=Image.open(R_+'04_git_box.png').convert('RGBA'); q=Image.new('RGB',e.size,(150,160,165)); q.paste(e,mask=e.split()[3])
    cr=[b.crop((int(w*.12),0,int(w*.84),int(h*.80))),c.crop((int(W*.36),int(Hh*.27),int(W*.62),int(Hh*.84))),q.crop((0,0,e.width,int(e.height*.95)))]; rows=[]
    for i,g in zip(cr,G): rows.append([(i.resize((round(i.width*546/i.height),546),3),'原图')]+g)
    sheet(rows,O+'手势_对照原图.png')
if __name__=='__main__':
    sel=sys.argv[1:]; todo={g:L for g,L in GROUP.items() if not sel or any(q in g for q in sel)}; out={}
    for g,L in todo.items():
        cl='手势' not in g; out[g]=[mk(n,p,'gray',v,cloth=cl,tag=g[:4])+mk(n,p,'toon',v,cloth=cl,tag=g[:4]) for n,p,v in L]
    G=gest() if not sel or '原图' in sel else []
    render(J)
    for g,R in out.items(): sheet(R if '姿势' in g else [sum(R[k:k+2],[]) for k in range(0,len(R),2)],O+g+'.png')
    if G: gsheet(G)
