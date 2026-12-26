"""Dựng chuyển động từ dữ liệu khớp 3D của neodojo (16 khớp, 25 hình/giây). Bàn tay, ánh mắt, bàn chân đặt theo mốc."""
import json,os
import numpy as np
from so_do import nhac_got
from tu_the import *
from giuong_cung import gauss,ease,foot_lock
from chan_dung import ap,dua_vao_tam
NEO=os.environ.get('NEODOJO','/home/user/miaodx/neodojo')+'/samples/routines/'
def doc(bo,ten,soi=True):
    """Đọc quỹ đạo khớp, quay mặt về +z. soi=True: soi gương để bên trái làm trước, đúng bài chuẩn."""
    s=open(f'{NEO}{bo}/html/phases/{ten}/report/public-demo/index.html',encoding='utf8').read(); i=s.index('const SCENE = ')+14
    fr=json.JSONDecoder().raw_decode(s[i:])[0]['tracks']['smplx']['frames']; D={k:np.array([f[k] for f in fr]) for k in fr[0]}
    for a in D.values():
        a[:,2]*=-1
        if not soi: a[:,0]*=-1
    return {doi_ben(k):v for k,v in D.items()} if soi else D
doi_ben=lambda k:k.replace('left','X').replace('right','left').replace('X','right')
def soi_guong(D): return {doi_ben(k):v*[-1,1,1] for k,v in D.items()}
def san(D,s=10):
    """Trừ độ trôi của mặt sàn, để cổ chân thấp nhất luôn ở độ cao 0."""
    f=gauss(np.minimum(D['left_ankle'][:,1],D['right_ankle'][:,1])[:,None],s)
    return {k:v-np.c_[f*0,f,f*0] for k,v in D.items()}
def ve_dau(D,giay,fps=25):
    """Nối thêm đoạn trở về tư thế đầu, để bài lặp lại liền mạch."""
    n=int(giay*fps); x=ease(np.linspace(0,1,n+1)[1:])[:,None]; return {k:np.r_[v,v[-1]*(1-x)+v[0]*x] for k,v in D.items()}
def cat(D,a,b,fps=25): return {k:v[int(a*fps):int(b*fps)] for k,v in D.items()}
def ghep(D,E,giay=.8,fps=25):
    """Nối E sau D, dồn độ lệch chỗ nối vào `giay` đầu của E."""
    n=int(giay*fps); O={}
    for k in D: x=np.ones(len(E[k])); x[:n]=ease(np.linspace(0,1,n)); d=D[k][-1]-E[k][0]; O[k]=np.r_[D[k],E[k]+d*(1-x)[:,None]]
    return O
def tu_cuoi(D,giay,fps=25):
    """Thêm đoạn đi từ tư thế cuối vào tư thế đầu, để bài bắt đầu ở thế nghỉ."""
    n=int(giay*fps); x=ease(np.linspace(0,1,n+1)[:-1])[:,None]; return {k:np.r_[v[-1]*(1-x)+v[0]*x,v] for k,v in D.items()}
def buoc_ve(D,giay,truoc='right',fps=25):
    """Như ve_dau, nhưng hai chân lần lượt bước về để không trượt."""
    n=int(giay*fps); u=np.linspace(0,1,n+1)[1:]; O={}
    for k,v in D.items():
        x=ease(np.clip(u*2,0,1) if k.startswith(truoc) else np.clip(u*2-1,0,1)) if ('ankle' in k or 'foot' in k) else ease(u)
        O[k]=np.r_[v,v[-1]*(1-x[:,None])+v[0]*x[:,None]]
    return O
def bo_dau(k,d):
    """Dời dãy mốc sớm lên d giây, bỏ phần đã qua."""
    a=[q for q in k if q[0]<=d][-1]; return [(0,a[1])]+[(t-d,v) for t,v in k if t>d+1e-6]
