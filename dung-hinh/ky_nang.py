"""Động tác khó: muscle-up, front lever, back lever, planche, cờ người, trồng chuối tự do. Viết bằng số đo của người mẫu (that=1), trọng tâm nằm ngay trên hoặc ngay dưới chỗ nắm."""
from khoi_dong import *
from animal_flow import _khop
from tap_xa import treo,CHAC,H
from can_bang import phan_than,trong_tam
def can(rig,q,z=0.,truc=2,lan=6):
    """Dời thân theo trục (0 là x, 2 là z) cho trọng tâm rơi đúng vào z, rồi kéo thân cho tay vừa thẳng. Trả về thế mới."""
    phan=phan_than(rig); q=dict(q); d=np.zeros(3)
    for _ in range(lan):
        T,Q,R,P,_o=tap(rig,[(0,'A'),(.16,'A')],dict(A=q),lam=0); G,X=P[-1]; e=trong_tam(phan,G,X)[truc]-z; v=np.array(q['vai'],float); v[truc]-=e; q['vai']=tuple(v)
        if abs(e)<.003: break
    return q
def bao(rig,q):
    G,X=tap(rig,[(0,'A'),(.16,'A')],dict(A=q),lam=0)[3][-1]; c=trong_tam(phan_than(rig),G,X); r=rig.R['L']; return c.round(3),{sd:round(float(np.linalg.norm(X['wrist.'+sd]-X['upperarm01.'+sd])/(r['L1']+r['L2'])),3) for sd in 'LR'}
# ---- lever ----
def _fl(rig,than_,cg,cong=(0,0,0),nhun=(-4,-6),dau=(0,10),**k):
    a=np.radians(-than_); q=dict(that=1,thang=1,treo_thang=9,nam=(.23,H,0),than=(0,than_,0),cong=cong,nhun=nhun,dau=dau,cg=cg,kh=(1,-.6,.3),f=(0,1,.22+.62*np.sin(a)),p=(0,-.22-.62*np.sin(a),1),vai=(0,H-.56,-.30*np.sin(a)-.01),**k); return can(rig,q)
def _treo_kn(rig): return dict(that=1,thang=1,treo_thang=9,nam=(.23,H,0),vai=(0,1.60,-.02),than=(0,0,0),kh=(.4,-1,.3),cg=(3,1,3,45),nhun=(-3,0),dau=(0,-3),f=(0,1,.22),p=(0,-.22,1))
def front_lever(rig):
    V=_treo_kn(rig); G=_fl(rig,-60,(104,3,118,30),(0,-24,0)); I=_fl(rig,-26,(62,3,72,36),(0,-12,0)); M=_fl(rig,-82,(96,3,104,30),(0,-14,0)); B=_fl(rig,-89,(1,1,1,42),(0,-2,0)); C={**B}
    return tap(rig,nhip((0,'V'),(.5,'V'),(.75,'I'),(.85,'G'),(.9,'M'),(1.4,'B'),(2.6,'C'),(1.3,'M'),(.9,'G'),(.7,'I'),(.8,'V'),(.4,'V')),dict(V=V,I=I,G=G,M=M,B=B,C=C))
def front_lever_mot_chan(rig):
    V=_treo_kn(rig); G=_fl(rig,-60,(104,3,118,30),(0,-24,0)); I=_fl(rig,-26,(62,3,72,36),(0,-12,0)); M=_fl(rig,-82,(96,3,104,30),(0,-14,0)); q=dict(cgL=(2,1,1,42),cgR=(98,2,112,30))
    def g(doi_): B=_fl(rig,-87,(0,)*4,(0,-6,0)); B.pop('cg'); B.update(cgL=(3,1,1,42),cgR=(94,3,108,30)); B=can(rig,B); return {**B,'cgL':B['cgR'],'cgR':B['cgL']} if doi_ else B
    for q in (V,I,G,M): c=q.pop('cg'); q['cgL']=q['cgR']=c
    B,D=g(0),g(1); return tap(rig,nhip((0,'V'),(.5,'V'),(.75,'I'),(.85,'G'),(.9,'M'),(1.2,'B'),(1.8,'B'),(1.2,'M'),(1.2,'D'),(1.8,'D'),(1.2,'M'),(.9,'G'),(.7,'I'),(.8,'V'),(.4,'V')),dict(V=V,I=I,G=G,M=M,B=B,D=D))

