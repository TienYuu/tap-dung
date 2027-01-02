"""Bài tay không thêm: biến thể chống đẩy, trồng chuối đẩy vai, plank lên xuống, bụng, đùi trước, mông, lưng, bật sang bên."""
from ky_nang import *
from tap_bu import _huong
from gian_co import tay_dat
from animal_flow import _khop,rieng,tay_nguc
from tap_tay_khong import _day,GHE
from tap_tay_khong import SAN as SAN_
def _tay_vua(rig,q,sd='LR',gap=8,lan=5):
    """Dời vai cho khuỷu của tay đang chống (sd) chỉ còn gập `gap` độ."""
    q=dict(q); r=rig.R['L']; D=np.sqrt(r['L1']**2+r['L2']**2+2*r['L1']*r['L2']*np.cos(np.radians(gap)))
    for _ in range(lan):
        X=tap(rig,[(0,'A'),(.16,'A')],dict(A=q),lam=0)[3][-1][1]; d=np.mean([(lambda v:v/np.linalg.norm(v)*(D-np.linalg.norm(v)))(X['upperarm01.'+s]-np.array(q['co'+s],float)) for s in sd],0); q['vai']=tuple(np.array(q['vai'],float)+d)
    return q
# ---- chống đẩy ----
def chong_day_vo_tay(rig):
    """Đẩy bật người lên, vỗ tay dưới ngực, khuỷu gập đón sàn."""
    n,d=_day(rig,van(rig,.55,54),van(rig,.20,74),.30); A,B=d['A'],d['B']; z=A['co'][2]
    V={**van(rig,.60,56),'nhun':(0,8)}; J={**van(rig,.665,54),'nhun':(0,8),'co':(.17,.30,z+.05),'f':(-.30,-.35,.9),'p':(-.55,-.75,-.3)}; C={**J,**van(rig,.675,54),'co':(.045,.36,z+.06),'f':(-.25,-.10,1),'p':(-1,0,-.25),'kh':(1,.2,-.6)}; D={**van(rig,.50,58),'nhun':(0,6)}
    return tap(rig,nhip((0,'A'),(.5,'A'),(1.3,'B'),(.12,'B2'),(.28,'V'),(.13,'J'),(.13,'C'),(.13,'J2'),(.15,'V2'),(.2,'D'),(.5,'B3'),(.12,'B4'),(.28,'V'),(.13,'J'),(.13,'C'),(.13,'J2'),(.15,'V2'),(.22,'D'),(.7,'A'),(.5,'A')),dict(A=A,B=B,B2={k:v for k,v in B.items() if k!='dung'},B3={k:v for k,v in B.items() if k!='dung'},B4={k:v for k,v in B.items() if k!='dung'},V=V,V2=V,J=J,J2=J,C=C,D=D),lam=.55)
def chong_day_mot_tay(rig):
    """Chân mở rộng, tay phải áp bên đùi, cả người thẳng khi hạ bằng tay trái."""
    def g(y,pt,**k):
        q=van(rig,y,pt); c=mui_chan(rig,pt,-.78); q.pop('tua'); q.pop('cg'); q.update(vai=(.01,*q['vai'][1:]),cdL=(.30,*c,0,pt,0),cdR=(-.30,*c,0,pt,0),goi=(.1,-.3,1),**k); h=tay_nguc(rig,q,'R',(.06,-.46,-.03),(.4,.1,-1),0); return {**q,'tvR':(-.06,-.46,-.03),**{x:h[x] for x in ('khR','fR','pR')}}
    A={'thang':1,'thang_ben':'L',**g(.55,54),'khL':(.55,.1,-1),'fL':(.05,0,1),'pL':(0,-1,0),'hinhL':'mo','nhun':(0,6),'dau':(0,-6),'hinhR':'mo'}; A['coL']=(.205,.05,A['vai'][2]-.06)
    return tap(rig,lap(2.2,.4,1.6,1),dict(A=A,B=g(.235,72,dung=('tay',1,'L'),nhun=(0,-2))))
