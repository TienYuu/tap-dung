"""Thái cực quyền giản hoá 24 thức. Dựng theo bản thuyết minh từng nhịp, không phải số đo.
Mỗi thức viết trong hệ riêng: z là hướng chính của thức, x là bên trái. H xoay cả thức về hướng thật (0 là mặt quay về máy, 90 là quay sang trái người tập)."""
import theo_moc
from theo_moc import *
from so_do import co_tay_moi
HONG,RA_TRUOC=.089,.035   # nửa khoảng cách hai khớp háng; khớp háng ở trước cổ chân khi đứng, để trọng tâm rơi giữa bàn chân
# Tay trái, tính từ điểm giữa hai vai theo hướng ngực: vị trí cổ tay, hướng ngón, hướng lòng bàn tay, hướng khuỷu, hình tay. Tay phải lấy đối xứng.
TAY_TC=dict(
 xuoi=((.25,-.462,.03),(.05,-1,.1),(-1,0,0),(.5,-.2,-1)), truoc=((.17,.01,.455),(0,.12,1),(0,-1,.1),(.4,-1,0)), bung=((.15,-.33,.30),(0,.2,1),(0,-1,.15),(.8,-.4,-.4)),
 om_tren=((.05,-.07,.29),(-.93,.0,.35),(0,-1,0),(1,-.35,0)), om_duoi=((.04,-.37,.27),(-.9,-.05,.42),(0,1,0),(.9,-.3,-.2)),
 chia=((.13,.02,.44),(-.12,.45,.9),(-.62,.62,-.35),(.5,-1,0)), an_hong=((.31,-.435,.12),(-.08,.12,1),(0,-1,.1),(.5,-.2,-1)), day=((.13,-.01,.445),(-.05,.95,.3),(0,-.3,.95),(.35,-1,0)),
 tai=((.27,.03,.13),(-.25,.55,.8),(-.45,-.45,.75),(1,-.8,-.2)), sau_tren=((.56,.0,-.13),(.85,.35,-.35),(-.1,.9,.3),(.1,-1,-.1)), vai_doi=((-.07,-.05,.29),(-.9,.15,.35),(0,-.95,-.2),(.9,-.5,.2)),
 bung_doi=((-.02,-.30,.29),(-.8,-.05,.6),(0,-1,0),(.9,-.3,0)), tran=((.20,.29,.26),(-.9,.35,.15),(.1,.45,.88),(1,-.1,.1)), tran_len=((.10,.08,.36),(-.7,.6,.35),(-.1,-.1,-1),(.9,-.5,0)),
 hac=((.30,.24,.24),(-.15,.97,.1),(-.75,0,-.65),(.8,-.6,0)), moc=((.60,.03,.13),(.25,-.95,.05),(-.95,-.25,0),(.2,-1,-.1),'moc'), moc_sau=((.60,.02,-.12),(.2,-.95,-.1),(-.85,-.2,.4),(.2,-1,-.1),'moc'), moc_xuoi=((.385,-.455,-.10),(.15,-.95,-.25),(-.75,-.1,-.65),(.7,.1,-1),'moc'), moc_nguoc=((.35,-.40,-.14),(.05,.0,-1),(0,1,0),(1,-.2,-.35),'moc'),
 ty_truoc=((.07,.0,.45),(-.05,.62,.78),(-1,0,0),(.4,-1,0)), ty_sau=((.05,-.14,.31),(-.25,.55,.8),(-1,0,-.2),(.6,-1,0)),
 ngua_truoc=((.15,-.02,.45),(0,.12,1),(-.1,1,-.1),(.5,-1,0)), ngua_lui=((.19,-.12,.35),(0,.12,1),(-.1,1,0),(.5,-1,-.2)), hong_ngua=((.25,-.36,.12),(-.15,.05,1),(-.1,1,0),(.5,-.3,-1)), hong_nam=((.26,-.34,.10),(-.1,.05,1),(-.1,1,0),(.5,-.3,-1),'nam'),
 bang=((.02,-.03,.39),(-.94,.12,.2),(0,.05,-1),(.9,-.55,.2)), bang_gan=((.03,-.06,.29),(-.94,.12,.15),(0,.05,-1),(.95,-.5,.1)), ji=((.06,-.05,.32),(-.5,.8,.2),(0,-.1,1),(.8,-.8,0)), ji_gan=((.08,-.07,.26),(-.5,.8,.2),(0,-.1,1),(.9,-.7,0)),
 vuon_up=((.10,.01,.455),(-.1,.15,1),(0,-1,.1),(.5,-1,0)), vuon_ngua=((.0,-.10,.36),(-.25,.15,.95),(0,1,-.1),(.7,-.9,0)), lu_trong=((-.05,-.03,.30),(-.9,.35,.2),(0,.05,-1),(.9,-.6,.1)),
 thu_nguc=((.18,-.09,.20),(0,.75,.65),(0,-.65,.75),(.6,-1,-.3)), thu_bung=((.17,-.24,.20),(0,.8,.6),(0,-.6,.8),(.6,-.8,-.5)), dang=((.50,.02,.30),(.25,.92,.25),(.45,-.25,.85),(.3,-1,-.1)), dang_sau=((.60,.02,.06),(.3,.92,.0),(.85,-.25,.4),(.2,-1,-.1)),
 ha_vong=((.36,-.30,.20),(.1,-.4,.9),(-.5,.6,.5),(.8,-.3,-.5)), cheo=((-.03,-.07,.32),(-.72,.68,.1),(0,.1,-1),(.8,-.8,.1)), cheo_ngoai=((-.03,-.07,.375),(-.72,.68,.1),(0,.1,-1),(.8,-.8,.1)), om_thap=((.03,-.36,.27),(-.8,-.2,.5),(0,.6,-.8),(.8,-.3,-.2)),
 van_tren=((.03,.03,.38),(-.7,.6,.25),(-.1,0,-1),(.6,-1,.1)), van_ngoai=((.36,.03,.36),(-.1,.9,.35),(.35,-.3,.9),(.3,-1,0)), van_duoi=((.02,-.35,.30),(-.85,-.1,.45),(0,.55,-.8),(.8,-.5,-.1)), van_duoi_doi=((-.10,-.20,.31),(-.88,.2,.3),(0,.35,-.95),(.8,-.7,.1)),
 vai_trong=((-.06,-.04,.29),(-.85,.45,.15),(-.1,.1,-1),(.8,-.8,.1)), ngua_goi=((.09,-.14,.38),(-.05,.05,1),(-.1,1,-.1),(.5,-1,0)), quan_nhi=((.11,.06,.42),(-.5,.62,.6),(.5,-.15,.85),(.8,-.8,.1),'nam'),
 xuyen=((.04,-.40,.28),(0,-.15,1),(-1,0,0),(.6,-.3,-.6)), xien_len=((.08,-.08,.455),(0,.45,.9),(-1,0,0),(.4,-1,0)), doc=((.11,.0,.36),(-.03,.95,.3),(-1,0,.05),(.25,-1,.3)),
 hong_day=((.22,-.18,.15),(0,.8,.6),(-.1,-.6,.8),(.7,-.8,-.5)), cham_day=((.05,-.22,.38),(0,-.72,.7),(-1,0,0),(.6,-.6,-.4)), gan_co=((.02,-.07,.34),(-.45,.6,.65),(-.5,-.3,.8),(.8,-.9,0)), gan_khuyu=((-.03,-.10,.33),(-.4,.75,.5),(-.75,0,.6),(.8,-.9,0)),
 nam_suon=((-.10,-.24,.28),(-.95,-.05,.25),(0,-1,0),(.9,-.4,0),'nam'), ban=((.06,-.09,.43),(0,.2,1),(0,1,-.2),(.4,-1,0),'nam'), dam=((.04,-.08,.455),(-.05,.02,1),(-1,0,0),(.4,-1,0),'nam'))
