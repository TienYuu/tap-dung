"""Animal Flow: các thế sát sàn, theo giáo trình cấp 1 của Animal Flow. Số đo dùng thẳng của người mẫu (that=1).
Thế nào cũng viết bằng vai (điểm giữa hai khớp vai), hướng từ hông lên vai (dau) và hướng ngực nhìn (nguc)."""
from the_tap import *
TAY_X,CHAN_X=.18,.11
SAN=dict(p=(0,-1,0),hinh='mo')
def U3(v): return np.asarray(v,float)/np.linalg.norm(v)
def than(dau,nguc):
    """Hướng thân cho kênh `than` từ hai hướng dễ hình dung."""
    y=U3(dau); z=np.asarray(nguc,float); z=U3(z-y*(z@y)); return tuple(ve_goc(np.stack([np.cross(y,z),y,z],1)))
def chan(rig,x,z,yaw=0,pt=0,nhac=0):
    """Bàn chân có ụ ngón chân đứng ở (x, z), mũi quay về yaw, gót nhấc pt độ. Trả về kênh cd. Gót lên xuống hay xoay thì ụ ngón chân vẫn đứng yên."""
    d=rig.h['toes.L']-rig.h['foot.L']; a=np.array([x,rig.h['toes.L'][1]+nhac+max(pt-74,0)*.002,z])-euler(yaw,pt)@d; return (*a,yaw,pt,0)
def the(vai_,len_,nguc_,**k): return {**dict(that=1,xoay_tron=1,goi_san=.085,tay_thang=8,vai=tuple(vai_),than=than(len_,nguc_)),**k}
def hai(v): return v,(-v[0],*v[1:3],-v[3],v[4],-v[5])
def tay(xL,zL,xR,zR,yL=.05,yR=.05): return dict(coL=(xL,yL,zL),coR=(xR,yR,zR))
def doi(q):
    """Soi gương một thế sang bên kia."""
    r={}
    for k,v in q.items():
        n=k[:-1]+{'L':'R','R':'L'}[k[-1]] if k[-1] in 'LR' else k
        if n[:-1]=='cd': v=hai(v)[1]
        elif n in ('than','cong'): v=(-v[0],v[1],-v[2])
        elif n=='dau': v=(-v[0],v[1])
        elif n=='vai' or n[:-1] in ('co','f','p','kh','goi'): v=(-v[0],*v[1:])
        r[n]=v
    return r
def _khop(rig,q,sd):
    """Hướng chậu, khớp háng và khớp vai (chưa tính nhịp vai) của một thế viết bằng vai."""
    Gc=euler(*q['than']); Gp=Gc@euler(*q.get('cong',(0,0,0))); S,H=tru(rig,Gp,Gc,q.get('nhun',(0,0))); g=np.asarray(q['vai'],float)-(S['L']+S['R'])/2; return Gp,g+H[sd],g+S[sd]
def co_chan(rig,q,sd,gap,dang,gap_goi,duoi=0,xoay=0,yaw=0):
    """Chân trên không: đặt bằng góc khớp (gập háng, dang, gập gối, duỗi mũi chân, xoay ngoài). yaw: hướng mũi chân ở mốc trước, để bàn chân không quay vòng."""
    Gp,h,_=_khop(rig,q,sd); r=rig.R[sd]; t,s,g,F=huong_chan((gap,dang,gap_goi,duoi,xoay),1 if sd=='L' else -1); a=h+Gp@(t*r['T1']+s*r['T2']); y,p,l=ve_goc(Gp@F)
    k=min(((y+360*i,p,l+360*j) for i in (-1,0,1) for j in (-1,0,1)),key=lambda v:abs(v[0]-yaw)+abs(v[2])); k2=min(((y+180+360*i,180-p,l+180+360*j) for i in (-1,0,1) for j in (-2,-1,0,1)),key=lambda v:abs(v[0]-yaw)+abs(v[2]))
    return {**q,'cd'+sd:(*a,*min(k,k2,key=lambda v:abs(v[0]-yaw)+abs(v[2]))),'goi'+sd:tuple(Gp@g)}
def tay_khong(rig,q,sd,co,kh,p,ngua=0):
    """Tay trên không: cổ tay ở co, khuỷu về hướng kh, bàn tay nối thẳng cẳng tay rồi ngửa ra mu ngua độ. p: hướng lòng bàn tay, hoặc một số là độ xoay cẳng tay tính từ thế ngón cái theo nếp khuỷu."""
    v=_khop(rig,q,sd)[2]; r=rig.R[sd]; e,w=rig.ik(v,np.asarray(co,float),r['L1'],r['L2'],np.asarray(kh,float)); f=U(w-e); p=rot(f,p)@rig.canh_tay(r,dict(pole=kh,wr=w),euler(*q['than']),v,e,w)[4]@r['p'] if np.isscalar(p) else np.asarray(p,float); p=U(p-f*(f@p)); a=np.radians(ngua); return {**q,'co'+sd:tuple(co),'kh'+sd:tuple(kh),'f'+sd:tuple(f*np.cos(a)-p*np.sin(a)),'p'+sd:tuple(p*np.cos(a)+f*np.sin(a))}
def tay_nguc(rig,q,sd,co,kh,p=0,ngua=0):
    """Như tay_khong nhưng co tính từ khớp vai, co và kh theo hướng của ngực (x ra ngoài, y lên đầu, z ra trước ngực)."""
    G=euler(*q['than']); d=np.array([1 if sd=='L' else -1,1,1]); return tay_khong(rig,q,sd,_khop(rig,q,sd)[2]+G@(np.array(co)*d),G@(np.array(kh)*d),p,ngua)
