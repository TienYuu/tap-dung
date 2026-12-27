"""Giãn cơ: vào thế chậm, giữ yên, rồi đổi bên. Thế viết như khoi_dong.py."""
from khoi_dong import *
from animal_flow import _khop
def giu(*k):
    """Vào từng thế rồi giữ: (thế, thế sâu hơn một chút)."""
    return [x for a,b in k for x in ((1.4,a),(1.6,b),(1.4,a))]
def tay_dat(rig,q,sd,co,kh,p,f=None):
    """Tay đặt ở chỗ có thật ngoài không gian (đầu gối, sàn, tường): co, kh, p, f theo trục không gian, viết cho bên trái."""
    d=np.array([1 if sd=='L' else -1,1,1]); r=tay_khong(rig,q,sd,np.array(co)*d,np.array(kh)*d,np.array(p,float)*d); return r if f is None else {**r,'f'+sd:tuple(U3(f)*d),'p'+sd:tuple(np.array(p,float)*d)}
def ban_chan(len_,mui): z=U3(mui); y=np.asarray(len_,float); y=U3(y-z*(y@z)); return tuple(ve_goc(np.stack([np.cross(y,z),y,z],1)))   # hướng bàn chân: len_ là chiều mu bàn chân, mui là chiều mũi chân
def buong(rig,q,sd): return tay_o(rig,q,sd,(.05,-.505,.03),(.1,0,-1),(-1,0,.15))
# ---- đứng ----
def gc_co(rig):
    def g(r,sd=None):
        q=dung_day(rig,.11,7,dau=(0,0,-r)); q['nhun']=(-3 if r else 0,0); return hai_tay(rig,q,co=(.06,-.505,.02),kh=(.1,0,-1),p=(-1,0,.15))
    A=g(0); return tap(rig,nhip((0,'A'),(.5,'A'),*giu(('B','C')),(1.2,'A'),*giu(('D','E')),(1.2,'A')),dict(A=A,B=g(32),C=g(36),D=g(-32),E=g(-36)))
def gc_nguc_cua(rig):
    """Hai cẳng tay tì hai bên khung cửa, ngực đưa tới trước."""
    fy=rig.h['foot.L'][1]
    def g(z,buoc,ha=.004,cao=0,ng=0):
        q=dung_day(rig,.10,4,z=z,ha=ha,than=(0,ng,0)); q['cdR']=(-.10,fy,-.22,-4,0,0); q['cdL']=(.10,fy+cao,buoc,4,cao*200,0); return tay_dat(rig,tay_dat(rig,{**q,'hinh':'mo'},'L',(.475,1.60,.0),(.3,-1,-.1),(0,0,1)),'R',(.475,1.60,.0),(.3,-1,-.1),(0,0,1))
    A=g(-.17,-.22); M=g(-.12,.0,.02,.07); B=g(.03,.20,.045,0,2); C=g(.055,.20,.05,0,2); return tap(rig,nhip((0,'A'),(.5,'A'),(.6,'M'),(.9,'B'),(1.8,'C'),(1.8,'B'),(1.6,'C'),(1.4,'B'),(.8,'M'),(.7,'A')),dict(A=A,M=M,B=B,C=C))
def gc_vai_cheo(rig):
    q=dung_day(rig,.11,7); A=buong(rig,buong(rig,q,'L'),'R')
    def g(k): r=tay_o(rig,{**q,'nhunL':(0,8)},'L',(-.44-k*.6,-.05,.235-k*.4),(.6,-.6,.4),(0,-.4,-1)); r.pop('nhunL'); return tay_o(rig,r,'R',(-.20,-.03,.36-k),(.4,-1,.2),(0,.2,-1))
    M=tay_o(rig,tay_o(rig,q,'L',(-.12,-.12,.44),(.6,-.6,.1),(-.4,-.6,-.3)),'R',(-.02,-.24,.38),(.4,-1,.0),(-.6,.3,-.5)); B,C=g(0),g(.025)
    return tap(rig,nhip((0,'A'),(.5,'A'),(.9,'M'),*giu(('B','C')),(.9,'M'),(.9,'A'),(.3,'A'),(.9,'N'),*giu(('D','E')),(.9,'N'),(.9,'A')),dict(A=A,M=M,B=B,C=C,N=doi(M),D=doi(B),E=doi(C)))