class Thuc:
    """Gom các tư thế mốc của một thức. k(giây, phần trọng tâm ở chân trái 0..1, hướng ngực, tay trái, tay phải, l/r = bàn chân (x, z, hướng, chúi mũi, nhấc))."""
    TAY=TAY_TC
    def __init__(s,H,he=0): s.H=H; s.K=[]; s.he=he; s.them=[]
    def k(s,t,w,y,L,R,l=None,r=None,ha=.10,h=None,n=None,g=2,dn=2,mo=0):
        o=s.K[-1] if s.K else None; full=lambda c,cu:(tuple(c)+(0,)*(5-len(c))) if c is not None else cu
        s.K.append(dict(t=t,w=w,y=y,L=L,R=R,l=full(l,o and o['l']),r=full(r,o and o['r']),ha=ha,h=y if h is None else h,n=y if n is None else n,g=g,dn=dn,mo=mo)); return s
    def noi(s,p):
        """Bắt đầu đúng ở tư thế cuối của thức p: đổi hướng sang hệ của thức này, giữ nguyên chỗ hai bàn chân."""
        a,q=p.K[-1],s.K[0]; d=p.H-s.H; c,n=np.cos(np.radians(d)),np.sin(np.radians(d)); gan=lambda x,y:x-360*round((x-y)/360); goc={k:q[k] for k in 'lr'}
        cuoi={k:(a[k][0]*c+a[k][1]*n,-a[k][0]*n+a[k][1]*c,gan(a[k][2]+d,goc[k][2]),*a[k][3:]) for k in 'lr'}; dung_yen={k:next((i for i,x in enumerate(s.K) if x[k][:2]!=goc[k][:2]),len(s.K)) for k in 'lr'}; tru='l' if dung_yen['l']>dung_yen['r'] else 'r'
        dx,dz=[goc[tru][i]-cuoi[tru][i] for i in (0,1)]; cuoi={k:(v[0]+dx,v[1]+dz,*v[2:]) for k,v in cuoi.items()}
        for k in 'lr':
            y=True
            for i in range(dung_yen[k]): x=s.K[i][k]; y=y and x[2]==goc[k][2]; s.K[i][k]=(*cuoi[k][:2],cuoi[k][2] if y else x[2],*(cuoi[k][3:] if i==0 else x[3:]))
        s.K[0].update({k:a[k] for k in ('w','L','R','ha','g','dn','mo')}|{k:gan(a[k]+d,q[k]) for k in 'yhn'}); return s
    def tay(s,t,sd,ten): s.them.append((t,sd,ten)); return s   # mốc riêng cho một bàn tay, giữa hai tư thế
    def giu(s,t): s.K.append({**s.K[-1],'t':t}); return s
    def dung(s,rig):
        Rz=lambda d:np.array([[np.cos(np.radians(d)),0,np.sin(np.radians(d))],[0,1,0],[-np.sin(np.radians(d)),0,np.cos(np.radians(d))]]); H=s.H; ank=rig.h['foot.L'][1]; dai=rig.leg*.995; Y0=rig.h['root'][1]-.004; ty=rig.leg/.8005
        K=dict(he='vai',ban_theo=True,trong_tam=True,hong=[],xoay_hong=[],xoay_nguc=[],dau=[],chan_L=[],chan_R=[],tay_L=[],tay_R=[],khuyu_L=[],khuyu_R=[],ban_L=[],ban_R=[],mo_goi=[(q['t'],q['mo']) for q in s.K])
        def chan(c): v=Rz(H)@np.array([c[0],0,c[1]]); return [v[0],v[2],c[4],c[2]+H,c[3]]
        for i,q in enumerate(s.K):
            t=q['t']; hy=q['h']+H; cy=q['y']+H; G=euler(cy,q['g']); C={}
            for sd,c in (('L',q['l']),('R',q['r'])):
                a=chan(c); C[sd]=a
                if i:
                    b=chan(s.K[i-1][sd.lower()]); t0=s.K[i-1]['t']; d=np.hypot(a[0]-b[0],a[1]-b[1])
                    if d>.05 and max(a[2],b[2])<.02:   # bước chân: nhấc lên ở giữa đường, chạm đất trước khi hết nhịp
                        m=[(a[j]+b[j])/2 for j in range(5)]; m[2]=.05+.03*min(d/.6,1); m[4]=22; K['chan_'+sd]+=[(t0+.12*(t-t0),b),(t0+.5*(t-t0),m),(t0+.88*(t-t0),a)]
                K['chan_'+sd].append((t,a))
            sg=lambda x:Rz(hy)@np.array([x,0,0]); hl=np.array([C['L'][0],0,C['L'][1]])-sg(HONG); hr=np.array([C['R'][0],0,C['R'][1]])+sg(HONG); w=q['w']; p=hl*w+hr*(1-w)+Rz(hy)@np.array([0,0,RA_TRUOC]); y=Y0-q['ha']*ty
            for sd,x in (('L',HONG),('R',-HONG)):   # hạ hông vừa đủ để chân với tới bàn chân
                c=C[sd]; j=p+sg(x); f=np.array([c[0],ank+c[2]+nhac_got(rig,max(c[4],0)),c[1]]); ng=np.hypot(*(f-j)[[0,2]])
                if c[2]<.02: y=min(y,f[1]+np.sqrt(max(dai**2-ng**2,.01))+(rig.h['root'][1]-rig.h['upperleg01.L'][1]))
            K['hong'].append((t,[p[0],y,p[2]])); K['xoay_hong'].append((t,[hy,2,0])); K['xoay_nguc'].append((t,[cy,q['g'],0])); K['dau'].append((t,[q['n']+H,q['dn']]))
            for sd,sgn in (('L',1),('R',-1)):
                a=q[sd]; lech=(0,0,0)
                if isinstance(a,tuple): a,lech=a[0],a[1:]
                v,f,pp,kh,*hinh=s.TAY[a]; M=np.array([sgn,1,1]); v=co_tay_moi(rig,np.array(v)+lech-[.191,0,0])*M; W=lambda x:list(G@(np.array(x,float)*M))
                K['tay_'+sd].append((t,list(G@v))); K['khuyu_'+sd].append((t,W(kh))); K['ban_'+sd].append((t,(W(f),W(pp),hinh[0] if hinh else 'mo')))
        for t,sd,ten in s.them:
            i=next(j for j,q in enumerate(s.K) if q['t']>t); a,b=s.K[i-1],s.K[i]; x=(t-a['t'])/(b['t']-a['t']); G=euler(a['y']*(1-x)+b['y']*x+H,a['g']*(1-x)+b['g']*x); M=np.array([1 if sd=='L' else -1,1,1]); v,f,pp,kh,*hinh=s.TAY[ten]; W=lambda x:list(G@(np.array(x,float)*M))
            for k,x in (('tay_',list(G@(co_tay_moi(rig,np.array(v)-[.191,0,0])*M))),('khuyu_',W(kh)),('ban_',(W(f),W(pp),hinh[0] if hinh else 'mo'))): K[k+sd]=sorted(K[k+sd]+[(t,x)],key=lambda m:m[0])
        P=np.array([v for _,v in K['hong']]); e=(P.max(0)+P.min(0))/2; K['hong']=[(t,[v[0]-e[0],v[1],v[2]-e[2]]) for t,v in K['hong']]
        for sd in 'LR': K['chan_'+sd]=[(t,[v[0]-e[0],v[1]-e[2],*v[2:]]) for t,v in K['chan_'+sd]]
        for m,v in K.items():   # bỏ mốc trùng thời gian, bước vai mặc định
            if m not in ('he','ban_theo','trong_tam'): K[m]=[x for i,x in enumerate(v) if i==0 or x[0]>v[i-1][0]+1e-6]
        K['vai_L']=K['vai_R']=[(0,[1,4]),(s.K[-1]['t'],[1,4])]; return theo_moc.dung(rig,s.K[-1]['t'],K)
