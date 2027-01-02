"""Animal Flow, phần thêm: bò cá sấu, xoay và đá ngang có bật đổi chân, xoay ra thế vượn, bọ cạp lật, vượn đi ngang hông cao.
Dùng lại các thế và hàm của animal_flow.py; mô tả lấy từ giáo trình cấp 1 và cấp 2 của Animal Flow."""
from animal_flow import *
from animal_flow import _khop,_lat,_nhip_xoay,_da_ngang
def _mui(rig,M):
    """Thế M của bài xoay người dưới, chân trên không duỗi mũi thêm để khi co qua cổ chân không gập quá."""
    return co_chan(rig,M,'R',100,-6,118,34,0,80)
def quay(q,a,d=(0,0,0),tam=(0,0,0)):
    """Quay cả thế a độ quanh trục đứng đi qua `tam` rồi dời đi d."""
    M=euler(a); c=np.array(tam,float); P=lambda v:tuple(M@(np.asarray(v[:3],float)-c)+c+d); V=lambda v:tuple(M@np.asarray(v,float)); r=rieng(q)
    for k,v in r.items():
        if k=='vai' or k[:-1]=='co': r[k]=P(v)
        elif k[:-1]=='cd': r[k]=(*P(v),v[3]+a,*v[4:])
        elif k=='than': r[k]=tuple(ve_goc(M@euler(*v)))
        elif k[:-1] in ('f','p','kh','goi'): r[k]=V(v)
    return r
def hai_ben(q): return {**q,**{k+'2':doi(v) for k,v in q.items()}}
def af_ca_sau(rig):
    """Người là là trên sàn: một bên tay chân duỗi dài, bên kia gối co sát khuỷu, rồi đổi bên để trườn tới."""
    d=.52; HX,FX=.25,.19; y=.28
    def g(z,mo,mid=False,bay=None):
        """mo: bên đang duỗi. mid: giữa nhịp, bay: bên có tay đang đưa ra trước (chân bên kia co lên)."""
        q=rieng(the((0,y,z),(0,.10,1),(0,-1,.10),tay_thang=0,goi_san=.075,dau=(0,-16),nhun=(4,2),**SAN)); s=1 if mo=='L' else -1; o='R' if mo=='L' else 'L'; q['cong']=(0,-4,s*-9); q['vai']=(s*-.02,y,z)
        q.update({'co'+mo:(s*HX,.05,z+.47),'co'+o:(-s*HX,.05,z-.05),'kh'+mo:(s*.8,.3,-.5),'kh'+o:(-s*.45,.75,-1),'f'+mo:(s*-.1,0,1),'f'+o:(0,0,1),'cd'+mo:chan(rig,s*FX,z-1.25,s*8,66),'cd'+o:chan(rig,-s*FX,z-1.25+d,-s*36,78),'goi'+mo:(s*.25,-.4,1),'goi'+o:(-s*.6,0,1)}); return q
    def giua(z,mo):
        """Từ thế mo duỗi ở z sang bên kia duỗi ở z+d: tay bên co vươn ra trước, chân bên duỗi vòng rộng lên."""
        a,b=g(z,mo),g(z+d,'R' if mo=='L' else 'L'); o='R' if mo=='L' else 'L'; s=1 if mo=='L' else -1; q={**a}
        for k in a:
            if k in b and not isinstance(a[k],str) and np.ndim(a[k])==1: q[k]=tuple((np.array(a[k],float)+b[k])/2)
        q['co'+o]=(-s*(HX+.10),.125,z+.30); q['f'+o]=(-s*.35,-.25,1); q['p'+o]=(0,-1,-.3); c=chan(rig,s*(FX+.03),z-.98,s*30,70,.05); q['cd'+mo]=c; q['cong']=(0,-4,0); q['vai']=(s*.045,y+.02,z+d/2); q['than']=than((0,-.05,1),(0,-1,-.05)); q['goi'+mo]=(s*.7,.05,1); return q
    T=dict(a=g(0,'L'),ab=giua(0,'L'),b=g(d,'R'),bc=giua(d,'R'),c=g(2*d,'L')); u=.75; return tap(rig,nhip((0,'a'),(.7,'a'),(u,'ab'),(u,'b'),(.45,'b'),(u,'bc'),(u,'c'),(.8,'c'),(u,'bc'),(u,'b'),(.45,'b'),(u,'ab'),(u,'a'),(.5,'a')),T,lam=.7)