def rieng(q):
    """Tách các kênh chung hai bên thành từng bên, để mỗi bên đặt riêng được."""
    q=dict(q)
    for k in ('f','p','kh','goi'):
        if k in q: v=np.array(q.pop(k),float); q.setdefault(k+'L',tuple(v)); q.setdefault(k+'R',tuple(v*[-1,1,1]))
    return q
# ---- thế gốc, đầu về phía +z ----
def gau(rig,goi_cao=.010,z=0,**k):
    """Beast: tay dưới vai, gối dưới hông và cách sàn goi_cao."""
    h=.055+goi_cao+rig.R['L']['T1']; v=.05+rig.R['L']['L1']+rig.R['L']['L2']-.006; L,R=hai(chan(rig,CHAN_X,z-.545,0,74)); return the((0,v,z+.30),(0,v-h,.50),(0,-1,0),**tay(TAY_X,z+.30,-TAY_X,z+.30),cdL=L,cdR=R,goi=(0,-.6,1),f=(.05,0,1),kh=(.5,.1,-1),dau=(0,-6),nhun=(0,6),**SAN)|k
def nap(rig,**k):
    """Loaded Beast: hông lùi về gót, gối mở, đầu lọt giữa hai tay."""
    L,R=hai(chan(rig,CHAN_X,-.545,4,66)); return the((0,.315,.03),(0,-.07,1),(0,-1,0),cong=(0,-14,0),**tay(TAY_X,.475,-TAY_X,.475),cdL=L,cdR=R,goi=(.62,-.45,1),f=(.05,0,1),kh=(.6,.1,-.6),dau=(0,-4),nhun=(14,4),**SAN)|k
def cua(rig,hong=.035,z=0,**k):
    """Crab: ngồi chống tay sau lưng, ngón tay chỉ ra sau, hông nhấc khỏi sàn. Mặt quay về phía +z."""
    v=.05+rig.R['L']['L1']+rig.R['L']['L2']-.012; L,R=hai(chan(rig,CHAN_X+.02,z+.555,6,0)); return the((0,v,z-.27),(0,v-.105-hong,-.29),(0,.55,1),**tay(.21,z-.29,-.21,z-.29),cdL=L,cdR=R,goi=(.1,1,.4),f=(.25,0,-1),kh=(.6,.1,-1),dau=(0,-2),nhun=(-4,-8),**SAN)|k
def nhip(*k):
    """Danh sách (giây của đoạn, tên thế) thành mốc thời gian."""
    t=0; o=[]
    for d,n in k: t+=d; o.append((round(t,3),n))
    return o
# ---- cổ tay, giữ yên ----
def af_co_tay(rig):
    h=.055+rig.R['L']['T1']; v=.05+rig.R['L']['L1']+rig.R['L']['L2']-.01; ch=lambda s:(s*.11,.052,-.60,0,150,0); A=the((0,v,.27),(0,v-h+.05,.49),(0,-1,0),**tay(.19,.30,-.19,.30),cdL=ch(1),cdR=ch(-1),goi=(0,-.6,1),f=(.12,0,-1),kh=(1,.1,-.4),dau=(0,-6),**SAN)
    A['goi_san']=.055; B=the((0,v-.02,.14),(0,v-.02-.40,.42),(0,-1,0)); C=the((0,v,.31),(0,v-h+.055,.49),(0,-1,0)); return tap(rig,nhip((0,'A'),(.5,'A'),(1.7,'B'),(1.2,'B'),(1.7,'C'),(.5,'C'),(1.7,'B'),(1.2,'B'),(1.7,'A'),(.5,'A')),dict(A=A,B=B,C=C))
def af_gau_tinh(rig):
    K=gau(rig,0,goi_san=.06); B=gau(rig); L=B['cdL']; T=dict(coL=(TAY_X,.105,.30),cdR=chan(rig,-CHAN_X,-.545,0,74,.05)); P={**B,**doi(T)}; T={**B,**T}
    return tap(rig,nhip((0,'K'),(.8,'K'),(1,'B'),(2.4,'B'),(.9,'T'),(1.4,'T'),(.9,'B'),(.8,'B'),(.9,'P'),(1.4,'P'),(.9,'B'),(.6,'B'),(1,'K'),(.5,'K')),dict(K=K,B=B,T=T,P=P))
def af_cua_tinh(rig):
    K=cua(rig,0); B=cua(rig); T=dict(vai=tuple(np.array(B['vai'])+[-.08,0,0]),coL=(.21,.095,-.29),cdR=chan(rig,-CHAN_X-.02,.555,-6,0,.05)); P={**B,**doi(T)}; T={**B,**T}
    return tap(rig,nhip((0,'K'),(.8,'K'),(1,'B'),(2.4,'B'),(.9,'T'),(1.4,'T'),(.9,'B'),(.8,'B'),(.9,'P'),(1.4,'P'),(.9,'B'),(.6,'B'),(1,'K'),(.5,'K')),dict(K=K,B=B,T=T,P=P))
# ---- kéo giãn theo thế ----
def af_gau_nap(rig):
    A=nap(rig); L,R=hai(chan(rig,CHAN_X,-.545,2,74)); B={**A,**the((0,.545,.50),(0,.05,1),(0,-1,0)),'cong':(0,-24,0),'cdL':L,'cdR':R,'goi':(.1,-.6,1),'nhun':(0,12),'dau':(0,0),'kh':(.5,.1,-1)}
    return tap(rig,nhip((0,'A'),(1,'A'),(1.8,'B'),(1,'B'),(1.8,'A'),(1,'A')),dict(A=A,B=B))
def dinh(rig,**k):
    """Peak: hông lên cao nhất, tay, lưng thẳng một hàng, gối duỗi, gót cao."""
    L,R=hai(chan(rig,CHAN_X,-.545,2,46)); return {**nap(rig),**the((0,.476,.20),(0,-.59,.80),(0,-.8,-.59)),'cong':(0,-4,0),'cdL':L,'cdR':R,'goi':(.05,0,1),'nhun':(12,0),'dau':(0,0),'kh':(.7,.2,-.6)}|k