CT=dict(l=(.13,.35,0),r=(-.13,-.35,-45)); CP=dict(l=(.13,-.35,45),r=(-.13,.35,0))   # cung bộ trái, cung bộ phải
def khoi_the(): return Thuc(0).k(0,.5,0,'xuoi','xuoi',l=(.075,0,2),r=(-.075,0,-2),ha=.004).giu(.35).k(1.3,.06,0,'xuoi','xuoi',ha=.03).k(2.6,.2,0,'xuoi','xuoi',l=(.28,0,3),ha=.03).k(3.5,.5,0,'xuoi','xuoi',ha=.01).k(6,.5,0,'truoc','truoc',ha=.01).giu(6.5).k(9,.5,0,'bung','bung',ha=.14).giu(10.4)
def ngua_bom(): return (Thuc(90).k(0,.5,-90,'bung','bung',l=(0,.17,-90),r=(0,-.17,-90),ha=.13).k(2.2,.06,-100,'om_duoi','om_tren',l=(.07,-.03,-60,30),n=-95).k(3.6,.12,-62,'om_duoi','om_tren',l=(.17,.48,0,-15),n=-30).k(5.4,.68,-8,'chia','an_hong',l=(.17,.48,0),r=(-.05,-.17,-45),n=0).giu(6.1)
    .k(7.2,.25,5,'chia','an_hong',l=(.17,.48,20,-16),n=5).k(8,.5,28,('om_tren',.04,0,.05),('om_duoi',.05,0,0),l=(.17,.48,45)).k(9.2,.96,45,'om_tren','om_duoi',r=(.05,.40,15,30),n=40).k(10.6,.9,28,'om_tren','om_duoi',r=(-.09,1.12,0,-15),n=10).k(12.4,.32,8,'an_hong','chia',r=(-.09,1.12,0),l=(.17,.48,45),n=0).giu(13.2)
    .k(14.3,.75,-5,'an_hong','chia',r=(-.09,1.12,-20,-16),n=-5).k(15.1,.5,-28,('om_duoi',-.05,0,0),('om_tren',-.04,0,.05),r=(-.09,1.12,-45),n=-25).k(16.3,.04,-45,'om_duoi','om_tren',l=(.03,1.04,-15,30),n=-40).k(17.7,.1,-28,'om_duoi','om_tren',l=(.17,1.76,0,-15),n=-10).k(19.5,.68,-8,'chia','an_hong',l=(.17,1.76,0),r=(-.09,1.12,-45),n=0).giu(20.3))
