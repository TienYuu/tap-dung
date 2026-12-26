"""Bài tay không, có bài dùng thêm ghế hoặc tường."""
from the_tap import *
SAN=dict(f=(.08,0,1),p=(0,-1,0),hinh='mo'); GHE=.44
TAYXUOI=dict(tg=(8,60,10,0),pn=(-1,0,.1),hinh='thu')
def _day(rig,a,b,x,t=(2,.5,1.3,1),dung=('tay',1),**k):
    """Chống đẩy: a, b là thế trên và dưới; x nửa khoảng cách hai cổ tay; tay đứng yên trên sàn, ở thế dưới cẳng tay thẳng đứng."""
    A={'thang':'xoay','kh':(.7,.1,-1),'nhun':(0,8),'dau':(0,-6),**SAN,**a,**k}; A['co']=(x,A.pop('cao_tay',.05),A['vai'][2]-.06); return lap(*t),dict(A=A,B={'nhun':(0,-4),'dung':dung,**b})
def chong_day(rig): return tap(rig,*_day(rig,van(rig,.55,54),van(rig,.185,74),.30))
def chong_day_goi(rig): return tap(rig,*_day(rig,quy(rig,.55),quy(rig,.185),.30))
def chong_day_doc(rig): return tap(rig,*_day(rig,van(rig,.99,36,-.62),van(rig,.665,52,-.62),.30,cao_tay=GHE+.05))
def chong_day_chan_cao(rig): return tap(rig,*_day(rig,van(rig,.55,74,-.70,GHE),{**van(rig,.19,80,-.70,GHE),'nga':5},.33))
def chong_day_kim_cuong(rig): return tap(rig,*_day(rig,van(rig,.53,54),van(rig,.225,74),.10,dung=None,kh=(.95,.1,-1),f=(-.42,0,.9)))
def chong_day_rong(rig): return tap(rig,*_day(rig,van(rig,.50,54),van(rig,.185,72),.415,kh=(1,.1,-.5),f=(.3,0,.95)))
def chong_day_lech(rig):
    A={'thang':'xoay',**van(rig,.49,54),'kh':(.7,.1,-1),'dau':(0,-6),**SAN,'f':(1,0,.08)}; A['co']=(.495,.05,A['vai'][2]-.06)
    def g(s): B=van(rig,.195,72); v=B['vai']; return {**B,'vai':(s*.188,v[1],v[2]),'than':(s*6,B['than'][1],0),'dung':('tay',1,'L' if s>0 else 'R')}
    return tap(rig,[(0,'A'),(.4,'A'),(2.1,'T'),(2.5,'T'),(3.8,'A'),(4.4,'A2'),(6.1,'P'),(6.5,'P'),(7.8,'A'),(8.2,'A')],dict(A=A,A2=A,T=g(1),P=g(-1)))
def chong_day_pike(rig):
    """Chữ V ngược: hông gấp, đầu hạ xuống phía trước hai bàn tay, cẳng tay thẳng đứng."""
    y,z=mui_chan(rig,46,-.60); Y,Z=mui_chan(rig,64,-.60); g=lambda y,z,p:dict(that=1,vai=(0,y,z),than=(0,p,0))
    A={'thang':1,**g(.475,.10,135),'cd':(.09,y,z,3,46),'co':(.27,.05,.37),'kh':(.8,.2,-1),'dau':(0,8),'nhun':(14,0),**SAN}; return tap(rig,[(0,'A'),(.5,'A'),(1.5,'M'),(2.5,'B'),(3,'B'),(3.75,'M'),(4.5,'A'),(5,'A')],dict(A=A,M={**g(.36,.42,136),'cd':(.09,*mui_chan(rig,56,-.60),3,56),'nhun':(8,0),'dau':(0,5)},B={**g(.235,.56,129),'cd':(.09,Y,Z,3,64),'nhun':(2,0),'dau':(0,2),'dung':('than',1)}))
