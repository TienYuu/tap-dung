"""Chỉnh khớp gốc để hai chân đứng trong tầm khớp thật: cổ chân gập lên, hông duỗi, dang và xoay. Bàn chân giữ nguyên chỗ trên sàn."""
import numpy as np
from scipy.optimize import least_squares
from tu_the import U,frame,rot
# tầm khi chịu tải (độ): cổ chân gập lên 38, hông duỗi 25, dang 45, xoay ngoài 48, xoay trong 38, gối gập 150
CO_CHAN,DUOI,DANG,NGOAI,TRONG,GOI=38,25,45,48,38,150
def goc_chan(rig,sd,hong,Gp,an,F,k):
    """Góc các khớp một chân: gập hông, dang, xoay ngoài, gập gối, gập cổ chân lên, và phần chân với hụt (m)."""
    r=rig.R[sd]; sg=1 if sd=='L' else -1; kn,a2=rig.ik(hong,an,r['T1'],r['T2'],k); u,l=U(kn-hong),U(a2-kn); d=U(a2-hong); nn=U(np.cross(k,d)); GU=frame(u,nn)@frame(r['tu'],np.array([1.,0,0])).T; t=Gp.T@u*[sg,1,1]; x=Gp.T@GU[:,0]
    mui=U((rig.n.mui_nghi[sd]-rig.h['toes.'+sd])*[1,0,1]); g=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1))); gap=np.degrees(np.arctan2(t[2],-t[1])); return gap,np.degrees(np.arcsin(np.clip(t[0],-1,1))),sg*np.degrees(np.arctan2(-x[2],x[0])),g(u,l),g(-r['tl'],mui)-g(-l,F@mui),np.linalg.norm(an-a2)
def dua_vao_tam(rig,goc,Gp,chan,x0=None):
    """goc: vị trí khớp gốc; chan: {bên: (cổ chân, hướng bàn chân, hướng gối, có chạm sàn)}. Tìm độ dời (x, y, z), ngả chậu và quay chậu nhỏ nhất. Trả về mảng 5 số."""
    B={sd:rig.h['upperleg01.'+sd]-rig.h['root'] for sd in 'LR'}; q=lambda v:max(v,0.)
    def sai(x):
        G=rot([0,1,0],x[4]*10)@Gp@rot([1,0,0],x[3]*10); p=goc+x[:3]*.05; e=[*(x[:3]*[.25,.35,.25]),x[3]*.35,x[4]*.35]
        for sd,(an,F,k,cham) in chan.items():
            gap,dang,ngoai,goi,co,hut=goc_chan(rig,sd,p+G@B[sd],G,an,F,k); w=float(np.clip((75-gap)/25,0,1)); m=float(np.clip((60-abs(dang))/20,0,1)); e+=[q(co-CO_CHAN)/2.5*cham,q(-gap-DUOI)/6,q(dang-DANG)/8,q(ngoai-NGOAI)/8*w*m,q(-ngoai-TRONG)/8*w*m,q(goi-GOI)/5,hut/.01]
        return e
    s0=sai(np.zeros(5))
    if max(np.abs(s0[5:]),default=0)<1e-6: return np.zeros(5)
    return least_squares(sai,np.zeros(5) if x0 is None else x0,bounds=([-3,-3,-3,-.6,-3],[3,4,3,1.5,3]),max_nfev=25).x
def ap(goc,Gp,x): return goc+x[:3]*.05,rot([0,1,0],x[4]*10)@Gp@rot([1,0,0],x[3]*10)