def hac_trang(): return Thuc(90).k(0,.68,-8,'chia','an_hong',**CT,n=0).k(1.5,.96,0,'om_tren','om_duoi',r=(-.05,-.02,-40,22)).k(2.2,.6,-10,'om_tren','om_duoi',r=(-.05,-.05,-45)).k(3.8,.06,-38,'vai_doi','tran_len',l=(.12,.35,0,14),n=-20).k(5.6,.1,0,'an_hong','hac',l=(.06,.27,0,20)).giu(7)
def lau_goi(): return (Thuc(90).k(0,.1,0,'an_hong','hac',l=(.06,.28,0,20),r=(-.05,-.05,-45)).k(1.3,.08,12,('bung',.06,.1,0),('bung',.05,.12,.06),n=5).k(3,.05,-45,'vai_doi','sau_tren',l=(.05,.0,-20,30),n=-70).k(4.4,.1,-28,'bung_doi','tai',l=(.17,.60,0,-15),n=-10).k(6.2,.68,8,'an_hong','day',l=(.17,.60,0),r=(-.07,-.05,-45),n=0).giu(6.9)
    .k(7.8,.28,18,'an_hong','day',l=(.17,.60,25,-14),n=5).k(8.6,.55,38,('bung',.15,.1,-.1),'vai_doi',l=(.17,.60,45),n=40).k(9.8,.95,48,'sau_tren','vai_doi',r=(.06,.52,15,30),n=75).k(11.1,.9,30,'tai','bung_doi',r=(-.10,1.22,0,-15),n=10).k(12.9,.32,-8,'day','an_hong',r=(-.10,1.22,0),n=0).giu(13.7)
    .k(14.6,.72,-18,'day','an_hong',r=(-.10,1.22,-25,-14),n=-5).k(15.4,.45,-38,'vai_doi',('bung',-.15,.1,-.1),r=(-.10,1.22,-45),n=-40).k(16.6,.05,-48,'vai_doi','sau_tren',l=(.04,1.14,-15,30),n=-75).k(17.9,.1,-30,'bung_doi','tai',l=(.17,1.84,0,-15),n=-10).k(19.7,.68,8,'an_hong','day',l=(.17,1.84,0),n=0).giu(20.5))
