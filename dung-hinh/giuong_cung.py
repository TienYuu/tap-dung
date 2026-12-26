"""Chuyển động 'Giương cung bắn điêu' từ dữ liệu khớp 3D, thêm bàn tay, ánh mắt và bàn chân."""
import json,os,numpy as np
from tu_the import *
from so_do import co_tay_moi
def data():
    s=open(os.environ.get('NEODOJO','/home/user/miaodx/neodojo')+'/samples/routines/baduanjin/html/phases/drawing_bow/report/public-demo/index.html',encoding='utf8').read(); i=s.index('const SCENE = ')+14
    fr=json.JSONDecoder().raw_decode(s[i:])[0]['tracks']['smplx']['frames']; D={}
    for k in fr[0]:
        a=np.array([f[k] for f in fr]); a[:,2]*=-1   # quay mặt về +z rồi soi gương: trái trước, đúng bài chuẩn
        D[k.replace('left','X').replace('right','left').replace('X','right')]=a
    return D
def gauss(a,s):
    r=int(3*s); k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); k/=k.sum(); p=np.pad(a,((r,r),(0,0)),'edge'); return np.stack([np.convolve(p[:,i],k,'valid') for i in range(a.shape[1])],1)
def ease(x): return x*x*(3-2*x)
class Khoa:
    """Nội suy khoá: [(t, giá trị)], có làm mềm."""
    def __init__(s,k): s.t=[a for a,_ in k]; s.v=[b for _,b in k]
    def __call__(s,t,f=lambda a,b,x:(1-x)*np.asarray(a,float)+x*np.asarray(b,float)):
        if t<=s.t[0]: return f(s.v[0],s.v[0],0)
        for i in range(1,len(s.t)):
            if t<=s.t[i]: return f(s.v[i-1],s.v[i],ease((t-s.t[i-1])/(s.t[i]-s.t[i-1])))
        return f(s.v[-1],s.v[-1],0)
def foot_lock(a,fps=25):
    """Chân đứng yên thì khoá lại, chân bước thì nhấc cung nhỏ."""
    v=np.r_[0,np.linalg.norm(np.diff(a[:,[0,2]],axis=0),axis=1)*fps]; v=gauss(v[:,None],4)[:,0]; g=v<.13; n=len(a); out=a.copy(); lift=np.zeros(n)
    seg=[];i=0
    while i<n:
        j=i
        while j<n and g[j]==g[i]: j+=1
        seg.append([g[i],i,j]); i=j
    for q in seg:
        if q[0] and q[2]-q[1]>8: out[q[1]:q[2]]=np.median(a[q[1]:q[2]],0)
        else: q[0]=False
    for k,q in enumerate(seg):
        if not q[0]:
            A=out[max(q[1]-1,0)]; B=out[min(q[2],n-1)]
            for i in range(q[1],q[2]): x=ease((i-q[1]+1)/(q[2]-q[1]+1)); out[i]=A*(1-x)+B*x; lift[i]=np.sin(np.pi*x)*min(.045,.3*np.linalg.norm(B-A))
    return out,lift