def dip_ghe(rig):
    A=dict(thang=1,vai=(0,.955,-.16),than=(0,2,0),cong=(0,-6,0),co=(.21,GHE+.05,-.24),f=(.1,-.2,1),p=(0,-1,-.2),hinh='mo',kh=(.12,.1,-1),cd=(.10,.080,.79,6,-14),goi=(.05,1,0),nhun=(-5,0)); return tap(rig,lap(1.9,.4,1.4,1),dict(A=A,B=dict(vai=(0,.775,-.02),than=(0,12,0),nhun=(5,-3),dung=('than',1))))
# ---- thân ----
def bo(vai_y,z=.30,**k):
    """Quỳ bốn điểm: gối dưới hông, đùi thẳng đứng."""
    p=90+np.degrees(np.arcsin((.447-vai_y)/VAI)); return {**dict(vai=(0,vai_y,z),than=(0,p,0),cg=(p,0,90,28),dau=(0,-10),tua=None),**k}
def plank(rig):
    B,(cy,cz)=tam_van(rig,(.322,.45),kh=(.1,-1,-1),f=(0,-.05,1),p=(-1,-.2,0),hinh='nam',dau=(0,-4),co=(.17,.055,.70),goi=(.03,-1,.3)); B['cd']=(.10,cy,cz,2,60)
    A={**B,'than':(0,98,0),'dau':(0,-14),'cd':(.10,cy,cz+.15,2,60)}   # gối chạm sàn, hông hơi nhấc
    return tap(rig,[(0,'A'),(.8,'A'),(2.2,'B'),(4,'C'),(5.8,'B'),(7,'B'),(8.2,'A'),(8.6,'A')],dict(A=A,B=B,C={**B,'vai':(0,.326,.45)}))
def plank_nghieng(rig):
    B=dict(vai=(.55,.466,0),than=(0,0,-72.6),cong=(0,0,0),cg=(0,-4,0,0),coL=(.60,.055,.235),fL=(0,-.05,1),pL=(-.3,-1,0),khL=(.1,-1,-1),hinhL='mo',tgR=(86,88,6,0),pnR=(0,0,1),hinhR='thu',dau=(0,0)); A={**B,'than':(0,0,-55),'cong':(0,0,-19),'vai':(.54,.452,0),'cgL':(0,-9,0,0),'cgR':(0,0,0,0)}; A.pop('cg'); B.update(cgL=(0,-4,0,0),cgR=(0,-4,0,0)); B.pop('cg')
    return tap(rig,[(0,'A'),(.7,'A'),(2,'B'),(4,'C'),(6,'B'),(7.2,'A'),(7.8,'A')],dict(A=A,B=B,C={**B,'vai':(.55,.469,0)}))
def nam_rong(rig):
    B=dict(hong=(0,.095,.02),than=(0,-66,0),cong=(0,-29,0),cg=(20,0,3,42),tg=(168,8,4,0),pn=(0,0,1),hinh='thu',dau=(0,10)); A={**B,'than':(0,-72,0),'cong':(0,-25,0),'cg':(108,1,112,30),'tg':(62,8,4,0)}
    return tap(rig,[(0,'A'),(.7,'A'),(2.2,'B'),(4,'C'),(5.8,'B'),(7.2,'A'),(7.8,'A')],dict(A=A,B=B,C={**B,'cg':(18,0,3,42)}))
def bo_lat(rig):
    A={**nam(-.36),'cgL':(90,1,90,5),'cgR':(90,1,90,5),'tgL':(90,4,2,0),'tgR':(90,4,2,0),'pn':(-1,0,0),'hinh':'thu'}
    return tap(rig,[(0,'A'),(.4,'A'),(2.1,'T'),(2.6,'T'),(3.9,'A'),(4.4,'A2'),(6.1,'P'),(6.6,'P'),(7.9,'A'),(8.3,'A')],dict(A=A,A2={},T=dict(tgR=(170,6,3,0),cgL=(9,1,4,30)),P=dict(tgL=(170,6,3,0),cgR=(9,1,4,30))))
CO=dict(cd=(.12,.066,.42,5,0),tv=(.0,.155,.09),kh=(1,-.03,.38),pn=(-1,0,-.1),hinh='thu')
def gap_bung(rig):
    A={**CO,'hong':(0,.10,.02),'than':(0,-90,0),'cong':(0,0,0),'dau':(0,8)}; return tap(rig,lap(1.2,.7,1.8,1),dict(A=A,B=dict(than=(0,-54,0),cong=(0,-34,0),dau=(0,12))))
