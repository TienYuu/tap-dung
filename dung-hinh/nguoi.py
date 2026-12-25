"""Dựng mô hình người từ dữ liệu MakeHuman (CC0): lưới, xương, trọng số."""
import json, numpy as np, os
MH=os.environ.get('MAKEHUMAN','/home/user/makehumancommunity/makehuman')+'/makehuman/data/'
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