def _bat(rig,B):
    """Hai thế lúc đổi chân: X cả hai chân rời sàn, D chân phải đã chạm, chân trái còn co (Beast đổi)."""
    X={**B,**the((0,.545,.24),(0,-.02,.5),(0,-1,0)),'cong':(0,-24,0),'nhun':(0,8),'dau':(0,-6),'cdL':chan(rig,.10,-.40,26,100,.17),'cdR':chan(rig,-.10,-.40,-26,100,.17),'coL':(TAY_X,.13,.28),'fL':(.05,-.9,.5),'pL':(0,-.5,-.85),'goiL':(.35,-.5,1),'goiR':(-.35,-.5,1)}
    D={**B,**the((.0,.545,.27),(.0,.05,.5),(0,-1,0)),'cong':(0,-10,0),'cdR':chan(rig,-CHAN_X,-.545,-20,62),'goiR':(-.1,-.5,1),'cdL':chan(rig,.04,-.42,0,104,.17),'goiL':(.2,-.5,1)}; return dict(X=X,D=D,X2=doi(X),D2=doi(D))
def af_xoay_nhay(rig):
    """Từ Crab: vung tay, bật đổi chân trên không, rồi xoay tiếp sang Crab bên kia."""
    B,T,h=_nhip_xoay(rig); T['M']=_mui(rig,T['M']); T['M2']=doi(T['M']); J=_bat(rig,B); k=lambda a,b:((.45,'E'+a),(.42,'M'+a),(.24,'X'+a),(.2,'D'+a),(.35,'M'+b),(.42,'E'+b),(.35,'C'+b),(1,'C'+b))
    return tap(rig,nhip((0,'C'),(.8,'C'),*k('','2'),*k('2','')),{**T,**J},lam=.8)
def af_da_ngang_nhay(rig):
    """Đá ngang rồi bật đổi chân sang đá ngang bên kia."""
    B,T=_da_ngang(rig); v=T['G']['cdR']; T['G']['cdR']=(*v[:4],v[4]-3,0); T['G2']=doi(T['G']); J=_bat(rig,B); k=lambda a,b:((.32,'M'+a),(.26,'X'+a),(.2,'D'+a),(.18,'G'+b),(.26,'M'+b),(.3,'K'+b),(.9,'K'+b))
    return tap(rig,nhip((0,'B'),(.7,'B'),(.75,'G'),(.45,'M'),(.35,'K'),(.9,'K'),*k('','2'),*k('2',''),*k('','2'),(.5,'M2'),(.85,'G2'),(.95,'B'),(.4,'B')),{'B':B,**T,**J},lam=.8)
def af_xoay_vuon(rig):
    """Từ Crab xoay người dưới nhưng dồn về hai chân, kết ở thế vượn sâu, quay 180 độ."""
    _,T,h=_nhip_xoay(rig); E,M=T['E'],{**_mui(rig,T['M']),'cdL':chan(rig,CHAN_X,-.545,84,40)}; a=h-180; ch=chan(rig,CHAN_X,-.545); t=np.array([CHAN_X,0,-.545])   # ụ ngón chân trái đứng yên
    V0=vuon(rig,coL=(.20,.42,.52),coR=(-.20,.42,.52),hinh='mo',f=(.05,-.2,1),p=(0,-1,-.2)); m=euler(a); V=quay(V0,a,t-m@np.array([.19,0,.12]))
    P={**M,**the((-.04,.545,.20),(-.03,.14,.5),(.25,-1,.2)),'cong':(0,-24,0),'dau':(0,-8),'cdL':chan(rig,CHAN_X,-.545,22,70),'goiL':(.15,-.2,1),'khR':(-.5,.1,-1),'cdR':chan(rig,-.2,-.66,-14,114,0),'goiR':(-.1,-.7,1)}; P=tay_nguc(rig,P,'L',(.20,-.10,.30),(1,-.5,-.3),0)
    Q=quay({**V0,**the((0,.80,.14),(0,1,.66),(0,-.66,1)),'cong':(0,-34,0),'dau':(0,-16),'cdL':chan(rig,.19,.12,22,22),'goiL':(.55,.3,1),'goiR':(-.55,.3,1),'cdR':chan(rig,-.19,.06,-22,40,.02),'coR':(-.22,.30,.58),'coL':(.24,.44,.55)},a+20,t-euler(a+20)@np.array([.19,0,.12]))
    S=dict(E=E,M=M,P=P,Q=Q,V=V); S={k:quay(q,-h) for k,q in S.items()}; c=rieng(cua(rig)); e=quay(T['C'],-h); dd=np.array(c['coR'])-e['coR']
    for k in S: S[k]=quay(S[k],0,dd*[1,0,1])
    for q in S.values():
        for s_ in 'LR':
            v=q['cd'+s_]; q['cd'+s_]=(*v[:3],v[3]-360*round((v[3]+75)/360),*v[4:])
    k=lambda s:((.5,'E'+s),(.5,'M'+s),(.45,'P'+s),(.4,'Q'+s),(.45,'V'+s),(1.1,'V'+s),(.6,'Q'+s),(.55,'P'+s),(.55,'M'+s),(.5,'E'+s),(.45,'C'),(.8,'C')); return tap(rig,nhip((0,'C'),(.7,'C'),*k(''),*k('2')),{'C':c,**hai_ben(S)},lam=.8)