def nang_chan_nam(rig):
    A={**nam(-.42,dau=(0,8)),'tg':(12,70,4,0),'pn':(0,0,-1),'hinh':'mo','cg':(9,0,2,40)}; return tap(rig,lap(1.7,.4,2.3,.9),dict(A=A,B=dict(cg=(88,0,5,30))))
def dap_xe(rig):
    X={k:v for k,v in CO.items() if k!='cd'}; g=lambda s:dict(than=(s*24,-56,0),cong=(-s*20,-32,0),**{('cgR' if s>0 else 'cgL'):(98,0,112,20),('cgL' if s>0 else 'cgR'):(24,0,6,40)})
    A={**X,'hong':(0,.10,0),'than':(0,-58,0),'cong':(0,-32,0),'dau':(0,10),'cgL':(65,0,65,25),'cgR':(65,0,65,25)}; return tap(rig,[(0,'A'),(.7,'T'),(1.1,'T'),(1.8,'A'),(2.5,'P'),(2.9,'P'),(3.6,'A')],dict(A=A,T=g(1),P=g(-1)))
def leo_nui(rig):
    A,(cy,cz)=tam_van(rig,(.590,.30)); z=A['vai'][2]; lat=lambda c:(-c[0],*c[1:3],-c[3],c[4]); sau=(.10,cy,cz,2,60); truoc=(.10,.17,-.27,2,84); giua=(.10,.17,-.40,2,88); p=A['than'][1]
    A.update(co=(.19,.05,z),kh=(.3,.1,-1),dau=(0,-8),**SAN,cdL=sau,cdR=lat(sau),goi=(.05,-.3,1))
    M=dict(than=(0,p+14,0),cong=(0,-16,0)); T=dict(than=(0,p+13,0),cong=(0,-22,0))
    return tap(rig,[(0,'A'),(.15,'A'),(.38,'M'),(.62,'T'),(.76,'T'),(1,'M'),(1.2,'A'),(1.35,'A2'),(1.58,'N'),(1.82,'P'),(1.96,'P'),(2.2,'N'),(2.4,'A')],dict(A=A,A2={},M={**M,'cdL':giua},T={**T,'cdL':truoc},N={**M,'cdR':lat(giua)},P={**T,'cdR':lat(truoc)}),lam=.8)
def sieu_nhan(rig):
    A=dict(hong=(0,.10,-.05),than=(0,91,0),cong=(0,0,0),dau=(0,-4),cg=(0,3,2,42),tg=(168,12,4,0),pn=(0,0,1),hinh='mo'); return tap(rig,lap(1.3,1.6,1.4,.9),dict(A=A,B=dict(than=(0,71,0),cong=(0,20,0),cg=(-16,3,2,42),tg=(172,12,4,0),dau=(0,-4))))
def bo_that(rig,z=.30,**k):
    """Quỳ bốn điểm theo số đo đang dùng: tay thẳng dưới vai, mu bàn chân nằm trên sàn."""
    y=.05+rig.R['L']['L1']+rig.R['L']['L2']-.004; h=.052+rig.R['L']['T1']; p=90-np.degrees(np.arcsin((y-h)/(rig.h['upperarm01.L'][1]-rig.h['upperleg01.L'][1]))); return dict(that=1,vai=(0,y,z),than=(0,p,0),cg=(p,0,95,50),dau=(0,-10),**k)
def chim_cho(rig):
    A=bo_that(rig,kh=(.3,.1,-1),nhun=(0,4)); A.update(cgL=A['cg'],cgR=A['cg'],tgL=(79,2,3,0),tgR=(79,2,3,0),fL=(.05,0,1),pL=(0,-1,0),fR=(-.05,0,1),pR=(0,-1,0),hinh='mo'); p=A.pop('cg')[0]; A.pop('kh')
    T=dict(tgL=(174,4,2,0),fL=(0,.0,1),pL=(-1,0,0),cgR=(-10,0,3,15),than=(0,p,0)); P=dict(tgR=(174,4,2,0),fR=(0,0,1),pR=(1,0,0),cgL=(-10,0,3,15))
    return tap(rig,[(0,'A'),(.4,'A'),(1.9,'T'),(3.1,'T'),(4.4,'A'),(4.9,'A2'),(6.4,'P'),(7.6,'P'),(8.9,'A'),(9.3,'A')],dict(A=A,A2={},T=T,P=P))
