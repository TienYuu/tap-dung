"""Mặc đồ, giày, tóc cho người mẫu và ghi vào GLB."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np
from PIL import Image
from nguoi import Nguoi,AR
from tu_the import Rig
from glb import Glb
from scipy.spatial import cKDTree
TX=AR+'textures/'
def hexv(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
def cloth(shirt,pants,n=1024):
    im=np.asarray(Image.open(TX+'outfit_male_casualsuit06_solid.jpg').convert('L').resize((n,n)),float); m=im/np.median(im); m=np.clip(m,.8,1.1)[...,None]
    c=np.where((np.arange(n)<.435*n)[:,None,None],hexv(shirt),hexv(pants)); 
    m[:int(.435*n)]=1
    return Image.fromarray(np.clip(m*c,0,255).astype('u1'))
def an_da(n,P,F,d,near=.28):
    """Đỉnh da nằm dưới lớp vải (đơn vị gốc: 1 = 10 cm), tránh mép áo quần."""
    e={}
    for f in F:
        v=[q[0] for q in f]
        for i in range(len(v)):
            k=tuple(sorted((v[i-1],v[i]))); e[k]=e.get(k,0)+1
    rim=np.array(sorted({x for k,c in e.items() if c==1 for x in k})); used=np.array(sorted({q[0] for f in F for q in f}))
    V=n.V[:13380]; a,_=cKDTree(P[used]).query(V); b,_=cKDTree(P[rim]).query(V); return set(d)|set(np.nonzero((a<near)&(b>.34))[0].tolist())
def an_da_quan(n,P,F):
    """Quần đùi: ẩn hết da hông và đùi nằm trong quần, chừa một dải sát cạp và gấu, để gập hông sâu da không lộ qua vải."""
    e={}
    for f in F:
        v=[q[0] for q in f]
        for i in range(len(v)): k=tuple(sorted((v[i-1],v[i]))); e[k]=e.get(k,0)+1
    rim=np.array(sorted({x for k,c in e.items() if c==1 for x in k})); y=P[rim][:,1]; giua=(y.max()+y.min())/2; cap,gau=rim[y>giua],rim[y<=giua]; V=n.V[:13380]
    than=[i for i,b in enumerate(n.bones) if b.startswith(('root','pelvis','upperleg','spine05','spine04'))]; duoi=n.W[:13380][:,than].sum(1)>.5
    a,_=cKDTree(P[cap]).query(V); b,_=cKDTree(P[gau]).query(V); return set(np.nonzero(duoi&(V[:,1]<P[cap][:,1].max())&(V[:,1]>P[gau][:,1].min())&(a>.16)&(b>.55))[0].tolist())
def muot(P,W,F,k):
    """Làm mượt trọng số xương ở đũng quần để vải không nhọn khi gập hông. Gần cạp giữ nguyên cho vải đi theo da bụng."""
    y=P[:,1]; dung=np.array(sorted({q[0] for f in F for q in f})); m=np.clip((y[dung].max()-y-.7)/.6,0,1)[:,None]*.5
    a,b=[],[]
    for f in F:
        for i in range(len(f)): u,v=f[i-1][0],f[i][0]; a+=[u,v]; b+=[v,u]
    a,b=np.array(a),np.array(b); c=np.bincount(a,minlength=len(W))[:,None]; W=np.array(W,float)
    for _ in range(k): S=np.zeros_like(W); np.add.at(S,a,W[b]); W=np.where(c>0,(1-m)*W+m*S/np.maximum(c,1),W)
    return W/W.sum(1,keepdims=True)
def cap_quan(n,P,W,T,F,cao=.42,tang=3,ho=.09):
    """Nối thêm cạp quần ôm sát eo, để khi ngồi sâu bụng không trùm qua mép quần. Bán kính eo và trọng số lấy từ da gần đó."""
    e={}; tu={}
    for f in F:
        for i in range(len(f)): u,v=f[i-1],f[i]; k=(min(u[0],v[0]),max(u[0],v[0])); e.setdefault(k,[]).append((u,v)); tu[v[0]]=v[1]
    mep=[c[0] for c in e.values() if len(c)==1]; g=np.array([[P[u[0]][1],P[v[0]][1]] for u,v in mep]).mean(1); mep=[m for m,y in zip(mep,g) if y>(g.max()+g.min())/2]
    ds=sorted({q[0] for m in mep for q in m}); V=n.V[:13380]; than=[i for i,b in enumerate(n.bones) if b.startswith(('root','pelvis','spine','upperleg'))]; ok=n.W[:13380][:,than].sum(1)>.9
    dinh=max(P[i][1] for i in ds)+cao; ok&=(V[:,1]>dinh-1.6)&(V[:,1]<dinh+.8); V=V[ok]; WV=n.W[:13380][ok]; tam=V[np.abs(V[:,1]-dinh)<.4].mean(0); goc=np.arctan2(V[:,0]-tam[0],V[:,2]-tam[2]); bk=np.hypot(V[:,0]-tam[0],V[:,2]-tam[2])
    P,W=list(P),list(W); truoc={i:i for i in ds}; F=list(F); y0={i:P[i][1] for i in ds}
    for k in range(1,tang+1):
        moi={}
        for i in ds:
            y=y0[i]+(dinh-y0[i])*k/tang; a=np.arctan2(P[i][0]-tam[0],P[i][2]-tam[2]); d=(goc-a+np.pi)%(2*np.pi)-np.pi; w=np.exp(-(d/.1)**2-((V[:,1]-y)/.14)**2)+1e-12; w/=w.sum(); b=(w*bk).sum()+ho
            P.append(np.array([tam[0]+b*np.sin(a),y,tam[2]+b*np.cos(a)])); W.append((WV*w[:,None]).sum(0)); moi[i]=len(P)-1
        for u,v in mep: F.append([(truoc[v[0]],tu[v[0]]),(truoc[u[0]],tu[u[0]]),(moi[u[0]],tu[u[0]]),(moi[v[0]],tu[v[0]])])
        truoc=moi
    W=np.array(W); return np.array(P),W/W.sum(1,keepdims=True),T,F
def cat(P,W,T,F,y):
    """Cắt ống quần theo mặt phẳng ngang (thành quần đùi)."""
    P,W,T=list(P),list(W),list(T); mem={}; out=[]
    def mid(a,b):
        k=tuple(sorted((a,b)))
        if k not in mem:
            (v0,t0),(v1,t1)=a,b; x=(y-P[v0][1])/(P[v1][1]-P[v0][1]); e=('e',)+tuple(sorted((v0,v1)))
            if e not in mem: P.append(P[v0]*(1-x)+P[v1]*x); W.append(W[v0]*(1-x)+W[v1]*x); mem[e]=len(P)-1
            T.append(T[t0]*(1-x)+T[t1]*x); mem[k]=(mem[e],len(T)-1)
        return mem[k]
    for f in F:
        r=[]
        for i,q in enumerate(f):
            p=f[i-1]; a,b=P[p[0]][1]>=y,P[q[0]][1]>=y
            if a!=b: r.append(mid(tuple(p),tuple(q)))
            if b: r.append(tuple(q))
        if len(r)>2: out.append(r)
    return np.array(P),np.array(W),np.array(T),out
def no(P,F,d):
    """Nới vải ra ngoài d (đơn vị gốc) theo pháp tuyến để da không lộ qua."""
    P=np.array(P,float); N=np.zeros_like(P)
    for f in F:
        v=[q[0] for q in f]; m=np.cross(P[v[1]]-P[v[0]],P[v[-1]]-P[v[0]]); N[v]+=m
    return P+N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)*d
def nguoi(g,n,outfit=True):
    g.skeleton(n); P,W,T,F,d1=n.proxy('proxies/outfit_male_casualsuit06.pack'); P2,W2,T2,F2,d2=n.proxy('proxies/shoes_shoes05.pack')
    if not outfit: P,W,T,F=cat(P,W,T,[f for f in F if all(T[q[1]][1]<.565 for q in f)],.535*10+n.y0); W=muot(P,W,F,12)
    P=no(P,F,.035 if outfit else .012)
    if not outfit: P,W,T,F=cap_quan(n,P,W,T,F)
    d1=an_da(n,P,F,d1) if outfit else an_da(n,P,F,[])|an_da_quan(n,P,F)
    jpg=lambda f,s:Image.open(TX+f).convert('RGB').resize((s,s),Image.LANCZOS)
    g.mesh('da',n.body(d1|set(d2)),g.mat('da',g.tex(jpg('skin_young_asian_male.jpg',1024)),rough=.58))
    g.mesh('quan_ao',n._mesh(P,W,T,F),g.mat('quan_ao',g.tex(cloth('#ece3cf','#3b4048')),g.tex(jpg('outfit_male_casualsuit06_normal.jpg',1024)),rough=.92,two=True))
    sh=np.asarray(jpg('outfit_shoes05.jpg',512),float); sh=sh*.25+sh.mean(2,keepdims=True)*.75; g.mesh('giay',n._mesh(P2,W2,T2,F2),g.mat('giay',g.tex(Image.fromarray(np.clip(sh*1.15+8,0,255).astype('u1'))),rough=.7))
    for nm,f,tx,sz in (('toc','hair_short04','hair_short04.png',1024),('long_may','eyebrows_eyebrow001','eyebrows_eyebrow001.png',512),('mi','eyelashes_eyelashes01','eyelashes_eyelashes01.png',256)):
        P,W,T,F,_=n.proxy(f'proxies/{f}.pack'); g.mesh(nm,n._mesh(P,W,T,F),g.mat(nm,g.tex(Image.open(TX+tx).convert('RGBA').resize((sz,sz),Image.LANCZOS),'PNG'),rough=.6,alpha='MASK' if nm=='toc' else 'BLEND',two=True))
    P,W,T,F,_=n.proxy('proxies/eyes_high-poly.pack'); F=[f for f in F if not all(T[q[1]][0]>.84 and T[q[1]][1]<.16 for q in f)]; g.mesh('mat',n._mesh(P,W,T,F),g.mat('mat',g.tex(jpg('eyes_blackbrown.png',256)),rough=.15))