def chong_day_xoay(rig):
    """Chống đẩy, lên hết thì xoay cả người, đưa một tay lên trần."""
    z0=-.78; A0,B0=van(rig,.565,56,z0),van(rig,.185,74,z0); z=A0['vai'][2]-.03
    def ch(pt,x=.13): c=mui_chan(rig,pt,z0); return dict(cdL=(x,*c,3,pt,0),cdR=(-x,*c,-3,pt,0),goiL=(.05,-.3,1),goiR=(-.05,-.3,1))
    H=dict(that=1,xoay_tron=1,hinh='mo',cong=(0,0,0),khL=(.7,.1,-1),khR=(-.7,.1,-1),fL=(.08,0,1),fR=(-.08,0,1),pL=(0,-1,0),pR=(0,-1,0),coL=(.27,.05,z),coR=(-.27,.05,z)); g=lambda q,pt,**k:dict(H,vai=q['vai'],than=q['than'],**ch(pt),**k)
    A=g(A0,56,nhun=(0,8),dau=(0,-6)); B=g(B0,74,nhun=(0,-4),dau=(0,-6),dung=('than',1))
    c=np.array(mui_chan(rig,56,z0))
    def t(a,tren,co,kh):
        """Xoay người a độ về bên trái, tay phải chống. tren: cổ chân trái cao hơn bao nhiêu."""
        r=np.radians(a); n=np.array([np.sin(r),-np.cos(r),0]); k=np.sin(r); v=np.array([-.27+.165*np.cos(r),.545+.165*k,z]); goc=np.array([-.02,.075+.06*k,c[1]]); d=U3(v-goc); q=dict(H,vai=tuple(v),than=than(d,n),nhun=(0,2),dau=(0,-3)); q=_tay_vua(rig,{**q,**ch(56)},'R',7); R_=euler(*q['than'])
        for sd,x,y,zz in (('L',.10*(1-k)+.02,.066+.075*k,c[1]+.15*k),('R',-.10*(1-k)-.03*k,.080-.022*max(0,k*3-2),c[1]+.04*k)):
            h=_khop(rig,q,sd)[1]; w=1-k; m=U3(np.array([k*1.0,-w*.6,w*.8])); a_=np.array([x,y*k+c[0]*w+.1*k*w,zz]); L=.998*rig.leg; u=U3(a_-h); q['cd'+sd]=(*(a_),*_huong(h-a_,m)); q['goi'+sd]=tuple(R_[:,2])
        return tay_khong(rig,q,'L',co(q),kh,0)
    M=t(38,0,lambda q:tuple(np.array(q['vai'])+[.30,-.30,.16]),(.8,-.5,-.5)); T=t(84,0,lambda q:tuple(_khop(rig,q,'L')[2]+[.03,.505,.0]),(.1,-.2,-1)); M2,T2=doi(M),doi(T); K=dict(A,coL=(.27,.14,z+.03),fL=(.05,-.55,.8),pL=(0,-.8,-.55)); K2=doi(K)
    return tap(rig,nhip((0,'A'),(.4,'A'),(1.5,'B'),(.3,'B'),(1.2,'A2'),(.7,'M'),(.8,'T'),(.7,'T'),(.8,'M'),(.5,'K'),(.25,'A'),(.3,'A'),(1.5,'B'),(.3,'B'),(1.2,'A2'),(.7,'N'),(.8,'P'),(.7,'P'),(.8,'N'),(.5,'K2'),(.25,'A'),(.3,'A')),dict(A=A,A2=A,B=B,M=M,T=T,N=M2,P=T2,K=K,K2=K2))
def chong_day_pike_ghe(rig):
    """Như chống đẩy chữ V ngược, chân để trên ghế."""
    Z=-.80; g=lambda y,z,p:dict(that=1,vai=(0,y,z),than=(0,p,0)); c=lambda pt:(.09,*mui_chan(rig,pt,Z,GHE),3,pt)
    A={'thang':1,**g(.55,.10,160),'cd':c(52),'co':(.27,.05,.15),'kh':(.8,.2,-1),'dau':(0,8),'nhun':(16,0),**SAN_}
    return tap(rig,[(0,'A'),(.5,'A'),(1.5,'M'),(2.5,'B'),(3,'B'),(3.75,'M'),(4.5,'A'),(5,'A')],dict(A=A,M={**g(.41,.22,156),'cd':c(60),'nhun':(9,0),'dau':(0,4)},B={**g(.27,.34,148),'cd':c(68),'nhun':(2,0),'dau':(0,0),'dung':('than',1)}))