def af_song_lung(rig):
    T=tay(TAY_X,.50,-TAY_X,.50); A=nap(rig,goi_san=.075,vai=(0,.315,.05),**T); D=dinh(rig,vai=(0,.458,.195),**T); D.update(than=than((0,-.72,.70),(0,-.70,-.72)),cdL=chan(rig,CHAN_X,-.545,2,56),cdR=chan(rig,-CHAN_X,-.545,-2,56)); L,R=hai(chan(rig,CHAN_X,-.545,2,70)); F={**A,**the((0,.555,.54),(0,-.12,1),(0,-1,-.1)),'cong':(0,-42,0),'cdL':L,'cdR':R,'goi':(.05,-.5,1),'nhun':(0,14),'dau':(0,16),'kh':(.5,.1,-1)}
    L,R=hai(chan(rig,CHAN_X,-.545,2,74)); E={**F,**the((0,.565,.60),(0,.9,.7),(0,-.7,.9)),'cong':(0,38,0),'cdL':L,'cdR':R,'nhun':(-8,-8),'dau':(0,-36)}
    return tap(rig,nhip((0,'A'),(.7,'A'),(1.5,'D'),(.7,'D'),(1.4,'F'),(1.4,'E'),(1.1,'E'),(1.4,'F'),(1.7,'D'),(.5,'D'),(1.5,'A'),(.6,'A')),dict(A=A,D=D,F=F,E=E))
def vuon(rig,x=0,z=0,**k):
    """Deep Ape: ngồi xổm sâu, cả bàn chân trên sàn, ngực mở."""
    L=chan(rig,x+.19,z+.12,22,0); R=chan(rig,x-.19,z+.12,-22,0); return the((x,.70,z+.06),(0,1,.62),(0,-.6,1),cong=(0,-22,0),cdL=L,cdR=R,goi=(.55,.3,1),kh=(.8,-.2,-.6),dau=(0,-22),**k)
def af_vuon_mo(rig):
    H=dict(hinh='mo'); A=vuon(rig,**H,coL=(.045,.20,.45),coR=(-.045,.20,.45),f=(.0,-.5,1),p=(1,0,0)); A.update(vai=(0,.60,.16),than=than((0,.8,.75),(0,-.75,.8)),cong=(0,-32,0),dau=(0,6),kh=(1,.4,0),nhun=(4,14))
    L,R=hai(chan(rig,.19,.12,26,52)); M={**A,'vai':(0,.76,.09),'than':than((0,1,.3),(0,-.3,1)),'cong':(0,-14,0),'cdL':chan(rig,.19,.12,24,26),'cdR':chan(rig,-.19,.12,-24,26),'goi':(.7,.1,1),'dau':(0,-6),'nhun':(0,6)}
    A,M=rieng(A),rieng(M); M=tay_khong(rig,M,'L',(.42,.52,.48),(.4,-1,-.3),0); M=tay_khong(rig,M,'R',(-.42,.52,.48),(-.4,-1,-.3),0)
    B={**A,'vai':(0,.865,.0),'than':than((0,1,-.10),(0,.10,1)),'cong':(0,8,0),'cdL':L,'cdR':R,'goi':(.85,-.3,1),'coL':(.655,.845,-.04),'coR':(-.655,.845,-.04),'f':(1,0,-.1),'p':(0,1,.15),'kh':(0,-1,-.3),'dau':(0,-8),'nhun':(0,-10)}
    B=rieng(B)
    for sd,x in (('L',1),('R',-1)): B=tay_khong(rig,B,sd,(x*.665,.845,-.04),(0,-1,-.4),(0,1,.1))
    return tap(rig,nhip((0,'A'),(1,'A'),(1.1,'M'),(1.1,'B'),(1.4,'B'),(1.1,'M'),(1.1,'A'),(.8,'A')),dict(A=A,M=M,B=B))
def af_cua_vuon(rig):
    A=rieng(cua(rig)); O={**A,'vai':tuple(np.array(A['vai'])+[-.068,.0,0])}; O=tay_khong(rig,O,'L',(.27,.13,-.24),(.6,.1,-1),0,40); P={**A,**the((-.05,.56,-.28),(0,.95,-1),(-.7,.9,.75)),'cong':(0,6,0),'nhun':(0,-4)}; P=tay_khong(rig,P,'L',(.20,.62,.05),(1,-.6,-.2),0); P['khR']=(0,.1,-1)
    H={**A,**the((-.05,.61,-.29),(0,.28,-1),(-.95,.6,.2)),'cong':(30,12,0),'nhun':(0,-4),'dau':(0,-4)}; H=tay_khong(rig,H,'L',(.06,.93,-.33),(1,-.1,.5),0); H['khR']=(.5,.1,-.85)
    B={**H,**the((-.08,.62,-.30),(-.03,.25,-1),(-.95,.32,.12)),'cong':(42,12,0),'dau':(-26,-6)}; B=tay_khong(rig,B,'L',(-.17,.90,-.74),(.6,.8,-.2),0); B['khR']=(.8,.1,-.6)
    q=dict(O=O,P=P,H=H,B=B); return tap(rig,nhip((0,'A'),(.6,'A'),(.5,'O'),(.7,'P'),(.8,'H'),(1.2,'B'),(1.1,'B'),(1.1,'H'),(.8,'P'),(.7,'O'),(.5,'A'),(.6,'A'),(.5,'O2'),(.7,'P2'),(.8,'H2'),(1.2,'B2'),(1.1,'B2'),(1.1,'H2'),(.8,'P2'),(.7,'O2'),(.5,'A'),(.4,'A')),dict(A=A,**q,**{k+'2':doi(v) for k,v in q.items()}))
