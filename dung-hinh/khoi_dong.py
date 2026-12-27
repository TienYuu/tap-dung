"""Khởi động: động tác đi hết tầm, không giữ lâu. Thế viết thẳng bằng số đo của người mẫu (that=1), thân đặt theo hai khớp vai."""
from animal_flow import *
from animal_flow import _khop
XUOI_TAY=dict(co=(.05,-.505,.03),kh=(.1,0,-1),p=(-1,0,.15))
HONG_TAY=dict(co=(.055,-.375,.0),kh=(1,-.1,-.8),f=(-.55,-.35,.75),p=(-.8,-.1,-.5))   # tay chống hông
def bang_vai(rig,q):
    """Đổi thế viết bằng hông sang viết bằng vai."""
    q=dict(q); C=euler(*q['than']); S,B=tru(rig,C@euler(*q.get('cong',(0,0,0))),C,q.get('nhun',(0,0))); q['vai']=tuple(np.asarray(q.pop('hong'),float)+(S['L']+S['R']-B['L']-B['R'])/2); return q
def tay_o(rig,q,sd,co,kh,p=0,ngua=0,f=None):
    """Một tay đặt theo trục ngực: co cổ tay tính từ khớp vai, kh hướng khuỷu, p hướng lòng bàn tay (x dương là ra ngoài), hoặc độ xoay cẳng tay. Cho f thì ngón tay chỉ theo f, còn không thì nối thẳng cẳng tay."""
    G=euler(*q['than']); d=np.array([1 if sd=='L' else -1,1,1])
    if not np.isscalar(p): p=G@(np.array(p,float)*d)
    elif sd=='R': p=-p
    r=tay_khong(rig,q,sd,_khop(rig,q,sd)[2]+G@(np.array(co)*d),G@(np.array(kh)*d),p,ngua)
    return r if f is None else {**r,'f'+sd:tuple(G@(np.array(f,float)*d))}
def hai_tay(rig,q,**k): return tay_o(rig,tay_o(rig,q,'L',**k),'R',**k)
def dung_day(rig,rong=.10,yaw=6,x=0,z=0,ha=.004,**k):
    """Đứng thẳng, chân cách giữa người `rong`, hông lệch x, hạ thấp ha."""
    fy=rig.h['foot.L'][1]; L,R=hai((rong,fy,z,yaw,0,0)); y=fy+np.sqrt(rig.leg**2-max(rong-rig.h['upperleg01.L'][0],0)**2)-ha
    return bang_vai(rig,{**dict(that=1,xoay_tron=1,hinh='thu',than=(0,0,0),cong=(0,0,0),dau=(0,0),nhun=(0,0),hong=(x,y,z-.012),cdL=L,cdR=R,goiL=(.08,0,1),goiR=(-.08,0,1)),**k})
def quy_bon(rig,**k):
    """Quỳ bốn điểm: tay dưới vai, gối dưới hông, mu bàn chân nằm trên sàn."""
    h=.055+rig.R['L']['T1']; v=.05+rig.R['L']['L1']+rig.R['L']['L2']-.006; ch=lambda s:(s*.11,.052,-.60,0,146,0)
    return {**the((0,v,.30),(0,v-h,.49),(0,-1,0),**tay(.18,.30,-.18,.30),cdL=ch(1),cdR=ch(-1),goiL=(0,-.6,1),goiR=(0,-.6,1),fL=(.05,0,1),fR=(-.05,0,1),pL=(0,-1,0),pR=(0,-1,0),khL=(.5,.1,-1),khR=(-.5,.1,-1),dau=(0,-6),nhun=(0,4),cong=(0,0,0),hinh='mo'),'goi_san':.055,**k}