def gap_chu_v(rig):
    A=dict(hong=(0,.10,.02),than=(0,-88,0),cong=(0,-4,0),cg=(8,0,3,42),tg=(168,6,4,0),pn=(0,0,1),hinh='thu',dau=(0,8)); return tap(rig,lap(1.2,.4,1.9,.9),dict(A=A,B=dict(than=(0,-34,0),cong=(0,-26,0),cg=(112,0,6,35),tg=(84,4,3,0),dau=(0,4))))
# ---- chân ----
def squat(rig):
    A={**dung(.17,14),'tg':(20,0,4,0),'pn':(-1,0,0),'hinh':'thu'}; return tap(rig,lap(2,.6,1.4,1),dict(A=A,B=dict(hong=(0,.40,-.24),than=(0,34,0),cong=(0,-6,0),dau=(0,-22),tg=(100,0,2,0),goi=(.32,0,1))))
def lunge(rig):
    H=dict(tv=(.045,-.34,.02),kh=(1,-.1,-.7),f=(-.45,-.5,.75),p=(-.85,.1,-.4),hinh='thu'); A={**dung(.10,4),**H,'cdL':(.10,.066,.08,2,0),'cdR':(-.10,.066,.08,-2,0),'hong':(0,.862,.07)}; N=dict(cdR=(-.105,.20,-.28,-2,44),hong=(0,.72,-.05)); M=dict(cdL=(.105,.20,-.28,2,44),hong=(0,.72,-.05))
    L=lambda s:{'hong':(0,.47,-.24),'than':(0,8,0),('cdL' if s>0 else 'cdR'):(s*.10,.066,.08,s*2,0),('cdR' if s>0 else 'cdL'):(-s*.11,.140,-.67,-s*2,64)}
    return tap(rig,[(0,'A'),(.4,'A'),(1.1,'N'),(2,'T'),(2.5,'T'),(3.3,'N'),(4,'A'),(4.4,'A2'),(5.1,'M'),(6,'P'),(6.5,'P'),(7.3,'M'),(8,'A'),(8.4,'A')],dict(A=A,A2={},N=N,M=M,T=L(1),P=L(-1)))
def squat_ben(rig):
    A=dict(hong=(0,.735,-.03),cdL=(.53,.066,0,18,0),cdR=(-.53,.066,0,-18,0),than=(0,6,0),dau=(0,-4),tv=(-.135,-.09,.25),kh=(.8,-1,.2),f=(-.3,.75,.55),pn=(-1,0,0),hinh='thu')
    g=lambda s:{'hong':(s*.26,.47,-.17),'than':(0,36,0),'cong':(0,-10,-s*10),'dau':(0,-22),('cdL' if s>0 else 'cdR'):(s*.53,.066,0,s*30,0),('cdR' if s>0 else 'cdL'):(-s*.53,.080,0,-s*22,-24),('goiL' if s>0 else 'goiR'):(s*.55,0,1),('goiR' if s>0 else 'goiL'):(-s*.35,.6,.8)}
    A.update(goiL=(.3,0,1),goiR=(-.3,0,1)); return tap(rig,[(0,'A'),(.4,'A'),(2.1,'T'),(2.7,'T'),(4.1,'A'),(4.6,'A2'),(6.3,'P'),(6.9,'P'),(8.3,'A'),(8.7,'A')],dict(A=A,A2={},T=g(1),P=g(-1)))