def af_bo_cap(rig):
    A=rieng(nap(rig)); K={**A,**the((0,.555,.46),(0,-.12,1),(0,-1,0)),'cong':(0,-44,0),'cdR':chan(rig,-CHAN_X,-.545,-4,60),'goiR':(0,-.5,1),'nhun':(0,12),'dau':(0,4)}; K=co_chan(rig,K,'L',112,-16,125,20)
    M={**A,**the((0,.52,.30),(0,-.45,.9),(0,-.9,-.45)),'cong':(8,-10,0),'cdR':chan(rig,-CHAN_X,-.545,-10,54),'goiR':(-.1,0,1),'nhun':(4,4)}; M=co_chan(rig,M,'L',62,44,110,30,20)
    S={**M,**the((0,.47,.19),(0,-.55,.80),(0,-.80,-.55)),'cong':(22,10,0),'cdR':chan(rig,-CHAN_X,-.545,-22,58),'goiR':(-.2,0,1),'dau':(0,-4),'nhun':(10,0)}; S=co_chan(rig,S,'L',2,34,92,40,24)
    q=dict(K=K,M=M,S=S); return tap(rig,nhip((0,'A'),(.6,'A'),(1.1,'K'),(.4,'K'),(.9,'M'),(.9,'S'),(1,'S'),(.9,'M'),(.9,'K'),(1.1,'A'),(.7,'A'),(1.1,'K2'),(.4,'K2'),(.9,'M2'),(.9,'S2'),(1,'S2'),(.9,'M2'),(.9,'K2'),(1.1,'A'),(.4,'A')),dict(A=A,**q,**{k+'2':doi(v) for k,v in q.items()}))
def af_gau_vuon(rig):
    A=rieng(nap(rig)); D={**rieng(dinh(rig)),'cong':(0,-14,0)}; D=co_chan(rig,D,'L',118,6,138,30); F={**A,**the((0,.565,.49),(0,-.12,1),(0,-1,-.1)),'cong':(0,-38,0),'cdR':chan(rig,-CHAN_X,-.545,-2,62),'goiR':(0,-.4,1),'nhun':(0,14),'dau':(0,-6),'khL':(.35,.1,-1),'khR':(-.35,.1,-1)}; F=co_chan(rig,F,'L',126,38,138,30,24)
    q=dict(D=D,F=F); return tap(rig,nhip((0,'A'),(.6,'A'),(1.7,'D'),(.4,'D'),(1.4,'F'),(1.1,'F'),(1.7,'D'),(1.7,'A'),(.7,'A'),(1.7,'D2'),(.4,'D2'),(1.4,'F2'),(1.1,'F2'),(1.7,'D2'),(1.7,'A'),(.4,'A')),dict(A=A,**q,**{k+'2':doi(v) for k,v in q.items()}))
# ---- di chuyển ----
def _di(rig,goc,buoc,tay_chan,d,nua=.42):
    """Bò chéo: tay này cùng chân kia. buoc: (cặp đi, chỗ mới của hai cặp tính bằng nấc). tay_chan(a, b, cặp đang nhấc) trả về cả thế."""
    day=[(0,'0'),(.5,'0')]; T={'0':goc}; t=.5; vi=[(0,0)]
    for c,(a,b) in buoc: vi.append((a,b))
    for i,(c,(a,b)) in enumerate(buoc):
        a0,b0=vi[i]; T[f'm{i}']=tay_chan((a0+a)/2*d,(b0+b)/2*d,c); T[f's{i}']=tay_chan(a*d,b*d,None); t+=nua; day.append((t,f'm{i}')); t+=nua; day.append((t,f's{i}')); t+=.16; day.append((t,f's{i}'))
    day.append((t+.5,f's{len(buoc)-1}')); return tap(rig,day,T,lam=.8)
BUOC=[('A',(1,0)),('B',(1,2)),('A',(3,2)),('B',(3,3)),('A',(2,3)),('B',(2,1)),('A',(0,1)),('B',(0,0))]   # tiến ba nấc rồi lùi về
def af_gau_di(rig):
    def f(a,b,c):   # cặp A: tay trái chân phải; cặp B: tay phải chân trái
        m=(a+b)/2; q=gau(rig,.004,m); q['vai']=tuple(np.array(q['vai'])+[{'A':-.05,'B':.05}.get(c,0),0,0]); n=lambda x:.055 if c==x else 0; q.update(tay(TAY_X,.30+a,-TAY_X,.30+b,.05+n('A'),.05+n('B')),cdR=chan(rig,-CHAN_X,-.545+a,0,74,n('A')*.8),cdL=chan(rig,CHAN_X,-.545+b,0,74,n('B')*.8)); return q
    return _di(rig,gau(rig,.004),BUOC,f,.10)
def af_cua_di(rig):
    def f(a,b,c):
        m=(a+b)/2; q=cua(rig,.035,m); q['vai']=tuple(np.array(q['vai'])+[{'A':-.075,'B':.075}.get(c,0),0,0]); n=lambda x:.055 if c==x else 0; q.update(tay(.21,-.29+a,-.21,-.29+b,.05+n('A'),.05+n('B')),cdR=chan(rig,-CHAN_X-.02,.555+a,-6,-8 if c=='A' else 0,n('A')),cdL=chan(rig,CHAN_X+.02,.555+b,6,-8 if c=='B' else 0,n('B'))); return q
    return _di(rig,cua(rig),BUOC,f,.08)
