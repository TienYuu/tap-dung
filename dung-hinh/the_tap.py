"""Dựng bài calisthenics từ vài thế mốc. Trục: x sang trái người tập, y lên, z ra trước. Số đo của tay, chân viết cho bên trái, bên phải soi gương.

Một thế là dict các kênh, thiếu kênh nào thì lấy theo thế đầu tiên:
  hong hoặc vai    điểm giữa hai khớp háng, hoặc giữa hai khớp vai (x, y, z)
  than             hướng ngực (xoay, cúi, nghiêng), độ
  cong             lệch của hông so với ngực (xoay, cúi, nghiêng); cúi âm là gập bụng, dương là ưỡn
  dau              đầu so với ngực (xoay, cúi)
  nhun             bả vai (nâng, đưa ra trước)
  tay: chọn một    nam  chỗ nắm trong không gian;  co  cổ tay trong không gian;  tv  cổ tay so với khớp vai theo trục ngực;
                   tg   góc (nâng cánh tay, mặt phẳng nâng 0 trước 90 bên, gập khuỷu, xoay cẳng tay quanh cánh tay)
  kh               hướng khuỷu tay (với nam, co, tv), trục không gian
  f, p             hướng bàn tay và hướng lòng bàn tay, trục không gian. Thiếu f thì bàn tay thẳng với cẳng tay; pn: p theo trục ngực
  hinh             hình bàn tay trong TAY
  chan: chọn một   cd  cổ chân trong không gian (x, y, z) và bàn chân (xoay, cúi);  cg  góc (gập háng, dạng, gập gối, duỗi mũi chân, xoay đùi)
  goi              hướng đầu gối khi dùng cd
  thang            tay phải thẳng ở thế này: 1 dời thân ra xa chỗ nắm cho tới khi khuỷu duỗi, 'xoay' xoay người quanh chỗ tì chân (thế sap, ngua),
                   'tay' dời bàn tay. thang_ben='L' thì chỉ tính tay trái. Thêm gap (độ) thì khuỷu gập đúng chừng đó thay vì duỗi hết. Không truyền sang thế khác
  dung             cẳng tay thẳng đứng ở thế này: (kiểu, hướng). kiểu 'tay' dời chỗ đặt tay dọc trục z cho mọi thế, 'minh' dời tay của riêng thế này, 'than' dời thân của riêng thế này;
                   hướng 1: khuỷu ở trên cổ tay, vai ở phía +z của khuỷu; -1: khuỷu ở dưới cổ tay (treo, kéo), vai ở phía -z. Hướng khuỷu (kh) tự tính.
                   nga (độ): cho cẳng tay ngả chừng đó về phía vai.
                   Cả hai phần tử có thể thêm bên: ('tay', 1, 'L') chỉ tính theo tay trái
  xoay_tron        1 ở thế đầu tiên: hướng ngực và bàn chân đi đường ngắn nhất giữa các thế (cd phải có roll), cho bài lật người
  treo_thang       như tay_thang nhưng cho tay nắm xà, dùng cho bài giữ tay thẳng từ đầu tới cuối (front lever, back lever)
  tay_thang        góc khuỷu còn lại (độ) của tay đang tì sàn, đặt ở thế đầu tiên: vai tự đẩy ra xa bàn tay suốt bài
  goi_san          độ cao thấp nhất của khớp gối (m), đặt ở thế đầu tiên: gối sắp chạm sàn thì hông tự nâng
  that             1 nếu thế viết thẳng bằng số đo của người mẫu đang dùng, không qua so_do.py
Thêm L hoặc R vào tên kênh để đặt riêng từng bên (ví dụ cgL)."""
from theo_khop import *
from so_do import QuyDoi,nhac_got
CO,NG,R_VONG=.088,.022,.104   # cổ tay tới chỗ nắm: dọc bàn tay, về phía lòng bàn tay; bán kính tâm ống vòng
VAI,NGUOI=.424,1.225  # khớp háng tới khớp vai, khớp vai tới cổ chân, theo số đo lúc viết (xem so_do.py)
SOI={'nam','co','tv','kh','f','p','pn','goi'}
MACDINH=dict(than=(0,0,0),cong=(0,0,0),dau=(0,0),nhun=(0,0),kh=(.2,0,-1),hinh='nam_xa')
def lap(xuong=1.8,giu=.5,len_=1.4,nghi=.8,a='A',b='B'):
    """Nhịp một lần tập: A đứng yên, sang B, giữ, về A."""
    t=[0,nghi*.5,nghi*.5+xuong]; t+=[t[-1]+giu]; t+=[t[-1]+len_]; t+=[t[-1]+nghi*.5]; return list(zip(t,[a,a,b,b,a,a]))
