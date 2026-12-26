"""Các thế mốc của bài calisthenics viết bằng số đo của người mẫu đời đầu. Tệp này đổi chúng sang người mẫu đang dùng:
giữ nguyên hướng thân, độ gập khuỷu, độ gập gối và chỗ tì, chỉ dời thân (hoặc dời chỗ đặt tay, chân) cho vừa chiều dài xương thật."""
import numpy as np
from scipy.optimize import least_squares
from tu_the import slerp,rot
H=lambda *v:np.array(v,float)
# khớp của người mẫu lúc viết: khớp gốc, các đoạn thân (mức góc từ chậu tới ngực), xương đòn, bả vai, vai, háng; dài cánh tay cộng cẳng tay, dài chân, cao cổ chân
GOC,DOAN,DON,BA,VAI,HANG=H(0,.8568,-.0605),((.18,H(0,.8658,-.0046)),(.38,H(0,.9489,-.0349)),(.6,H(0,1.0075,-.0273)),(.85,H(0,1.0616,-.0363)),(1,H(0,1.1881,-.0561))),H(.0212,1.3152,.0115),H(.1081,1.3276,.0122),H(.191,1.286,.0101),H(.1019,.8616,-.015)
TAY,CHAN,CO_CHAN,CO,NG=.4844,.8005,.066,.088,.022
DAI_THAN=dict(mui=1.225,goi=.826)   # khớp vai tới cổ chân, tới khớp gối khi người thẳng
def tru_cu(Gp,Gc,nhun):
    """Hai khớp vai và hai khớp háng của người mẫu cũ, khớp gốc ở 0."""
    p,q,G=np.zeros(3),GOC,Gp
    for t,j in DOAN: p=p+G@(j-q); q=j; G=slerp(Gp,Gc,t)
    vai={}
    for sd,sg in (('L',1),('R',-1)):
        m=np.array([sg,1,1]); B=Gc@rot([0,0,1],sg*nhun[0])@rot([0,1,0],-sg*nhun[1]); vai[sd]=p+Gc@(DON*m-q)+B@((VAI-DON)*m)
    return vai,{sd:Gp@(HANG*[sg,1,1]-GOC) for sd,sg in (('L',1),('R',-1))}
def co_tay_moi(rig,v):
    """Chỗ cổ tay trái so với khớp vai trái (x ra ngoài, y, z theo trục ngực): đổi từ vai và tay của người mẫu cũ. Tay ở gần giữa ngực giữ nguyên khoảng cách tới đường giữa, để hai tay vẫn chạm nhau."""
    ty=(rig.R['L']['L1']+rig.R['L']['L2'])/TAY; vai=rig.h['upperarm01.L'][0]; m=v[0]+VAI[0]; m=m if m<.1 else .1+(m-.1)*(vai-.1)/(VAI[0]-.1) if m<VAI[0] else vai+(m-VAI[0])*ty; return np.array([m-vai,v[1]*ty,v[2]*ty])
def nhac_got(rig,pt):
    """Cổ chân cao thêm bao nhiêu khi bàn chân nghiêng pt độ: dương là nhón gót (quay quanh khớp ngón chân), âm là nhấc mũi (quay quanh gót)."""
    a=np.radians(pt); d=rig.h['toes.L']-rig.h['foot.L']; return d[2]*np.sin(a)+d[1]*(1-np.cos(a)) if a>0 else -.042*np.sin(a)