def af_vuon_ngang(rig):
    c=.19; X=4*c-.02; HT=dict(hinh='mo',f=(.05,-.2,1),p=(0,-1,-.2)); mo=lambda x:vuon(rig,x,tay_thang=0,coL=(x+.20,.42,.52),coR=(x-.20,.42,.52),**HT); A=mo(0); E=mo(X)
    def sang(x,s):
        """Từ chỗ x sang bên s một nhịp: tay đặt trước, chân sau theo rồi tới chân trước."""
        q=lambda **k:{**A,**k}; tr=dict(f=(.03,0,1),p=(0,-1,0),kh=(.6,.1,-1),nhun=(0,10),dau=(0,-14)); g=lambda v:x+s*v; dn,sau=('L','R') if s>0 else ('R','L'); y=.555
        def T(co=(0,0)): return {'co'+dn:(g(3*c),.05+co[0],.36),'co'+sau:(g(c),.05+co[1],.36)}
        F=lambda b,v,yaw,pt,nh=0,z=.12:{'cd'+b:chan(rig,g(v),z,(1 if b=='L' else -1)*yaw,pt,nh)}
        H=q(**the((g(1.5*c),.56,.33),(s*.12,.36,.9),(0,-.9,.36)),cong=(0,-43,0),**T(),**F(dn,c,22,34),**F(sau,-.75*c,30,48),**{'goi'+sau:(s*-.6,.2,.8),'goi'+dn:(s*.55,.3,1)},**tr)
        J=q(**the((g(2*c),y,.40),(0,-.12,1),(0,-1,-.1)),cong=(0,-58,0),**T(),**F(dn,2.45*c,10,80,.09,-.10),**F(sau,1.6*c,10,80,.07,-.10),**{'goi'+dn:(s*.2,-.3,1),'goi'+sau:(-s*.2,-.3,1)},**tr)
        K=q(**the((g(2.45*c),.545,.36),(-s*.05,.08,.95),(0,-.95,.08)),cong=(0,-54,0),**T(),**F(dn,3.8*c,16,54,.06,.0),**F(sau,3*c-.02,20,40),**tr)
        N=q(**the((g(3.4*c),.59,.30),(-s*.12,.38,.9),(0,-.9,.38)),cong=(0,-44,0),**{'co'+dn:(g(3.3*c),.12,.38),'co'+sau:(g(1.9*c),.15,.38)},**F(dn,5*c-.02,22,26),**F(sau,3*c-.02,22,20),**tr); return dict(H=H,J=J,K=K,N=N)
    a,b=sang(0,1),sang(X,-1); n=((.8,'H'),(.35,'J'),(.3,'K'),(.4,'N'),(.8,'E'))
    return tap(rig,nhip((0,'A'),(.7,'A'),(.8,'aH'),(.2,'aH'),(.36,'aJ'),(.32,'aK'),(.4,'aN'),(.9,'E'),(.9,'E'),(.8,'bH'),(.2,'bH'),(.36,'bJ'),(.32,'bK'),(.4,'bN'),(.9,'A'),(.5,'A')),dict(A=A,E=E,**{'a'+k:v for k,v in a.items()},**{'b'+k:v for k,v in b.items()}),lam=.7)
def af_ech(rig):
    d=.44; H=dict(hinh='mo',f=(.03,0,1),p=(0,-1,0),kh=(.5,.1,-1),nhun=(0,6)); T={}
    def g(z):
        A={**vuon(rig,0,z),'tay_thang':0,**H,**the((0,.585,z+.245),(0,.62,.8),(0,-.8,.62)),'cong':(0,-30,0),'dau':(0,-20),**tay(.12,z+.30,-.12,z+.30)}; F=lambda zz,pt,nh=0,x=.22:dict(cdL=chan(rig,x,zz,18,pt,nh),cdR=chan(rig,-x,zz,-18,pt,nh))
        U_={**A,**the((0,.68,z+.42),(0,.60,.80),(0,-.80,.60)),**F(z+.12,56,0,.235),**tay(.11,z+.66,-.11,z+.66,.34,.34),'f':(.03,-.1,1)}
        B={**A,**the((0,.56,z+d+.33),(0,.05,1),(0,-1,.05)),'cong':(0,-34,0),**F(z+.18,84,.03),**tay(.12,z+d+.30,-.12,z+d+.30),'nhun':(0,12),'dau':(0,-12)}
        J={**B,**the((0,.56,z+d+.37),(0,-.2,1),(0,-1,-.2)),'cong':(0,-60,0),**F(z+.27,68,.15,.32)}
        return dict(A=A,U=U_,B=B,J=J,N={**A,**the((0,.60,z+d+.33),(0,.36,.9),(0,-.9,.36)),'cong':(0,-46,0),**F(z+d+.12,34,.02),**tay(.12,z+d+.30,-.12,z+d+.30)})
    a,b=g(0),g(d); C=g(2*d)['A']; return tap(rig,nhip((0,'aA'),(.8,'aA'),(.55,'aU'),(.4,'aB'),(.34,'aJ'),(.4,'aN'),(.6,'bA'),(.7,'bA'),(.55,'bU'),(.4,'bB'),(.34,'bJ'),(.4,'bN'),(.6,'C'),(.8,'C')),{**{'a'+k:v for k,v in a.items()},**{'b'+k:v for k,v in b.items()},'C':C},lam=.7)