def ty_ba(): return Thuc(90).k(0,.68,8,'an_hong','day',**CT,n=0).k(1.5,.96,4,'an_hong','day',r=(-.06,-.02,-38,20),n=0).k(2.2,.6,-5,'an_hong','day',r=(-.06,-.05,-45),n=0).k(3.8,.06,-32,('ty_truoc',.03,-.1,0),('ty_sau',.04,-.05,-.04),l=(.13,.35,0,14),n=-10).k(5.4,.1,-14,'ty_truoc','ty_sau',l=(.04,.33,0,-17),n=0).giu(7.2)
def cuon_tay(): return (Thuc(90).k(0,.1,-14,'ty_truoc','ty_sau',l=(.04,.33,0,-17),r=(-.06,-.05,-45),n=0).k(1,.1,-25,'ngua_truoc','hong_ngua',l=(.04,.33,0),n=-15).k(2.2,.08,-48,'ngua_truoc','sau_tren',n=-50).k(3.3,.05,-25,'ngua_truoc','tai',l=(.06,.12,5,25,.06),n=-10).k(4.4,.12,-8,'ngua_lui','tai',l=(.15,-.50,40,18),n=0).k(6,.9,22,'hong_ngua','day',l=(.15,-.50,45),r=(-.06,-.05,0,12),n=0).giu(6.6)
    .k(8,.9,50,'sau_tren','ngua_truoc',n=50).k(9.1,.95,25,'tai','ngua_truoc',r=(-.06,-.25,-5,25,.06),n=10).k(10.2,.88,8,'tai','ngua_lui',r=(-.15,-1.10,-40,18),n=0).k(11.8,.1,-22,'day','hong_ngua',r=(-.15,-1.10,-45),l=(.10,-.55,0,12),n=0).giu(12.6)
    .k(14,.08,-48,'ngua_truoc','sau_tren',l=(.10,-.55,0),n=-50).k(15.1,.05,-25,'ngua_truoc','tai',l=(.06,-.90,5,25,.06),n=-10).k(16.2,.12,-8,'ngua_lui','tai',l=(.15,-1.58,40,18),n=0).k(17.8,.9,22,'hong_ngua','day',l=(.15,-1.58,45),r=(-.15,-1.10,0,12),n=0).giu(18.4)
    .k(19.8,.9,50,'sau_tren','ngua_truoc',n=50).k(20.9,.95,25,'tai','ngua_truoc',r=(-.08,-1.36,-5,25,.06),n=10).k(22,.88,8,'tai','ngua_lui',r=(-.15,-2.16,-40,18),n=0).k(23.6,.1,-22,'day','hong_ngua',r=(-.15,-2.16,-45),l=(.10,-1.62,0,12),n=0).giu(24.4))
def _lam_tuoc(o,s):   # s=1: bên trái; s=-1: bên phải
    k=lambda t,w,y,A,B,n=None,**f:o.k(t,w if s>0 else 1-w,s*y,*((A,B) if s>0 else (B,A)),n=None if n is None else s*n,**{(a if s>0 else {'l':'r','r':'l'}[a]):((c[0]*s,c[1],c[2]*s,*c[3:])) for a,c in f.items()})
    return k
def lam_tuoc_trai():
    o=Thuc(90); k=_lam_tuoc(o,1); k(0,.1,0,'day','hong_ngua',l=(.06,.28,0,12),r=(-.06,-.1,-45)); k(1.8,.05,-48,'om_duoi','om_tren',l=(.06,-.02,-20,30),n=-48); k(3.1,.1,-30,'om_duoi','om_tren',l=(.17,.56,0,-15),n=-10); _duoi(k,3.1); return o
def _duoi(k,t):   # bằng, lý, tê, án
    F=dict(l=(.17,.56,0),r=(-.06,-.1,-45)); k(t+1.7,.68,-5,'bang','an_hong',n=0,**F); k(t+2.1,.68,-5,'bang','an_hong',n=0); k(t+3.1,.7,12,'vuon_up','vuon_ngua',n=8); k(t+4.9,.08,-50,'lu_trong','sau_tren',n=-65); k(t+6.1,.18,-15,'bang_gan','ji_gan',n=0); k(t+7.5,.68,0,'bang','ji',n=0); k(t+7.9,.68,0,'bang','ji',n=0); k(t+8.7,.62,0,'truoc','truoc',n=0); k(t+10.2,.1,0,'thu_nguc','thu_nguc',n=0,l=(.17,.56,0,-18)); k(t+10.9,.14,0,'thu_bung','thu_bung',n=0); k(t+12.6,.68,0,'day','day',n=0,l=(.17,.56,0)); k(t+13.4,.68,0,'day','day',n=0)
