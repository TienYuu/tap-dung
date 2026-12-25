"""Bài tay không, có bài dùng thêm ghế hoặc tường."""
from the_tap import *
SAN=dict(f=(.08,0,1),p=(0,-1,0),hinh='mo'); GHE=.44
TAYXUOI=dict(tg=(8,60,10,0),pn=(-1,0,.1),hinh='thu')
def _day(a,b,x,dz=0,kh=(.7,.1,-1),t=(2,.5,1.3,1),**k):
    """Chống đẩy: a, b là thế trên và dưới; x nửa khoảng cách hai tay; tay đặt cố định trên sàn."""
    A={**a,'kh':kh,'nhun':(0,8),'dau':(0,-6),**SAN,**k}; A['co']=(x,A.pop('cao_tay',.05),a['vai'][2]+dz); return lap(*t),dict(A=A,B={**b,'nhun':(0,-4)})
def chong_day(rig): return tap(rig,*_day(sap(.525),sap(.18),.23,-.03))
def chong_day_goi(rig): return tap(rig,*_day(sap(.525,-.52,'goi'),sap(.18,-.52,'goi'),.23,-.05))
def chong_day_doc(rig): return tap(rig,*_day(sap(.955,-.62),sap(.60,-.62),.23,.05,cao_tay=GHE+.05))
def chong_day_chan_cao(rig): return tap(rig,*_day(sap(.525,-.70,chan_y=GHE),sap(.185,-.70,chan_y=GHE),.23,-.02))
def chong_day_kim_cuong(rig): return tap(rig,*_day(sap(.505),sap(.20),.105,-.08,kh=(.45,.1,-1),f=(-.42,0,.9)))
def chong_day_rong(rig): return tap(rig,*_day(sap(.46),sap(.17),.43,-.02,kh=(1,.1,-.5),f=(.3,0,.95)))
def chong_day_lech(rig):
    A={**sap(.45),'co':(.44,.05,0),'kh':(.7,.1,-1),'dau':(0,-6),**SAN,'f':(.3,0,.95)}; z=A['vai'][2]; A['co']=(.44,.05,z)
    def g(s): B=sap(.205); v=B['vai']; return {**B,'vai':(s*.20,v[1],v[2])}
    return tap(rig,[(0,'A'),(.4,'A'),(2.1,'T'),(2.5,'T'),(3.8,'A'),(4.4,'A2'),(6.1,'P'),(6.5,'P'),(7.8,'A'),(8.2,'A')],dict(A=A,A2={},T=g(1),P=g(-1)))
def chong_day_pike(rig):
    def g(y,z,p): u=np.radians(p); return dict(vai=(0,y,z),than=(0,p,0))
    A={**g(.50,.24,138),'cd':(.09,.117,-.46,3,44),'co':(.24,.05,.40),'kh':(.8,.2,-1),'dau':(0,8),'nhun':(14,0),**SAN}; return tap(rig,lap(2,.5,1.5,1),dict(A=A,B={**g(.245,.42,142),'nhun':(2,0),'dau':(0,2)}))
def dip_ghe(rig):
    A=dict(vai=(0,.955,-.13),than=(0,2,0),cong=(0,-6,0),co=(.21,GHE+.05,-.24),f=(.1,-.2,1),p=(0,-1,-.2),hinh='mo',kh=(.12,.1,-1),cd=(.10,.080,.66,6,-14),goi=(.05,1,0),nhun=(-5,0)); return tap(rig,lap(1.9,.4,1.4,1),dict(A=A,B=dict(vai=(0,.715,-.11),than=(0,6,0),nhun=(6,0))))
# ---- thân ----
def bo(vai_y,z=.30,**k):
    """Quỳ bốn điểm: gối dưới hông, đùi thẳng đứng."""
    p=90+np.degrees(np.arcsin((.447-vai_y)/VAI)); return {**dict(vai=(0,vai_y,z),than=(0,p,0),cg=(p,0,90,28),dau=(0,-10)),**k}