# ---- xoay chuyển ----
def _lat(rig):
    """Từ Beast lật sang Crab quanh tay phải và chân trái đứng yên. Trả về (Beast, giữa đường, Crab)."""
    B=gau(rig); tayR=np.array([-TAY_X,.05,.30]); chL=np.array([CHAN_X,0,-.545]); C0=cua(rig); Rp=np.array(C0['coR']); Lp=np.array([CHAN_X+.02,0,.555]); g=lambda v:np.degrees(np.arctan2(v[0],v[2])); h=g(tayR-chL)-g(Rp-Lp)   # Crab dựng nhìn về +z, quay cả người h độ rồi dời cho tay phải trùng chỗ
    M=euler(h); dich=(tayR-M@Rp)*[1,0,1]; qp=lambda p:tuple(M@np.asarray(p,float)+dich); qv=lambda v:tuple(M@np.asarray(v,float))
    C={**C0,'vai':qp(C0['vai']),'than':tuple(ve_goc(M@euler(*C0['than']))),'coL':qp(C0['coL']),'coR':tuple(tayR),'cdR':chan(rig,*qp((-CHAN_X-.02,0,.555))[::2],h-6,0),'cdL':chan(rig,chL[0],chL[2],h+6,0)}
    for k in ('f','kh','goi'):
        v=np.array(C.pop(k),float); C[k+'L']=qv(v); C[k+'R']=qv(v*[-1,1,1])
    for k in ('f','kh','goi'):
        v=np.array(B.pop(k),float); B[k+'L']=tuple(v); B[k+'R']=tuple(v*[-1,1,1])
    return B,C,h
def _nhip_xoay(rig):
    """Các thế xoay người dưới, cả hai bên."""
    B,C,h=_lat(rig); yL=C['cdL'][3]; yR=C['cdR'][3]; yL=yL+360 if yL<0 else yL; yR=yR+360 if yR<0 else yR
    C['cdL']=chan(rig,CHAN_X,-.545,yL,0); r=C['cdR']; C['cdR']=(*r[:3],yR,0,0)
    G={**B,'coL':(.12,.16,.26),'cdR':chan(rig,.0,-.40,20,86,.19),'goiR':(.5,-.4,1),**the((-.02,.555,.27),(0,.12,.5),(.35,-1,0)),'cdL':chan(rig,CHAN_X,-.545,20,70)}; G=tay_khong(rig,G,'L',(.14,.24,.24),(1,.2,-.6),0)
    M={**B,**the((-.09,.52,.20),(-.14,.32,.45),(1,.05,.2)),'cong':(0,-16,0),'cdL':chan(rig,CHAN_X,-.545,92,40),'goiL':(1,.5,.1),'dau':(0,-4)}; M=co_chan(rig,M,'R',100,-6,118,10,0,80); M=tay_nguc(rig,M,'L',(.17,-.32,.04),(.5,0,-1))
    E={**C,'vai':tuple(np.array(C['vai'])+[-.01,.01,0]),'cdR':(r[0],r[1]+.09,r[2],yR,10,0),'cdL':chan(rig,CHAN_X,-.545,yL-14,12)}; E=tay_nguc(rig,E,'L',(.15,-.42,-.14),(.5,0,-1),0,40)
    S=dict(B=B,G=G,M=M,E=E,C=C); S2={k+'2':doi(q) for k,q in S.items()}; B2=S2['B2']; S2['B2']=B
    return B,{**S,**S2},h
def af_xoay_duoi(rig):
    _,T,_=_nhip_xoay(rig); k=lambda s:((.8,'G'+s),(.55,'M'+s),(.55,'E'+s),(.4,'C'+s),(.9,'C'+s),(.45,'E'+s),(.55,'M'+s),(.55,'G'+s),(.85,'B'),(.8,'B')); return tap(rig,nhip((0,'B'),(.7,'B'),*k(''),*k('2')),T,lam=.8)
def _da_ngang(rig):
    """Các thế đá ngang từ Beast, cả hai bên: G co qua, M ngồi nghiêng, K đá thẳng."""
    B,C,h=_lat(rig); G={**B,'coL':(.12,.18,.26),'cdR':chan(rig,.0,-.40,20,86,.19),'goiR':(.5,-.4,1),**the((-.02,.555,.27),(0,.12,.5),(.35,-1,0)),'cdL':chan(rig,CHAN_X,-.545,24,66)}; G=tay_khong(rig,G,'L',(.14,.24,.24),(1,.2,-.6),0)
    M={**B,**the((-.15,.545,.20),(-.18,.62,.55),(1,.0,.0)),'cong':(0,-10,0),'cdL':chan(rig,CHAN_X,-.545,88,0),'goiL':(1,.7,-.1),'dau':(0,0)}; M=co_chan(rig,M,'R',112,-2,122,12,0,80); M=tay_khong(rig,M,'L',(.12,.74,.10),(-.5,.5,-1),(1,0,0),20)
    K={**M,'cong':(0,-4,0),**the((-.19,.545,.19),(-.26,.60,.55),(1,.15,.1))}; K=co_chan(rig,K,'R',92,-4,4,38,0,80)
    S=dict(G=G,M=M,K=K); return B,{**S,**{k+'2':doi(q) for k,q in S.items()}}
def af_da_ngang(rig):
    B,T=_da_ngang(rig); k=lambda s:((.8,'G'+s),(.5,'M'+s),(.35,'K'+s),(.8,'K'+s),(.5,'M'+s),(.75,'G'+s),(.9,'B'),(.8,'B')); return tap(rig,nhip((0,'B'),(.7,'B'),*k(''),*k('2')),{'B':B,**T},lam=1.2)
