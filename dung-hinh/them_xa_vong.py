"""Bài thêm với xà, xà kép, rings và tạ: giữ cằm trên xà, kéo xà đi ngang, gạt chân, lộn người, đánh lăng, chữ L trên vòng, kéo vòng lệch, đẩy vai xoay tạ."""
from ky_nang import *
from ky_nang import _treo_kn,_fl,_bl
from tap_xa import keo_rong,chong,XA_SAP
from tap_vong import nam_vong
from tap_ta import NUA,DAU
V_=CHAC
def treo_gap_tay(rig):
    """Kéo lên cằm qua xà, giữ yên rồi hạ chậm."""
    B=dict(vai=(0,2.05,-.14),than=(0,-13,0),nhun=(-8,0),cg=(9,1,5,45),kh=(.6,-1,0)); C={**B,'vai':(0,2.045,-.145)}
    return tap(rig,[(0,'A'),(.5,'A'),(1.1,'V'),(2.3,'B'),(4,'C'),(5.8,'B'),(7.8,'V'),(8.4,'A'),(8.8,'A')],dict(A=treo(.28,1.60),V=V_,B=B,C=C))
def keo_qua_lai(rig):
    """Cằm ở trên xà suốt, dịch người từ tay này sang tay kia."""
    g=lambda s:dict(vai=(s*.215,2.06,-.12),than=(0,-11,-s*5),nhun=(-6,0),cg=(8,1,5,45),kh=(.7,-1,0),**{('fR' if s>0 else 'fL'):(-s*.8,.6,.1),('fL' if s>0 else 'fR'):(0,1,.1),('pR' if s>0 else 'pL'):(0,-.1,1),('pL' if s>0 else 'pR'):(0,-.1,1)}); V=dict(thang=1,vai=(0,1.664,-.02),nhun=(-3,0))
    C=dict(vai=(0,2.06,-.13),than=(0,-13,0),nhun=(-7,0),cg=(9,1,5,45),kh=(1,-1,-.05)); T,P=g(1),g(-1)
    return tap(rig,[(0,'A'),(.5,'A'),(1.1,'V'),(2.5,'C'),(3.4,'T'),(3.9,'T'),(4.8,'C'),(5.7,'P'),(6.2,'P'),(7.1,'C'),(8.8,'V'),(9.4,'A'),(9.8,'A')],dict(A={**treo(.44,1.665,kh=(1,-1,.2)),'fL':(.05,1,.22),'fR':(-.05,1,.22),'pL':(0,-.22,1),'pR':(0,-.22,1)},V=V,C=C,T=T,P=P))
def gat_nuoc(rig):
    """Treo, chân nâng cao, xoay hông đưa hai chân sang từng bên."""
    nga,gap=-52,(100,-2,6,40); G0=euler(0,nga,0); nh=dict(nhun=(-5,-4),dau=(0,8))
    def g(s,lac=4,van=44):
        """Cả thân lăn quanh trục trước sau `lac` độ, hông vặn thêm `van` độ so với ngực."""
        n=rot([0,0,1],-s*lac)@G0; q=dict(that=1,xoay_tron=1,thang=1,treo_thang=12,nam=(.25,H,0),than=tuple(ve_goc(n)),cong=(s*van,-20,0),cg=gap,kh=(1,-.6,.3),f=(0,1,.6),p=(0,-.6,1),vai=(0,H-.53,-.27),**nh); return can(rig,can(rig,q),0,0)
    V={**_treo_kn(rig),'xoay_tron':1,'nam':(.25,H,0)}; I=can(rig,dict(that=1,thang=1,treo_thang=9,nam=(.25,H,0),than=(0,-24,0),cong=(0,-14,0),cg=(56,1,4,42),kh=(1,-.7,.3),f=(0,1,.4),p=(0,-.4,1),vai=(0,H-.55,-.15),**nh)); M,T,P=g(0),g(1),g(-1)
    return tap(rig,nhip((0,'V'),(.5,'V'),(.9,'I'),(.9,'M'),(.3,'M'),(1.1,'T'),(.3,'T'),(1.1,'M'),(1.1,'P'),(.3,'P'),(1.1,'M'),(1,'I'),(1,'V'),(.5,'V')),dict(V=V,I=I,M=M,T=T,P=P))
def lon_nguoi(rig):
    """Từ thế treo co gối lộn ra sau, đưa chân qua giữa hai tay, hạ tới khi vai căng rồi đi ngược về."""
    K=(108,3,122,30); V={**_treo_kn(rig),'xoay_tron':1}; I=_fl(rig,-26,(62,3,72,36),(0,-12,0)); G=_fl(rig,-70,K,(0,-24,0)); H1=_fl(rig,-118,K,(0,-26,0)); N=_bl(rig,-176,K,(0,-26,0)); M=_bl(rig,-222,K,(0,-22,0)); B=_bl(rig,-262,(84,3,104,30),(0,-14,0)); C=_bl(rig,-284,(40,3,60,36),(0,-6,0))
    return tap(rig,nhip((0,'V'),(.5,'V'),(.8,'I'),(.9,'G'),(.9,'H'),(1,'N'),(.9,'M'),(.9,'B'),(.9,'C'),(.9,'C'),(1,'B'),(.9,'M'),(.9,'N'),(1,'H'),(.9,'G'),(.9,'I'),(.9,'V'),(.5,'V')),dict(V=V,I=I,G=G,H=H1,N=N,M=M,B=B,C=C))
