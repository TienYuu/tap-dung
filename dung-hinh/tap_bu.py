"""Bài bù cho nhóm cơ ít động tác: đùi trong, bắp chân, cẳng chân, lưng dưới. Thế viết như khoi_dong.py, bằng số đo của người mẫu."""
from khoi_dong import *
from animal_flow import _khop
from gian_co import tay_dat
GHE=.44   # mặt ghế; ghế có chân để chân dưới luồn qua được
# ---- nằm nghiêng, chân trên gác ghế ----
def _nghieng(rig,x,nga,hong,goi):
    """Khuỷu trái chống ngay dưới vai, đầu về phía +x. nga: thân nghiêng so với mặt đất (độ), hong: chậu lệch thêm. x: chỗ đặt vai."""
    r=rig.R['L']; q=dict(that=1,xoay_tron=1,hinh='mo',vai=(x,.47,0),than=(0,0,-90+nga),cong=(0,0,hong),dau=(0,0),nhun=(0,0),cdL=(0,)*6,cdR=(0,)*6,goiL=goi,goiR=goi)
    for _ in range(3): s=_khop(rig,q,'L')[2]; q['vai']=tuple(np.array(q['vai'])+[0,.055+r['L1']*.985-s[1],0])
    s=_khop(rig,q,'L')[2]; q.update(coL=(s[0],.052,s[2]+r['L2']*.97),khL=(.0,-1,-.6),fL=(0,-.03,1),pL=(-.1,-1,0))
    return tay_khong(rig,q,'R',tuple(_khop(rig,q,'R')[2]+[.02,.50,.03]),(.3,-.3,-1),(0,0,1))
def _huong(ong,mui):
    """Hướng bàn chân khi cẳng chân chỉ theo `ong` (từ cổ chân lên gối) và mũi chân chỉ theo `mui`."""
    y=U3(ong); z=np.asarray(mui,float); z=U3(z-y*(z@y)); return tuple(ve_goc(np.stack([np.cross(y,z),y,z],1)))
def copenhagen(rig):
    """Chân phải thẳng, cẳng chân gác ghế; chân trái nâng lên sát dưới mặt ghế."""
    def g(nga,hong,yL,yR=GHE+.052):
        q=_nghieng(rig,.62,nga,hong,(0,0,1)); o={}
        for sd,y in (('L',yL),('R',yR)):
            h=_khop(rig,q,sd)[1]; x=h[0]-np.sqrt((.998*rig.leg)**2-(h[1]-y)**2); a=np.array([x,y,h[2]]); o['cd'+sd]=(*a,*_huong(h-a,(-.35 if sd=='L' else -.1,0,1)))
        return {**q,**o}
    A=g(17,-12,.062); B=g(3,-2,.062); C=g(1,0,.325); D=g(2,0,.33)
    return tap(rig,nhip((0,'A'),(.6,'A'),(1.2,'B'),(.9,'C'),(1.6,'D'),(1.6,'C'),(.9,'B'),(1.2,'A'),(.3,'A')),dict(A=A,B=B,C=C,D=D))
def copenhagen_goi(rig):
    """Hai gối gập vuông, gối và cẳng chân phải tì ghế, chân trái nâng lên sát dưới mặt ghế."""
    def g(nga,hong,yL,yR=GHE+.058):
        q=_nghieng(rig,.40,nga,hong,(-1,0,.05)); o={}
        for sd,y in (('L',yL),('R',yR)):
            r=rig.R[sd]; h=_khop(rig,q,sd)[1]; k=np.array([h[0]-np.sqrt(max(r['T1']**2-(h[1]-y)**2,.01)),y,h[2]+.02]); a=k+[.0,-.004 if sd=='R' else .0,-r['T2']*.998]; o['cd'+sd]=(*a,*_huong(k-a,(-1,0,-.25))); o['goi'+sd]=tuple(U3([-1,(y-h[1])*.5,.1]))
        return {**q,**o}
    A=g(26,-20,.075); B=g(6,-4,.09); C=g(3,0,.31); D=g(4,0,.315)
    return tap(rig,nhip((0,'A'),(.6,'A'),(1.2,'B'),(.9,'C'),(1.6,'D'),(1.6,'C'),(.9,'B'),(1.2,'A'),(.3,'A')),dict(A=A,B=B,C=C,D=D))
# ---- bắp chân, cẳng chân ----
def nhon_got_ngoi(rig):
    """Ngồi ghế, tạ đặt ngang đùi ngay sau gối, nhón gót."""
    def g(pt):
        L=chan(rig,.15,.50,4,pt); R=hai(L)[1]; q=bang_vai(rig,dict(that=1,xoay_tron=1,hinh='nam',hong=(0,GHE+.092,.03),than=(0,3,0),cong=(0,-4,0),dau=(0,-2),nhun=(0,0),cdL=L,cdR=R,goiL=(.05,.6,1),goiR=(-.05,.6,1)))
        for sd in 'LR':
            Gp,h,_=_khop(rig,q,sd); r=rig.R[sd]; k=rig.ik(h,np.array(q['cd'+sd][:3]),r['T1'],r['T2'],np.array(q['goi'+sd]))[0]; u=U3(k-h); n=U3(np.cross(u,[1,0,0])); n=n*np.sign(n[1]); m=k-u*.10+n*.118; f=U3([0,-.15,1]); p=U3([0,-1,-.15]); q=tay_khong(rig,q,sd,tuple(m-f*CO-p*NG),(.5 if sd=='L' else -.5,-.3,-1),tuple(p)); q['f'+sd]=tuple(f); q['p'+sd]=tuple(p)
        return q
    A,B=g(0),g(34); return tap(rig,lap(1.1,.9,1.9,.9),dict(A=A,B=B),dc='ta')
