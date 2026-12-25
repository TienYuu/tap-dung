"""Dựng mô hình người từ dữ liệu MakeHuman (CC0): lưới, da, quần áo, xương, trọng số."""
import json, gzip, struct, numpy as np, os
MH=os.environ.get('MAKEHUMAN','/home/user/makehumancommunity/makehuman')+'/makehuman/data/'
AR=os.environ.get('ARA3D_DATA','/tmp/npm/x-ara3d-data-1.4.0/package')+'/assets/'
FACE=('orbicularis','oris','levator','temporalis','tongue','jaw','eye','special','risorius','oculi')
def target(name):
    d=np.zeros((19158,3))
    for l in open(MH+'targets/'+name+'.target'):
        p=l.split()
        if len(p)==4 and p[0][0]!='#': d[int(p[0])]=[float(x) for x in p[1:]]
    return d
def read_obj():
    V,T,F,g=[],[],[],None
    for l in open(MH+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': T.append([float(x) for x in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f' and g=='body': F.append([tuple(int(x)-1 for x in q.split('/')[:2]) for q in p[1:]])
    return np.array(V),np.array(T),F
def pack(f):
    b=gzip.open(AR+f).read(); n=struct.unpack('<I',b[4:8])[0]; h=json.loads(b[8:8+n]); o=8+n
    ty={'Uint32Array':'<u4','Float32Array':'<f4','Uint8Array':'u1'}; out={}
    for a in h['arrays']: out[a['name']]=np.frombuffer(b,ty[a['type']],a['length'],o+a['offset'])
    return h['meta'],out
class Nguoi:
    def __init__(s,muscle=.45):
        V,s.T,s.F=read_obj()
        V=V+target('macrodetails/asian-male-young')
        for m,w in (('averagemuscle',1-muscle),('maxmuscle',muscle)):
            V=V+w*(target(f'macrodetails/universal-male-young-{m}-averageweight')+.6*target(f'macrodetails/proportions/male-young-{m}-averageweight-idealproportions'))
        s.V=V
        sk=json.load(open(MH+'rigs/default.mhskel')); J={k:V[v].mean(0) for k,v in sk['joints'].items()}
        par={k:v['parent'] for k,v in sk['bones'].items()}
        def keep(b): return not(any(x in b for x in FACE) or 'toe' in b or 'breast' in b)
        def up(b):
            while not keep(b): b=par[b]
            return b
        s.bones=[]
        def add(b):
            s.bones.append(b)
            for c in par:
                if keep(c) and par[c] is not None and up(par[c])==b and c not in s.bones: add(c)
        add('root'); s.par={b:(up(par[b]) if par[b] else None) for b in s.bones}; s.ix={b:i for i,b in enumerate(s.bones)}
        W=np.zeros((len(V),len(s.bones)))
        for b,l in json.load(open(MH+'rigs/default_weights.mhw'))['weights'].items():
            i=s.ix[up(b)]
            for v,w in l: W[v,i]+=w
        t=W.sum(1); W[t==0,0]=1; s.W=W/W.sum(1,keepdims=True)
        y0=V[:13380,1].min(); s.y0=y0
        S=lambda p:(np.asarray(p)-[0,y0,0])*.1
        s.S=S; s.head={b:S(J[sk['bones'][b]['head']]) for b in s.bones}; s.tail={b:S(J[sk['bones'][b]['tail']]) for b in s.bones}
        s.height=(V[:13380,1].max()-y0)*.1
    def body(s,hide=()):
        hide=set(int(x) for x in hide); F=[f for f in s.F if not all(v in hide for v,_ in f)]
        return s._mesh(s.V,s.W,s.T,F)
    def proxy(s,f,grow=0):
        m,a=pack(f); r=a['refs'].reshape(-1,3); w=a['weights'].reshape(-1,3); o=a['offsets'].reshape(-1,3)
        sc=np.array([abs(s.V[i,k]-s.V[j,k])/d for k,(i,j,d) in enumerate(m['scale'])])
        P=(s.V[r]*w[...,None]).sum(1)+o*sc; W=(s.W[r]*w[...,None]).sum(1); W=np.clip(W,0,None); W/=W.sum(1,keepdims=True)
        F=[];k=0
        for n in a['faceSizes'].tolist(): F.append(list(zip(a['faceVerts'][k:k+n].tolist(),a['faceUVs'][k:k+n].tolist()))); k+=n
        if len(a['faceVerts'])!=k: raise ValueError(f)
        return P,W,a['uvs'].reshape(-1,2),F,a['deleteVerts'].tolist()
    def _mesh(s,V,W,T,F):
        """Tách đỉnh theo UV, tính pháp tuyến mượt, giữ 4 xương mạnh nhất."""
        N=np.zeros_like(V)
        tri=[]
        for f in F:
            f=[q for i,q in enumerate(f) if q[0]!=f[i-1][0]]
            for i in range(1,len(f)-1): tri.append((f[0],f[i],f[i+1]))
        vi=np.array([[q[0] for q in t] for t in tri]); a,b,c=V[vi[:,0]],V[vi[:,1]],V[vi[:,2]]; n=np.cross(b-a,c-a)
        for k in range(3): np.add.at(N,vi[:,k],n)
        N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
        key={};idx=[]
        for t in tri:
            for q in t: idx.append(key.setdefault(q,len(key)))
        ks=list(key); v=np.array([k[0] for k in ks]); t=np.array([k[1] for k in ks])
        j=np.argsort(-W[v],axis=1)[:,:4]; w=np.take_along_axis(W[v],j,1); w/=w.sum(1,keepdims=True)
        uv=T[t].copy(); uv[:,1]=1-uv[:,1]
        return dict(P=s.S(V[v]).astype('<f4'),N=N[v].astype('<f4'),UV=uv.astype('<f4'),J=j.astype('u1'),W=w.astype('<f4'),I=np.array(idx,'<u4'),src=v)
if __name__=='__main__':
    n=Nguoi(); print(n.height,len(n.bones)); print(n.bones)
    for f in ('outfit_male_casualsuit04','shoes_shoes04','hair_short04','eyes_high-poly','eyebrows_eyebrow001','eyelashes_eyelashes01'):
        P,W,T,F,d=n.proxy(f'proxies/{f}.pack'); print(f,P.shape,len(F),len(d),n.S(P.min(0)).round(2),n.S(P.max(0)).round(2))