def huong_tay(q,sg):
    e,ph,ka,xi=np.radians([q[0],q[1],q[2],0])[0:3].tolist()+[q[3]]; u=np.array([sg*np.sin(e)*np.sin(ph),-np.cos(e),np.sin(e)*np.cos(ph)])
    b=rot(u,sg*xi)@minrot([0,-1,0],u)@np.array([0,0,1.]); return u,np.cos(ka)*u+np.sin(ka)*b
def huong_chan(q,sg):
    f,a,ka=np.radians(q[:3]); xi=q[4] if len(q)>4 else 0; t=np.array([sg*np.sin(a),-np.cos(a)*np.cos(f),np.cos(a)*np.sin(f)])
    b=rot(t,-sg*xi)@minrot([0,-1,0],t)@np.array([0,0,-1.]); s=np.cos(ka)*t+np.sin(ka)*b; ra=np.sin(ka)*t-np.cos(ka)*b   # ra: hướng mũi chân khi cổ chân vuông góc
    F=np.stack([np.cross(-s,ra),-s,ra],1); return t,s,-b,F@euler(p=q[3] if len(q)>3 else 0)
def tru(rig,Gp,Gc,nhun):
    """Vị trí hai khớp vai và hai khớp háng khi khớp gốc ở 0 (chưa tính nhịp vai)."""
    P={'root':np.zeros(3)}; G={'root':Gp}; Gc=rig.cot_song(G,P,Gp,Gc,Gc); q=dict(vai=tuple(nhun),u=[0,-1,0],l=[0,-1,0]); vai={sd:rig.tay(G,P,sd,q,Gc,(0,0,0))[2] for sd in 'LR'}
    return vai,{sd:rig.pos(G,P,'upperleg01.'+sd) for sd in 'LR'}
def quat(M):
    w=logm(M); n=np.linalg.norm(w); return [0,0,0,1] if n<1e-9 else [*(w/n*np.sin(n/2)),np.cos(n/2)]
def ve_goc(M):
    """Ma trận xoay về (xoay, cúi, nghiêng), ngược với euler."""
    return np.degrees([np.arctan2(M[0,2],M[2,2]),np.arcsin(np.clip(-M[1,2],-1,1)),np.arctan2(M[1,0],M[1,1])])
def xoay_tron(day,muot):
    """Hướng ngực đi đường ngắn nhất giữa các mốc (nội suy quaternion). Dùng cho bài lật người, chỗ ba góc xoay, cúi, nghiêng lẫn vào nhau."""
    q=[]
    for _,g in day:
        x=np.array(quat(euler(*g))); q.append(-x if q and x@q[-1]<0 else x)
    Q=muot(Moc([(t,x) for (t,_),x in zip(day,q)])); Q/=np.linalg.norm(Q,axis=1,keepdims=True)
    return np.array([ve_goc(rot(x[:3],2*np.degrees(np.arctan2(np.linalg.norm(x[:3]),x[3]))) if np.linalg.norm(x[:3])>1e-9 else np.eye(3)) for x in Q])