def gc_tay_sau(rig):
    q=dung_day(rig,.11,7); A=buong(rig,buong(rig,q,'L'),'R')
    def g(k): r=tay_o(rig,{**q,'nhun':(6,0),'dau':(0,12)},'L',(.0-k,.085,-.155),(.35-k*4,1,.30),(0,-.1,1)); return tay_o(rig,r,'R',(-.335+k,.335,-.08),(.8,.3,.7),(-.2,-1,.1))
    M=tay_o(rig,tay_o(rig,{**q,'nhun':(4,0)},'L',(.10,.42,.06),(1,.2,.4),(-1,0,0)),'R',(.02,.35,.20),(1,-.3,.3),(-1,0,-.1)); S=tay_o(rig,tay_o(rig,q,'L',(.10,-.05,.42),(1,-.6,0),(-1,0,0)),'R',(.10,-.05,.42),(1,-.6,0),(-1,0,0)); B,C=g(0),g(.03)
    return tap(rig,nhip((0,'A'),(.5,'A'),(.9,'S'),(.9,'M'),*giu(('B','C')),(.9,'M'),(.9,'S'),(.9,'N'),*giu(('D','E')),(.9,'N'),(.9,'S'),(.9,'A')),dict(A=A,S=S,M=M,B=B,C=C,N=doi(M),D=doi(B),E=doi(C)))
def gc_cang_tay(rig):
    q=dung_day(rig,.11,7); A=buong(rig,buong(rig,q,'L'),'R')
    def g(n): r={**q,'than':(4,0,0),'cong':(-4,0,0),'dau':(-10,14),'nhun':(0,8)}; r=tay_o(rig,r,'L',(-.29,-.15,.385),(.7,-1,.1),(0,-1,0),ngua=n); return tay_o(rig,r,'R',(.075,-.02,.425),(1,-.5,0),(-.45,0,-.85),f=(-.85,.3,.45))
    M=tay_o(rig,tay_o(rig,q,'L',(-.20,-.20,.41),(.7,-1,.1),(0,-1,0),ngua=15),'R',(.16,-.08,.42),(1,-.6,0),(-.45,0,-.85),f=(-.85,.3,.45)); B,C=g(62),g(70)
    return tap(rig,nhip((0,'A'),(.5,'A'),(1,'M'),*giu(('B','C')),(.9,'M'),(.6,'N'),*giu(('D','E')),(.9,'N'),(1,'A')),dict(A=A,M=M,B=B,C=C,N=doi(M),D=doi(B),E=doi(C)))
def gc_dui_truoc(rig):
    """Một tay vịn tường, tay kia kéo cổ chân cùng bên về mông."""
    def g(sd,h,k,kd=0):
        s=1 if sd=='L' else -1; o='R' if s>0 else 'L'; q=dung_day(rig,.085,4,x=-s*.05,than=(0,3,0),cong=(0,-1,0)); q=co_chan(rig,q,sd,h,0,k,34,yaw=s*4); q=tay_tuong(rig,q,o,1.28,.22); a=np.array(q['cd'+sd][:3]); return q,a
    def nam_(sd,h,k,nh=(0,0)): s=1 if sd=='L' else -1; q,a=g(sd,h,k); d=rig.h['toes.L']-rig.h['foot.L']; m=a+euler(*q['cd'+sd][3:])@d*.45; return tay_khong(rig,q,sd,m+[s*.01,.055,-.055],(s*.3,.2,-1),(0,-.5,1))
    s=tay_tuong(rig,dung_day(rig,.085,4),'R',1.28,.22); S=buong(rig,s,'L'); M=buong(rig,g('L',8,95)[0],'L'); B=nam_('L',2,140); C=nam_('L',-3,143)
    D2=tay_tuong(rig,tay_tuong(rig,s,'L',1.28,.22),'R',1.28,.22); return tap(rig,nhip((0,'S'),(.4,'S'),(1,'M'),*giu(('B','C')),(1,'M'),(.9,'S'),(.7,'D'),(.7,'T'),(1,'N'),*giu(('E','F')),(1,'N'),(.9,'T'),(.7,'D'),(.7,'S')),dict(S=S,M=M,B=B,C=C,D=D2,T=doi(S),N=doi(M),E=doi(B),F=doi(C)))