def nhay_nhon(rig):
    """Nảy tại chỗ bằng cổ chân, gối chỉ hơi mềm."""
    def g(gap,pt,nhac=0): L,R=hai(chan(rig,.095,.105,5,pt,nhac)); q=dung_day(rig,.095,5,ha=gap-(L[1]-rig.h['foot.L'][1]),z=L[2]*.8); q.update(cdL=L,cdR=R); return hai_tay(rig,q,**HONG_TAY)
    A=g(.004,0); D=g(.014,20); T=g(.004,44); J=g(.003,52,.066); n=[(.10,'T'),(.15,'J'),(.15,'T'),(.10,'D')]
    return tap(rig,nhip((0,'A'),(.4,'A'),(.35,'D'),*n,*n,*n,*n,(.35,'A'),(.4,'A')),dict(A=A,D=D,T=T,J=J),lam=.45)
def nhac_mui_chan(rig):
    """Lưng tựa tường ở z=-.25, gót cách tường chừng một bàn chân, chân thẳng, nhấc mũi chân."""
    d=np.array([0,-rig.h['foot.L'][1],-.045])   # gót so với cổ chân
    def g(pt,z=.13): got=np.array([.10,0,z])+[0,0,-.045]; a=got-euler(4,pt)@d; L,R=hai((*a,4,pt,0)); h=a[1]+np.sqrt((.9985*rig.leg)**2-(a[2]+.125)**2-.0001); return hai_tay(rig,bang_vai(rig,dict(that=1,xoay_tron=1,hinh='thu',hong=(0,h,-.125),than=(0,-1,0),cong=(0,0,0),dau=(0,2),nhun=(0,0),cdL=L,cdR=R,goiL=(.05,0,1),goiR=(-.05,0,1))),**XUOI_TAY)
    return tap(rig,lap(.9,.9,1.6,.9),dict(A=g(0),B=g(-24)))
def dung_mot_chan(rig):
    S=hai_tay(rig,dung_day(rig,.085,4),**XUOI_TAY)
    def g(k,x=-.075): q=dung_day(rig,.085,4,x=x); q=co_chan(rig,q,'L',k,2,k*2.6+8,14,yaw=4); return hai_tay(rig,q,co=(.17,-.455,.06),kh=(.1,.1,-1),p=(-.8,-.4,.1))
    B,C=g(24),g(26,-.078); K=dict(S=S,B=B,C=C,P=doi(B),Q=doi(C)); h=lambda b,c:((1.1,b),(1.5,c),(1.5,b),(1,'S'),(.4,'S')); return tap(rig,nhip((0,'S'),(.5,'S'),*h('B','C'),*h('P','Q')),K)
# ---- lưng dưới ----
def nang_chan_sap(rig):
    """Nằm sấp trên ghế, hông ở mép ghế, tay ôm hai cạnh ghế, nâng hai chân thẳng."""
    H=(0,GHE+.108,-.05)
    def g(a,cong_): q=bang_vai(rig,dict(that=1,xoay_tron=1,hinh='nam',hong=H,than=(0,90-cong_,0),cong=(0,cong_,0),dau=(0,-8),nhun=(0,0),cg=(a,2,3,34))); return tay_dat(rig,tay_dat(rig,q,'L',(.235,GHE-.02,.70),(1,.1,-.3),(-1,0,0),(0,-.35,1)),'R',(.235,GHE-.02,.70),(1,.1,-.3),(-1,0,0),(0,-.35,1))
    return tap(rig,lap(1.4,.9,2,.9),dict(A=g(31,-2),B=g(-9,3)))
def nang_nguc_sap(rig):
    """Nằm sấp, tay để nhẹ bên đầu, nâng ngực khỏi sàn, chân và hông áp sàn."""
    def g(chau,cong_,y=.105,dau=0,nh=(0,0)): q=bang_vai(rig,dict(that=1,xoay_tron=1,hinh='mo',hong=(0,y,-.12),than=(0,chau-cong_,0),cong=(0,cong_,0),dau=(0,dau),nhun=nh,cg=(chau-87,3,2,52))); return hai_tay(rig,q,co=(.015,.135,.03),kh=(1,-.12,.0),p=(-.9,-.3,.1),f=(-.45,.9,.05))
    return tap(rig,lap(1.4,1.1,1.8,.9),dict(A=g(91,0,dau=-2),B=g(86,22,dau=-2,nh=(-2,-8))))
# ---- một chân ----
def squat_tom(rig):
    """Chân trái trụ, gối phải hạ sát sàn ngay sau gót trụ, bàn chân phải không chạm sàn."""
    fy=rig.h['foot.L'][1]
    def g(y,z,nga,cong_,gap,goi_,tay_): q=bang_vai(rig,dict(that=1,xoay_tron=1,hinh='mo',hong=(.035,y,z),than=(0,nga,0),cong=(0,cong_,0),dau=(0,-nga*.45),nhun=(0,0),cdL=(.045,fy,0,4,0,0),cdR=(0,)*6,goiL=(.12,0,1),goiR=(0,0,1))); q=co_chan(rig,q,'R',gap,3,goi_,30,yaw=0); G=euler(*q['than']); return hai_tay(rig,q,co=tuple(G.T@np.array([.0,*tay_])),kh=(.4,-1,-.1),p=(-1,0,0))
    top=fy+.9985*rig.leg; A=g(top-.004,-.012,0,0,2,62,(-.46,.16)); M=g(.68,-.13,24,-4,28,88,(-.25,.41)); B=g(.468,-.215,40,-9,40,100,(-.09,.47))
    return tap(rig,nhip((0,'A'),(.5,'A'),(1.2,'M'),(1.2,'B'),(.4,'B'),(.9,'M'),(.9,'A'),(.5,'A')),dict(A=A,M=M,B=B))
