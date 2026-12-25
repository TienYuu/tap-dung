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
Thêm L hoặc R vào tên kênh để đặt riêng từng bên (ví dụ cgL)."""
from theo_khop import *
CO,NG,R_VONG=.088,.022,.104   # cổ tay tới chỗ nắm: dọc bàn tay, về phía lòng bàn tay; bán kính tâm ống vòng
VAI,CHAN,NGUOI=.424,.801,1.225  # khớp háng tới khớp vai, khớp háng tới cổ chân, khớp vai tới cổ chân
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
    """Vị trí khớp gốc, điểm giữa hai vai và hai háng khi khớp gốc ở 0."""
    P={'root':np.zeros(3)}; G={'root':Gp}
    for b,t in (('spine05',.18),('spine04',.38),('spine03',.6),('spine02',.85),('spine01',1)): G[b]=slerp(Gp,Gc,t); rig.pos(G,P,b)
    for sd,sg in (('L',1),('R',-1)):
        G['clavicle.'+sd]=G['shoulder01.'+sd]=Gc@rot([0,0,1],sg*nhun[0])@rot([0,1,0],-sg*nhun[1])
        for b in ('clavicle.','shoulder01.','upperarm01.'): rig.pos(G,P,b+sd)
    h=rig.h; return (P['upperarm01.L']+P['upperarm01.R'])/2,Gp@((h['upperleg01.L']+h['upperleg01.R'])/2-h['root'])
def quat(M):
    w=logm(M); n=np.linalg.norm(w); return [0,0,0,1] if n<1e-9 else [*(w/n*np.sin(n/2)),np.cos(n/2)]
def tap(rig,nhip,the,dc=None,neo=(None,2.6,None),fps=12.5,lam=1.0):
    """nhip: [(giây, tên thế)]; the: {tên: thế}; dc: dụng cụ đi theo tay ('ta', 'vong', 'ta_doc', 'ta_trai'); neo: điểm treo vòng, None là thẳng phía trên chỗ nắm lúc đầu."""
    goc={**MACDINH,**the[nhip[0][1]]}; day=[(t,{**goc,**the[n]}) for t,n in nhip]; Ts=np.arange(0,nhip[-1][0]+1e-6,1/fps); C={}
    kenh=set(k.rstrip('LR') if k[:-1] in goc or k[:-1] in ('cg','cd','tg','nam','co','tv') else k for k in goc)|{k[:-1] for k in goc if k[-1] in 'LR'}
    def tri(q,k,sd):
        if k+sd in q: return np.asarray(q[k+sd],float)
        v=np.asarray(q[k],float); return v if sd=='L' else v*[-1,1,1,-1,1] if k=='cd' else v*[-1,*[1]*(len(v)-1)] if k in SOI else v
    muot=lambda M:gauss(np.array([M(t) for t in Ts]),lam) if lam else np.array([M(t) for t in Ts])
    for k in ('hong','vai','than','cong','dau','nhun'):
        if k in goc: C[k]=muot(Moc([(t,np.asarray(q[k],float)) for t,q in day]))
    for sd in 'LR':
        for k in ('nam','co','tv','tg','kh','f','p','pn','cd','cg','goi'):
            if all(k in q or k+sd in q for _,q in day): C[k+sd]=muot(Moc([(t,tri(q,k,sd)) for t,q in day]))
        C['hinh'+sd]=[(t,q.get('hinh'+sd,q['hinh'])) for t,q in day]
    chan_mode={sd:next((k for k in ('cd','cg') if k+sd in goc),'cd' if 'cd' in goc and 'cg'+sd not in goc else 'cg') for sd in 'LR'}
    tay_mode={sd:next((k for k in ('nam','co','tv','tg') if k+sd in goc),next((k for k in ('nam','co','tv','tg') if k in goc),'tg')) for sd in 'LR'}
    Qs,Rs,Ps,Ds=[],[],[],[]; prev={'L':0,'R':0}; ank0=rig.h['foot.L'][1]; treo=None
    for i,t in enumerate(Ts):
        v=lambda k,d=None:C[k][i] if k in C else d
        Gc=euler(*v('than')); Gp=Gc@euler(*v('cong')); S0,H0=tru(rig,Gp,Gc,v('nhun')); goc0=(v('vai')-S0) if 'vai' in C else v('hong')-H0
        c=dict(Gp=Gp,Gc=Gc,Gh=Gc@euler(*v('dau')),pelvis=goc0); X={'root':goc0}
        for sd,sg in (('L',1),('R',-1)):
            r=rig.R[sd]; q=dict(vai=tuple(v('nhun')),tw0=prev[sd]); m=tay_mode[sd]; f,p=v('f'+sd),v('p'+sd)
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
            else: F=euler(w[3]*(1),w[4]); q.update(an=w[:3],chan=F,goi=v('goi'+sd,euler(y=w[3])@np.array([0,0,1.])))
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
                pp=U(p-fx*(p@fx)); q['f'],q['p']=fx,pp
                if m=='nam': q['wr']=w-fx*CO-pp*NG
            G,P=rig.solve(c)
            if all(c[sd]['_m'][2] is not None or c[sd]['_m'][0]=='tg' for sd in 'LR'): break
        for sd in 'LR': prev[sd]=c[sd]['tw']
        Qs.append(rig.local(G)); Rs.append(P['root']); Ps.append((G,P))
        if dc:
            o=[]; N={sd:P['wrist.'+sd]+c[sd]['f']*CO+c[sd]['p']*NG for sd in 'LR'}; T={sd:np.cross(c[sd]['f'],c[sd]['p']) for sd in 'LR'}
            if treo is None: treo={sd:np.array([N[sd][k] if neo[k] is None else neo[k]*(1 if k or sd=='L' else -1) for k in range(3)]) for sd in 'LR'}
            for sd in 'LR':
                if dc=='vong': y=U(treo[sd]-N[sd]); ax=T[sd]; ax=U(ax-y*(ax@y)); M=np.stack([ax,y,np.cross(ax,y)],1); o.append([*(N[sd]+y*R_VONG),*quat(M)])
                elif dc=='ta' or (dc=='ta_trai' and sd=='L') or (dc=='ta_phai' and sd=='R'): x=T[sd]; M=np.stack([x,c[sd]['f'],np.cross(x,c[sd]['f'])],1); o.append([*N[sd],*quat(M)])
            if dc=='ta_doc': m=(N['L']+N['R'])/2; d=U(c['L']['f']+c['R']['f']); z=U(Gc[:,2]-d*(Gc[:,2]@d)); M=np.stack([d,np.cross(z,d),z],1); o=[[*(m+d*.0),*quat(M)]]
            Ds.append(o)
    return Ts,np.array(Qs),np.array(Rs),Ps,Ds or None
# ---- Thế dựng sẵn ----
def sap(vai_y,mui=-.78,cham='mui',nghieng=0,chan_y=0):
    """Người thẳng, mặt úp, đầu về phía +z, tì mũi chân (hoặc gối) ở z=mui, vai cao vai_y."""
    if cham=='mui': a=np.array([0,.118+chan_y,mui+.012]); L=NGUOI
    else: a=np.array([0,.060,mui]); L=VAI+.402
    th=np.arcsin(np.clip((vai_y-a[1])/L,-1,1)); return dict(vai=(0,vai_y,a[2]+L*np.cos(th)),than=(0,90-np.degrees(th),0),cg=(0,2,0,-22) if cham=='mui' else (0,2,96,30))
def ngua(vai_y,got=.80,mui=-12,chan_y=0):
    """Người thẳng, mặt ngửa, đầu về phía -z, tì gót chân ở z=got, vai cao vai_y."""
    a=np.array([0,.085+chan_y,got]); th=np.arcsin(np.clip((vai_y-a[1])/NGUOI,-1,1)); return dict(vai=(0,vai_y,a[2]-NGUOI*np.cos(th)),than=(0,-90+np.degrees(th),0),cg=(0,2,0,mui))
def dung(rong=.12,yaw=8,z=0): return dict(hong=(0,.862,-.01+z),cd=(rong,.066,z,yaw,0))
def nam(z=-.42,**k): return {**dict(vai=(0,.118,z),than=(0,-90,0),dau=(0,6)),**k}
XA_SAP=dict(f=(0,1,.22),p=(0,-.22,1)); XA_NGUA=dict(f=(0,1,-.22),p=(0,-.22,-1))   # nắm xà khi treo: tay úp, tay ngửa
XUOI=dict(tg=(6,60,8,0),pn=(-1,0,.1))
