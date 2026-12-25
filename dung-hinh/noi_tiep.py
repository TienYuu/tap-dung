"""Nối liền các thức trong một bài: khung đầu của thức sau trùng khung cuối của thức trước (chỉ khác chỗ đứng trên sàn)."""
import numpy as np
from tu_the import U,rot,slerp
def ease(x): return x*x*(3-2*x)
def nhan(a,b):
    x,y,z,w=np.moveaxis(a,-1,0); X,Y,Z,W=np.moveaxis(b,-1,0); return np.stack([w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z],-1)
def lech(a,b):
    """Góc lệch lớn nhất (độ) giữa hai khung và tên thứ tự xương."""
    g=2*np.degrees(np.arccos(np.clip(np.abs((a*b).sum(-1)),0,1))); return float(g.max()),int(g.argmax())
def khop_dau(Q,R,q0,r0,khung=9):
    """Dồn phần lệch còn lại ở khung đầu vào `khung` khung đầu tiên. Q: góc xoay (x, y, z, w) từng xương, R: vị trí khớp gốc."""
    Q,R=Q.copy(),R.copy(); d=nhan(Q[0]*[-1,-1,-1,1],q0); d*=np.where(d[:,3:]<0,-1,1); goc=2*np.arccos(np.clip(d[:,3],-1,1)); truc=d[:,:3]/np.maximum(np.linalg.norm(d[:,:3],axis=1,keepdims=True),1e-9); dy=r0[1]-R[0,1]
    for i in range(min(khung,len(Q))):
        x=1-float(ease(i/khung)); g=goc*x/2; Q[i]=nhan(Q[i],np.c_[truc*np.sin(g)[:,None],np.cos(g)]); R[i,1]+=dy*x
    return Q,R
def tron_goc(a,b,x):
    """Nội suy góc xoay từng xương (nlerp là đủ vì hai tư thế gần nhau)."""
    b=np.where((a*b).sum(-1,keepdims=True)<0,-b,b); d=np.clip((a*b).sum(-1,keepdims=True),-1,1); g=np.arccos(d); s=np.sin(g); w=s>1e-4; s=np.where(w,s,1)
    q=np.where(w,np.sin((1-x)*g)/s,1-x)*a+np.where(w,np.sin(x*g)/s,x)*b; return q/np.linalg.norm(q,axis=-1,keepdims=True)
def cau_noi(rig,a,b,giay=2.,fps=12.5,buoc='L'):
    """Đoạn vào thế: từ khung a=(Q, R) tới khung b. Tay và thân đi thẳng tới thế mới, chân `buoc` bước một bước, chân kia giữ nguyên chỗ.
    Trả về Q, R của đoạn nối (gồm khung a, không gồm khung b) và độ dời phải cộng vào vị trí của b."""
    (Qa,Ra),(Qb,Rb)=a,b; (Ga,Pa),(Gb,Pb)=rig.fk(Qa,Ra),rig.fk(Qb,Rb); tru='R' if buoc=='L' else 'L'; doi=(Pa['foot.'+tru]-Pb['foot.'+tru])*[1,0,1]; Pb={k:v+doi for k,v in Pb.items()}; Rb=Rb+doi; n=int(round(giay*fps)); Q,R=[],[]
    goi=lambda G,P,sd:U(P['lowerleg01.'+sd]-(P['upperleg01.'+sd]+P['foot.'+sd])/2+[0,0,.02])
    def khung(t):
        x=float(ease(t)); u=float(ease(np.clip((t-.14)/.66,0,1))); q=tron_goc(Qa,Qb,x); xa=np.linalg.norm((Pb['foot.'+buoc]-Pa['foot.'+buoc])[[0,2]]); don=np.sin(np.pi*np.clip(t/.94,0,1))**2*min(xa/.12,1)
        giua=(Pa['foot.'+tru]+Pa['foot.'+buoc])/2; r=Ra*(1-x)+Rb*x; r=r+(Pa['foot.'+tru]-giua)*[1,0,1]*.55*don; r[1]-=.012*don; G,P=rig.fk(q,r)
        for lan in range(2):   # chân với không tới thì hạ hông
            thieu=0
            for sd in 'LR':
                p=u if sd==buoc else x; d=Pb['foot.'+sd]-Pa['foot.'+sd]; an=Pa['foot.'+sd]+d*p; F=slerp(Ga['foot.'+sd],Gb['foot.'+sd],p)
                if sd==buoc and xa>.03: an=an+[0,(.035+.05*min(xa/.5,1))*np.sin(np.pi*u),0]; F=F@rot([1,0,0],14*np.sin(np.pi*u)*min(xa/.2,1))
                v=an-P['upperleg01.'+sd]; m=(rig.R[sd]['T1']+rig.R[sd]['T2'])*.9995; thieu=max(thieu,-v[1]-np.sqrt(max(m*m-v[0]**2-v[2]**2,.01)))
                if lan: rig.chan(G,P,sd,an,F,goi(Ga,Pa,sd)*(1-x)+goi(Gb,Pb,sd)*x)
            if not lan and thieu>0: r=r-[0,thieu,0]; G,P=rig.fk(q,r)
        return rig.local(G),r,x
    ng=lambda q:q*[-1,-1,-1,1]; mot=np.tile([0,0,0,1.],(len(Qa),1)); (qa,ra,_),(qb,rb,_)=khung(0.),khung(1.); da,db=nhan(ng(qa),Qa),nhan(ng(qb),Qb)
    for i in range(n): q,r,x=khung(i/n); Q.append(nhan(nhan(q,tron_goc(mot,da,1-x)),tron_goc(mot,db,x))); R.append(r+(Ra-ra)*(1-x)+(Rb-rb)*x)
    return np.array(Q),np.array(R),doi
def dung_nghiem(rig):
    """Tư thế đứng nghiêm, hai chân sát nhau, tay buông: đầu và cuối mỗi bài."""
    import bat_doan_cam; _,Q,R,*_=bat_doan_cam.nhon_got(rig); return Q[0],R[0]
def ghep_bai(rig,cac_thuc,giay=2.,ve=False):
    """Ghép các thức dựng rời: mỗi thức có thêm `giay` giây vào thế, bắt đầu đúng tư thế cuối thức trước. ve=True: thức cuối thêm đoạn thu chân về đứng nghiêm."""
    nghiem=dung_nghiem(rig); truoc=nghiem
    for i,(ten,ham) in enumerate(cac_thuc):
        T,Q,R,*_=ham(rig); q,r,doi=cau_noi(rig,truoc,(Q[0],R[0]),giay); Q,R=np.concatenate([q,Q]),np.concatenate([r,R+doi])
        if ve and i==len(cac_thuc)-1: q,r,d=cau_noi(rig,(Q[-1],R[-1]),nghiem,giay); Q,R=np.concatenate([Q[:-1],q,nghiem[0][None]]),np.concatenate([R[:-1],r,(nghiem[1]+d)[None]])
        truoc=Q[-1],R[-1]; giua=(R.max(0)+R.min(0))/2*[1,0,1]; dt=T[1]-T[0]; yield ten,(np.arange(len(Q))*dt,Q,R-giua,None)
