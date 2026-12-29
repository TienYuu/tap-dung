"""Dịch cân kinh 12 thức (易筋經), theo bản của Tổng cục Thể thao Trung Quốc. Các thức nối liền nhau: thế cuối thức trước là thế đầu thức sau.
Mỗi bên làm một lần, riêng Tam bàn lạc địa và Đả cung làm đủ ba mức sâu. Dáng và nhịp đối chiếu với số liệu khớp của bộ neodojo.
Trục: x sang trái người tập, y lên, z ra trước. Tay viết theo trục ngực, x dương là ra ngoài, tính từ khớp vai."""
from gian_co import *
from animal_flow import _khop
from tu_the import TAY
THU_TU='dck_hien_chu_mot dck_hien_chu_hai dck_hien_chu_ba dck_trich_tinh dck_cuu_nguu dck_luong_si dck_bat_ma_dao dck_tam_ban dck_thanh_long dck_ngoa_ho dck_da_cung dck_dieu_vi'.split()
RO=.14   # nửa khoảng cách hai cổ chân khi đứng rộng bằng vai
TAY.update(sen={**TAY['mo'],'s':9.},rong={**TAY['ho'],'f':[(-10,30,22),(-12,30,22),(-12,30,22),(-10,30,22)],'s':8.},go={**TAY['mo'],'f':[(-34,-6,-4),*TAY['mo']['f'][1:]]})
# ---- thân và chân ----
def bc(rig,x,z=0,yaw=0,pt=0,nhac=0):
    """Bàn chân có cổ chân ở (x, z) khi áp sàn; nhón gót pt độ thì ụ ngón chân đứng yên."""
    d=euler(yaw)@(rig.h['toes.L']-rig.h['foot.L']); return chan(rig,x+d[0],z+d[2],yaw,pt,nhac)
def dung(rig,L,R,x,z=0,ha=.004,chau=(0,0,0),nguc=(0,0,0),dau=(0,0,0),tru_='LR',mo=.08,**k):
    """L, R: bàn chân (x, z, xoay, nhón gót, nhấc). x, z: chỗ điểm giữa hai khớp háng. Hông cao hết mức mà chân trụ còn với tới, rồi hạ `ha`."""
    Gp,C=euler(*chau),euler(*nguc); cd={'L':bc(rig,*L),'R':bc(rig,*R)}; y=9
    for sd,sg in (('L',1),('R',-1)):
        h=Gp@np.array([sg*rig.h['upperleg01.L'][0],0,0]); d=np.array(cd[sd][:3])-[x+h[0],0,z+h[2]]
        if sd in tru_: y=min(y,d[1]+np.sqrt(max((rig.leg*.9995)**2-d[0]**2-d[2]**2,.01))-h[1])
    goi=lambda c,sg:tuple(euler(c[2] if len(c)>2 else 0)@np.array([sg*mo,0,1]))
    return bang_vai(rig,{**dict(that=1,xoay_tron=1,hinh='thu',than=tuple(nguc),cong=tuple(ve_goc(C.T@Gp)),dau=dau,nhun=(0,0),hong=(x,y-ha,z),cdL=cd['L'],cdR=cd['R'],goiL=goi(L,1),goiR=goi(R,-1)),**k})
def quay(q,goc,dx=0,dz=0):
    """Xoay cả người quanh trục đứng rồi dời trên sàn."""
    M=euler(goc); r=dict(q)
    for k,v in q.items():
        n=k.rstrip('LR')
        if n=='than': r[k]=tuple(ve_goc(M@euler(*v)))
        elif n=='cd': r[k]=(*(M@np.array(v[:3])+[dx,0,dz]),v[3]+goc,*v[4:])
        elif n in ('vai','co'): r[k]=tuple(M@np.array(v,float)+[dx,0,dz])
        elif n in ('kh','f','p','goi'): r[k]=tuple(M@np.array(v,float))
    return r
def lat(q): r=doi(q); d=q['dau']; r['dau']=(-d[0],d[1],-d[2]); return r
# ---- tay ----
def mot(rig,q,sd,co,kh,p,f=None,h=None):
    """f: hướng ngón tay, hoặc một số là độ ngửa cổ tay ra mu (âm là gập vào lòng), bàn tay khi đó không bị nghiêng."""
    r=tay_o(rig,q,sd,co=co,kh=kh,p=p,ngua=f) if np.isscalar(f) else tay_o(rig,q,sd,co=co,kh=kh,p=p,f=f)
    if h: r['hinh'+sd]=h
    return r
