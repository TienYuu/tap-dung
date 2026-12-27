"""Bài với tạ tay."""
from the_tap import *
D=dung(.12); BUONG=dict(tg=(6,60,8,0),pn=(-1,0,.1))
def ngoi(**k): return {**dict(hong=(0,.40,-.24),than=(0,34,0),cong=(0,-6,0),dau=(0,-22)),**k}
def cuon_ta(rig): return tap(rig,lap(1.4,.5,2,1),dict(A={**D,'tg':(4,20,12,0),'pn':(0,0,1)},B=dict(tg=(14,10,138,0),pn=(0,.2,-1))),dc='ta')
def cuon_bua(rig): return tap(rig,lap(1.4,.5,2,1),dict(A={**D,'tg':(5,50,10,0),'pn':(-1,0,0)},B=dict(tg=(14,20,136,0),pn=(-1,0,0))),dc='ta')
# đẩy tạ qua đầu: ba mốc, cẳng tay luôn thẳng đứng dưới tạ
VAI=dict(tv=(.07,.0,.11),kh=(.14,-1,.22),f=(0,1,0),p=(0,0,1)); NUA=dict(tv=(.18,.24,.17),kh=(.9,-1.2,.85),nhun=(6,0)); DAU=dict(thang='tay',tv=(.045,.466,.01),kh=(.8,-.4,.3),nhun=(16,0))
def day_vai(rig): return tap(rig,[(0,'A'),(.5,'A'),(1.2,'M'),(1.9,'B'),(2.4,'B'),(3.4,'M'),(4.4,'A'),(4.9,'A')],dict(A={**dung(.14),**VAI},M=NUA,B=DAU),dc='ta')
def nang_ngang(rig): return tap(rig,lap(1.3,.4,2,1),dict(A={**D,'tg':(8,75,14,0),'pn':(-1,0,0)},B=dict(tg=(84,80,14,0),pn=(-.1,-1,0),nhun=(5,0))),dc='ta')
def nang_truoc_ta(rig): return tap(rig,lap(1.3,.4,2,1),dict(A={**D,'tg':(10,8,8,0),'pn':(0,0,-1)},B=dict(tg=(88,6,8,0),pn=(0,-1,0),nhun=(5,0))),dc='ta')
def cheo_ta(rig):
    A=dict(hong=(0,.80,-.20),cd=(.13,.066,.02,8,0),than=(0,66,0),dau=(0,-18),tg=(66,6,4,0),pn=(-1,0,.2)); return tap(rig,lap(1.3,.6,1.9,1),dict(A=A,B=dict(tg=(-30,-28,92,0),nhun=(0,-8))),dc='ta')
def cheo_mot_tay(rig):
    A=dict(thang=1,thang_ben='L',hong=(-.03,.775,-.28),cdL=(.12,.066,.02,6,0),cdR=(-.14,.066,-.46,-10,0),than=(0,68,0),dau=(0,-16),coL=(.215,.485,.385),fL=(0,0,1),pL=(0,-1,0),hinhL='mo',khL=(.4,.2,-1),tgR=(68,6,4,0),pnR=(1,0,.2)); return tap(rig,lap(1.4,.6,2,1),dict(A=A,B=dict(thang=1,thang_ben='L',tgR=(-34,4,102,0),than=(-6,68,0))),dc='ta_phai')
def vai_sau_ta(rig):
    A=dict(hong=(0,.79,-.21),cd=(.13,.066,.02,8,0),than=(0,72,0),dau=(0,-18),tg=(72,4,16,0),pn=(-1,0,0)); return tap(rig,lap(1.4,.5,2,1),dict(A=A,B=dict(tg=(88,86,18,0),pn=(0,-.2,1),nhun=(0,-10))),dc='ta')
def nhun_vai_ta(rig): return tap(rig,lap(1,.9,1.6,1),dict(A={**D,**BUONG,'nhun':(-4,0)},B=dict(nhun=(22,0))),dc='ta')
def goblet(rig): 
    T=dict(tv=(-.135,-.175,.235),kh=(.35,-1,.1),f=(.0,1,.12),p=(-1,0,0)); return tap(rig,lap(2,.6,1.5,1),dict(A={**dung(.17,16),**T},B=ngoi(hong=(0,.37,-.19),than=(0,22,0),cong=(0,-4,0),dau=(0,-12),f=(0,.93,.38),goi=(.42,0,1))),dc='ta_doc')
def rdl_ta(rig): return tap(rig,lap(2.1,.4,1.6,1),dict(A={**D,'tg':(10,8,6,0),'pn':(0,0,-1)},B=dict(hong=(0,.80,-.25),than=(0,74,0),cong=(0,-2,0),dau=(0,-14),tg=(70,3,4,0),pn=(0,0,-1))),dc='ta')
def rdl_mot_chan(rig):
    A=dict(hong=(0,.862,-.01),cdL=(.05,.066,0,4,0),cgR=(4,1,26,0),than=(0,0,0),tg=(10,8,6,0),pn=(0,0,-1)); return tap(rig,lap(2.2,.5,1.7,1),dict(A=A,B=dict(hong=(.01,.815,-.13),than=(0,80,0),dau=(0,-14),cgR=(-4,1,6,0),tg=(80,3,4,0))),dc='ta')