class Moc:
    """Nội suy mượt theo mốc (PCHIP): [(t, số hoặc mảng)]."""
    def __init__(s,k):
        from scipy.interpolate import PchipInterpolator
        s.a,s.b=k[0][0],k[-1][0]; k=k if len(k)>1 else [k[0],(k[0][0]+1,k[0][1])]; s.f=PchipInterpolator([t for t,_ in k],np.array([np.atleast_1d(v) for _,v in k],float))
    def __call__(s,t): return s.f(np.clip(t,s.a,max(s.b,s.a)))
class Tay:
    """Mốc bàn tay: [(t,(hướng ngón, hướng lòng bàn tay, hình tay))]."""
    def __init__(s,k): s.t=[t for t,_ in k]; s.k=[v for _,v in k]; s.R=[frame(np.array(a,float),np.array(b,float)) for a,b,_ in s.k]
    def __call__(s,t):
        i=int(np.clip(np.searchsorted(s.t,t)-1,0,len(s.t)-2)); x=ease(np.clip((t-s.t[i])/(s.t[i+1]-s.t[i]),0,1)); M=slerp(s.R[i],s.R[i+1],x); return M[:,0],M[:,1],tron(s.k[i][2],s.k[i+1][2],x)
TAM=(-125,125)   # tầm xoay bàn tay (độ) so với cẳng tay, tính cả phần vai xoay giúp khi cẳng tay đã hết tầm sấp ngửa
def co_tay(rig,sd,GL,x):
    """Tách hướng bàn tay thành (gập cổ tay, sấp ngửa) so với cẳng tay, dừng ở hết tầm cổ tay."""
    r=rig.R[sd]; H=rig.ham_co_tay(r,r['l'],GL.T@frame(np.array(x[0],float),np.array(x[1],float))@frame(r['f'],r['p']).T); tw=twist(H,r['l']); tw=(tw+180)%360-180; return H@rot(r['l'],-tw),float(np.clip(tw,*TAM))
class CoTay:
    """Mốc bàn tay tính theo cẳng tay: [(t,(gập cổ tay, sấp ngửa),góc quay khuỷu)]."""
    def __init__(s,k): s.t=[q[0] for q in k]; s.k=[q[1] for q in k]; s.xk=Moc([(t,x) for t,_,x in k])
    def __call__(s,t):
        i=int(np.clip(np.searchsorted(s.t,t)-1,0,len(s.t)-2)); x=ease(np.clip((t-s.t[i])/(s.t[i+1]-s.t[i]),0,1)); a,b=s.k[i],s.k[i+1]; return slerp(a[0],b[0],x),a[1]*(1-x)+b[1]*x