def tap(rig,nhip,the,dc=None,neo=(None,2.6,None),fps=12.5,lam=1.0):
    """nhip: [(giây, tên thế)]; the: {tên: thế}; dc: dụng cụ đi theo tay ('ta', 'vong', 'ta_doc', 'ta_trai'); neo: điểm treo vòng, None là thẳng phía trên chỗ nắm lúc đầu."""
    goc={**MACDINH,**the[nhip[0][1]]}; day=[(t,{**goc,**the[n]}) for t,n in nhip]; Ts=np.arange(0,nhip[-1][0]+1e-6,1/fps); C={}
    kenh=set(k.rstrip('LR') if k[:-1] in goc or k[:-1] in ('cg','cd','tg','nam','co','tv') else k for k in goc)|{k[:-1] for k in goc if k[-1] in 'LR'}
    def tri(q,k,sd):
        if k+sd in q: return np.asarray(q[k+sd],float)
        v=np.asarray(q[k],float); return v if sd=='L' else v*[-1,1,1,-1,1] if k=='cd' else v*[-1,*[1]*(len(v)-1)] if k in SOI else v
    KENH=('nam','co','tv','tg','kh','f','p','pn','cd','cg','goi')
    huong=lambda q:(euler(*q['than'])@euler(*q['cong']),euler(*q['than'])); doi=QuyDoi(rig,lambda *a:tru(rig,*a),huong); moi={}
    def tach(q):
        o={k:np.asarray(q[k],float) for k in ('hong','vai','than','cong','dau','nhun') if k in q}
        for sd in 'LR':
            for k in KENH:
                if q.get(k) is not None or k+sd in q: o[k+sd]=tri(q,k,sd)
        return o|{k:q[k] for k in ('hinh','hinhL','hinhR','tua','tay_theo','that') if q.get(k) is not None}
    for t,n in nhip:
        if n not in moi: moi[n]=doi.the(tach({**goc,**the[n]}),n)
    if doi.bao: print('   đổi số đo',*doi.bao,sep='\n      ')
    muot=lambda M:gauss(np.array([M(t) for t in Ts]),lam) if lam else np.array([M(t) for t in Ts])
    def dung_kenh():
        nonlocal day
        day=[(t,moi[n]) for t,n in nhip]
        for k in ('hong','vai','than','cong','dau','nhun'):
            if k in goc: C[k]=muot(Moc([(t,np.asarray(q[k],float)) for t,q in day]))
        if goc.get('xoay_tron'): C['than']=xoay_tron([(t,q['than']) for t,q in day],muot)
        for sd in 'LR':
            for k in KENH:
                if all(k+sd in q for _,q in day): C[k+sd]=muot(Moc([(t,q[k+sd]) for t,q in day]))
            if goc.get('xoay_tron') and 'cd'+sd in C:   # nội suy chỗ ụ ngón chân chứ không phải cổ chân: bàn chân xoay hay nhón gót thì ụ ngón chân vẫn đứng yên trên sàn
                w=C['cd'+sd]; d=rig.h['toes.'+sd]-rig.h['foot.'+sd]; w[:,3:]=xoay_tron([(t,q['cd'+sd][3:]) for t,q in day],muot)
                w[:,:3]=muot(Moc([(t,q['cd'+sd][:3]+euler(*q['cd'+sd][3:])@d) for t,q in day]))-np.array([euler(*g)@d for g in w[:,3:]])
            C['hinh'+sd]=[(t,q.get('hinh'+sd,q['hinh'])) for t,q in day]
    dung_kenh()
    def mang_theo(sd,i,hong,vai):
        """Thân dời đi thì bàn chân, bàn tay đang ở trên không đi theo, còn chỗ nào tì sàn thì đứng yên."""
        w=C['cd'+sd][i]; mui=(w[:3]+euler(*w[3:])@(rig.h['toes.'+sd]-rig.h['foot.'+sd]))[1]-rig.h['toes.'+sd][1]; w[:3]+=hong*np.clip((mui-.02)/.05,0,1); C['co'+sd][i]+=vai*np.clip((C['co'+sd][i][1]-.055)/.03,0,1)
    def goi_khoi_san(cao):
        """Đầu gối không được thấp hơn `cao`: chỗ nào thấp thì nâng hông lên quanh vai, tay và bàn chân đứng yên."""
        for _ in range(12):
            thieu=np.zeros(len(Ts))
            for i in range(len(Ts)):
                Gc=euler(*C['than'][i]); Gp=Gc@euler(*C['cong'][i]); S,H=tru(rig,Gp,Gc,C['nhun'][i]); g=C['vai'][i]-(S['L']+S['R'])/2
                for sd in 'LR': r=rig.R[sd]; thieu[i]=max(thieu[i],cao-rig.ik(g+H[sd],C['cd'+sd][i][:3],r['T1'],r['T2'],C['goi'+sd][i])[0][1])
            if thieu.max()<.002: break
            nang=gauss(np.array([max(thieu[max(i-2,0):i+3]) for i in range(len(Ts))])[:,None],1.5)[:,0]
            for i in range(len(Ts)):
                Gc=euler(*C['than'][i]); d=Gc[:,1]; ngang=np.cross([0,1.,0],d); n=np.linalg.norm(ngang)
                if n>.05 and nang[i]>1e-4:
                    M=rot(ngang/n,np.degrees(nang[i]*1.6)); C['than'][i]=ve_goc(M@Gc)
                    for sd in 'LR': mang_theo(sd,i,M@(-d*.5)+d*.5,0)
    chan_mode={sd:next((k for k in ('cd','cg') if k+sd in goc),'cd' if 'cd' in goc and 'cg'+sd not in goc else 'cg') for sd in 'LR'}
    tay_mode={sd:next((k for k in ('nam','co','tv','tg') if k+sd in goc),next((k for k in ('nam','co','tv','tg') if k in goc),'tg')) for sd in 'LR'}
    Qs,Rs,Ps,Ds=[],[],[],[]; prev={'L':0,'R':0}; treo=None; hut=hut_chan=0
    def khung(i,xk=None):
        """Giải khung i. xk: góc quay khuỷu từng tay; None thì tự tìm."""
        t=Ts[i]; P=None
        v=lambda k,d=None:C[k][i] if k in C else d
        Gc=euler(*v('than')); Gp=Gc@euler(*v('cong')); S,H=tru(rig,Gp,Gc,v('nhun')); S0,H0=(S['L']+S['R'])/2,(H['L']+H['R'])/2; goc0=(v('vai')-S0) if 'vai' in C else v('hong')-H0
        c=dict(Gp=Gp,Gc=Gc,Gh=Gc@euler(*v('dau')),pelvis=goc0); X={'root':goc0}
        for sd,sg in (('L',1),('R',-1)):
            r=rig.R[sd]; q=dict(vai=tuple(v('nhun')),tw0=prev[sd],**(dict(tim=1) if xk is None else dict(xk=float(xk[sd][i,0])))); m=tay_mode[sd]; f,p=v('f'+sd),v('p'+sd)
            if p is None: p=Gc@v('pn'+sd)
            sh=goc0+S0+0*Gc[:,0]; w=C[m+sd][i]
            if m=='tg': u,l=huong_tay(w,sg); u,l=Gc@u,Gc@l; q.update(u=u,l=l)
            else:
                if f is None: fx=U(w-sh)
                if m=='tv':
                    G0,P0={'root':Gp},{'root':goc0}
                    q.update(u=[0,-1,0],l=[0,-1,.1],dich=(1,w*[1,1,1],Gc.T@v('kh'+sd))); l=None
                else: q.update(wr=w,pole=v('kh'+sd)); l=None
            q['_m']=(m,w,f,p)
            j=next(n for n in range(len(day)) if n==len(day)-1 or day[n+1][0]>t); a,b=C['hinh'+sd][j],C['hinh'+sd][min(j+1,len(day)-1)]; x=ease(np.clip((t-a[0])/max(b[0]-a[0],1e-6),0,1)); q['tay']=tron(a[1],b[1],x)
            w=C[chan_mode[sd]+sd][i]; hp=goc0+Gp@(rig.h['upperleg01.'+sd]-rig.h['root'])
            if chan_mode[sd]=='cg': th,s,g,F=huong_chan(w,sg); q.update(an=hp+Gp@(th*r['T1']+s*r['T2']),goi=Gp@g,chan=Gp@F)
            else: F=euler(*w[3:]); q.update(an=w[:3],chan=F,goi=v('goi'+sd,euler(y=w[3])@np.array([0,0,1.])))
            c[sd]=q
        # bàn tay: thẳng với cẳng tay nếu không đặt f; với chỗ nắm thì suy ra cổ tay
        for lan in range(3):
            for sd in 'LR':
                q=c[sd]; m,w,f,p=q['_m']
                if f is None:
                    if m=='tg': fx=q['l']
                    elif lan==0: fx=U(w-(goc0+S0)) if m!='tv' else Gc@U(w)
                    else: fx=U(P['wrist.'+sd]-P['lowerarm01.'+sd])
                else: fx=U(f)
                pp=U(p-fx*(p@fx)); q['f'],q['p']=fx,pp; q['tai']=pp[1]<-.9
                if m=='nam': q['wr']=w-fx*CO-pp*NG
            G,P=rig.solve(c)
            if all(c[sd]['_m'][2] is not None or c[sd]['_m'][0]=='tg' for sd in 'LR'): break
        return c,G,P
    thang={n:min(int(round(t*fps)),len(Ts)-1) for t,n in nhip if the[n].get('thang')}; dung_={n:min(int(round(t*fps)),len(Ts)-1) for t,n in nhip if the[n].get('dung')}; vi='vai' if 'vai' in goc else 'hong'
    chong_mui={n:min(int(round(t*fps)),len(Ts)-1) for t,n in nhip if the[n].get('that') and the[n].get('tua') and the[n]['tua'][1]=='mui'}
    for _ in range(8 if dung_ or chong_mui else 5 if thang else 0):   # bả vai xoay theo cánh tay nên chỗ khớp vai chỉ biết sau khi giải
        for n,i in dung_.items():
            c,G,P=khung(i); kieu,h,*ben=the[n]['dung']; ben=ben or 'LR'; doi_z=[]; q=moi[n]
            for sd in ben:
                r=rig.R[sd]; w,v=c[sd]['wr'],P['upperarm01.'+sd]; nga=np.radians(the[n].get('nga',0)); e=w+h*r['L2']*np.array([0,np.cos(nga),np.sin(nga)]); d=e-v; con=r['L1']**2-d[0]**2-d[1]**2; sau=max(con,0)**.5; doi_z.append(v[2]-e[2]-h*sau)   # dương: vai đang ở quá xa về phía trước
                e=np.array([e[0],e[1],v[2]-h*sau]); q['kh'+sd]=U(e-(v+[w[0],w[1],e[2]])/2)
            z=np.mean(doi_z)
            if kieu=='than': q[vi]=q[vi]-[0,0,z]
            else:
                for m in ([q] if kieu=='minh' else moi.values()):
                    for sd in 'LR':
                        k=next((k for k in ('nam','co') if k+sd in m),None)
                        if k: m[k+sd]=m[k+sd]+[0,0,z]
        for n,i in chong_mui.items():   # cổ chân về đúng chỗ, để mũi chân không lún hay hở sàn
            c,G,P=khung(i); moi[n]['vai']=moi[n]['vai']+(the[n]['tua'][0]-(P['foot.L']+P['foot.R'])/2)*[0,1,1]
        if dung_ or chong_mui: dung_kenh()
        for n,i in thang.items():
            c,G,P=khung(i); v={sd:c[sd].get('wr',P['wrist.'+sd])-P['upperarm01.'+sd] for sd in 'LR'}; gap=np.radians(the[n].get('gap',10)); dai=lambda r:np.sqrt(r['L1']**2+r['L2']**2+2*r['L1']*r['L2']*np.cos(gap)); thieu={sd:dai(rig.R[sd])-np.linalg.norm(v[sd]) for sd in 'LR'}; ben=the[n].get('thang_ben','LR'); u=U(sum(v[b] for b in ben)); d=np.mean([thieu[b] for b in ben]); q=moi[n]; kieu=the[n]['thang']
            if kieu=='tay':
                for sd in 'LR':
                    k=next((k for k in ('nam','co','tv') if k+sd in q),None)
                    if k: q[k+sd]=q[k+sd]+(G['nguc'].T if k=='tv' else np.eye(3))@U(v[sd])*thieu[sd]
            elif kieu=='xoay':   # xoay cả người quanh chỗ tì chân, mũi chân không trượt
                r=q['vai']-{**goc,**the[n]}['tua'][0]; tt=np.array([0,-r[2],r[1]]); g=np.clip(-d/(u@tt+1e-9),-.12,.12); q['vai']=q['vai']+np.array([0,r[1]*(np.cos(g)-1)-r[2]*np.sin(g),r[2]*(np.cos(g)-1)+r[1]*np.sin(g)]); q['than']=q['than']+[0,np.degrees(g),0]
            else: q[vi]=q[vi]-u*d
        dung_kenh()
    def tay_chong_thang(gap):
        """Tay nào đang tì sàn thì đẩy vai ra xa bàn tay cho tới khi khuỷu chỉ còn gập `gap` độ; hai tay cùng tì thì lấy trung bình."""
        khong={sd:np.zeros((len(Ts),1)) for sd in 'LR'}; dai={sd:np.sqrt(rig.R[sd]['L1']**2+rig.R[sd]['L2']**2+2*rig.R[sd]['L1']*rig.R[sd]['L2']*np.cos(np.radians(gap))) for sd in 'LR'}
        for _ in range(4):
            day=np.zeros((len(Ts),3))
            for i in range(len(Ts)):
                P=khung(i,khong)[2]; w={sd:np.clip((.085-C['co'+sd][i][1])/.03,0,1) for sd in 'LR'}
                for sd in 'LR': v=P['upperarm01.'+sd]-C['co'+sd][i]; n=np.linalg.norm(v); day[i]+=w[sd]*v/n*(dai[sd]-n)/max(w['L']+w['R'],1)
            day=gauss(day,1.2); C['vai']+=day
            for i in range(len(Ts)):
                for sd in 'LR': mang_theo(sd,i,day[i],day[i])
    def treo_thang(gap):
        """Hai tay nắm xà, thẳng suốt bài: ở mọi khung, dời thân ra xa chỗ nắm cho tới khi khuỷu chỉ còn gập `gap` độ."""
        khong={sd:np.zeros((len(Ts),1)) for sd in 'LR'}; dai={sd:np.sqrt(rig.R[sd]['L1']**2+rig.R[sd]['L2']**2+2*rig.R[sd]['L1']*rig.R[sd]['L2']*np.cos(np.radians(gap))) for sd in 'LR'}
        for _ in range(4):
            day=np.zeros((len(Ts),3))
            for i in range(len(Ts)):
                c,_,P=khung(i,khong)
                for sd in 'LR': v=P['upperarm01.'+sd]-c[sd]['wr']; n=np.linalg.norm(v); day[i]+=v/n*(dai[sd]-n)/2
            C['vai']+=gauss(day,.8)
    if goc.get('treo_thang'): treo_thang(goc['treo_thang'])
    for _ in range(2 if goc.get('goi_san') and goc.get('tay_thang') else 1):
        if goc.get('goi_san'): goi_khoi_san(goc['goi_san'])
        if goc.get('tay_thang'): tay_chong_thang(goc['tay_thang'])
    mocs=sorted({min(int(round(t*fps)),len(Ts)-1) for t,_ in nhip}); X=[khung(i)[0] for i in mocs]; xk={sd:muot(Moc([(Ts[i],c[sd]['xk']) for i,c in zip(mocs,X)])) for sd in 'LR'}
    for i,t in enumerate(Ts):
        c,G,P=khung(i,xk); Gc=G['nguc']
        for sd in 'LR': prev[sd]=c[sd]['tw']
        for sd in 'LR':
            if 'wr' in c[sd]: hut=max(hut,np.linalg.norm(P['wrist.'+sd]-c[sd]['wr']))
            hut_chan=max(hut_chan,np.linalg.norm(P['foot.'+sd]-c[sd]['an']))
        Qs.append(rig.local(G)); Rs.append(P['root']); Ps.append((G,P))
        if dc:
            o=[]; N={sd:P['wrist.'+sd]+c[sd]['f']*CO+c[sd]['p']*NG for sd in 'LR'}; T={sd:np.cross(c[sd]['f'],c[sd]['p']) for sd in 'LR'}
            if treo is None: treo={sd:np.array([N[sd][k] if neo[k] is None else neo[k]*(1 if k or sd=='L' else -1) for k in range(3)]) for sd in 'LR'}
            for sd in 'LR':
                if dc=='vong': y=U(treo[sd]-N[sd]); ax=T[sd]; ax=U(ax-y*(ax@y)); M=np.stack([ax,y,np.cross(ax,y)],1); o.append([*(N[sd]+y*R_VONG),*quat(M)])
                elif dc=='ta' or (dc=='ta_trai' and sd=='L') or (dc=='ta_phai' and sd=='R'): x=T[sd]; M=np.stack([x,c[sd]['f'],np.cross(x,c[sd]['f'])],1); o.append([*N[sd],*quat(M)])
            if dc=='ta_doc': m=(N['L']+N['R'])/2; d=U(c['L']['f']+c['R']['f']); z=U(Gc[:,2]-d*(Gc[:,2]@d)); M=np.stack([d,np.cross(z,d),z],1); o=[[*(m+d*.0),*quat(M)]]
            Ds.append(o)
    Qs=np.array(Qs)
    if goc.get('xoay_tron'):   # rời sàn thì ngón chân duỗi ra từ từ, không bật trong một khung hình
        for j in (rig.b.index('toes.'+sd) for sd in 'LR'): q=gauss(Qs[:,j]*np.sign(Qs[:,j,3:]+1e-9),.8); Qs[:,j]=q/np.linalg.norm(q,axis=1,keepdims=True)
    if max(hut,hut_chan)>.006: print(f'   với hụt: tay {hut*1000:.0f} mm, chân {hut_chan*1000:.0f} mm')
    return Ts,np.array(Qs),np.array(Rs),Ps,Ds or None