def _lui(s):
    """Thế chùng chân: chân bên s ở trước, chân kia lùi ra sau."""
    o,k=('R','L') if s>0 else ('L','R'); return {'hong':(0,.47,-.24),'than':(0,10,0),'cd'+k:(s*.10,.066,.08,s*2,0),'cd'+o:(-s*.11,.140,-.67,-s*2,64)}
def lunge_ta(rig): 
    A={**dung(.10,4),**BUONG,'cdL':(.10,.066,.08,2,0),'cdR':(-.10,.066,.08,-2,0),'hong':(0,.862,.07)}; N=dict(cdR=(-.105,.20,-.28,-2,44),hong=(0,.72,-.05)); M=dict(cdL=(.105,.20,-.28,2,44),hong=(0,.72,-.05))
    return tap(rig,[(0,'A'),(.4,'A'),(1.1,'N'),(2,'T'),(2.5,'T'),(3.3,'N'),(4,'A'),(4.4,'A2'),(5.1,'M'),(6,'P'),(6.5,'P'),(7.3,'M'),(8,'A'),(8.4,'A')],dict(A=A,A2={},N=N,M=M,T=_lui(1),P=_lui(-1)),dc='ta')
def bulgarian_ta(rig):
    A=dict(hong=(0,.80,-.16),cdL=(.09,.066,.12,3,0),cdR=(-.10,.505,-.66,-2,165),goiR=(-.05,-1,.35),than=(0,6,0),**BUONG); return tap(rig,lap(2,.5,1.5,1),dict(A=A,B=dict(cdR=(-.10,.505,-.66,-2,185),hong=(0,.475,-.24),than=(0,18,0),dau=(0,-8))),dc='ta')
NG=dict(cd=(.13,.066,.42,6,0),cong=(0,0,0))
def _nam(**k): return {**nam(-.36),**NG,'tay_theo':1,**k}
def ep_ta_san(rig): return tap(rig,lap(1.9,.6,1.4,1),dict(A=_nam(thang='tay',co=(.19,.59,-.36),kh=(1,-.4,.8),f=(0,1,0),p=(0,0,1)),B=dict(co=(.40,.275,-.255))),dc='ta')
def duoi_tay_nam(rig): return tap(rig,lap(1.7,.5,1.4,1),dict(A=_nam(thang='tay',co=(.17,.59,-.37),kh=(.1,1,.2),f=(0,1,0),p=(-1,0,0)),B=dict(co=(.17,.335,-.60),kh=(.1,1,-.1),f=(0,-.15,-1),p=(-1,0,0))),dc='ta')
def keo_qua_dau(rig): return tap(rig,[(0,'A'),(.5,'A'),(1.5,'M'),(2.5,'B'),(3,'B'),(3.85,'M'),(4.7,'A'),(5.2,'A')],dict(A=_nam(goi=(.12,1,.3),thang='tay',gap=28,co=(.045,.58,-.38),kh=(.6,.2,.6),f=(0,1,0),p=(-1,0,0)),M=dict(thang='tay',gap=30,co=(.045,.47,-.70),kh=(.6,.5,.3),f=(0,.75,-.66),nhun=(6,0)),B=dict(thang='tay',gap=32,co=(.045,.19,-.84),kh=(.6,.6,-.1),f=(0,.1,-1),nhun=(12,0))),dc='ta_doc')
def tay_sau_dau(rig): return tap(rig,lap(1.7,.5,1.4,1),dict(A={'thang':'tay',**dung(.14),'tv':(-.145,.455,.03),'kh':(.35,.5,1),'f':(0,1,0),'p':(-1,0,0),'nhun':(12,0)},B=dict(tv=(-.145,.20,-.15),kh=(.35,.8,.8),f=(0,-.35,-.94))),dc='ta_doc')
def cheo_plank(rig):
    A={'thang':'xoay',**sap(.635),'kh':(.3,.1,-1),'f':(.5,-.86,0),'p':(-.86,-.5,0),'cg':(0,9,0,-16)}; z=A['vai'][2]; A['nam']=(.20,.075,z); A.pop('nam'); w=lambda s:(s*.146,.162,z)
    A.update(coL=w(1),coR=w(-1)); K=dict(thang=1,thang_ben='L',coR=(-.235,.48,z-.23),khR=(-.15,1,-.7),fR=(-.1,-1,0),pR=(1,-.1,0)); T=dict(thang=1,thang_ben='R',coL=(.235,.48,z-.23),khL=(.15,1,-.7),fL=(.1,-1,0),pL=(-1,-.1,0)); A.update(fL=(.5,-.86,0),pL=(-.86,-.5,0),fR=(-.5,-.86,0),pR=(.86,-.5,0),khL=(.3,.1,-1),khR=(-.3,.1,-1))
    for k in ('f','p','kh'): A.pop(k)
    return tap(rig,[(0,'A'),(.5,'A'),(1.6,'P'),(2,'P'),(3.3,'A'),(3.8,'A2'),(4.9,'T'),(5.3,'T'),(6.6,'A'),(7,'A')],dict(A=A,A2={},P=K,T=T),dc='ta')
