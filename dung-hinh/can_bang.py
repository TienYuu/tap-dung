"""Giữ thăng bằng cho bài đứng: trọng tâm phải dồn sang chân trụ trước khi nhấc chân kia, theo quy chuẩn chuyển động ở kho nguoi-mau-3d (chuan/chuan.json).
Chỉ dời cả thân theo phương ngang (và hạ hông khi chân với không tới); hai bàn chân, hướng gối, tay và lưng giữ nguyên như bài đã dựng."""
import json,os,numpy as np
from scipy.linalg import solveh_banded
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
from scipy.spatial import ConvexHull
import tu_the
from tu_the import U,rot
with open(os.path.join(os.path.dirname(os.path.abspath(tu_the.__file__)),'..','chuan','chuan.json'),encoding='utf8') as _f: CHUAN=json.load(_f)
CHAM=CHUAN['physics']['touch']
def phan_than(rig):
    """[(xương, trọng tâm so với khớp của xương đó, khối lượng)]"""
    h=rig.h; o=[(b,np.array(c)-h[b],m) for _,b,m,c in CHUAN['segments']['trunk']]
    for sd in 'LR':
        cho=lambda k:h['foot.'+sd]+[0,-.045,-.045] if k=='heel' else h['toes.'+sd]+[0,0,.07] if k=='toe' else h[f'{k}.{sd}']
        o+=[(f'{b}.{sd}',cho(tu)+(cho(den)-cho(tu))*x-h[f'{b}.{sd}'],m) for _,b,m,tu,den,x in CHUAN['segments']['limb']]
    return o
def trong_tam(phan,G,P): return sum(m*(P[b]+G[b]@c) for b,c,m in phan)
def diem_chan(rig,G,P):
    """Các điểm dưới bàn chân, theo bên."""
    return {sd:np.array([P[f'{b}.{sd}']+G[f'{b}.{sd}']@(np.array(v)*[sg,1,1]-rig.h[f'{b}.{sd}']) for _,b,v in CHUAN['contacts']]) for sd,sg in (('L',1),('R',-1))}
def vung_ti(diem,co=.72):
    """Đa giác tì (x, z), thu về giữa một chút để trọng tâm không nằm sát mép. None khi không chạm sàn."""
    d=np.concatenate(list(diem.values())); d=d[d[:,1]<CHAM][:,[0,2]]
    if len(d)<3: return None
    try: d=d[ConvexHull(d).vertices]
    except Exception: return None
    return d.mean(0)+(d-d.mean(0))*co
def gan_nhat(da,p):
    """Điểm thuộc đa giác gần p nhất."""
    a,b=da,np.roll(da,-1,0); e=b-a; w=p-a
    if (e[:,0]*w[:,1]-e[:,1]*w[:,0]>=0).all(): return p
    t=np.clip((w*e).sum(1)/np.maximum((e*e).sum(1),1e-12),0,1); q=a+e*t[:,None]; return q[np.argmin(((q-p)**2).sum(1))]
def don(C,V,W,fps,em=8e-4,nho=.02,neo=(),tam=None,truoc=None):
    """Độ dời (n, 2) nhỏ và êm nhất đưa các điểm C vào vùng V. W: mức bắt buộc từng khung. neo: khung không được dời. tam: [(tâm, bán kính)] độ dời còn với tới từng bàn chân. truoc: [(hướng, mức)] độ dời xa nhất về phía trước."""
    n=len(C); D=np.zeros((n,2)); k=em*fps**4; B=np.zeros((3,n)); 
    for i in range(1,n-1):   # cộng bình phương gia tốc vào ma trận ba dải trên
        for a,x in ((-1,1),(0,-2),(1,1)):
            for b,y in ((-1,1),(0,-2),(1,1)):
                if b>=a: B[2-(b-a),i+b]+=k*x*y
    chac=np.zeros(n); chac[list(neo)]=1e3
    for _ in range(150):
        dich=np.array([D[i] if V[i] is None else gan_nhat(V[i],C[i]+D[i])-C[i] for i in range(n)]); w=np.where(np.abs(dich-D).max(1)>1e-5,W,W*(np.abs(D).max(1)>1e-4)); A=B.copy(); A[2]+=nho+w+chac; b=dich*w[:,None]
        for c,r in tam or ():   # chân với tới đâu thì thân chỉ dời tới đó
            e=D-c; l=np.linalg.norm(e,axis=1); x=np.where(l>r,60.,0); A[2]+=x; b=b+(c+e*np.minimum(r/np.maximum(l,1e-9),1)[:,None])*x[:,None]
        for f,m in truoc or (): e=(D*f).sum(1)-m; x=np.where(e>0,4.,0); A[2]+=x; b=b+(D-f*np.maximum(e,0)[:,None])*x[:,None]
        moi=solveh_banded(A,b)
        if np.abs(moi-D).max()<2e-4: return moi
        D=moi
    return D