def soi_tay(k): return [(t,([-a[0],*a[1:]],[-b[0],*b[1:]],c)) for t,(a,b,c) in k]
def noi(k,k2,H): return [q for q in k if q[0]<H-1e-6]+[(t+H,v) for t,v in k2]
def dung(rig,D,tay,dau,chan=None,dung_thang=(.35,.6),theo_than=.25,step=2,fps=25,nhac_that=False,nang=None,chap=None,goi=None,them=None,nhun=None,tay_nguc=0,tay_theo=0,rong=.15,duoi=None,can=None,cui=None,ban_chan=None,got=None,gu=None):
    """chap=Moc(mức, nửa khoảng cách hai cổ tay, tay trái cao hơn): đưa hai tay lại gần nhau; goi=Moc(mức, lệch x ra ngoài, y, z) đặt tay lên gối;
    them={'L':Moc(x,y,z)}: dời cổ tay theo trục ngực; nhun=Moc(độ): nhún vai; tay_nguc: bàn tay xoay theo ngực; tay_theo: ngón tay đi theo hướng cẳng tay;
    duoi=Moc(mức): duỗi thẳng gối; can=Moc(mức, z): đưa hông về trên bàn chân; cui=Moc(độ): cúi thêm; gu=Moc(độ): cuộn tròn lưng; ban_chan: như goi nhưng đặt tay lên bàn chân.
    tay={'L':Tay,'R':Tay}; dau=Moc(yaw,pitch); chan={'L':Moc(gập bàn chân, xoay),...}; dung_thang: mức kéo hông, ngực về thẳng đứng."""
    D={k:gauss(v,3) for k,v in D.items()}; n=len(D['head']); hip=(D['left_hip']+D['right_hip'])/2; an={'L':D['left_ankle'],'R':D['right_ankle']}
    dl=np.mean([np.linalg.norm(D[k+'_hip']-D[k+'_knee'],axis=1)+np.linalg.norm(D[k+'_knee']-D[k+'_ankle'],axis=1) for k in ('left','right')]); r=rig.leg/dl
    F={sd:foot_lock(an[sd].copy()) for sd in 'LR'}; gap=(F['L'][0][:,0]-F['R'][0][:,0])*r; need=np.maximum(0,rong-gap)/2/r; need=gauss(need[:,None],6)[:,0]; F['L'][0][:,0]+=need; F['R'][0][:,0]-=need
    h=rig.h; hip0=(h['upperleg01.L']+h['upperleg01.R'])/2; ank0=h['foot.L'][1]; Ts,Qs,Rs,Ps=[],[],[],[]; prev={'L':0,'R':0}; chinh=[]
    def khung(i,co=None,chi_chan=False):
        t=i/fps; g=lambda k:D[k][i]
        dt=dung_thang(t) if isinstance(dung_thang,Moc) else dung_thang; up=U(U(g('spine')-hip[i])+[0,dt[0],0]); x=U(g('left_hip')-g('right_hip')); f=U(np.cross(x,up)); Gp=np.stack([x,np.cross(f,x),f],1); Gp=slerp(np.eye(3),Gp,.9)
        up2=U(U(g('neck')-g('spine'))+[0,dt[1],0]); x=g('left_shoulder')-g('right_shoulder'); x=U(U(x)*[1,.5,1]); f=U(np.cross(x,up2)); Gc=np.stack([U(np.cross(up2,f)),up2,f],1); Gc[:,1]=np.cross(Gc[:,2],Gc[:,0]); Gc=slerp(np.eye(3),Gc,.95)
        if gu: a=float(gu(t)[0]); Gp=rot(Gp[:,0],-a*.35)@Gp; Gc=rot(Gc[:,0],a)@Gc
        if cui: a=float(cui(t)[0]); Gp=rot(Gp[:,0],a*.6)@Gp; Gc=rot(Gc[:,0],a)@Gc
        y,p=dau(t); c=dict(Gp=Gp,Gc=Gc,Gh=slerp(np.eye(3),Gc,theo_than)@euler(y=float(y),p=float(p)))
        hp=hip[i]*r; hp[1]+=ank0-.012+(float(nang(t)[0]) if nang else 0)
        if can: w,z=can(t); hp[2]=hp[2]*(1-w)+w*((F['L'][0][i][2]+F['R'][0][i][2])/2*r+z)
        c['pelvis']=hp-Gp@(hip0-h['root'])
        for sd,k,sg in (('L','left',1),('R','right',-1)):
            lift=F[sd][1][i]
            if nhac_that: lift=max(lift,(an[sd][i,1]-.05)*r)
            gap_,xoay=(chan[sd](t) if chan else (0,0)); a=F[sd][0][i]*r; a=np.array([a[0],ank0+lift+max(0,-np.sin(np.radians(gap_)))*.042,a[2]])
            mk=g(k+'_knee')-(g(k+'_hip')+g(k+'_ankle'))/2; mk[1]=0; m=np.linalg.norm(mk); w=np.clip((m-.05)/.12,0,1); pole=U(mk)*w*.6+np.array([sg*.25,0,1])*(1.2-.6*w)
            if got: a[1]+=float(got(t)[0])
            a[1]=max(a[1],ank0+nhac_got(rig,max(0,float(gap_)+min(F[sd][1][i]*220,20))))   # chúi mũi chân thì gót nhấc lên, mũi không chìm xuống sàn
            hd=list(tay[sd](t)); l=U(g(k+'_wrist')-g(k+'_elbow'))
            if tay_nguc: M=slerp(np.eye(3),Gc,tay_nguc); hd[0],hd[1]=M@hd[0],M@hd[1]
            if tay_theo: hd[0]=U(hd[0]*(1-tay_theo)+l*tay_theo)
            el=g(k+'_elbow')[1]-g(k+'_shoulder')[1]
            c[sd]=dict(**({'co':co[sd](t),'xk':float(co[sd].xk(t)[0])} if co else {'tim':1} if co is None else {'ham':1}),u=g(k+'_elbow')-g(k+'_shoulder'),l=g(k+'_wrist')-g(k+'_elbow'),f=hd[0],p=hd[1],tay=hd[2],vai=(np.clip(el*70+4,-2,20)+(float(nhun(t)[0]) if nhun else 0),0),an=a,chan=euler(y=sg*3+float(xoay),p=float(gap_)+min(F[sd][1][i]*220,20)),goi=pole,tw0=prev[sd])
        if duoi:   # nâng khớp gốc tới khi chân ngắn hơn vừa thẳng
            M=[]
            for sd in 'LR': q=rig.R[sd]; v=c['pelvis']+Gp@(h['upperleg01.'+sd]-h['root'])-c[sd]['an']; M.append(np.sqrt(max(((q['T1']+q['T2'])*.9965)**2-v[0]**2-v[2]**2,0))-v[1])
            w=float(duoi(t)[0]); c['pelvis'][1]+=min(M)*w if min(M)>0 else min(M)
        cham={sd:(c[sd]['an'],c[sd]['chan'],np.asarray(c[sd]['goi'],float),float(np.clip(1-(c[sd]['an'][1]-ank0)/.05,0,1))) for sd in 'LR'}
        if chi_chan: return c,cham
        if len(chinh): c['pelvis'],c['Gp']=ap(c['pelvis'],Gp,chinh[i])
        G,P=rig.solve(c)
        if chap or goi or them or ban_chan:   # lượt hai: dời cổ tay tới chỗ cần chạm, khuỷu giữ hướng cũ
            W={sd:P['wrist.'+sd].copy() for sd in 'LR'}; pole={sd:P['lowerarm01.'+sd]-(P['upperarm01.'+sd]+W[sd])/2 for sd in 'LR'}
            for sd,sg in (('L',1),('R',-1)):
                if them and sd in them: W[sd]=W[sd]+Gc@them[sd](t)
            if chap: w,hg,cao=chap(t); m=(W['L']+W['R'])/2; W={sd:W[sd]*(1-w)+w*(m+Gc@np.array([sg*hg,sg*cao,0])) for sd,sg in (('L',1),('R',-1))}
            for sd,sg in (('L',1),('R',-1)):
                if goi: w,*o=goi(t); W[sd]=W[sd]*(1-w)+w*(P['lowerleg01.'+sd]+np.array(o)*[sg,1,1])
                if ban_chan: w,*o=ban_chan(t); W[sd]=W[sd]*(1-w)+w*(P['foot.'+sd]+np.array(o)*[sg,1,1])
                c[sd].update(wr=W[sd],pole=U(pole[sd])+[0,-.02,0])
            G,P=rig.solve(c)
        return c,G,P
    I=np.unique(np.r_[np.arange(0,n,6),n-1]); X=[]; co={}
    for i in I: c,cham=khung(i,{},True); X.append(dua_vao_tam(rig,c['pelvis'],c['Gp'],cham,X[-1] if X and np.any(X[-1]) else None))
    chinh=gauss(np.stack([np.interp(np.arange(n),I,np.array(X)[:,j]) for j in range(5)],1),4)
    if not (tay_nguc or tay_theo):   # hai mốc tay cách nhau xa thì xoay theo cẳng tay, không vặn quá tầm khớp
        do_={}
        for sd in 'LR':
            m=[]
            for t,x in zip(tay[sd].t,tay[sd].k): c=khung(int(np.clip(round(t*fps),0,n-1)))[0]; m.append((t,co_tay(rig,sd,c[sd]['GL0'],x),c[sd]['xk']))
            do_[sd]=CoTay(m)
        co=do_
    for i in range(0,n,step):
        c,G,P=khung(i,co)
        for sd in 'LR': prev[sd]=c[sd].get('tw',0)
        Qs.append(rig.local(G)); Rs.append(P['root']); Ts.append(i/fps); Ps.append(P)
    return np.array(Ts),np.array(Qs),np.array(Rs),Ps
