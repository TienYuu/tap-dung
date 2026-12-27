"""Bài với xà đơn và xà kép."""
from the_tap import *
H=2.16
CO_CHAN=(3,1,3,45)
def treo(w=.19,y=1.595,z=-.01,nhun=24,**k): return {**dict(thang=1,vai=(0,y,z),than=(0,0,0),nam=(w,H,0),kh=(.4,-1,.3),cg=CO_CHAN,nhun=(nhun,0),dau=(0,-3),**XA_SAP),**k}
CHAC=dict(thang=1,vai=(0,1.604,-.02),nhun=(-3,0))   # treo chủ động: bả vai kéo xuống, tay vẫn thẳng nên người nhích lên
def treo_nguoi(rig): return tap(rig,[(0,'A'),(1.5,'A'),(3,'B'),(6,'B'),(7.5,'A'),(8.5,'A')],dict(A=treo(.24,1.60),B=dict(thang=1,vai=(0,1.592,-.015),nhun=(27,0),dau=(0,2))))
def keo_ba_vai(rig): return tap(rig,[(0,'A'),(.5,'A'),(1.1,'M'),(1.7,'B'),(2.9,'B'),(3.6,'M'),(4.3,'A'),(4.8,'A')],dict(A=treo(.24,1.60),M=dict(thang=1,vai=(0,1.600,-.03),than=(0,-4,0),nhun=(8,-2),dau=(0,-5)),B=dict(thang=1,vai=(0,1.600,-.05),than=(0,-8,0),nhun=(-7,-4),dau=(0,-8))))
def hit_ngua(rig):
    return tap(rig,[(0,'A'),(.6,'A'),(1.2,'V'),(3,'B'),(3.6,'B'),(5.6,'V'),(6.2,'A'),(6.6,'A')],dict(A=treo(.19,1.595,**XA_NGUA,kh=(.1,-1,.5)),V=CHAC,B=dict(vai=(0,2.07,-.16),than=(0,-16,0),nhun=(-8,0),dau=(0,-2),cg=(12,1,8,45),kh=(.15,-1,.1))))
def ha_cham(rig):
    B=dict(vai=(0,2.05,-.14),than=(0,-13,0),nhun=(-8,0),cg=(9,1,5,45),kh=(.6,-1,0)); return tap(rig,[(0,'B'),(1,'B'),(6,'V'),(6.8,'A'),(7.4,'A'),(8.6,'B2'),(9,'B')],dict(B={**treo(.28),'thang':0,**B},A=treo(.28,1.60),V=CHAC,B2=B))
def keo_rong(rig): return tap(rig,[(0,'A'),(.6,'A'),(1.2,'V'),(3,'B'),(3.6,'B'),(5.6,'V'),(6.2,'A'),(6.6,'A')],dict(A=treo(.445,1.655,kh=(1,-1,.2),f=(.05,1,.22)),V=dict(thang=1,vai=(0,1.664,-.02),nhun=(-3,0)),B=dict(vai=(0,2.05,-.13),than=(0,-14,0),nhun=(-8,0),cg=(9,1,5,45),kh=(1,-1,-.1))))
def keo_chu_l(rig):
    L=dict(cg=(88,2,2,35),cong=(0,-6,0)); return tap(rig,[(0,'A'),(.5,'A'),(1.4,'V'),(3.2,'B'),(3.7,'B'),(5.4,'V'),(6,'V'),(6.8,'A')],dict(A=treo(.24,1.60),V={**CHAC,**L,'than':(0,-10,0),'vai':(0,1.608,-.10)},B={**L,'vai':(0,2.05,-.20),'than':(0,-14,0),'nhun':(-8,0),'kh':(.5,-1,0)}))
