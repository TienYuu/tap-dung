"""Dữ liệu để người mẫu giữ được khối khi cử động, tính sẵn một lần, app dùng ở src/stage/flesh.js:
- tâm xoay của từng đỉnh (Le và Hodgins 2016, "Real-time skeletal skinning with optimized centers of rotation"): khớp gập hay xoắn mà thịt không xẹp;
- đường giữa của từng cơ, để app đo cơ đang dài hay ngắn hơn lúc nghỉ;
- độ dày bụng cơ và độ dốc của nó tại từng đỉnh, để cơ co thì phồng, cơ giãn thì dẹt."""
import numpy as np
from scipy.spatial import cKDTree
DOT=9; DAY=.016   # số điểm trên đường giữa một cơ; độ dày lớn nhất ghi được (m)
SAU=('multifidus','spinalis','cervicis','capitis','minimus','brevis','profundus','coracobrachialis','calcaneal','thoracolumbar','anconeus','(2)','Ulnar head')   # cơ nhỏ hoặc nằm sâu, không cần tính riêng
def _tam(a):
    """Một phần việc của tam_xoay. wi: trọng số các đỉnh; w, ar, c: trọng số, diện tích, tâm các tam giác mẫu."""
    wi,w,ar,c,sg=a; s=np.zeros((len(wi),len(w)),'f4'); b=np.flatnonzero((wi>.02).any(0)); wi,w=wi[:,b],w[:,b]
    for j in range(len(b)):
        for k in range(j+1,len(b)):
            x=wi[:,j]*wi[:,k]; y=w[:,j]*w[:,k]; u,v=np.flatnonzero(x>1e-3),np.flatnonzero(y>1e-3)
            if len(u) and len(v): g=np.outer(wi[u,j],w[v,k])-np.outer(wi[u,k],w[v,j]); s[np.ix_(u,v)]+=np.outer(x[u],y[v])*np.exp(-(g/sg)**2)
    s*=ar; q=s.sum(1); return np.where(q[:,None]>1e-9,s@c/np.maximum(q,1e-9)[:,None],np.nan)
def tam_xoay(P,T,W,sg=.12,goi=300,mau=9000):
    """Tâm xoay của từng đỉnh: trung bình các tam giác có bộ trọng số xương giống nó."""
    from multiprocessing import Pool
    t=P[T]; ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1); c=t.mean(1); w=W[T].mean(1); C=P.copy(); mem=lambda w:w.max(1)<.995
    # tam giác mẫu: chọn theo diện tích, không tính ngón tay (đốt ngón nhỏ, tính riêng bằng tam giác của chính nó)
    r=np.random.default_rng(0); k=np.flatnonzero(mem(w)); k=r.choice(k,min(mau,len(k)),replace=False,p=np.sqrt(ar[k])/np.sqrt(ar[k]).sum()); w,ar,c=[x[k].astype('f4') for x in (w,np.sqrt(ar),c)]
    lam=np.flatnonzero(mem(W)); lam=lam[np.argsort(W[lam].argmax(1),kind='stable')]; nhom=[lam[a:a+goi] for a in range(0,len(lam),goi)]
    with Pool() as p: ra=p.map(_tam,[(W[i].astype('f4'),w,ar,c,sg) for i in nhom],chunksize=2)
    x=np.concatenate(ra); ok=~np.isnan(x[:,0]); C[np.concatenate(nhom)[ok]]=x[ok]; return C