def gc_bap_chan(rig):
    fy=rig.h['foot.L'][1]; Z=.0
    def g(lui,nga,ha=0):
        """Chân trái ở sau, gót áp sàn, gối thẳng."""
        q=dict(that=1,xoay_tron=1,hinh='mo',than=(0,nga,0),cong=(0,0,0),dau=(0,-nga*.5),nhun=(0,0),cdR=(-.09,fy,Z,-2,0,0),cdL=(.09,fy,Z-.43,1,0,0),goiL=(0,0,1),goiR=(-.05,0,1)); d=lui; q['hong']=(0,fy+np.sqrt((.999*rig.leg)**2-d*d)-ha,Z-.43+d); q=bang_vai(rig,q); return tay_tuong(rig,tay_tuong(rig,q,'L',1.42),'R',1.42)
    s=dung_day(rig,.09,2,z=Z-.10); s['cdL']=(.09,fy,Z,2,0,0); s['cdR']=(-.09,fy,Z,-2,0,0); S=tay_tuong(rig,tay_tuong(rig,s,'L',1.42),'R',1.42); M={**S,'cdL':chan(rig,.09,Z-.10,2,24,.07)}; B=g(.285,7); C=g(.31,8)
    return tap(rig,nhip((0,'S'),(.4,'S'),(.5,'M'),(.6,'B'),(1.6,'C'),(1.6,'B'),(1.2,'C'),(.7,'M'),(.6,'S'),(.3,'S'),(.5,'N'),(.6,'D'),(1.6,'E'),(1.6,'D'),(1.2,'E'),(.7,'N'),(.6,'S')),dict(S=S,M=M,B=B,C=C,N=doi(M),D=doi(B),E=doi(C)))
# ---- quỳ, ngồi, nằm ----
def gc_em_be(rig):
    ch=lambda s:(s*.10,.055,-.42,-s*8,152,0)
    def g(nga,cong_,co,kh,p,f=None,dau=0,H=(0,.245,-.375),nh=(0,0)): q=bang_vai(rig,dict(that=1,xoay_tron=1,hinh='mo',hong=H,than=(0,nga,0),cong=(0,cong_,0),dau=(0,dau),nhun=nh,cdL=ch(1),cdR=ch(-1),goiL=(.14,-.095,.36),goiR=(-.14,-.095,.36))); return tay_dat(rig,tay_dat(rig,q,'L',co,kh,p,f),'R',co,kh,p,f)
    A=g(4,-6,(.16,.235,-.09),(.6,.1,-1),(0,-1,.1),dau=0); M=g(62,-40,(.19,.075,.34),(.6,.3,-1),(0,-1,0),(0,0,1),4); B=g(99,-46,(.18,.045,.53),(.7,.5,-.4),(0,-1,0),(0,0,1),4,nh=(12,4)); C=g(101,-47,(.18,.045,.55),(.7,.5,-.4),(0,-1,0),(0,0,1),4,nh=(16,6))
    return tap(rig,nhip((0,'A'),(.6,'A'),(1.2,'M'),(1.2,'B'),(1.9,'C'),(1.9,'B'),(1.9,'C'),(1.4,'M'),(1.2,'A')),dict(A=A,M=M,B=B,C=C))
def gc_ran_ho_mang(rig):
    ch=lambda s:(s*.09,.06,-.12-.805,-s*2,150,0)
    def g(chau,cong_,y=.105,dau=0,nh=(0,0)): q=bang_vai(rig,dict(that=1,xoay_tron=1,hinh='mo',hong=(0,y,-.12),than=(0,chau-cong_,0),cong=(0,cong_,0),dau=(0,dau),nhun=nh,cdL=ch(1),cdR=ch(-1),goiL=(0,-1,.1),goiR=(0,-1,.1))); return tay_dat(rig,tay_dat(rig,q,'L',(.255,.05,.245),(.35,.5,-1),(0,-1,0),(.05,0,1)),'R',(.255,.05,.245),(.35,.5,-1),(0,-1,0),(.05,0,1))
    A=g(91,0,dau=-2); B=g(86,24,dau=-8,nh=(-4,-6)); C=g(85,28,dau=-10,nh=(-4,-8)); return tap(rig,nhip((0,'A'),(.6,'A'),(1.8,'B'),(1.8,'C'),(1.8,'B'),(1.8,'C'),(1.8,'A')),dict(A=A,B=B,C=C))
