"""Khớp tư thế: đưa lưới da MakeHuman vào đúng tư thế và tỉ lệ của mô hình giải phẫu, dựa vào vị trí khớp xương hai bên."""
import numpy as np
from tu_the import U,frame,rot
from giai_phau_nguon import doc
NGON=('thumb','index finger','middle finger','ring finger','little finger')
def dau(P,ref,p=.1):
    """Hai đầu của một xương dài: đầu gần `ref` trước."""
    c=P.mean(0); a=np.linalg.svd((P-c)[::max(1,len(P)//800)],full_matrices=False)[2][0]; t=(P-c)@a; k=max(3,int(len(P)*p)); i=np.argsort(t); e=[P[i[:k]].mean(0),P[i[-k:]].mean(0)]
    return e if np.linalg.norm(e[0]-ref)<np.linalg.norm(e[1]-ref) else e[::-1]
def khop_giai_phau(X):
    """Vị trí khớp bên trái và giữa người, đặt tên theo xương MakeHuman."""
    P=lambda n:X[n]['P']; J={}
    f=P('Left femur'); k=f[(f[:,1]>f[:,1].max()-.055)&(f[:,0]<.075)]; J['upperleg01']=(k.min(0)+k.max(0))/2
    t=P('Left tibia'); a=f[f[:,1]<f[:,1].min()+.03]; J['lowerleg01']=np.r_[(a[:,0].min()+a[:,0].max())/2,(f[:,1].min()+t[:,1].max())/2+.004,(a[:,2].min()+a[:,2].max())/2]
    a=P('Left talus'); J['foot']=np.r_[a[:,0].mean(),a[:,1].max()-.008,a[:,2].mean()]; a=P('Distal phalanx of left third toe'); J['mui']=a.mean(0); a=P('Left calcaneus'); J['got']=a[a[:,2]<a[:,2].min()+.01].mean(0)
    h=P('Left humerus'); k=h[(h[:,1]>h[:,1].max()-.045)]; J['upperarm01']=(k.min(0)+k.max(0))/2; b=h[h[:,1]<h[:,1].min()+.03]; J['lowerarm01']=(b.min(0)+b.max(0))/2
    c=b-b.mean(0); a=np.linalg.svd(c,full_matrices=False)[2][0]; J['banle']=a*np.sign(a[0])   # trục bản lề khuỷu, hướng ra ngoài
    J['wrist']=np.mean([P('Left lunate').mean(0),P('Left scaphoid').mean(0)],0)
    for i,n in enumerate(NGON):
        ds=[P(f'{q} phalanx of left {n}') for q in (('Proximal','Distal') if i==0 else ('Proximal','Middle','Distal'))]; ref=J['wrist']
        if i==0: ds=[P('Left first metacarpal bone')]+ds
        else: J[f'metacarpal{i}']=dau(P(f"Left {('second','third','fourth','fifth')[i-1]} metacarpal bone"),ref)[0]
        for q,D in enumerate(ds): g,m=dau(D,ref); J[f'finger{i+1}-{q+1}']=g; ref=m
        J[f'tip{i+1}']=ds[-1][np.argmax(np.linalg.norm(ds[-1]-g,axis=1))]
    c=P('Left clavicle'); J['clavicle'],J['shoulder01']=c[c[:,0]<.02].mean(0),c[c[:,0]>c[:,0].max()-.015].mean(0)
    vert=lambda n:np.r_[0,P(n+' vertebra')[:,1].mean(),P(n+' vertebra')[:,2].max()-.022]
    for b,n in (('spine05','Fifth lumbar'),('spine04','Second lumbar'),('spine03','Eleventh thoracic'),('spine02','Eighth thoracic'),('spine01','Fourth thoracic'),('neck01','Seventh cervical'),('neck02','Fifth cervical'),('neck03','Third cervical')): J[b]=vert(n)
    J['head']=np.r_[0,P('Atlas')[:,1].mean(),P('Atlas')[:,2].mean()]; return J
class Khop:
    """Biến đổi trộn theo trọng số xương: x -> tổng w (đích + A (x - gốc))."""
    def __init__(s,n,D):
        X={d['name']:d for d in D}; s.n=n; J=khop_giai_phau(X); s.J=J; h=n.head; tl=n.tail; m={}   # m: vị trí khớp MakeHuman
        lat=lambda v:v*np.array([-1,1,1]); k0=1.0528; A={}; E={}
        def dat(b,goc,dich,Fm,Fe,doc,ngang=k0): A[b]=Fe@np.diag([doc,ngang,ngang])@Fm.T; E[b]=(goc,dich)
        I=np.eye(3); fr=lambda a,b:frame(a,b)
        # thân: hông tới cổ, chỉ co giãn theo chiều dọc
        cot=['spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head']; ym=np.array([h[b][1] for b in cot]); 
        hong=J['upperleg01']*[0,1,1]; yq=np.array([h['upperleg01.L'][1]-.25]+[h['upperleg01.L'][1]]+list(ym[1:])); ye=np.array([hong[1]-.25*k0,hong[1]]+[np.interp(y,[h['upperleg01.L'][1],h['neck01'][1],h['head'][1]],[hong[1],J['neck01'][1]-.002,J['head'][1]]) for y in ym[1:]])
        for b in ['root','pelvis.L','pelvis.R']+cot[:-1]:
            g=h[b] if b in h else h['root']; y=np.interp(g[1],yq,ye); z=J[b][2] if b in J else J['spine05'][2]-.01
            z=np.interp(g[1],[h['upperleg01.L'][1],h['spine02'][1],h['neck01'][1],h['head'][1]],[hong[2]-h['upperleg01.L'][2]*k0,-.0,.0,J['head'][2]-h['head'][2]])+g[2]*k0 if b not in cot[5:] else J['head'][2]-(h['head'][2]-g[2])*k0
            dat(b,g,np.r_[g[0]*k0,y,z],I,I,k0); A[b]=np.diag([k0*1.02,np.interp(g[1]+.03,yq[1:],np.gradient(ye[1:],yq[1:])),k0])
        em=n.S(n.V[13380:]) if 0 else None
        mt=(X['Left sclera']['P'].mean(0)); eye=np.r_[0,mt[1],mt[2]]; dinh=1.714; cam=X['Mandible']['P'][:,1].min()
        V=n.S(n.V[:13380]); dm=V[:,1].max(); s.eye=eye; kc=(dinh-cam)/(dm-V[(np.abs(V[:,0])<.004)&(V[:,1]<1.47)&(V[:,1]>1.36)&(V[:,2]>.10)][:,1].min()) if 0 else 1.04
        A['head']=np.diag([kc,kc,kc]); E['head']=(np.r_[0,dm,0],np.r_[0,dinh+.004,eye[2]-.106*kc+0*.0])
        for sd,sg in (('L',1),('R',-1)):
            M=(lambda v:v) if sg>0 else lat; H=lambda b:M(h[f'{b}.{sd}']); e=lambda b:J[b]
            def d(b,a,b2,sm,se,ngang=k0,dai=None,ga=None):
                """Đoạn xương: gốc a, cuối b2 (tên khớp), trục phụ hai bên."""
                pa,pb=H(a),H(b2) if isinstance(b2,str) else b2[0]; qa,qb=(e(a),e(b2)) if isinstance(b2,str) else (e(a),b2[1]); g=H(b); t=((g-pa)@(pb-pa))/((pb-pa)@(pb-pa)); q=qa+(qb-qa)*t
                Fm,Fe=fr(pb-pa,sm),fr(qb-qa,se); L=np.linalg.norm(qb-qa)/np.linalg.norm(pb-pa); B=Fe@np.diag([L,ngang,ngang])@Fm.T
                if sg<0: S=np.diag([-1.,1,1]); B=S@B@S; g,q=lat(g),lat(q)
                A[f'{b}.{sd}']=B; E[f'{b}.{sd}']=(g,q)
            up=np.array([0,1.,0]); ra=np.array([0,0,1.]); cu=np.cross(H('lowerarm01')-H('upperarm01'),H('wrist')-H('lowerarm01'))
            d('clavicle','clavicle','shoulder01',up,up); d('shoulder01','shoulder01',(H('upperarm01'),e('upperarm01')),up,up); A[f'shoulder01.{sd}']=A['spine01']*1.0; 
            bm=-U(cu) if U(cu)[0]<0 else U(cu)
            knM,knE=H('finger2-1')-H('finger5-1'),e('finger2-1')-e('finger5-1'); fM,fE=H('finger3-1')-H('wrist'),e('finger3-1')-e('wrist')
            pM,pE=U(np.cross(fM,knM)),U(np.cross(fE,knE)); lM,lE=U(H('wrist')-H('lowerarm01')),U(e('wrist')-e('lowerarm01'))
            # bản lề khuỷu ở MakeHuman và ở mô hình giải phẫu cùng chiều: tích có hướng cánh tay x cẳng tay
            hE=U(np.cross(e('lowerarm01')-e('upperarm01'),np.cross(J['banle'],e('lowerarm01')-e('upperarm01')))); hE=J['banle']; hM=bm
            for b in ('upperarm01','upperarm02'): d(b,'upperarm01','lowerarm01',hM,hE)
            perp=lambda v,a:U(v-a*(v@a)); aM,aE=perp(hM,lM),perp(hE,lE); wM,wE=perp(knM,lM),perp(knE,lE); goc=lambda a,b,ax:np.degrees(np.arctan2(np.cross(a,b)@ax,a@b)); tm,te=goc(aM,wM,lM),goc(aE,wE,lE); s.tw=(tm,te)
            for b,t in (('lowerarm01',.2),('lowerarm02',.68)): d(b,'lowerarm01','wrist',rot(lM,tm*t)@aM,rot(lE,te*t)@aE)
            kt=np.linalg.norm(fE)/np.linalg.norm(fM); s.kt=kt
            d('wrist','wrist','finger3-1',knM,knE,kt)
            for i in range(1,5): d(f'metacarpal{i}','wrist',f'finger{i+1}-1',knM,knE,kt)
            for i in range(1,6):
                for q in range(1,4):
                    b=f'finger{i}-{q}'; nx=f'finger{i}-{q+1}' if q<3 else (M(tl[f'{b}.{sd}']),J[f'tip{i}']); ax=(knM,knE) if i>1 else (pM,pE); d(b,b,nx,ax[0],ax[1],kt)
            for b in ('upperleg01','upperleg02'): d(b,'upperleg01','lowerleg01',ra,ra)
            for b in ('lowerleg01','lowerleg02'): d(b,'lowerleg01','foot',ra,ra)
            VL=n.S(n.V[:13380]); fv=VL[(VL[:,1]<.03)&(VL[:,0]>0)]; toe=fv[fv[:,2]>fv[:,2].max()-.02].mean(0); ge=fv[fv[:,2]<fv[:,2].min()+.012].mean(0); s.toe=(toe,ge)
            dm_,de_=toe-ge,(J['mui']+[0.004,0,.006])-J['got']; Fm,Fe=fr(dm_*[1,0,1],up),fr(de_*[1,0,1],up); kf=np.linalg.norm(de_)/np.linalg.norm(dm_); B=Fe@np.diag([kf,1.05,1.08])@Fm.T; g,q=ge*[1,0,1],J['got']*[1,0,1]
            if sg<0: S=np.diag([-1.,1,1]); B=S@B@S; g,q=lat(g),lat(q)
            A[f'foot.{sd}']=B; E[f'foot.{sd}']=(g,q)
        s.A=np.stack([A[b] for b in n.bones]); s.g=np.stack([E[b][0] for b in n.bones]); s.e=np.stack([E[b][1] for b in n.bones])
    def di(s,V,W):
        """Vị trí mới và ma trận xoay co giãn tại từng điểm."""
        B=np.einsum('vb,bij->vij',W,s.A); t=s.e-np.einsum('bij,bj->bi',s.A,s.g); return np.einsum('vij,vj->vi',B,V)+W@t,B