CAU=dict(vai=(0,.115,-.42),than=(0,-90,0),dau=(0,8),co=(.315,.045,.02),kh=(.8,-.7,-.1),f=(.12,0,1),p=(0,-1,0),hinh='mo')   # tay nằm yên trên sàn, dạng khỏi hông
def cau_mong(rig): return tap(rig,lap(1.3,1,1.7,.9),dict(A={**CAU,'cd':(.11,.066,.40,5,0)},B=dict(vai=(0,.150,-.42),than=(0,-116,0),cong=(0,-10,0),dau=(0,28))))
def cau_mong_mot_chan(rig): return tap(rig,lap(1.3,1,1.7,.9),dict(A={**CAU,'cdL':(.09,.066,.38,3,0),'cgR':(48,0,4,20)},B=dict(vai=(0,.150,-.42),than=(0,-116,0),cong=(0,-10,0),dau=(0,28),cgR=(5,0,3,20))))
def buoc_len_ghe(rig):
    h=.36; A={**TAYXUOI,'cdL':(.09,h+.066,.36,3,0),'cdR':(-.09,.066,-.06,-3,0),'hong':(0,.845,.0),'than':(0,8,0)}; return tap(rig,[(0,'A'),(.5,'A'),(1.4,'M'),(2.1,'B'),(2.8,'B'),(3.6,'M'),(4.7,'A'),(5.1,'A')],dict(A=A,M=dict(hong=(.045,1.02,.20),than=(0,20,0),cdR=(-.09,.33,.02,-3,30)),B=dict(hong=(0,1.22,.35),than=(0,2,0),cdR=(-.09,h+.066,.36,-3,0))))
def nhon_got_dung(rig):
    y,z=mui_chan(rig,44); return tap(rig,lap(1.1,.9,1.8,.9),dict(A={**dung(.10,4),**TAYXUOI},B=dict(that=1,hong=(0,y+.998*rig.leg,z+.005),cd=(.10,y,z,4,44))))
def ngoi_tua_tuong(rig):
    B=dict(hong=(0,.475,-.13),cd=(.11,.066,.27,5,0),than=(0,-2,0),tg=(12,50,14,0),pn=(-1,0,0),hinh='thu'); return tap(rig,[(0,'A'),(.6,'A'),(2.4,'B'),(6.4,'B'),(8,'A'),(8.4,'A')],dict(A={**B,'hong':(0,.80,-.13),'tg':(8,40,12,0),'pn':(-1,0,0)},B=B))
def squat_mot_chan(rig):
    A=dict(hong=(.02,.862,-.02),cdL=(.06,.066,-.02,4,0),cgR=(18,3,4,5),than=(0,0,0),tg=(30,4,4,0),pn=(-1,0,0),hinh='thu',dau=(0,0)); return tap(rig,lap(2.3,.5,1.8,1),dict(A=A,B=dict(hong=(.02,.29,-.20),than=(0,44,0),cong=(0,-26,0),cgR=(104,3,2,5),tg=(98,4,3,0),dau=(0,-26))))
def nhay_squat(rig):
    A={**dung(.15,10),'tg':(12,20,8,0),'pn':(-1,0,0),'hinh':'thu'}; B=dict(hong=(0,.44,-.24),than=(0,38,0),cong=(0,-6,0),dau=(0,-22),tg=(-32,30,30,0)); C=dict(hong=(0,1.10,0),cd=(.13,.30,-.02,6,52),than=(0,0,0),tg=(120,14,14,0)); D=dict(hong=(0,.66,-.14),than=(0,24,0),dau=(0,-12),tg=(40,10,20,0))
    return tap(rig,[(0,'A'),(.4,'A'),(1.6,'B'),(1.8,'B'),(2.05,'K'),(2.35,'C'),(2.65,'K'),(2.95,'D'),(3.7,'A'),(4.2,'A')],dict(A=A,B=B,C=C,D=D,K=dict(hong=(0,.905,.07),cd=(.15,.11,.04,8,30),tg=(75,14,14,0))),lam=.6)