def giu_hong(rig,q,H,Gp,nguc_=None,tru_='giua'):
    """Hông đứng yên ở H, chậu giữ hướng Gp, lưng cong hay vặn thì thân tự nghiêng cho vai vẫn ở chỗ cũ của q. tru_: 'giua' giữ điểm giữa hai vai, 'L'/'R' giữ vai bên tay đang chống."""
    dich=np.asarray(q['vai'],float) if tru_=='giua' else _khop(rig,q,tru_)[2]; C=euler(*q['than']); n=C[:,2] if nguc_ is None else np.asarray(nguc_,float); d=C[:,1]; q=dict(q)
    for _ in range(12):
        q['than']=than(d,n); q['cong']=tuple(ve_goc(euler(*q['than']).T@Gp)); C=euler(*q['than']); S,B=tru(rig,Gp,C,q['nhun']); g=H-(B['L']+B['R'])/2; q['vai']=tuple(g+(S['L']+S['R'])/2)
        e=(dich-(g+((S['L']+S['R'])/2 if tru_=='giua' else S[tru_])))*[1,1,0]; d=U3(d+e*1.5)
    return q
def xoay_theo(q,nguc_,Gp=None):
    """Xoay ngực quanh trục thân cho mặt trước ngực nhìn về nguc_, xương chậu giữ nguyên hướng."""
    C=euler(*q['than']); Gp=C@euler(*q.get('cong',(0,0,0))) if Gp is None else Gp; t=than(C[:,1],nguc_); return {**q,'than':t,'cong':tuple(ve_goc(euler(*t).T@Gp))}
# ---- đứng ----
def kd_nang_goi(rig):
    A=hai_tay(rig,dung_day(rig,.085,4),co=(.05,-.44,.17),kh=(.1,-.3,-1),p=(-1,0,0)); A['hinhL']=A['hinhR']='nam'
    B=dung_day(rig,.085,4,x=-.055,hinh='nam'); B=co_chan(rig,B,'L',88,3,88,8,yaw=4); B=tay_o(rig,B,'L',(.05,-.36,-.17),(.1,.1,-1),(-1,0,0)); B=tay_o(rig,B,'R',(.02,-.12,.32),(.2,-1,-.1),(-1,0,0)); P=doi(B)
    return tap(rig,nhip((0,'A'),(.5,'B'),(.2,'B'),(.5,'A'),(.5,'P'),(.2,'P'),(.5,'A')),dict(A=A,B=B,P=P),lam=.7)
def kd_nhay_dang(rig):
    def g(rong,cao,pt,tg,p,nhac=0):
        fy=rig.h['foot.L'][1]; q=dung_day(rig,rong,4+rong*14,ha=cao); L,R=hai(chan(rig,rong+.012,.105,4+rong*14,pt,nhac)); q.update(cdL=L,cdR=R,tgL=tg,tgR=tg,pn=p); return q
    X=(-1,0,.1); N=(-.1,0,1)
    A=g(.075,.012,0,(8,80,14,0),X); a=g(.17,-.055,38,(55,88,14,0),(-.6,0,.8),.03); B=g(.33,.025,0,(158,84,16,0),N)
    return tap(rig,nhip((0,'A'),(.12,'A'),(.24,'a'),(.26,'B'),(.12,'B'),(.24,'a'),(.26,'A')),dict(A=A,a=a,B=B),lam=.5)
def kd_vong_tay(rig):
    q=dung_day(rig,.11,8); e=lambda r,m,p,nh=0:{**q,'tgL':(r,m,6,0),'tgR':(r,m,6,0),'pn':p,'nhun':(nh,0)}
    K=dict(a=e(6,40,(-1,0,0)),b=e(50,2,(-1,0,0)),c=e(95,4,(-1,0,0)),d=e(140,14,(-1,0,.1),4),e=e(170,50,(-.8,0,.6),6),f=e(135,92,(-.1,0,1),4),g=e(90,104,(0,0,1)),h=e(45,112,(-.4,0,1)))
    v=[(.32,k) for k in 'bcdefgha']; n=[(.32,k) for k in 'hgfedcba']; return tap(rig,nhip((0,'a'),(.3,'a'),*v,*v,(.4,'a'),*n,*n,(.3,'a')),K,lam=.8)