def cham(rig,q,sd,co,kh,p,f=None,h=None):
    """Bàn tay tới một chỗ ngoài không gian (viết cho bên trái); xa quá tầm với thì dừng ở chỗ tay gần thẳng."""
    d=np.array([1 if sd=='L' else -1,1,1]); v=_khop(rig,q,sd)[2]; w=np.array(co)*d-v; w=(v+w*min(1,.516/np.linalg.norm(w)))*d
    r=tay_khong(rig,q,sd,w*d,np.array(kh)*d,np.array(p,float)*d,f if np.isscalar(f) else 0)
    if f is not None and not np.isscalar(f): r={**r,'f'+sd:tuple(U3(f)*d),'p'+sd:tuple(np.array(p,float)*d)}
    return r|({'hinh'+sd:h} if h else {})
def chay(rig,moc,the): return tap(rig,nhip(*moc),{k:theo_hong(rig,q) for k,q in the.items()})   # hông đi đường thẳng giữa các mốc, gối khỏi chùng khi cúi
def ca_hai(rig,q,*a): return mot(rig,mot(rig,q,'L',*a),'R',*a)
def canh(goc,mat,r=.985):
    """Cổ tay khi cánh tay vươn: goc 0 là buông xuống, 90 ngang vai, 180 lên trời; mat 0 là ra trước, 90 sang bên."""
    a,b=np.radians([goc,mat]); return tuple(r*.524*np.array([np.sin(a)*np.sin(b),-np.cos(a),np.sin(a)*np.cos(b)]))
BUONG=((.05,-.505,.03),(.1,0,-1),(-1,0,.15))
CHAP=((-.151,-.15,.25),(1,-.95,-.1),(-1,0,0),(0,.75,.66),'thu')
NGANG_NGUC=((-.09,-.05,.22),(1,.05,-.1),(0,-1,0),0,'mo')       # hai tay úp trước ngực
DANG=(canh(90,86,.965),(0,-.3,-1),(0,-1,0),None,'mo')                         # dang ngang, tay úp
NGOI_CO=(canh(90,86,.965),(0,-.3,-1),(0,-1,0),60,'mo')             # dang ngang, ngồi cổ tay
LA_LIEU=((-.03,-.07,.17),(.3,-1,-.1),(-1,0,0),0,'thu')          # lòng bàn tay đối nhau trước vai
HONG_QUYEN=((.0,-.29,.05),(.3,-.1,-1),(0,1,0),0,'nam')           # nắm đấm ngửa hai bên sườn
BIT_TAI=((-.065,.165,.06),(1,-.15,.2),(-1,0,-.1),(-.12,.35,-.9),'mo')    # lòng bàn tay úp tai
SAU_LUNG=((-.10,-.34,-.135),(.7,-.4,-.6),(0,0,-1),0,'thu')      # mu bàn tay áp thắt lưng
def D(rig,x=0,**k): return dung(rig,(RO,0,4),(-RO,0,-4),x,**k)
def nghiem(rig): return ca_hai(rig,dung(rig,(-RO+.116,0,2),(-RO,0,-2),-RO+.058),*BUONG)
def dung_buong(rig): return ca_hai(rig,D(rig),*BUONG)
def chap_tay(rig): return ca_hai(rig,D(rig,dau=(0,8,0)),*CHAP)
def ngoi_co_tay(rig): return ca_hai(rig,D(rig),*NGOI_CO)
def thac_thien(rig):
    P=dict(L=(RO,0,4,24),R=(-RO,0,-4,24)); return ca_hai(rig,dung(rig,P['L'],P['R'],0,nhun=(7,0)),(-.02,.53,.0),(1,0,-.2),(-.2,0,1),60,'mo')
def la_lieu(rig): return ca_hai(rig,D(rig,dau=(0,6,0)),*LA_LIEU)
def dang_ngang(rig): return ca_hai(rig,D(rig),*DANG)
def dang_rong(rig,**k): return ca_hai(rig,dung(rig,(.46,0,12),(-RO,0,-12),.16,mo=.12),canh(88,80,.95),(0,-1,.1),(0,1,.4),None,'mo')
def quyen_hong(rig): return ca_hai(rig,D(rig),*HONG_QUYEN)
def om_dau(rig,q,h='mo'):
    """Hai lòng bàn tay úp tai: đầu cúi so với ngực thì tay cúi theo."""
    M=euler(0,q['dau'][1]); v=rig.h['upperarm01.L']; g=np.array([0,1.47,0]); co,kh,p,f,_=BIT_TAI; return ca_hai(rig,q,tuple(g+M@(v+co-g)-v),tuple(M@np.array(kh,float)),tuple(M@np.array(p,float)),tuple(M@np.array(f,float)),h)