def chong_day_trong_chuoi(rig):
    """Trồng chuối dựa tường, hạ đầu ra trước hai bàn tay rồi đẩy lên."""
    # lưng quay về tường: ngón tay và đầu hướng về tường, khuỷu chếch ra phía bụng
    K=dict(f=(.10,0,-1),p=(0,-1,0),hinh='mo',kh=(-.65,.1,.85)); A=dict(K,thang=1,gap=9,vai=(0,.527,.06),than=(0,-4.2,180),cong=(0,4,0),dau=(0,-8),nhun=(13,0),co=(-.23,.05,.13),cg=(-4,0,0,32)); M=dict(vai=(0,.42,-.01),than=(0,-1.6,180),cong=(0,4,0),nhun=(10,0),dau=(0,-4)); B=dict(vai=(0,.315,-.065),than=(0,1,180),cong=(0,4,0),nhun=(4,0),dau=(0,0),cg=(-4,0,0,32))
    return tap(rig,[(0,'A'),(.6,'A'),(1.6,'M'),(2.6,'B'),(3,'B'),(3.8,'M'),(4.7,'A'),(5.2,'A')],dict(A=A,M=M,B=B))
# ---- bụng ----
def len_xuong_khuyu(rig):
    """Từ tấm ván tay thẳng hạ từng khuỷu xuống, rồi chống từng tay lên. Lần sau đổi tay dẫn."""
    z0=-.78; a,b=van(rig,.580,56,z0),van(rig,.330,64,z0); z=a['vai'][2]+.02; K=dict(khL=(.3,.1,-1),khR=(-.3,.1,-1),fL=(.05,0,1),fR=(-.05,0,1),pL=(0,-1,0),pR=(0,-1,0),hinh='mo',nhun=(0,6),dau=(0,-8)); zk=b['vai'][2]+.245
    cao=lambda sd:{'co'+sd:((1 if sd=='L' else -1)*.18,.05,z)}; thap=lambda sd:{'co'+sd:((1 if sd=='L' else -1)*.17,.055,zk),'kh'+sd:((1 if sd=='L' else -1)*.15,-.6,-1)}; bay=lambda sd:{'co'+sd:((1 if sd=='L' else -1)*.18,.13,z+.13),'kh'+sd:((1 if sd=='L' else -1)*.35,-.2,-1)}
    def g(y,lech,nghieng,*tay): q=van(rig,y,60,z0); t=q['than']; q={**q,**K,**{k:v for d in tay for k,v in d.items()}}; q['vai']=(lech,*q['vai'][1:]); q['than']=tuple(ve_goc(euler(0,t[1],0)@euler(nghieng,0,0))); q.pop('cg'); q.pop('tua'); c=mui_chan(rig,60,z0+.02); q.update(cdL=(.17,*c,0,60,0),cdR=(-.17,*c,0,60,0),goi=(.05,-.3,1)); return q
    A=g(.592,0,0,cao('L'),cao('R')); F=g(.330,0,0,thap('L'),thap('R')); m1=g(.485,-.055,-4,bay('L'),cao('R')); m2=g(.385,-.0,-9,thap('L'),cao('R')); m3=g(.36,.05,-5,thap('L'),bay('R'))
    n1,n2,n3=doi(m1),doi(m2),doi(m3)
    d=lambda x,y,w:[(.55,x),(.5,y),(.5,w),(.45,'F'),(.45,'F')]; u=lambda w,y,x:[(.5,w),(.5,y),(.55,x),(.5,'A'),(.35,'A')]
    return tap(rig,nhip((0,'A'),(.4,'A'),*d('m1','m2','m3'),*u('m3b','m2b','m1b'),*d('n1','n2','n3'),*u('n3b','n2b','n1b')),dict(A=A,F=F,m1=m1,m2=m2,m3=m3,n1=n1,n2=n2,n3=n3,m3b=n3,m2b=n2,m1b=n1,n3b=m3,n2b=m2,n1b=m1),lam=.8)