def kd_dang_tay(rig):
    q=dung_day(rig,.11,8); g=lambda l,r,p,k=(0,0),c=0:{**q,'tgL':l,'tgR':r,'pn':p,'nhun':k,'than':(0,c,0)}
    A=g((84,60,12,20),(84,60,12,20),(-.6,0,1)); O=g((86,112,12,0),(86,112,12,0),(0,0,1),(0,-10),-3); C=g((96,-6,62,88),(74,-6,62,88),(-.2,0,-1),(0,10),3); D={**C,'tgL':C['tgR'],'tgR':C['tgL']}
    return tap(rig,nhip((0,'O'),(.25,'O'),(.45,'A'),(.45,'C'),(.2,'C'),(.45,'A'),(.45,'O'),(.25,'O'),(.45,'A'),(.45,'D'),(.2,'D'),(.45,'A'),(.45,'O')),dict(A=A,O=O,C=C,D=D),lam=.7)
def kd_xoay_hong(rig):
    def g(a,r=.075):
        a=np.radians(a); x,z=r*1.15*np.sin(a),r*np.cos(a); q=dung_day(rig,.17,10,ha=.03); C=q['vai']; h=np.array([0,C[1],-.012]); lech=np.array([x,0,z])
        q.update(vai=tuple(np.array(C)-lech*.12),cong=(0,np.degrees(np.arctan2(z*.9,.5)),-np.degrees(np.arctan2(x*.9,.5))),than=(0,-np.degrees(np.arctan2(z*1.12,.505)),np.degrees(np.arctan2(x*1.12,.505)))); return hai_tay(rig,q,**HONG_TAY)
    K={str(a):g(a) for a in range(0,360,45)}; K['A']=g(0,0); v=[(.36,str(a%360)) for a in range(45,361,45)]; n=[(.36,str(a%360)) for a in range(315,-1,-45)]
    return tap(rig,nhip((0,'A'),(.3,'A'),(.5,'0'),*v,*v,(.5,'A'),(.5,'0'),*n,*n,(.5,'A')),K,lam=.9)
def kd_vung_chan(rig):
    """Tường ở bên phải, đầu ngón tay phải chạm tường, vung từng chân."""
    tuong=-.80; W=lambda q:tay_o(rig,q,'R',tuple((np.array([tuong+.185,1.20,.08])-_khop(rig,q,'R')[2])@euler(*q['than'])*[-1,1,1]),(.1,-1,-.4),(0,-1,.2))
    def g(sd,h,k,nga,mui=8):
        s=1 if sd=='L' else -1; q=dung_day(rig,.09,5,x=-s*.066,than=(0,nga,0),cong=(0,-nga*.3,0),hinhR='thu',hinhL='thu'); q=co_chan(rig,q,sd,h+nga*.7,4,k,mui,yaw=s*5); q=W(q); return tay_o(rig,q,'L',(.22,-.44,-h*.0022),(.3,0,-1),(-1,0,.1))
    A=tay_o(rig,W(dung_day(rig,.09,5,hinhR='thu',hinhL='thu')),'L',(.12,-.49,.03),(.3,0,-1),(-1,0,.1)); K=dict(A=A,a=g('L',50,6,-3),b=g('L',-16,12,5),m=g('L',14,34,0,-6),c=g('R',50,6,-3),d=g('R',-16,12,5),n=g('R',14,34,0,-6))
    v=lambda f,b,m:[(.5,m),(.4,f),(.42,m),(.42,b),(.42,m),(.42,f),(.42,m),(.42,b),(.45,m),(.5,'A')]; return tap(rig,nhip((0,'A'),(.3,'A'),*v('a','b','m'),(.3,'A'),*v('c','d','n')),K,lam=.8)
