"""Bản đồ nhóm cơ (Z-Anatomy/BodyParts3D, CC BY-SA 4.0, qua ecorche-body) chuyển sang ảnh da của người mẫu."""
import json,os,struct,numpy as np
from scipy.spatial import cKDTree
E=os.environ.get('ECORCHE','/tmp/npm/x-ecorche-body-0.3.2/package')+'/models/'
def load():
    b=open(E+'male_anatomy_mobile.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); c={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        return np.frombuffer(B,{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],a['count']*c,o).reshape(-1,c)
    at=j['meshes'][0]['primitives'][0]['attributes']; ib=acc(j['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    nm=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]; jp={k:np.linalg.inv(m)[:3,3] for k,m in zip(nm,ib)}
    return acc(at['POSITION']).astype(float),acc(at['_MUSCLE'])[:,0].astype(int),jp,acc(at['JOINTS_0']),acc(at['WEIGHTS_0']),nm
NHOM=[('nguc','Ngực lớn',['pectoralis major']),('xo','Lưng xô',['Latissimus dorsi','Teres major']),('thang','Cơ thang',['trapezius']),('vai_sau','Vai sau',['Scapular spinal part of deltoid','Infraspinatus','Teres minor']),('vai','Vai trước và giữa',['Acromial part of deltoid','Clavicular part of deltoid']),('tay_truoc','Tay trước',['biceps brachii','Brachialis']),('tay_sau','Tay sau',['triceps brachii']),('cang_tay','Cẳng tay',['Brachioradialis','flexor carpi','Flexor carpi','Palmaris','Extensor digitorum.','extensor carpi','Extensor carpi']),('bung','Bụng',['Rectus abdominis']),('lien_suon','Liên sườn',['External abdominal oblique','Serratus']),('lung_duoi','Lưng dưới',['Iliocostalis','Longissimus']),('mong','Mông',['Gluteus','Tensor fasciae']),('dui_truoc','Đùi trước',['Rectus femoris','Vastus','Sartorius']),('dui_sau','Đùi sau',['biceps femoris','Semimembranosus','Semitendinosus']),('dui_trong','Đùi trong',['Adductor','Pectineus','Gracilis']),('bap_chan','Bắp chân',['gastrocnemius','Soleus','Calcaneal'])]
CAT_NGUC=.12
def ban_do(n,size=1024):
    """Ảnh chỉ số nhóm cơ theo UV của da: điểm ảnh = 1 + chỉ số nhóm, 0 là không có."""
    from scipy.interpolate import RBFInterpolator
    P,M,jp,*_=load(); names={x['id']:x['name'] for x in json.load(open(E+'muscles.json'))['muscles']}
    grp=np.zeros(1000,int)
    for i,s in names.items():
        for k,(_,_,pt) in enumerate(NHOM):
            if any(p in s for p in pt): grp[i]=k+1
    G=grp[M]
    # Bó bụng của cơ ngực lớn lan xuống bụng: bỏ phần thấp hơn mép dưới ngực
    k=(G==1); yy=P[:,1]; G[k&(yy<np.quantile(yy[k],CAT_NGUC))]=0
    mp={'Pelvis':'upperleg01','Neck':'neck01','Head':'head','Clavicle_L':'clavicle.L','UpperArm_L':'upperarm01.L','ForeArm_L':'lowerarm01.L','Hand_L':'wrist.L','Thigh_L':'upperleg01.L','Shin_L':'lowerleg01.L','Foot_L':'foot.L'}
    a,b=[],[]
    for k,v in mp.items():
        if k=='Pelvis': continue
        a.append(n.head[v]); b.append(jp[k])
        if k.endswith('L'): a.append(n.head[v[:-1]+'R']); b.append(jp[k[:-1]+'R'])
    V=n.S(n.V[:13380]); a+= [V[V[:,1].argmax()]]; b+=[P[P[:,1].argmax()]]
    f=RBFInterpolator(np.array(a),np.array(b),kernel='linear',degree=1); X=f(V)
    m=n.body(); I=m['I'].reshape(-1,3); uv=m['UV']*size-.5; src=m['src']; X=X[src]
    px,ps=[],[]
    for t in I:
        q=uv[t]; x0,y0=np.floor(q.min(0)).astype(int); x1,y1=np.ceil(q.max(0)).astype(int); xs,ys=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); d=(q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])
        if abs(d)<1e-9: continue
        u=((xs-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(ys-q[0,1]))/d; v=((q[1,0]-q[0,0])*(ys-q[0,1])-(xs-q[0,0])*(q[1,1]-q[0,1]))/d; e=.06
        k=(u>=-e)&(v>=-e)&(u+v<=1+e); u,v=u[k],v[k]; px.append(np.stack([ys[k],xs[k]],1)); ps.append(X[t[0]]*(1-u-v)[:,None]+X[t[1]]*u[:,None]+X[t[2]]*v[:,None])
    px=np.concatenate(px); ps=np.concatenate(ps); ok=((px>=0)&(px<size)).all(1); px,ps=px[ok],ps[ok]
    d,i=cKDTree(P).query(ps,k=14,workers=-1); w=1/(d+.004)**2; vote=np.zeros((len(ps),len(NHOM)+1)); r=np.arange(len(ps))
    for k in range(14): np.add.at(vote,(r,G[i[:,k]]),w[:,k]*np.where(G[i[:,k]]==0,.55,1))
    out=np.zeros((size,size),'u1'); out[px[:,0],px[:,1]]=vote.argmax(1); return out

if __name__=='__main__':
    import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    from PIL import Image; from nguoi import Nguoi
    Image.fromarray(ban_do(Nguoi(.7))).save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data/people/muscles.png'))