def af_bo_cap_lat(rig):
    """Bọ cạp rồi cho chân vòng qua lưng, mở người ngửa lên, đáp ở thế cua một chân duỗi."""
    A=rieng(nap(rig)); K={**A,**the((0,.555,.46),(0,-.12,1),(0,-1,0)),'cong':(0,-44,0),'cdR':chan(rig,-CHAN_X,-.545,-4,60),'goiR':(0,-.5,1),'nhun':(0,12),'dau':(0,4)}; K=co_chan(rig,K,'L',112,-16,125,20)
    M={**A,**the((0,.52,.30),(0,-.45,.9),(0,-.9,-.45)),'cong':(8,-10,0),'cdR':chan(rig,-CHAN_X,-.545,-10,54),'goiR':(-.1,0,1),'nhun':(4,4)}; M=co_chan(rig,M,'L',62,44,110,30,20)
    S={**M,**the((0,.47,.19),(0,-.55,.80),(0,-.80,-.55)),'cong':(22,10,0),'cdR':chan(rig,-CHAN_X,-.545,-10,58),'goiR':(-.3,0,1),'dau':(0,-4),'nhun':(10,0)}; S=co_chan(rig,S,'L',2,34,92,40,24)
    C0=rieng(cua(rig,.06)); p=np.array([-TAY_X,.05,.475]); g=lambda v:np.degrees(np.arctan2(v[0],v[2])); ch=np.array([-CHAN_X,0,-.545]); r0=np.array([-CHAN_X-.02,0,.72]); h=g(p-ch)-g(np.array(C0['coR'])-r0)
    _,hg,_=_khop(rig,C0,'L'); x,yc=.16,.088; L=1.0*rig.leg; C0['cdL']=(x,yc,hg[2]+np.sqrt(L*L-(hg[1]-yc)**2-(hg[0]-x)**2)+.05,8,-24,0); C0['goiL']=(.1,1,.2); C0=tay_nguc(rig,C0,'L',(.03,.0,.29),(1,-.5,0),0)
    F=quay(C0,h,p*[1,0,1]-euler(h)@(np.array(C0['coR'])*[1,0,1])); F['cdR']=chan(rig,-CHAN_X,-.545,h-6,0)
    O={**S,**the((-.15,.555,.33),(-.10,-.18,.9),(1,-.25,-.1)),'cong':(8,6,0),'cdR':chan(rig,-CHAN_X,-.545,-10,46),'goiR':(.25,.1,.8),'dau':(0,-4),'nhun':(0,0)}; O=co_chan(rig,O,'L',0,42,84,30,20,40); O=tay_nguc(rig,O,'L',(.05,-.10,.32),(1,-.5,0),0)
    P={**O,**the((-.27,.56,.42),(-.12,.42,.8),(.75,.62,-.3)),'cong':(22,8,0),'cdR':chan(rig,-CHAN_X,-.545,108,20),'goiR':(.8,.8,-.3)}; P=co_chan(rig,P,'L',4,28,52,20,10,110); v=P['cdL']; P['cdL']=(v[0],max(v[1],.20),*v[2:]); P=tay_nguc(rig,P,'L',(.04,-.04,.30),(1,-.5,0),0)
    S1=tay_khong(rig,{**S,'than':than((-.03,-.48,.84),(.3,-.84,-.45)),'vai':(-.05,.50,.22),'cdR':chan(rig,-CHAN_X,-.545,-32,54),'goiR':(-.2,0,1)},'L',(.13,.22,.46),(1,.1,-.6),0)
    k=lambda s:((.9,'K'+s),(.25,'K'+s),(.7,'M'+s),(.7,'S'+s),(.5,'S'+s),(.28,'T'+s),(.45,'O'+s),(.45,'P'+s),(.45,'F'+s),(1.1,'F'+s),(.5,'P'+s),(.5,'O'+s),(.45,'T'+s),(.3,'S'+s),(.7,'M'+s),(.7,'K'+s),(.9,'A'),(.5,'A')); return tap(rig,nhip((0,'A'),(.6,'A'),*k(''),*k('2')),{'A':A,**hai_ben(dict(K=K,M=M,S=S,T=S1,O=O,P=P,F=F))},lam=.8)