def bit_tai(rig,h='mo'): return om_dau(rig,D(rig,dau=(0,6,0)),h)
# ---- 12 thức ----
def dck_hien_chu_mot(rig):
    N=nghiem(rig); M=ca_hai(rig,dung(rig,(0,.0,3,14,.03),(-RO,0,-3),-RO+.03,tru_='R'),*BUONG); A=dung_buong(rig)
    F=ca_hai(rig,D(rig),(-.03,-.02,.505),(.3,-1,0),(-1,0,0),None,'thu'); B=chap_tay(rig)
    return chay(rig,((0,'N'),(1,'N'),(.8,'M'),(.8,'A'),(.6,'A'),(2,'F'),(.3,'F'),(1.8,'B'),(3.5,'B')),dict(N=N,M=M,A=A,F=F,B=B))
def dck_hien_chu_hai(rig):
    A=chap_tay(rig); E=ca_hai(rig,D(rig),*NGANG_NGUC); F=ca_hai(rig,D(rig),(-.03,0,.51),(1,-.2,0),(0,-1,0),None,'mo'); G=ca_hai(rig,D(rig),canh(90,45),(.3,-.3,-1),(0,-1,0),None,'mo'); B=dang_ngang(rig); C=ngoi_co_tay(rig)
    return chay(rig,((0,'A'),(.8,'A'),(1.6,'E'),(.3,'E'),(1.8,'F'),(1.2,'G'),(1.2,'B'),(1.2,'C'),(3.6,'C')),dict(A=A,E=E,F=F,G=G,B=B,C=C))
def dck_hien_chu_ba(rig):
    A=ngoi_co_tay(rig); B=dang_ngang(rig); G=ca_hai(rig,D(rig),(.16,-.02,.36),(.9,-.2,-.6),(0,-1,0),None,'mo'); E=ca_hai(rig,D(rig),*NGANG_NGUC)
    H=ca_hai(rig,D(rig),(-.05,.03,.24),(1,-.4,.1),(0,-.3,1),10,'mo'); K=ca_hai(rig,D(rig),(.01,.12,.13),(1,-.8,.2),(-.1,0,1),58,'mo'); K2=ca_hai(rig,D(rig),(.06,.36,.07),(1,-.4,.1),(-.15,0,1),60,'mo'); U_=thac_thien(rig)
    return chay(rig,((0,'A'),(.6,'A'),(1,'B'),(1.1,'G'),(1.1,'E'),(1,'H'),(1.1,'K'),(.3,'K'),(1.2,'K2'),(1.2,'U'),(3.6,'U')),dict(A=A,B=B,G=G,E=E,H=H,K=K,K2=K2,U=U_))
def dck_trich_tinh(rig):
    U_=thac_thien(rig); S=ca_hai(rig,D(rig),canh(125,82),(0,-.6,-1),(.2,-.9,.3),None,'nam'); A=dung_buong(rig); V=ca_hai(rig,D(rig),canh(75,82),(0,-.6,-1),(0,-1,.2),None,'mo')
    def ha(): q=D(rig,ha=.075,chau=(18,4,0),nguc=(50,14,0),dau=(8,18,0)); q=mot(rig,q,'R',(-.24,-.44,.17),(.6,-.3,-.4),(-.9,-.2,-.3),None,'mo'); return mot(rig,q,'L',*SAU_LUNG)
    def vao(): q=D(rig,ha=.04,chau=(8,2,0),nguc=(20,6,0),dau=(4,8,0)); q=mot(rig,q,'R',(.08,-.27,.40),(.6,-.6,-.4),(-.8,-.6,0),None,'mo'); return mot(rig,q,'L',(.27,-.37,-.10),(.6,0,-1),(-.3,-.1,-1),None,'thu')
    def ra(): q=D(rig); q=mot(rig,q,'R',canh(135,78,.93),(.4,-.6,-.6),(-1,-.3,.1),0,'mo'); return mot(rig,q,'L',(.27,-.37,-.10),(.6,0,-1),(-.3,-.1,-1),None,'thu')
    def ngang(): q=D(rig,ha=.03,chau=(6,2,0),nguc=(22,4,0),dau=(4,2,0)); q=mot(rig,q,'R',(-.14,-.06,.40),(.7,-.8,0),(-.3,-.1,-1),None,'mo'); return mot(rig,q,'L',*SAU_LUNG)
    def cao(d): q=D(rig,nguc=(0,-3,0),dau=(-24*d,-30*d+8*(1-d),0)); q=mot(rig,q,'R',(.13,.40,.13),(1,-.1,.3),(-1,0,0),-60,'mo'); return mot(rig,q,'L',*SAU_LUNG)
    I,L,G,C,C2=vao(),ha(),ngang(),cao(1),cao(.0); Z=dict(I=I,i=lat(I),J=ra(),j=lat(ra()),U=U_,S=S,A=A,V=V,L=L,G=G,C=C,E=C2,l=lat(L),g=lat(G),c=lat(C),e=lat(C2))
    return chay(rig,((0,'U'),(.6,'U'),(1.6,'S'),(1.3,'I'),(1.1,'L'),(.5,'L'),(1.2,'G'),(1.4,'C'),(1.8,'C'),(.8,'E'),(.8,'E'),(.9,'J'),(1,'V'),(1.2,'i'),(1.1,'l'),(.5,'l'),(1.2,'g'),(1.4,'c'),(1.8,'c'),(.8,'e'),(.8,'e'),(.9,'j'),(1,'V'),(1.5,'A'),(.4,'A')),Z)