def _bl(rig,than_,cg,cong=(0,0,0),nhun=(0,-10),dau=(0,-8),**k):
    """Treo với tay ở sau lưng. than_ từ -180 (treo ngược) tới -270 (nằm sấp ngang)."""
    a=np.radians(-180-than_); s=np.sin(a); q=dict(that=1,xoay_tron=1,thang=1,treo_thang=9,nam=(.23,H,0),than=(0,than_,0),cong=cong,nhun=nhun,dau=dau,cg=cg,kh=(1,.3,.2),f=(0,1,.1-.75*s),p=(0,-.1+.75*s,1),vai=(0,H-.56,.02+.40*s),**k); return can(rig,q)
def back_lever(rig):
    N=_bl(rig,-182,(2,1,1,42)); I=_bl(rig,-206,(14,2,12,42)); B=_bl(rig,-270,(-2,1,1,42),(0,2,0)); M=_bl(rig,-235,(20,2,20,42))
    return tap(rig,nhip((0,'N'),(.6,'N'),(.8,'I'),(.8,'M'),(1.4,'B'),(2.6,'B'),(1.4,'M'),(.75,'I'),(.75,'N'),(.5,'N')),dict(I=I,N=N,M=M,B=B))
def back_lever_goi(rig):
    N=_bl(rig,-182,(100,3,120,30),(0,-20,0)); I=_bl(rig,-203,(100,3,120,30),(0,-20,0)); M=_bl(rig,-225,(100,3,120,30),(0,-20,0)); B=_bl(rig,-262,(98,3,122,30),(0,-16,0))
    return tap(rig,nhip((0,'N'),(.6,'N'),(.75,'I'),(.75,'M'),(1.4,'B'),(2.6,'B'),(1.4,'M'),(.75,'I'),(.75,'N'),(.5,'N')),dict(I=I,N=N,M=M,B=B))
# ---- chống tay ----
def dong(rig,q):
    """Ghi lại chỗ đứng sau khi tay đã duỗi thẳng và đổi chân sang vị trí trong không gian, để ghép được với thế chân tì sàn."""
    q=dict(q); g=lambda q:tap(rig,[(0,'A'),(.16,'A')],dict(A=q),lam=0)[3][-1][1]['root']
    if q.get('thang'): d=g(q); q.pop('thang'); q['vai']=tuple(np.array(q['vai'],float)+d-g(q))
    for sd in 'LR':
        c=q.pop('cg'+sd,None) or q.get('cg')
        if c: q=co_chan(rig,q,sd,*c)
    q.pop('cg',None); return q
XOE=dict(f=(.62,0,-.78),p=(0,-1,0),hinh='mo',kh=(.6,.1,-1))   # bàn tay xoay ra ngoài và hơi về sau, cổ tay đỡ gập khi vai đổ tới trước
def _pl(rig,cg,than_=90,cong=(0,0,0),nhun=(-2,16),x=.25,dau=-14,**k):
    q=dict(that=1,xoay_tron=1,thang=1,co=(x,.05,0),vai=(0,.48,.32),than=(0,than_,0),cong=cong,nhun=nhun,dau=(0,dau),cg=cg,**XOE,**k); return dong(rig,can(rig,q))
def _ngoi(rig,z=-.36,pt=56,vai=(0,.545,.03),than_=92):
    """Ngồi xổm trên mũi chân, hai tay chống trước mặt, vai trên cổ tay."""
    L,R=hai(chan(rig,.055,z,0,pt)); return dict(that=1,xoay_tron=1,co=(.25,.05,0),vai=vai,than=(0,than_,0),cong=(0,-34,0),nhun=(0,10),dau=(0,-18),cdL=L,cdR=R,goi=(.0,-.2,1),**XOE)
def _gon(rig): return _pl(rig,(108,-3,138,24),93,(0,-30,0))
def planche_goi(rig):
    S=_ngoi(rig); N=_ngoi(rig,-.36,68,(0,.51,.17),92); B=_gon(rig); C={**B,'dau':(0,-16)}
    return tap(rig,nhip((0,'S'),(.6,'S'),(1.2,'N'),(.9,'B'),(2.8,'C'),(1,'N'),(1.1,'S'),(.4,'S')),dict(S=S,N=N,B=B,C=C))