def _buoc(rig,x=.27,z=.70):
    """Các thế bước chân trái lên chỗ tay trái, bàn chân đặt ở (x, z): gấu nạp lực, nhấc tay, đưa gối, bước xong."""
    A=rieng(nap(rig)); M={**A,**the((-.10,.553,.45),(0,-.08,1),(0,-1,-.08)),'cong':(0,-52,0),'cdR':chan(rig,-CHAN_X,-.545,-3,74),'goiR':(0,-.6,1),'nhun':(0,8),'dau':(0,-14)}; M=co_chan(rig,M,'L',114,26,132,-10,10); M=tay_khong(rig,M,'L',(.30,.34,.50),(1,.3,-.6),0); N=co_chan(rig,{**M,'cong':(0,-44,0)},'L',120,22,116,-8,6); N=tay_khong(rig,N,'L',(.31,.46,.52),(1,.0,-.8),0)
    B={**M,**the((-.035,.555,.49),(0,.32,1),(0,-1,.32)),'cdR':chan(rig,-CHAN_X,-.545,-3,72),'cong':(0,-34,0),'cdL':chan(rig,x,z,4,0),'goiL':(.2,1,.6),'dau':(0,-46),'nhun':(0,0)}; B=tay_khong(rig,B,'L',(.37,.55,.60),(.75,-.55,-1),(0,.1,1),30)
    S={**A,'vai':tuple((np.array(A['vai'])+M['vai'])/2+[-.05,0,0]),'than':than((0,-.2,1),(0,-1,-.2)),'cong':(0,-38,0),'cdL':chan(rig,CHAN_X+.03,-.44,4,92,.13)}; S=tay_khong(rig,S,'L',(.21,.16,.46),(1,.3,-.6),0,40)
    return A,dict(S=S,M=M,N=N,B=B)
def af_buoc_truoc(rig):
    A,q=_buoc(rig); k=lambda s:((.8,'S'+s),(.5,'M'+s),(.35,'N'+s),(.4,'B'+s),(1.3,'B'+s),(.4,'N'+s),(.4,'M'+s),(.5,'S'+s),(.9,'A'),(.6,'A')); return tap(rig,nhip((0,'A'),(.7,'A'),*k(''),*k('2')),dict(A=A,**q,**{n+'2':doi(v) for n,v in q.items()}),lam=.8)
def _xuyen(rig,x,z):
    """Tì tay phải và chân trái: chân phải co qua dưới người (H, G), rồi đá thẳng ra trước (K), tay trái thủ trước mặt."""
    cao=lambda q,y,z:{**q,'cdR':(q['cdR'][0],y,z,*q['cdR'][3:])}   # bàn chân lướt qua cách sàn, gối tự gập theo
    A,q=_buoc(rig,x,z); L=dict(cdL=chan(rig,x,z,10,0),goiL=(.35,1,.5)); B={**q['B'],**L}
    H={**B,**the((-.07,.57,.46),(-.08,.17,.60),(.04,-1,.28)),'cong':(0,-42,0),'dau':(0,-10)}; H=cao(co_chan(rig,H,'R',112,0,126,10),.13,.03); H=tay_nguc(rig,H,'L',(.06,.02,.30),(1,-.5,0),0)
    G={**B,**the((-.06,.62,.40),(-.38,.54,.30),(.15,-.35,.72)),'cong':(0,-44,0),'dau':(0,0),'nhun':(0,0)}; G=cao(co_chan(rig,G,'R',100,0,100,12),.14,.98); G=tay_nguc(rig,G,'L',(.06,.02,.30),(1,-.5,0),0)
    K={**B,'cdL':chan(rig,x,z,10,8),**the((-.05,.59,.36),(-.22,.60,-.64),(.16,.70,.62)),'cong':(0,-10,0),'dau':(0,10),'nhun':(-2,-4)}; K=co_chan(rig,K,'R',34,-4,3,42,25); K=tay_nguc(rig,K,'L',(.05,.04,.29),(1,-.5,0),0)
    return A,{**q,'B':B,'H':H,'G':G,'K':K}
def af_buoc_xuyen(rig):
    A,q=_xuyen(rig,.28,.80); k=lambda s:((.8,'S'+s),(.5,'M'+s),(.35,'N'+s),(.4,'B'+s),(.6,'B'+s),(.6,'H'+s),(.5,'G'+s),(.6,'K'+s),(1,'K'+s),(.6,'G'+s),(.5,'H'+s),(.6,'B'+s),(.4,'N'+s),(.4,'M'+s),(.5,'S'+s),(.9,'A'),(.6,'A')); return tap(rig,nhip((0,'A'),(.7,'A'),*k(''),*k('2')),dict(A=A,**q,**{n+'2':doi(v) for n,v in q.items()}),lam=.8)
def af_da_truoc(rig):
    A,q=_xuyen(rig,.28,.80); k=lambda s:((.7,'S'+s),(.4,'M'+s),(.3,'N'+s),(.35,'H'+s),(.35,'G'+s),(.4,'K'+s),(.9,'K'+s),(.45,'G'+s),(.4,'H'+s),(.4,'N'+s),(.35,'M'+s),(.45,'S'+s),(.8,'A'),(.8,'A')); return tap(rig,nhip((0,'A'),(.7,'A'),*k(''),*k('2')),dict(A=A,**q,**{n+'2':doi(v) for n,v in q.items()}),lam=.8)
def af_cham_xoay(rig):
    """Như af_xoay_duoi nhưng tay và chân chỉ chạm nhẹ sàn rồi xoay về ngay."""
    _,T,_=_nhip_xoay(rig); k=lambda s:((.7,'G'+s),(.45,'M'+s),(.4,'E'+s),(.22,'C'+s),(.12,'C'+s),(.3,'E'+s),(.45,'M'+s),(.5,'G'+s),(.65,'B'),(.35,'B')); return tap(rig,nhip((0,'B'),(.6,'B'),*k(''),*k('2')),T,lam=.8)