def dck_cuu_nguu(rig):
    A=dung_buong(rig); L0,R0=(RO,0,4),(-RO,0,-4); Rt,Ls=(-RO,0,-42),(.42,-.36,8)
    M=ca_hai(rig,dung(rig,(.20,-.14,4,16,.035),(-RO,0,-20),-RO+.03,-.02,ha=.05,tru_='R',chau=(-10,2,0),nguc=(-12,4,0)),(.10,-.44,.12),(.2,0,-1),(-1,0,0),None,'nam')
    def cung(x,z,ha,xoay,c): q=dung(rig,Ls,Rt,x,z,ha=ha,tru_='L' if c else 'LR',chau=(-40,2,0),nguc=(-40+xoay,3,0),dau=(-8-xoay*.4,2,0)); return q
    B=cung(.0,-.10,.0,0,0); B=mot(rig,B,'R',(-.03,-.0,.49),(.3,-1,.1),(0,1,-.1),None,'nam'); B=mot(rig,B,'L',(.09,-.40,-.28),(.5,.3,-1),(0,.5,-1),None,'nam')
    C=cung(.17,-.20,.07,-16,1); C=mot(rig,C,'R',(-.02,-.10,.30),(.3,-1,-.1),(0,.4,-1),0,'nam'); C=mot(rig,C,'L',(.10,-.33,-.17),(.6,.1,-1),(-.2,.0,-1),0,'nam')
    return chay(rig,((0,'A'),(.5,'A'),(1.2,'M'),(1.6,'B'),(.8,'B'),(1.9,'C'),(.6,'C'),(1.9,'B'),(.8,'B'),(1.5,'M'),(1.1,'A'),(.3,'A'),(1.2,'m'),(1.6,'b'),(.8,'b'),(1.9,'c'),(.6,'c'),(1.9,'b'),(.8,'b'),(1.5,'m'),(1.1,'A'),(.4,'A')),dict(A=A,M=M,B=B,C=C,m=lat(M),b=lat(B),c=lat(C)))
def dck_luong_si(rig):
    A=dung_buong(rig); G=ca_hai(rig,D(rig),canh(88,70),(0,-1,-.3),(-.2,0,1),None,'mo'); W=la_lieu(rig); M=ca_hai(rig,D(rig,nguc=(0,-4,0),nhun=(1,-9),dau=(0,4,0)),(.01,-.08,.13),(.3,-1,-.3),(-1,0,.2),0,'thu')
    N=ca_hai(rig,D(rig),(-.03,-.05,.36),(.3,-1,0),(-.3,-.3,1),34,'mo'); P=ca_hai(rig,D(rig,nhun=(0,5),dau=(0,-2,0)),(-.03,.0,.505),(.3,-1,0),(0,-1,.1),62,'sen')
    v=((1,'M'),(1.0,'N'),(1.2,'P'),(1.0,'P'),(1.2,'N'),(1.1,'W'),(.3,'W')); return chay(rig,((0,'A'),(.5,'A'),(1.8,'G'),(1.8,'W'),(.4,'W'),*v,*v),dict(A=A,G=G,W=W,M=M,N=N,P=P))