def lam_tuoc_phai():
    o=Thuc(-90); o.k(0,.68,180,'day','day',l=(.30,-.45,180),r=(.56,.25,135)); o.k(1.8,.12,105,('dang_sau',-.05,0,.1),'dang',l=(.30,-.45,85,-12),n=80); o.k(2.7,.5,85,('om_tren',.1,.03,0),'ha_vong',l=(.30,-.45,75),n=70); o.k(4,.95,62,'om_tren','om_duoi',r=(.10,-.36,35,30),n=55)
    k=_lam_tuoc(o,-1); o.k(5.4,.9,35,'om_tren','om_duoi',r=(.04,.24,0,-15),n=10); q=5.4
    def k2(t,w,y,A,B,n=None,**f):   # dời gốc cho khớp chỗ đứng
        f={a:((-(c[0]-.17)*-1,c[1]-.56+.24,*c[2:]) if a=='l' else (0,0,0)) for a,c in f.items()}; g={}
        if 'l' in f: g['l']=(-.04,.24,0,*f['l'][3:])
        if 'r' in f: g['r']=(-.30,-.45,-45)
        k(t,w,y,A,B,n=n,**g)
    _duoi(k2,q); return o
def van_tay():
    o=Thuc(0).k(0,.66,62,'day','moc_sau',l=(.29,-.11,84),r=(-.36,.06,40),n=82).k(1.8,.1,-15,('van_duoi',.05,0,0),'dang',l=(.29,-.11,8),r=(-.36,.06,0),n=-30).k(2.6,.12,-38,'van_duoi_doi','van_ngoai',n=-50)
    for i in range(3):   # mỗi vòng: tay trái qua mặt sang trái, thu chân phải; tay phải qua mặt sang phải, bước chân trái
        t,x=2.6+7.1*i,.29+.31*i
        if i: o.k(t,.14,-34,'van_duoi_doi','van_ngoai',l=(x,-.11,0),n=-45)
        o.k(t+1.2,.5,0,'van_tren','van_duoi',n=5).k(t+2.4,.92,38,'van_ngoai','van_duoi_doi',n=50).k(t+3.6,.86,34,'van_ngoai','van_duoi_doi',r=(x-.21,-.11,0),n=45)
        if i<2: o.k(t+4.8,.45,0,'van_duoi','van_tren',n=-5).k(t+5.9,.08,-38,'van_duoi_doi','van_ngoai',n=-50)
    return o.giu(20.8)
def don_tien(): return (Thuc(90).k(0,.32,-180,'day','day',l=(-.13,.35,-135),r=(.13,-.35,-180),n=-180).k(1.7,.8,-100,('van_ngoai',-.1,0,.02),('van_duoi',-.06,0,0),r=(.13,-.35,-120,-14),n=-85).k(2.9,.9,-62,'van_ngoai','van_duoi_doi',r=(.13,-.35,-80),n=-50).k(4.4,.5,-90,'van_duoi','van_tren',n=-95)
    .k(5.7,.08,-122,'van_duoi_doi','van_ngoai',n=-135).k(6.9,.05,-118,'vai_trong','moc',l=(.20,-.26,-60,30),n=-150).giu(7.3).k(8.7,.12,-62,'vai_trong',('moc_sau',0,0,.12),l=(.30,.30,0,-15),n=-30).k(10.6,.68,-18,'day','moc_sau',l=(.30,.30,0),r=(.13,-.35,-45),n=0).giu(11.6))