def dragon_flag(rig):
    """Nằm ghế, hai tay giữ mép ghế cạnh đầu, cả người thẳng từ vai tới chân hạ xuống rồi nâng lên."""
    z=-.55
    def g(a,y=0,c=-4,d=0):
        q=dict(that=1,xoay_tron=1,hinh='nam',vai=(0,GHE+.118+y,z),than=(0,-90-a,0),cong=(0,c,0),dau=(0,d),nhun=(8,0),cg=(-c*.6,1,2,42)); return tay_dat(rig,tay_dat(rig,q,'L',(.215,GHE-.005,z-.25),(.5,1,-.1),(-1,0,0),(.0,-.75,-.6)),'R',(.215,GHE-.005,z-.25),(.5,1,-.1),(-1,0,0),(.0,-.75,-.6))
    A=g(0,-.006,0,6); N=g(30,.012,-16,26); N['cg']=(70,1,80,35); T=g(50,.020,-10,38); M=g(28,.012,-6,24); B=g(7,0,-3,8)
    return tap(rig,nhip((0,'A'),(.5,'A'),(1.1,'N'),(1,'T'),(.5,'T'),(1.5,'M'),(1.5,'B'),(.4,'B'),(1.2,'M'),(1.1,'T'),(.4,'T'),(1.1,'N'),(1.2,'A'),(.4,'A')),dict(A=A,N=N,T=T,M=M,B=B))
def gap_nguoc(rig):
    """Nằm ngửa, cuộn hông lên đưa gối về ngực."""
    A=dict(that=1,vai=(0,.118,-.42),than=(0,-90,0),dau=(0,8),cong=(0,0,0),nhun=(0,0),co=(.33,.045,.02),kh=(.8,-.7,-.1),f=(.12,0,1),p=(0,-1,0),hinh='mo',cg=(92,2,92,20)); return tap(rig,lap(1.2,.6,2,.9),dict(A=A,B=dict(vai=(0,.118,-.42),than=(0,-94,0),cong=(0,-44,0),cg=(112,2,104,20))))
# ---- chân, mông, lưng ----
def quy_nga(rig):
    """Quỳ thẳng, ngả cả người ra sau quanh khớp gối, hông không gập."""
    T=rig.R['L']['T1']
    def g(a): r=np.radians(a); h=np.array([0,.055+T*np.cos(r),.10-T*np.sin(r)]); return bang_vai(rig,dict(that=1,hong=tuple(h),than=(0,-a,0),cong=(0,0,0),dau=(0,a*.35),nhun=(0,0),cg=(0,3,91.5+a,56),tv=(-.135,-.09,.22),kh=(.8,-1,.2),f=(-.55,.75,.25),pn=(-.2,0,-1),hinh='thu'))
    K={str(a):g(a) for a in (1,7,14,28,42)}; return tap(rig,nhip((0,'1'),(.5,'1'),(.95,'14'),(.85,'28'),(.95,'42'),(.5,'42'),(.7,'28'),(.6,'14'),(.35,'7'),(.4,'1'),(.5,'1')),K)
def day_hong_ghe(rig):
    """Bả vai tựa mép ghế, đẩy hông lên tới khi thân ngang."""
    f=rig.h['foot.L'][1]; H=dict(that=1,cd=(.14,f,.50,6,0),goi=(.1,1,.2),hinh='thu',nhun=(0,0))
    A=dict(H,vai=(0,.515,-.37),than=(0,-46,0),cong=(0,-10,0),dau=(0,4)); B=dict(H,vai=(0,.545,-.43),than=(0,-91,0),cong=(0,-4,0),dau=(0,24)); M=dict(H,vai=(0,.535,-.40),than=(0,-68,0),cong=(0,-8,0),dau=(0,14)); A,M,B=(tay_nguc(rig,tay_nguc(rig,rieng(q),'L',(.07,-.44,.08),(.7,0,-.6),0),'R',(.07,-.44,.08),(.7,0,-.6),0) for q in (A,M,B))
    return tap(rig,nhip((0,'A'),(.45,'A'),(.7,'M'),(.7,'B'),(.9,'B'),(.9,'M'),(.9,'A'),(.45,'A')),dict(A=A,M=M,B=B))
