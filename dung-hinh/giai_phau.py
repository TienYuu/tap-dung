"""Người mẫu giải phẫu cơ: lấy bề mặt cơ thật (Écorché, CC BY-SA 4.0) in lên lưới người MakeHuman (CC0) đã có xương.
Làm bốn việc: khớp hai cơ thể, chép độ nổi, thớ cơ, gân lên lưới và ảnh, thay đầu bằng đầu trơn không ngũ quan, rồi ghi bản đồ 16 nhóm cơ."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage as nd, sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components
from tu_the import U
from nguoi import Nguoi
from giai_phau_nguon import doc
from giai_phau_khop import Khop
CO=2048
# nhóm cơ: (mã, tên, các mẩu tên trong mô hình giải phẫu). Thứ tự là giá trị điểm ảnh của data/people/muscles.png, không đổi.
NHOM=[('nguc','Ngực',['pectoralis major']),('xo','Lưng xô',['latissimus dorsi','teres major']),('thang','Cơ thang',['trapezius']),('vai_sau','Vai sau',['Spinal part of # deltoid','infraspinatus','teres minor']),('vai','Vai trước và giữa',['Acromial part of # deltoid','Clavicular part of # deltoid']),
 ('tay_truoc','Tay trước',['biceps brachii','brachialis','coracobrachialis']),('tay_sau','Tay sau',['triceps brachii','anconeus']),('cang_tay','Cẳng tay',['brachioradialis','carpi','palmaris','extensor digitorum','extensor digiti','digitorum superficialis','pronator teres','pollicis longus','pollicis brevis','digitorum profundus']),
 ('bung','Bụng',['rectus abdominis']),('lien_suon','Liên sườn',['external oblique','serratus anterior']),('lung_duoi','Lưng dưới',['thoracolumbar','iliocostalis','longissimus','spinalis','multifidus']),('mong','Mông',['gluteus','tensor fasciae']),
 ('dui_truoc','Đùi trước',['rectus femoris','vastus','sartorius']),('dui_sau','Đùi sau',['biceps femoris','semimembranosus','semitendinosus']),('dui_trong','Đùi trong',['adductor longus','adductor magnus','adductor brevis','pectineus','gracilis']),('bap_chan','Bắp chân',['gastrocnemius','soleus','calcaneal'])]
# hướng thớ cơ bên trái cho những cơ tấm mà trục dài của lưới không phải hướng thớ
THO={'external oblique':(-.62,-.72,.3),'gluteus maximus':(.72,-.69,.1),'gluteus medius':(.25,-.95,0),'latissimus dorsi':(.62,.78,.1),'Descending part of # trapezius':(.75,-.66,0),'Transverse part of # trapezius':(1,.05,0),'Ascending part of # trapezius':(.42,.9,0),
 'Clavicular part of # pectoralis':(.86,-.5,0),'Sternocostal part of # pectoralis':(.95,.3,-.1),'Abdominal part of # pectoralis':(.7,.7,-.1),'deltoid':(.25,-.97,0),'serratus anterior':(-.35,-.5,.8),'infraspinatus':(.85,.5,0),'frontalis':(0,1,0),'temporalis':(0,1,0),'thoracolumbar':(.2,.98,0),'iliotibial':(0,1,0)}
def hop(ten,mau):
    t=ten.replace('left','#').replace('right','#').replace('Left ','').replace('Right ',''); return mau in t
def rai(P,I,N,C,k,r):
    a,b,c=I.T; ar=np.linalg.norm(np.cross(P[b]-P[a],P[c]-P[a]),axis=1); i=r.choice(len(I),k,p=ar/ar.sum()); u=r.random((k,2)); u=np.where(u.sum(1,keepdims=True)>1,1-u,u); w=np.c_[1-u.sum(1),u][...,None]
    return (P[I[i]]*w).sum(1),(N[I[i]]*w).sum(1),(C[I[i]]*w).sum(1)
def tho_co(d,p,m):
    """Toạ độ ngang thớ u và hướng ngang b tại từng điểm: các đường u bằng nhau chụm về hai đầu cơ, giống thớ thật."""
    g=1 if d['side']!='right' else -1; a=next((np.array(v,float)*[g,1,1] for k,v in THO.items() if hop(d['name'],k)),None); c=p.mean(0); q=(p-c)[::max(1,len(p)//3000)]
    if a is None: a=np.linalg.svd(q,full_matrices=False)[2][0]
    a=U(a); ra=p-[0,0,0]; ra=(p-np.array([0,1,0])*(p@[0,1,0])[:,None])[:len(p)]; k=np.maximum((m*U_(ra)).sum(1),0)[:,None]; n=(m*k).sum(0); n=U(n-a*(n@a)); b=np.cross(a,n); s=(p-c)@a; x=(p-c)@b; lo,hi=np.quantile(s,[.004,.996]); t=np.clip((s-lo)/(hi-lo),0,1); K=26; o=np.minimum((t*K).astype(int),K-1)
    mn,mx=np.full(K,np.nan),np.full(K,np.nan)
    for i in range(K):
        y=x[o==i]
        if len(y)>12: mn[i],mx[i]=np.quantile(y,[.02,.98])
    ok=~np.isnan(mn); z=np.arange(K); mn,mx=[nd.gaussian_filter1d(np.interp(z,z[ok],e[ok]),1.6,mode='nearest') for e in (mn,mx)]; cc=(z+.5)/K; ce,w=(np.interp(t,cc,(mn+mx)/2),np.interp(t,cc,(mx-mn)/2)+.0015); return np.arcsin(np.clip((x-ce)/w,-.999,.999)),t,np.tile(b,(len(p),1)),float(w.max())
def U_(v): return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-12)
def nhieu(u,v,h):
    """Nhiễu trơn 2 chiều, lặp lại được."""
    f=lambda i,j:np.modf(np.sin(i*127.1+j*311.7+h*74.7)*43758.5453)[0]; i,j=np.floor(u),np.floor(v); a,b=u-i,v-j; a,b=a*a*(3-2*a),b*b*(3-2*b); g=lambda p,q:np.abs(f(i+p,j+q)); return (g(0,0)*(1-a)+g(1,0)*a)*(1-b)+(g(0,1)*(1-a)+g(1,1)*a)*b
def sum_mo(L,d,k):
    for _ in range(k): d=.4*d+.6*(L@d)
    return d
def lap(F,n):
    e=np.concatenate([np.stack([F[:,i],F[:,(i+1)%4]],1) for i in range(4)]); e=np.concatenate([e,e[:,::-1]]); A=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)); A.data[:]=1; return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def phap(P,T):
    n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); N=np.zeros_like(P)
    for k in range(3): np.add.at(N,T[:,k],n)
    return U_(N)
def chia_nho(V,F,W,uv,FT):
    """Chia lưới một lần kiểu Catmull-Clark. F, FT: tứ giác theo đỉnh và theo UV."""
    def canh(F): e=np.sort(np.concatenate([np.stack([F[:,i],F[:,(i+1)%4]],1) for i in range(4)]),1); q,i,c=np.unique(e,axis=0,return_inverse=True,return_counts=True); return q,i.reshape(4,-1).T,c
    n=len(V); E,ei,cn=canh(F); nf=len(F); cf=V[F].mean(1); sf=np.zeros((len(E),3)); 
    for k in range(4): np.add.at(sf,ei[:,k],cf)
    giua=V[E].mean(1); trong=cn==2; me=np.where(trong[:,None],(giua*2+sf)/4,giua)
    val=np.zeros(n); Fa=np.zeros((n,3)); np.add.at(val,F.ravel(),1); np.add.at(Fa,F.ravel(),np.repeat(cf,4,0)); Ra=np.zeros((n,3)); vc=np.zeros(n); np.add.at(vc,E.ravel(),1); np.add.at(Ra,E.ravel(),np.repeat(giua,2,0)); k=np.maximum(val,1)[:,None]; Vn=(Fa/k+2*Ra/np.maximum(vc,1)[:,None]+(k-3)*V)/k
    bien=np.zeros(n,bool); bien[E[~trong].ravel()]=True; Vn=np.where((bien|(val<3))[:,None],V,Vn); P=np.concatenate([Vn,me,cf]); w=np.concatenate([W,W[E].mean(1),W[F].mean(1)])
    ET,eit,_=canh(FT); m=len(uv); uv2=np.concatenate([uv,uv[ET].mean(1),uv[FT].mean(1)])
    f=lambda F,ei,n,ne:np.concatenate([np.stack([F[:,i],n+ei[:,i],n+ne+np.arange(nf),n+ei[:,i-1]],1) for i in range(4)]); return P,f(F,ei,n,len(E)),w,uv2,f(FT,eit,m,len(ET))
def in_anh(uv,T,so,size=CO):
    """Rải thuộc tính đỉnh `so` (mảng theo đỉnh UV) ra ảnh. Trả về chỉ số điểm ảnh và giá trị."""
    q=uv[T]*size-.5; ix,tr,ba=[],[],[]
    for i,t in enumerate(q):
        x0,y0=np.floor(t.min(0)).astype(int); x1,y1=np.ceil(t.max(0)).astype(int); d=(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(t[1,1]-t[0,1])
        if abs(d)<1e-9: continue
        xs,ys=np.meshgrid(np.arange(max(x0,0),min(x1,size-1)+1),np.arange(max(y0,0),min(y1,size-1)+1)); u=((xs-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(ys-t[0,1]))/d; v=((t[1,0]-t[0,0])*(ys-t[0,1])-(xs-t[0,0])*(t[1,1]-t[0,1]))/d; k=(u>=-1e-3)&(v>=-1e-3)&(u+v<=1.001)
        ix.append(ys[k]*size+xs[k]); u,v=u[k],v[k]; tr.append(np.full(len(u),i)); ba.append(np.stack([1-u-v,u,v],1))
    ix,tr,ba=map(np.concatenate,(ix,tr,ba)); ix,j=np.unique(ix,return_index=True); return ix,tr[j],ba[j]
class GiaiPhau:
    def __init__(s,co=1.,mau=5.2e5,muon=3):
        r=np.random.default_rng(1); s.D=D=doc(); s.n=n=Nguoi(co); K=Khop(n,D); V=n.S(n.V[:13380]); s.W=n.W[:13380]; s.F=F=np.array([[q[0] for q in f] for f in n.F]); s.FT=np.array([[q[1] for q in f] for f in n.F]); s.uv=np.c_[n.T[:,0],1-n.T[:,1]]; T=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); s.T=T
        L=lap(F,len(V)); s.L=L
        Q=[]; bo=[d for d in D if 'rectus abdominis' in d['name']]; kb=cKDTree(np.concatenate([d['P'] for d in bo]))
        for i,d in enumerate(D):
            dt=np.linalg.norm(np.cross(d['P'][d['I'][:,1]]-d['P'][d['I'][:,0]],d['P'][d['I'][:,2]]-d['P'][d['I'][:,0]]),axis=1).sum()/2; k=int(dt*mau*(1.6 if 'superficial' in d['layer'] else .8))+30; p,m,c=rai(d['P'],d['I'],d['N'],d['C'],k,r); m=U_(m)
            if 'muscle' in d['layer']: u,t,b,w=tho_co(d,p,m)
            else: u,t,b,w=np.zeros(k),np.zeros(k),np.zeros((k,3)),.01
            if any(q in d['name'] for q in ('external oblique','internal oblique','transversus abdominis')):   # bao gân trước bụng: bỏ để thấy cơ thẳng bụng
                h,_=kb.query(p); g=~((h<.014)&(p[:,2]>.0)&(np.abs(p[:,0])<.085)); p,m,c,u,t,b=[x[g] for x in (p,m,c,u,t,b)]
            Q.append((p,m,c,u,t,b,np.full(len(p),w),np.full(len(p),i)))
        s.p,s.m,s.c,s.u,s.t,s.b,s.w,s.i=[np.concatenate(x) for x in zip(*Q)]; X,_=K.di(V,s.W); s.X0=X; s.chia_vung(X)
        for lan,(mt,xa) in enumerate(((90,.05),(60,.04),(40,.035),(26,.03),(18,.025),(12,.02),(9,.02),(7,.015))):
            N=phap(X,T); j=s.tim(X+N*(.018 if lan<4 else .010),s.vung); dl=((s.p[j]-X)*N).sum(1); ok=((s.m[j]*N).sum(1)>.15)&(np.abs(dl)<xa*1.6); dl=np.clip(np.where(ok,dl,0),-xa,xa)[:,None]*N; tr=ok.astype(float)[:,None]+1e-3; dl=dl*tr
            for _ in range(mt): dl,tr=L@dl,L@tr
            X=X+dl/tr
        for _ in range(muon): X=X*.5+(L@X)*.5
        s.V,s.X=V,X
    def chia_vung(s,X):
        """Tay và chân chỉ lấy cơ của chính nó: mô hình gốc để tay sát thân nên điểm gần nhất hay nhầm sang sườn hoặc đùi."""
        n=s.n; tong=lambda k:s.W[:,[i for i,b in enumerate(n.bones) if k(b)]].sum(1); tay=lambda b,c:b.endswith(c) and b.startswith(('upperarm02','lowerarm','wrist','finger','metacarpal')); chan=lambda b,c:b.endswith(c) and b.startswith(('upperleg02','lowerleg','foot','toe'))
        A=np.stack([tong(lambda b:tay(b,'.L')),tong(lambda b:tay(b,'.R')),tong(lambda b:chan(b,'.L')),tong(lambda b:chan(b,'.R'))],1); _,j=cKDTree(X).query(s.p[::4],workers=-1); i=s.i[::4]; k=np.maximum(np.bincount(i,minlength=len(s.D)),1); B=np.stack([np.bincount(i,A[j,c],minlength=len(s.D))/k for c in range(4)],1)
        than=np.array([any(q in d['name'] for q in ('serratus','latissimus','rib','oblique','transvers','pectoralis','teres','costal','Scapula','scapul')) and 'carpal' not in d['name'] for d in s.D]); s.vung=A; s.thuoc=B; delta=np.array(['deltoid' in d['name'] for d in s.D]); duoc=[((B[:,c]>.3)|(delta&(c<2)&(B[:,c]>B[:,1-c%2])))&~(than&(c<2)) for c in range(4)]+[(B[:,:2].max(1)<.35)|than|delta,np.ones(len(B),bool)]; s.cay=[]
        for d in duoc: k=np.flatnonzero(d[s.i]); s.cay.append((cKDTree(s.p[k]),k))
    def tim(s,x,A):
        """Mẫu gần nhất, theo vùng. A: trọng số tay trái, tay phải, chân trái, chân phải của từng điểm."""
        m=A.argmax(1); g=A.max(1); c=np.where(g>.5,m,np.where(A[:,:2].max(1)<.15,4,5)); j=np.zeros(len(x),int)
        for a,(t,k) in enumerate(s.cay):
            q=c==a
            if q.any(): j[q]=k[t.query(x[q],workers=-1)[1]]
        return j
    def nuong(s,noi=1.15,lam_muot=6):
        """Trả về lưới cuối (đỉnh, tứ giác, trọng số, UV) và các ảnh: màu, pháp tuyến, nhóm cơ."""
        n=s.n; h=n.S(n.V[:13380]); V=s.V.copy(); L=s.L; W=s.W; ix=n.ix; tay=[i for i,b in enumerate(n.bones) if b.startswith(('finger','metacarpal','wrist'))]; mat=W[:,ix['head']]+W[:,ix['neck03']]*.5; giu=np.clip(W[:,tay].sum(1)+mat+W[:,[ix['foot.L'],ix['foot.R']]].sum(1),0,1)
        # làm mượt múi cơ nặn sẵn của MakeHuman, nhường chỗ cho múi cơ thật
        for k in range(lam_muot*2): D=(L@V-V)*(.5 if k%2==0 else -.52); V=V+D*(1-giu)[:,None]
        # đáy chậu và bẹn: làm mượt trọng số xương để gập hông sâu da không nhọn ra
        y,x=s.V[:,1],np.abs(s.V[:,0]); ben=np.clip((.115-x)/.05,0,1)*np.clip((y-.69)/.04,0,1)*np.clip((.90-y)/.05,0,1); W=W.copy()
        for _ in range(16): W=W*(1-.6*ben[:,None])+.6*ben[:,None]*(L@W)
        W=mem_khop(n,V,W,L)
        P,F,Wn,uv,FT=chia_nho(V,s.F,W,s.uv,s.FT); X=chia_nho(s.X,s.F,W,s.uv,s.FT)[0]; giu,mat=[np.clip(chia_nho(np.c_[q,q,q],s.F,W,s.uv,s.FT)[0][:,0],0,1) for q in (giu,mat)]; vung=np.stack([np.clip(chia_nho(np.c_[q,q,q],s.F,W,s.uv,s.FT)[0][:,0],0,1) for q in s.vung.T],1)
        T=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); TT=np.concatenate([FT[:,[0,1,2]],FT[:,[0,2,3]]]); NP,NX=phap(P,T),phap(X,T)
        # biến đổi cục bộ từ lưới gốc sang lưới đã khớp
        def goc(P): e1,e2=P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]; m=np.cross(e1,e2); a=np.linalg.norm(m,axis=1,keepdims=True)+1e-14; return np.stack([e1,e2,m/a*np.sqrt(a)],2),a[:,0]
        A,ar=goc(P); B,_=goc(X); J=B@np.linalg.inv(A+np.eye(3)*1e-12); Jv=np.zeros((len(P),3,3)); w=np.zeros(len(P))
        for k in range(3): np.add.at(Jv,T[:,k],J*ar[:,None,None]); np.add.at(w,T[:,k],ar)
        Jv/=w[:,None,None]
        L2=lap(F,len(P)); j=s.tim(X+NX*.008,vung); d=((s.p[j]-X)*NX).sum(1); ok=(s.m[j]*NX).sum(1)>0; d=np.clip(np.where(ok,d,-.002),-.010,.010)*np.exp(-(np.abs(d)/.012)**4)
        for _ in range(2): d=.5*d+.5*(L2@d)
        fc=chau(P); nhan=np.clip(fc/.006+.5,0,1); d=d*(1-nhan)+nhan*np.minimum(sum_mo(L2,d,30),.0); co=1/np.cbrt(np.maximum(np.linalg.det(Jv),1e-3)); k=noi*(1-.75*mat)*(1-.35*giu); P2=P+NP*(d*co*k)[:,None]
        for _ in range(1): P2=.75*P2+.25*(L2@P2)
        N2=phap(P2,T); s.luoi=(P2,F,Wn,uv,FT,N2)
        s.goc=(P,X,NX,Jv,vung,Wn,L2,nhan); s.noi=P2
        # ảnh: từng điểm ảnh tìm điểm gần nhất trên bề mặt cơ thật
        px,tr,ba=in_anh(uv,TT,None); tv=T[tr]; I=lambda a:(a[tv]*ba.reshape(len(ba),3,*[1]*(a.ndim-1))).sum(1); x,m=I(X),U_(I(NX)); j=s.tim(x+m*.006,I(vung)); S=CO*CO; i=s.i[j]
        ten=[q['name'] for q in s.D]; loai=np.array([0 if 'muscle' not in q['layer'] else 1 for q in s.D]); C=s.c[j]; gan=np.clip((C[:,1]/(C[:,0]+1e-4)-.16)/.6,0,1); xuong=loai[i]==0; gan=np.where(xuong,1,gan); gan=np.where(np.isin(i,[a for a,t in enumerate(ten) if 'Linea alba' in t or 'iliotibial' in t or 'thoracolumbar' in t or 'calcaneal' in t or 'retinaculum' in t]),.8,gan)
        M=np.zeros(S,bool); M[px]=True; anh=lambda v,f=0.:(lambda a:(a.__setitem__(px,v),a)[1])(np.full((S,)+np.shape(v)[1:],f,float)).reshape((CO,CO)+np.shape(v)[1:]); Mi=M.reshape(CO,CO).astype(float)
        def mo(a,sg):   # làm mờ chỉ trong vùng có da
            f=lambda b:nd.gaussian_filter(b,sg,truncate=3); k=f(Mi)+1e-6; return (f(a*Mi)/k if a.ndim==2 else np.stack([f(a[...,c]*Mi)/k for c in range(a.shape[2])],2))
        lay=lambda a:a.reshape((S,)+a.shape[2:])[px]
        tin=np.exp(-(np.linalg.norm(s.p[j]-x,axis=1)/.014)**4)*np.clip(((s.m[j]*m).sum(1)-.1)/.4,0,1); tin=lay(mo(anh(tin),7)); tin=np.clip((tin-.35)/.45,0,1); mem=lay(mo(anh(gan),14)); gn=lay(mo(anh(gan),1.2)); gn=gn*tin+np.minimum(mem,.3)*(1-tin); dd=((s.p[j]-x)*m).sum(1); dd=np.clip(dd,-.015,.012); hd=anh(dd); lom=lay(mo(hd,1.0)-mo(hd,9)); lom2=lay(mo(hd,2)-mo(hd,26))
        Jp=I(Jv); mb=U_(np.einsum('vji,vj->vi',Jp,s.m[j])); Nn=U_(I(NP)); mb=np.where(((mb*Nn).sum(1)<.05)[:,None],Nn,mb); hp=lay(mo(anh(mb),1.0)-mo(anh(mb),22))
        u,t,wm=s.u[j],s.t[j],s.w[j]; kh=.0021; a=u*wm*.75/kh; e=.12; sh=i*7.31%97; f=lambda q:.62*nhieu(q,t*5,sh)+.38*nhieu(q*2.3+9,t*9,sh+31); so=f(a); doc_=(f(a+e)-f(a-e))/(2*e)
        fp=I(chau(P)); nh=np.clip(fp/.0024+.5,0,1); vien=np.exp(-(fp/.0026)**2)*(I(P)[:,1]<.965); mua=(1-nh)*(1-gn)*(1-xuong)*(1-.7*I(mat[:,None])[:,0]); bb=U_(np.linalg.solve(Jp+np.eye(3)*1e-9,s.b[j][...,None])[...,0]); 
        mua=mua*(.35+.65*tin); mt=U_(Nn+hp*tin[:,None]*(1.05*(1-.45*I(mat[:,None]))*(1-nh[:,None]))-bb*(doc_*.30*mua)[:,None])
        # ranh giữa hai cơ: rãnh hẹp
        ii=np.full(S,-1); ii[px]=i; ii=ii.reshape(CO,CO); ria=np.zeros((CO,CO),bool); ria[:,1:]|=(ii[:,1:]!=ii[:,:-1]); ria[1:]|=(ii[1:]!=ii[:-1]); ria&=Mi>0; ran=lay(nd.gaussian_filter(ria.astype(float),1.1))*1.6
        xam=.635+.15*(so-.5)*2*mua; sang=xam*(1-gn)+(.86+.03*(so-.5))*gn; che=np.clip(1+lom*110,.66,1.10)*np.clip(1+lom2*30,.72,1.08)*(1-.26*np.clip(ran,0,1)*(1-.5*gn)); che=1+(che-1)*tin; sang=np.clip(sang*che,.05,.97); sang=sang*(1-nh)+.76*nh; sang=sang*(1-.8*vien)+.90*.8*vien; dt=buoc(-.056,-.029,ranh_dau(I(P)))*(np.abs(I(P)[:,0])<.12); sang=sang*(1-dt)+.76*dt
        s.mau=dict(sang=anh(sang),nhom=i)
        # pháp tuyến theo hệ của three.js: T, B là hướng tăng của u, v trên bề mặt
        q0,q1=P2[T[:,1]]-P2[T[:,0]],P2[T[:,2]]-P2[T[:,0]]; s0,s1=uv[TT[:,1]]-uv[TT[:,0]],uv[TT[:,2]]-uv[TT[:,0]]; Nf=U_(I(N2)); a,b=q0[tr],q1[tr]; c0,c1=np.cross(b,Nf),np.cross(Nf,a); Tg=c0*s0[tr,:1]+c1*s1[tr,:1]; Bg=c0*s0[tr,1:]+c1*s1[tr,1:]; de=np.maximum((Tg**2).sum(1),(Bg**2).sum(1)); Tg,Bg=Tg/np.sqrt(de+1e-20)[:,None],Bg/np.sqrt(de+1e-20)[:,None]
        # chuyển pháp tuyến mong muốn (so với lưới chưa nổi) sang lưới đã nổi, giữ phần chi tiết
        G=np.stack([Tg,Bg,Nf],2); z=np.linalg.solve(G+np.eye(3)*1e-9,mt[...,None])[...,0]; z[:,2]=np.maximum(z[:,2],.25); z=U_(z)*(1-dt[:,None])+np.array([0,0,1.])*dt[:,None]; z=U_(z); pt=anh(z); pt[Mi==0]=[0,0,1]
        nhom=np.zeros(len(s.D),int)
        for a,t in enumerate(ten):
            if loai[a]:
                for k,(_,_,ms) in enumerate(NHOM):
                    if any(hop(t,q) for q in ms): nhom[a]=k+1; break
        gi=np.zeros(S,'u1'); ta=W[:,[a for a,b in enumerate(n.bones) if b.startswith(('upperarm','lowerarm','wrist'))]].sum(1); ta=I(np.clip(chia_nho(np.c_[ta,ta,ta],s.F,W,s.uv,s.FT)[0][:,0],0,1)); q=nhom[i]; gi[px]=np.where((nh>.5)|(dt>.5)|(np.isin(q,[6,7,8])&(ta<.5)),0,q); gi=gi.reshape(CO,CO)
        xa=nd.distance_transform_edt(np.pad(anh(dt>.999)>.5,1))[1:-1,1:-1]; yy,xx=np.unravel_index(xa.argmax(),xa.shape); s.luoi=dau_tron(s.luoi,h,n.W[:13380,ix['head']],ix['head'],((xx+.5)/CO,(yy+.5)/CO,xa.max()*.6/CO))
        # nới màu ra ngoài mép mảnh UV để không lộ đường nối
        _,(yy,xx)=nd.distance_transform_edt(Mi==0,return_indices=True); return anh(sang)[yy,xx],pt[yy,xx],gi[yy,xx],gn
def mem_khop(n,V,W,L):
    """Trải rộng vùng chuyển trọng số quanh khớp vai, háng, gối, khuỷu và cột sống, để thịt đi theo khớp chứ không gãy nếp."""
    a=np.zeros(len(V))
    for b,r,k in (('upperarm01',.15,1.),('upperarm02',.10,.8),('upperleg01',.15,.7),('lowerleg01',.10,.6),('lowerarm01',.065,.5),('lowerarm02',.07,.6),('spine03',.16,.6),('spine05',.14,.6)):
        for q in (['.L','.R'] if not b.startswith('spine') else ['']): a=np.maximum(a,k*np.exp(-(np.linalg.norm(V-n.head[b+q],axis=1)/r)**4))
    a=a[:,None]
    for _ in range(22): W=W*(1-a)+a*(L@W)
    return W
def chau(P):
    """Khoảng cách (m, dương là bên trong) tới mảng chậu để nhẵn: hình tam giác trước mu, đáy chậu và khe mông."""
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; ben=(y-.775-1.42*np.maximum(x-.014,0))*.57; tren=.872+.112*np.clip(x/.13,0,1.1)**1.25-y; truoc=np.minimum(np.minimum(ben,tren),z); day=np.minimum(.031-x-np.maximum(.785-y,0)*.9,.81-y); khe=np.minimum(np.minimum(.012-x,.90-y),-z)
    return np.maximum(np.maximum(truoc,day),khe)
TAM=np.array([0,1.522,.044])
def buoc(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def ranh_dau(P):
    """Độ cao (m) so với đường cằm, góc hàm, chân sọ; dương là phần đầu."""
    return P[:,1]-(1.424+(.10-P[:,2])*.30)+.9*np.maximum(P[:,2]-.092,0)
def hinh_dau(V,mat,bac=5):
    """Mặt cong bậc thấp quanh tâm sọ, khớp với vòm sọ, má, cằm; bỏ qua mắt, mũi, miệng, tai. Trả về hàm hướng -> bán kính."""
    x,y,z=np.abs(V[:,0]),V[:,1],V[:,2]; d=V-TAM; r=np.linalg.norm(d,axis=1); d=d/r[:,None]; k=np.flatnonzero((mat>.5)&(ranh_dau(V)>-.012)); t=cKDTree(d[k]); ngoai=np.zeros(len(V),bool); ngoai[k]=[r[i]>r[k[q]].max()-.004 for i,q in zip(k,t.query_ball_point(d[k],.05))]
    tot=ngoai&~((x>.062)&(z<.085)&(z>-.03)&(y<1.56)&(y>1.44))&~((x<.026)&(z>.12)&(y>1.468)&(y<1.525))&~((np.abs(y-1.522)<.02)&(z>.09))&~((np.abs(y-1.458)<.016)&(x<.034)&(z>.1))
    mu=[(a,b,e) for a in range(0,bac+1,2) for b in range(bac+1-a) for e in range(bac+1-a-b)]; H=lambda q:np.stack([q[:,0]**a*q[:,1]**b*q[:,2]**e for a,b,e in mu],1)
    e=np.array([[g*b,yy,zz] for g in (-1,1) for yy,b in ((1.485,.0645),(1.50,.0665),(1.515,.0685),(1.53,.0695)) for zz in (.0,.02,.04,.06)]*2)-TAM   # chỗ hai tai
    re=np.linalg.norm(e,axis=1); h,rr=np.concatenate([H(d[tot]),H(e/re[:,None])]),np.r_[r[tot],re]; w=np.ones(len(h))
    for _ in range(12): q=np.linalg.solve(h.T@(h*w[:,None])+np.eye(len(mu))*4e-6*len(h),h.T@(rr*w)); w=1/(1+((rr-h@q)/.003)**2)
    return lambda d:H(d)@q
def dau_tron(luoi,V,mat,DAU,o_uv,vong=30):
    """Cắt đầu ở đường hàm, thay bằng đầu trơn có lưới riêng, nối liền cổ. DAU: số thứ tự xương đầu. o_uv: tâm và bán kính ô ảnh phẳng dành cho đầu."""
    P,F,W,uv,FT,_=luoi; r=hinh_dau(V,mat); cao=ranh_dau(P); mp=W[:,DAU]; bo=(cao>0)&(mp>.02); g=~bo[F].any(1); e=np.concatenate([F[g][:,[a,(a+1)%4]] for a in range(4)]); c,l=connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2),False); chinh=np.bincount(l).argmax(); g&=l[F[:,0]]==chinh; F,FT=F[g],FT[g]
    e=np.concatenate([F[:,[a,(a+1)%4]] for a in range(4)]); co={(a,b) for a,b in e.tolist()}; sau={b:a for a,b in co if (b,a) not in co}; v=[next(iter(sau))]
    while sau[v[-1]]!=v[0]: v.append(sau[v[-1]])
    assert len(v)==len(sau),(len(v),len(sau)); v=np.array(v); m=len(v)   # viền cổ, một vòng
    # các vòng từ cổ lên đỉnh đầu: vòng đầu đúng viền cổ, càng lên càng đều
    dinh=np.array([0,1.,-.08]); dinh/=np.linalg.norm(dinh); e1=np.array([1.,0,0]); e2=np.cross(dinh,e1); d0=U_(P[v]-TAM); go=np.arccos(np.clip(d0@dinh,-1,1)); az=np.unwrap(np.arctan2(d0@e2,d0@e1)); deu=np.sign(az[-1]-az[0])*2*np.pi*np.arange(m)/m; em=lambda q:nd.gaussian_filter1d(q,m/24,mode='wrap')
    t=(np.arange(1,vong)/vong)[:,None]; u=buoc(0,.2,t); gm=(go*(1-u)+em(go)*u)*(1-t); am=az*(1-u)+(deu+em(az-deu))*u; D=np.cos(gm)[...,None]*dinh+np.sin(gm)[...,None]*(np.cos(am)[...,None]*e1+np.sin(am)[...,None]*e2); D=np.concatenate([D.reshape(-1,3),dinh[None]]); S=TAM+D*r(D)[:,None]
    n0=len(P); b=lambda i,j:v[j%m] if i==0 else n0+(i-1)*m+j%m; moi=np.array([[b(i,j),b(i,j+1),b(i+1,j+1),b(i+1,j)] for i in range(vong-1) for j in range(m)]+[[b(vong-1,j),b(vong-1,j+1),n0+len(D)-1,n0+len(D)-1] for j in range(m)])
    X=np.concatenate([P,S]); F2=np.concatenate([F,moi]); e=np.concatenate([F2[:,[a,(a+1)%4]] for a in range(4)]); e=e[e[:,0]!=e[:,1]]; A=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(X),)*2).tocsr(); A.data[:]=1; L=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    # nối mềm: gần viền theo đà của cổ, càng lên cao càng bám mặt cong
    k=np.arange(n0,len(X)); s=buoc(.004,.040,ranh_dau(S)); w=.05*s**2; M=(sp.identity(len(X))-L).tocsr(); B=(M.T@M).tocsr(); Bk=B[k]; f=np.setdiff1d(np.unique(Bk.indices),k); X[k]=spsolve((Bk[:,k]+sp.diags(w)).tocsc(),w[:,None]*S-Bk[:,f]@X[f])
    # trọng số xương: lấy của da cũ gần nhất rồi làm mượt
    da=np.flatnonzero((mp>.02)|(cao>-.03)); q=da[cKDTree(P[da]).query(X[k])[1]]; W2=np.concatenate([W,W[q]]); a=buoc(.0,.03,ranh_dau(X[k]))[:,None]; dau=np.zeros(W.shape[1]); dau[DAU]=1; W2[k]=W2[k]*(1-a)+dau*a
    for _ in range(12): W2[k]=(L@W2)[k]
    nu=len(uv); U=np.r_[v,k]; q=np.concatenate([d0,D]); q=np.stack([q@e1,q@e2],1)*(np.arccos(np.clip(q@dinh,-1,1))/np.maximum(np.linalg.norm(np.cross(q,dinh),axis=1),1e-6)/2.6)[:,None]; u2=np.array(o_uv[:2])+q*o_uv[2]; tra=np.full(len(X),-1); tra[U]=np.arange(len(U))+nu
    F2T=np.concatenate([FT,tra[moi]]); uv2=np.concatenate([uv,u2]); T=np.concatenate([F2[:,[0,1,2]],F2[:,[0,2,3]]]); T=T[(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    dung=np.unique(F2); tra=np.full(len(X),0); tra[dung]=np.arange(len(dung)); return X[dung],tra[F2],W2[dung],uv2,F2T,phap(X,T)[dung]
def luoi_uv(P,F,W,uv,FT,N):
    """Tách đỉnh theo UV, bỏ phần trong miệng và hốc mắt không thấy, giữ 8 xương mạnh nhất."""
    q=np.concatenate([np.stack([F[:,a],FT[:,a]],2) if 0 else np.stack([F[:,[0,1,2]] if a==0 else F[:,[0,2,3]],FT[:,[0,1,2]] if a==0 else FT[:,[0,2,3]]],2) for a in (0,1)]).reshape(-1,2); k,i=np.unique(q,axis=0,return_inverse=True); v,t=k.T; w=W[v]; j=np.argsort(-w,1)[:,:8]; w=np.take_along_axis(w,j,1); w/=w.sum(1,keepdims=True)
    return dict(P=P[v],N=N[v],UV=uv[t],J=j.astype('u1'),W=w,I=i.reshape(-1).astype('<u4'),src=v)
def ghi(f,G,mau,pt):
    from glb import Glb; from PIL import Image; from giai_phau_co import tinh,DAY
    n=G.n; g=Glb(); g.j['asset']['copyright']='Nguoi: MakeHuman (CC0). Co, gan: Ecorche (github.com/Charleeh/ecorche), CC BY-SA 4.0, da chinh sua. Based on BodyParts3D, (c) The Database Center for Life Science, CC BY 4.0, and Z-Anatomy by Gauthier Kervyn, CC BY-SA 4.0. Tep nay: CC BY-SA 4.0'; g.skeleton(n,2.); m=luoi_uv(*G.luoi); C,so,day,doc_,co,na=tinh(G); v=m['src']; a=Image.fromarray((mau*255).round().astype('u1')).convert('RGB'); b=Image.fromarray(((pt*.5+.5)*255).round().astype('u1'))
    g.mesh('da',m,g.mat('da',g.tex(a,'WEBP',82),g.tex(b,'WEBP',86),rough=.62),dict(_TAM=g.acc_buoc(np.round(C[v]/g.ti_le*32767).astype('<i2'),'VEC3',8),_CO=g.acc_byte(np.c_[so[v],np.round(np.clip(day[v]/DAY,0,1)*255),np.round(na[v]*255)]),_DOC=g.acc_buoc(np.round(np.clip(doc_[v],-1,1)*127).astype('i1'),'VEC3',4)),dict(day=DAY,co=co))
    g.save(f); print(f,os.path.getsize(f)//1024,'KB',len(m['P']),'đỉnh')
def xuat(thu_muc):
    """Ghi người mẫu và bản đồ nhóm cơ của app."""
    from PIL import Image
    G=GiaiPhau(); mau,pt,gi,_=G.nuong(); ghi(thu_muc+'/giai-phau.glb',G,mau,pt); Image.fromarray(gi[::2,::2]).save(thu_muc+'/muscles.png')