def af_vuon_cao(rig):
    """Vượn đi ngang, hông bay lên trên vai, gót sát mông, chân sau đáp trước với gối gần thẳng."""
    c=.19; X=4*c-.02; HT=dict(hinh='mo',f=(.05,-.2,1),p=(0,-1,-.2)); mo=lambda x:vuon(rig,x,tay_thang=0,coL=(x+.20,.42,.52),coR=(x-.20,.42,.52),**HT); A=rieng(mo(0)); E=rieng(mo(X))
    def sang(x,s):
        q=lambda **k:{**A,**k}; tr=rieng(dict(f=(.03,0,1),p=(0,-1,0),kh=(.6,.1,-1),nhun=(4,8),dau=(0,-6))); g=lambda v:x+s*v; dn,sau=('L','R') if s>0 else ('R','L'); H_={'co'+dn:(g(3*c),.05,.40),'co'+sau:(g(c),.05,.40)}
        F=lambda b,v,yaw,pt,nh=0,z=.12:{'cd'+b:chan(rig,g(v),z,(1 if b=='L' else -1)*yaw,pt,nh)}
        H=q(**the((g(1.5*c),.56,.33),(s*.12,.36,.9),(0,-.9,.36)),cong=(0,-43,0),**H_,**F(dn,c,22,40),**F(sau,-.75*c,30,54),**{'goi'+sau:(s*-.6,.2,.8),'goi'+dn:(s*.55,.3,1)},**tr)
        R=q(**the((g(1.8*c),.55,.40),(0,-.40,.9),(0,-.9,-.40)),cong=(0,-50,0),**H_,**F(dn,1.3*c,8,80,.0,-.08),**F(sau,.1*c,8,82,.02,-.08),**{'goi'+dn:(s*.3,0,1),'goi'+sau:(-s*.3,0,1)},**tr)
        J=q(**the((g(2*c),.545,.40),(0,-1,.16),(0,-.16,-1)),cong=(0,-26,0),**H_,**tr); J=co_chan(rig,co_chan(rig,J,'L',88,10,138,20),'R',88,10,138,20)
        J0=q(**the((g(1.9*c),.545,.40),(0,-.78,.62),(0,-.62,-.78)),cong=(0,-44,0),**H_,**tr); J0=co_chan(rig,co_chan(rig,J0,'L',108,10,140,16),'R',108,10,140,16)
        J1=q(**the((g(2.15*c),.545,.41),(0,-.84,.55),(0,-.55,-.84)),cong=(0,-34,0),**H_,**tr); J1=co_chan(rig,co_chan(rig,J1,dn,96,10,118,24),sau,92,6,64,10)
        J,J0,J1=({**x,'thang':1,'gap':10} for x in (J,J0,J1))
        K=q(**the((g(2.35*c),.545,.41),(-s*.05,-.62,.80),(0,-.80,-.62)),cong=(0,-44,0),**H_,**F(sau,3*c-.02,14,42),**F(dn,3.7*c,16,66,.20,-.10),**{'goi'+sau:(0,0,1),'goi'+dn:(s*.4,.1,1)},**tr)
        N=q(**the((g(3.3*c),.59,.31),(-s*.10,.34,.9),(0,-.9,.34)),cong=(0,-44,0),**{'co'+dn:(g(3.3*c),.14,.42),'co'+sau:(g(1.9*c),.17,.42)},**F(dn,5*c-.02,22,26),**F(sau,3*c-.02,22,20),**tr); return dict(H=H,R=R,J=J,I=J1,O=J0,K=K,N=N)
    a,b=sang(0,1),sang(X,-1); k=lambda s,z:((.8,s+'H'),(.15,s+'H'),(.3,s+'R'),(.2,s+'O'),(.2,s+'J'),(.12,s+'J'),(.2,s+'I'),(.2,s+'K'),(.4,s+'N'),(.85,z),(.9,z))
    return tap(rig,nhip((0,'A'),(.7,'A'),*k('a','E'),*k('b','A')),dict(A=A,E=E,**{'a'+k:v for k,v in a.items()},**{'b'+k:v for k,v in b.items()}),lam=.7)