def planche_mo_chan(rig):
    S=_ngoi(rig); N=_ngoi(rig,-.36,68,(0,.51,.17),92); G=_gon(rig); M=_pl(rig,(72,4,112,38),92,(0,-14,0)); B=_pl(rig,(2,37,1,42),90)
    return tap(rig,nhip((0,'S'),(.5,'S'),(1.1,'N'),(.9,'G'),(.7,'G'),(1.1,'M'),(1.1,'B'),(2.4,'B'),(1,'M'),(1,'G'),(1,'N'),(1,'S'),(.4,'S')),dict(S=S,N=N,G=G,M=M,B=B))
def planche(rig):
    S=_ngoi(rig); N=_ngoi(rig,-.36,68,(0,.51,.17),92); G=_gon(rig); M=_pl(rig,(72,2,112,38),92,(0,-14,0)); B=_pl(rig,(-1,1,1,42),90)
    return tap(rig,nhip((0,'S'),(.5,'S'),(1.1,'N'),(.9,'G'),(.7,'G'),(1.1,'M'),(1.2,'B'),(2.4,'B'),(1.1,'M'),(1,'G'),(1,'N'),(1,'S'),(.4,'S')),dict(S=S,N=N,G=G,M=M,B=B))
def trong_chuoi_tu_do(rig):
    """Từ chữ V ngược đá từng chân lên, giữ thăng bằng trên hai tay, hạ từng chân xuống."""
    T=dict(that=1,xoay_tron=1,co=(.20,.05,0),f=(.10,0,1),p=(0,-1,0),hinh='mo',kh=(.7,.1,-.6),nhun=(20,0))
    def san(z,pt,vai,than_,cong=0): L,R=hai(chan(rig,.09,z,3,pt)); return dict(vai=vai,than=(0,than_,0),cong=(0,cong,0),dau=(0,6),cdL=L,cdR=R,goi=(.05,0,1),**T)
    A=san(-.80,48,(0,.555,-.15),126); S=san(-.60,68,(0,.595,-.075),135); G=san(-.70,58,(0,.575,-.11),132); G=co_chan(rig,G,'L',56,2,6,30); S=co_chan(rig,S,'L',-6,2,4,40)
    def ng(than_,l,r,cong=0,z=.035): q=dict(thang=1,vai=(0,.57,0),than=(0,than_,0),cong=(0,cong,0),dau=(0,4),cgL=l,cgR=r,**T); return dong(rig,can(rig,q,z))
    K=ng(156,(-12,2,4,42),(80,2,4,30),0,.0); M=ng(170,(-14,2,6,42),(62,2,10,42),0,.02); N=ng(176,(-14,2,4,42),(26,2,4,42),0,.03); B=ng(180,(-2,1,0,42),(-2,1,0,42),0,.035); C=ng(180.5,(-1,1,0,42),(-1,1,0,42),0,.045)
    return tap(rig,nhip((0,'A'),(.6,'A'),(.75,'G'),(.6,'S'),(.45,'K'),(.6,'M'),(.8,'N'),(.9,'B'),(1.2,'C'),(1.2,'B'),(1.2,'C'),(1,'N'),(.8,'M'),(.65,'K'),(.6,'S'),(.75,'G'),(.85,'A'),(.8,'A')),dict(K=K,A=A,G=G,S=S,M=M,N=N,B=B,C=C))
# ---- cờ người ----
GIONG=dict(tren=1.72,duoi=.57)   # hai thanh ngang để nắm
def _co(rig,nga,cg,cong=(0,0,0),X=.47,**k):
    """Đầu về phía -x, ngực nhìn +z, tay trái nắm thanh trên, tay phải chống thanh dưới. nga: chân cao hơn vai bao nhiêu độ."""
    a=np.radians(nga); t=than((-np.cos(a),-np.sin(a),0),(0,0,1)); m=(GIONG['tren']+GIONG['duoi'])/2
    q=dict(that=1,xoay_tron=1,than=t,cong=cong,nhun=(16,0),dau=(0,0),namL=(0,GIONG['tren'],0),namR=(0,GIONG['duoi'],0),khL=(.2,.2,-1),khR=(.2,-.2,-1),fL=(-.75,.66,0),fR=(-.75,-.66,0),pL=(-.66,-.75,0),pR=(.66,-.75,0),hinh='nam_xa',vai=(X,m,0),**k)
    return {**q,'cgL':cg[0],'cgR':cg[1]}