# ---- Thế dựng sẵn ----
def sap(vai_y,mui=-.78,cham='mui',nghieng=0,chan_y=0):
    """Người thẳng, mặt úp, đầu về phía +z, tì mũi chân (hoặc gối) ở z=mui, vai cao vai_y."""
    if cham=='mui': a=np.array([0,.123+chan_y,mui+.012]); L=NGUOI
    else: a=np.array([0,.060,mui]); L=VAI+.402
    th=np.arcsin(np.clip((vai_y-a[1])/L,-1,1))
    if cham=='mui': a[1]+=.030*np.clip((22-np.degrees(th))/18,0,1); th=np.arcsin(np.clip((vai_y-a[1])/L,-1,1))   # người càng nằm ngang, bàn chân càng dựng đứng: cổ chân cao hơn để mũi chân không lún
    return dict(vai=(0,vai_y,a[2]+L*np.cos(th)),than=(0,90-np.degrees(th),0),cg=(0,2,0,-22) if cham=='mui' else (0,2,96,30),tua=(a,cham))
def mui_chan(rig,pt,z=0,y=0):
    """Cổ chân (y, z) khi nhón gót pt độ mà mũi chân đứng yên; z, y là chỗ cổ chân nếu bàn chân áp sàn."""
    a=np.radians(pt); d=rig.h['toes.L']-rig.h['foot.L']; return y+rig.h['foot.L'][1]+nhac_got(rig,pt),z+d[2]*(1-np.cos(a))-d[1]*np.sin(a)