def gc_gap_hong(rig):
    """Chân trái quỳ, chân phải chống trước, hông đưa tới."""
    fy=rig.h['foot.L'][1]; sau=(.10,.055,-.615,0,150,0); truoc=(-.11,fy,.27,-3,0,0); K=dict(goiL=(0,-.4,1),goiR=(-.05,.2,1))
    def g(z,y,nga,cong_,tr=truoc,**k): q=bang_vai(rig,{**dict(that=1,xoay_tron=1,hinh='mo',hong=(0,y,z),than=(0,nga,0),cong=(0,cong_,0),dau=(0,0),nhun=(0,0),cdL=sau,cdR=tr),**K,**k}); return q
    def dat(q,w): return tay_dat(rig,tay_dat(rig,q,'L',(-.02,*w),(.9,-.2,-.5),(0,-1,-.1),(-.35,-.1,1)),'R',(.16,*w),(.9,-.2,-.5),(0,-1,-.1),(-.1,-.1,1))
    A=dat(g(-.19,.462,2,0),(.565,.16)); B=dat(g(-.055,.435,3,3),(.555,.19)); C=dat(g(-.035,.428,3,4),(.55,.20)); s=lambda t:(t*.10,.055,-.615,0,150,0)
    q0=g(-.20,.462,3,0,s(-1)); q0['goiR']=(0,-.4,1); Q=hai_tay(rig,q0,**HONG_TAY); qm=g(-.34,.44,10,-6,(-.13,.20,-.20,-3,40,0),hong=(.045,.44,-.34)); qm['goiR']=(-.3,.2,1); M=hai_tay(rig,qm,**HONG_TAY); X=hai_tay(rig,g(-.31,.448,7,-4),**HONG_TAY)
    return tap(rig,nhip((0,'Q'),(.4,'Q'),(.7,'M'),(.5,'X'),(.7,'A'),*giu(('B','C')),(1,'A'),(.7,'X'),(.5,'M'),(.7,'Q'),(.3,'Q'),(.7,'N'),(.5,'Y'),(.7,'D'),*giu(('E','F')),(1,'D'),(.7,'Y'),(.5,'N'),(.7,'Q')),dict(Q=Q,M=M,X=X,Y=doi(X),A=A,B=B,C=C,N=doi(M),D=doi(A),E=doi(B),F=doi(C)))
NGOI=dict(that=1,xoay_tron=1,hinh='mo',nhun=(0,0))
def gc_dui_sau(rig):
    """Ngồi, chân trái duỗi, bàn chân phải tựa vào đùi trái, gập người theo chân duỗi."""
    H=(0,.105,-.25); L=(.11,.055,-.25+.805,3,-80,0); R=(-.03,.075,.15,*ban_chan((-1,.35,0),(.25,.1,1)))
    def g(nga,cong_,w,x=0,cdL=L,cdR=R,goiL=(0,1,.2),goiR=(-1,.42,.45),dau=0,nh=(0,0)): q=bang_vai(rig,{**NGOI,'hong':H,'than':(x,nga,0),'cong':(-x*.6,cong_,0),'dau':(0,dau),'nhun':nh,'cdL':cdL,'cdR':cdR,'goiL':goiL,'goiR':goiR}); return tay_dat(rig,tay_dat(rig,q,'L',(.17,*w),(.8,.2,-.6),(-.5,-1,0)),'R',(-.05,*w),(.8,.2,-.6),(-.5,-1,0))
    A=g(6,-20,(.25,.12)); B=g(40,-46,(.185,.42),6,dau=-2,nh=(0,8)); C=g(45,-49,(.18,.455),7,dau=0,nh=(0,10)); gi=ban_chan((0,1,.3),(0,-.3,1))
    Rt=(-L[0],*L[1:3],-3,-80,0); S=g(6,-20,(.44,.02),0,L,Rt,(0,1,.2),(0,1,.2)); S=tay_dat(rig,tay_dat(rig,S,'L',(.14,.285,.10),(.8,.2,-.6),(-.2,-1,0)),'R',(.14,.285,.10),(.8,.2,-.6),(-.2,-1,0))
    return tap(rig,nhip((0,'S'),(.5,'S'),(1.1,'A'),*giu(('B','C')),(1.1,'A'),(1.1,'S'),(.2,'S'),(1.1,'D'),*giu(('E','F')),(1.1,'D'),(1.1,'S')),dict(S=S,A=A,B=B,C=C,D=doi(A),E=doi(B),F=doi(C)))
def gc_buom(rig):
    H=(0,.105,-.20); ch=lambda s:(s*.045,.070,.22,*ban_chan((s,.25,0),(0,.12,1)))
    def g(nga,cong_,w,dau=0,nh=(0,0)): q=bang_vai(rig,{**NGOI,'hong':H,'than':(0,nga,0),'cong':(0,cong_,0),'dau':(0,dau),'nhun':nh,'cdL':ch(1),'cdR':ch(-1),'goiL':(1,.55,.35),'goiR':(-1,.55,.35)}); return tay_dat(rig,tay_dat(rig,q,'L',w,(1,-.1,-.6),(-1,-.5,-.2)),'R',w,(1,-.1,-.6),(-1,-.5,-.2))
    A=g(14,-20,(.10,.15,.21)); B=g(30,-30,(.10,.15,.23),nh=(0,4)); C=g(35,-33,(.10,.15,.23),nh=(0,4)); return tap(rig,nhip((0,'A'),(.8,'A'),(1.5,'B'),(1.8,'C'),(1.8,'B'),(1.8,'C'),(1.6,'A')),dict(A=A,B=B,C=C))