def dck_bat_ma_dao(rig):
    W=la_lieu(rig); T=dang_ngang(rig)
    X=D(rig,chau=(-4,0,0),nguc=(-22,0,0),dau=(-6,2,0)); X=mot(rig,X,'R',(.16,-.40,-.16),(.4,.2,-1),(.2,-.2,-1),None,'mo'); X=mot(rig,X,'L',(.0,.05,.49),(.6,-1,0),(0,-.4,1),20,'mo')
    Y=D(rig,chau=(0,0,0),nguc=(4,0,0),dau=(0,0,0)); Y=mot(rig,Y,'R',(.33,.28,.16),(.5,-.6,-.5),(-1,0,.3),None,'mo'); Y=mot(rig,Y,'L',(.32,-.36,.0),(.2,.1,-1),(0,-.2,-1),None,'mo')
    def om(xoay,cui,ha,kh,dau,cao=0,ch=0): q=D(rig,ha=ha,chau=(ch,cui*.3,0),nguc=(xoay,cui,0),dau=dau); q=mot(rig,q,'R',(-.07,.225,-.125),kh,(0,.1,1),0,'mo'); return mot(rig,q,'L',(-.105,-.31+cao,-.14),(.7,-.5,-.6),(0,0,-1),0,'thu')
    A=om(-6,0,.004,(1,.25,.1),(-22,2,0)); B=om(-34,-7,.004,(1,.5,-.75),(-26,-16,0),0,-7); C=om(36,16,.10,(.75,-.1,.9),(28,24,0),.04,12)
    Q=om(2,4,.04,(1,.0,.35),(2,4,0),.02,3); Z=dict(W=W,T=T,X=X,Y=Y,A=A,B=B,C=C,Q=Q); Z.update({k.lower():lat(v) for k,v in Z.items() if k in 'XYABCQ'})
    v=lambda x,y,a,b,c,q:((1.3,x),(1.3,y),(1.4,a),(.4,a),(1.8,b),(1.2,b),(1.1,q),(1.2,c),(1.2,c),(2,a),(1.3,y),(1.3,'T')); return chay(rig,((0,'W'),(.4,'W'),*v(*'XYABCQ'),(.4,'T'),*v(*'xyabcq'),(.4,'T')),Z)
def dck_tam_ban(rig):
    T=dang_ngang(rig); L,R=(.46,0,12),(-RO,0,-12); M=ca_hai(rig,dung(rig,(.27,0,8,14,.035),(-RO,0,-8),-RO+.05,tru_='R'),*DANG); T2=ca_hai(rig,dung(rig,L,R,.16,mo=.12),*DANG); V=ca_hai(rig,dung(rig,L,R,.16,mo=.12),canh(90,82,.95),(0,-.7,-.7),(0,0,1),None,'mo'); E=dang_rong(rig)
    def ep(ha,cui): return ca_hai(rig,dung(rig,L,R,.16,-ha*.35,ha=ha,mo=.45,chau=(0,cui,0),nguc=(0,cui*.75,0),dau=(0,-cui*.5+3,0)),(.26,-.36,.08),(.9,.2,-.7),(0,-1,.25),44,'mo')
    def nang(ha,cui): return ca_hai(rig,dung(rig,L,R,.16,-ha*.35,ha=ha,mo=.35,chau=(0,cui,0),nguc=(0,cui*.75,0)),(.29,-.27,.24),(.3,-1,-.4),(0,1,.3),0,'mo')
    Z=dict(T=T,M=M,S=T2,E=E,V=V); k=[(0,'T'),(.4,'T'),(.9,'M'),(.9,'S'),(.4,'S')]
    for i,(ha,cui) in enumerate(((.13,8),(.24,15),(.36,22))): Z[f'P{i}'],Z[f'N{i}']=ep(ha,cui),nang(ha*.6,cui*.6); k+=[(2+i*.3,f'P{i}'),(.9,f'P{i}'),(1.1+i*.2,f'N{i}'),(1.2,'E'),(.5,'E')]+([(.6,'V'),(.6,'S')] if i<2 else [])
    return chay(rig,k,Z)