def keo_cung_thu(rig):
    g=lambda s:dict(vai=(s*.215,2.06,-.12),than=(0,-11,-s*5),nhun=(-6,0),cg=(8,1,5,45),kh=(.7,-1,0),**{('fR' if s>0 else 'fL'):(-s*.8,.6,.1),('fL' if s>0 else 'fR'):(0,1,.1),('pR' if s>0 else 'pL'):(0,-.1,1),('pL' if s>0 else 'pR'):(0,-.1,1)}); V=dict(thang=1,vai=(0,1.664,-.02),nhun=(-3,0))
    return tap(rig,[(0,'A'),(.5,'A'),(1.1,'V'),(2.7,'T'),(3.2,'T'),(4.9,'V'),(5.5,'V2'),(7.1,'P'),(7.6,'P'),(9.3,'V'),(9.9,'A'),(10.3,'A')],dict(A={**treo(.44,1.665,kh=(1,-1,.2)),'fL':(.05,1,.22),'fR':(-.05,1,.22),'pL':(0,-.22,1),'pR':(0,-.22,1)},V=V,V2=V,T=g(1),P=g(-1)))
def co_goi_treo(rig): return tap(rig,[(0,'V'),(.5,'V'),(1.7,'B'),(2.4,'B'),(4,'V'),(4.6,'V')],dict(V=treo(.24,1.602,-.02,-3),B=dict(cg=(98,3,112,20),cong=(0,-32,0),than=(0,-10,0),thang=1,vai=(0,1.606,-.07))))
def co_goi_xoay(rig):
    g=lambda s:dict(cg=(96,3,110,20),cong=(s*38,-26,0),than=(s*6,-9,0),thang=1,vai=(0,1.606,-.07)); return tap(rig,[(0,'V'),(.4,'V'),(1.6,'T'),(2.2,'T'),(3.6,'V'),(4.1,'V2'),(5.3,'P'),(5.9,'P'),(7.3,'V'),(7.8,'V')],dict(V=treo(.24,1.602,-.02,-3),V2=treo(.24,1.602,-.02,-3),T=g(1),P=g(-1)))
def nang_chan_treo(rig): return tap(rig,[(0,'V'),(.5,'V'),(2,'B'),(2.7,'B'),(4.7,'V'),(5.3,'V')],dict(V=treo(.24,1.602,-.02,-3),B=dict(thang=1,cg=(78,1,3,40),cong=(0,-20,0),than=(0,-12,0),vai=(0,1.608,-.10))))
def cham_xa(rig): return tap(rig,[(0,'V'),(.5,'V'),(1.3,'M'),(2.4,'B'),(2.8,'B'),(3.9,'M'),(5,'V'),(5.6,'V')],dict(V=treo(.26,1.602,-.02,-3),M=dict(thang=1,cg=(80,1,4,40),cong=(0,-25,0),than=(0,-20,0),vai=(0,1.618,-.16)),B=dict(thang=1,cg=(103,2,40,30),cong=(0,-44,0),than=(0,-44,0),vai=(0,1.62,-.19),dau=(0,14))))
def front_lever_goi(rig): return tap(rig,[(0,'V'),(.5,'V'),(1.4,'M'),(3,'B'),(5.4,'B'),(7,'M'),(7.8,'V'),(8.2,'V')],dict(V=treo(.23,1.602,-.02,-3),M=dict(thang=1,gap=7,cg=(100,3,125,30),cong=(0,-30,0),than=(0,-15,0),vai=(0,1.608,-.1)),B=dict(thang=1,gap=7,cg=(112,3,132,30),cong=(0,-26,0),than=(0,-74,0),vai=(0,1.690,-.31),nhun=(-8,-6),dau=(0,8))))
def keo_nam(rig,ngua_tay=False):
    Y=.95; z=-.20; A={'thang':'xoay',**ngua(.415),'nam':(.27,Y,z),'kh':(.8,-.6,.5),'nhun':(0,6),**(dict(f=(0,1,-.1),p=(0,-.1,-1)) if ngua_tay else dict(f=(0,1,.1),p=(0,-.1,1)))}
    return tap(rig,lap(1.3,.7,1.9,1),dict(A=A,B={**ngua(.765),'nhun':(-4,-8),'dung':('tay',-1),'nga':14}))