def plank(rig):
    B={**sap(.275),'kh':(.1,-1,-1),'f':(0,-.05,1),'p':(-1,-.2,0),'hinh':'nam','dau':(0,-4)}; z=B['vai'][2]; B['co']=(.17,.06,z+.235); Q=bo(.275,z,co=B['co'])
    C={**B,'vai':(0,.279,z)}; return tap(rig,[(0,'A'),(.8,'A'),(2.2,'B'),(4,'C'),(5.8,'B'),(7,'B'),(8.2,'A'),(8.6,'A')],dict(A={**B,**Q},B=B,C=C))
def plank_nghieng(rig):
    B=dict(vai=(.55,.47,0),than=(0,0,-73.5),cong=(0,0,0),cg=(0,-4,0,0),coL=(.60,.055,.235),fL=(0,-.05,1),pL=(-.3,-1,0),khL=(.1,-1,-1),hinhL='mo',tgR=(12,95,75,-70),pnR=(1,0,0),hinhR='thu',dau=(0,0)); A={**B,'than':(0,0,-55),'cong':(0,0,-19),'vai':(.53,.46,0),'cgL':(0,2,0,0),'cgR':(0,-11,0,0)}; A.pop('cg'); B.update(cgL=(0,-4,0,0),cgR=(0,-4,0,0)); B.pop('cg')
    return tap(rig,[(0,'A'),(.7,'A'),(2,'B'),(4,'C'),(6,'B'),(7.2,'A'),(7.8,'A')],dict(A=A,B=B,C={**B,'vai':(.55,.474,0)}))
def nam_rong(rig):
    B=dict(hong=(0,.095,.02),than=(0,-66,0),cong=(0,-29,0),cg=(20,0,3,42),tg=(168,8,4,0),pn=(0,0,1),hinh='thu',dau=(0,10)); A={**B,'than':(0,-72,0),'cong':(0,-25,0),'cg':(108,1,112,30),'tg':(62,8,4,0)}
    return tap(rig,[(0,'A'),(.7,'A'),(2.2,'B'),(4,'C'),(5.8,'B'),(7.2,'A'),(7.8,'A')],dict(A=A,B=B,C={**B,'cg':(18,0,3,42)}))
def bo_lat(rig):
    A={**nam(-.36),'cgL':(90,1,90,5),'cgR':(90,1,90,5),'tgL':(90,4,2,0),'tgR':(90,4,2,0),'pn':(-1,0,0),'hinh':'thu'}
    return tap(rig,[(0,'A'),(.4,'A'),(2.1,'T'),(2.6,'T'),(3.9,'A'),(4.4,'A2'),(6.1,'P'),(6.6,'P'),(7.9,'A'),(8.3,'A')],dict(A=A,A2={},T=dict(tgR=(170,6,3,0),cgL=(9,1,4,30)),P=dict(tgL=(170,6,3,0),cgR=(9,1,4,30))))
CO=dict(cd=(.12,.066,.42,5,0),tv=(-.01,.165,-.065),kh=(1,.25,-.1),f=(-.5,.1,-.85),pn=(-.35,.1,.9),hinh='thu')
def gap_bung(rig):
    A={**CO,'hong':(0,.10,.02),'than':(0,-90,0),'cong':(0,0,0),'dau':(0,8),'fn':0}; A.pop('fn'); A.pop('f'); return tap(rig,lap(1.2,.7,1.8,1),dict(A=A,B=dict(than=(0,-54,0),cong=(0,-34,0),dau=(0,12))))
def nang_chan_nam(rig):
    A={**nam(-.42,dau=(0,8)),'tg':(12,70,4,0),'pn':(0,0,-1),'hinh':'mo','cg':(9,0,2,40)}; return tap(rig,lap(1.7,.4,2.3,.9),dict(A=A,B=dict(cg=(88,0,5,30))))
