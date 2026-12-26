"""Dựng chuyển động theo tư thế mốc tự đặt. Trục: x sang trái người tập, y lên, z ra trước mặt (về phía máy quay)."""
from theo_khop import *
from so_do import nhac_got
def dung(rig,giay,K,fps=12.5,lam_min=1.2,do=None):
    """K gồm các dãy mốc:
    hong (x, y, z của khớp gốc) hoặc vai_dat (điểm giữa hai khớp vai), xoay_hong (yaw, pitch, roll), xoay_nguc, dau (yaw, pitch) tính theo mặt đất;
    chan_L/R (x, z, nhấc, yaw, pitch) hoặc chan_L/R trả về vị trí khớp cổ chân đủ 3 trục nếu có 'treo';
    got: độ nhón gót cả hai chân; mo_goi: mức mở gối ra ngoài so với hướng mũi chân (0 là gối theo mũi chân); tay_L/R: vị trí cổ tay (x, y, z); he='dat' là toạ độ thế giới, he='vai' là lệch so với khớp vai theo trục mặt đất, he='nguc' là theo trục ngực;
    ban_theo=True: giữa hai mốc, bàn tay xoay theo cẳng tay và chỉ sấp ngửa trong tầm khớp thật (dùng cho bài tay không; tay nắm xà thì không);
    trong_tam=True: tự chỉnh hông để cổ chân, hông, gối ở trong tầm khớp khi đứng;
    khuyu_L/R hướng khuỷu; ban_L/R: Tay; vai_L/R (nâng, đưa ra trước)."""
    Ts=np.arange(0,giay+1e-6,1/fps); h=rig.h; ank0=h['foot.L'][1]; M={k:Moc(v) for k,v in K.items() if k not in ('he','treo','ban_theo','trong_tam') and not k.startswith('ban_')}; B={sd:Tay(K['ban_'+sd]) for sd in 'LR'}
    C={k:np.array([m(t) for t in Ts]) for k,m in M.items()}
    if lam_min: C={k:gauss(v,lam_min) for k,v in C.items()}
    he=K.get('he','dat'); prev={'L':0,'R':0}; chinh=None; Qs,Rs,Ps,Ds=[],[],[],[]
    def the(i,co=None):
        t=Ts[i]; v=lambda k,d=None:C[k][i] if k in C else d
        Gp=euler(*v('xoay_hong')); Gc=euler(*v('xoay_nguc')); c=dict(Gp=Gp,Gc=Gc,Gh=euler(*v('dau')),pelvis=np.array(v('hong',h['root'])))
        cham=c['_cham']={}
        for sd,sg in (('L',1),('R',-1)):
            r=rig.R[sd]; f,p,ty=B[sd](t); w=v('tay_'+sd); k=v('khuyu_'+sd); q=dict(f=f,p=p,tay=ty,vai=tuple(v('vai_'+sd,(0,0))),tw0=prev[sd])
            if he=='dat': q.update(wr=w,pole=k)
            else:
                tg=w if he=='nguc' else Gc.T@w; q.update(u=[0,-1,0],l=[0,-1,.1],dich=(1,tg,k if he=='nguc' else Gc.T@k))
            a=v('chan_'+sd)
            if 'treo' in K: d=euler(p=a[0],r=a[1])@np.array([0,-1,0]); hp=c['pelvis']+Gp@(h['upperleg01.'+sd]-h['root']); an=hp+d*(r['T1']+r['T2'])*a[2]; Fo=euler(y=sg*4,p=a[3]); goi=v('goi_'+sd,(sg*.1,0,1))
            else:
                x,z,nh,y,pt=a; pt=pt+(float(v('got')[0]) if 'got' in C else 0); an=np.array([x,ank0+nh+nhac_got(rig,pt),z]); Fo=euler(y=y,p=pt); g=euler(y=y)@np.array([sg*(float(v('mo_goi')[0]) if 'mo_goi' in C else 0),0,1.]); goi=v('goi_'+sd,g)
            q.update(an=an,chan=Fo,goi=goi); c[sd]=q
            cham[sd]=(an,Fo,goi,float(np.clip(1-a[2]/.05,0,1)) if 'treo' not in K else 0)
            if co: q['co'],q['xk']=co[sd](t),float(co[sd].xk(t)[0])
            elif K.get('ban_theo'): q['tim']=1
        if chinh is not None: c['pelvis'],c['Gp']=ap(c['pelvis'],Gp,chinh[i])
        return c
    if K.get('trong_tam'):
        I=np.unique(np.r_[np.arange(0,len(Ts),3),len(Ts)-1]); X=[]
        for i in I: c=the(i); X.append(dua_vao_tam(rig,c['pelvis'],c['Gp'],c['_cham'],X[-1] if X and np.any(X[-1]) else None))
        chinh=gauss(np.stack([np.interp(np.arange(len(Ts)),I,np.array(X)[:,j]) for j in range(5)],1),1.5)
    co=None
    if K.get('ban_theo'):
        co={}; moc={sd:[] for sd in 'LR'}
        for sd in 'LR':
            for t,x in K['ban_'+sd]: c=the(min(int(round(t*fps)),len(Ts)-1)); rig.solve(c); moc[sd].append((t,co_tay(rig,sd,c[sd]['GL0'],x),c[sd]['xk']))
            co[sd]=CoTay(moc[sd])
    for i,t in enumerate(Ts):
        v=lambda k,d=None:C[k][i] if k in C else d
        c=the(i,co); G,P=rig.solve(c)
        if 'treo' not in K:   # bàn chân đang nhấc khỏi sàn thì thả lỏng mũi chân, không vểnh quá 20 độ
            doi=False
            for sd in 'LR':
                w=float(np.clip(v('chan_'+sd)[2]/.06,0,1)); F=c[sd]['chan']; venh=np.degrees(np.arccos(np.clip(U(P['foot.'+sd]-P['lowerleg01.'+sd])@F[:,2],-1,1)))-90
                if w and venh>20: c[sd]['chan']=rot(F[:,0],w*(venh-20))@F; doi=True
            if doi: G,P=rig.solve(c)
        if 'vai_dat' in C:   # dời thân để điểm giữa hai khớp vai rơi đúng chỗ đã đặt
            for _ in range(3):
                e=v('vai_dat')-(P['upperarm01.L']+P['upperarm01.R'])/2; c['pelvis']=c['pelvis']+e
                for sd in 'LR':
                    if 'treo' in K: c[sd]['an']=c[sd]['an']+e
                G,P=rig.solve(c)
        for sd in 'LR': prev[sd]=c[sd].get('tw',0)
        Qs.append(rig.local(G)); Rs.append(P['root']); Ps.append((G,P))
        if do: Ds.append(do(rig,G,P,t))
    return Ts,np.array(Qs),np.array(Rs),Ps,Ds