def _hai_tay(rig,q,gap=6):
    """Dời thân trong mặt phẳng đứng tới chỗ cả hai khuỷu cùng duỗi, vì hai tay nắm hai thanh khác nhau."""
    q=dict(q); r=rig.R['L']; D=np.sqrt(r['L1']**2+r['L2']**2+2*r['L1']*r['L2']*np.cos(np.radians(gap)))
    for _ in range(5):
        X=tap(rig,[(0,'A'),(.16,'A')],dict(A=q),lam=0)[3][-1][1]
        v=np.array(q['vai'],float)
        for _ in range(6):
            J,e=[],[]
            for sd in 'LR': d=X['upperarm01.'+sd]+(v-np.array(q['vai'],float))-X['wrist.'+sd]; n=np.linalg.norm(d); J.append(d[:2]/n); e.append(D-n)
            v[:2]+=np.linalg.lstsq(np.array(J),np.array(e),rcond=None)[0]
        q['vai']=tuple(v)
    return q
def _co_san(rig,nga=-48,pt=30):
    """Đứng nghiêng cạnh thang, hai chân còn chạm sàn, hai tay đã nắm chắc."""
    q=_co(rig,nga,((0,)*4,)*2); q.pop('cgL'); q.pop('cgR'); q=_hai_tay(rig,{**q,'cg':(0,0,0,0)}); q.pop('cg'); return {**q,'cong':(0,0,8),'cdL':chan(rig,1.12,.06,0,pt),'cdR':chan(rig,.99,-.05,0,pt),'goiL':(.2,0,1),'goiR':(.2,0,1)}
def _co_bay(rig,nga,l,r=None,cong=(0,0,0)): return dong(rig,_hai_tay(rig,_co(rig,nga,(l,r or l),cong)))
def co_nguoi_goi(rig):
    S=_co_san(rig); I=_co_bay(rig,-32,(46,4,62,30),cong=(0,-6,0)); G=_co_bay(rig,-14,(80,4,110,30),cong=(0,-10,0)); B=_co_bay(rig,0,(92,3,112,34),cong=(0,-16,0))
    return tap(rig,nhip((0,'S'),(.7,'S'),(.6,'I'),(.5,'G'),(.9,'B'),(2.8,'B'),(.9,'G'),(.6,'I'),(.6,'S'),(.5,'S')),dict(I=I,S=S,G=G,B=B))
def co_nguoi(rig):
    S=_co_san(rig); I=_co_bay(rig,-32,(46,4,62,30),cong=(0,-6,0)); G=_co_bay(rig,-14,(80,4,110,30),cong=(0,-10,0)); T=_co_bay(rig,0,(92,3,112,34),cong=(0,-16,0)); M=_co_bay(rig,2,(40,3,58,40),cong=(0,-6,0)); B=_co_bay(rig,0,(0,-1,1,42))
    return tap(rig,nhip((0,'S'),(.6,'S'),(.6,'I'),(.5,'G'),(.8,'T'),(.5,'T'),(.9,'M'),(.9,'B'),(2.4,'B'),(.9,'M'),(.9,'T'),(.8,'G'),(.6,'I'),(.6,'S'),(.4,'S')),dict(I=I,S=S,G=G,T=T,M=M,B=B))