def dap_xe(rig):
    X={k:v for k,v in CO.items() if k not in ('cd','f')}; g=lambda s:dict(than=(s*24,-56,0),cong=(-s*20,-32,0),**{('cgR' if s>0 else 'cgL'):(98,0,112,20),('cgL' if s>0 else 'cgR'):(24,0,6,40)})
    A={**X,'hong':(0,.10,0),'than':(0,-58,0),'cong':(0,-32,0),'dau':(0,10),'cgL':(65,0,65,25),'cgR':(65,0,65,25)}; return tap(rig,[(0,'A'),(.7,'T'),(1.1,'T'),(1.8,'A'),(2.5,'P'),(2.9,'P'),(3.6,'A')],dict(A=A,T=g(1),P=g(-1)))
def leo_nui(rig):
    z=.30; sau=(.10,.118,-.845,2,62); truoc=(.10,.15,-.195,2,48); giua=(.10,.21,-.50,2,60); lat=lambda c:(-c[0],*c[1:3],-c[3],c[4])
    A=dict(vai=(0,.525,z),than=(0,70.6,0),co=(.21,.05,z),kh=(.3,.1,-1),dau=(0,-8),**SAN,cdL=sau,cdR=lat(sau),goi=(.05,-.3,1))
    M=dict(than=(0,76,0),cong=(0,-6,0)); T=dict(than=(0,80,0),cong=(0,-12,0))
    return tap(rig,[(0,'A'),(.15,'A'),(.38,'M'),(.62,'T'),(.76,'T'),(1,'M'),(1.2,'A'),(1.35,'A2'),(1.58,'N'),(1.82,'P'),(1.96,'P'),(2.2,'N'),(2.4,'A')],dict(A=A,A2={},M={**M,'cdL':giua},T={**T,'cdL':truoc},N={**M,'cdR':lat(giua)},P={**T,'cdR':lat(truoc)}),lam=.8)
def sieu_nhan(rig):
    A=dict(hong=(0,.10,-.05),than=(0,91,0),cong=(0,0,0),dau=(0,-4),cg=(0,3,2,42),tg=(168,12,4,0),pn=(0,0,1),hinh='mo'); return tap(rig,lap(1.3,1.6,1.4,.9),dict(A=A,B=dict(than=(0,71,0),cong=(0,20,0),cg=(-16,3,2,42),tg=(172,12,4,0),dau=(0,-4))))
def chim_cho(rig):
    A=bo(.53,.30,kh=(.3,.1,-1),nhun=(0,4)); A.update(cgL=A['cg'],cgR=A['cg'],tgL=(79,2,3,0),tgR=(79,2,3,0),fL=(.05,0,1),pL=(0,-1,0),fR=(-.05,0,1),pR=(0,-1,0),hinh='mo'); p=A.pop('cg')[0]; A.pop('kh')
    T=dict(tgL=(174,4,2,0),fL=(0,.0,1),pL=(-1,0,0),cgR=(-10,0,3,15),than=(0,p,0)); P=dict(tgR=(174,4,2,0),fR=(0,0,1),pR=(1,0,0),cgL=(-10,0,3,15))
    return tap(rig,[(0,'A'),(.4,'A'),(1.9,'T'),(3.1,'T'),(4.4,'A'),(4.9,'A2'),(6.4,'P'),(7.6,'P'),(8.9,'A'),(9.3,'A')],dict(A=A,A2={},T=T,P=P))
def gap_chu_v(rig):
    A=dict(hong=(0,.10,.02),than=(0,-88,0),cong=(0,-4,0),cg=(8,0,3,42),tg=(168,6,4,0),pn=(0,0,1),hinh='thu',dau=(0,8)); return tap(rig,lap(1.2,.4,1.9,.9),dict(A=A,B=dict(than=(0,-34,0),cong=(0,-26,0),cg=(112,0,6,35),tg=(84,4,3,0),dau=(0,4))))
# ---- chân ----
def squat(rig):
    A={**dung(.17,14),'tg':(20,0,4,0),'pn':(-1,0,0),'hinh':'thu'}; return tap(rig,lap(2,.6,1.4,1),dict(A=A,B=dict(hong=(0,.40,-.24),than=(0,34,0),cong=(0,-6,0),dau=(0,-22),tg=(100,0,2,0),goi=(.32,0,1))))
