"""Bài với vòng treo (rings)."""
from the_tap import *
def nam_vong(xoay=0,nga=37):
    """Tay tì lên vòng; xoay là độ ngửa vòng ra trước."""
    M=euler(y=xoay); a=np.radians(nga); return dict(f=tuple(M@[np.sin(a),-np.cos(a),0]),p=tuple(M@[-np.cos(a),-np.sin(a),0]))
def chong_vong(rig):
    A=dict(thang=1,vai=(0,1.66,.02),than=(0,4,0),nam=(.265,1.12,.02),kh=(.25,.1,-1),nhun=(-7,0),cg=(3,1,0,42),**nam_vong(2)); return tap(rig,[(0,'A'),(1,'A'),(2.2,'B'),(6,'B'),(7.2,'A'),(7.8,'A')],dict(A=A,B=dict(thang=1,nam=(.285,1.12,.04),nhun=(-9,-4),than=(0,2,0),**nam_vong(48))),dc='vong')
def keo_vong(rig):
    U_=dict(f=(0,1,.05),p=(-.35,-.05,.94)); N=dict(f=(0,1,0),p=(-1,0,0)); T=dict(f=(0,1,-.05),p=(-.75,0,-.66))
    A=dict(thang=1,vai=(0,1.56,-.01),than=(0,0,0),nam=(.20,2.125,0),kh=(.4,-1,.3),cg=(3,1,3,45),nhun=(24,0),dau=(0,-3),**U_)
    return tap(rig,[(0,'A'),(.6,'A'),(1.2,'V'),(3,'B'),(3.6,'B'),(5.6,'V'),(6.2,'A'),(6.6,'A')],dict(A=A,V=dict(thang=1,vai=(0,1.558,-.02),nhun=(-3,0),**N),B=dict(vai=(0,2.01,-.14),than=(0,-13,0),nhun=(-8,0),nam=(.225,2.13,0),cg=(9,1,6,45),kh=(.35,-1,0),**T)),dc='vong')
def cheo_vong(rig):
    N=dict(f=(0,1,0),p=(-1,0,0)); A={'thang':'xoay',**ngua(.46,.70),'kh':(.3,-1,.3),'nhun':(0,8),**N}; z=A['vai'][2]; A['nam']=(.18,1.02,z+.02)
    B={**ngua(.87,.70),'nhun':(-4,-8)}; B['nam']=(.23,1.05,B['vai'][2]+.10); return tap(rig,lap(1.4,.7,2,1),dict(A=A,B=B),dc='vong')
def keo_mat_vong(rig):
    A={'thang':'xoay',**ngua(.72,.72),'kh':(1,-.2,-.3),'nhun':(0,6),'f':(0,.9,.45),'p':(-.2,-.45,.9)}; z=A['vai'][2]; g=(0,1.235,z+.235); A['nam']=(.10,*g[1:])
    B={**ngua(.99,.72),'nhun':(2,-10)}; b=B['vai']; B.update(nam=(.27,1.27,b[2]-.02),kh=(1,.15,-.1),f=(-.15,.95,.2),p=(-.25,-.2,.95)); return tap(rig,lap(1.5,.8,2,1),dict(A=A,B=B),dc='vong')
def cuon_vong(rig):
    K=dict(kh=(0,-1,.25)); A={'thang':'xoay',**ngua(.72,.72),**K,'f':(0,.9,.45),'p':(0,.45,-.9)}; z=A['vai'][2]; A['nam']=(.17,1.235,z+.235)
    B={**ngua(1.0,.72)}; b=B['vai']; B.update(nam=(.17,1.27,b[2]+.02),kh=(.05,.3,1),f=(0,.55,-.83),p=(0,-.83,-.55)); return tap(rig,lap(1.5,.7,2,1),dict(A=A,B=B),dc='vong')
def chu_y_vong(rig):
    A={'thang':'xoay',**ngua(.78,.74),'kh':(.3,-1,.1),'nhun':(0,4),'p':(-.1,-.5,.85)}; z=A['vai'][2]; A['nam']=(.14,1.26,z+.28)
    B={'thang':'tay',**ngua(1.06,.74),'nhun':(6,-6)}; b=B['vai']; B.update(nam=(.36,1.48,b[2]-.27),p=(-.5,.6,.6),kh=(1,-1,.2)); M={'thang':'tay',**ngua(.93,.74),'nhun':(5,-1),'p':(-.3,.1,.95),'kh':(.7,-1,.15)}; m=M['vai']; M['nam']=(.27,m[1]+.47,m[2]+.10); N={'thang':'tay',**ngua(1.01,.74),'nhun':(6,-4),'p':(-.4,.4,.8),'kh':(.9,-1,.2)}; m=N['vai']; N['nam']=(.33,m[1]+.46,m[2]-.10)
    return tap(rig,[(0,'A'),(.5,'A'),(1.1,'M'),(1.6,'N'),(2.1,'B'),(2.9,'B'),(3.6,'N'),(4.2,'M'),(4.9,'A'),(5.4,'A')],dict(A=A,M=M,N=N,B=B),dc='vong')