NAM=dict(that=1,xoay_tron=1,hinh='mo',vai=(0,.118,-.45),than=(0,-90,0),cong=(0,0,0),dau=(0,8),nhun=(0,0))
def gc_mong(rig):
    """Nằm ngửa, cổ chân trái gác lên đùi phải, tay phải kéo sau đùi phải, tay trái đẩy nhẹ gối trái."""
    fy=rig.h['foot.L'][1]; san=dict(cdL=(.12,fy,.40,5,0,0),cdR=(-.12,fy,.40,-5,0,0),goiL=(.1,1,0),goiR=(-.1,1,0)); de=lambda q:tay_dat(rig,tay_dat(rig,q,'L',(.315,.045,-.02),(.8,-.7,-.1),(0,-1,0)),'R',(.315,.045,-.02),(.8,-.7,-.1),(0,-1,0)); A=de({**NAM,**san})
    def gac(q,t=.95,len=.095):
        """Gác cổ chân trái lên đùi phải, ngay trên gối."""
        Gp,h,_=_khop(rig,q,'R'); r=rig.R['R']; k=r['T1']; g=rig.ik(h,np.array(q['cdR'][:3]),r['T1'],r['T2'],np.array(q['goiR'],float))[0]; u=U3(g-h); n=U3(np.array([0,1,0])*u[2]*-1+np.array([0,0,1])*u[1]*1); n=n*(-1 if n[2]>0 else 1); a=h+u*k*t+n*len+[-.03,0,0]; return {**q,'cdL':(*a,*ban_chan((1,.15,0),u)),'goiL':tuple(np.array([1,0,0])-u*.7+n*.2)},h,u
    M,_,_=gac(A); M=de(M)
    def g(f,**k):
        q={**NAM,**san,**k}; q=co_chan(rig,q,'R',f,2,104,5,yaw=-5); q,h,u=gac(q); s=h+u*.27; _,hl,_=_khop(rig,q,'L'); gl=rig.ik(hl,np.array(q['cdL'][:3]),rig.R['L']['T1'],rig.R['L']['T2'],np.array(q['goiL'],float))[0]; return tay_dat(rig,tay_dat(rig,q,'L',tuple(gl+[.02,-.02,-.10]),(1,.1,-.2),(0,-.2,1),(.0,1,.3)),'R',tuple((s+[-.105,-.01,.065])*[-1,1,1]),(.8,-.6,0),(-1,.2,-.6))
    B=g(92,nhun=(0,14),cong=(0,-6,0)); C=g(100,nhun=(0,15),cong=(0,-8,0)); return tap(rig,nhip((0,'A'),(.4,'A'),(1.1,'M'),(.3,'M'),*giu(('B','C')),(1.1,'M'),(1,'A'),(.3,'A'),(1.1,'N'),(.3,'N'),*giu(('D','E')),(1.1,'N'),(1,'A')),dict(A=A,M=M,B=B,C=C,N=doi(M),D=doi(B),E=doi(C)))
def gc_xoay_lung(rig):
    """Nằm ngửa, hai gối co, thả cùng sang một bên, hai vai áp sàn."""
    def g(a,ngang,y=0,dau=0):
        q={**NAM,'vai':(0,.118,-.40),'cong':(a,0,0),'dau':(-dau,6)}; dL,dR=(2+ngang,2-ngang*.75) if a>0 else (2-ngang*.75,2+ngang) if a<0 else (2,2); q=co_chan(rig,q,'L',88,dL,88,12,dL); q=co_chan(rig,q,'R',88,dR,88,12,dR); return tay_dat(rig,tay_dat(rig,q,'L',(.70,.045,-.36),(.0,-.4,-1),(0,1,0)),'R',(.70,.045,-.36),(0,-.4,-1),(0,1,0))
    A=g(0,0); return tap(rig,nhip((0,'A'),(.5,'A'),(.4,'A'),*giu(('B','C')),(1.6,'A'),(.2,'A'),*giu(('D','E')),(1.6,'A')),dict(A=A,B=g(38,26,dau=20),C=g(42,30,dau=24),D=g(-38,26,dau=-20),E=g(-42,30,dau=-24)))