def lunge(rig):
    H=dict(tv=(-.055,-.40,.10),kh=(1,-.2,-.6),f=(-.55,-.8,.2),p=(-.75,.5,-.3),hinh='thu'); A={**dung(.10,4),**H,'cdL':(.10,.066,.08,2,0),'cdR':(-.10,.066,.08,-2,0),'hong':(0,.862,.07)}; N=dict(cdR=(-.105,.20,-.28,-2,40),hong=(0,.72,-.05)); M=dict(cdL=(.105,.20,-.28,2,40),hong=(0,.72,-.05))
    L=lambda s:{'hong':(0,.47,-.24),'than':(0,8,0),('cdL' if s>0 else 'cdR'):(s*.10,.066,.08,s*2,0),('cdR' if s>0 else 'cdL'):(-s*.11,.150,-.66,-s*2,56)}
    return tap(rig,[(0,'A'),(.4,'A'),(1.1,'N'),(2,'T'),(2.5,'T'),(3.3,'N'),(4,'A'),(4.4,'A2'),(5.1,'M'),(6,'P'),(6.5,'P'),(7.3,'M'),(8,'A'),(8.4,'A')],dict(A=A,A2={},N=N,M=M,T=L(1),P=L(-1)))
def squat_ben(rig):
    A=dict(hong=(0,.775,-.03),cdL=(.46,.066,0,18,0),cdR=(-.46,.066,0,-18,0),than=(0,6,0),dau=(0,-4),tg=(74,4,70,-40),pn=(-1,0,0),hinh='thu')
    g=lambda s:{'hong':(s*.375,.355,-.17),'than':(0,36,0),'cong':(0,-8,0),'dau':(0,-22),('cdL' if s>0 else 'cdR'):(s*.46,.066,0,s*30,0),('cdR' if s>0 else 'cdL'):(-s*.455,.080,0,-s*22,-24),('goiL' if s>0 else 'goiR'):(s*.55,0,1),('goiR' if s>0 else 'goiL'):(-s*.35,.6,.8)}
    A.update(goiL=(.3,0,1),goiR=(-.3,0,1)); return tap(rig,[(0,'A'),(.4,'A'),(2.1,'T'),(2.7,'T'),(4.1,'A'),(4.6,'A2'),(6.3,'P'),(6.9,'P'),(8.3,'A'),(8.7,'A')],dict(A=A,A2={},T=g(1),P=g(-1)))
CAU=dict(vai=(0,.115,-.42),than=(0,-90,0),dau=(0,8),tg=(16,75,4,0),pn=(0,0,-1),hinh='mo')
def cau_mong(rig): return tap(rig,lap(1.3,1,1.7,.9),dict(A={**CAU,'cd':(.11,.066,.40,5,0)},B=dict(than=(0,-116,0),cong=(0,-10,0),dau=(0,28),tg=(-10,75,4,0))))
def cau_mong_mot_chan(rig): return tap(rig,lap(1.3,1,1.7,.9),dict(A={**CAU,'cdL':(.09,.066,.38,3,0),'cgR':(48,0,4,20)},B=dict(than=(0,-116,0),cong=(0,-10,0),dau=(0,28),tg=(-10,75,4,0),cgR=(5,0,3,20))))
def buoc_len_ghe(rig):
    h=.36; A={**TAYXUOI,'cdL':(.09,h+.066,.36,3,0),'cdR':(-.09,.066,-.06,-3,0),'hong':(0,.845,.0),'than':(0,8,0)}; return tap(rig,[(0,'A'),(.5,'A'),(1.4,'M'),(2.1,'B'),(2.8,'B'),(3.6,'M'),(4.7,'A'),(5.1,'A')],dict(A=A,M=dict(hong=(.045,1.02,.20),than=(0,20,0),cdR=(-.09,.33,.02,-3,30)),B=dict(hong=(0,1.22,.35),than=(0,2,0),cdR=(-.09,h+.066,.36,-3,0))))