class QuyDoi:
    """Đổi lần lượt từng thế mốc của một bài. Chỗ tay, chân dùng chung cho nhiều thế thì chỉ dời một lần, để không bị trượt."""
    def __init__(s,rig,tru,huong): s.rig,s.tru,s.huong=rig,tru,huong; s.ty=(rig.R['L']['L1']+rig.R['L']['L2'])/TAY; s.tc=rig.leg/CHAN; s.san=rig.h['foot.L'][1]-CO_CHAN; s.dai=dict(mui=rig.h['upperarm01.L'][1]-rig.h['upperleg01.L'][1]+rig.leg,goi=rig.h['upperarm01.L'][1]-rig.h['upperleg01.L'][1]+rig.R['L']['T1']); s.doi={}; s.bao=[]
    def the(s,q,ten=''):
        """q: thế đầy đủ, các kênh đã tách riêng từng bên. Trả về thế mới, thân đặt theo khớp gốc ('goc')."""
        q=dict(q)
        if q.pop('that',None): q.pop('tua',None); q.pop('tay_theo',None); return q
        G=lambda q:s.huong(q); Gp,Gc=G(q); nh=q['nhun']; V0,H0=tru_cu(Gp,Gc,nh); giua=lambda d:(d['L']+d['R'])/2
        r0=q['vai']-giua(V0) if 'vai' in q else q['hong']-giua(H0); vai={k:r0+v for k,v in V0.items()}; hang={k:r0+v for k,v in H0.items()}; tay,chan={},{}
        for sd,sg in (('L',1),('R',-1)):
            if 'nam'+sd in q and 'f'+sd in q: f,p=q['f'+sd],q['p'+sd]; f=f/np.linalg.norm(f); p=p-f*(p@f); p=p/np.linalg.norm(p); tay[sd]=q['nam'+sd]-f*CO-p*NG
            elif 'nam'+sd in q: tay[sd]=q['nam'+sd]
            elif 'co'+sd in q: tay[sd]=q['co'+sd]
            elif 'tv'+sd in q: q['tv'+sd]=co_tay_moi(s.rig,q['tv'+sd]*[sg,1,1])*[sg,1,1]
            if 'cd'+sd in q: chan[sd]=q['cd'+sd][:3]
        tyle={('t',sd):min(np.linalg.norm(tay[sd]-vai[sd])/TAY,.9995) for sd in tay}|{('c',sd):min(np.linalg.norm(chan[sd]-hang[sd])/CHAN,.9995) for sd in chan}
        tua=q.pop('tua',None); theo=q.pop('tay_theo',None) is not None; nam_ngua=tua is None and abs(Gc[1,1])<.3 and min(v[1] for v in hang.values())<.2
        moi=dict(tay={sd:s.doi.get(('t',sd,*np.round(w,4))) for sd,w in tay.items()},chan={sd:s.doi.get(('c',sd,*np.round(w,4))) for sd,w in chan.items()})
        def dat(x):
            """x: dời thân (x, y, z) hoặc chỉnh độ nghiêng thân khi người tì mũi chân, gối."""
            k=dict(q)
            if tua is not None:
                a,loai=tua; u=q['vai']-a; g0=np.arctan2(u[1],abs(u[2])); g=g0+x[0]; hs=np.sign(u[2]); k['vai']=a+np.array([u[0],np.sin(g)*s.dai[loai],hs*np.cos(g)*s.dai[loai]]); k['than']=q['than']+[0,-hs*np.degrees(g-g0),0]
            P2,C2=G(k); S,B=s.tru(P2,C2,nh); r=(k['vai']-giua(S)) if tua is not None else (r0+giua(H0)-giua(B)+x if 'hong' in q else r0+giua(V0)-giua(S)+x)
            S={i:r+v for i,v in S.items()}; B={i:r+v for i,v in B.items()}; dv,dh=giua(S)-giua(vai),giua(B)-giua(hang); T,C={},{}
            for sd in tay:
                d=moi['tay'][sd]
                if theo: T[sd]=S[sd]+(tay[sd]-vai[sd])*[1,s.ty,s.ty]+(vai[sd]-S[sd])*[1,0,0]
                else: T[sd]=tay[sd]+(d if d is not None else ([0,0,dv[2]] if tua is not None else np.zeros(3)))
            for sd in chan:
                d=moi['chan'][sd]; C[sd]=chan[sd]+(d if d is not None else np.array([0,s.san,0]))
                if d is None and nam_ngua: C[sd]=C[sd]+[0,0,(chan[sd]-hang[sd])[2]*(s.tc-1)+dh[2]]
            return k,r,S,B,T,C
        rong=1 if tua is not None else 3
        def sai(x):
            k,r,S,B,T,C=dat(x); e=[]
            if not theo: e+=[np.linalg.norm(T[sd]-S[sd])/TAY/s.ty-tyle['t',sd] for sd in T]
            if not (nam_ngua and not any(moi['chan'][sd] is not None for sd in C)): e+=[np.linalg.norm(C[sd]-B[sd])/CHAN/s.tc-tyle['c',sd] for sd in C]
            return np.array([*e,*(np.asarray(x)*(.02 if e else 1))])
        x=np.zeros(rong)
        if tay and not theo or chan: x=least_squares(sai,x,x_scale=.1).x
        k,r,S,B,T,C=dat(x)
        for sd in tay: s.doi.setdefault(('t',sd,*np.round(tay[sd],4)),T[sd]-tay[sd]); n='nam' if 'nam'+sd in k else 'co'; k[n+sd]=k[n+sd]+T[sd]-tay[sd]
        for sd in chan: s.doi.setdefault(('c',sd,*np.round(chan[sd],4)),C[sd]-chan[sd]); k['cd'+sd]=np.array([*C[sd],*k['cd'+sd][3:]])
        goc=lambda t,a,b: 180-np.degrees(np.arccos(np.clip((a*a+b*b-(t*(a+b))**2)/(2*a*b),-1,1)))
        for (l,sd),t in tyle.items():
            n=np.linalg.norm(T[sd]-S[sd])/TAY/s.ty if l=='t' else np.linalg.norm(C[sd]-B[sd])/CHAN/s.tc
            if l=='t' and theo: continue
            a,b=goc(t,.51,.49),goc(min(n,1),.51,.49)
            if abs(a-b)>4 or n>1.001: s.bao.append(f'{ten}: {"khuỷu" if l=="t" else "gối"} {sd} {a:.0f} -> {b:.0f} độ (với {n:.3f})')
        if 'hong' in k: k['hong']=(B['L']+B['R'])/2
        else: k['vai']=(S['L']+S['R'])/2
        return k