def cau_lung(rig):
    """Từ nằm ngửa đẩy lên cầu: tay, chân gần thẳng, lưng cong đều."""
    zt=-.76; f=rig.h['foot.L'][1]; H=dict(that=1,cd=(.15,f,.48,6,0),goi=(.1,1,.2),co=(.18,.05,zt),f=(.08,0,1),p=(0,-1,0),hinh='mo')
    A=dict(H,vai=(0,.125,-.62),than=(0,-91,0),cong=(0,0,0),dau=(0,4),nhun=(10,0),kh=(.3,1,-.7)); M=dict(H,vai=(0,.30,-.56),than=(0,-115,0),cong=(0,24,0),dau=(0,-16),nhun=(14,0),kh=(.4,1,-.7)); B=dict(H,vai=(0,.43,-.38),than=(0,-141,0),cong=(0,42,0),dau=(0,-20),nhun=(18,0),kh=(.5,.6,-.6))
    return tap(rig,nhip((0,'A'),(.6,'A'),(1.1,'M'),(1.1,'B'),(2.6,'C'),(1.2,'M'),(1.3,'A'),(.5,'A')),dict(A=A,M=M,B=B,C=B))
def nhay_ngang(rig):
    """Bật từ chân này sang chân kia, tiếp đất mềm, chân kia đưa chéo ra sau."""
    X=.40; fy=rig.h['foot.L'][1]
    def q0(h,nga,l,r,tl,tr,ng=0,c=-6): return bang_vai(rig,dict(that=1,xoay_tron=1,hinh='thu',hong=h,than=(0,nga,ng),cong=(0,c,0),dau=(0,-nga*.5),nhun=(0,0),cdL=l,cdR=r,goiL=(.15,0,1),goiR=(-.1,0,1),tgL=tl,tgR=tr,pn=(-1,0,0)))
    L=q0((X-.03,.66,-.13),30,(X,fy,0,5,0,0),(X-.20,.27,-.40,0,66,0),(42,78,45,0),(62,18,62,0)); L=can(rig,can(rig,L,X,0),.035); S={**L,'vai':tuple(np.array(L['vai'])+[.0,-.035,-.0])}
    O=q0((X-.24,.83,-.03),14,chan(rig,X,.105,5,46),(X-.42,.26,-.10,-4,30,0),(40,70,50,0),(48,50,50,0),-8); J=q0((0,.97,-.01),8,(.26,.34,-.10,3,46,0),(-.22,.27,.0,-3,26,0),(46,65,45,0),(46,65,45,0)); D_=q0((-X+.17,.83,-.06),14,(-X+.42,.30,-.18,4,50,0),chan(rig,-X,.105,-5,16),(50,40,55,0),(42,70,50,0),-5)
    P,Q,O2,J2,D2=doi(L),doi(S),doi(O),doi(J),doi(D_); k=lambda a,s,o,j,d,b:[(.2,s),(.28,o),(.22,j),(.2,d),(.3,b)]
    return tap(rig,nhip((0,'L'),(.4,'L'),(.25,'S'),(.28,'O'),(.22,'J'),(.2,'D'),(.24,'Q'),(.3,'P'),(.35,'P'),(.25,'Q'),(.28,'O2'),(.22,'J2'),(.2,'D2'),(.24,'S'),(.3,'L'),(.35,'L')),dict(L=L,S=S,O=O,J=J,D=D_,P=P,Q=Q,O2=O2,J2=J2,D2=D2),lam=.6)