def xach_ta(rig):
    A={**dung(.09,4),**BUONG}; g=lambda s:{('cdL' if s>0 else 'cdR'):(s*.09,.27,.13,s*4,12),'hong':(-s*.035,.862,-.01)}; A.update(cdL=(.09,.066,0,4,0),cdR=(-.09,.066,0,-4,0)); return tap(rig,[(0,'A'),(.2,'A'),(.75,'T'),(1.3,'A'),(1.5,'A2'),(2.05,'P'),(2.6,'A')],dict(A=A,A2={},T=g(1),P=g(-1)),dc='ta')
def xoay_nga(rig):
    A=dict(hong=(0,.10,-.12),than=(0,-38,0),cong=(0,0,0),dau=(0,14),cd=(.09,.13,.44,4,-10),goi=(.1,1,.2),tv=(-.145,-.25,.36),kh=(.5,-1,0),f=(0,0,1),p=(-1,0,0)); g=lambda s:dict(than=(s*42,-34,0),cong=(-s*42,0,0),dau=(-s*6,12),f=(s*.75,-.3,.6),pL=(-.7,0,.7) if s>0 else (-.7,0,-.7),pR=(.7,0,-.7) if s<0 else (.7,0,.7),tvL=(-.145+(0 if s>0 else -.02),-.34,.33),tvR=(.145+(0 if s<0 else .02),-.34,.33))
    A.update(pL=(-1,0,0),pR=(1,0,0),tvL=(-.145,-.25,.36),tvR=(.145,-.25,.36)); A.pop('p'); A.pop('tv'); f=lambda s:{**g(s),'fL':(s*.75,-.3,.6),'fR':(s*.75,-.3,.6)}; A.update(fL=(0,0,1),fR=(0,0,1)); A.pop('f'); T,P=f(1),f(-1); [d.pop('f') for d in (T,P)]
    return tap(rig,[(0,'A'),(.2,'A'),(1,'T'),(1.4,'T'),(2.2,'A'),(3,'P'),(3.4,'P'),(4.2,'A')],dict(A=A,T=T,P=P),dc='ta_doc')
def thruster(rig):
    S={**dung(.17,14),**VAI}; return tap(rig,[(0,'A'),(.4,'A'),(2.1,'B'),(2.5,'B'),(3.4,'A2'),(3.8,'M'),(4.2,'C'),(4.7,'C'),(5.3,'M'),(5.9,'A'),(6.3,'A')],dict(A=S,A2=dict(tv=(.08,.04,.12)),M=NUA,B=ngoi(hong=(0,.41,-.21),than=(0,20,0),cong=(0,-4,0),dau=(0,-10)),C=DAU),dc='ta')
def vung_ta(rig):
    T=dict(f=(0,-1,.05),p=(-1,0,0),kh=(.5,-.3,-1)); S={**dung(.18,12),**T,'tv':(-.145,-.45,.05)}; return tap(rig,[(0,'B'),(.25,'B'),(.6,'M'),(.95,'C'),(1.15,'C'),(1.55,'M'),(1.95,'B')],dict(B={'thang':'tay',**S,'hong':(0,.70,-.28),'than':(0,62,0),'dau':(0,-24),'tv':(-.145,-.41,.30),'f':(0,-.9,-.4)},M=dict(thang='tay',hong=(0,.80,-.12),than=(0,24,0),dau=(0,-9),tv=(-.145,-.24,.44),f=(0,-.75,.65)),C=dict(thang='tay',hong=(0,.862,.01),than=(0,-3,0),dau=(0,0),tv=(-.145,-.04,.455),f=(0,.05,1))),dc='ta_doc',lam=.8)
def cuon_co_tay(rig):
    A=dict(that=1,hong=(0,.53,-.22),cd=(.12,.073,.20,4,0),than=(0,50,0),cong=(0,-20,0),dau=(0,-8),co=(.125,.61,.30),kh=(.2,-1,-.6),f=(0,-.66,.75),p=(0,.75,.66)); return tap(rig,lap(1.1,.6,1.6,.8),dict(A=A,B=dict(f=(0,.85,.52),p=(0,.52,-.85))),dc='ta')
def nghieng_suon(rig):
    A={**dung(.13),'tgR':(5,60,6,0),'pnR':(1,0,0),'tvL':(.0,.17,.05),'khL':(1,.1,.3),'pnL':(-1,0,-.1),'hinhL':'thu','hinhR':'nam_xa','than':(0,0,-20),'cong':(0,0,20),'hong':(.02,.862,-.01)}; return tap(rig,lap(1.6,.5,1.8,.8),dict(A=A,B=dict(than=(0,0,16),cong=(0,0,-16),hong=(-.02,.862,-.01))),dc='ta_phai')