def nhon_got_dung(rig): return tap(rig,lap(1.1,.9,1.8,.9),dict(A={**dung(.10,4),**TAYXUOI},B=dict(hong=(0,.915,.035),cd=(.10,.114,.048,4,34))))
def ngoi_tua_tuong(rig):
    B=dict(hong=(0,.475,-.13),cd=(.11,.066,.27,5,0),than=(0,-2,0),tg=(30,20,55,0),pn=(0,-1,0),hinh='thu'); return tap(rig,[(0,'A'),(.6,'A'),(2.4,'B'),(6.4,'B'),(8,'A'),(8.4,'A')],dict(A={**B,'hong':(0,.80,-.13),'tg':(8,40,12,0),'pn':(-1,0,0)},B=B))
def squat_mot_chan(rig):
    A=dict(hong=(.02,.862,-.02),cdL=(.06,.066,-.02,4,0),cgR=(18,3,4,5),than=(0,0,0),tg=(30,4,4,0),pn=(-1,0,0),hinh='thu',dau=(0,0)); return tap(rig,lap(2.3,.5,1.8,1),dict(A=A,B=dict(hong=(.02,.29,-.20),than=(0,44,0),cong=(0,-26,0),cgR=(104,3,2,5),tg=(98,4,3,0),dau=(0,-26))))
def nhay_squat(rig):
    A={**dung(.15,10),'tg':(12,20,8,0),'pn':(-1,0,0),'hinh':'thu'}; B=dict(hong=(0,.44,-.24),than=(0,38,0),cong=(0,-6,0),dau=(0,-22),tg=(-32,30,30,0)); C=dict(hong=(0,1.10,0),cd=(.13,.30,-.02,6,52),than=(0,0,0),tg=(120,14,14,0)); D=dict(hong=(0,.66,-.14),than=(0,24,0),dau=(0,-12),tg=(40,10,20,0))
    return tap(rig,[(0,'A'),(.4,'A'),(1.6,'B'),(1.8,'B'),(2.05,'K'),(2.35,'C'),(2.65,'K'),(2.95,'D'),(3.7,'A'),(4.2,'A')],dict(A=A,B=B,C=C,D=D,K=dict(hong=(0,.905,.02),cd=(.15,.11,.04,8,30),tg=(75,14,14,0))),lam=.6)
# ---- toàn thân, thăng bằng ----
def burpee(rig):
    z=.30; H=dict(co=(.21,.05,z),f=(.05,0,1),p=(0,-1,0),hinh='mo',kh=(.4,.1,-1)); A=dict(hong=(0,.862,-.03),cd=(.12,.066,0,6,0),than=(0,0,0),co=(.27,.82,.06),kh=(.4,-.2,-1),f=(.1,-1,.1),p=(-1,0,0),hinh='thu',dau=(0,0),goi=(.15,0,1))
    S={**H,'hong':(0,.43,-.26),'than':(0,70,0),'dau':(0,-20),'cd':(.14,.10,0,10,24),'goi':(.35,.2,1)}; P={**H,'hong':(0,.384,-.10),'than':(0,70.6,0),'dau':(0,-6),'cd':(.10,.118,-.855,2,62),'goi':(0,-.3,1)}
    J=dict(hong=(0,1.08,.0),cd=(.11,.29,0,4,50),co=(.20,1.97,.02),kh=(1,-.3,.4),f=(0,1,0),p=(0,0,1)); K=dict(hong=(0,.90,.0),cd=(.12,.11,.045,6,32),co=(.30,1.40,.36),f=(0,.6,.8),p=(0,-.8,.6)); M=dict(hong=(0,.42,-.16),cd=(.12,.24,-.42,4,60),goi=(.2,-.1,1))
    M={**H,**M,'than':(0,72,0),'dau':(0,-10)}; return tap(rig,[(0,'A'),(.4,'A'),(1.3,'S'),(1.6,'S'),(1.9,'M'),(2.2,'P'),(2.8,'P'),(3.1,'M'),(3.4,'S2'),(3.6,'S'),(4.2,'K'),(4.5,'J'),(4.8,'K'),(5.5,'A'),(5.9,'A')],dict(A=A,S=S,S2=S,P=P,M=M,J=J,K=K),lam=.6)