def co_bap(G):
    """Đường giữa các cơ và độ dày bụng cơ ở từng đỉnh của lưới đã chia nhỏ (chưa thay đầu). Trả về danh sách cơ, số cơ và độ dày của từng đỉnh."""
    from giai_phau import NHOM,hop,sum_mo
    P,X,NX,Jv,vung,W,L,nhan=G.goc; ten=[d['name'] for d in G.D]; chon=[i for i,d in enumerate(G.D) if 'muscle' in d['layer'] and not any(q in d['name'] for q in SAU) and any(hop(d['name'],q) for _,_,ms in NHOM for q in ms)]
    tra=np.full(len(ten),-1); tra[chon]=np.arange(len(chon)); cay=cKDTree(X); co=[]; day=np.zeros(len(P)); so=np.full(len(P),255)
    # đỉnh thuộc cơ nào: cơ gần nhất trên bề mặt
    j=G.tim(X+NX*.006,vung); m=tra[G.i[j]]; ok=(m>=0)&(nhan<.5); xa=np.linalg.norm(G.p[j]-X,axis=1); 
    for a,i in enumerate(chon):
        k=np.flatnonzero(G.i==i); p,t=G.p[k],G.t[k]; o=np.clip((t*DOT).astype(int),0,DOT-1); D=[]
        for b in range(DOT):
            q=k[o==b]
            if len(q)<4: continue
            c=G.p[q].mean(0); _,v=cay.query(G.p[q][::max(1,len(q)//60)]); g=np.array([P[e]+np.linalg.solve(Jv[e]+np.eye(3)*1e-9,c-X[e]) for e in v]); D.append((np.median(g,0),W[v].mean(0)))
        # hai đầu cơ bám vào xương chứ không bám vào da: dồn trọng số về xương chính
        for b,mu in ((0,3),(-1,3),(1,1.6),(-2,1.6)): w=D[b][1]**mu; D[b]=(D[b][0],w/w.sum())
        co.append(gan_dai(G,ten[i],D)); v=np.flatnonzero(ok&(m==a))
        if len(v)==0: continue
        # bụng cơ: dày nhất ở giữa, hết dày ở hai đầu gân và hai mép
        s=np.sin(np.pi*np.clip(G.t[j[v]],0,1))**.8*np.sqrt(np.cos(np.clip(G.u[j[v]],-1.57,1.57))); r=float(np.median(G.w[k])); day[v]=np.minimum(r*.62,.026)*s*np.exp(-(xa[v]/.02)**2); so[v]=a
    day=sum_mo(L,day,7)
    # đỉnh ngoài cơ nhưng còn dính độ dày sau khi làm mượt: theo cơ của hàng xóm
    for _ in range(6):
        v=np.flatnonzero((so==255)&(day>1e-5))
        for i in v:
            h=so[L.indices[L.indptr[i]:L.indptr[i+1]]]; h=h[h<255]
            if len(h): so[i]=h[0]
    day[so==255]=0; return co,so,day,[ten[i] for i in chon]
# chỗ bám thật của các cơ bắc qua khớp: mẩu tên, đầu gần (1) hay đầu xa (0), xương giữ, khớp làm mốc, lệch so với mốc (m, bên trái, x ra ngoài)
BAM=[('biceps brachii',0,'lowerarm01','lowerarm01',(.02,-.038,.012)),('brachialis',0,'lowerarm01','lowerarm01',(.012,-.028,.010)),('triceps',0,'lowerarm01','lowerarm01',(-.002,-.002,-.028)),('biceps brachii',1,'shoulder01','upperarm01',(-.01,.03,.015)),('Long head of # triceps',1,'shoulder01','upperarm01',(-.02,-.025,-.01)),
 ('gastrocnemius',0,'foot','foot',(0,-.045,-.045)),('soleus',0,'foot','foot',(0,-.045,-.045)),('gastrocnemius',1,'upperleg02','lowerleg01',(0,.03,-.03)),
 ('vastus',0,'lowerleg01','lowerleg01',(0,-.05,.045)),('rectus femoris',0,'lowerleg01','lowerleg01',(0,-.05,.045)),('rectus femoris',1,'root','upperleg01',(0,.05,.045)),
 ('biceps femoris',0,'lowerleg01','lowerleg01',(.03,-.04,-.02)),('semi',0,'lowerleg01','lowerleg01',(-.02,-.05,-.02)),('Long head of # biceps femoris',1,'root','upperleg01',(-.03,-.05,-.05)),('semi',1,'root','upperleg01',(-.03,-.05,-.05))]
def gan_dai(G,ten,D):
    """Kéo đường giữa tới đúng chỗ bám trên xương, qua cả đoạn gân, để đo được độ dài khi khớp gập."""
    from giai_phau import hop
    n=G.n; sd,g=('.L',1) if 'left' in ten.lower() else ('.R',-1)
    if D[0][0][1]<D[-1][0][1]: D=D[::-1]
    for k,gan,b,moc,d in BAM:
        if hop(ten,k): w=np.zeros(len(n.bones)); w[n.ix[b if b=='root' else b+sd]]=1; moi=(n.head[moc+sd]+np.array(d)*[g,1,1],w); D=[moi]+D if gan else D+[moi]
    return D
def doc_dinh(P,T,d):
    """Độ dốc của d trên bề mặt tại từng đỉnh."""
    a,b,c=(P[T[:,k]] for k in range(3)); n=np.cross(b-a,c-a); A=(n**2).sum(1)[:,None]+1e-18; g=(np.cross(n,c-b)*d[T[:,0],None]+np.cross(n,a-c)*d[T[:,1],None]+np.cross(n,b-a)*d[T[:,2],None])/A
    S=np.sqrt(A); o=np.zeros_like(P); w=np.zeros((len(P),1))
    for k in range(3): np.add.at(o,T[:,k],g*S); np.add.at(w,T[:,k],S)
    return o/np.maximum(w,1e-12)
def nach(n,P):
    """0..1: da vùng nách. Khi giơ tay nó bị kéo thẳng từ sườn sang tay, nên lấy trung bình vị trí theo các xương chứ không xoay quanh khớp."""
    from giai_phau import buoc
    o=np.zeros(len(P))
    for sd in 'LR':
        h=n.head['upperarm01.'+sd]; u=n.head['lowerarm01.'+sd]-h; u/=np.linalg.norm(u); f=np.array([0,0,1.]); f-=u*(f@u); f/=np.linalg.norm(f); up=np.cross(f,u); up*=np.sign(up[1]); d=P-h; s=d@u; duoi=-(d@up)/np.hypot(d@f,d@up).clip(1e-4)
        o=np.maximum(o,buoc(-.1,.75,duoi)*buoc(-.12,-.04,s)*(1-buoc(.10,.17,s))*(np.linalg.norm(d,axis=1)<.25))
    return o
def tinh(G):
    """Thêm vào từng đỉnh cuối: tâm xoay, số cơ, độ dày, độ dốc. Trả về (tam, so, day, doc, danh sách cơ gọn cho app)."""
    P,F,W,*_=G.luoi; T=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); T=T[(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    C=tam_xoay(P,T,W); co,so,day,ten=co_bap(G); e,k=cKDTree(G.noi).query(P); lay=e<.004; so=np.where(lay,so[k],255); day=np.where(lay,day[k],0); g=doc_dinh(P,T,day); ds=[]
    for a,x in enumerate(ten):   # đầu dài cơ nhị đầu vòng qua chỏm xương nên đường giữa bị gấp khúc: đo theo đầu ngắn, hai đầu co như nhau
        if 'Long head' in x and 'biceps brachii' in x: co[a]=co[ten.index(x.replace('Long','Short'))]
    for t,D in zip(ten,co):
        q=[]
        for p,w in D:
            j=np.argsort(-w)[:4]; v=w[j]/w[j].sum(); q.append([*np.round(p,4).tolist(),*[z for a,b in zip(j,v) if b>.02 for z in (int(a),round(float(b),3))]])
        ds.append(dict(ten=t,diem=q))
    print(len(ds),'cơ, dày nhất',round(day.max()*1000,1),'mm, dốc nhất',round(np.linalg.norm(g,axis=1).max(),2)); return C,so,day,g,ds,nach(G.n,P)