# ---- toàn thân, thăng bằng ----
def burpee(rig):
    z=.40; H=dict(that=1,tay_theo=None,co=(.25,.05,z-.06),f=(.05,0,1),p=(0,-1,0),hinh='mo',kh=(.4,.1,-1)); A=dict(hong=(0,.862,-.03),cd=(.12,.066,0,6,0),than=(0,0,0),co=(.27,.82,.06),kh=(.4,-.2,-1),f=(.1,-1,.1),p=(-1,0,0),hinh='thu',dau=(0,0),goi=(.15,0,1),tay_theo=1)
    V,(cy,cz)=tam_van(rig,(.590,z)); Y=van(rig,.195,74,cz-mui_chan(rig,60)[1]); Y={**H,**{k:v for k,v in Y.items() if k in ('vai','than')},'cong':(0,0,0),'dau':(0,-6),'cd':(.10,*mui_chan(rig,74,cz-mui_chan(rig,60)[1]),2,74),'goi':(0,-.3,1),'nhun':(0,-4)}; s=mui_chan(rig,26); V.update(H,dau=(0,-6),cd=(.10,cy,cz,2,60),goi=(0,-.3,1))
    S={**H,'vai':(0,.56,z-.02),'than':(0,86,0),'cong':(0,-38,0),'dau':(0,-20),'cd':(.13,*s,14,26),'goi':(.12,.2,1)}; M={**H,'vai':(0,.578,z),'than':(0,84,0),'cong':(0,-18,0),'cd':(.12,.25,-.36,4,90),'goi':(.2,-.1,1),'dau':(0,-10)}
    S=theo_hong(rig,S); J=dict(tay_theo=1,hong=(0,1.08,.0),cd=(.11,.29,0,4,50),co=(.20,2.065,.02),kh=(1,-.3,.4),f=(0,1,0),p=(0,0,1)); K=dict(tay_theo=1,hong=(0,.90,.0),cd=(.12,.11,.045,6,32),co=(.30,1.55,.38),f=(0,.6,.8),p=(0,-.8,.6))
    return tap(rig,[(0,'A'),(.4,'A'),(.9,'D'),(1.3,'S'),(1.6,'S'),(1.9,'M'),(2.2,'P'),(2.5,'P'),(3.3,'Y'),(3.5,'Y'),(4.2,'P2'),(4.4,'P'),(4.8,'M'),(5.2,'S2'),(5.4,'S'),(6,'K'),(6.3,'J'),(6.6,'K'),(7.3,'A'),(7.7,'A')],dict(A=A,D={**A,'hong':(0,.62,-.14),'than':(0,48,0),'cong':(0,-20,0),'dau':(0,-10),'cd':(.125,.066,0,9,2),'goi':(.4,.1,1),'co':(.24,.40,.24),'f':(.05,-.75,.65),'p':(-.7,-.5,-.5)},S=S,S2=S,P=theo_hong(rig,V),P2=theo_hong(rig,V),Y={**theo_hong(rig,Y),'dung':('than',1)},M=theo_hong(rig,M),J=J,K=K),lam=.6)