def danh_lang(rig):
    """Chống thẳng tay trên xà kép, cả người đung đưa quanh khớp vai."""
    F=dict(thang=1,vai=(0,1.64,-.06),than=(0,-24,0),cong=(0,-10,0),cg=(16,1,0,42),dau=(0,8)); K=dict(thang=1,vai=(0,1.64,.11),than=(0,34,0),cong=(0,6,0),cg=(-6,1,2,42),dau=(0,-16)); M=chong(1.662)
    f=dict(thang=1,vai=(0,1.655,-.01),than=(0,-9,0),cong=(0,-5,0),cg=(8,1,0,42)); k=dict(thang=1,vai=(0,1.655,.05),than=(0,14,0),cong=(0,2,0),cg=(-2,1,1,42),dau=(0,-8))
    return tap(rig,nhip((0,'M'),(.5,'M'),(.55,'f'),(.5,'M1'),(.5,'k'),(.55,'M2'),(.55,'F'),(.62,'M3'),(.62,'K'),(.62,'M4'),(.62,'F'),(.62,'M5'),(.62,'K'),(.62,'M6'),(.5,'f'),(.55,'M'),(.5,'M')),dict(M=M,F=F,K=K,f=f,k=k,**{f'M{i}':M for i in range(1,7)}),lam=1.2)
def chu_l_vong(rig):
    A=dict(thang=1,vai=(0,1.66,.02),than=(0,4,0),nam=(.265,1.12,.02),kh=(.25,.1,-1),nhun=(-7,0),cg=(3,1,0,42),**nam_vong(2)); N=dict(nam=(.285,1.12,.05),nhun=(-9,-3),**nam_vong(40))
    return tap(rig,[(0,'A'),(.5,'A'),(1.5,'M'),(2.6,'B'),(5.4,'B'),(6.6,'M'),(7.6,'A'),(8,'A')],dict(A=A,M=dict(thang=1,cg=(82,2,96,30),cong=(0,-8,0),than=(0,5,0),**N),B=dict(thang=1,cg=(92,1,1,38),cong=(0,-8,0),than=(0,7,0),**N)),dc='vong')
def cheo_vong_lech(rig):
    """Kéo về một bên, tay kia duỗi thẳng sang ngang."""
    N=dict(f=(0,1,0),p=(-1,0,0)); A={'thang':'xoay',**ngua(.46,.70),'kh':(.3,-1,.3),'nhun':(0,8),**N}; z=A['vai'][2]; A['nam']=(.18,1.02,z+.02)
    def g(s):
        B=ngua(.80,.70); v=B['vai']; a,b=('L','R') if s>0 else ('R','L'); return {**B,'nhun':(-3,-4),'vai':(s*.05,v[1],v[2]),'nam'+a:(s*.25,1.0,v[2]+.10),'nam'+b:(-s*.63,1.06,v[2]+.17),'f'+b:(-s*.9,.42,.2),'p'+b:(-s*.1,-.4,.9),'kh'+a:(s*.35,-1,-.1),'kh'+b:(-s*.5,-1,-.1),'f'+a:(0,1,0),'p'+a:(-s,0,0)}
    return tap(rig,[(0,'A'),(.4,'A'),(1.9,'T'),(2.5,'T'),(4.1,'A'),(4.6,'A2'),(6.1,'P'),(6.7,'P'),(8.3,'A'),(8.7,'A')],dict(A=rieng({**A,'namL':A['nam'],'namR':(-A['nam'][0],*A['nam'][1:])}),A2={},T=g(1),P=g(-1)),dc='vong')
def day_xoay(rig):
    """Đẩy vai kiểu Arnold: dưới lòng bàn tay quay vào người, trên quay ra trước."""
    A=dict(tv=(-.02,-.02,.22),kh=(.25,-1,.25),f=(0,1,0),p=(0,0,-1)); M=dict(tv=(.10,.10,.17),kh=(.7,-1.1,.4),f=(0,1,0),p=(-1,0,0),nhun=(3,0)); N={**NUA,'f':(0,1,0),'p':(-.5,0,.86)}; B={**DAU,'f':(0,1,0),'p':(0,0,1)}
    return tap(rig,[(0,'A'),(.5,'A'),(1.1,'M'),(1.6,'N'),(2.1,'B'),(2.6,'B'),(3.3,'N'),(4,'M'),(4.8,'A'),(5.3,'A')],dict(A={**dung(.14),**A},M=M,N=N,B=B),dc='ta')
