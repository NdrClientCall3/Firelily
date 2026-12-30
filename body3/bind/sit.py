# 坐姿和参考并排的单张大图：sit.py [输出]。平视，套代用衣服，坐在凳子上
from sheets import *; import sheets,seat
sit=P['坐']; X_,_,_=M.pose(sit); hc=at(sit,'thighL'); kn_=at(sit,'shinL'); fl=float(X_[:,2].min()); z=float(hc[2]-seat.G.坐高); m=(M.WH[:,[BI['thighL'],BI['hips']]].sum(1)>.9)&(X_[:,2]<hc[2]+.05); yb_=float(X_[m][:,1].max()); ye=(hc[1]+kn_[1])/2-.01
def cube(x0,x1,y0,y1,z0,z1): V=np.array([[x,y,z_] for z_ in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]); F=np.array([[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]); return V[F.ravel()],np.arange(24).reshape(6,4)      # 每面各用各的点，边是硬的
seat_=cube(-.19,.19,ye,yb_+.045,fl,z-.001); c=(0,(ye+yb_)/2-.07,fl+.64); H_=900; PP=H_/1.36; vs=[(y,2 if y!=90 else 0,c,w,1.36,PP) for y,w in((90,.86),(38,.80),(142,.80),(0,.60))]
if __name__=='__main__':
    st=sys.argv[2] if len(sys.argv)>2 else 'gray'; r=sheets.mk('坐',sit,st,vs,extra=[(*seat_,CHAIR)],tag='参'); render(sheets.J)
    rf=Image.open(MD+'/refs/身体/坐姿_提炼版.jpg').convert('RGB'); q=[rf.crop(b).resize((round((b[2]-b[0])*H_/(b[3]-b[1])),H_),3) for b in((20,60,400,840),(430,60,790,870),(830,60,1205,860),(1280,60,1530,870))]
    n=['侧','前半侧','后半侧','正']; rows=[[(q[i],'参考 '+n[i]),(r[i][0],'现在')] for i in range(4)]; sheet([rows[0]+rows[1],rows[2]+rows[3]],sys.argv[1] if len(sys.argv)>1 else O+'坐姿_对照参考.png')
