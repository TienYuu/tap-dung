"""Đưa cánh tay về trong tầm xoay của khớp vai (quy chuẩn ở kho nguoi-mau-3d): quay khuỷu quanh trục vai, cổ tay; tay gần thẳng mà vẫn quá tầm thì lật bớt bàn tay.
Cổ tay giữ nguyên chỗ. Chỉ đụng tới quãng có lỗi, hai đầu quãng chuyển dần về như cũ."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from tu_the import U,frame,minrot,rot,slerp,twist,TAM_CO_TAY
from can_bang import CHUAN
DUOI,TREN,TRUOC=np.array([0,-1.,0]),np.array([0,1.,0]),np.array([0,0,1.])
K_TRUOC,K_BUONG=[next(t for t in CHUAN['twoJoint'] if t['id']==i) for i in ('shoulder-in-front','shoulder-down')]
AN=8   # độ chừa lại trước khi chạm hết tầm
goc_dau=lambda a,b,truc:np.degrees(np.arctan2(np.cross(a,b)@truc,a@b)); quanh=lambda x:(x+180)%360-180
def bac(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def vai(rig,Gn,GU,u,sd):
    """Góc giơ, hướng giơ, xoay ngoài của cánh tay và tầm xoay cho phép ở hướng đó."""
    r=rig.R[sd]; sg=1 if sd=='L' else -1; m=[sg,1,1]; un=Gn.T@u*m; gio=np.degrees(np.arccos(np.clip(-un[1],-1,1))); mp=np.arctan2(un[2],un[0]); g=(Gn.T@GU@U(r['l']-r['u']*(r['l']@r['u'])))*m; thap=minrot(DUOI,un)@TRUOC; ngang=np.cross(un,TREN)
    lech=bac(20,60,gio)*quanh(-goc_dau(thap,U(ngang),un)) if np.linalg.norm(ngang)>1e-3 else 0
    x=quanh(-goc_dau(thap,g,un)-lech); return gio,np.degrees(mp),x,(K_TRUOC['base'][1]+K_TRUOC['per']['front']*max(0,np.sin(mp))*min(1,gio/60),min(K_BUONG['base'][1]+K_BUONG['per']['raise']*min(gio/90,1),125))
def dat(rig,G,P,sd,a,b):
    """Cánh tay khi khuỷu quay a độ, bàn tay lật b độ quanh cẳng tay. Trả về các hướng xương mới và số đo."""
    r=rig.R[sd]; sh,el,wr=P['upperarm01.'+sd],P['lowerarm01.'+sd],P['wrist.'+sd]; d=U(wr-sh); e=sh+rot(d,a)@(el-sh); pole=U(e-(sh+wr)/2); Gv=G['shoulder01.'+sd]; H=G['wrist.'+sd]; u,l,sw,GU,GL=rig.canh_tay(r,dict(wr=wr,pole=pole),Gv,sh,e,wr); H=rot(l,b)@H
    if np.linalg.norm(np.cross(u,l))<.3: Z=rot(d,a)@G['upperarm02.'+sd]; Z=minrot(Z@r['u'],u)@Z; GU=Z; Y=rot(d,a)@G['_gl.'+sd]; GL=minrot(Y@r['l'],l)@Y   # tay gần thẳng: giữ cách lăn đã có, mặt phẳng gập không rõ
    H=rig.ham_co_tay(r,l,H) if a or b else H; tw=quanh(twist(GL.T@H,r['l'])); return e,u,l,sw,GU,GL,H,tw
def gia(rig,G,P,sd,a,b):
    e,u,l,sw,GU,GL,H,tw=dat(rig,G,P,sd,a,b); gio,mp,x,(duoi,tren)=vai(rig,G['nguc'],GU,u,sd); mo=1 if 15<gio<155 else .15; qua=max(x-tren+AN,0)+max(duoi+AN-x,0); g=rig.goc_co_tay(rig.R[sd],l,H); du=lambda v,t:max(v-t[1],0)+max(t[0]-v,0)
    toi=50 if np.sin(np.radians(mp))<-.7 else 50+130*bac(-.8,0,np.sin(np.radians(mp)))
    sau=max(gio-toi,0); return (qua/8)**2*mo+(sau/8)**2+(rig.qua_sap(tw,sd)/7)**2+(du(g[0],TAM_CO_TAY[0])/10)**2+(du(g[1],TAM_CO_TAY[1])/7)**2+(a/60)**2+(b/40)**2
def lech_vai(rig,G,P,sd):
    gio,mp,x,(duoi,tren)=vai(rig,G['nguc'],G['upperarm02.'+sd],U(P['lowerarm01.'+sd]-P['upperarm01.'+sd]),sd); return max(x-tren,0,duoi-x) if 20<=gio<=150 and -45<=mp<=120 else 0
def sua(rig,Q,R,rong=10,bao='',neo=()):
    """Q, R của cả bài. Trả về Q mới."""
    n=len(Q); K=[rig.fk(q,r) for q,r in zip(Q,R)]; Q=Q.copy(); A=np.arange(-100,101,12.5); B=np.array([-90,-60,-30,0,30,60,90.]); S=[(a,b) for a in A for b in B]; i0=S.index((0.,0.)); tong=[]
    doi=np.array([[((a[0]-b[0])/22)**2+((a[1]-b[1])/28)**2 for b in S] for a in S])
    for sd in 'LR':
        xau=np.array([lech_vai(rig,G,P,sd)>0 for G,P in K]); 
        if not xau.any(): continue
        mo=np.convolve(xau,np.ones(2*rong+1),'same')>0; mo[list(neo)]=False; i=0
        while i<n:
            if not mo[i]: i+=1; continue
            j=i
            while j<n and mo[j]: j+=1
            for k in range(i,j):   # hướng cẳng tay trước khi sấp ngửa
                G,P=K[k]; r=rig.R[sd]; l=U(P['wrist.'+sd]-P['lowerarm01.'+sd]); GQ=G['lowerarm02.'+sd]; GT=G['lowerarm01.'+sd]; u=G['upperarm02.'+sd]@r['u']; G['_gl.'+sd]=minrot((minrot(r['u'],r['u'])@G['upperarm02.'+sd])@r['l'],l)@G['upperarm02.'+sd]
            C=np.array([[gia(rig,*K[k],sd,a,b) for a,b in S] for k in range(i,j)]); C[0]+=1e6; C[0,i0]=0; C[-1]+=1e6; C[-1,i0]=0; V=C[0]; vet=[]
            for c in C[1:]: M=V[:,None]+doi; vet.append(M.argmin(0)); V=M.min(0)+c
            d=[int(V.argmin())]
            for v in reversed(vet): d.append(int(v[d[-1]]))
            X=np.array([S[k] for k in d[::-1]]); X=gaussian_filter1d(X,1.6,axis=0,mode='nearest'); x=np.minimum(np.arange(len(X)),np.arange(len(X))[::-1])/3; X*=np.clip(x,0,1)[:,None]
            for k,(a,b) in zip(range(i,j),X):
                if abs(a)+abs(b)<.3: continue
                G,P=K[k]; r=rig.R[sd]; sh,wr=P['upperarm01.'+sd],P['wrist.'+sd]; H0=G['wrist.'+sd]; e,u,l,sw,GU,GL,H,tw=dat(rig,G,P,sd,a,b); G['upperarm02.'+sd]=GU; G['upperarm01.'+sd]=slerp(sw,GU,.5); quay=e+GL@(rig.h['lowerarm02.'+sd]-r['el']); GQ=rot(wr-quay,tw)@GL; tru=rig.n.tru[sd]; G['lowerarm01.'+sd]=minrot(GL@(tru-r['el']),wr+GQ@(tru-r['wr'])-e)@GL; G['lowerarm02.'+sd]=GQ; D=H@H0.T
                for t in rig.b:
                    if t.endswith('.'+sd) and (t.startswith(('wrist','metacarpal','finger'))): G[t]=D@G[t]
            tong.append(f'{sd} khung {i}-{j}: khuỷu {np.abs(X[:,0]).max():.0f}, bàn tay {np.abs(X[:,1]).max():.0f} độ'); 
            for k in range(i,j): Q[k]=rig.local(K[k][0])
            i=j
    if tong: print(f'   khớp vai {bao}:',*tong,sep='\n      ')
    return Q