def chong_day_vong(rig):
    A={'thang':'xoay',**sap(.70),'cg':(0,2,0,-20),'kh':(.35,.1,-1),'nhun':(0,6),**nam_vong(20)}; z=A['vai'][2]; A['nam']=(.23,.16,z); B={**sap(.335),'nhun':(0,-4),**nam_vong(4)}; B['nam']=(.31,.165,B['vai'][2]-.10); B['dung']=('minh',1); return tap(rig,lap(2,.5,1.4,1),dict(A=A,B=B),dc='vong')
def ep_nguc_vong(rig):
    A={'thang':'xoay','gap':16,**sap(.70),'cg':(0,2,0,-20),'kh':(1,.1,-.4),'nhun':(0,8),**nam_vong(0)}; z=A['vai'][2]; A['nam']=(.23,.16,z); B={**sap(.45),'nhun':(0,-4)}; B.update(nam=(.60,.20,B['vai'][2]+.02),kh=(1,.7,-.6),f=(.75,-.66,0),p=(-.66,-.75,0),thang='tay',gap=26); M={**sap(.60),'nhun':(0,2)}; M.update(thang='tay',gap=24,nam=(.42,.18,M['vai'][2]+.01),kh=(1,.45,-.5),f=(.42,-.9,0),p=(-.9,-.42,0))
    return tap(rig,[(0,'A'),(.5,'A'),(1.6,'M'),(2.7,'B'),(3.2,'B'),(4.1,'M'),(5,'A'),(5.5,'A')],dict(A=A,M=M,B=B),dc='vong')
def lan_vong(rig):
    L=rig.h['upperarm01.L'][1]-rig.h['upperleg01.L'][1]+rig.R['L']['T1']
    def quy(vai_y): a=np.arcsin((vai_y-.055)/L); return dict(that=1,vai=(0,vai_y,-.42+L*np.cos(a)),than=(0,90-np.degrees(a),0),cg=(0,2,78+np.degrees(a)*.2,50))
    A={'thang':'tay',**quy(.945),'kh':(.3,.1,-1),'nhun':(0,8),'f':(0,-.8,.6),'p':(0,-.6,-.8)}; z=A['vai'][2]; A['nam']=(.17,.455,z+.27)
    B={'thang':'tay',**quy(.70),'nhun':(8,2),'cong':(0,-4,0),'dau':(0,-6)}; b=B['vai']; B.update(nam=(.18,.60,b[2]+.585),kh=(.6,-.6,-.4),f=(0,-.12,1),p=(0,-1,-.12)); M={'thang':'tay',**quy(.85),'nhun':(4,5),'nam':(.175,.505,(A['nam'][2]+B['nam'][2])/2)}; return tap(rig,[(0,'A'),(.5,'A'),(1.6,'M'),(2.7,'B'),(3.2,'B'),(4.1,'M'),(5,'A'),(5.5,'A')],dict(A=A,M=M,B=B),dc='vong')
def duoi_tay_vong(rig):
    cy,cz=mui_chan(rig,35,-.65); L=rig.h['upperarm01.L'][1]-rig.h['upperleg01.L'][1]+.997*rig.leg
    def g(y): a=np.arcsin((y-cy)/L); return dict(that=1,vai=(0,y,cz+L*np.cos(a)),than=(0,90-np.degrees(a),0),cd=(.10,cy,cz,2,35),goi=(0,-.3,1))
    A={'thang':'tay',**g(1.10),'kh':(.15,-1,.3),'nhun':(0,6),'f':(0,0,1),'p':(0,-1,0)}; A['nam']=(.16,1.10,A['vai'][2]+.60)
    B=g(.74); z=B['vai'][2]; B.update(nam=(.15,1.06,z+.165),kh=(.1,-.3,1),f=(0,.92,-.4),p=(0,.4,.92)); return tap(rig,lap(1.9,.5,1.5,1),dict(A=A,B=B),dc='vong')
def squat_vong(rig):
    N=dict(f=(0,-.3,1),p=(-1,0,0)); A=dict(thang='tay',hong=(0,.862,-.08),cdL=(.07,.066,-.08,4,0),cgR=(28,3,4,5),than=(0,0,0),nam=(.19,1.20,.42),kh=(.3,-1,-.2),dau=(0,0),**N)
    return tap(rig,lap(2.2,.5,1.8,1),dict(A=A,B=dict(hong=(.01,.30,-.34),than=(0,30,0),cong=(0,-22,0),cgR=(108,3,2,5),nam=(.19,1.17,.36),f=(0,.75,.75),dau=(0,-20))),dc='vong',neo=(None,2.6,.30))
