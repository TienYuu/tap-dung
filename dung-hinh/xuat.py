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
    if not outfit: P,W,T,F=cat(P,W,T,[f for f in F if all(T[q[1]][1]<.565 for q in f)],.535*10+n.y0)
    P=no(P,F,.035 if outfit else .012)
    d1=an_da(n,P,F,d1 if outfit else [])
    jpg=lambda f,s:Image.open(TX+f).convert('RGB').resize((s,s),Image.LANCZOS)
    g.mesh('da',n.body(d1|set(d2)),g.mat('da',g.tex(jpg('skin_young_asian_male.jpg',1024)),rough=.58))
    g.mesh('quan_ao',n._mesh(P,W,T,F),g.mat('quan_ao',g.tex(cloth('#ece3cf','#3b4048')),g.tex(jpg('outfit_male_casualsuit06_normal.jpg',1024)),rough=.92,two=True))
    sh=np.asarray(jpg('outfit_shoes05.jpg',512),float); sh=sh*.25+sh.mean(2,keepdims=True)*.75; g.mesh('giay',n._mesh(P2,W2,T2,F2),g.mat('giay',g.tex(Image.fromarray(np.clip(sh*1.15+8,0,255).astype('u1'))),rough=.7))
    for nm,f,tx,sz in (('toc','hair_short04','hair_short04.png',1024),('long_may','eyebrows_eyebrow001','eyebrows_eyebrow001.png',512),('mi','eyelashes_eyelashes01','eyelashes_eyelashes01.png',256)):
        P,W,T,F,_=n.proxy(f'proxies/{f}.pack'); g.mesh(nm,n._mesh(P,W,T,F),g.mat(nm,g.tex(Image.open(TX+tx).convert('RGBA').resize((sz,sz),Image.LANCZOS),'PNG'),rough=.6,alpha='MASK' if nm=='toc' else 'BLEND',two=True))
    P,W,T,F,_=n.proxy('proxies/eyes_high-poly.pack'); F=[f for f in F if not all(T[q[1]][0]>.84 and T[q[1]][1]<.16 for q in f)]; g.mesh('mat',n._mesh(P,W,T,F),g.mat('mat',g.tex(jpg('eyes_blackbrown.png',256)),rough=.15))
