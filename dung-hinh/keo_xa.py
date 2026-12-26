"""Chuyển động 'Kéo xà' dựng theo tư thế khoá, tay cố định trên xà."""
import numpy as np
from tu_the import *
from giuong_cung import Khoa,ease,gauss
XA=2.16; NAM=.30
# mốc (giây): độ cao hông so với lúc treo, hông ra trước(+)/sau, ngả thân, vai nâng, khuỷu(x,y,z), đầu ngửa, gập háng
K=[(0,[0,0,0,24,.55,-1,.35,-2,4]),(1.0,[0,0,0,24,.55,-1,.35,-2,4]),(2.0,[.055,-.01,-3,-4,.6,-1,.3,-6,7]),(2.6,[.055,-.01,-3,-4,.6,-1,.3,-6,7]),(3.6,[.27,-.07,-9,-6,.62,-1,.16,-12,9]),(4.4,[.505,-.10,-13,-8,.6,-1,-.02,-14,9]),(5.4,[.505,-.10,-13,-8,.6,-1,-.02,-14,9]),(7.0,[.25,-.07,-8,-5,.62,-1,.18,-10,8]),(8.4,[.055,-.01,-3,-3,.6,-1,.3,-6,7]),(9.2,[0,0,0,22,.55,-1,.35,-2,4]),(10,[0,0,0,24,.55,-1,.35,-2,4])]
def can_tay(rig):
    """Ở các mốc treo người (tay thẳng), tìm độ cao hông để tay duỗi 99,5%."""
    L=rig.R['L']['L1']+rig.R['L']['L2']
    for i,(t,v) in enumerate(K):
        if v[0]>.06: continue
        lo,hi=-.2,.2
        for _ in range(24):
            m=(lo+hi)/2; v[0]=m; _,_,_,P=build(rig,khoa=[(0,v)]); d=np.linalg.norm(P[0]['wrist.L']-P[0]['upperarm01.L']); q=P[0]['_goc']; 
            if q>.995*L: lo=m
            else: hi=m
def build(rig,fps=12.5,khoa=None):
    k=Khoa(khoa or K); Ts=np.arange(0,10+1e-6,1/fps) if not khoa else [0]; C=np.array([k(t) for t in Ts]); C=C if khoa else gauss(C,1.6); h=rig.h; Qs,Rs,Ps=[],[],[]
    arm=rig.R['L']['L1']+rig.R['L']['L2']; sh=h['upperarm01.L']; prev={'L':0,'R':0}
    wy=XA-.088; drop=np.sqrt((arm*.995)**2-(NAM-sh[0])**2); base=wy-drop-(sh[1]-h['root'][1])-.035
    for c in C:
        dy,dz,lean,vai,ex,ey,ez,ngua,hang=c; dy*=arm/.4844; Gc=euler(p=lean); Gp=euler(p=lean*.7+hang*.2)
        q=dict(Gp=Gp,Gc=Gc,Gh=Gc@euler(p=-ngua*.2-lean*.75+(-6)),pelvis=np.array([0,base+dy,-.02+dz]))
        for sd,sg in (('L',1),('R',-1)):
            hp=q['pelvis']+Gp@(h['upperleg01.'+sd]-h['root']); r=rig.R[sd]; d=euler(p=-hang)@np.array([-sg*.025,-1,0]); an=hp+d*(r['T1']+r['T2'])*.992
            q[sd]=dict(wr=[sg*NAM,wy,-.022],pole=[sg*ex,ey,ez],f=[-sg*.02,1,.22],p=[0,-.22,1],tay='nam_xa',vai=(vai,0),an=an,goi=[sg*.1,0,1],chan=euler(p=52,y=sg*4),tw0=prev[sd])
        G,P=rig.solve(q); P['_goc']=np.linalg.norm(np.array([NAM,wy,-.022])-P['upperarm01.L'])
        for sd in 'LR': prev[sd]=q[sd]['tw']
        Qs.append(rig.local(G)); Rs.append(P['root']); Ps.append(P)
    return Ts,np.array(Qs),np.array(Rs),Ps