def dck_thanh_long(rig):
    E=dang_rong(rig); M=ca_hai(rig,dung(rig,(.27,0,8,14,.035),(-RO,0,-8),-RO+.05,tru_='R'),(.10,-.24,.22),(.3,-.8,-.8),(0,1,0),0,'nam'); A=quyen_hong(rig); H=lambda q,sd='L':mot(rig,q,sd,*HONG_QUYEN)
    B=H(D(rig,nguc=(-14,0,0),dau=(-42,2,0))); B=mot(rig,B,'R',(.47,-.10,.10),(.1,-1,-.2),(0,1,0),None,'mo')
    C=H(D(rig,nguc=(6,0,0),dau=(-6,2,0))); C=mot(rig,C,'R',(-.10,-.02,.27),(1,-.05,.1),(0,-.5,-1),0,'rong')
    BC=H(D(rig,nguc=(-5,0,0),dau=(-30,2,0))); BC=mot(rig,BC,'R',(.22,-.04,.30),(.5,-1,-.1),(-.5,.45,-.7),0,'rong')
    F=H(D(rig,chau=(14,0,0),nguc=(56,2,0),dau=(20,2,0))); F=mot(rig,F,'R',(-.23,-.05,.42),(.7,-.6,.1),(0,-1,-.1),0,'rong')
    def cui(gy,co,p,h,ngua,gx=0): q=H(dung(rig,(RO,0,4),(-RO,0,-4),gx,-.10,ha=.012,chau=(gy*.55,62,0),nguc=(gy,106,0),dau=(0,-6,0))); return cham(rig,q,'R',(-co[0],*co[1:]),(.8,.2,0),(-p[0],*p[1:]),ngua,h)
    G=cui(34,(.24,.20,.10),(0,0,-1),'mo',55); I=cui(0,(.0,.18,.24),(0,0,-1),'mo',55); J=cui(-30,(-.28,.20,.10),(0,0,-1),'mo',55); J2=cui(-30,(-.30,.24,.11),(1,0,-.1),'thu',10); K=cui(-26,(-.30,.30,.12),(.1,.1,1),'nam',0)
    Z=dict(E=E,M=M,A=A,B=B,S=BC,C=C,F=F,G=G,I=I,J=J,N=J2,K=K); Z.update({k.lower():lat(v) for k,v in Z.items() if k in 'BSCFGIJNK'})
    v=lambda b,s,c,f,g,i,j,n,k:((1.4,b),(.4,b),(.9,s),(.9,c),(1.5,f),(.8,f),(2,g),(.5,g),(1.1,i),(1.1,j),(.5,n),(.5,k),(2.2,'A'),(.4,'A')); return chay(rig,((0,'E'),(.3,'E'),(.9,'M'),(.9,'A'),(.4,'A'),*v(*'BSCFGIJNK'),*v(*'bscfgijnk')),Z)