def van(rig,vai_y,pt=60,z0=-.78,cao=0,**k):
    """Người thẳng, mặt úp, theo số đo đang dùng: vai cao vai_y, mũi chân đứng yên ở z0 trên mặt cao `cao`, bàn chân dựng pt độ. pt lớn hơn thì cả người trườn ra trước."""
    y,z=mui_chan(rig,pt,z0,cao); L=rig.h['upperarm01.L'][1]-rig.h['upperleg01.L'][1]+.997*rig.leg; a=np.arcsin((vai_y-y)/L); return dict(that=1,vai=(0,vai_y,z+L*np.cos(a)),than=(0,90-np.degrees(a),0),cg=(0,2,0,pt-90+np.degrees(a)),tua=(np.array([0,y,z]),'mui'),**k)
def quy(rig,vai_y,z0=-.52,**k):
    """Như van nhưng tì gối ở z0."""
    y=.055; L=rig.h['upperarm01.L'][1]-rig.h['upperleg01.L'][1]+rig.R['L']['T1']; a=np.arcsin((vai_y-y)/L); return dict(that=1,vai=(0,vai_y,z0+L*np.cos(a)),than=(0,90-np.degrees(a),0),cg=(0,2,96,30),tua=(np.array([0,y,z0]),'goi'),**k)
