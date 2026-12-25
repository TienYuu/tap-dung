"""Bài với vòng treo (rings)."""
from the_tap import *
def nam_vong(xoay=0,nga=37):
    """Tay tì lên vòng; xoay là độ ngửa vòng ra trước."""
    M=euler(y=xoay); a=np.radians(nga); return dict(f=tuple(M@[np.sin(a),-np.cos(a),0]),p=tuple(M@[-np.cos(a),-np.sin(a),0]))
def chong_vong(rig):
    A=dict(vai=(0,1.66,.02),than=(0,4,0),nam=(.265,1.12,.02),kh=(.25,.1,-1),nhun=(-7,0),cg=(3,1,0,42),**nam_vong(2)); return tap(rig,[(0,'A'),(1,'A'),(2.2,'B'),(6,'B'),(7.2,'A'),(7.8,'A')],dict(A=A,B=dict(nam=(.285,1.12,.04),nhun=(-9,-4),than=(0,2,0),**nam_vong(48))),dc='vong')
def keo_vong(rig):
    U_=dict(f=(0,1,.05),p=(-.35,-.05,.94)); N=dict(f=(0,1,0),p=(-1,0,0)); T=dict(f=(0,1,-.05),p=(-.75,0,-.66))
    A=dict(vai=(0,1.535,-.01),than=(0,0,0),nam=(.20,2.1,0),kh=(.4,-1,.3),cg=(3,1,3,45),nhun=(24,0),dau=(0,-3),**U_)
    return tap(rig,[(0,'A'),(.6,'A'),(1.2,'V'),(3,'B'),(3.6,'B'),(5.6,'V'),(6.2,'A'),(6.6,'A')],dict(A=A,V=dict(vai=(0,1.60,-.02),nhun=(-3,0),**N),B=dict(vai=(0,1.985,-.14),than=(0,-13,0),nhun=(-8,0),nam=(.225,2.105,0),cg=(9,1,6,45),kh=(.35,-1,0),**T)),dc='vong')
def cheo_vong(rig):
    N=dict(f=(0,1,0),p=(-1,0,0)); A={**ngua(.46,.70),'kh':(.3,-1,.3),'nhun':(0,8),**N}; z=A['vai'][2]; A['nam']=(.18,1.02,z+.02)
    B={**ngua(.90,.70),'nhun':(-4,-8)}; B['nam']=(.23,1.05,B['vai'][2]+.10); return tap(rig,lap(1.4,.7,2,1),dict(A=A,B=B),dc='vong')
def keo_mat_vong(rig):
    A={**ngua(.72,.72),'kh':(1,-.2,-.3),'nhun':(0,6),'f':(0,.9,.45),'p':(-.2,-.45,.9)}; z=A['vai'][2]; g=(0,1.235,z+.235); A['nam']=(.10,*g[1:])
    B={**ngua(.99,.72),'nhun':(2,-10)}; b=B['vai']; B.update(nam=(.27,1.27,b[2]-.02),kh=(1,.15,-.1),f=(-.15,.95,.2),p=(-.25,-.2,.95)); return tap(rig,lap(1.5,.8,2,1),dict(A=A,B=B),dc='vong')
def cuon_vong(rig):
    K=dict(kh=(0,-1,.25)); A={**ngua(.72,.72),**K,'f':(0,.9,.45),'p':(0,.45,-.9)}; z=A['vai'][2]; A['nam']=(.17,1.235,z+.235)
    B={**ngua(1.0,.72)}; b=B['vai']; B.update(nam=(.17,1.27,b[2]+.02),kh=(.05,.3,1),f=(0,.55,-.83),p=(0,-.83,-.55)); return tap(rig,lap(1.5,.7,2,1),dict(A=A,B=B),dc='vong')
def chu_y_vong(rig):
    A={**ngua(.78,.74),'kh':(.3,-1,.1),'nhun':(0,4),'f':(0,.85,.5),'p':(-.1,-.5,.85)}; z=A['vai'][2]; A['nam']=(.14,1.26,z+.28)
    B={**ngua(1.06,.74),'nhun':(6,-6)}; b=B['vai']; B.update(nam=(.36,1.35,b[2]-.45),f=(.3,.55,-.75),p=(-.1,-.8,-.6),kh=(1,-1,.2)); return tap(rig,lap(1.6,.8,2,1),dict(A=A,B=B),dc='vong')
def chong_day_vong(rig):
    A={**sap(.70),'kh':(.35,.1,-1),'nhun':(0,6),**nam_vong(20)}; z=A['vai'][2]; A['nam']=(.23,.16,z); B={**sap(.335),'nhun':(0,-4),**nam_vong(4)}; B['nam']=(.29,.165,B['vai'][2]-.10); return tap(rig,lap(2,.5,1.4,1),dict(A=A,B=B),dc='vong')
def ep_nguc_vong(rig):
    A={**sap(.70),'kh':(1,.1,-.4),'nhun':(0,8),**nam_vong(0)}; z=A['vai'][2]; A['nam']=(.23,.16,z); B={**sap(.45),'nhun':(0,-4)}; B.update(nam=(.60,.20,B['vai'][2]+.02),kh=(1,.7,-.6),f=(.75,-.66,0),p=(-.66,-.75,0)); return tap(rig,lap(2.2,.5,1.8,1),dict(A=A,B=B),dc='vong')
def lan_vong(rig):
    A={**sap(1.02,-.42,'goi'),'kh':(.3,.1,-1),'nhun':(0,8),'f':(0,-.8,.6),'p':(0,-.6,-.8)}; z=A['vai'][2]; A['nam']=(.17,.50,z+.13)
    B={**sap(.60,-.42,'goi'),'nhun':(10,2),'cong':(0,-4,0),'dau':(0,-6)}; b=B['vai']; B.update(nam=(.19,.555,b[2]+.545),kh=(.6,-.6,-.4),f=(0,-.12,1),p=(0,-1,-.12)); return tap(rig,lap(2.2,.5,1.8,1),dict(A=A,B=B),dc='vong')
def duoi_tay_vong(rig):
    A={**sap(1.10,-.62),'kh':(.15,-1,.3),'nhun':(0,6),'f':(0,-.45,.9),'p':(0,-.9,-.45)}; z=A['vai'][2]; A['nam']=(.16,.86,z+.49)
    B={**sap(.84,-.62)}; b=B['vai']; B.update(nam=(.16,.92,b[2]+.20),kh=(.1,-.7,1),f=(0,.35,.94),p=(0,-.94,.35)); return tap(rig,lap(1.9,.5,1.5,1),dict(A=A,B=B),dc='vong')
def squat_vong(rig):
    N=dict(f=(0,.35,1),p=(-1,0,0)); A=dict(hong=(0,.862,-.08),cdL=(.07,.066,-.08,4,0),cgR=(28,3,4,5),than=(0,0,0),nam=(.19,1.20,.42),kh=(.3,-1,-.2),dau=(0,0),**N)
    return tap(rig,lap(2.2,.5,1.8,1),dict(A=A,B=dict(hong=(.01,.30,-.34),than=(0,30,0),cong=(0,-22,0),cgR=(108,3,2,5),nam=(.19,1.17,.36),f=(0,.75,.75),dau=(0,-20))),dc='vong',neo=(None,2.6,.30))
