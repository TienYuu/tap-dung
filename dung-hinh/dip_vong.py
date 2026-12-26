"""Dip trên vòng treo (rings). Vòng xoay theo tay: ngửa ra ở trên, song song ở dưới."""
from theo_moc import *
XA=1.12      # độ cao chỗ nắm của vòng
R_VONG=.104  # bán kính tâm ống vòng
CO,NG=.088,.022  # khoảng cách từ cổ tay tới tâm ống: dọc bàn tay, về phía lòng bàn tay
def tay(sg,xoay,nga=37):
    """Hướng ngón và lòng bàn tay khi tì lên vòng; xoay = độ ngửa vòng ra trước."""
    M=euler(y=sg*xoay); a=np.radians(nga); return M@np.array([sg*np.sin(a),-np.cos(a),0]),M@np.array([-sg*np.cos(a),-np.sin(a),0])
#      t, vai y, vai z, ngả thân, xoay vòng, x chỗ nắm, z chỗ nắm, nâng vai, chân trước/sau, ngả đầu
K0=[(0,[1.680,.015,3,42,.275,.02,-7,-5,2]),(1.2,[1.680,.015,3,42,.275,.02,-7,-5,2]),(1.9,[1.655,.03,7,18,.27,.02,-5,-4,1]),(3.3,[1.450,.195,24,2,.265,.0,2,2,-2]),(3.8,[1.420,.220,27,0,.262,.0,4,3,-3]),(4.4,[1.420,.220,27,0,.262,.0,4,3,-3]),(5.6,[1.590,.115,16,3,.265,.01,-3,0,0]),(6.4,[1.672,.02,5,14,.27,.02,-7,-4,2]),(7.2,[1.680,.015,3,42,.275,.02,-7,-5,2]),(8.4,[1.680,.015,3,42,.275,.02,-7,-5,2])]
def quat(M):
    w=logm(M); n=np.linalg.norm(w); return [0,0,0,1] if n<1e-9 else [*(w/n*np.sin(n/2)),np.cos(n/2)]
def build(rig):
    CT=1.19; ty=(rig.R['L']['L1']+rig.R['L']['L2'])/.4844   # cổ tay cao 1,19 m; vai cách cổ tay theo tay thật
    q=lambda i:(lambda v:v[i]); col=lambda f:[(t,f(v)) for t,v in K0]; K=dict(he='dat',treo=1,vai_dat=col(lambda v:[0,CT+(v[0]-CT)*ty,v[1]*ty]),xoay_hong=col(lambda v:[0,v[2]*.75,0]),xoay_nguc=col(lambda v:[0,v[2],0]),dau=col(lambda v:[0,v[8]]))
    for sd,sg in (('L',1),('R',-1)):
        def co(v):
            f,p=tay(sg,v[3]); return np.array([sg*v[4],XA,v[5]])-f*CO-p*NG
        K['tay_'+sd]=col(co); K['khuyu_'+sd]=[(0,[sg*.25,.1,-1]),(8.4,[sg*.25,.1,-1])]; K['ban_'+sd]=[(t,(*tay(sg,v[3]),'nam_xa')) for t,v in K0]
        K['vai_'+sd]=col(lambda v:[v[6],0]); K['chan_'+sd]=col(lambda v:[v[7],-sg*1.5,.985,42]); K['goi_'+sd]=[(0,[sg*.1,0,1]),(1,[sg*.1,0,1])]
    def do(rig,G,P,t):
        o=[]
        for sd in 'LR':
            r=rig.R[sd]; H=G['wrist.'+sd]; b=P['wrist.'+sd]+H@(r['f']*CO+r['p']*NG); ax=H@np.cross(r['f'],r['p']); ax=U(ax*[1,0,1]); y=np.array([0,1.,0]); M=np.stack([ax,y,np.cross(ax,y)],1); o.append([*(b+y*R_VONG),*quat(M)])
        return o
    return dung(rig,8.4,K,do=do)