CHUA=.982   # phần chiều dài chân được dùng, gối còn gập khoảng 22 độ
DUOI_HANG,CO_GOT,NHON=26,38,58   # độ: chân sau duỗi tối đa; cổ chân gập quá mức này thì gót nhấc; gót nhấc tối đa
def gap_co_chan(rig,G,P,sd):
    """Cổ chân gập lên bao nhiêu độ (0 là vuông góc), đo như `ankle.flex` của quy chuẩn."""
    r=rig.R[sd]; mui=U((rig.h['toes.'+sd]-rig.h['foot.'+sd])*[1,0,1]); g=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1))); return g(-r['tl'],mui)-g(-U(P['foot.'+sd]-P['lowerleg01.'+sd]),G['foot.'+sd]@mui)
def nhac_got(rig,sd,an,F,goc,bay=False):
    """Bàn chân nghiêng thêm goc độ. Đang tì gót, mũi còn vểnh thì hạ mũi quanh gót trước; phần còn lại nhấc gót quanh khớp ngón chân. bay: chân ở trên không, chỉ quay ở cổ chân."""
    if bay: return an,F@rot([1,0,0],goc)
    h=rig.h; f0=h['foot.'+sd]; venh=np.degrees(np.arcsin(np.clip((F@U((rig.n.mui_nghi[sd]-h['toes.'+sd])*[1,0,1]))[1],-1,1)))
    for g,m in ((min(goc,max(venh,0)),np.array([0,-f0[1]+.011,-.04])),(goc-min(goc,max(venh,0)),h['toes.'+sd]-f0)): F2=F@rot([1,0,0],g); an=an+F@m-F2@m; F=F2
    return an,F
def mep(n,k=6):
    """Hệ số 0 đến 1 trong một quãng bay n khung: gần 0 lúc rời sàn và chạm sàn, 1 ở giữa; quãng ngắn thì thấp hơn."""
    i=np.arange(n); x=np.clip(np.minimum(i+.5,n-i-.5)/min(k,n/2),0,1); return x*x*(3-2*x)*min(1,n/8)
def sat_san(rig,goc,fps):
    """Bàn chân gần như đứng yên mà lơ lửng dưới 3 cm thì hạ xuống sát sàn. Không hạ thì nó lúc tính là chạm, lúc tính là bay, thân sẽ lắc. Trả về goc mới và mức hạ (n, 2)."""
    cao=np.array([[d[:,1].min() for d in diem_chan(rig,G,P).values()] for G,P in goc]); di=np.array([[P['foot.'+sd][[0,2]] for sd in 'LR'] for _,P in goc])
    v=np.linalg.norm(np.gradient(di,axis=0),axis=-1)*fps; cham=np.clip((.4-gaussian_filter1d(v,1,axis=0))/.2,0,1)
    ha=gaussian_filter1d((cao-np.interp(cao,[0,.008,.024,.045,9],[0,.008,.011,.045,9]))*cham,1,axis=0); ha[np.abs(ha)<2e-4]=0; ra=[]
    for (G,P),x in zip(goc,ha):
        P=dict(P)
        for j,sd in enumerate('LR'):
            for b in ('foot.','toes.'): P[b+sd]=P[b+sd]-[0,x[j],0]
        ra.append((G,P))
    return ra,ha