def sau_do(rig):
    z0=-.60; C=dict(cd=(.10,.066,z0,3,0)); A=dict(hong=(0,.862,z0-.01),than=(0,0,0),co=(.27,.82,z0+.06),kh=(.4,-.2,-1),f=(.1,-1,.1),p=(-1,0,0),hinh='thu',dau=(0,0),**C); H=dict(f=(.04,0,1),p=(0,-1,0),hinh='mo',kh=(.5,.1,-1))
    def g(dL,dR,D,got=0):
        """Chân thẳng, tay gần thẳng: hông và vai tính từ khoảng cách cổ chân, cổ tay (D là hông tới cổ tay)."""
        def giao(p,r,q,R):
            v=np.subtract(q,p); d=np.hypot(*v); a=(d*d+r*r-R*R)/(2*d); h=max(r*r-a*a,0)**.5; u=v/d; return p+u*a+np.array([-u[1],u[0]])*h
        c=np.array([.03*got,.066+.052*got]); w=np.array([(dL+dR)/2,.05]); h=giao(c,.792,w,D); v=giao(h,.424,w,.468); p=np.degrees(np.arctan2(v[0]-h[0],v[1]-h[1]))
        return dict(hong=(0,h[1],z0+h[0]),than=(0,p,0),coL=(.20,.05,z0+dL),coR=(-.20,.05,z0+dR),**H,dau=(0,-4 if p<100 else 10),cd=(.10,c[1],z0+c[0],3,58*got))
    A.update(coL=A['co'],coR=(-.27,.82,z0+.06)); A.pop('co')
    T=[g(.30,.30,.885),g(.50,.30,.88,.15),g(.50,.72,.85,.4),g(.93,.72,.80,.7),g(.93,1.14,.725,.9),g(1.145,1.145,.64,1)]
    k=[(0,'A'),(.4,'A'),(1.9,'0'),(2.3,'0'),(2.8,'1'),(3.3,'2'),(3.8,'3'),(4.3,'4'),(4.9,'5'),(6,'5'),(6.6,'4'),(7.1,'3'),(7.6,'2'),(8.1,'1'),(8.6,'0'),(10,'A'),(10.4,'A')]; return tap(rig,k,dict(A=A,**{str(i):t for i,t in enumerate(T)}))
def tu_the_qua(rig):
    H=dict(co=(.185,.05,.16),f=(.1,0,1),p=(0,-1,0),hinh='mo',kh=(.5,.1,-1)); A=dict(vai=(0,.50,.02),than=(0,92,0),cong=(0,-20,0),dau=(0,-24),cd=(.10,.117,-.34,14,44),goi=(.55,.1,1),**H); B=dict(vai=(0,.415,.25),than=(0,118,0),cong=(0,-26,0),dau=(0,-44),cd=(.05,.44,-.30,6,120),goi=(.62,-.35,1)); M=dict(vai=(0,.45,.16),than=(0,108,0),cong=(0,-24,0),dau=(0,-34),cd=(.075,.20,-.30,10,70),goi=(.6,-.1,1))
    return tap(rig,[(0,'A'),(.7,'A'),(1.8,'M'),(3,'B'),(6.4,'B'),(7.6,'M'),(8.6,'A'),(9,'A')],dict(A=A,M=M,B=B))
def trong_chuoi(rig):
    A=dict(vai=(0,.525,0),than=(0,-4,180),cong=(0,4,0),dau=(0,-10),nhun=(4,0),co=(-.215,.05,.06),f=(-.05,0,1),p=(0,-1,0),hinh='mo',kh=(-.6,.1,-.8),cg=(-6,0,0,20)); return tap(rig,[(0,'A'),(.6,'A'),(2,'B'),(5.4,'B'),(6.8,'A'),(7.4,'A')],dict(A=A,B=dict(vai=(0,.528,-.01),nhun=(24,0),than=(0,-2,180),dau=(0,-6),cg=(-4,0,0,32))))