def af_gau_ngang(rig):
    """Gấu đi ngang: hai tay chụm, hai chân mở, rồi đổi; tay này đi cùng chân kia."""
    d=.24
    def T(hL,hR,fL,fR,l=None):
        """Chỗ đặt bốn chi theo chiều ngang; l: tay đang nhấc (chân bên kia nhấc theo)."""
        n=lambda x:.055 if l==x else 0; m=(hL+hR+fL+fR)/4; q=gau(rig,.004); t=(hL+hR)/2; h=(fL+fR)/2; q.update(the((t+{'L':-.05,'R':.05}.get(l,0),q['vai'][1],.30),(t-h,.02,.42),(0,-1,0))); q['goi_san']=.075
        q.update(tay(hL,.30,hR,.30,.05+n('L'),.05+n('R')),cdL=chan(rig,fL,-.545,0,74,n('R')*.8),cdR=chan(rig,fR,-.545,0,74,n('L')*.8)); return q
    P=[(TAY_X,-TAY_X,CHAN_X,-CHAN_X)]; N=lambda c:(c+.065,c-.065,c+.22,c-.22); W=lambda c:(c+.065+d,c-.065,c+.22,c-.22+d); day=[('L',W(0)),('R',N(d)),('L',W(d)),('R',N(2*d)),('R',W(d)),('L',N(d)),('R',W(0)),('L',N(0))]
    the_={'0':T(*P[0]),'n':T(*N(0))}; the_['x']=T(.12,-.12,.16,-.16,'L'); k=[(0,'0'),(.6,'0'),(.4,'x'),(.4,'n'),(.4,'n')]; tr=N(0)
    for i,(l,s) in enumerate(day): the_[f'm{i}']=T(*[(a+b)/2 for a,b in zip(tr,s)],l); the_[f's{i}']=T(*s); k+=[(.42,f'm{i}'),(.42,f's{i}'),(.16,f's{i}')]; tr=s
    return tap(rig,nhip(*k,(.4,'x'),(.4,'0'),(.4,'0')),the_,lam=.8)
def af_gau_lon(rig):
    """Bear: hông cao, gót cao, đầu giữa hai tay, đi tay này chân kia."""
    def f(a,b,c):
        m=(a+b)/2; q=dinh(rig,vai=(0,.476,.20+m)); q['vai']=tuple(np.array(q['vai'])+[{'A':-.05,'B':.05}.get(c,0),0,0]); n=lambda x:.05 if c==x else 0; q.update(tay(TAY_X,.475+a,-TAY_X,.475+b,.05+n('A'),.05+n('B')),cdR=chan(rig,-CHAN_X,-.545+a,-2,54+(6 if c=='A' else 0),n('A')),cdL=chan(rig,CHAN_X,-.545+b,2,54+(6 if c=='B' else 0),n('B'))); return q
    return _di(rig,f(0,0,None),BUOC,f,.11,.5)
def af_bao(rig):
    """Leopard: người thấp, hai khuỷu gập, sải dài."""
    def f(a,b,c):
        m=(a+b)/2; q=gau(rig); q.update(the((0,.385,m+.31),(0,-.115,.41),(0,-1,-.28)),tay_thang=0,goi_san=.08,cong=(0,-8,0),kh=(.3,.5,-1),f=(-.36,0,1),dau=(0,-26),nhun=(4,2)); q['vai']=tuple(np.array(q['vai'])+[{'A':-.04,'B':.04}.get(c,0),0,0]); n=lambda x:.05 if c==x else 0
        q.update(tay(TAY_X,.36+a,-TAY_X,.36+b,.05+n('A'),.05+n('B')),cdR=chan(rig,-CHAN_X,-.575+a,-2,74,n('A')*.8),cdL=chan(rig,CHAN_X,-.575+b,2,74,n('B')*.8)); return q
    return _di(rig,f(0,0,None),BUOC,f,.15,.5)
def af_vuon_tien(rig):
    """Vượn bật tới: hai chân chụm ở giữa, hai tay đặt ngoài chân, gót nhấc."""
    d=.40; X_=.30; H=dict(hinh='mo',f=(.03,0,1),p=(0,-1,0),kh=(1,.35,-.4),nhun=(0,6)); T={}
    def g(z):
        F=lambda zz,pt,nh=0:dict(cdL=chan(rig,.055,zz,3,pt,nh),cdR=chan(rig,-.055,zz,-3,pt,nh)); G=dict(goi=(.0,.1,1))
        A={**vuon(rig,0,z),'tay_thang':0,**H,**G,**the((0,.60,z+.23),(0,.66,.75),(0,-.75,.66)),'cong':(0,-34,0),'dau':(0,-18),**F(z+.10,40,.012),**tay(X_,z+.29,-X_,z+.29)}
        U_={**A,**the((0,.70,z+.40),(0,.60,.80),(0,-.80,.60)),**F(z+.10,58,.02),**tay(X_,z+.62,-X_,z+.62,.36,.36),'f':(.03,-.1,1)}
        B={**A,**the((0,.56,z+d+.30),(0,.05,1),(0,-1,.05)),'cong':(0,-36,0),**F(z+.16,84,.03),**tay(X_,z+d+.29,-X_,z+d+.29),'nhun':(0,12),'dau':(0,-12)}
        J={**B,**the((0,.56,z+d+.33),(0,-.2,1),(0,-1,-.2)),'cong':(0,-60,0),**F(z+.26,70,.15)}
        return dict(A=A,U=U_,B=B,J=J,N={**A,**the((0,.60,z+d+.28),(0,.36,.9),(0,-.9,.36)),'cong':(0,-48,0),**F(z+d+.10,46,.02),**tay(X_,z+d+.29,-X_,z+d+.29)})
    a,b=g(0),g(d); C=g(2*d)['A']; return tap(rig,nhip((0,'aA'),(.8,'aA'),(.55,'aU'),(.4,'aB'),(.34,'aJ'),(.4,'aN'),(.6,'bA'),(.6,'bA'),(.55,'bU'),(.4,'bB'),(.34,'bJ'),(.4,'bN'),(.6,'C'),(.8,'C')),{**{'a'+k:v for k,v in a.items()},**{'b'+k:v for k,v in b.items()},'C':C},lam=.7)