TUONG=.50   # mặt tường trước người
def tay_tuong(rig,q,sd,cao=1.28,x=.19,z=TUONG): s=1 if sd=='L' else -1; q=tay_o(rig,q,sd,tuple((np.array([s*x,cao,z-.07])-_khop(rig,q,sd)[2])@euler(*q['than'])*[s,1,1]),(.45,-1,-.2),(0,0,1)); G=euler(*q['than']); return {**q,'f'+sd:(0,1,.3),'p'+sd:(0,-.3,1),'hinh'+sd:'mo'}
def kd_co_chan(rig):
    """Đứng chân trước chân sau, đẩy gối trước vượt mũi chân, gót không nhấc."""
    fy=rig.h['foot.L'][1]
    def g(sd,hz,ha,nga,pt=0,**k):
        s=1 if sd=='L' else -1; q=dict(that=1,xoay_tron=1,hinh='mo',than=(0,nga,0),cong=(0,-nga*.3,0),dau=(0,-nga*.4),nhun=(0,0),hong=(0,fy+rig.leg-ha,hz)); q['cd'+sd]=(s*.09,fy,.10,s*3,0,0); o='R' if s>0 else 'L'; q['cd'+o]=chan(rig,-s*.09,-.34+.105,-s*4,pt); q.update(goiL=(.05,0,1),goiR=(-.05,0,1)); q=bang_vai(rig,q); return tay_tuong(rig,tay_tuong(rig,q,'L'),'R')
    A=g('L',-.11,.055,6,10); B=g('L',.045,.115,4,36); C=doi(A); D=doi(B); s=dung_day(rig,.09,3,z=-.07); s=tay_tuong(rig,tay_tuong(rig,s,'L'),'R'); M={**s,'cdR':chan(rig,-.09,-.13,-3,20,.09)}; N=doi(M); n=((1,'B'),(.4,'B'),(1,'A'))
    return tap(rig,nhip((0,'A'),(.3,'A'),*((d,k) for d,k in n+n),(.4,'M'),(.5,'S'),(.4,'N0'),(.5,'C'),*((d,{'A':'C','B':'D'}[k]) for d,k in n+n),(.4,'M1'),(.5,'S'),(.4,'N1'),(.5,'A')),dict(A=A,B=B,C=C,D=D,S=s,M=M,N0={**s,'cdR':chan(rig,-.09,.10,-3,14,.09)},M1=N,N1=doi({**s,'cdR':chan(rig,-.09,.10,-3,14,.09)})),lam=.7)
# ---- sát sàn ----
def kd_ba_vai(rig):
    A={'thang':'xoay','kh':(.5,.1,-1),'nhun':(0,16),'dau':(0,-6),**van(rig,.585,58),'f':(.06,0,1),'p':(0,-1,0),'hinh':'mo'}; A['co']=(.19,.05,A['vai'][2]-.02); return tap(rig,lap(1,.5,1,.8),dict(A=A,B={**van(rig,.55,60),'thang':'xoay','nhun':(0,-16)}))
def kd_meo_bo(rig):
    A=quy_bon(rig); H=theo_hong(rig,A)['hong']; p=A['than'][1]
    def g(chau,cong_,d,nh):
        """Chậu cúi thêm `chau`, ngực cuộn cong_ so với chậu; tìm độ nghiêng cả người để vai vẫn ở trên tay."""
        q={**A,'nhun':nh,'dau':(0,d)}
        for _ in range(20):
            q['than']=(0,p+chau-cong_,0); q['cong']=(0,cong_,0); r=bang_vai(rig,{**{k:v for k,v in q.items() if k!='vai'},'hong':H}); chau+=np.clip((r['vai'][1]-A['vai'][1])*120,-6,6)
        return r
    M=g(-24,-56,34,(0,14)); B=g(14,26,-38,(0,-8)); return tap(rig,nhip((0,'A'),(.4,'A'),(1.7,'M'),(.5,'M'),(2.2,'B'),(.5,'B'),(1.7,'A')),dict(A=A,M=M,B=B))