# Bàn tay theo mốc thời gian (giây): hướng ngón, hướng lòng bàn tay, hình tay. Hệ trục: x trái, y lên, z trước mặt người tập.
C_=lambda s:([-s*.86,.12,.5],[0,.75,-.66])
def hands(s):
    """s=+1: tay trái đẩy (nửa đầu). Trả về khoá cho tay đẩy và tay kéo, trục x đã nhân dấu."""
    X=lambda v:[v[0]*s,v[1],v[2]]
    push=[(0,([-.85,-.1,.5],[0,.6,-.8],'thu')),(1.5,([-.8,.35,.45],[-.15,.35,-.95],'mo')),(3.0,([-.78,.5,.35],[-.1,.25,-1],'mo')),(4.0,([-.35,.9,.15],[-.55,-.1,-.8],'bat_tu')),(4.7,([-.05,1,.12],[.15,-.1,1],'bat_tu')),(5.8,([.12,1,.1],[1,-.1,.35],'bat_tu')),(9.0,([.12,1,.1],[1,-.1,.25],'bat_tu')),(9.9,([.25,1,.1],[1,-.2,.35],'mo')),(10.9,([.3,1,.05],[1,-.25,.3],'mo')),(12.0,([.72,.68,.15],[.6,-.7,.4],'mo')),(13.1,([.9,-.25,.3],[-.1,-1,.1],'mo')),(14.5,([-.55,-.55,.6],[-.3,.75,-.5],'thu'))]
    pull=[(0,([.85,-.1,.5],[0,.6,-.8],'thu')),(1.5,([.8,.35,.45],[.15,.35,-.95],'mo')),(3.0,([.78,.5,.35],[.1,.25,-1],'mo')),(4.0,([.95,.15,.25],[.15,0,-1],'vuot')),(4.7,([1,.05,.2],[.1,-.1,-1],'vuot')),(5.8,([1,0,.12],[.1,-.1,-1],'vuot')),(9.0,([1,0,.12],[.1,-.1,-1],'vuot')),(9.5,([.45,.85,.25],[-.1,-.2,1],'mo')),(10.2,([-.2,1,.1],[-.6,-.1,.8],'mo')),(10.9,([-.3,1,.05],[-1,-.25,.3],'mo')),(12.0,([-.85,.45,.2],[-.45,-.8,.4],'mo')),(13.1,([-.85,-.45,.3],[.1,-1,.1],'mo')),(14.5,([.55,-.55,.6],[.3,.75,-.5],'thu'))]
    f=lambda k:[(t,(X(a),X(b),c)) for t,(a,b,c) in k]; return f(push),f(pull)
# Chỉnh cổ tay: mốc -> (mức chỉnh 0..1, vị trí so với khớp vai theo hệ thân, hướng khuỷu). x dương = ra ngoài.
def dich(kind):
    if kind=='day': return [(0,(0,[-.2,-.3,.28],[.5,-1,0])),(1.6,(.0,[-.19,-.12,.27],[.6,-1,0])),(3.0,(1,[-.165,-.085,.27],[.6,-1,0])),(3.6,(1,[-.13,-.03,.29],[.6,-1,0])),(4.6,(0,[0,0,.3],[.6,-1,0]))]
    return [(0,(0,[-.2,-.3,.28],[.5,-1,0])),(1.6,(0,[-.19,-.12,.3],[.6,-1,0])),(3.0,(1,[-.165,-.085,.31],[.6,-1,0])),(4.0,(1,[-.13,-.10,.25],[1,-.6,0])),(5.6,(1,[-.02,-.075,.215],[1,-.12,-.35])),(8.9,(1,[-.02,-.075,.215],[1,-.12,-.35])),(9.9,(0,[0,0,.3],[1,-.3,0]))]
def hmix(a,b,x):
    A,B=frame(a[0],a[1]),frame(b[0],b[1]); M=slerp(A,B,x); return M[:,0],M[:,1],tron(a[2],b[2],x)