def giu(rig,Q,R,fps,neo=(),lan=5,ha_toi=.08,bao=''):
    """Q, R: góc xoay và vị trí khớp gốc cả bài (các thức đã nối liền). Trả về Q, R mới và độ dời ngang."""
    n=len(Q); phan=phan_than(rig); goc,sat=sat_san(rig,[rig.fk(q,r) for q,r in zip(Q,R)],fps); diem=[diem_chan(rig,G,P) for G,P in goc]
    dai={sd:(rig.R[sd]['T1']+rig.R[sd]['T2'])*np.clip([np.linalg.norm(P['foot.'+sd]-P['upperleg01.'+sd])/(rig.R[sd]['T1']+rig.R[sd]['T2']) for _,P in goc],CHUA,.9985) for sd in 'LR'}   # chân dài nhất mỗi khung: chỉ duỗi hết khi bài gốc duỗi hết, nếu không gối sẽ bật ra rồi gập lại
    chan={sd:[(P['foot.'+sd],G['foot.'+sd]) for G,P in goc] for sd in 'LR'}; got={sd:np.zeros(n) for sd in 'LR'}; bay={sd:np.array([d[sd][:,1].min()>CHAM for d in diem]) for sd in 'LR'}; theo={sd:np.zeros((n,2)) for sd in 'LR'}
    goc_cc={sd:np.array([gap_co_chan(rig,G,P,sd) for G,P in goc]) for sd in 'LR'}; tong=np.zeros((n,2)); K=list(goc); ha=np.zeros(n)
    dot={sd:[] for sd in 'LR'}   # các quãng bàn chân ở trên không
    for sd in 'LR':
        a=None
        for i,b in enumerate([*bay[sd],False]):
            if b and a is None: a=i
            if not b and a is not None: dot[sd].append((a,i)); a=None
    sau={sd:np.array([d[sd][:,1].min()>.09 for d in diem]) for sd in 'LR'}   # nhấc cao hẳn khỏi sàn
    tran={sd:np.where(sau[sd],24,np.where(bay[sd],27,np.clip(goc_cc[sd],CO_GOT,45))) for sd in 'LR'}   # mức gập cổ chân cho phép
    for l in range(lan):
        vong=5 if l==lan-1 else 3
        V=[vung_ti(diem_chan(rig,G,P)) for G,P in K]; C=np.array([trong_tam(phan,G,P) for G,P in K])[:,[0,2]]; v=np.linalg.norm(np.gradient(gaussian_filter1d(C,1,axis=0),axis=0),axis=1)*fps; W=np.clip(1-(v-.2)/.5,.12,1); tam=[]; truoc=[]
        for sd in 'LR':
            w=np.array([an-P['upperleg01.'+sd] for (an,_),(G,P) in zip(chan[sd],goc)]); r=np.sqrt(np.maximum(dai[sd]**2-(w[:,1]+ha_toi*.8)**2,1e-4)); r0=np.linalg.norm(w[:,[0,2]],axis=1); r=np.maximum(r,r0)
            for a,b in dot[sd]: r[a:b]+=.22*mep(b-a)   # chân đang trên không thì được mang theo người
            tam.append((w[:,[0,2]]-tong,r)); f=np.array([U(G['root'][:,2]*[1,0,1])[[0,2]] for G,_ in goc]); nga=np.radians([DUOI_HANG+np.degrees(np.arcsin(np.clip(-G['root'][1,2],-1,1))) for G,_ in goc]); m=-w[:,1]*np.tan(np.clip(nga,.2,1.2))
            for a,b in dot[sd]: m[a:b]+=.22*mep(b-a)
            truoc.append((f,np.maximum(m,-(w[:,[0,2]]*f).sum(1))+(w[:,[0,2]]*f).sum(1)-(tong*f).sum(1)))
        tong=tong+don(C,V,W,fps,neo=neo,tam=tam,truoc=truoc); thieu=np.zeros(n)
        for sd in 'LR':   # phần bàn chân đang bay phải đi theo
            w=np.array([an-P['upperleg01.'+sd] for (an,_),(G,P) in zip(chan[sd],goc)]); r=np.sqrt(np.maximum(dai[sd]**2-(w[:,1]+ha_toi*.8)**2,1e-4)); e=tong-w[:,[0,2]]; L=np.linalg.norm(e,axis=1); du=e*np.maximum(1-r/np.maximum(L,1e-9),0)[:,None]*(L>np.linalg.norm(w[:,[0,2]],axis=1)+1e-4)[:,None]; theo[sd][:]=0
            for a,b in dot[sd]:
                can=np.linalg.norm(du[a:b],axis=1); k=np.maximum(can,np.minimum(gaussian_filter1d(maximum_filter1d(can,5),1.5),.22*mep(b-a))); huong=gaussian_filter1d(du[a:b],3,axis=0)   # rời sàn và chạm sàn thì về đúng chỗ cũ
                theo[sd][a:b]=huong/np.maximum(np.linalg.norm(huong,axis=1),1e-9)[:,None]*k[:,None]
        moi={sd:[(an+[t[0],0,t[1]],F) for (an,F),t in zip(chan[sd],theo[sd])] for sd in 'LR'}
        for lap in range(vong):
            thieu[:]=0; A={sd:[nhac_got(rig,sd,an,F,g,b) for (an,F),g,b in zip(moi[sd],got[sd],sau[sd])] for sd in 'LR'}
            for i,(G,P) in enumerate(goc):
                for sd in 'LR': w=A[sd][i][0]-P['upperleg01.'+sd]-[tong[i,0],0,tong[i,1]]; thieu[i]=max(thieu[i],-w[1]-np.sqrt(max(dai[sd][i]**2-w[0]**2-w[2]**2,.01)))
            ha=np.minimum(gaussian_filter1d(maximum_filter1d(thieu,7),2),ha_toi); K=[]
            for i,(G,P) in enumerate(goc):
                G2=dict(G); d=np.array([tong[i,0],-ha[i],tong[i,1]]); P2={b:p+d for b,p in P.items()}
                for sd in 'LR':
                    an,F=A[sd][i]; rig.chan(G2,P2,sd,an,F,U(P['lowerleg01.'+sd]-(P['upperleg01.'+sd]+P['foot.'+sd])/2+np.array([0,0,.02])@G['root'].T))
                    if got[sd][i]<.5: G2['toes.'+sd]=G['toes.'+sd]
                K.append((G2,P2))
            if lap<vong-1:
                for sd in 'LR': cc=np.array([gap_co_chan(rig,G,P,sd) for G,P in K]); them=np.maximum(cc-tran[sd],0) if lap else np.maximum(cc+got[sd]-tran[sd],0); got[sd]=np.clip(gaussian_filter1d(maximum_filter1d(got[sd]*(lap>0)+them,3),1.2),0,NHON)*(np.arange(n)>0)
    hut=max(np.linalg.norm(K[i][1]['foot.'+sd]-A[sd][i][0]) for i in range(n) for sd in 'LR'); print(f'   giữ thăng bằng {bao}: dời nhiều nhất {np.linalg.norm(tong,axis=1).max()*100:.0f} cm, hạ hông {ha.max()*100:.0f} cm, nhấc gót {max(got["L"].max(),got["R"].max()):.0f} độ, mang chân theo {max(np.linalg.norm(theo[sd],axis=1).max() for sd in "LR")*100:.0f} cm, chân hụt {hut*1000:.0f} mm')
    dong=lambda i:np.abs(tong[i]).max()+ha[i]+sat[i].max()>1e-4 or max(got['L'][i],got['R'][i])>.01 or max(np.abs(theo[sd][i]).max() for sd in 'LR')>1e-4
    return np.array([rig.local(G) if dong(i) else Q[i] for i,(G,P) in enumerate(K)]),np.array([P['root'] for _,P in K]),tong