def don_tien_hai(): return Thuc(90).k(0,.86,-56,'van_ngoai','van_duoi_doi',l=(0,.11,-90),r=(0,-.10,-90),n=-45).k(1.2,.5,-90,'van_duoi','van_tren',n=-95).k(2.4,.08,-122,'van_duoi_doi','van_ngoai',n=-135).k(3.7,.05,-118,'vai_trong','moc',l=(.07,-.01,-60,30),n=-150).giu(4.1).k(5.5,.12,-62,'vai_trong',('moc_sau',0,0,.12),l=(.17,.55,0,-15),n=-30).k(7.4,.68,-18,'day','moc_sau',l=(.17,.55,0),r=(0,-.10,-45),n=0).giu(8.4)
def tham_ma(): return Thuc(90).k(0,.68,-18,'day','moc_sau',**CT,n=0).k(1.5,.96,-15,'day','moc_sau',r=(-.06,-.02,-40,20),n=0).k(2.6,.5,-28,'ngua_truoc',('sau_tren',.02,.02,.02),r=(-.06,-.05,-45),n=-25).k(4,.08,-22,'ngua_truoc','tai',l=(.13,.35,0,12),n=0).k(5.7,.1,14,'hong_ngua',('day',.05,.05,0),l=(.05,.27,0,20),n=0).giu(7.1)
def dap_phai(): return (Thuc(60).k(0,.1,42,'hong_ngua',('day',.05,.05,0),l=(.12,.22,30,20),r=(0,-.08,-15),n=30).k(1.4,.08,25,'cheo_ngoai','cheo',n=20).k(2.8,.15,15,'dang','dang',l=(.26,.22,45,-13),n=15).k(4.1,.75,28,'ha_vong','ha_vong',l=(.26,.22,45),n=20).k(5.4,.98,22,'cheo','cheo_ngoai',r=(.13,.14,15,30),n=10,ha=.09).k(6.6,1,12,'cheo','cheo_ngoai',r=(.07,.42,0,30,.34),n=0,ha=.03).k(8.1,1,2,'dang_sau',('dang',-.12,0,.10),r=(.09,.88,0,-38,.64),n=0,ha=.02).giu(9.2))
def quan_nhi(): return Thuc(60).k(0,1,2,'dang_sau',('dang',-.12,0,.10),l=(.10,0,45),r=(-.07,.66,0,-38,.64),n=0,ha=.02).k(1.4,1,0,'ngua_goi','ngua_goi',r=(-.07,.26,0,28,.38),ha=.03).k(2.5,1,0,'hong_ngua','hong_ngua',ha=.06).k(3.7,.85,0,'hong_nam','hong_nam',r=(-.17,.62,0,-15),ha=.12).k(5.7,.32,0,'quan_nhi','quan_nhi',r=(-.17,.62,0),dn=5).giu(6.8)
def dap_trai(): return (Thuc(-120).k(0,.32,180,'quan_nhi','quan_nhi',l=(-.13,.35,225),r=(.13,-.35,180)).k(1.7,.85,232,'dang','dang',r=(.13,-.35,265,-13),l=(-.13,.35,240),n=240).k(3,.25,275,'ha_vong','ha_vong',r=(.13,-.35,300),n=300).k(4.4,.03,318,'cheo_ngoai','cheo',l=(.24,-.22,335,30),n=345,ha=.09).k(5.7,0,340,'cheo_ngoai','cheo',l=(.28,.02,360,30,.34),n=360,ha=.03).k(7.2,0,356,('dang',-.12,0,.10),'dang_sau',l=(.27,.46,360,-38,.64),r=(.13,-.35,315),n=360,ha=.02).giu(8.3))
def ha_the_trai(): return (Thuc(-90).k(0,0,-25,('dang',-.12,0,.10),'dang_sau',l=(.10,.62,-20,-38,.62),r=(-.05,0,-65),n=-20,ha=.02).k(1.4,.0,-52,'vai_trong','moc',l=(.10,.22,-10,30,.28),n=-85,ha=.05).k(3.1,.02,-62,'vai_trong','moc',l=(.05,.80,-15),r=(-.05,0,-75),n=-80,ha=.33).k(4.6,.07,-34,'xuyen','moc_sau',g=16,ha=.37,n=-5,dn=14).tay(5.4,'R','moc_xuoi').k(6.1,.64,-8,'xien_len','moc_nguoc',l=(.05,.80,30),r=(-.05,0,-45),ha=.16,n=0)
    .k(7.8,1,8,'an_hong','doc',r=(-.09,1.05,0,32,.36),n=0,ha=.02).giu(9.2))
def ha_the_phai(): return (Thuc(-90).k(0,1,8,'an_hong','doc',l=(.05,0,35),r=(-.09,.25,0,32,.36),n=0,ha=.02).k(1.6,.96,50,'moc','vai_trong',r=(-.07,.06,20,30),l=(.05,0,70),n=85,ha=.09).k(3.2,.98,62,'moc','vai_trong',r=(-.05,.80,15),l=(.05,0,75),n=80,ha=.33).k(4.7,.93,34,'moc_sau','xuyen',g=16,ha=.37,n=5,dn=14).tay(5.5,'L','moc_xuoi').k(6.2,.36,8,'moc_nguoc','xien_len',r=(-.05,.80,-30),l=(.05,0,45),ha=.16,n=0)
    .k(7.9,0,-8,'doc','an_hong',l=(.09,1.05,0,32,.36),n=0,ha=.02).giu(9.3))
def thoi_toa(): return (Thuc(-90).k(0,0,-8,'doc','an_hong',l=(.09,.25,0,32,.36),r=(-.05,0,-35),n=0,ha=.02).k(1.6,.55,28,'om_tren','om_duoi',l=(.13,.34,40),n=20,ha=.10).k(2.8,.96,38,'om_tren','om_duoi',r=(.02,.26,10,30),n=20).k(4.2,.9,12,'hong_day','tran_len',r=(-.26,.86,-30,-14),n=-15).k(6,.32,-22,'day','tran',r=(-.26,.86,-30),l=(.13,.34,15),n=-30).giu(6.8)
    .k(7.8,.6,-28,('day',0,-.05,-.05),('tran',0,-.1,0),r=(-.26,.86,-45,-12),n=-30).k(9.2,.04,-48,'om_duoi','om_tren',r=(-.26,.86,-45),l=(-.13,.82,-15,30),n=-30).k(10.6,.1,-14,'tran_len','hong_day',l=(.04,1.42,30,-14),n=15).k(12.4,.68,22,'tran','day',l=(.04,1.42,30),r=(-.26,.86,-15),n=30).giu(13.2))