def dck_ngoa_ho(rig):
    """Viết ở khung nhìn về hướng vồ (chân sau ở z=-RO, bên phải), rồi xoay sang trái 90 độ; nửa sau soi gương quanh chân trái."""
    A=quyen_hong(rig); H=lambda q:ca_hai(rig,q,*HONG_QUYEN); Rs=(0,-RO,-45); g=lambda q:quay(q,90)
    T=H(dung(rig,(.13,-.06,0,40),Rs,.03,-.10,ha=.09,tru_='R',dau=(0,2,0))); B=(.16,.66,0)
    M=ca_hai(rig,dung(rig,(.15,.28,0,-6,.05),Rs,.04,.0,ha=.05,tru_='R',nguc=(0,4,0)),(-.02,-.10,.16),(.4,-.8,-.3),(0,.3,-1),0,'nam')
    P=ca_hai(rig,dung(rig,B,Rs,.07,.34,nguc=(0,8,0),dau=(0,-4,0)),(-.02,-.05,.47),(.6,-.8,0),(0,-1,.2),52,'ho')
    S1=ca_hai(rig,dung(rig,B,Rs,.06,.21,ha=.02,chau=(0,10,0),nguc=(0,42,0),dau=(0,10,0)),(.05,-.40,.24),(.5,.2,-.8),(0,-.3,-1),0,'ho')
    S2=ca_hai(rig,dung(rig,B,Rs,.05,.17,ha=.02,chau=(0,16,0),nguc=(0,26,0),dau=(0,-4,0)),(.12,-.40,-.05),(.5,.1,-1),(0,-.3,-1),0,'ho')
    S3=ca_hai(rig,dung(rig,B,Rs,.06,.25,ha=.02,chau=(0,8,0),nguc=(0,-6,0),dau=(0,-6,0)),(.03,-.05,.15),(.6,-.6,-.5),(0,-.4,1),30,'ho')
    S4=ca_hai(rig,dung(rig,B,(0,-RO,-30,20),.07,.32,ha=.10,chau=(0,34,0),nguc=(0,44,0),dau=(0,-10,0)),(.0,-.16,.42),(.7,-.4,-.3),(0,-1,.2),40,'ho')
    S5=ca_hai(rig,dung(rig,B,Rs,.06,.20,ha=.02,chau=(0,10,0),nguc=(0,12,0)),(.07,-.24,.02),(.5,-.2,-1),(-1,-.1,0),0,'ho')
    def san_(hang,ng,d,cao):
        q=dung(rig,(.16,.66,0,14),(0,-RO,-10,58),.07,.30,tru_='L',chau=(0,hang,0),nguc=(0,ng,0),dau=(0,d,0),mo=.35); q=bang_vai(rig,{**theo_hong(rig,q),'hong':(.07,cao,.30)}); a=((.8,.1,-.5),(0,-.6,-.8),(0,-.8,.6),'ho'); return cham(rig,cham(rig,q,'L',(.33,.13,.74),*a),'R',(-.01,.13,.74),*a)
    G,K=san_(46,88,-4,.52),san_(48,74,-36,.50); N=ca_hai(rig,dung(rig,B,(0,-RO,-30,25),.06,.26,ha=.10,chau=(0,30,0),nguc=(0,36,0),dau=(0,-10,0)),(.04,-.36,.22),(.5,.0,-1),(-1,-.1,-.1),0,'nam')
    Z={k:quay(v,90) for k,v in dict(T=T,M=M,P=P,S1=S1,S2=S2,S3=S3,S4=S4,S5=S5,N=N,G=G,K=K).items()}; dx,dz=.66-RO,-.16; dau=lambda q:quay(lat(q),0,dx,dz); Z.update({k.lower():dau(v) for k,v in Z.items()})
    Z.update(A=A,a=quay(A,0,dx,dz),L=H(dung(rig,(.66,-.16,78),(-RO,0,45),.22,-.05,ha=.02,chau=(70,2,0),nguc=(70,6,0))),X=H(dung(rig,(.66,-.16,10),(-RO,0,25),.28,-.10,ha=.03,chau=(20,2,0),nguc=(20,4,0))))
    Z.update(l=dau(Z['L']),U=H(dung(rig,(.13*.5,0,20,20,.01),(-RO,0,22),-.06,-.02,ha=.05,tru_='R',chau=(45,0,0),nguc=(45,0,0))),X2=H(dung(rig,(.66,-.16,-30),(.18,-.12,-20,20,.03),.60,-.16,ha=.06,tru_='L',chau=(-35,2,0),nguc=(-35,2,0))),Y2=H(dung(rig,(.66,-.16,-35),(.0,-.30,-60,20,.03),.54,-.18,ha=.05,tru_='L',chau=(-45,2,0),nguc=(-45,2,0))),Y=H(dung(rig,(.66,-.16,-12),(.12,-.24,-40,14,.035),.58,-.17,ha=.02,tru_='L',chau=(-18,0,0),nguc=(-18,0,0))))
    v=lambda t,m,p,s1,s2,s5,s3,s4,g,k,n,l:((.9,t),(.4,t),(.9,m),(1,p),(1,p),(1.1,s1),(.8,s2),(.6,s5),(.6,s3),(1.1,s4),(1,g),(1,k),(2.6,k),(1,n),(1,l)); a=('T','M','P','S1','S2','S5','S3','S4','G','K','N','L')
    return chay(rig,((0,'A'),(.4,'A'),(.8,'U'),*v(*a),(.9,'X'),(1,'X2'),*v(*[k.lower() for k in a]),(.7,'Y2'),(.9,'Y'),(.9,'a'),(.4,'a')),Z)
def dck_da_cung(rig):
    A=quyen_hong(rig); G=ca_hai(rig,D(rig),canh(86,72),(0,-1,-.4),(-.1,0,1),None,'mo'); B=bit_tai(rig); Bg=bit_tai(rig,'go')
    def cui(hang,nguc_,dau,sau,h=.004): return om_dau(rig,D(rig,z=-sau,ha=h,chau=(0,hang,0),nguc=(0,nguc_,0),dau=(0,dau,0)))
    Z=dict(A=A,G=G,B=B,g=Bg); k=[(0,'A'),(.3,'A'),(1.6,'G'),(1.8,'B'),(.5,'B')]
    for i in range(7): k+=[(.2,'g'),(.2,'B')]
    k+=[(.4,'B')]
    for i,(ha,ng) in enumerate(((10,52),(34,84),(56,112))):   # cuộn từng nấc nhỏ để tay luôn áp tai
        n=int(np.ceil((ng-30)/20)); D_=[f'{i}{a}' for a in range(n+1)]; dt=(1.4+i*.35)/n; Z.update({D_[a]:cui(2+(ha-2)*a/n,30+(ng-30)*a/n,8,(.02+i*.045)*a/n) for a in range(n+1)})
        k+=[(1.3,D_[0])]+[(dt,x) for x in D_[1:]]+[(1,D_[-1])]+[(dt,x) for x in D_[-2::-1]]+[(1.4,'B'),(.5,'B')]
    return chay(rig,k,Z)