def sau_do(rig):
    z0=-.66; fy=rig.h['foot.L'][1]; A=dict(that=1,hong=(0,rig.h['upperleg01.L'][1]-.004,z0-.01),than=(0,0,0),coL=(.22,.885,z0+.06),coR=(-.22,.885,z0+.06),kh=(.4,-.2,-1),f=(.1,-1,.1),p=(-1,0,0),hinh='thu',dau=(0,0),cd=(.10,fy,z0,3,0)); H=dict(f=(.04,0,1),p=(0,-1,0),hinh='mo',kh=(.5,.1,-1))
    def g(dL,dR,D,got,cong,goi=.99):
        """Chân thẳng, tay gần thẳng: hông và vai tính từ khoảng cách cổ chân, cổ tay (D là hông tới cổ tay); cong là độ cuộn lưng."""
        def giao(p,r,q,R):
            v=np.subtract(q,p); d=np.hypot(*v); a=(d*d+r*r-R*R)/(2*d); h=max(r*r-a*a,0)**.5; u=v/d; return p+u*a+np.array([-u[1],u[0]])*h
        y,z=mui_chan(rig,58*got); c=np.array([z,y]); w=np.array([(dL+dR)/2,.05]); h=giao(c,goi*rig.leg,w,D); p=100.
        for _ in range(6):   # lưng cong nên đoạn hông tới vai ngắn hơn khi thẳng: tính lại theo chính cột sống
            C=euler(p=p); S,B=tru(rig,C@euler(p=cong),C,(0,0)); u=(S['L']+S['R']-B['L']-B['R'])/2; v=giao(h,np.hypot(u[1],u[2]),w,.985*(rig.R['L']['L1']+rig.R['L']['L2'])); p+=np.degrees(np.arctan2(v[0]-h[0],v[1]-h[1])-np.arctan2(u[2],u[1]))
        return dict(hong=(0,h[1],z0+h[0]),than=(0,p,0),cong=(0,cong,0),coL=(.18,.05,z0+dL),coR=(-.18,.05,z0+dR),**H,dau=(0,-4 if p<100 else 10),cd=(.10,y,z0+z,3,58*got))
    T=[g(.44,.44,.965,0,-32,.97),g(.60,.44,.965,.15,-28),g(.60,.80,.955,.4,-22),g(1.05,.80,.91,.7,-14),None,None]
    V,(cy,cz)=tam_van(rig,(.590,.40)); V={**V,'nhun':(0,0)}; dz=z0+mui_chan(rig,60)[1]-cz; x,y,z=V['vai']; tay=z+dz-.02-z0; T[4]=g(1.05,tay,.80,.9,-6)
    T[5]={**V,'vai':(x,y,z+dz),'cong':(0,0,0),**H,'coL':(.18,.05,z0+tay),'coR':(-.18,.05,z0+tay),'dau':(0,-4),'cd':(.10,cy,z0+mui_chan(rig,60)[1],3,60)}; T[5]=theo_hong(rig,T[5])
    C=euler(p=78); S,B=tru(rig,C@euler(p=-26),C,(0,0)); h=np.array([0,rig.h['foot.L'][1]+.985*rig.leg,z0-.10]); v=h+(S['L']+S['R']-B['L']-B['R'])/2   # nửa đường cúi: tay buông thẳng dưới vai
    U_=dict(that=1,hong=tuple(h),than=(0,78,0),cong=(0,-26,0),dau=(0,4),coL=(.18,v[1]-.50,v[2]+.05),coR=(-.18,v[1]-.50,v[2]+.05),f=(0,-.9,.4),p=(-.3,-.4,-.9),kh=(.5,.1,-1))
    k=[(0,'A'),(.4,'A'),(1.2,'U'),(1.9,'0'),(2.3,'0'),(2.8,'1'),(3.3,'2'),(3.8,'3'),(4.3,'4'),(4.9,'5'),(6,'5'),(6.6,'4'),(7.1,'3'),(7.6,'2'),(8.1,'1'),(8.6,'0'),(9.25,'U'),(10,'A'),(10.4,'A')]; return tap(rig,k,dict(A=A,U=U_,**{str(i):t for i,t in enumerate(T)}))
def tu_the_qua(rig):
    w=.16; H=dict(that=1,co=(.185,.05,w),f=(.1,0,1),p=(0,-1,0),hinh='mo',kh=(.5,.1,-1)); mui=lambda pt,xoay,x: (x,*mui_chan(rig,pt,-.29),xoay,pt)   # gối tì lên phía sau cánh tay, ngay trên khuỷu
    A=dict(vai=(0,.53,w-.02),than=(0,86,0),cong=(0,-34,0),dau=(0,-24),cd=mui(45,14,.11),goi=(.9,.2,1),**H); M=dict(vai=(0,.49,w+.21),than=(0,116,0),cong=(0,-32,0),dau=(0,-34),cd=mui(62,10,.09),goi=(.85,-.1,1)); B=dict(vai=(0,.45,w+.24),than=(0,134,0),cong=(0,-32,0),dau=(0,-46),cd=(.05,.42,w-.35,6,135),goi=(.75,-.45,1))
    return tap(rig,[(0,'A'),(.7,'A'),(1.8,'M'),(3,'B'),(6.4,'B'),(7.6,'M'),(8.6,'A'),(9,'A')],dict(A=A,M=M,B=B))
def trong_chuoi(rig):
    A=dict(thang=1,vai=(0,.525,0),than=(0,-4,180),cong=(0,4,0),dau=(0,-10),nhun=(4,0),co=(-.215,.05,.06),f=(-.05,0,1),p=(0,-1,0),hinh='mo',kh=(-.6,.1,-.8),cg=(-6,0,0,20)); return tap(rig,[(0,'A'),(.6,'A'),(2,'B'),(5.4,'B'),(6.8,'A'),(7.4,'A')],dict(A=A,B=dict(thang=1,vai=(0,.528,-.01),nhun=(24,0),than=(0,-2,180),dau=(0,-6),cg=(-4,0,0,32))))