# ---- muscle-up ----
def _tay_xa(do): a=np.radians(do); return dict(f=(0,np.sin(a),np.cos(a)),p=(0,-np.cos(a),np.sin(a)))
def muscle_up_xa(rig):
    n=dict(that=1,nam=(.23,H,0)); g=lambda y,z,ng,do,kh,cg,nh=(-6,0),c=0,d=-4:dict(**n,vai=(0,H+y,z),than=(0,ng,0),cong=(0,c,0),nhun=nh,dau=(0,d),kh=kh,cg=cg,**_tay_xa(do))
    V=dict(**n,thang=1,vai=(0,1.60,-.02),than=(0,0,0),cong=(0,0,0),nhun=(-3,0),dau=(0,-3),kh=(.4,-1,.3),cg=(3,1,2,45),**_tay_xa(78))
    W={**V,'vai':(0,1.61,-.12),'than':(0,-10,0),'cg':(24,1,2,45),**_tay_xa(74)}
    P=g(-.10,-.24,-14,52,(.35,-1,0),(26,1,2,45),(-8,0)); Q=g(.10,-.21,8,28,(.6,-.7,-.5),(32,1,4,45)); R_=g(.24,-.03,38,-4,(.7,.1,-1),(34,1,4,45),(0,2),0,-14); D=g(.30,.13,34,-26,(.3,.2,-1),(20,1,2,42),(2,3),0,-12)
    U_=dict(**n,thang=1,vai=(0,H+.55,.04),than=(0,8,0),cong=(0,0,0),nhun=(-7,0),dau=(0,-4),kh=(.25,.2,-1),cg=(6,1,0,42),**_tay_xa(-34))
    return tap(rig,nhip((0,'V'),(.5,'V'),(.8,'W'),(1,'P'),(.55,'Q'),(.6,'R'),(.6,'D'),(1.1,'U'),(1.1,'U'),(1.2,'D'),(.9,'R'),(.8,'Q'),(.9,'P'),(1.2,'V'),(.5,'V')),dict(V=V,W=W,P=P,Q=Q,R=R_,D=D,U=U_))
def muscle_up_vong(rig):
    """Vòng đứng gần như yên, tay lăn từ dưới lên trên vòng, khuỷu luôn sát người."""
    Yv=2.2
    def f_(do,ra=0): a,b=np.radians(do),np.radians(ra); return dict(f=(np.sin(b)*np.cos(a)*0+np.sin(b),np.sin(a)*np.cos(b),np.cos(a)*np.cos(b)),p=(-1,0,0))
    g=lambda y,z,ng,do,kh,cg,x=.17,zv=0,nh=(-6,0),d=-4,ra=0:dict(that=1,vai=(0,Yv+y,z),nam=(x,Yv,zv),than=(0,ng,0),cong=(0,0,0),nhun=nh,dau=(0,d),kh=kh,cg=cg,**f_(do,ra))
    V=dict(that=1,thang=1,gap=14,vai=(0,1.66,-.02),nam=(.17,Yv,0),than=(0,0,0),cong=(0,0,0),nhun=(-2,0),dau=(0,-3),kh=(.2,-1,.4),cg=(3,1,2,45),**f_(88))
    W={**V,'vai':(0,1.67,-.10),'than':(0,-10,0),'cg':(26,1,2,45),**f_(82)}
    I=g(-.33,-.16,-15,95,(.3,-1,.1),(30,1,2,45),.17,0,(-3,0)); P=g(-.12,-.20,-20,62,(.1,-1,.0),(34,1,2,45)); Q=g(.08,-.17,2,24,(.25,-.75,-.6),(38,1,4,45),.17,.0); R_=g(.21,.03,32,-22,(.2,.0,-1),(38,1,4,45),.20,.0,(0,2),-12); D=g(.31,.16,28,-52,(.2,.1,-1),(18,1,4,42),.235,.0,(3,3),-8)
    U_=dict(that=1,thang=1,vai=(0,Yv+.55,.02),nam=(.265,Yv,.02),than=(0,4,0),cong=(0,0,0),nhun=(-7,0),dau=(0,-3),kh=(.25,.1,-1),cg=(4,1,0,42),f=(.6,-.8,0),p=(-.8,-.6,0))
    return tap(rig,nhip((0,'V'),(.5,'V'),(.8,'W'),(.6,'I'),(.6,'P'),(.6,'Q'),(.65,'R'),(.6,'D'),(1.2,'U'),(1.1,'U'),(1.2,'D'),(.9,'R'),(.8,'Q'),(.9,'P'),(.6,'I'),(.6,'W'),(.8,'V'),(.5,'V')),dict(I=I,V=V,W=W,P=P,Q=Q,R=R_,D=D,U=U_),dc='vong')