def dck_dieu_vi(rig):
    B=bit_tai(rig); N=nghiem(rig); A=dung_buong(rig); DAN=(-.109,-.05,.42)
    T=ca_hai(rig,D(rig),(.10,.13,.20),(.6,-.8,-.3),(-1,0,0),0,'mo'); T0=ca_hai(rig,D(rig),(.05,.17,.10),(1,-.4,.1),(-1,0,-.1),(-.1,.95,-.25),'mo'); F=ca_hai(rig,D(rig),(-.03,-.01,.505),(.4,-1,0),(-1,0,0),None,'mo'); E=ca_hai(rig,D(rig),(-.109,-.10,.33),(1,-.4,0),(0,-.1,-1),(-1,0,.1),'dan'); O=ca_hai(rig,D(rig),(-.105,-.03,.42),(1,-.1,0),(0,-.1,1),(-1,.1,0),'dan'); C=ca_hai(rig,D(rig),(-.109,-.17,.22),(1,.1,-.2),(0,-1,.1),(-1,0,.1),'dan')
    def cui(ben=0,ha=.012):
        q=D(rig,x=-ben*.07,z=-.13,ha=ha,chau=(-ben*12,60,ben*6),nguc=(ben*24,84,0),dau=(ben*46,-34+abs(ben)*8,0)); return cham(rig,cham(rig,q,'L',(.072,.17,.36),(1,.3,-.2),(0,-1,0),(-1,0,.1),'dan'),'R',(.072,.17,.36),(1,.3,-.2),(0,-1,0),(-1,0,.1),'dan')
    K,L,R=cui(),cui(1),cui(-1); W0=cham(rig,cham(rig,D(rig,z=-.12,ha=.012,chau=(0,54,0),nguc=(0,76,0),dau=(0,-20,0)),'L',(.17,.22,.34),(.8,.2,-.4),(-.2,-.1,-1),10,'mo'),'R',(.17,.22,.34),(.8,.2,-.4),(-.2,-.1,-1),10,'mo'); W=ca_hai(rig,D(rig,z=-.04,chau=(0,24,0),nguc=(0,36,0),dau=(0,-6,0)),(.10,-.40,.26),(.4,.1,-1),(-.6,0,-.6),0,'mo')
    S=ca_hai(rig,D(rig),canh(90,84,.96),(0,-1,-.4),(0,.6,.9),None,'mo'); U1=ca_hai(rig,D(rig),(.10,.45,.06),(1,-.2,.1),(-1,0,.1),0,'mo'); U2=ca_hai(rig,D(rig),(-.02,.36,.14),(1,-.2,.1),(-1,0,.2),-40,'mo'); V=ca_hai(rig,D(rig,dau=(0,6,0)),(-.06,-.02,.24),(1,-.05,-.1),(0,-1,0),0,'mo'); V2=ca_hai(rig,D(rig,dau=(0,6,0)),(-.05,-.33,.20),(1,-.2,-.5),(0,-1,.2),0,'mo')
    M=ca_hai(rig,dung(rig,(0,0,3,14,.03),(-RO,0,-3),-RO+.03,tru_='R'),*BUONG)
    return chay(rig,((0,'B'),(.8,'B'),(.4,'T0'),(.6,'T'),(1.2,'F'),(1.3,'E'),(.3,'E'),(1.6,'O'),(.4,'O'),(1.5,'C'),(2.4,'K'),(.8,'K'),(1.8,'L'),(.8,'L'),(1.8,'K'),(.5,'K'),(1.8,'R'),(.8,'R'),(1.8,'K'),(.6,'K'),(.9,'W0'),(1.2,'W'),(1.6,'S'),(1.5,'U1'),(.8,'U2'),(1.6,'V'),(1.5,'V2'),(.4,'V2'),(1.4,'A'),(.4,'A'),(.8,'M'),(.8,'N'),(1.2,'N')),dict(B=B,T=T,T0=T0,F=F,E=E,O=O,C=C,K=K,L=L,R=R,W0=W0,W=W,S=S,U1=U1,U2=U2,V=V,V2=V2,A=A,M=M,N=N))
def ca_bai(rig):
    for ten in THU_TU:
        if ten in globals(): yield ten,globals()[ten](rig)
