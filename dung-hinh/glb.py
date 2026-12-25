"""Ghi file GLB: lưới, xương, vật liệu, chuyển động."""
import json,struct,io,numpy as np
from PIL import Image
class Glb:
    def __init__(s): s.b=bytearray(); s.j=dict(asset=dict(version='2.0',generator='App the duc',copyright='Mo hinh nguoi: MakeHuman (CC0). Du lieu chuyen dong: neodojo (MIT)'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[],textures=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987)],skins=[],animations=[])
    def view(s,d,t=None):
        while len(s.b)%4: s.b.append(0)
        v=dict(buffer=0,byteOffset=len(s.b),byteLength=len(d)); s.b+=d
        if t: v['target']=t
        s.j['bufferViews'].append(v); return len(s.j['bufferViews'])-1
    def acc(s,a,ty,t=None,norm=False):
        c={'f4':5126,'u4':5125,'u2':5123,'u1':5121,'i2':5122}[a.dtype.str[1:]]; d=dict(bufferView=s.view(a.tobytes(),t),componentType=c,count=len(a) if ty!='SCALAR' else a.size,type=ty)
        if norm: d['normalized']=True
        if ty in('VEC3','SCALAR') and c==5126: d['min']=np.atleast_1d(a.min(0)).tolist(); d['max']=np.atleast_1d(a.max(0)).tolist()
        s.j['accessors'].append(d); return len(s.j['accessors'])-1
    def tex(s,im,fmt='JPEG',q=86):
        f=io.BytesIO(); im.save(f,fmt,**(dict(quality=q) if fmt!='PNG' else {})); s.j['images'].append(dict(bufferView=s.view(f.getvalue()),mimeType='image/'+fmt.lower())); k=len(s.j['images'])-1
        if fmt=='WEBP': s.dung('EXT_texture_webp'); s.j['textures'].append(dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=k))))
        else: s.j['textures'].append(dict(source=k,sampler=0))
        return len(s.j['textures'])-1
    def dung(s,ten):
        for k in ('extensionsUsed','extensionsRequired'):
            if ten not in s.j.setdefault(k,[]): s.j[k].append(ten)
    def acc_buoc(s,a,ty,buoc,mm=False):
        """Mảng số nguyên chuẩn hoá, mỗi đỉnh đệm cho đủ `buoc` byte."""
        k=a.dtype.itemsize; b=np.zeros((len(a),buoc//k),a.dtype); b[:,:a.shape[1]]=a; v=s.view(b.tobytes(),34962); s.j['bufferViews'][v]['byteStride']=buoc
        d=dict(bufferView=v,componentType={'u2':5123,'i2':5122,'i1':5120}[a.dtype.str[1:]],normalized=True,count=len(a),type=ty)
        if mm: d['min'],d['max']=a.min(0).tolist(),a.max(0).tolist()
        s.j['accessors'].append(d); return len(s.j['accessors'])-1
    def acc_byte(s,a):
        """Số nguyên 0..255 theo đỉnh, không chuẩn hoá, đệm cho đủ 4 byte."""
        b=np.zeros((len(a),4),'u1'); b[:,:a.shape[1]]=a; return s.acc(b,'VEC4',34962)
    def mat(s,name,tex=None,nor=None,rough=.8,alpha=None,two=False,color=None):
        p=dict(metallicFactor=0,roughnessFactor=rough)
        if tex is not None: p['baseColorTexture']=dict(index=tex)
        if color: p['baseColorFactor']=color
        m=dict(name=name,pbrMetallicRoughness=p,doubleSided=two)
        if nor is not None: m['normalTexture']=dict(index=nor)
        if alpha: m['alphaMode']=alpha
        if alpha=='MASK': m['alphaCutoff']=.4
        s.j['materials'].append(m); return len(s.j['materials'])-1
    def skeleton(s,n,ti_le=1):
        """ti_le: vị trí đỉnh ghi bằng số nguyên đã chia cho số này, ma trận xương nhân bù lại."""
        s.ti_le=ti_le
        o=len(s.j['nodes'])
        for b in n.bones:
            p=n.par[b]; s.j['nodes'].append(dict(name=b,translation=(n.head[b]-(n.head[p] if p else 0)).tolist()))
        for i,b in enumerate(n.bones):
            if n.par[b]: s.j['nodes'][o+n.ix[n.par[b]]].setdefault('children',[]).append(o+i)
        M=np.tile(np.eye(4,dtype='<f4'),(len(n.bones),1,1))
        for i,b in enumerate(n.bones): M[i,3,:3]=-n.head[b]; M[i,:3,:3]*=ti_le
        s.j['skins'].append(dict(joints=list(range(o,o+len(n.bones))),inverseBindMatrices=s.acc(M.reshape(-1,16),'MAT4'),skeleton=o)); s.j['scenes'][0]['nodes'].append(o); s.o=o
    def mesh(s,name,m,mat,extra=None,ghi_chu=None):
        """extra: thuộc tính thêm (tên -> số accessor). Đỉnh theo nhiều hơn 4 xương thì phần dư ghi ở _XUONG, _NANG, cùng tỉ lệ với WEIGHTS_0."""
        w=np.round(m['W']*255).astype(int); w[:,0]+=255-w.sum(1); J,du=m['J'][:,:4],{}
        if w.shape[1]>4: du=dict(_XUONG=s.acc_byte(m['J'][:,4:]),_NANG=s.acc_byte(w[:,4:])); w=w[:,:4]
        if s.ti_le!=1: s.dung('KHR_mesh_quantization'); gon=dict(POSITION=s.acc_buoc(np.round(m['P']/s.ti_le*32767).astype('<i2'),'VEC3',8,True),NORMAL=s.acc_buoc(np.round(m['N']*127).astype('i1'),'VEC3',4),TEXCOORD_0=s.acc_buoc(np.round(np.clip(m['UV'],0,1)*65535).astype('<u2'),'VEC2',4))
        else: gon=dict(POSITION=s.acc(m['P'],'VEC3',34962),NORMAL=s.acc(m['N'],'VEC3',34962),TEXCOORD_0=s.acc(m['UV'],'VEC2',34962))
        at=dict(**gon,JOINTS_0=s.acc(np.ascontiguousarray(J),'VEC4',34962),WEIGHTS_0=s.acc(w.astype('u1'),'VEC4',34962,True))
        at.update(du); at.update(extra or {})
        I=m['I'].astype('<u2') if len(m['P'])<65536 else m['I']
        s.j['meshes'].append(dict(name=name,primitives=[dict(attributes=at,indices=s.acc(I,'SCALAR',34963),material=mat)],**(dict(extras=ghi_chu) if ghi_chu else {}))); s.j['nodes'].append(dict(name=name,mesh=len(s.j['meshes'])-1,skin=0)); s.j['scenes'][0]['nodes'].append(len(s.j['nodes'])-1)
    def anim(s,name,T,Q,root):
        """T thời gian, Q (khung, xương, 4), root (khung, 3)."""
        for i in range(1,len(Q)): f=(Q[i]*Q[i-1]).sum(-1)<0; Q[i][f]*=-1
        t=s.acc(np.asarray(T,'<f4'),'SCALAR'); sm,ch=[],[]
        def add(a,ty,node,path,norm=False):
            sm.append(dict(input=t,output=s.acc(a,ty,None,norm),interpolation='LINEAR')); ch.append(dict(sampler=len(sm)-1,target=dict(node=node,path=path)))
        add(np.asarray(root,'<f4'),'VEC3',s.o,'translation')
        for b in range(Q.shape[1]): add(np.round(Q[:,b]*32767).astype('<i2'),'VEC4',s.o+b,'rotation',True)
        s.j['animations'].append(dict(name=name,samplers=sm,channels=ch))
    def save(s,f):
        while len(s.b)%4: s.b.append(0)
        s.j['buffers']=[dict(byteLength=len(s.b))]; j={k:v for k,v in s.j.items() if v!=[]}; h=json.dumps(j,separators=(',',':')).encode(); h+=b' '*(-len(h)%4)
        open(f,'wb').write(struct.pack('<4sIIII',b'glTF',2,20+len(h)+8+len(s.b),len(h),0x4E4F534A)+h+struct.pack('<II',len(s.b),0x004E4942)+bytes(s.b))