def build(rig,fps=25,step=2):
    D=data(); n=len(D['head']); D={k:gauss(v,3) for k,v in D.items()}
    an={sd:(D[k+'_ankle']) for sd,k in (('L','left'),('R','right'))}; floor=np.minimum(an['L'][:,1],an['R'][:,1]); floor=gauss(floor[:,None],10)[:,0]
    hip=(D['left_hip']+D['right_hip'])/2
    dl=np.mean([np.linalg.norm(D[k+'_hip']-D[k+'_knee'],axis=1)+np.linalg.norm(D[k+'_knee']-D[k+'_ankle'],axis=1) for k in ('left','right')]); r=rig.leg/dl
    H=14.5; p1,q1=hands(1); p2,q2=hands(-1); sh=lambda k:[(t+H,v) for t,v in k]
    KL=Khoa(p1[:-1]+sh(q2)); KR=Khoa(q1[:-1]+sh(p2))
    yaw=[(0,0),(3.2,0),(4.6,45),(5.8,72),(9.2,72),(9.9,0),(10.8,-50),(11.4,-45),(12.2,-8),(13,0),(14.5,0)]; KY=Khoa([(t,[y]) for t,y in yaw[:-1]]+[(t+H,[-y]) for t,y in yaw])
    a,b=dich('day'),dich('keo'); e=[(14.4,(0,[0,0,.3],[1,-1,0]))]; DL=Khoa(a+e+sh(b)); DR=Khoa(b+e+sh(a))
    F={}
    for sd in 'LR':
        a=an[sd].copy(); F[sd]=foot_lock(a)
    gap=(F['L'][0][:,0]-F['R'][0][:,0])*r; need=np.maximum(0,.15-gap)/2/r; F['L'][0][:,0]+=need; F['R'][0][:,0]-=need
    root0=rig.h['root']; hip0=(rig.h['upperleg01.L']+rig.h['upperleg01.R'])/2; ank0=rig.h['foot.L'][1]
    Qs,Rs,Ts,Ps=[],[],[],[]; prev={'L':0,'R':0}
    for i in range(0,n,step):
        t=i/fps; g=lambda k:D[k][i]
        up=U(U(g('spine')-hip[i])+[0,.35,0]); x=U(g('left_hip')-g('right_hip')); f=U(np.cross(x,up)); Gp=np.stack([x,np.cross(f,x),f],1); Gp=slerp(np.eye(3),Gp,.9)
        up2=U(U(g('neck')-g('spine'))+[0,.6,.0]); x=g('left_shoulder')-g('right_shoulder'); x=U(U(x)*[1,.5,1]); f=U(np.cross(x,up2)); Gc=np.stack([U(np.cross(up2,f)),up2,f],1); Gc[:,1]=np.cross(Gc[:,2],Gc[:,0])
        Gc=slerp(np.eye(3),Gc,.9)
        Gh=slerp(np.eye(3),Gc,.25)@euler(y=float(KY(t)[0]),p=2)
        c=dict(Gp=Gp,Gc=Gc,Gh=Gh)
        mid=(F['L'][0][i]+F['R'][0][i])/2
        hp=(hip[i]-[0,floor[i],0])*r; hp[1]+=ank0-.012
        c['pelvis']=hp-Gp@(hip0-root0)
        for sd,k,sg in (('L','left',1),('R','right',-1)):
            a=F[sd][0][i]*r; a=np.array([a[0],ank0+F[sd][1][i],a[2]])
            mk=g(k+'_knee')-(g(k+'_hip')+g(k+'_ankle'))/2; mk[1]=0; m=np.linalg.norm(mk); w=np.clip((m-.05)/.12,0,1); pole=U(mk)*w*.6+np.array([sg*.38,0,1])*(1.2-.6*w)
            hd=hmix(*[(KL if sd=='L' else KR)(t,lambda a,b,x:(a,b,x))][0])
            el=(g(k+'_elbow')[1]-g(k+'_shoulder')[1]); vai=(np.clip(el*55+4,-2,16),0)
            d=(DL if sd=='L' else DR)(t,lambda a,b,x:tuple((1-x)*np.asarray(p,float)+x*np.asarray(q,float) for p,q in zip(a,b))); m3=np.array([sg,1,1])
            c[sd]=dict(ham=1,dich=(float(d[0]),co_tay_moi(rig,d[1])*m3,d[2]*m3),u=g(k+'_elbow')-g(k+'_shoulder'),l=g(k+'_wrist')-g(k+'_elbow'),f=hd[0],p=hd[1],tay=hd[2],vai=vai,an=a,chan=euler(y=sg*3,p=F[sd][1][i]*220),goi=pole,tw0=prev[sd])
        G,P=rig.solve(c)
        for sd in 'LR': prev[sd]=c[sd]['tw']
        Qs.append(rig.local(G)); Rs.append(P['root']); Ts.append(t); Ps.append(P)
    return np.array(Ts),np.array(Qs),np.array(Rs),Ps