def tam_van(rig,vai=(.555,.30),pt=60,**k):
    """Tấm ván theo số đo đang dùng: vai (cao, z), người thẳng, tì mũi chân. Trả về thế và chỗ cổ chân (y, z)."""
    L=rig.h['upperarm01.L'][1]-rig.h['upperleg01.L'][1]+.997*rig.leg; c=mui_chan(rig,pt)[0]; a=np.arcsin((vai[0]-c)/L); cz=vai[1]-L*np.cos(a)
    return dict(that=1,vai=(0,*vai),than=(0,90-np.degrees(a),0),**k),(c,cz)
def theo_hong(rig,q):
    """Đổi một thế viết bằng vai (số đo đang dùng) sang viết bằng hông, để ghép được với các thế viết bằng hông."""
    q=dict(q); C=euler(*q['than']); S,B=tru(rig,C@euler(*q.get('cong',(0,0,0))),C,q.get('nhun',(0,0))); q['hong']=tuple(np.asarray(q.pop('vai'),float)+(B['L']+B['R']-S['L']-S['R'])/2); return q
def ngua(vai_y,got=.80,mui=-12,chan_y=0):
    """Người thẳng, mặt ngửa, đầu về phía -z, tì gót chân ở z=got, vai cao vai_y."""
    a=np.array([0,.085+chan_y,got]); th=np.arcsin(np.clip((vai_y-a[1])/NGUOI,-1,1)); return dict(vai=(0,vai_y,a[2]-NGUOI*np.cos(th)),than=(0,-90+np.degrees(th),0),cg=(0,2,0,mui),tua=(a,'mui'))
def dung(rong=.12,yaw=8,z=0): return dict(hong=(0,.862,-.01+z),cd=(rong,.066,z,yaw,0))
def nam(z=-.42,**k): return {**dict(vai=(0,.118,z),than=(0,-90,0),dau=(0,6)),**k}
XA_SAP=dict(f=(0,1,.22),p=(0,-.22,1)); XA_NGUA=dict(f=(0,1,-.22),p=(0,-.22,-1))   # nắm xà khi treo: tay úp, tay ngửa
XUOI=dict(tg=(6,60,8,0),pn=(-1,0,.1))