def kd_xoay_nguc(rig):
    A=quy_bon(rig); lech=np.array([.055,0,-.045]); T={**A,'vai':tuple(np.array(A['vai'])+lech)}; H=np.array(theo_hong(rig,A)['hong'])+lech; Gp=euler(*A['than'])   # dồn người sang tay chống rồi mới nhấc tay kia
    def g(a,kh):
        r=np.radians(a); q=giu_hong(rig,{**T,'hinhR':'thu'},H,Gp,(-np.sin(r),-np.cos(r),0),'L'); q['dau']=(-a*.35,-4); return tay_o(rig,q,'R',(-.01,.135,.06),kh,(-1,.1,-.1),f=(-.25,1,-.1))
    B=g(-20,(1,-.6,.5)); C=g(40,(1,-.5,.1)); D,E=doi(B),doi(C); m=dict(B=B,C=C,D=D,E=E)
    U_=tay_o(rig,{**T,'hinhR':'thu'},'R',(.10,.10,.30),(1,-.5,-.2),(-.5,.4,.5)); V=doi(U_)
    n=lambda b,c:[(1.1,c),(.4,c),(1,b),(1.1,c),(.4,c),(1,b)]; return tap(rig,nhip((0,'A'),(.4,'A'),(.5,'T'),(.7,'U'),(.7,'B'),*n('B','C'),(.7,'U'),(.6,'T'),(.5,'A'),(.2,'A'),(.5,'T2'),(.7,'V'),(.7,'D'),*n('D','E'),(.7,'V'),(.6,'T2'),(.5,'A')),dict(A=A,T=T,T2=doi(T),U=U_,V=V,**m))
def kd_lunge_xoay(rig):
    """Từ tấm ván bước một chân lên cạnh tay, xoay ngực đưa tay cùng bên lên trần."""
    p,(cy,cz)=tam_van(rig,(.575,.30)); vai=np.array([0,.575,.30]); sau=lambda s:(s*.10,cy,cz,s*2,60,0); B=dict(fL=(.05,0,1),fR=(-.05,0,1),pL=(0,-1,0),pR=(0,-1,0),khL=(.5,.1,-1),khR=(-.5,.1,-1),hinh='mo',nhun=(0,4),goiL=(.05,-.3,1),goiR=(-.05,-.3,1),**tay(.17,.30,-.17,.30))
    P={**the(vai,(0,.575-.33,.44),(0,-1,.4),**B),'goi_san':.07,'cdL':sau(1),'cdR':sau(-1),'dau':(0,-6)}; P['than']=p['than']
    def l(nguc_,dau,**k): q=the((0,.555,.31),(0,.20,.98),(0,-1,.20),**B); q.update(goi_san=.07,cdL=(.36,rig.h['foot.L'][1],.29,12,0,0),cdR=sau(-1),goiL=(.5,.6,1),khL=(-.1,.1,-1),cong=(0,-37,0),dau=dau,**k); return giu_hong(rig,q,np.array(theo_hong(rig,q)['hong']),euler(*q['than'])@euler(*q['cong']),nguc_,'R')
    A=l((0,-1,.4),(0,-14)); M={**P,'cdL':(.33,.13,-.24,5,80,0),'goiL':(.9,-.2,1),'than':(0,P['than'][1]+16,0),'cong':(0,-38,0)}
    X=l((.72,-.5,.1),(20,-4)); X=tay_o(rig,X,'L',(.50,.03,-.02),(.2,-1,-.2),0); X['hinhL']='thu'; m=tay_o(rig,l((.35,-.85,.2),(6,-8)),'L',(-.04,.20,.29),(.6,.3,-.4),0); m['hinhL']='thu'
    a=dict(A=A,M=M,X=X,m=m); b={k+'2':doi(q) for k,q in a.items()}; n=lambda s:[(.6,'M'+s),(.7,'A'+s),(.3,'A'+s),(.7,'m'+s),(.8,'X'+s),(.9,'X'+s),(.8,'m'+s),(.7,'A'+s),(.3,'A'+s),(.6,'M'+s),(.6,'P')]
    return tap(rig,nhip((0,'P'),(.3,'P'),*n(''),(.4,'P'),*n('2')),dict(P=P,**a,**b),lam=.8)