def dip_xa_don(rig):
    A=dict(vai=(0,1.688,.035),than=(0,10,0),thang=1,nam=(.235,1.15,.0),f=(0,-.55,.84),p=(0,-.84,-.55),kh=(.25,.2,-1),nhun=(-7,0),cg=(8,1,0,40),dau=(0,-4)); return tap(rig,lap(1.9,.4,1.4,1),dict(A=A,B=dict(dung=('than',1),vai=(0,1.43,.15),than=(0,34,0),nhun=(4,4),cg=(20,1,0,40),dau=(0,-14))))
def treo_chu_l(rig): return tap(rig,[(0,'V'),(.6,'V'),(2,'B'),(4,'C'),(6,'B'),(7.6,'V'),(8.2,'V')],dict(V=treo(.24,1.602,-.02,-3),B=dict(thang=1,cg=(82,1,2,40),cong=(0,-20,0),than=(0,-10,0),vai=(0,1.608,-.10)),C=dict(thang=1,cg=(80,1,2,40),cong=(0,-20,0),than=(0,-10,0),vai=(0,1.608,-.10))))
# ---- xà kép ----
Y,X=1.1,.27; KEP=dict(nam=(X,Y,0),f=(.5,-.86,0),p=(-.86,-.5,0),kh=(.2,.1,-1))
def chong(y=1.655,**k): return {**dict(thang=1,vai=(0,y,.02),than=(0,3,0),nhun=(-8,0),cg=(2,1,0,42),**KEP),**k}
def chong_xa_kep(rig): return tap(rig,[(0,'T'),(1,'T'),(2,'B'),(6,'B'),(7,'T'),(7.6,'T')],dict(T=chong(1.60,nhun=(16,0),thang=0),B=dict(thang=1,vai=(0,1.665,.02),nhun=(-9,0))))
def dip_xa_kep(rig): return tap(rig,lap(1.9,.4,1.4,1),dict(A=chong(1.662),B=dict(dung=('than',1),vai=(0,1.40,.15),than=(0,26,0),nhun=(5,4),cg=(6,1,10,42),dau=(0,-8))))
def co_goi_xa_kep(rig): return tap(rig,[(0,'A'),(.4,'A'),(1.6,'B'),(2.3,'B'),(3.8,'A'),(4.3,'A')],dict(A=chong(1.662),B=dict(thang=1,cg=(92,3,105,20),cong=(0,-26,0),than=(0,6,0))))
def chu_l_xa_kep(rig): return tap(rig,[(0,'A'),(.5,'A'),(1.4,'M'),(2.4,'B'),(6,'B'),(7.2,'M'),(8,'A'),(8.4,'A')],dict(A=chong(1.662),M=dict(thang=1,cg=(80,3,95,30),cong=(0,-6,0)),B=dict(thang=1,cg=(92,1,0,38),cong=(0,-8,0),than=(0,8,0))))
def hit_xa_kep(rig): return tap(rig,lap(1.4,.6,1.2,1),dict(A=chong(1.665,nhun=(-9,0)),B=dict(thang=1,vai=(0,1.60,.02),nhun=(18,0))))
def nang_chan_xa_kep(rig): return tap(rig,[(0,'A'),(.5,'A'),(1.9,'B'),(2.4,'B'),(4.4,'A'),(4.9,'A')],dict(A=chong(1.662),B=dict(thang=1,cg=(90,1,2,38),cong=(0,-10,0),than=(0,8,0))))
def keo_xa_kep(rig):
    A={'thang':'xoay',**ngua(.50,.74),'kh':(.25,-1,.45),'nhun':(0,8),'f':(0,1,0),'p':(-1,0,0)}; z=A['vai'][2]; A['nam']=(X,Y,z+.13)
    B={**ngua(.80,.74),'nhun':(-4,-8),'f':(0,1,-.15)}; return tap(rig,lap(1.4,.7,2,1),dict(A=A,B=B))