def kim_day_bien(): return Thuc(-90).k(0,.68,8,'tran','day',**CT,n=0).k(1.6,.96,4,('tran',0,-.08,0),'day',r=(-.06,0,-40,20),n=0).k(3.4,.06,-38,'bung_doi','tai',r=(-.06,-.03,-45),l=(.13,.35,0,12),n=-15).k(5.4,.1,10,'an_hong','cham_day',l=(.05,.26,0,20),ha=.17,g=24,h=2,n=0,dn=24).giu(6.8)
def thiem_thong(): return Thuc(-90).k(0,.1,10,'an_hong','cham_day',l=(.05,.26,0,20),r=(-.06,-.03,-45),ha=.17,g=24,h=2,n=0,dn=24).k(1.8,.03,-6,'gan_co','truoc',l=(.07,.15,0,14,.08),n=0,ha=.10).k(3.2,.1,-24,'thu_nguc','tran_len',l=(.15,.62,0,-14),n=0).k(5,.68,-26,'day','tran',l=(.15,.62,0),n=0).giu(6.2)
def ban_lan(): return (Thuc(90).k(0,.68,154,'day','tran',l=(-.13,-.35,180),r=(.13,.35,135),n=180).k(1.8,.12,95,'tran','ha_vong',l=(-.13,-.35,70,-13),n=100).k(3.1,.9,68,'tran','nam_suon',l=(-.13,-.35,60),r=(.10,.30,80,24),n=60).k(4.5,.95,35,'thu_nguc','nam_suon',r=(-.24,-.22,5,22,.05),n=15).k(5.7,.62,5,'an_hong','ban',r=(-.32,.12,-45,-13),n=0).k(6.6,.1,-22,'an_hong',('ban',.05,-.05,-.08),r=(-.32,.12,-45),l=(-.13,-.35,45,20),n=0)
    .k(8,.1,-36,'ty_truoc','hong_nam',l=(-.08,.78,0,-15),n=0).k(9.7,.68,10,'gan_khuyu','dam',l=(-.08,.78,0),n=0).giu(10.8))
def nhu_phong(): return Thuc(90).k(0,.68,10,'gan_khuyu','dam',**CT,n=0).k(1.6,.68,0,('ngua_truoc',-.03,0,0),('ngua_truoc',-.03,0,0)).k(3.3,.1,0,'thu_nguc','thu_nguc',l=(.13,.35,0,-18)).k(4.2,.12,0,'thu_bung','thu_bung').k(6.1,.68,0,'day','day',l=(.13,.35,0)).giu(7.1)
def thap_tu(): return Thuc(0).k(0,.68,90,'day','day',l=(.35,-.13,90),r=(-.35,.13,45),n=90).k(1.8,.1,20,('dang_sau',-.02,0,0),'dang',l=(.35,-.13,5,-12),r=(-.35,.13,20),n=0).k(3,.2,-12,'dang_sau',('dang',.08,0,-.1),l=(.35,-.13,0),r=(-.35,.13,-20),n=-35).k(4.6,.86,2,'ha_vong','ha_vong',r=(-.35,.13,0),n=5,ha=.14).k(6.2,.6,0,'om_thap','om_thap',r=(.01,-.13,0),ha=.12).k(8,.5,0,'cheo','cheo_ngoai',ha=.02).giu(9.2)
def thu_the(): return Thuc(0).k(0,.5,0,'cheo','cheo_ngoai',l=(.17,0,2),r=(-.17,0,-2),ha=.02).k(1.8,.5,0,'truoc','truoc',ha=.02).k(4.8,.5,0,'xuoi','xuoi',ha=.01).k(5.7,.04,0,'xuoi','xuoi',ha=.02).k(7,.06,0,'xuoi','xuoi',l=(-.02,0,2),ha=.02).k(8,.5,0,'xuoi','xuoi',ha=.004).giu(9.2)
THU_TU='khoi_the ngua_bom hac_trang lau_goi ty_ba cuon_tay lam_tuoc_trai lam_tuoc_phai don_tien van_tay don_tien_hai tham_ma dap_phai quan_nhi dap_trai ha_the_trai ha_the_phai thoi_toa kim_day_bien thiem_thong ban_lan nhu_phong thap_tu thu_the'.split()
def ca_bai(rig):
    """Dựng lần lượt 24 thức, thức sau bắt đầu ở tư thế cuối thức trước. Trả về từng (tên, kết quả)."""
    truoc=None
    for ten in THU_TU:
        o=globals()[ten]()
        if truoc: o.noi(truoc)
        if ten=='thu_the':   # thu chân về đúng thế đứng của khởi thế, để chạy lại cả bài cũng liền
            for q in o.K[4:]: x,z=q['r'][:2]; q.update(l=(x+.15,z,2,0,0),r=(x,z,-2,0,0))
        truoc=o; yield ten,o.dung(rig)
